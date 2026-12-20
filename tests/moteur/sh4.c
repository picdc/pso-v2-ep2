/* Interpréteur SH-4 des tests (phase 160). Processeur seul : ni caches, ni exceptions, ni matériel.
 * Mémoire : 16 Mio de RAM (8C, AC, 0C) et une arène à ARENA pour les objets d'essai. Chaque page écrite est notée :
 * on relève les octets changés, puis on rend la mémoire de départ. Tout est déterministe ; rien n'est aléatoire.
 * Contrôlé contre qemu-sh4 par tests/test_moteur.py.
 * Avec -DPROFIL : coût de chaque instruction, caches compris (docs/dc/301 §2). Ombre : sh4_shadow, plus bas. */
#include <math.h>
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <xmmintrin.h>

typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32; typedef uint64_t u64;
typedef int32_t s32; typedef int64_t s64;

enum { RAM_SIZE = 0x1000000, ARENA = 0x8E000000, ARENA_SIZE = 0x40000, PAGE = 4096,
       PAGES = (RAM_SIZE + ARENA_SIZE) / PAGE, STOP = 0x8DFFFFF0, MAXSTUB = 64, MAXLOG = 256 };
enum { RET = 0, FAULT, HARDWARE, ILLEGAL, LIMIT, TRAP };       /* issues */

typedef struct { u32 at, ret, hits; } Stub;
typedef struct { u32 reg, off, n; float amp; } Bruit;          /* flottants d'entrée à bousculer : *(reg + off)[n] ; n = 0 : bits off du registre */
typedef struct { u32 o, n, old, fin; } Ecrit;
typedef struct {
    u32 at, alt, ret, tours, nbruit, nign, graine;            /* fonction, remplaçante ; ret : 1 = r0, 2 = fr0 */
    Bruit bruit[8]; u32 ign[8][2];
    u32 on, cas, ecarts, premier[40];                         /* 1er écart : raison, adresse, valeurs, registres d'entrée */
    Ecrit *log; u32 nlog, max;
} Ombre;
typedef struct {
    u32 r[16], bank[8], pr, mach, macl, gbr, vbr, ssr, spc, sgr, dbr, sr, fpscr, fpul, pc;
    union { u32 i[16]; float f[16]; } fr, xf;
    u8 *ram, *base;                   /* RAM_SIZE + ARENA_SIZE chacun */
    u32 dirty[PAGES], ndirty; u8 isdirty[PAGES];
    u8 *cover;                        /* un octet par demi-mot de la RAM */
    u32 outcome, where, steps;        /* issue, adresse fautive, pas faits */
    Stub stub[MAXSTUB]; u32 nstub;
    u32 log[MAXLOG][5], nlog;         /* talon, r4..r7 */
    u32 watch, watch_hits;            /* fonction dont on compte les appels */
    u8 stubmap[RAM_SIZE / PAGE];
    u8 *mark;                         /* par mot de RAM : 0, ou numéro du changement qui couvre ce mot */
    u32 hw, hwhash, hwn;              /* matériel factice : lectures à 0, écritures résumées par un hachage */
    u8 seen[256];                     /* changements lus ou exécutés pendant le run */
    Ombre om;
    u32 approx;                       /* fipr, ftrv, fsrra : dernier bit faussé, voir flou */
#ifdef PROFIL
    u64 cout, propre[RAM_SIZE / 2], cumul[RAM_SIZE / 2]; u32 n[RAM_SIZE / 2], defauts[RAM_SIZE / 2], appels[RAM_SIZE / 2];
    u32 itag[256], dtag[512], la, np; u8 pile[RAM_SIZE / 2];
    struct { u32 fn, ret; u64 c0; } sp[4096];
#endif
} Cpu;

#define T (c->sr & 1)
static inline void setT(Cpu *c, int v) { c->sr = (c->sr & ~1u) | (v != 0); }
#define Q_ (c->sr >> 8 & 1)
#define M_ (c->sr >> 9 & 1)

static int stop(Cpu *c, u32 why, u32 where) { if (!c->outcome) { c->outcome = why; c->where = where; } return 0; }

static inline s64 off(u32 a) {
    u32 p = a & 0x1FFFFFFF, seg = a >> 29;
    if (a >= ARENA && a < ARENA + ARENA_SIZE) return RAM_SIZE + (a - ARENA);
    if ((seg == 4 || seg == 5 || seg == 0) && p >= 0x0C000000 && p < 0x0D000000) return p - 0x0C000000;
    return -1;
}
static inline int ishw(u32 a) { u32 p = a & 0x1FFFFFFF; return a >= 0xE0000000 || ((a >> 29) >= 4 && p < 0x0C000000 && p >= 0x00200000) || ((a >> 29) >= 4 && p >= 0x10000000 && p < 0x14000000)
        || ((a >> 29) < 6 && p < 0x00200000); }          /* ROM du BIOS : lire par un pointeur nul ne plante pas sur la console */
static int bad(Cpu *c, u32 a) {
    if (ishw(a)) return stop(c, HARDWARE, a);
    return stop(c, FAULT, a);
}
#ifdef PROFIL
/* Caches du SH-4 de la Dreamcast : 8 Ko d'instructions, 16 Ko de données, directs, lignes de 32 octets. */
enum { DEFAUT = 24 };
static inline void paye(Cpu *c, u32 k) { c->cout += k; c->propre[c->la] += k; }
static inline void cache(Cpu *c, u32 a, u32 *tag, u32 lignes) {
    u32 p = a & 0x1FFFFFFF, l = p >> 5;
    if (p < 0x0C000000 || p >= 0x10000000 || a >> 29 == 5 || tag[l & (lignes - 1)] == l) return;
    tag[l & (lignes - 1)] = l; c->defauts[c->la]++; paye(c, DEFAUT);
}
static void entre(Cpu *c, u32 fn, u32 ret) {
    s64 o = off(fn); if (o < 0 || o >= RAM_SIZE || c->np >= 4096) return;
    c->appels[o >> 1]++; c->sp[c->np].fn = c->pile[o >> 1] ? ~0u : (u32)(o >> 1); c->sp[c->np].ret = ret; c->sp[c->np++].c0 = c->cout; c->pile[o >> 1] = 1;
}
static void sort(Cpu *c, u32 to) {
    u32 k = c->np; while (k && c->sp[k - 1].ret != to) k--;
    if (k) while (c->np >= k) { c->np--; u32 f = c->sp[c->np].fn; if (f != ~0u) { c->cumul[f] += c->cout - c->sp[c->np].c0; c->pile[f] = 0; } if (!c->np) break; }
}
#define PROF(x) do { x; } while (0)
#else
#define PROF(x) do { } while (0)
#endif

