// Phase 174, lot A (docs/dc/288-gol-dragon.md) : essai de goldragon.cpp et goldragon_fx.cpp sous qemu-sh4, sans le jeu.
// tools/dc/enemy174.py --selftest compile ce fichier avec les sources du lot (mwshc), les lie à 0x10001000 et lance le
// tout, deux fois : avec de fausses tables (écrites ici), puis SELFTEST_DC (bp_dc.cpp : replis). convert le lance une
// troisième fois avec SELFTEST_REAL et gc_data174.cpp, hors du dépôt : les combats simulés prennent les vrais paramètres.
// Les fonctions du jeu sont des bouchons : ceux de ce fichier imitent le jeu (motions, arbre d'objets, profils de
// vitesse, fondu, cibles et liste d'identifiants d'après l'exécutable DC ; matrices réduites à leur translation) ou
// notent leurs arguments ; les autres ne font rien.
// Ce qui n'est pas essayé : la vraie arène, les vraies collisions, le vrai dessin, le son, la mémoire du jeu.
// Pas dans le manifeste : ce n'est pas une source de l'extension.
// @cases 50
// @flags -O4
#include "include/enemy174.h"
#include "include/goldragon.h"

extern "C" {

// ---- globales du jeu ---------------------------------------------------------------------------
struct THeap { long f; };
struct WindowCtrl { char _pad_0000[0x20]; unsigned long block_flags; };
struct LightParams { Vec3f dir, vec; float specular, diffuse, ambient; };
struct DemoState { char kind, flag; unsigned short flags; };
struct DemoCam { char kind, flag; short f_02; float f_04, f_08; };
struct CameraCtrl { char _pad_0000[0x90]; Vec3f eye; char _pad_009C[0xE0 - 0x9C]; GdEnemy *player; };
struct FloorPoly { Vec3f point, normal; };
struct FloorHit { unsigned long attr; FloorPoly *poly; };
struct ProbeFlags { float push; unsigned long flags; };
static THeap heap0;
THeap *obj_heap = &heap0;
static GdObj root01, root04, root07;
void *tl_01 = &root01, *tl_04 = &root04;
static WindowCtrl window0;
WindowCtrl *window_ctrl = &window0;
static GdObj radar0;
GdObj *rader_map_core = &radar0;
static GdState states[16];
GdState *map_enemy_states = states;
LightParams light_params_8C428D80;
void *light_cnk_simple;
static CameraCtrl camera0;
CameraCtrl *camera_ctrl = &camera0;
unsigned long _nj_control_3d_flag_ = 0x401;
unsigned long difficulty = 0;
static unsigned long dc_ptcl[0x180 * EXT174_PTCL_WORDS];
unsigned long *particle_entries = dc_ptcl;
static GdEnemy player;
void *TObjEneDD_ST_vtable[2 + 110];
void *TObjEneDD_Damage_vtable[2 + 18];
void *TObject_vtable[2 + 5];

extern long ext174_arena_calls;
extern float ext174_arena_last[3];

static unsigned long table[4 * EXT174_BP_WORDS];
#define ATTACK(n) (table + 9 + (n) * 12)
#define MOVE(n) (table + 77 + (n) * 12)
#if !defined SELFTEST_REAL && !defined SELFTEST_DC
static unsigned long particles[EXT174_PTCL_N * EXT174_PTCL_WORDS];
extern const unsigned long *const ext174_bp_table = table;
extern const unsigned long *const ext174_ptcl_table = particles;
#endif

void stub_generic(void) {}

// divisions entières de la bibliothèque (8C18ECD0 __l_divs, __l_mods) : r4 / r5, sans '/' ni '%'
static unsigned long udiv(unsigned long a, unsigned long b, unsigned long *rem) {
    unsigned long q = 0, r = 0;
    for (long i = 31; i >= 0; i--) {
        r = r << 1 | (a >> i & 1);
        if (r >= b) {
            r -= b;
            q |= 1UL << i;
        }
    }
    *rem = r;
    return q;
}
long _l_divs(long a, long b) {
    unsigned long r, q = udiv(a < 0 ? -a : a, b < 0 ? -b : b, &r);
    return (a < 0) != (b < 0) ? -(long)q : (long)q;
}
long _l_mods(long a, long b) {
    unsigned long r;
    udiv(a < 0 ? -a : a, b < 0 ? -b : b, &r);
    return a < 0 ? -(long)r : (long)r;
}


// ---- mémoire : cases de 0x200, plus quelques grandes -------------------------------------------
static char slots[1024][0x200], big[80][0x1000];
static char used[1024], big_used[80];
static long live, live_max, bad_free;
static unsigned long bytes, bytes_max;              // tas du jeu : objets du lot, sans le BML
static unsigned short slot_size[1024], big_size[80];
static void *take(unsigned long n) {
    long i;
    char *p = 0;
    if (n > 0x200) {
        for (i = 0; i < 80 && big_used[i]; i++)
            ;
        if (i < 80 && n <= 0x1000) {
            big_used[i] = 1;
            big_size[i] = (unsigned short)n;
            p = big[i];
        }
    } else {
        for (i = 0; i < 1024 && used[i]; i++)
            ;
        if (i < 1024) {
            used[i] = 1;
            slot_size[i] = (unsigned short)n;
            p = slots[i];
        }
    }
    if (p == 0)
        return 0;
    for (unsigned long k = 0; k < n; k++)
        p[k] = 0x5A;                                // mémoire sale : un champ oublié se voit
    if (++live > live_max)
        live_max = live;
    if ((bytes += n) > bytes_max)
        bytes_max = bytes;
    return p;
}
static void give(void *q) {
    char *p = (char *)q, *u;
    long k;
    if (p >= slots[0] && p < slots[0] + sizeof slots)
        u = &used[k = (p - slots[0]) / 0x200], bytes -= slot_size[k];
    else if (p >= big[0] && p < big[0] + sizeof big)
        u = &big_used[k = (p - big[0]) / 0x1000], bytes -= big_size[k];
    else {
        bad_free++;
        return;
    }
    if (!*u)
        bad_free++;
    *u = 0;
    live--;
}
void *THeap_heap_alloc(THeap *h, unsigned long n) { return take(n); }
void THeap_heap_free(THeap *h, void *p) { give(p); }
void *syMalloc_wrap(unsigned long n) { return take(n); }
static void zero(void *p, unsigned long a, unsigned long b) {
    for (; a < b; a++)
        ((char *)p)[a] = 0;
}

// ---- arbre d'objets : +0x08 précédent (en boucle), +0x0C suivant, +0x14 premier enfant ----------------------------------------
typedef void (*Fn)(void *);
typedef void *(*Dtor)(void *, short);
typedef void (*PhaseFn)(void *, long, long);
#define PREV(o) (*(GdObj **)((char *)(o) + 0x08))
#define NEXT(o) (*(GdObj **)((char *)(o) + 0x0C))
#define CHILD(o) (*(GdObj **)((char *)(o) + 0x14))
// comme le jeu (8C0330E4) : le « précédent » du premier enfant est le dernier
static void link(GdObj *o, GdObj *p) {
    GdObj *f = p ? CHILD(p) : 0;
    o->parent = p;
    NEXT(o) = 0;
    if (f) {
        PREV(o) = PREV(f);
        NEXT(PREV(f)) = o;
        PREV(f) = o;
    } else {
        PREV(o) = o;
        if (p)
            CHILD(p) = o;
    }
}
static void unlink(GdObj *o) {
    GdObj *f = o->parent ? CHILD(o->parent) : 0;
    if (f == 0)
        return;
    if (f == o) {
        CHILD(o->parent) = NEXT(o);
        if (NEXT(o))
            PREV(NEXT(o)) = PREV(o);
    } else {
        NEXT(PREV(o)) = NEXT(o);
        PREV(NEXT(o) ? NEXT(o) : f) = PREV(o);
    }
}
void *TObject_ctor(void *o, void *parent) {
    zero(o, 0, 0x20);
    ((GdObj *)o)->vt = TObject_vtable;
    link((GdObj *)o, (GdObj *)parent);
    return o;
}
void *TObject_dtor(void *v, short del) {
    GdObj *o = (GdObj *)v;
    while (CHILD(o))
        ((Dtor)CHILD(o)->vt[2])(CHILD(o), 1);
    unlink(o);
    if (del > 0)
        give(o);
    return o;
}
void TObject_run_tasks(void *v) {
    GdObj *c = CHILD(v), *n;
    for (; c; c = n) {
        if (!(c->flags & 1)) {
            ((Fn)c->vt[2 + 1])(c);
            TObject_run_tasks(c);
        }
        n = NEXT(c);
        if (c->flags & 1)
            ((Dtor)c->vt[2])(c, 1);
    }
}
static long count_children(void *v) {
    long n = 0;
    for (GdObj *c = CHILD(v); c; c = NEXT(c))
        n++;
    return n;
}
void TObject_render_nodes(void *v) {
    for (GdObj *c = CHILD(v); c; c = NEXT(c))
        if (!(c->flags & 0x11))
            ((Fn)c->vt[2 + 2])(c), TObject_render_nodes(c);
}
static long ents;
static GdEnemy *ids[0x20];                          // get_enemy_by_id : 0x1000..0x101F
void *TObjEneDD_ST_ctor(void *o, void *parent) {
    TObject_ctor(o, parent);
    zero(o, 0x20, 0x3DC);
    ((GdEnemy *)o)->phase = 0x41A3;                 // le vrai constructeur laisse la phase telle que le tas la donne
    ents++;
    return o;
}
void *TObjEneDD_ST_dtor(void *o, short del) {
    ents--;
    for (long i = 0; i < 0x20; i++)
        if (ids[i] == o)
            ids[i] = 0;
    return TObject_dtor(o, del);
}
void *get_enemy_by_id(unsigned short id) { return id >= 0x1000 && id < 0x1020 ? ids[id - 0x1000] : 0; }
static long sph_live;
static GdSphere *sphere_new(GdSphere *s, long n) {
    GdSphere *p = (GdSphere *)take(sizeof(GdSphere) * n);
    for (long i = 0; p && i < n; i++)
        p[i] = s[i];
    sph_live++;
    return p;
}
void entity_free_collision_spheres(void *e) {
    if (((GdEnemy *)e)->spheres) {
        give(((GdEnemy *)e)->spheres);
        sph_live--;
    }
    ((GdEnemy *)e)->spheres = 0;
}
void TObjEnemy_setup_collision_spheres(void *e, GdSphere *s, long n) {
    ((GdEnemy *)e)->spheres = sphere_new(s, n);
    ((GdEnemy *)e)->sphere_count = n;
}
void *TObjEneDD_Damage_ctor4(void *o, void *parent, void *owner, GdSphere *s, long n) {
    TObject_ctor(o, parent);
    zero(o, 0x20, 0xE8);
    ((GdTail *)o)->owner = owner;
    ((GdTail *)o)->spheres = sphere_new(s, n);
    ((GdTail *)o)->sphere_count = n;
    return o;
}
void *TObjEneDD_Damage_dtor(void *o, short del) { entity_free_collision_spheres(o); return TObject_dtor(o, del); }

// ---- motions : même suite que TObjMotion DC (8C01C5F0, 8C01C9E8, 8C01C838, 8C01CF68) ; durées du vrai BML --------
static NjMotion mo[16] = { { 0, 129 }, { 0, 169 }, { 0, 14 }, { 0, 27 }, { 0, 14 }, { 0, 80 }, { 0, 80 }, { 0, 80 },
                           { 0, 52 }, { 0, 26 }, { 0, 39 }, { 0, 27 }, { 0, 44 }, { 0, 30 }, { 0, 50 }, { 0, 44 } };
struct Anim {
    char _pad_0000[0xE8];
    unsigned long ctrl, flags;
    short index, loaded;
    long mode;
    float frame, count, speed, def;
    long pending;
    long f_10C;
    GdMotionDef *table;
    MotionEntry *list;
};
static void resolve(Anim *a, long i) {
    a->count = (float)(long)a->list[a->table[i].bml].motion->nb_frame;
    a->flags = a->table[i].flags;
    a->frame = 0.0f;
    a->loaded = (short)i;
}
void TObjMotion_set_motion(void *o, short i) {
    Anim *a = (Anim *)o;
    a->index = i;
    resolve(a, i);
    a->speed = a->table[i].speed;
    a->mode = a->table[i].mode;
    a->ctrl &= ~4;
    a->def = 0.2f;
}
static void change_motion(Anim *a, short i) {
    a->ctrl &= ~0x10;
    resolve(a, i);
    if (a->flags & 0x80000000) {
        a->ctrl &= ~4;
        a->speed = a->table[i].speed;
        a->mode = a->table[i].mode;
        return;
    }
    a->mode = 4;
    a->ctrl |= 6;
    a->pending = a->table[i].mode;
    a->speed = a->def;
}
void TObjMotion_advance_motion(void *o) {
    Anim *a = (Anim *)o;
    a->frame += a->speed;
    a->ctrl &= ~0x2A;
    float last = a->count - 1.0f;
    if (a->index != a->loaded)
        change_motion(a, a->index);
    switch (a->mode) {
    case 1:
        if (a->frame >= a->count)
            a->frame -= a->count;
        break;
    case 2:
        if (a->frame >= last) {
            a->index = a->table[a->index].next;
            change_motion(a, a->index);
        }
        break;
    case 3:
        if (a->frame >= last) {
            a->mode = 5;
            a->frame -= a->speed;
            a->speed = 0.0f;
            a->ctrl |= 0x30;
        }
        break;
    case 4:
        if (a->frame >= 1.0f) {
            a->frame = 0.0f;
            a->speed = a->table[a->index].speed;
            a->mode = a->pending;
            a->ctrl = (a->ctrl & ~4) | 8;
        }
        break;
    }
}
long TObjMotion_frame_reached(void *o, float f) {
    Anim *a = (Anim *)o;
    return !(a->ctrl & 4) && a->index == a->loaded && f < a->frame && a->frame <= f + a->speed;
}

// ---- calcul ------------------------------------------------------------------------------------
static float sq(float x) {
    if (x <= 0.0f)
        return 0.0f;
    float r = x > 1.0f ? x : 1.0f;
    for (long i = 0; i < 40; i++)
        r = 0.5f * (r + x / r);
    return r;
}
float njSin(long a) {
    float s = 1.0f;
    a = (short)a;
    if (a < 0) {
        a = -a;
        s = -1.0f;
    }
    if (a > 0x4000)
        a = 0x8000 - a;
    float x = (float)a * (3.14159265f / 32768.0f), y = x * x;
    return s * x * (1.0f - y / 6.0f * (1.0f - y / 20.0f * (1.0f - y / 42.0f * (1.0f - y / 72.0f))));
}
float njCos(long a) { return njSin(a + 0x4000); }
float atan2f(float y, float x) {
    float ay = y < 0.0f ? -y : y, ax = x < 0.0f ? -x : x, z, r;
    if (ax == 0.0f && ay == 0.0f)
        return 0.0f;
    z = ay < ax ? ay / ax : ax / ay;
    r = z / (1.0f + 0.28f * z * z);
    if (ay >= ax)
        r = 1.5707963f - r;
    if (x < 0.0f)
        r = 3.14159265f - r;
    return y < 0.0f ? -r : r;
}
float njSqrt(float x) { return sq(x); }
float vec3_normalize_safe(Vec3f *v) {
    float d = sq(v->x * v->x + v->y * v->y + v->z * v->z);
    if (d > 0.0f) {
        v->x /= d;
        v->y /= d;
        v->z /= d;
    }
    return d;
}
float vec3_normalize_xz(Vec3f *v) {
    float d = sq(v->x * v->x + v->z * v->z);
    if (d > 0.0f) {
        v->x /= d;
        v->z /= d;
    }
    return d;
}
static long g_rand = -1;                            // valeur imposée, ou -1
static unsigned long seed = 1234567;
long rand(void) {
    if (g_rand >= 0)
        return g_rand;
    seed = seed * 1103515245 + 12345;
    return seed >> 16 & 0x7FFF;
}
void vec3_to_angles_bams(Vec3f *v, long *ax, long *az) { *ax = *az = 0; }
void rotate_point_2d(float *x, float *z, long a) {
    float s = njSin(a), c = njCos(a), t = *x * c + *z * s;
    *z = *z * c - *x * s;
    *x = t;
}
static float absf(float x) { return x < 0.0f ? -x : x; }

float njInvertSqrt(float x) { return 1.0f / sq(x); }
long angle_diff_s16(long a, long b) { return (short)(b - a); }
long angle_approach(long a, long b, long step) {
    long d = (short)(b - a);
    if (d <= step && -step <= d)
        return b & 0xFFFF;
    return (a + (d < 0 ? -step : step)) & 0xFFFF;
}
float chord_to_radius(long a, float step) { return step / (2.0f * njSin(a / 2)); }
struct Accel { float a, d, v, t0, t1, t2, x0, x1, x2; };                     // 8C042CAC
void accel_profile_init(void *q, float a, float d, float dist, float v) {
    Accel *p = (Accel *)q;
    p->a = a;
    p->d = d;
    p->x2 = dist;
    float up = v * v * 0.5f / a, down = -(v * v) * 0.5f / d;
    if (up + down < dist) {
        p->x0 = up;
        p->t0 = v / a;
        p->x1 = dist - down;
        p->t1 = (p->x1 - up) / v + p->t0;
    } else {
        v = sq(a * 2.0f * d * dist / (d - a));
        p->t0 = p->t1 = v / a;
        p->x0 = p->x1 = v * v * 0.5f / a;
    }
    p->v = v;
    p->t2 = p->t1 - v / d;
}
float accel_profile_get_distance(void *q, float t) {
    Accel *p = (Accel *)q;
    if (t < 0.0f)
        return 0.0f;
    if (t < p->t0)
        return p->a * 0.5f * t * t;
    if (t < p->t1)
        return (t - p->t0) * p->v + p->x0;
    if (t < p->t2)
        return p->d * 0.5f * (p->t2 - t) * (p->t2 - t) + p->x2;
    return p->x2;
}
long accel_profile_is_finished(void *q, float t) { return ((Accel *)q)->t2 <= t; }

// ---- matrices réduites à leur translation ------------------------------------------------------------
static Vec3f mstack[16];
static long mp, mp_bad, scales;
static float scale_seen, flat_seen;
void njPushMatrixEx(void) { mstack[mp + 1] = mstack[mp]; if (++mp > 14) mp_bad++; }
void njPopMatrixEx(void) { if (--mp < 0) { mp = 0; mp_bad++; } }
void njUnitMatrix(void *m) { mstack[mp].x = mstack[mp].y = mstack[mp].z = 0.0f; }
void njTranslate(void *m, float x, float y, float z) { mstack[mp].x += x; mstack[mp].y += y; mstack[mp].z += z; }
void njTranslateEx(Vec3f *v) { njTranslate(0, v->x, v->y, v->z); }
void njScale(void *m, float x, float y, float z) {
    scales++;
    if (y < 0.01f)
        flat_seen = y;
    else
        scale_seen = y;
}
void njCalcPoint(void *m, const Vec3f *v, Vec3f *o) {
    float x = v->x + mstack[mp].x, y = v->y + mstack[mp].y, z = v->z + mstack[mp].z;
    o->x = x;
    o->y = y;
    o->z = z;
}
void enemy_camera_calc_point(const Vec3f *p, Vec3f *o) { njCalcPoint(0, p, o); }

// ---- fondu : TMaterialFade DC (8C114DD8 et suivantes), camera_fade_* (8C178490) ------------------------------------
static long fades;
static long f_out(GdFade *f) {
    float v = f->argb[0];
    f->argb[0] = v <= -1.0f ? -1.0f : v - f->speed;
    return v <= -1.0f;
}
static long f_in(GdFade *f) {
    if (f->argb[0] >= 0.0f) {
        f->argb[0] = 0.0f;
        return 1;
    }
    f->argb[0] += f->speed;
    return 0;
}
static long f_visible(GdFade *f) { return f->argb[0] > -1.0f; }
static long f_begin(GdFade *f) { return 0; }
static void *fade_vt[2 + 9] = { 0, 0, 0, 0, 0, 0, (void *)f_out, (void *)f_in, (void *)f_begin, (void *)f_begin, (void *)f_visible };
void *TMaterialFadeAlpha_ctor(GdFade *f) { fades++; f->argb[0] = 0.0f; f->vt = fade_vt; f->shown = 1; return f; }
void *TMaterialFadeAlpha_dtor(GdFade *f, short del) { fades--; return f; }
void camera_fade_update(GdFade *f) {
    float v = f->argb[0] + (f->shown ? 0.04f : -0.04f);
    f->argb[0] = v > 0.0f ? 0.0f : !f->shown && v < -0.7f ? -0.7f : v;
}
void camera_fade_start(GdFade *f) { f->shown = 0; }
void camera_fade_stop(GdFade *f) { f->shown = 1; }
long camera_fade_is_active(GdFade *f) { return f->argb[0] < 0.0f; }

static float stats0[16];
static short max_hp0 = 5000;
// ---- jeu ---------------------------------------------------------------------------------------
static long bml_fail, bml_released, lists, reward, quest, cleared, v81, interaction, cam_mode, demo_fov, origins;
static long quakes, chain, edit, draws, shadows, bp_idx[16], bp_n, vib, adx_n, atk_bad, locks, phase_bad;
static void *strike_list;
static float strike_push;
static long strikes, strike2, strike_owner, tail_hits, damaged, inv, sph_off, hidden, shown_n, markers;
static float strike_power, strike_type, strike_radius;
static const char *adx_last;
static void *cur_attack;
static const BmlDesc174 *desc;
static DemoState demo0;
static DemoCam demo_set;
static Vec3f cam_at, cam_eye;
static NjTexList texlist0;
static long model_mark[3];
static BmlEntry bml_ents[3];
static MotionEntry bml_list[16];
static long se_n[16], ptcl_n[EXT174_PTCL_N], ptcl_live, ptcl_dc;

void TBinModel_load_bml(void *m, long flags, const void *d, long a, long b, long c) {
    desc = (const BmlDesc174 *)d;
    if (bml_fail)
        return;
    ((BinModel *)m)->entry = bml_ents;
    ((BinModel *)m)->motion = bml_list;
}
void TBinModel_release(void *m, long a) { bml_released++; give(m); }
static void *bp_get(long k, unsigned long *p) { bp_idx[bp_n++ & 15] = k; return p; }
void *battle_param_get_stats(long k) { return bp_get(k, table); }
void *battle_param_get_attack_data(long k) { return bp_get(k, ATTACK(k == 0x12 ? 0 : k - 0x13)); }
void *battle_param_get_resist_data(long k) { return bp_get(k, table + 69); }
void *battle_param_get_movement_data(long k) { return bp_get(k, MOVE(k - 0x11)); }
void *IntList_ctor(void *l, long n) { lists++; return l; }
void *IntList_dtor(void *l, short del) { lists--; if (del > 0) give(l); return l; }

void TObjEnemy_call_init_from_enemy_entry(void *o, void *rec) {     // 8C012AA8
    GdEnemy *e = (GdEnemy *)o;
    char *r = (char *)rec;
    e->set_index = *(short *)r;
    e->entity_id = *(unsigned short *)(r + 6);
    e->pos = *(Vec3f *)(r + 0x10);
    e->angle_x = *(long *)(r + 0x1C);
    e->angle_y = *(long *)(r + 0x20);
    e->angle_z = *(long *)(r + 0x24);
    e->room = *(short *)(r + 8);
}
static long id_taken;
void TObjEnemy_init_position(void *o) {                             // 8C059FD0 : inscrit l'ennemi
    GdEnemy *e = (GdEnemy *)o;
    e->effect_pos = e->center = e->pos;
    if (e->entity_id >= 0x1000 && e->entity_id < 0x1020) {
        id_taken += ids[e->entity_id - 0x1000] != 0;
        ids[e->entity_id - 0x1000] = e;
    } else
        id_taken++;
}
void TObjEnemy_init_battle_params(void *o, void *s, void *a, void *r) {
    GdEnemy *e = (GdEnemy *)o;
    if (s) {
        e->stats = stats0;
        e->max_hp = e->current_hp = max_hp0;
    }
    cur_attack = a;
}
void TObjEnemy_reload_battle_params_keep_hp(void *o, void *s, void *a, void *r) { cur_attack = a; }
static long phase_seen[0x40], phase_frames[0x40], last_phase;
void TObjEnemy_set_phase(void *o, long p) {                         // 8C05A200
    GdEnemy *e = (GdEnemy *)o;
    ((PhaseFn)e->o.vt[2 + 93])(e, e->phase, 5);
    last_phase = e->phase;
    ((PhaseFn)e->o.vt[2 + 93])(e, p, 4);
    e->phase = (short)p;
    if (p >= 0 && p < 0x40)
        phase_seen[p]++;
    else
        phase_bad++;
    atk_bad += cur_attack != gd_bp.attack[AT_BODY];                 // le coup du corps est toujours remis
}
static long took_damage(void *v) { return 1; }
static void v_inv(void *e) { inv++; }
static void v_vul(void *e) { inv--; }
static void v_sph_on(void *e) { sph_off--; }
static void v_sph_off(void *e) { sph_off++; }
static void v_hide(void *e) { hidden++; ((GdEnemy *)e)->entity_flags |= 1; }
static void v_show(void *e) { shown_n++; ((GdEnemy *)e)->entity_flags &= ~1; }
static void v_81(void *e, long k) { v81 += k == 0; }
void entity_spheres_place_from_offsets(void *e, Vec3f *p) {
    for (long i = 0; i < GD_SPHERES; i++)
        ((GdEnemy *)e)->spheres[i].world = p[i];
}
void collision_sphere_set_high_mask(GdSphere *s) { s->flags = (s->flags & ~2) | 4; }
void collision_sphere_set_mask_by_height(GdSphere *s, float h) {
    s->flags = s->world.y > h ? (s->flags & ~2) | 4 : (s->flags & ~4) | 2;
}
void TObjEneDD_ST_init_retarget_interval(void *e, long n) { ((Gol *)e)->retarget_period = n; ((Gol *)e)->retarget_counter = 0; }
static long player_dead;
long entity_is_alive(void *e) { return e != 0 && !player_dead; }
float entity_rand_float(void *e) { return (float)rand() / 32768.0f; }
static long valid(Gol *b) {
    if (b->target_entity && !player_dead)
        return 1;
    b->target_entity = 0;
    return 0;
}
long TObjEneDD_ST_check_target_or_retarget(void *e, float range) {  // 8C05C438
    Gol *b = (Gol *)e;
    if (b->retarget_counter < b->retarget_period) {
        b->retarget_counter++;
        return valid(b);
    }
    b->retarget_counter = 0;
    b->target_entity = player_dead ? 0 : &player;
    return b->target_entity != 0;
}
long TObjEneDD_ST_check_target_visible(void *e) { return valid((Gol *)e); }
void TObjEneDD_ST_set_target_point(void *e, Vec3f *p) { ((Gol *)e)->target_point = *p; }
void TObjEneDD_ST_target_point_from_target(void *e) { ((Gol *)e)->target_point = ((Gol *)e)->target_entity->pos; }
void TObjEneDD_ST_update_target_direction(void *e) {                // 8C05C130
    Gol *b = (Gol *)e;
    b->target_dir.x = b->target_point.x - b->e.pos.x;
    b->target_dir.y = 0.0f;
    b->target_dir.z = b->target_point.z - b->e.pos.z;
    b->target_distance = vec3_normalize_xz(&b->target_dir);
}
// arène ronde de rayon 400 : un pas qui sort est refusé
static long y_moved;
static void step_to(GdEnemy *e, float dx, float dz, float k) {
    float x = e->pos.x + dx * k, z = e->pos.z + dz * k;
    if (x * x + z * z < 160000.0f) {
        e->pos.x = x;
        e->pos.z = z;
    }
}
void enemy_move_probe_stop_snap_floor(void *e, float dx, float dz, float k) { step_to((GdEnemy *)e, dx, dz, k); }
void enemy_move_probe_stop_update_floor(void *e, float dx, float dz, float k) { step_to((GdEnemy *)e, dx, dz, k); }
void enemy_turn_and_move_stop_snap_floor(void *v, long turn, float k) {
    Gol *b = (Gol *)v;
    b->e.angle_y = (short)angle_approach(b->e.angle_y, (long)(atan2f(b->target_dir.x, b->target_dir.z) * 10430.4f), turn);
    step_to(&b->e, njSin(b->e.angle_y), njCos(b->e.angle_y), k);
}
FloorHit *csnVecterUnder(Vec3f *p, long mask) {
    static FloorPoly q;
    static FloorHit h = { 0, &q };
    q.point.y = 0.0f;
    atk_bad += mask != 0x16EF;
    return &h;
}
void enemy_on_defeated(void *o) { reward++; }
void entity_send_set_entry_cleared(void *e) { cleared++; }
void quest_flag_set_or_send(long f) { quest = f; }
long boss_any_player_in_photon_chain(void) { return chain; }
// phase 365 : deux consoles. Le chef enregistre ses paquets, l'autre les reçoit plus tard.
static long online, chief, sent_n, sent_bad;
static struct { long at; long w[4]; } sent[1024];
static long clock_net, both;
long local_slot, current_floor;
long is_online_game(void) { return online; }
long boss_is_floor_leader(void) { return chief; }
void send_subcommand_immediate(void *c) {
    sent_bad += ((unsigned char *)c)[0] != 0x19 || ((unsigned char *)c)[1] != 4 || !chief || sent_n >= 1024;
    if (sent_n < 1024) {
        sent[sent_n].at = clock_net;
        for (long i = 0; i < 4; i++)
            sent[sent_n].w[i] = ((long *)c)[i];
        sent_n++;
    }
}
static long state_n;
void enemy_send_state_6x0A(void *e, void *s) { state_n++; sent_bad += !online || !chief || s != 0; }
void TObjEneDD_ST_set_target_id(void *e, unsigned short id) { ((Gol *)e)->target_id = id; }
extern void (*ext365_boss_net)(void *cmd);
void LockOn_offer_object_as_target_wrap(void *e) { locks++; }
long radar_add_marker_scaled(Vec3f *p, long c, short k, short f, float s) { markers++; return 0; }
void vec3_scale_distance_from_camera(Vec3f *p, Vec3f *out, float k) { *out = *p; }
GdEnemy *get_player_by_id(long id) { return id == 0 || (id == 1 && both) ? &player : 0; }
static void struck(AttackDesc174 *d, Vec3f *p, void *e) {
    strike_type = (float)d->type;
    strike_power = d->power;
    strike_radius = d->radius;
    strike_owner = ((GdEnemy *)e)->entity_id;
    atk_bad += d->flags != 1 || d->radius <= 0.0f || d->push <= 0.0f;
}
static long body_strikes, fall_strikes, push_bad;
void attack_probe_strike_at_point_listed(void *e, Vec3f *p, AttackDesc174 *d, void *l) {
    strikes++;
    struck(d, p, e);
    strike_list = l;
    strike_push = d->push;
}
void attack_probe_strike2_at_point_listed(void *e, Vec3f *p, AttackDesc174 *d, void *l) {
    struck(d, p, e);
    if (cur_attack == gd_bp.attack[AT_BODY])
        body_strikes++;
    else if (cur_attack == gd_bp.attack[AT_FALL])
        fall_strikes++;
    else
        atk_bad++;
}
static long land_strikes, burst_strikes;
void attack_probe_strike2_at_owner(void *e, AttackDesc174 *d) {
    strike2++;
    struck(d, 0, e);
    if (cur_attack == gd_bp.attack[AT_LAND])
        land_strikes++;
    else if (cur_attack == gd_bp.attack[AT_BURST])
        burst_strikes++;
    else
        atk_bad++;
}
static float spheres_mid;
long attack_probe_hit_targets2(void *probe, const ProbeFlags *f, void *list) {     // touche toujours le joueur
    GdTail *t = (GdTail *)probe;
    atk_bad += cur_attack != gd_bp.attack[AT_TAIL] || f->push != 3.0f || f->flags != 1 || list == 0;
    tail_hits++;
    spheres_mid = t->spheres[3].local.x + t->spheres[10].local.x;
    ((void (*)(void *, void *, const void *))t->o.vt[2 + 17])(t, &player, f);
    ((void (*)(void *, void *))t->o.vt[2 + 15])(t, &player);
    return 1;
}
long is_edit_mode(void) { return edit; }
void camera_quake(long k) { quakes++; }
void camera_set_mode(long m) { cam_mode = m; }
void camera_restore_player_mode(void) { cam_mode = 0; }
void camera_set_player_relative_view(Vec3f *at, Vec3f *eye) { cam_at = *at; cam_eye = *eye; }
DemoState *demo_camera_get_params(void) { return &demo0; }
void demo_camera_set_params(DemoCam *p, long fov) { demo_set = *p; demo_fov = fov; demo0.flags = 0; }
void demo_camera_set_origin(Vec3f *a, Vec3f *b, long *ang) { origins++; }
void local_player_request_interaction_phase(void) { interaction++; }
void local_player_end_interaction_phase(void) { interaction--; }
void vibration_start_custom(long a, long b, long c) { vib++; }
static void sound(long id) { if ((unsigned long)(id - EXT174_SE) > 14) atk_bad++; else se_n[id - EXT174_SE]++; }
long snd_play_se_at_pos(long id, Vec3f *p, long a, long b) { sound(id); return 0; }
long snd_play_se_for_owner(long id, void *o, Vec3f *p, long a, long b) { sound(id); return 0; }
void snd_play_adx_effect(const char *n) { adx_n++; adx_last = n; }

// joueur
static void p_take(void *t, void *src, float k) { damaged += src != 0 && k == 1.0f; }
static void *player_vt[2 + 110];

// particules : mode 1 une image ; émetteur jusqu'au drapeau 1
static void *ptcl_vt[2 + 5];
struct Ptcl { GdObj o; long mode; };
static void *ptcl_dtor(void *o, short del) { ptcl_live--; return TObject_dtor(o, del); }
static void ptcl_run(void *v) { if (((Ptcl *)v)->mode == 1) ((GdObj *)v)->flags |= 1; }
void *TParticleCtrl_ctor4(void *o, Vec3f *p, const long *ang, const void *entry, long mode, long a, long limit, long own,
                          unsigned short flags) {
    Ptcl *c = (Ptcl *)o;
    TObject_ctor(c, &root07);
    c->o.vt = ptcl_vt;
    c->mode = mode;
    ptcl_live++;
    long k = (const unsigned long *)entry - particle_entries;
    if (k >= 0 && k < 0x180 * EXT174_PTCL_WORDS)
        ptcl_dc++;
    else {
        k = _l_divs((const unsigned long *)entry - ext174_ptcl_table, EXT174_PTCL_WORDS);
        if (k >= 0 && k < EXT174_PTCL_N)
            ptcl_n[k]++;
        else
            atk_bad++;
    }
    return c;
}
void TParticleCtrl_suppress_emission(void *c) {}
void TParticleCtrl_set_position(void *c, Vec3f *p) {}
void TParticleCtrl_set_rotation(void *c, const long *a) {}

// ---- dessin : chaque nœud à une place qui dépend de son rang -----------------------------------------------
static void (*node_cb)(void);
static long model_seen;
void set_object_node_callback(void (*cb)(void)) { node_cb = cb; }
static float node_x(long n) { return (float)(n - 50) * 0.5f; }
void entity_draw_simple_motion(void *v) {
    GdEnemy *e = (GdEnemy *)v;
    Vec3f base = mstack[mp];
    long k = (long *)e->model - model_mark;
    if (k == 2) {
        shadows++;
        atk_bad += !(_nj_control_3d_flag_ & 0x10) || flat_seen != 0.0005f;
        return;
    }
    model_seen = k;
    draws++;
    for (long n = 0; n < 104; n++) {
        mstack[mp].x = base.x + node_x(n);
        mstack[mp].y = base.y + (n == 60 ? 40.0f : 5.0f);
        mstack[mp].z = base.z + 1.0f;
        if (node_cb)
            node_cb();
    }
    mstack[mp] = base;
}

// ---- essai -------------------------------------------------------------------------------------
static unsigned long *selftest_buf;
static long nres;
static void check(long k, long ok) { selftest_buf[nres++] = k << 1 | (ok != 0); }
static long near_eq(float a, float b) { return absf(a - b) < 0.02f; }
static long streq(const char *a, const char *b) {
    while (a && *a && *a == *b)
        a++, b++;
    return a && *a == *b;
}

static void init(void) {
    long i;
    for (i = 2; i < 112; i++)
        TObjEneDD_ST_vtable[i] = player_vt[i] = (void *)stub_generic;
    for (i = 2; i < 7; i++)
        TObject_vtable[i] = ptcl_vt[i] = (void *)stub_generic;
    for (i = 2; i < 20; i++)
        TObjEneDD_Damage_vtable[i] = (void *)stub_generic;
    TObject_vtable[2] = (void *)TObject_dtor;
    TObjEneDD_ST_vtable[2 + 41] = (void *)took_damage;
    TObjEneDD_ST_vtable[2 + 81] = (void *)v_81;
    TObjEneDD_ST_vtable[2 + 93] = 0;
    TObjEneDD_ST_vtable[2 + 97] = (void *)v_inv;
    TObjEneDD_ST_vtable[2 + 98] = (void *)v_vul;
    TObjEneDD_ST_vtable[2 + 99] = (void *)v_sph_on;
    TObjEneDD_ST_vtable[2 + 100] = (void *)v_sph_off;
    TObjEneDD_ST_vtable[2 + 101] = (void *)v_hide;
    TObjEneDD_ST_vtable[2 + 102] = (void *)v_show;
    ptcl_vt[2] = (void *)ptcl_dtor;
    ptcl_vt[3] = (void *)ptcl_run;
    player_vt[2 + 24] = (void *)p_take;
    player.o.vt = player_vt;
    camera0.player = &player;
    for (i = 0; i < 3; i++) {
        bml_ents[i].object = (NjObject *)&model_mark[i];
        bml_ents[i].texlist = &texlist0;
    }
    for (i = 0; i < 16; i++)
        bml_list[i].motion = &mo[i];
    for (i = 0; i < 4; i++) {
        unsigned long *p = table + i * EXT174_BP_WORDS + 77;
        static const float f[3][6] = { { 210.0f, 180.0f, 120.0f, 60.0f, 0.0f, 0.0f }, { 25.0f, -5.0f, 5.0f, 50.0f, 25.0f, -5.0f },
                                       { 5.0f, 60.0f, 60.0f, 90.0f, 0.0f, 0.0f } };
        static const long v[6] = { 0, 4, 10, 900, 2, 0 };
        for (long k = 0; k < 3; k++)
            for (long j = 0; j < 6; j++)
                ((float *)p)[k * 12 + j] = f[k][j];
        for (long j = 0; j < 6; j++)
            p[6 + j] = v[j];
        if (i > 1) {
            ((float *)p)[4] = 0.5f;
            ((float *)p)[5] = 5.0f;
        }
    }
}

static Gol *make(long set) {
    static long rec[0x40 / 4];
    rec[0] = set;
    ((short *)rec)[3] = 0x1003;
    ((float *)rec)[4] = 0.0f;
    ((float *)rec)[5] = 0.0f;
    ((float *)rec)[6] = -100.0f;
    rec[8] = 0;
    player.pos.x = 20.0f;
    player.pos.y = 0.0f;
    player.pos.z = 150.0f;
    return (Gol *)ext174_dragon_create(rec);
}
static long alive(void) { return CHILD(&root04) != 0; }
static long clock, bound_bad, close_bad, fade_bad;
static Gol *by(long i) { return (Gol *)ids[3 + i]; }
// une image : tâches, puis dessin ; rend 0 quand il n'y a plus de dragon
static long frame(void) {
    clock++;
    TObject_run_tasks(&root01);
    TObject_run_tasks(&root04);
    TObject_run_tasks(&root07);
    if (!alive())
        return 0;
    for (long i = 0; i < 8; i++) {
        Gol *g = by(i);
        if (g == 0)
            continue;
        long p = g->e.phase;
        phase_frames[p & 0x3F]++;
        bound_bad += !(absf(g->e.pos.x) < 420.0f && absf(g->e.pos.z) < 420.0f && g->e.pos.y >= -900.0f && g->e.pos.y < 440.0f);
        fade_bad += !(g->fade.argb[0] >= -1.1f && g->fade.argb[0] <= 0.1f);
        bound_bad += g->where < 0 || g->where > 2;
    }
    TObject_render_nodes(&root04);
    return 1;
}
static void drain(void) {
    for (long i = 0; i < 10; i++) {
        TObject_run_tasks(&root01);
        TObject_run_tasks(&root07);
    }
}
static void destroy(Gol *b) {
    ((Dtor)b->e.o.vt[2])(b, 1);
    drain();
}
static void step(Gol *b, long p, long k) { ((PhaseFn)b->e.o.vt[2 + 93])(b, p, k); }
static void phase(Gol *b, long p) {
    step(b, p, 6);
    b->received = b->action;
    step(b, p, 7);
    TObjEnemy_set_phase(b, p);
}
// joue la phase p jusqu'à ce que le script en change ; rend le nombre d'images, 0 si elle ne finit pas
static long play(Gol *b, long p, long max) {
    phase(b, p);
    for (long i = 1; i <= max; i++) {
        if (!frame())
            return 0;
        if (b->e.phase != p)
            return i;
    }
    return 0;
}
static Gol *fresh(void) {                           // boss sorti de la démo d'entrée, dans son premier script
    Gol *b = make(0);
    frame();
    phase(b, 3);
    frame();
    b->stage = 1;
    return b;
}
static long clean(void) {
    return live == 1 && ents == 0 && sph_live == 0 && lists == 0 && ptcl_live == 0 && fades == 0 && bad_free == 0 && mp == 0
        && CHILD(&root01) == 0 && CHILD(&root04) == 0 && CHILD(&root07) == 0;
}
static void clear_counts(void) {
    long i;
    for (i = 0; i < 16; i++)
        se_n[i] = 0;
    for (i = 0; i < 0x40; i++)
        phase_seen[i] = phase_frames[i] = 0;
    for (i = 0; i < EXT174_PTCL_N; i++)
        ptcl_n[i] = 0;
    strikes = strike2 = body_strikes = fall_strikes = land_strikes = burst_strikes = ext174_arena_calls = quakes = adx_n = tail_hits = damaged = 0;
    inv = sph_off = ptcl_dc = 0;
}

// combat simulé jusqu'à la mort ; 1 si tout va bien. half : images avant le palier ; kill : images avant le coup final
static long fight(long d, long half, long kill, long dead_player) {
    long i, r0 = reward, ok;
    difficulty = d;
    ext174_dragon_release_assets();
    ext174_dragon_load_assets();
    Gol *b = make(0);
    demo0.flags = 0;
    for (i = 0; i < 30000; i++) {
        player.pos.x = 200.0f * njSin(clock * 37);
        player.pos.z = 200.0f * njCos(clock * 53);
        player_dead = dead_player && (clock & 0x400);
        if (i == 700)
            demo0.flags |= 1;
        if (i == half)
            b->e.current_hp = b->hp_floor;
        if (i == kill)
            b->e.current_hp = 0;
        if (i % 900 == 899)                         // une copie tombe de temps en temps
            for (long k = 1; k < 6; k++)
                if (by(k)) {
                    by(k)->e.current_hp = 0;
                    break;
                }
        if (!frame())
            break;
        if (by(0) == b && b->e.phase == 23)
            demo0.flags |= 1;
    }
    drain();
    ok = i > kill && i < 30000 && reward == r0 + 1 && window0.block_flags == 0 && cam_mode == 0 && interaction == 0;
    player_dead = 0;
    return ok && clean();
}

// Le même combat chez le chef (role 1), puis chez l'autre (role 0) : rend le pire écart. `lag` : retard des paquets ; `from` : image d'arrivée.
#define NET_FRAMES 9000
static struct { short phase, copies, x, z, stage; } track[NET_FRAMES];
static long net_phase_bad, net_copies_bad, net_worst, net_late;
static long net_mine;
static void net_run(long role, long lag, long from, long slot) {
    long i, k, next = 0, same = 0;
    Gol *b = make(0);
    demo0.flags = 1;
    online = 1;
    local_slot = slot;
    chief = role || slot == 0;                      // le jeu désigne le numéro 0, même s'il vient d'arriver
    both = !role;
    if (role)
        sent_n = 0;
    long s0 = sent_n;
    net_phase_bad = net_copies_bad = net_worst = net_late = 0;
    while (!role && next < s0 && sent[next].at < from)
        next++;
    for (i = from; i < NET_FRAMES; i++) {
        long t = i - (role ? 0 : lag);
        clock_net = i;
        clock = i;
        player.pos.x = 200.0f * njSin(i * 37);
        player.pos.z = 200.0f * njCos(i * 53);
        while (!role && next < s0 && sent[next].at <= t)
            ext365_boss_net(sent[next++].w);
        if (t == 1500 || (from > 1500 && i == from + 20))     // l'arrivant les reçoit pendant sa démo d'entrée
            b->e.current_hp = b->hp_floor;
        if (t >= 1500 && t % 700 == 699)            // les coups passent par un autre paquet : les mêmes morts des deux côtés
            for (k = 1; k < 6; k++)
                if (by(k))
                    by(k)->e.current_hp = 0;
        frame();
        long n = 0;
        for (k = 1; k < 6; k++)
            n += by(k) != 0;
        if (role) {
            track[i].phase = b->e.phase;
            track[i].copies = (short)n;
            track[i].stage = (short)b->stage;
            track[i].x = (short)b->e.pos.x;
            track[i].z = (short)b->e.pos.z;
        } else if (t < from + 250)
            net_late |= n;
        else if (t >= from + 1500) {              // l'arrivant a eu le temps de recevoir une action
            long d = track[t].x - (long)b->e.pos.x, f = track[t].z - (long)b->e.pos.z;
            d = (d < 0 ? -d : d) + (f < 0 ? -f : f);
            same = track[t].phase == b->e.phase;
            net_phase_bad += !same;
            net_copies_bad += track[t].copies != n || track[t].stage != b->stage;
            if (same && b->where != 2 && d > net_worst)
                net_worst = d;
        }
    }
    online = both = 0;
    net_mine = sent_n - s0;
    if (!role)
        sent_n = s0;
    destroy(b);
    for (k = 1; k < 6; k++)
        if (by(k))
            ((Dtor)by(k)->e.o.vt[2])(by(k), 1);
    drain();
}

// copies d'essai : le chemin du jeu, sortie de la phase 43 avec des PV
static void make_copies_for_test(Gol *b) {
    Vec3f p = b->e.pos;
    long a = b->e.angle_y;
    b->e.pos.y = -400.0f;
    step(b, 43, 5);
    inv = sph_off = 0;
    b->e.pos = p;
    b->e.angle_y = a;
}

long selftest_main(unsigned long *buf) {
    selftest_buf = buf;
    Gol *b, *g;
    long i, n, ok;
    Vec3f p;
    init();
    root01.vt = root04.vt = root07.vt = TObject_vtable;

    // chargement
    bml_fail = 1;
    ext174_dragon_load_assets();
    check(1, make(0) == 0 && live == 0 && window0.block_flags == 0);
    ext174_dragon_release_assets();
    bml_fail = 0;
    ext174_dragon_load_assets();
    check(2, window0.block_flags == 1 && (radar0.flags & 0x10) && desc->model_count == 3 && desc->motion_count == 16 && live == 1
              && streq(desc->file, "zone174_goldragon.bml"));
    if (ext174_bp_table)
        ok = bp_n == 0 && gd_bp.move[2] == (void *)(ext174_bp_table + 101) && gd_bp.resist == (void *)(ext174_bp_table + 69);
    else {
        static const unsigned char want[10] = { 0x12, 0x12, 0x12, 0x14, 0x15, 0x16, 0x17, 0x11, 0x12, 0x13 };
        for (i = 0, ok = bp_n == 10; i < 10; i++)
            ok = ok && bp_idx[i] == want[i];
    }
    check(3, ok);

    // création
    unsigned long before = bytes;
    b = make(0);
    Move174 *mv = gd_bp.move[MV_MAIN];
    ok = b && b->e.phase == 30 && by(0) == b && b->e.sphere_count == 7 && b->hp_floor == (short)(gd_bp.move[MV_COPY]->f[2] * 50.0f)
         && b->tail && b->tail->boss == b && b->tail->spheres[16].r0 == 10.0f && b->demo && b->demo->boss == b && cam_mode == 2
         && demo_fov == 0x3333 && demo_set.kind == 1 && interaction == 1 && b->e.scale.x == 2.0f && stats0[4] == 10.0f;
    check(4, ok && sph_live == 2 && lists == 2 && fades == 1 && bytes - before == 0xC48 + sizeof(GdDemo));

    // démo d'entrée ; rien ne bouge pendant une chaîne de photons
    chain = 1;
    float f0 = b->e.motion_frame;
    frame();
    frame();
    ok = b->e.motion_frame == f0 && !ext174_dragon_intro_over();
    chain = 0;
    clear_counts();
    for (n = 0; n < 600 && b->e.phase == 30 && b->step == 0; n++)
        frame();
    ok = ok && n > 300 && n < 400 && window0.block_flags == 0 && interaction == 1 && se_n[1] == 1 && se_n[9] == 1 && se_n[7] == 1
         && adx_n == 1 && streq(adx_last, "dradeath.adx") && ext174_arena_calls == 1 && ext174_arena_last[2] == 100.0f
         && near_eq(ext174_arena_last[0], b->e.pos.x + (node_x(40) + node_x(50)) * 0.5f);
    frame();
    frame();
    check(5, ok && ext174_dragon_intro_over() && b->e.phase == 3 && interaction == 0 && cam_mode == 0 && b->demo == 0 && b->stage == 1 && CHILD(&root01) == 0);

    // premier script : ses dix actions, puis il recommence
    clear_counts();
    long loops = 0, last = b->stage;
    for (i = 0; i < 12000 && loops < 1; i++) {
        frame();
        b->e.current_hp = b->e.max_hp;
        if (b->stage < last)
            loops++;
        last = b->stage;
    }
    static const unsigned char first[9] = { 3, 39, 40, 41, 42, 5, 6, 35, 8 };
    for (i = 0, ok = loops == 1; i < 9; i++)
        ok = ok && phase_seen[first[i]] > 0;
    check(6, ok && phase_bad == 0 && !phase_seen[2] && !phase_seen[15] && !phase_seen[43] && shadows > 0 && draws > 0);
    destroy(b);
    check(7, clean());

    // marche : pas, pieds, point de la cible, fin à portée
    b = fresh();
    b->stage = 3;                                   // la suite du script : 41
    clear_counts();
    player.pos.x = 0.0f;
    player.pos.z = 300.0f;
    float z0 = b->e.pos.z;
    n = play(b, 2, 2000);
    check(8, n >= 150 && n <= 600 && b->e.phase == 41 && b->e.pos.z > z0 + 30.0f && se_n[0] >= 4 && body_strikes > 4 && (body_strikes & 1) == 0
              && strike_radius == 15.0f && strike_power == 10.0f && cam_at.y == 23.0f && cam_eye.z == 40.0f);
    player_dead = 1;                                // sans cible : vers le centre, 300 images
    n = play(b, 2, 2000);
    check(9, n >= 300 && n < 330 && absf(b->e.pos.x) < 110.0f && absf(b->e.pos.z) < 110.0f);
    player_dead = 0;

    // souffle : point de départ à la gueule, coups près du sol, émetteurs rendus
    destroy(b);
    b = fresh();
    clear_counts();
    b->stage = 3;
    phase(b, 3);
    b->element = &gd_elements[0];
    long seen = 0, em = 0;
    for (n = 0; n < 600 && b->e.phase == 3; n++) {
        frame();
        if (CHILD(&b->child_root))
            seen++;
        if (b->emitter[0] && b->emitter[2] && !b->emitter[1])
            em++;
    }
    for (i = 0; i < 100; i++)
        frame();
    check(10, n > 120 && n < 400 && seen > 100 && em > 100 && strikes > 30 && strike_power == mv->f[0] && strike_type == 1.0f
               && strike_radius == 10.0f && strike_owner == 0x1003 && b->emitter[0] == 0 && CHILD(&b->child_root) == 0 && se_n[6] > 100);
    destroy(b);
    check(11, clean());
    b = fresh();                                    // détruit en plein souffle
    phase(b, 3);
    for (i = 0; i < 90; i++)
        frame();
    ok = b->emitter[2] != 0 && CHILD(&b->child_root) != 0;
    destroy(b);
    check(12, ok && clean());

    // envol, vol vers l'opposé, atterrissage
    b = fresh();
    b->e.pos.x = 60.0f;
    b->e.pos.z = -80.0f;
    clear_counts();
    b->stage = 7;                                   // 6, 35, 8
    n = play(b, 5, 400);
    ok = n && b->e.phase == 6 && b->e.pos.y == 180.0f && b->where == 1 && se_n[1] == 1 && se_n[2] == 1 && b->stage == 8;
    for (i = 0; i < 900 && b->e.phase == 6; i++)
        frame();
    ok = ok && i > 30 && b->e.phase == 35 && absf(b->e.pos.x + 60.0f) < 3.0f && absf(b->e.pos.z - 80.0f) < 3.0f;
    check(13, ok);

    // barrage : quarante boules, caméra reculée, au moins à 180 de haut
    long balls = 0;
    float low = 1000.0f, high = 0.0f, back = 0.0f;
    for (i = 0; i < 900 && b->e.phase == 35; i++) {
        frame();
        if (b->e.phase == 35 && b->e.pos.y < low)
            low = b->e.pos.y;
        if (b->e.pos.y > high)
            high = b->e.pos.y;
        if (cam_eye.z > back)
            back = cam_eye.z;
    }
    balls = se_n[4];
    check(14, i > 200 && i < 900 && balls == 40 && low >= 180.0f && high > 230.0f && back == 45.0f && b->e.angle_x == 0 && b->barrage == 0
               && b->e.phase == 8);
    long land0 = ext174_arena_calls;
    for (i = 0; i < 400 && b->e.phase == 8; i++)
        frame();
    check(15, i > 80 && i < 200 && b->e.pos.y == 0.0f && b->where == 0 && ext174_arena_calls == land0 + 1 && land_strikes == 1
               && quakes == 1 && se_n[9] == 1 && b->stage == 1 && (ext174_ptcl_table == 0 || ptcl_n[0] + ptcl_n[10] + ptcl_n[6] + ptcl_n[2] + ptcl_n[17] > 0));
    for (i = 0; i < 300; i++)
        frame();
    check(16, se_n[5] == 40 && strikes >= 40);

    // boule seule : impact à l'arrivée
    destroy(b);
    b = fresh();
    b->step = 99;                                   // phase arrêtée
    clear_counts();
    b->element = &gd_elements[2];
    p.x = 100.0f;
    p.y = 0.0f;
    p.z = 100.0f;
    gd_bullet_create(b, &p);
    GdBullet *s = (GdBullet *)CHILD(&b->child_root);
    TObject_run_tasks(&b->child_root);
    ok = s && s->ptcl[0] && s->ptcl[1];             // foudre : deux émetteurs
    for (n = 1; n < 100 && s->state == 0; n++)
        TObject_run_tasks(&b->child_root);
    ok = ok && near_eq(s->at.x, 100.0f) && near_eq(s->at.y, 0.0f) && near_eq(s->at.z, 100.0f);
    TObject_run_tasks(&b->child_root);
    ok = ok && strikes == 1 && strike_power == mv->f[1] && strike_type == 3.0f && strike_radius == 30.0f && s->ptcl[0] == 0 && s->ptcl[1] == 0;
    for (n = 0; n < 200 && CHILD(&b->child_root); n++)
        TObject_run_tasks(&b->child_root);
    check(17, ok && n > 90 && n < 110 && strikes == 1 && se_n[4] == 1 && se_n[5] == 1);
    gd_bullet_create(b, &p);
    TObject_run_tasks(&b->child_root);              // boss détruit, boule en vol
    destroy(b);
    ok = clean() && !ext174_dragon_intro_over();

    // coup des colonnes de lumière de l'arène
    b = fresh();
    clear_counts();
    ext174_dragon_pillar_strike(0, &p, 25.0f);
    ext174_dragon_pillar_strike(&player, &p, 25.0f);
    ok = ok && strikes == 0;
    ext174_dragon_pillar_strike(b, &p, 25.0f);
    check(18, ok && strikes == 1 && strike_power == mv->f[2] && strike_radius == 25.0f && strike_type == 0.0f && strike_push == 10.0f
               && strike_list == b->hit_list && strike_owner == 0x1003);
    destroy(b);

    // il s'efface en marchant, revient vers sa cible ; puis en vol
    b = fresh();
    b->stage = 2;                                   // 40, 41, 42
    clear_counts();
    n = play(b, 39, 400);
    ok = n >= 48 && n < 60 && b->e.phase == 40 && b->fade.argb[0] < -0.9f;
    long d0 = draws;
    for (i = 0; i < 200 && b->e.phase == 40; i++)
        frame();
    ok = ok && i >= 48 && i < 60 && b->e.phase == 41 && b->fade.argb[0] >= -0.02f && se_n[12] == 1 && draws > d0 + 40;
    check(19, ok);
    for (i = 0; i < 200 && b->e.phase == 41; i++)
        frame();
    ok = i > 35 && b->e.phase == 42 && b->e.pos.y > 100.0f;
    p = b->e.pos;                                   // il se repose au même endroit
    for (i = 0; i < 300 && b->e.phase == 42; i++)
        frame();
    float dx, dz;
    check(20, ok && i > 80 && i < 200 && b->e.phase == 3 && b->e.pos.y == 0.0f && b->fade.argb[0] > -0.05f && se_n[13] == 1
               && near_eq(b->e.pos.x, p.x) && near_eq(b->e.pos.z, p.z) && !(b->boss_flags & GF_FADING));

    // points gardés quand il n'est pas dessiné
    b->fade.argb[0] = -1.0f;
    b->boss_flags |= GF_FADING;
    p = b->nodes[12];
    b->step = 99;
    b->e.pos.x += 10.0f;
    d0 = draws;
    frame();
    ok = draws == d0 && near_eq(b->nodes[12].x, p.x + 10.0f) && near_eq(b->nodes[12].z, p.z);
    b->fade.argb[0] = 0.0f;
    frame();
    check(21, ok && draws == d0 + 1 && near_eq(b->nodes[12].x, b->e.pos.x + node_x(67)) && near_eq(b->nodes[33].x, b->e.pos.x + node_x(102))
               && near_eq(b->mouth.y, 40.0f) && near_eq(b->mouth.z, b->e.pos.z + 6.0f) && near_eq(b->mouth_dir.z, 0.866f));

    // palier : il rugit au sol, puis suit le second script
    phase(b, 2);
    clear_counts();
    b->e.current_hp = 1;
    frame();
    ok = b->e.phase == 13 && b->e.current_hp == b->hp_floor && b->stage == 50 && inv == 1;
    for (i = 0; i < 300 && b->e.phase == 13; i++)
        frame();
    check(22, ok && i > 40 && b->e.phase == 5 && b->stage == 51 && inv == 0 && adx_n == 1 && streq(adx_last, "draroar.adx"));
    destroy(b);
    b = fresh();                                    // en vol : il se pose d'abord
    phase(b, 6);
    b->e.current_hp = 1;
    frame();
    ok = b->e.phase == 11;
    for (i = 0; i < 300 && b->e.phase == 11; i++)
        frame();
    check(23, ok && b->e.phase == 13 && b->e.pos.y == 0.0f);

    // plongeon
    clear_counts();
    b->stage = 53;                                  // 43
    g_rand = 3000;
    phase(b, 5);
    phase(b, 6);
    b->e.pos.x = b->e.pos.z = 0.0f;
    step(b, 15, 6);
    p = b->target_point;
    g_rand = -1;
    b->action.x = p.x;
    b->action.z = p.z;
    b->received = b->action;
    step(b, 15, 7);
    float dist = b->target_distance;
    TObjEnemy_set_phase(b, 15);
    for (n = 0; n < 400 && b->e.phase == 15; n++) {
        frame();
        if (b->e.phase == 15 && b->landed && burst_strikes == 1 && dist > 0.0f) {
            seen = b->where;
            dist = -dist;
        }
    }
    dx = b->e.pos.x;
    dz = b->e.pos.z;
    check(24, dist < -99.0f && seen == 2 && n > 100 && n < 250 && burst_strikes == 1 && ext174_arena_calls == 1 && b->e.phase == 43 && b->e.angle_x == 0
               && b->e.angle_z == 0 && absf(sq(dx * dx + dz * dz) + dist) < 12.0f && b->e.pos.y == -400.0f && se_n[11] == 1 && se_n[10] == 1
               && sph_off == 2 && !(b->boss_flags & GF_ABOVE));

    // copies : nombre, PV, cercle, orientation ; le boss ressort du sol
    frame();
    n = mv->i[4];
    ok = b->e.phase == 19 && by(1) && (n < 2) == (by(2) == 0) && by(3) == 0 && id_taken == 0 && ents == n + 1;
    for (i = 0; i <= n; i++) {
        g = by(i);
        p = g->e.pos;
        ok = ok && absf(sq(p.x * p.x + p.z * p.z) - 320.0f) < 0.5f && p.y == -400.0f && absf(p.x + 320.0f * njSin(g->e.angle_y)) < 0.5f;
        if (i)
            ok = ok && g->e.max_hp == mv->i[3] && g->e.current_hp == mv->i[3] && (g->boss_flags & GF_COPY) && g->hp_floor == -1
                 && g->e.set_index == i && g->e.entity_id == 0x1003 + i;
    }
    check(25, ok);
    clear_counts();
    for (i = 0; i < 900 && b->e.phase == 19; i++)
        frame();
    ok = i > 180 && i < 500 && b->e.phase == 8 && b->e.pos.y > 100.0f && b->e.angle_x == 0 && burst_strikes >= 1
         && absf(sq(b->e.pos.x * b->e.pos.x + b->e.pos.z * b->e.pos.z) - 210.0f) < 60.0f;
    for (i = 0; i < 300; i++)
        frame();
    check(26, ok && by(0)->e.phase != 19 && by(1)->e.phase != 19 && by(1)->e.phase != 0 && cam_at.y == gd_bp.move[MV_CAMERA]->f[4]
               && cam_eye.y == gd_bp.move[MV_COPY]->f[0] && (n < 2 || model_seen == 1));

    // deux dragons ne s'approchent pas à moins de 120 en marchant
    Gol *c = by(1);
    phase(b, 2);
    TObjEnemy_set_phase(c, 0);                      // immobile
    c->e.phase = 1;
    b->e.pos.x = b->e.pos.y = b->e.pos.z = 0.0f;
    c->e.pos.x = c->e.pos.y = 0.0f;
    c->e.pos.z = 130.0f;
    if (n > 1)
        by(2)->e.pos.x = 390.0f, by(2)->step = 99, TObjEnemy_set_phase(by(2), 0), by(2)->e.phase = 1;
    player.pos.x = 0.0f;
    player.pos.z = 130.0f;
    dist = 1000.0f;
    for (i = 0; i < 140; i++) {
        frame();
        if (b->e.phase != 2 || c->e.phase != 1)
            break;
        dx = b->e.pos.x - c->e.pos.x;
        dz = b->e.pos.z - c->e.pos.z;
        if (sq(dx * dx + dz * dz) < dist)
            dist = sq(dx * dx + dz * dz);
    }
    check(27, i == 140 && dist > 119.0f && dist < 125.0f && b->e.pos.x * b->e.pos.x + b->e.pos.z * b->e.pos.z > 25.0f);

    // une copie à zéro PV s'étire et disparaît
    clear_counts();
    if (n > 1)
        ((Dtor)by(2)->e.o.vt[2])(by(2), 1);
    c->e.current_hp = 0;
    frame();
    ok = c->e.phase == 22;
    for (i = 0; i < 20 && by(1); i++) {
        ok = ok && c->e.scale.y >= 2.0f && c->e.scale.x <= 2.0f;
        frame();
    }
    check(28, ok && i >= 5 && i < 10 && ents == 1 && reward == 0 && !phase_seen[21] && b->e.phase == 2);
    make_copies_for_test(b);
    c = by(1);
    for (i = 0; i < 20000 && by(1); i++) {          // son script fini, elle s'en va
        b->step = 99;
        c->e.current_hp = c->e.max_hp;
        for (long k = 2; k < 4; k++)
            if (by(k))
                by(k)->e.current_hp = 0;
        player.pos.x = 200.0f * njSin(clock * 37);
        frame();
        if (b->e.phase != 1)
            b->e.phase = 1;
    }
    check(29, i > 2000 && i < 20000 && se_n[14] > 100);

    // queue : aller, retour, poussée
    phase(b, 4);
    clear_counts();
    player.push.x = player.push.y = player.push.z = 0.0f;
    b->e.angle_y = 0;
    frame();
    frame();
    ok = tail_hits >= 1 && b->tail->sweep == 1 && near_eq(player.push.x, 5.0f * tail_hits) && damaged == tail_hits && near_eq(spheres_mid, 0.0f);
    for (i = 0; i < 80 && b->tail->sweep == 1; i++)
        frame();
    ok = ok && b->e.phase == 4 && near_eq(b->tail->vel.x, -5.0f);
    b->stage = 51;
    for (i = 0; i < 200 && b->e.phase == 4; i++)
        frame();
    check(30, ok && b->e.phase == 6 && b->tail->sweep == 1 && se_n[3] >= 1);

    // second script en entier, copies comprises
    phase(b, 3);
    b->stage = 51;
    clear_counts();
    for (i = 0, loops = 0, last = 51; i < 60000 && loops < 1; i++) {
        frame();
        b->e.current_hp = b->e.max_hp;
        if (i % 200 == 199 && by(1))
            by(1)->e.current_hp = 0;
        if (b->stage < last)
            loops++;
        last = b->stage;
    }
    static const unsigned char second[] = { 5, 6, 15, 43, 19, 8, 39, 40, 3, 35, 2, 41, 42, 22 };
    for (i = 0, ok = loops == 1; i < (long)sizeof second; i++)
        ok = ok && phase_seen[second[i]] > 0;
    check(31, ok && phase_bad == 0 && b->stage == 51 && b->e.phase == 5);

    // mort au sol, avec une copie encore là
    for (i = 1; i < 6; i++)
        if (by(i))
            ((Dtor)by(i)->e.o.vt[2])(by(i), 1);
    phase(b, 2);
    make_copies_for_test(b);
    phase(b, 2);
    clear_counts();
    reward = v81 = quest = vib = origins = 0;
    b->e.current_hp = 0;
    frame();
    frame();
    ok = b->e.phase == 21 && cam_mode == 2 && demo_fov == 0x31C7 && demo_set.kind == 2 && origins == 1 && window0.block_flags == 1
         && (by(1) == 0 || by(1)->e.phase == 22) && (b->e.entity_flags & 0x800) && streq(adx_last, "goldeath.adx");
    for (n = 0; n < 900 && b->e.phase == 21; n++)
        frame();
    ok = ok && n > 250 && n < 400 && fall_strikes == 9 && vib == 2 && se_n[8] == 2 && ents == 1;
    check(32, ok && b->e.phase == 23 && reward == 1 && quest == 0x4F && (b->e.entity_flags & 0x12008) == 0x12008
               && v81 == 1 && window0.block_flags == 0 && cam_mode == 0);
    for (n = 0; n < 900 && alive(); n++)
        frame();
    drain();
    check(33, n > 190 && n < 260 && reward == 1 && clean());

    // mort en vol : il tombe d'abord
    b = fresh();
    b->stage = 50;
    phase(b, 6);
    b->e.current_hp = 0;
    frame();
    ok = b->e.phase == 12;
    for (n = 0; n < 900 && b->e.phase == 12; n++)
        frame();
    check(34, ok && b->e.phase == 21 && b->e.pos.y == 0.0f);
    destroy(b);                                     // zone quittée pendant la démo de mort
    cam_mode = 0;
    ok = clean() && window0.block_flags == 0;
    b = make(0);
    ok = ok && window0.block_flags == 1 && cam_mode == 2;
    destroy(b);                                     // et pendant celle d'entrée
    interaction = 0;
    check(35, ok && clean() && window0.block_flags == 0 && cam_mode == 0);

    // déjà vaincu
    states[1].flags = 0x12008;
    window0.block_flags = 1;
    reward = cleared = 0;
    b = make(1);
    for (n = 0; n < 5 && alive(); n++)
        TObject_run_tasks(&root04);
    drain();
    check(36, b && !alive() && cleared == 1 && reward == 0 && window0.block_flags == 0 && cam_mode == 0 && interaction == 0 && clean());
    states[1].flags = 0;

    // combats simulés, quatre difficultés, jusqu'à la mort à des moments différents
    live_max = live;
    bytes_max = bytes;
    bound_bad = fade_bad = 0;
    for (i = 0, ok = 1; i < 4; i++)
        ok &= fight(i, 1500 + i * 211, 9000 + i * 1777, i & 1);
    for (i = 0; i < 12; i++)                        // mort à des instants variés du second script
        ok &= fight(i & 3, 900 + i * 37, 2500 + i * 331, 0);
    check(37, ok);
    check(38, bound_bad == 0 && fade_bad == 0 && phase_bad == 0 && id_taken == 0);
    check(39, atk_bad == 0 && mp == 0 && mp_bad == 0 && _nj_control_3d_flag_ == 0x401);
    check(40, clean() && live_max < 300 && bytes_max < 0x10000);
    ext174_dragon_release_assets();
    ext174_dragon_release_assets();
    check(41, live == 0 && bad_free == 0 && make(0) == 0);
    // deux consoles
    difficulty = 0;
    ext174_dragon_load_assets();
    for (i = 0; i < 0x40; i++)
        phase_seen[i] = 0;
    net_run(1, 0, 0, 0);
    check(42, sent_n > 40 && state_n > 20 && sent_bad == 0 && phase_seen[43] > 0 && phase_seen[42] + phase_seen[41] > 0);
    net_run(0, 0, 0, 1);
    check(43, net_phase_bad == 0 && net_copies_bad == 0 && net_worst < 6);
    net_run(0, 9, 0, 1);
    check(44, net_phase_bad == 0 && net_copies_bad == 0 && net_worst < 6);
    net_run(0, 5, 3000, 1);                            // arrivé en plein combat
    check(45, net_phase_bad == 0 && net_copies_bad == 0 && net_worst < 6);
    for (i = 2000, n = 0; i < NET_FRAMES - 200 && !(track[i].copies && track[i - 40].copies && track[i + 250].copies); i++)
        ;
    net_run(0, 5, i, 1);                               // arrivé après la naissance d'une copie : elle est créée
    check(46, i < NET_FRAMES - 200 && net_late > 0 && net_phase_bad == 0 && net_copies_bad == 0);
    check(47, ext365_boss_net == 0 && clean());     // hors de l'arène : 6x19 reste au jeu
    // le numéro 0 revient dans le combat que mène le numéro 1 : il le suit, avec son boss neuf (phase 366b)
    net_run(1, 0, 0, 1);
    check(48, sent_n > 40 && sent_bad == 0);
    net_run(0, 5, 3000, 0);
    check(49, net_mine == 0 && net_phase_bad == 0 && net_copies_bad == 0 && net_worst < 6 && clean());
    // le chef se signale toutes les 150 images : un seul rappel, et celui qui revient ne commence pas son propre combat
    for (n = -1, i = 0; i < sent_n; i++)
        if (((unsigned char *)sent[i].w)[4] == 0xFF)
            n = i;
    online = both = chief = 1;
    local_slot = 0;
    b = make(0);
    demo0.flags = 1;
    if (n >= 0)
        ext365_boss_net(sent[n].w);
    long s0 = sent_n;
    for (i = 0; i < 1500; i++)
        frame();
    check(50, n >= 0 && sent_n == s0 && b->e.phase == 30);
    online = both = 0;
    destroy(b);
    drain();
    ext174_dragon_release_assets();
    return nres;
}

}
