// @flags -O4 -cw_inline noauto
// Phase 503 (docs/dc/649-garde-fous-alignement.md) : FILET à l'exécution, option de construction --filet-alignement. Absent par défaut.
//
// Le SH-4 lève une erreur d'adresse (code 0x0E0 en lecture, 0x100 en écriture) pour un accès de 16 ou 32 bits mal aligné. Le
// traitant par défaut du SDK (syIntBrkRteRte) arrête tout : sur la console, l'image se fige. Ici, l'accès est refait octet par
// octet, puis le programme reprend à l'instruction suivante. Le code d'origine du jeu est couvert comme le nôtre.
//
// Retour : syIntMasterISR_2 (8C3799D8) range tout le programme interrompu sur la pile d'interruption, appelle le traitant de la
// table (VBR + 0x200 + (code - 0x200) / 8, r4 = code), puis recharge tout depuis cette pile et fait rte. Il suffit donc de
// changer les valeurs rangées. Du haut (syIntIntStack) vers le bas : SSR, SPC, PR, GBR, VBR, MACH, MACL, r14 à r0, SR, FPUL,
// FPSCR, fr15 à fr0 (banc 0), fr15 à fr0 (banc 1). r15 du programme : syIntLastStack, rechargé à la sortie.
//
// Ce n'est pas une réparation : chaque accès rattrapé coûte des centaines d'instructions, et signale un défaut à corriger.
// ext503_compteur doit valoir 0 dans tous les bancs. Le bord de l'image devient magenta au premier rattrapage.
// Non rattrapé (laissé au traitant d'avant) : exception pendant une interruption, adresse qui n'est pas celle de l'instruction,
// fmov de 64 bits (FPSCR.SZ), instruction qui n'est pas un mov.w, un mov.l ou un fmov.s, rte.
extern "C" {
void vsync_callback(void);                               // 8C01C268
// @sym 8C01C268 vsync_callback
void syIntBrkRteRte(long code);                          // 8C37923C : traitant par défaut du SDK
// @sym 8C37923C syIntBrkRteRte
extern unsigned long syIntLastStack;                     // 8C379B74 : r15 du programme interrompu
extern unsigned long syIntIntStack;                      // 8C379B78 : haut de la pile d'interruption
extern long syIntNest;                                   // 8C379B80 : 1 dans le traitant d'une exception du programme principal
// @sym 8C379B74 syIntLastStack
// @sym 8C379B78 syIntIntStack
// @sym 8C379B80 syIntNest

#define REG(a) (*(volatile unsigned long *)(a))
#define TEA 0xFF00000C
#define VO_BORDER 0xA05F8040
#define F_FR1 0                       // fr0 à fr15 quand FPSCR.FR = 1
#define F_FR0 16                      // fr0 à fr15 quand FPSCR.FR = 0
#define F_FPSCR 32
#define F_R0 35
#define F_GBR 53
#define F_PR 54
#define F_SPC 55
#define F_SSR 56
#define RB 0x20000000

unsigned long ext503_compteur;        // accès rattrapés depuis le démarrage
unsigned long ext503_pc;              // dernier : adresse de l'instruction
unsigned long ext503_adresse;         // dernier : adresse lue ou écrite
unsigned long ext503_refus;           // erreurs d'adresse laissées au traitant d'avant
long ext503_bord = 1;                 // 0 : ne touche pas au bord de l'image (bancs sans vidéo)
static void (*ext503_avant[2])(long);

// Le programme a ses registres r0 à r7 dans l'autre banc quand son SR.RB n'est pas celui du traitant. Pas d'assembleur dans une
// source de l'extension : le code machine est écrit ici. rts ; stc rN_bank,r0 — rts ; ldc r4,rN_bank — rts ; stc sr,r0 —
// rts ; stc vbr,r0.
static const unsigned short ext503_lire[16] = { 0x000B, 0x0082, 0x000B, 0x0092, 0x000B, 0x00A2, 0x000B, 0x00B2,
                                                0x000B, 0x00C2, 0x000B, 0x00D2, 0x000B, 0x00E2, 0x000B, 0x00F2 };
static const unsigned short ext503_ecrire[16] = { 0x000B, 0x448E, 0x000B, 0x449E, 0x000B, 0x44AE, 0x000B, 0x44BE,
                                                  0x000B, 0x44CE, 0x000B, 0x44DE, 0x000B, 0x44EE, 0x000B, 0x44FE };
static const unsigned short ext503_sr[2] = { 0x000B, 0x0002 };
static const unsigned short ext503_vbr[2] = { 0x000B, 0x0022 };

struct Filet {
    unsigned long *f;                 // pile d'interruption
    long autre_banc;
};

static unsigned long reg(Filet *c, long n) {
    if (n == 15)
        return syIntLastStack;
    if (n < 8 && c->autre_banc)
        return ((unsigned long (*)(void))(ext503_lire + 2 * n))();
    return c->f[F_R0 + n];
}

static void set_reg(Filet *c, long n, unsigned long v) {
    if (n == 15)
        syIntLastStack = v;
    else if (n < 8 && c->autre_banc)
        ((void (*)(unsigned long))(ext503_ecrire + 2 * n))(v);
    else
        c->f[F_R0 + n] = v;
}

static long sext(unsigned long v, long bits) {
    long s = 32 - bits;
    return (long)(v << s) >> s;
}

// Rend 1 et l'adresse de la suite si op est un branchement retardé ; le registre PR est posé pour bsr, bsrf et jsr.
static long branche(Filet *c, unsigned long op, unsigned long pc, unsigned long *suite) {
    unsigned long n = (op >> 8) & 15, t = c->f[F_SSR] & 1;
    switch (op >> 12) {
    case 0xA:
    case 0xB:
        *suite = pc + 4 + 2 * sext(op, 12);
        if ((op >> 12) == 0xB)
            c->f[F_PR] = pc + 4;
        return 1;
    case 0x8:
        if ((op & 0xFD00) != 0x8D00)
            return 0;
        *suite = (((op >> 9) & 1) != t) ? pc + 4 + 2 * sext(op, 8) : pc + 4;      // 8D : bt/s ; 8F : bf/s
        return 1;
    case 0x4:
        if ((op & 0xFF) != 0x2B && (op & 0xFF) != 0x0B)
            return 0;
        *suite = reg(c, n);
        if ((op & 0xFF) == 0x0B)
            c->f[F_PR] = pc + 4;
        return 1;
    case 0x0:
        if (op == 0x000B) {
            *suite = c->f[F_PR];
            return 1;
        }
        if ((op & 0xFF) != 0x23 && (op & 0xFF) != 0x03)
            return 0;
        *suite = pc + 4 + reg(c, n);
        if ((op & 0xFF) == 0x03)
            c->f[F_PR] = pc + 4;
        return 1;
    }
    return 0;
}

// Refait l'accès fautif. Rend 0 si ce n'est pas un accès mal aligné que l'on sait refaire.
static long rattrape(void) {
    Filet c;
    unsigned long pc, op, suite, a, v, n, m, d, tea = REG(TEA), *fr;
    long w, ecrit, cible, flottant = 0, k;
    unsigned char *p;
    c.f = (unsigned long *)(syIntIntStack - 0xE4);
    c.autre_banc = ((c.f[F_SSR] ^ ((unsigned long (*)(void))ext503_sr)()) & RB) != 0;
    pc = c.f[F_SPC];
    if (pc & 1)
        return 0;
    op = *(unsigned short *)pc;
    suite = pc + 2;
    if (branche(&c, op, pc, &suite))
        op = *(unsigned short *)(pc + 2);                 // l'instruction fautive est dans le créneau de retard
    n = (op >> 8) & 15;
    m = (op >> 4) & 15;
    d = op & 15;
    ecrit = 0;
    cible = n;
    switch (op >> 12) {
    case 0x6:                                             // mov.w|l @Rm,Rn ; @Rm+,Rn
        if (d != 1 && d != 2 && d != 5 && d != 6)
            return 0;
        w = (d & 3) == 1 ? 2 : 4;
        a = reg(&c, m);
        if (d > 4 && m != n)
            set_reg(&c, m, a + w);
        break;
    case 0x2:                                             // mov.w|l Rm,@Rn ; Rm,@-Rn
        if (d != 1 && d != 2 && d != 5 && d != 6)
            return 0;
        w = (d & 3) == 1 ? 2 : 4;
        ecrit = 1;
        v = reg(&c, m);
        a = reg(&c, n);
        if (d > 4) {
            a -= w;
            set_reg(&c, n, a);
        }
        break;
    case 0x0:                                             // mov.w|l Rm,@(R0,Rn) ; @(R0,Rm),Rn
        if (d == 5 || d == 6) {
            ecrit = 1;
            v = reg(&c, m);
            a = reg(&c, 0) + reg(&c, n);
        } else if (d == 0xD || d == 0xE)
            a = reg(&c, 0) + reg(&c, m);
        else
            return 0;
        w = (d & 3) == 1 ? 2 : 4;
        break;
    case 0x5:                                             // mov.l @(disp,Rm),Rn
        w = 4;
        a = reg(&c, m) + 4 * d;
        break;
    case 0x1:                                             // mov.l Rm,@(disp,Rn)
        w = 4;
        ecrit = 1;
        v = reg(&c, m);
        a = reg(&c, n) + 4 * d;
        break;
    case 0x8:                                             // mov.w R0,@(disp,Rn) ; @(disp,Rm),R0
        if (n != 1 && n != 5)
            return 0;
        w = 2;
        a = reg(&c, m) + 2 * d;
        cible = 0;
        if (n == 1) {
            ecrit = 1;
            v = reg(&c, 0);
        }
        break;
    case 0xC:                                             // mov.w|l R0,@(disp,GBR) ; @(disp,GBR),R0
        if (n != 1 && n != 2 && n != 5 && n != 6)
            return 0;
        w = (n & 3) == 1 ? 2 : 4;
        a = c.f[F_GBR] + w * (op & 0xFF);
        cible = 0;
        if (n < 4) {
            ecrit = 1;
            v = reg(&c, 0);
        }
        break;
    case 0xF:                                             // fmov.s, 32 bits seulement
        if (d < 6 || d > 0xB || (c.f[F_FPSCR] & 0x100000))
            return 0;
        flottant = 1;
        w = 4;
        fr = c.f + ((c.f[F_FPSCR] & 0x200000) ? F_FR1 : F_FR0);
        if (d == 6)
            a = reg(&c, 0) + reg(&c, m);
        else if (d == 7)
            a = reg(&c, 0) + reg(&c, n);
        else if (d == 8 || d == 9) {
            a = reg(&c, m);
            if (d == 9)
                set_reg(&c, m, a + 4);
        } else {
            a = reg(&c, n);
            if (d == 0xB) {
                a -= 4;
                set_reg(&c, n, a);
            }
        }
        if (d == 7 || d >= 0xA) {
            ecrit = 1;
            v = fr[m];
        }
        break;
    default:
        return 0;
    }
    if (a != tea || !(a & (w - 1)))
        return 0;
    p = (unsigned char *)a;
    if (ecrit) {
        for (k = 0; k < w; k++)
            p[k] = (unsigned char)(v >> (8 * k));
    } else {
        v = 0;
        for (k = w - 1; k >= 0; k--)
            v = (v << 8) | p[k];
        if (flottant)
            fr[n] = v;
        else
            set_reg(&c, cible, w == 2 ? (unsigned long)sext(v, 16) : v);
    }
    c.f[F_SPC] = suite;
    ext503_compteur++;
    ext503_pc = pc;
    ext503_adresse = a;
    if (ext503_bord)
        REG(VO_BORDER) = 0xFF00FF;
    return 1;
}

// Traitants des codes 0x0E0 et 0x100, appelés par syIntMasterISR_2 (r4 = code), interruptions masquées.
void ext503_lecture(long code) {
    if (syIntNest == 1 && rattrape())
        return;
    ext503_refus++;
    ext503_avant[0](code);
}

void ext503_ecriture(long code) {
    if (syIntNest == 1 && rattrape())
        return;
    ext503_refus++;
    ext503_avant[1](code);
}

// Pose les deux traitants dans la table du SDK. Refait à chaque image : syIntInit peut la remettre à neuf.
void ext503_poser(unsigned long vbr) {
    void (**h)(long) = (void (**)(long))(vbr + 0x200 + (0x0E0 - 0x200) / 8);
    if (h[0] != ext503_lecture) {
        ext503_avant[0] = h[0] ? h[0] : syIntBrkRteRte;
        h[0] = ext503_lecture;
    }
    if (h[1] != ext503_ecriture) {                        // 0x100 : le mot suivant
        ext503_avant[1] = h[1] ? h[1] : syIntBrkRteRte;
        h[1] = ext503_ecriture;
    }
}

void ext503_vsync(void) {
    vsync_callback();
    ext503_poser(((unsigned long (*)(void))ext503_vbr)());
}

}