static void note(Cpu *c, u32 o, u32 n) {                      /* journal des écritures de l'ombre, pour revenir en arrière */
    Ombre *m = &c->om;
    if (m->nlog == m->max) { m->max = m->max ? 2 * m->max : 4096; m->log = realloc(m->log, m->max * sizeof *m->log); }
    Ecrit *e = &m->log[m->nlog++]; e->o = o; e->n = n; e->old = 0; memcpy(&e->old, c->ram + o, n);
}

static u32 rd(Cpu *c, u32 a, int n) {
    PROF(cache(c, a, c->dtag, 512));
    s64 o = off(a);
    if (o < 0 || (a & (n - 1))) { if (c->hw && !(a & (n - 1)) && ishw(a)) { c->hwn++; return 0; } return bad(c, a), 0; }
    if (o < RAM_SIZE) c->seen[c->mark[o >> 2]] = 1;
    if (n == 1) return c->ram[o];
    if (n == 2) { u16 v; memcpy(&v, c->ram + o, 2); return v; }
    u32 v; memcpy(&v, c->ram + o, 4); return v;
}
static void wr(Cpu *c, u32 a, u32 v, int n) {
    PROF(cache(c, a, c->dtag, 512));
    s64 o = off(a);
    if (c->outcome) return;
    if (o < 0 || (a & (n - 1))) { if (c->hw && !(a & (n - 1)) && ishw(a)) { c->hwn++;
            /* kmSetUserClipping 8C3CAD4A envoie 8 mots ; 1 à 3 sont des restes de pile, que le TA ne lit pas (docs/dc/302 §4) */
            if (c->pr == 0x8C3CAE3A && (a & 31) >= 4 && (a & 31) < 16) return;
            c->hwhash = ((c->hwhash ^ a) * 16777619u ^ (n == 4 ? v : v & ((1u << 8 * n) - 1))) * 16777619u; return; }
        bad(c, a); return; }
    u32 pg = o / PAGE;
    if (!c->isdirty[pg]) { c->isdirty[pg] = 1; c->dirty[c->ndirty++] = pg; }
    if (c->om.on) note(c, o, n);
    memcpy(c->ram + o, &v, n);
}

#define NAN_SH 0x7FBFFFFFu
static inline u32 canon(float f) { u32 i; memcpy(&i, &f, 4); return f != f ? NAN_SH : i; }
static void fpmode(Cpu *c) {          /* arrondi et dénormaux du SH-4 posés dans MXCSR */
    u32 m = 0x1F80;
    if ((c->fpscr & 3) == 1) m |= 0x6000;
    if (c->fpscr & 0x40000) m |= 0x8040;
    _mm_setcsr(m);
}
static double getd(Cpu *c, int n) { u64 v = (u64)c->fr.i[n & 14] << 32 | c->fr.i[n | 1]; double d; memcpy(&d, &v, 8); return d; }
static void setd(Cpu *c, int n, double d) {
    u64 v; memcpy(&v, &d, 8);
    if (d != d) v = 0x7FF7FFFFFFFFFFFFull;
    c->fr.i[n & 14] = v >> 32; c->fr.i[n | 1] = (u32)v;
}
static void swapbank(Cpu *c) { u32 t[16]; memcpy(t, c->fr.i, 64); memcpy(c->fr.i, c->xf.i, 64); memcpy(c->xf.i, t, 64); }
static void set_fpscr(Cpu *c, u32 v) {
    v &= 0x003FFFFF;
    if ((v ^ c->fpscr) & 0x200000) swapbank(c);
    c->fpscr = v; fpmode(c);
}
static void fmov_ld(Cpu *c, int n, u32 a) {
    if (!(c->fpscr & 0x100000)) { u32 v = rd(c, a, 4); if (!c->outcome) c->fr.i[n] = v; return; }
    if (a & 7) { bad(c, a); return; }
    u32 lo = rd(c, a, 4), hi = rd(c, a + 4, 4), *b = n & 1 ? c->xf.i : c->fr.i;
    if (!c->outcome) { b[n & 14] = lo; b[(n & 14) + 1] = hi; }
}
static void fmov_st(Cpu *c, int m, u32 a) {
    if (!(c->fpscr & 0x100000)) { wr(c, a, c->fr.i[m], 4); return; }
    if (a & 7) { bad(c, a); return; }
    u32 *b = m & 1 ? c->xf.i : c->fr.i;
    wr(c, a, b[m & 14], 4); wr(c, a + 4, b[(m & 14) + 1], 4);
}

/* La vraie puce arrondit ces instructions à sa façon. Faussées ici exprès, elles ne valent plus la même somme écrite avec
 * fmul et fadd : une remplaçante qui les abandonne est vue. */
static inline u32 flou(Cpu *c, u32 i) { u32 e = i >> 23 & 255; return c->approx && e && e != 255 ? i ^ 1 : i; }

static void fpu(Cpu *c, u32 op) {
    int n = op >> 8 & 15, m = op >> 4 & 15, sz = c->fpscr & 0x100000 ? 8 : 4, dbl = c->fpscr >> 19 & 1;
    u32 *r = c->r;
    volatile float x, a = c->fr.f[n], b = c->fr.f[m];
    volatile double dx;
    switch (op & 15) {
    case 0: if (dbl) { dx = getd(c, n) + getd(c, m); setd(c, n, dx); } else { x = a + b; c->fr.i[n] = canon(x); } return;
    case 1: if (dbl) { dx = getd(c, n) - getd(c, m); setd(c, n, dx); } else { x = a - b; c->fr.i[n] = canon(x); } return;
    case 2: if (dbl) { dx = getd(c, n) * getd(c, m); setd(c, n, dx); } else { x = a * b; c->fr.i[n] = canon(x); } return;
    case 3: if (dbl) { dx = getd(c, n) / getd(c, m); setd(c, n, dx); } else { x = a / b; c->fr.i[n] = canon(x); } return;
    case 4: setT(c, dbl ? getd(c, n) == getd(c, m) : a == b); return;
    case 5: setT(c, dbl ? getd(c, n) > getd(c, m) : a > b); return;
    case 6: fmov_ld(c, n, r[m] + r[0]); return;
    case 7: fmov_st(c, m, r[n] + r[0]); return;
    case 8: fmov_ld(c, n, r[m]); return;
    case 9: fmov_ld(c, n, r[m]); if (!c->outcome) r[m] += sz; return;
    case 10: fmov_st(c, m, r[n]); return;
    case 11: fmov_st(c, m, r[n] - sz); if (!c->outcome) r[n] -= sz; return;
    case 12:
        if (sz == 4) c->fr.i[n] = c->fr.i[m];
        else { u32 *d = n & 1 ? c->xf.i : c->fr.i, *s = m & 1 ? c->xf.i : c->fr.i;
               u32 p = s[m & 14], q = s[(m & 14) + 1]; d[n & 14] = p; d[(n & 14) + 1] = q; }
        return;
    case 14: if (dbl) break; x = fmaf(c->fr.f[0], b, a); c->fr.i[n] = canon(x); return;
    case 13: switch (m) {
        case 0: c->fr.i[n] = c->fpul; return;
        case 1: c->fpul = c->fr.i[n]; return;
        case 2: if (dbl) { dx = (s32)c->fpul; setd(c, n, dx); } else { x = (float)(s32)c->fpul; c->fr.i[n] = canon(x); } return;
        case 3: { double v = dbl ? getd(c, n) : (double)a;
                  c->fpul = v != v ? (c->fr.i[dbl ? n & 14 : n] >> 31 ? 0x80000000u : 0x7FFFFFFF) : v >= 2147483648.0 ? 0x7FFFFFFF : v <= -2147483649.0 ? 0x80000000u : (u32)(s32)v; return; }
        case 4: c->fr.i[dbl ? n & 14 : n] ^= 0x80000000; return;
        case 5: c->fr.i[dbl ? n & 14 : n] &= 0x7FFFFFFF; return;
        case 6: if (dbl) { dx = sqrt(getd(c, n)); setd(c, n, dx); } else { x = sqrtf(a); c->fr.i[n] = canon(x); } return;
        case 7: if (dbl) break; x = sqrtf(a); x = 1.0f / x; c->fr.i[n] = flou(c, canon(x)); return;
        case 8: c->fr.i[n] = 0; return;
        case 9: c->fr.i[n] = 0x3F800000; return;
        case 10: if (!dbl) break; { float s; memcpy(&s, &c->fpul, 4); dx = s; setd(c, n, dx); } return;
        case 11: if (!dbl) break; x = (float)getd(c, n); c->fpul = canon(x); return;
        case 14: { int p = n & 12, q = (n & 3) << 2; volatile float s = 0;     /* fipr */
                   for (int k = 0; k < 4; k++) s = s + c->fr.f[p + k] * c->fr.f[q + k];
                   c->fr.i[p + 3] = flou(c, canon(s)); return; }
        case 15:
            if (n == 3) { c->fpscr ^= 0x100000; return; }
            if (n == 11) { set_fpscr(c, c->fpscr ^ 0x200000); return; }
            if (!(n & 1)) { double t = (double)(u16)c->fpul * (6.283185307179586 / 65536);   /* fsca */
                            c->fr.f[n] = (float)sin(t); c->fr.f[n + 1] = (float)cos(t); return; }
            if ((n & 3) == 1) { int p = n & 12; float v[4];                     /* ftrv */
                for (int i = 0; i < 4; i++) { volatile float s = 0;
                    for (int k = 0; k < 4; k++) s = s + c->xf.f[i + 4 * k] * c->fr.f[p + k];
                    v[i] = s; }
                for (int i = 0; i < 4; i++) c->fr.i[p + i] = flou(c, canon(v[i]));
                return; }
        }
    }
    stop(c, ILLEGAL, c->pc);
}

static void div1(Cpu *c, u32 *rn, u32 rm) {
    u32 old = Q_, m = M_, q = *rn >> 31, t0, t1;
    *rn = *rn << 1 | T;
    t0 = *rn;
    if (old == m) { *rn -= rm; t1 = *rn > t0; } else { *rn += rm; t1 = *rn < t0; }
    q = q ^ m ^ t1;
    c->sr = (c->sr & ~0x101u) | q << 8 | (q == m);
}

/* Une instruction sans branchement. */
static void exec(Cpu *c, u32 pc, u32 op) {
    u32 *r = c->r, n = op >> 8 & 15, m = op >> 4 & 15, d = op & 15, i8 = op & 255, a, v;
    s32 si = (int8_t)i8;
    switch (op >> 12) {
    case 0:
        if (!op) return;        /* créneau de 8C18EC60 (appel de méthode par pointeur), exécuté par le jeu : sans effet */
        switch (d) {
        case 2: switch (m) {
            case 0: r[n] = c->sr; return; case 1: r[n] = c->gbr; return; case 2: r[n] = c->vbr; return;
            case 3: r[n] = c->ssr; return; case 4: r[n] = c->spc; return; }
            if (m >= 8) { r[n] = c->bank[m - 8]; return; } break;
        case 3: if (m == 8) return;                                             /* pref (0xE0000000 : file d'écriture) */
            if (m == 9 || m == 10 || m == 11) return;                           /* ocbi, ocbp, ocbwb */
            if (m == 12) { wr(c, r[n], r[0], 4); return; } break;               /* movca.l */
        case 4: wr(c, r[n] + r[0], r[m], 1); return;
        case 5: wr(c, r[n] + r[0], r[m], 2); return;
        case 6: wr(c, r[n] + r[0], r[m], 4); return;
        case 7: c->macl = r[n] * r[m]; return;
        case 8: switch (op) { case 0x0008: setT(c, 0); return; case 0x0018: setT(c, 1); return;
            case 0x0028: c->mach = c->macl = 0; return; case 0x0048: c->sr &= ~2u; return; case 0x0058: c->sr |= 2; return; } break;
        case 9: if (op == 0x0009) return; if (op == 0x0019) { c->sr &= ~0x301u; return; }
            if (m == 2) { r[n] = T; return; } break;
        case 10: switch (m) { case 0: r[n] = c->mach; return; case 1: r[n] = c->macl; return; case 2: r[n] = c->pr; return;
            case 3: r[n] = c->sgr; return; case 5: r[n] = c->fpul; return; case 6: r[n] = c->fpscr; return; case 15: r[n] = c->dbr; return; } break;
        case 12: v = rd(c, r[m] + r[0], 1); if (!c->outcome) r[n] = (s32)(int8_t)v; return;
        case 13: v = rd(c, r[m] + r[0], 2); if (!c->outcome) r[n] = (s32)(int16_t)v; return;
        case 14: v = rd(c, r[m] + r[0], 4); if (!c->outcome) r[n] = v; return;
        case 15: { s64 x = (s32)rd(c, r[n], 4); r[n] += 4; s64 y = (s32)rd(c, r[m], 4); r[m] += 4;
            s64 acc = (s64)((u64)c->mach << 32 | c->macl) + x * y;
            if (c->sr & 2) { if (acc < -(1LL << 47)) acc = -(1LL << 47); if (acc > (1LL << 47) - 1) acc = (1LL << 47) - 1; }
            c->mach = (u64)acc >> 32; c->macl = (u32)acc; return; }
        } break;
    case 1: wr(c, r[n] + d * 4, r[m], 4); return;
    case 2:
        switch (d) {
        case 0: wr(c, r[n], r[m], 1); return; case 1: wr(c, r[n], r[m], 2); return; case 2: wr(c, r[n], r[m], 4); return;
        case 4: wr(c, r[n] - 1, r[m], 1); if (!c->outcome) r[n] -= 1; return;
        case 5: wr(c, r[n] - 2, r[m], 2); if (!c->outcome) r[n] -= 2; return;
        case 6: wr(c, r[n] - 4, r[m], 4); if (!c->outcome) r[n] -= 4; return;
        case 7: { u32 q = r[n] >> 31, mm = r[m] >> 31; c->sr = (c->sr & ~0x301u) | q << 8 | mm << 9 | (q ^ mm); return; }
        case 8: setT(c, !(r[n] & r[m])); return; case 9: r[n] &= r[m]; return; case 10: r[n] ^= r[m]; return; case 11: r[n] |= r[m]; return;
        case 12: v = r[n] ^ r[m]; setT(c, !(v & 0xFF) || !(v & 0xFF00) || !(v & 0xFF0000) || !(v & 0xFF000000)); return;
        case 13: r[n] = r[m] << 16 | r[n] >> 16; return;
        case 14: c->macl = (u32)(u16)r[n] * (u16)r[m]; return;
        case 15: c->macl = (s32)(int16_t)r[n] * (int16_t)r[m]; return;
        } break;
    case 3:
        switch (d) {
        case 0: setT(c, r[n] == r[m]); return; case 2: setT(c, r[n] >= r[m]); return; case 3: setT(c, (s32)r[n] >= (s32)r[m]); return;
        case 4: div1(c, &r[n], r[m]); return;
        case 5: { u64 x = (u64)r[n] * r[m]; c->mach = x >> 32; c->macl = x; return; }
        case 6: setT(c, r[n] > r[m]); return; case 7: setT(c, (s32)r[n] > (s32)r[m]); return;
        case 8: r[n] -= r[m]; return;
        case 10: { u64 x = (u64)r[n] - r[m] - T; r[n] = x; setT(c, x >> 32 & 1); return; }
        case 11: { s64 x = (s64)(s32)r[n] - (s32)r[m]; r[n] = x; setT(c, x != (s32)x); return; }
        case 12: r[n] += r[m]; return;
        case 13: { s64 x = (s64)(s32)r[n] * (s32)r[m]; c->mach = (u64)x >> 32; c->macl = x; return; }
        case 14: { u64 x = (u64)r[n] + r[m] + T; r[n] = x; setT(c, x >> 32 & 1); return; }
        case 15: { s64 x = (s64)(s32)r[n] + (s32)r[m]; r[n] = x; setT(c, x != (s32)x); return; }
        } break;
    case 4:
        if (d == 12) { s32 s = r[m]; r[n] = s >= 0 ? r[n] << (s & 31) : (s & 31) ? (u32)((s32)r[n] >> (32 - (s & 31))) : (u32)((s32)r[n] >> 31); return; }
        if (d == 13) { s32 s = r[m]; r[n] = s >= 0 ? r[n] << (s & 31) : (s & 31) ? r[n] >> (32 - (s & 31)) : 0; return; }
        if (d == 15) { s32 x = (int16_t)rd(c, r[n], 2); r[n] += 2; s32 y = (int16_t)rd(c, r[m], 2); r[m] += 2;
            if (c->sr & 2) { s64 s = (s64)(s32)c->macl + (s64)x * y; if (s != (s32)s) { c->mach |= 1; s = s < 0 ? (s32)0x80000000 : 0x7FFFFFFF; } c->macl = s; }
            else { s64 acc = (s64)((u64)c->mach << 32 | c->macl) + (s64)x * y; c->mach = (u64)acc >> 32; c->macl = (u32)acc; } return; }
        switch (i8) {
        case 0x00: case 0x20: setT(c, r[n] >> 31); r[n] <<= 1; return;
        case 0x10: r[n]--; setT(c, !r[n]); return;
        case 0x01: setT(c, r[n] & 1); r[n] >>= 1; return;
        case 0x21: setT(c, r[n] & 1); r[n] = (s32)r[n] >> 1; return;
        case 0x11: setT(c, (s32)r[n] >= 0); return; case 0x15: setT(c, (s32)r[n] > 0); return;
        case 0x04: setT(c, r[n] >> 31); r[n] = r[n] << 1 | r[n] >> 31; return;
        case 0x05: setT(c, r[n] & 1); r[n] = r[n] >> 1 | r[n] << 31; return;
        case 0x24: v = r[n] >> 31; r[n] = r[n] << 1 | T; setT(c, v); return;
        case 0x25: v = r[n] & 1; r[n] = r[n] >> 1 | (u32)T << 31; setT(c, v); return;
        case 0x08: r[n] <<= 2; return; case 0x18: r[n] <<= 8; return; case 0x28: r[n] <<= 16; return;
        case 0x09: r[n] >>= 2; return; case 0x19: r[n] >>= 8; return; case 0x29: r[n] >>= 16; return;
        case 0x1B: v = rd(c, r[n], 1); wr(c, r[n], v | 0x80, 1); if (!c->outcome) setT(c, !v); return;
        }
        if (d == 2 || d == 3) {
            if (d == 2) switch (m) { case 0: v = c->mach; break; case 1: v = c->macl; break; case 2: v = c->pr; break;
                case 3: v = c->sgr; break; case 5: v = c->fpul; break; case 6: v = c->fpscr; break; case 15: v = c->dbr; break; default: goto ill; }
            else switch (m) { case 0: v = c->sr; break; case 1: v = c->gbr; break; case 2: v = c->vbr; break; case 3: v = c->ssr; break;
                case 4: v = c->spc; break; default: if (m < 8) goto ill; v = c->bank[m - 8]; }
            wr(c, r[n] - 4, v, 4); if (!c->outcome) r[n] -= 4; return;
        }
        if (d == 6 || d == 7 || d == 10 || d == 14) {
            if (d < 8) { v = rd(c, r[n], 4); if (c->outcome) return; } else v = r[n];
            if (d == 6 || d == 10) switch (m) { case 0: c->mach = v; break; case 1: c->macl = v; break; case 2: c->pr = v; break;
                case 5: c->fpul = v; break; case 6: set_fpscr(c, v); break; case 15: c->dbr = v; break; default: goto ill; }
            else switch (m) { case 0: c->sr = v & 0x700083F3; break; case 1: c->gbr = v; break; case 2: c->vbr = v; break; case 3: c->ssr = v; break;
                case 4: c->spc = v; break; default: if (m < 8) goto ill; c->bank[m - 8] = v; }
            if (d < 8) r[n] += 4;
            return;
        }
        break;
    case 5: v = rd(c, r[m] + d * 4, 4); if (!c->outcome) r[n] = v; return;
    case 6:
        switch (d) {
        case 0: v = rd(c, r[m], 1); if (!c->outcome) r[n] = (s32)(int8_t)v; return;
        case 1: v = rd(c, r[m], 2); if (!c->outcome) r[n] = (s32)(int16_t)v; return;
        case 2: v = rd(c, r[m], 4); if (!c->outcome) r[n] = v; return;
        case 3: r[n] = r[m]; return;
        case 4: v = rd(c, r[m], 1); if (c->outcome) return; if (n != m) r[m] += 1; r[n] = (s32)(int8_t)v; return;
        case 5: v = rd(c, r[m], 2); if (c->outcome) return; if (n != m) r[m] += 2; r[n] = (s32)(int16_t)v; return;
        case 6: v = rd(c, r[m], 4); if (c->outcome) return; if (n != m) r[m] += 4; r[n] = v; return;
        case 7: r[n] = ~r[m]; return;
        case 8: r[n] = (r[m] & 0xFFFF0000) | (r[m] & 255) << 8 | (r[m] >> 8 & 255); return;
        case 9: r[n] = r[m] << 16 | r[m] >> 16; return;
        case 10: { u64 x = 0ull - r[m] - T; r[n] = x; setT(c, x >> 32 & 1); return; }
        case 11: r[n] = -r[m]; return;
        case 12: r[n] = r[m] & 255; return; case 13: r[n] = r[m] & 65535; return;
        case 14: r[n] = (s32)(int8_t)r[m]; return; case 15: r[n] = (s32)(int16_t)r[m]; return;
        } break;
    case 7: r[n] += si; return;
    case 8:
        switch (n) {
        case 0: wr(c, r[m] + d, r[0], 1); return; case 1: wr(c, r[m] + d * 2, r[0], 2); return;
        case 4: v = rd(c, r[m] + d, 1); if (!c->outcome) r[0] = (s32)(int8_t)v; return;
        case 5: v = rd(c, r[m] + d * 2, 2); if (!c->outcome) r[0] = (s32)(int16_t)v; return;
        case 8: setT(c, r[0] == (u32)si); return;
        } break;
    case 9: r[n] = (s32)(int16_t)rd(c, pc + 4 + i8 * 2, 2); return;
    case 12:
        a = c->gbr;
        switch (n) {
        case 0: wr(c, a + i8, r[0], 1); return; case 1: wr(c, a + i8 * 2, r[0], 2); return; case 2: wr(c, a + i8 * 4, r[0], 4); return;
        case 3: stop(c, TRAP, pc); return;
        case 4: r[0] = (s32)(int8_t)rd(c, a + i8, 1); return; case 5: r[0] = (s32)(int16_t)rd(c, a + i8 * 2, 2); return;
        case 6: r[0] = rd(c, a + i8 * 4, 4); return;
        case 7: r[0] = (pc & ~3u) + 4 + i8 * 4; return;
        case 8: setT(c, !(r[0] & i8)); return; case 9: r[0] &= i8; return; case 10: r[0] ^= i8; return; case 11: r[0] |= i8; return;
        case 12: setT(c, !(rd(c, a + r[0], 1) & i8)); return;
        case 13: wr(c, a + r[0], rd(c, a + r[0], 1) & i8, 1); return;
        case 14: wr(c, a + r[0], rd(c, a + r[0], 1) ^ i8, 1); return;
        case 15: wr(c, a + r[0], rd(c, a + r[0], 1) | i8, 1); return;
        } break;
    case 13: r[n] = rd(c, (pc & ~3u) + 4 + i8 * 4, 4); return;
    case 14: r[n] = si; return;
    case 15: fpu(c, op); return;
    }
ill: stop(c, ILLEGAL, pc);
}

static u32 fetch(Cpu *c, u32 pc) {
    s64 o = off(pc);
    if (o < 0 || (pc & 1)) return bad(c, pc), 9;
    if (o < RAM_SIZE) { c->cover[o >> 1] = 1; c->seen[c->mark[o >> 2]] = 1; }
    u16 v; memcpy(&v, c->ram + o, 2);
#ifdef PROFIL
    c->la = o < RAM_SIZE ? o >> 1 : 0; c->n[c->la]++;
    paye(c, (v & 0xF00F) == 0xF003 || (v & 0xF0FF) == 0xF06D ? 11 : 1);            /* fdiv, fsqrt */
    cache(c, pc, c->itag, 256);
#endif
    return v;
}

static void ombre(Cpu *c);

static void loop(Cpu *c, u32 limit) {
    u32 *r = c->r;
    while (!c->outcome) {
        u32 pc = c->pc, op, n, to, link = 0, slot = 1;
        if (pc == STOP) { c->outcome = RET; c->where = STOP; return; }
        if (c->steps++ >= limit) { stop(c, LIMIT, pc); return; }
        op = fetch(c, pc); n = op >> 8 & 15;
        if (c->outcome) return;
        switch (op >> 12) {
        case 0: if ((op & 0xFF) == 0x03) { to = pc + 4 + r[n]; link = 1; break; }
                if ((op & 0xFF) == 0x23) { to = pc + 4 + r[n]; break; }
                if (op == 0x000B) { to = c->pr; break; }
                if (op == 0x002B || op == 0x001B) { stop(c, TRAP, pc); return; }
                goto plain;
        case 4: if ((op & 0xFF) == 0x0B) { to = r[n]; link = 1; break; }
                if ((op & 0xFF) == 0x2B) { to = r[n]; break; }
                goto plain;
        case 8: { if (n != 9 && n != 11 && n != 13 && n != 15) goto plain;
                  int take = (n == 9 || n == 13) ? T : !T;
                  to = pc + 4 + 2 * (s32)(int8_t)(op & 255);
                  if (n < 12) { c->pc = take ? to : pc + 2; continue; }
                  if (!take) to = pc + 4;
                  break; }
        case 10: to = pc + 4 + 2 * ((s32)(op << 20) >> 20); break;
        case 11: to = pc + 4 + 2 * ((s32)(op << 20) >> 20); link = 1; break;
        default: plain: exec(c, pc, op); if (!c->outcome) c->pc = pc + 2; continue;
        }
        if (link) c->pr = pc + 4;
        if (slot) { u32 s = fetch(c, pc + 2), h = s >> 12;                      /* créneau : jamais un branchement */
            if ((h == 10 || h == 11) || (h == 8 && (s >> 8 & 9) == 9) || (h == 4 && ((s & 0xDF) == 0x0B)) || s == 0x000B
                || (h == 0 && (s & 0xDF) == 0x03)) { stop(c, ILLEGAL, pc + 2); return; }
            if (!c->outcome) { c->steps++; exec(c, pc + 2, s); } }
        if (c->outcome) return;
        PROF(paye(c, 1); if (link) entre(c, to, pc + 4); else if (op == 0x000B) sort(c, to));
        if (to == c->watch) c->watch_hits++;
        if (c->om.at && to == c->om.at && link && !c->om.on) { ombre(c); if (c->outcome) return; }
        s64 o = off(to);
        if (c->nstub && o >= 0 && o < RAM_SIZE && c->stubmap[o / PAGE])
            for (u32 k = 0; k < c->nstub; k++) if (c->stub[k].at == to) {
                if (c->nlog < MAXLOG) { u32 *l = c->log[c->nlog]; l[0] = k; memcpy(l + 1, r + 4, 16); }
                c->nlog++; c->stub[k].hits++; r[0] = c->stub[k].ret; to = c->pr; break; }
        c->pc = to;
    }
}

/* ---- ombre : à chaque appel de at, at et alt partent du même état ; leurs effets doivent être les mêmes ---- */
typedef struct { u32 r[16], bank[8], pr, mach, macl, gbr, vbr, ssr, spc, sgr, dbr, sr, fpscr, fpul, pc, fr[16], xf[16], hwhash, hwn, steps; } Regs;
static void garde(Cpu *c, Regs *g) { memcpy(g, c, offsetof(Regs, fr)); memcpy(g->fr, c->fr.i, 64); memcpy(g->xf, c->xf.i, 64); g->hwhash = c->hwhash; g->hwn = c->hwn; g->steps = c->steps; }
static void rends(Cpu *c, const Regs *g) { memcpy(c, g, offsetof(Regs, fr)); memcpy(c->fr.i, g->fr, 64); memcpy(c->xf.i, g->xf, 64); c->hwhash = g->hwhash; c->hwn = g->hwn; c->steps = g->steps; fpmode(c); }
static void defais(Cpu *c, u32 de) { Ombre *m = &c->om; while (m->nlog > de) { Ecrit *e = &m->log[--m->nlog]; memcpy(c->ram + e->o, &e->old, e->n); } }
static u32 hasard(Ombre *m) { m->graine ^= m->graine << 13; m->graine ^= m->graine >> 17; m->graine ^= m->graine << 5; return m->graine; }
static u32 essai(Cpu *c, u32 fn, const Regs *e, Regs *s) {   /* joue fn depuis e ; sortie dans s ; rend l'issue */
    u32 why;
    rends(c, e); c->pr = STOP; c->pc = fn; c->steps = 0;
    loop(c, 5000000);
    why = c->outcome; c->outcome = 0; garde(c, s);
    return why;
}
static int ignore(Cpu *c, u32 o, u32 sp) {
    u32 a = o < RAM_SIZE ? 0x8C000000 + o : ARENA + (o - RAM_SIZE);
    if (a < sp && a >= sp - 0x8000) return 1;                /* pile morte de la fonction */
    for (u32 i = 0; i < c->om.nign; i++) if (a >= c->om.ign[i][0] && a < c->om.ign[i][1]) return 1;
    return 0;
}
static void ecart(Cpu *c, const Regs *e, u32 raison, u32 ou, u32 a, u32 b) {
    u32 *p = c->om.premier;
    if (!c->om.ecarts++) { p[0] = raison; p[1] = ou; p[2] = a; p[3] = b; memcpy(p + 4, e->r, 64); memcpy(p + 20, e->fr, 64); }
}
static void compare(Cpu *c, const Regs *e) {
    Ombre *m = &c->om; Regs a, b; u32 de = m->nlog, na, avant = m->ecarts, ia, ib;
    m->cas++;
    ia = essai(c, m->at, e, &a);
    na = m->nlog - de;
    Ecrit *A = malloc((na + 1) * sizeof *A);
    for (u32 i = 0; i < na; i++) { A[i] = m->log[de + i]; memcpy(&A[i].fin, c->ram + A[i].o, A[i].n); }
    defais(c, de);
    ib = essai(c, m->alt, e, &b);
    if (ia != ib) ecart(c, e, 1, 0, ia, ib);
    for (u32 i = 0; i < na && m->ecarts == avant; i++)                       /* ce que at a écrit, alt l'a aussi */
        if (memcmp(c->ram + A[i].o, &A[i].fin, A[i].n) && !ignore(c, A[i].o, e->r[15])) { u32 v = 0; memcpy(&v, c->ram + A[i].o, A[i].n); ecart(c, e, 2, A[i].o, A[i].fin, v); }
    u32 nb = m->nlog - de; Ecrit *B = malloc((nb + 1) * sizeof *B);
    for (u32 i = 0; i < nb; i++) { B[i] = m->log[de + i]; memcpy(&B[i].fin, c->ram + B[i].o, B[i].n); }
    defais(c, de);
    for (u32 i = 0; i < na; i++) { note(c, A[i].o, A[i].n); memcpy(c->ram + A[i].o, &A[i].fin, A[i].n); }
    for (u32 i = 0; i < nb && m->ecarts == avant; i++)                       /* et alt n'a rien écrit d'autre */
        if (memcmp(c->ram + B[i].o, &B[i].fin, B[i].n) && !ignore(c, B[i].o, e->r[15])) { u32 v = 0; memcpy(&v, c->ram + B[i].o, B[i].n); ecart(c, e, 3, B[i].o, v, B[i].fin); }
    defais(c, de);
    free(A); free(B);
    if (m->ecarts == avant && (m->ret & 1) && a.r[0] != b.r[0]) ecart(c, e, 4, 0, a.r[0], b.r[0]);
    if (m->ecarts == avant && (m->ret & 2) && a.fr[0] != b.fr[0]) ecart(c, e, 5, 0, a.fr[0], b.fr[0]);
    for (u32 i = 8; i < 16 && m->ecarts == avant; i++) if (b.r[i] != a.r[i]) ecart(c, e, 6, i, a.r[i], b.r[i]);
    for (u32 i = 12; i < 16 && m->ecarts == avant; i++) if (b.fr[i] != a.fr[i]) ecart(c, e, 7, i, a.fr[i], b.fr[i]);
    if (m->ecarts == avant && a.fpscr != b.fpscr) ecart(c, e, 8, 0, a.fpscr, b.fpscr);
    if (m->ecarts == avant && (a.hwhash != b.hwhash || a.hwn != b.hwn)) ecart(c, e, 9, 0, a.hwhash, b.hwhash);
}
static void ombre(Cpu *c) {                                  /* après les essais, l'appel d'origine se déroule normalement */
    Ombre *m = &c->om; Regs e; u32 wh = c->watch_hits, nl = c->nlog;
    garde(c, &e); m->on = 1; m->nlog = 0;
    compare(c, &e);
    for (u32 t = 0; t < m->tours && !c->outcome; t++) {
        Regs v = e;
        for (u32 k = 0; k < m->nbruit; k++) if (!m->bruit[k].n) v.r[m->bruit[k].reg] ^= hasard(m) & m->bruit[k].off;
        rends(c, &e);
        for (u32 k = 0; k < m->nbruit; k++) {
            Bruit *b = &m->bruit[k]; u32 grille = hasard(m) & 3;
            for (u32 i = 0; i < b->n; i++) {
                u32 a = e.r[b->reg] + b->off + 4 * i; float f;
                s64 o = off(a); if (o < 0 || (a & 3)) continue;
                memcpy(&f, c->ram + o, 4);
                f += b->amp * ((s32)hasard(m) / 2147483648.0f);
                if (!grille) f = nearbyintf(f / 5) * 5;        /* une fois sur quatre : sur la grille, donc au bord des polygones */
                u32 v; memcpy(&v, &f, 4); wr(c, a, v, 4);
            }
        }
        compare(c, &v); defais(c, 0);
    }
    defais(c, 0); rends(c, &e); m->on = 0; c->watch_hits = wh; c->nlog = nl;
}

/* ---- interface (ctypes) ---- */
void sh4_shadow(Cpu *c, u32 at, u32 alt, u32 ret, u32 tours, u32 graine, const Bruit *b, u32 nb, const u32 *ign, u32 ni) {
    Ombre *m = &c->om;
    m->at = at; m->alt = alt; m->ret = ret; m->tours = tours; m->graine = graine ? graine : 1; m->cas = m->ecarts = 0;
    m->nbruit = nb < 8 ? nb : 8; memcpy(m->bruit, b, m->nbruit * sizeof *b);
    m->nign = ni < 8 ? ni : 8; memcpy(m->ign, ign, m->nign * 8);
}
void sh4_shadow_result(Cpu *c, u32 *out) { out[0] = c->om.cas; out[1] = c->om.ecarts; memcpy(out + 2, c->om.premier, sizeof c->om.premier); }
/* deux machines : octets de RAM différents, hors des plages ign ; rend leur nombre, les premières adresses dans out */
u32 sh4_diff(Cpu *a, Cpu *b, u32 *out, u32 max, const u32 *ign, u32 ni) {
    u32 n = 0;
    for (u32 p = 0; p < RAM_SIZE / PAGE; p++) {
        if (!(a->isdirty[p] | b->isdirty[p]) || !memcmp(a->ram + p * PAGE, b->ram + p * PAGE, PAGE)) continue;
        for (u32 o = p * PAGE; o < (p + 1) * PAGE; o++) if (a->ram[o] != b->ram[o]) {
            u32 ad = 0x8C000000 + o, k = 0;
            while (k < ni && !(ad >= ign[2 * k] && ad < ign[2 * k + 1])) k++;
            if (k < ni) continue;
            if (n < max) out[n] = ad;
            n++; }
    }
    return n;
}
#ifdef PROFIL
u64 sh4_cost(Cpu *c) { return c->cout; }
void sh4_prof_clear(Cpu *c) { memset(c->propre, 0, sizeof c->propre); memset(c->cumul, 0, sizeof c->cumul); memset(c->n, 0, sizeof c->n); memset(c->defauts, 0, sizeof c->defauts); memset(c->appels, 0, sizeof c->appels); memset(c->pile, 0, sizeof c->pile); c->np = 0; c->cout = 0; }
void sh4_prof(Cpu *c, const void **t) { t[0] = c->propre; t[1] = c->cumul; t[2] = c->n; t[3] = c->defauts; t[4] = c->appels; }
#endif
Cpu *sh4_new(const u8 *ram) {
    Cpu *c = calloc(1, sizeof *c);
    c->ram = calloc(1, RAM_SIZE + ARENA_SIZE); c->base = calloc(1, RAM_SIZE + ARENA_SIZE); c->cover = calloc(1, RAM_SIZE / 2); c->mark = calloc(1, RAM_SIZE / 4);
    memcpy(c->ram, ram, RAM_SIZE); memcpy(c->base, ram, RAM_SIZE);
    return c;
}
void sh4_free(Cpu *c) { free(c->ram); free(c->base); free(c->cover); free(c->mark); free(c->om.log); free(c); }
/* change la mémoire de départ */
int sh4_poke(Cpu *c, u32 a, const u8 *b, u32 n) {
    s64 o = off(a);
    if (o < 0 || o + n > RAM_SIZE + ARENA_SIZE) return 0;
    memcpy(c->ram + o, b, n); memcpy(c->base + o, b, n); return 1;
}
int sh4_peek(Cpu *c, u32 a, u8 *b, u32 n) {
    s64 o = off(a);
    if (o < 0 || o + n > RAM_SIZE + ARENA_SIZE) return 0;
    memcpy(b, c->ram + o, n); return 1;
}
void sh4_stubs(Cpu *c, const u32 *at, const u32 *ret, u32 n) {
    memset(c->stubmap, 0, sizeof c->stubmap);
    c->nstub = n < MAXSTUB ? n : MAXSTUB;
    for (u32 k = 0; k < c->nstub; k++) { c->stub[k].at = at[k]; c->stub[k].ret = ret[k]; c->stub[k].hits = 0;
        s64 o = off(at[k]); if (o >= 0 && o < RAM_SIZE) c->stubmap[o / PAGE] = 1; }
}
void sh4_mark(Cpu *c, u32 a, u32 n, u32 id) { s64 o = off(a); if (o >= 0 && o + n <= RAM_SIZE) for (u32 i = o >> 2; i <= (o + n - 1) >> 2; i++) c->mark[i] = id; }
const u8 *sh4_seen(Cpu *c) { return c->seen; }
void sh4_approx(Cpu *c, u32 on) { c->approx = on; }
void sh4_hardware(Cpu *c, u32 on) { c->hw = on; }
void sh4_watch(Cpu *c, u32 a) { c->watch = a; }
/* regs : r0..r15, fr0..fr15, fpscr en entrée ; les mêmes en sortie, puis issue, adresse, pas, appels suivis, talons */
void sh4_run(Cpu *c, u32 pc, u32 *regs, u32 limit, int chained) {
    u32 keep = _mm_getcsr();
    memcpy(c->r, regs, 64); memcpy(c->fr.i, regs + 16, 64);
    if (!chained) { memset(c->xf.i, 0, 64); memset(c->bank, 0, 32); c->nlog = 0; c->watch_hits = 0;
        c->mach = c->macl = c->gbr = c->vbr = c->fpul = c->ssr = c->spc = 0; }
    if (!chained) { memset(c->seen, 0, sizeof c->seen); c->hwhash = c->hwn = 0; }
    c->sr = 0x40000000; c->fpscr = regs[32]; fpmode(c);
    c->pr = STOP; c->pc = pc; c->outcome = 0; c->steps = 0; c->where = 0;
    loop(c, limit);
    _mm_setcsr(keep);
    memcpy(regs, c->r, 64); memcpy(regs + 16, c->fr.i, 64);
    regs[32] = c->fpscr; regs[33] = c->outcome; regs[34] = c->where; regs[35] = c->steps; regs[36] = c->watch_hits; regs[37] = c->nlog;
    regs[38] = c->mach; regs[39] = c->macl; regs[40] = c->sr; regs[41] = c->fpul; regs[42] = c->pc;
    memcpy(regs + 43, c->xf.i, 64); regs[59] = c->hwn; regs[60] = c->hwhash;
}
const u32 *sh4_log(Cpu *c) { return &c->log[0][0]; }
static int cmp(const void *a, const void *b) { u32 x = *(const u32 *)a, y = *(const u32 *)b; return (x > y) - (x < y); }
/* octets changés, hors [lo, hi[ : paires (adresse, valeur), triées ; rend leur nombre (même au-delà de max) */
u32 sh4_writes(Cpu *c, u32 *out, u32 max, u32 lo, u32 hi) {
    u32 n = 0;
    qsort(c->dirty, c->ndirty, 4, cmp);
    for (u32 k = 0; k < c->ndirty; k++) {
        u32 o = c->dirty[k] * PAGE;
        if (!memcmp(c->ram + o, c->base + o, PAGE)) continue;
        for (u32 i = o; i < o + PAGE; i++) if (c->ram[i] != c->base[i]) {
            u32 a = i < RAM_SIZE ? 0x8C000000 + i : ARENA + (i - RAM_SIZE);
            if (a >= lo && a < hi) continue;
            if (n < max) { out[2 * n] = a; out[2 * n + 1] = c->ram[i]; }
            n++; }
    }
    return n;
}
void sh4_reset(Cpu *c) {
    for (u32 k = 0; k < c->ndirty; k++) { u32 o = c->dirty[k] * PAGE; memcpy(c->ram + o, c->base + o, PAGE); c->isdirty[c->dirty[k]] = 0; }
    c->ndirty = 0;
}
void sh4_keep(Cpu *c) {               /* l'état présent devient l'état de départ */
    for (u32 k = 0; k < c->ndirty; k++) { u32 o = c->dirty[k] * PAGE; memcpy(c->base + o, c->ram + o, PAGE); c->isdirty[c->dirty[k]] = 0; }
    c->ndirty = 0;
}
const u8 *sh4_cover(Cpu *c) { return c->cover; }
void sh4_cover_clear(Cpu *c, u32 a, u32 n) { s64 o = off(a); if (o >= 0 && o + n <= RAM_SIZE) memset(c->cover + (o >> 1), 0, n >> 1); }
