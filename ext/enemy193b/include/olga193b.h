// Phase 193, lot 193b (docs/dc/313b-olga-forme2.md) : déclarations de la seconde forme d'Olga Flow (olga2.cpp), de ses
// objets (olga2_fx.cpp), de ses paramètres (bp193b.cpp) et de l'essai. olga193.h (interface commune) d'abord.
// Symboles exportés : préfixe ext193b_. Déplacements DC : TObjEneDD_ST (decomp/tests/mwshc/units).
#ifndef OLGA193B_H
#define OLGA193B_H

#include "include/olga193.h"
#include "include/net193.h"

extern "C" {

// ---- objets DC ------------------------------------------------------------------------------------------------------
struct ObSphere {                   // sphère de collision DC (0x2C)
    Vec3f local;                    // +0x00
    float r0, r1;                   // +0x0C
    long shape;                     // +0x14
    unsigned long flags;            // +0x18 (0x4000000 : touchée cette image)
    Vec3f world;                    // +0x1C
    float r2;                       // +0x28
};
struct ObMotionDef { short mode, next; long bml; float speed; unsigned long flags; };   // 1 boucle, 2 suite, 3 arrêt
struct ObHit { long kind; float power; };                   // Attack DC, passée par valeur (receive_attack)

struct ObObj {                      // TObject : champs communs
    const char *name;               // +0x000
    unsigned short flags;           // +0x004 (bit 0 : à détruire ; 0x10 : pas de rendu)
    char _pad_0006[0x08 - 0x06];
    ObObj *prev, *next, *parent, *child;    // +0x008 : le premier enfant pointe sur le dernier (8C0330E4)
    void **vt;                      // +0x018
    unsigned short task_time;       // +0x01C
    unsigned short size;            // +0x01E
};                                  // 0x20

struct ObEnemy {                    // partie commune aux TObjEneDD du DC (joueurs compris jusqu'à +0x334)
    ObObj o;
    unsigned short entity_id;       // +0x020
    char _pad_0022[0x28 - 0x22];
    NjTexList *texlist;             // +0x028
    short room;                     // +0x02C
    char _pad_002E[0x30 - 0x2E];
    short set_index;                // +0x030
    short f_0032;
    unsigned long entity_flags;     // +0x034 (0x200 touché, 0x800 mort)
    NjObject *model;                // +0x038
    Vec3f pos;                      // +0x03C
    char _pad_0048[0x60 - 0x48];
    long angle_x, angle_y, angle_z; // +0x060
    Vec3f scale;                    // +0x06C
    char _pad_0078[0xDC - 0x78];
    ObSphere *spheres;              // +0x0DC
    long sphere_count;              // +0x0E0
    char _pad_00E4[0xE8 - 0xE4];
    unsigned long motion_ctrl;      // +0x0E8 (4 en fondu, 0x10 motion finie)
    unsigned long motion_flags;     // +0x0EC
    short motion_index;             // +0x0F0
    short loaded_motion;            // +0x0F2
    char _pad_00F4[0xF8 - 0xF4];
    float motion_frame;             // +0x0F8
    float motion_frames;            // +0x0FC
    float motion_speed;             // +0x100
    char _pad_0104[0x110 - 0x104];
    ObMotionDef *motion_table;      // +0x110
    MotionEntry *motion_list;       // +0x114
    char _pad_0118[0x184 - 0x118];
    float *stats;                   // +0x184
    char _pad_0188[0x198 - 0x188];
    short max_hp;                   // +0x198
    char _pad_019A[0x1B6 - 0x19A];
    unsigned short killer_id;       // +0x1B6 (GC +0x2D4)
    char _pad_01B8[0x306 - 0x1B8];
    unsigned short last_attacker_id;// +0x306
    char _pad_0308[0x30A - 0x308];
    short phase;                    // +0x30A
    char _pad_030C[0x324 - 0x30C];
    Vec3f center;                   // +0x324
    short current_hp;               // +0x330
    char _pad_0332[0x36C - 0x332];
    void *variant_params;           // +0x36C
    char _pad_0370[0x398 - 0x370];
    float wall_margin;              // +0x398
    char _pad_039C[0x3DC - 0x39C];
};                                  // 0x3DC : TObjEneDD_ST

// ---- paramètres GC (BattleParamEntry_lab.dat) -----------------------------------------------------------------------
// tools/dc/enemy193b.py (convert) génère gc_data193b.cpp, qui remplace bp_dc.cpp (replis, sans disque).
enum { BP_OLGA = 0, BP_MAG = 1, BP_MINE = 2, BP_KINDS = 3 };        // entrées 0x2C, 0x2E, 0x2D
enum { MV_OLGA = 0, MV_MINE = 1, MV_MAG = 2, MV_SPEED = 3, MV_KINDS = 4 };   // entrées 0x2C, 0x2D, 0x2E, 0x2F
#define EXT193B_BP_WORDS (3 * 9 + 3 * 12 + 3 * 8 + 4 * 12)
extern const unsigned long *const ext193b_bp_table;         // [4 difficultés][EXT193B_BP_WORDS] ; 0 : entrées DC
struct ObMove { float f[6]; long i[6]; };
struct ObBp { void *stats[BP_KINDS]; void *attack[BP_KINDS]; void *resist[BP_KINDS]; ObMove *move[MV_KINDS]; };
void ext193b_bp_get(ObBp *out);                            // difficulté courante (8C480EC0)

// ---- particules ------------------------------------------------------------------------------------------------------
// Genres GC de la ligne « @part193b » de olga2_fx.cpp, 0x98 octets chacun, au format DC (particleentrya31.dat ; sous
// 0x200 : particleentry.dat). Sans disque : ptcl 0 et repli sur une entrée DC.
#define EXT193B_PTCL_N 33
#define EXT193B_PTCL_WORDS 38
extern const unsigned long *const ext193b_ptcl_table;

// ---- sons ------------------------------------------------------------------------------------------------------------
// Ids DC à partir de EXT193B_SE, dans l'ordre de la ligne « @se193b » de olga2.cpp (40 au plus : 0x30058..0x3007F).
// RAM son : la part de la forme est d'environ 170 Ko ; les sons gardés (SE_KEPT premiers) y tiennent. Les autres
// (ligne « @se193b_omis ») ne sont pas joués : ext193b_se et ext193b_se_hold les ignorent.
#define EXT193B_SE 0x30058
enum { SE_STEP, SE_TURN, SE_JUMP, SE_KAMAE_F, SE_KAMAE_L, SE_KAMAE_R, SE_IAI, SE_IAI_F, SE_WAVE, SE_DPB_ON, SE_DPB_HIT,
       SE_ROCKS, SE_CRUSH, SE_LAND, SE_BSK_HIT, SE_SOUL, SE_SEARCH, SE_GLARE, SE_MAG_LOOP, SE_MAG_CHARGE, SE_MAG_DEAD,
       SE_MAG_HIT, SE_MAG_REVIVE, SE_POSSESS_HIT, SE_MINE, SE_KEPT,
       SE_JUMP2 = SE_KEPT, SE_DPB_CALL, SE_DPB, SE_BSK_LOOP, SE_BSK_CHG, SE_BSK_START, SE_INFO, SE_WEAK0, SE_WEAK1, SE_WEAK2,
       SE_WEAK3, SE_RES1, SE_RES2, SE_RES3, SE_RES4, SE_N };

typedef void (*ObFn)(void *);
typedef long (*ObFnL)(void *);
#define VTB(o, n) ((*(void ***)((char *)(o) + 0x18))[2 + (n)])

// ---- forme ---------------------------------------------------------------------------------------------------------
#define OB_NODES 19
#define OB_EMITTERS 14
#define OB_HIST 32
struct Olga2 {
    ObEnemy e;
    ObObj child_root;               // rochers, vagues, poussières : détruits avec la forme
    void *plot;
    long phase, hist[OB_HIST];      // GC +0x374 et l'historique +0x378
    long timer, timer0;             // GC +0x460, +0x45C
    unsigned long pflags;           // GC +0x474 : 1 vulnérable
    long rnd, iai;                  // GC +0x478, +0x47C
    unsigned short target, candidate, possessed;   // GC +0x466, +0x464, +0x55C
    short f_pad;
    long defend;                    // GC +0x46C
    long iai_count;                 // GC +0x470
    long bwait;                     // GC +0x420
    long third;                     // GC +0x424
    long berserk;                   // GC +0x418
    float blend;                    // GC +0x41C : 0 corps normal, 1 corps furieux
    long weak, resist_kind;         // GC +0x2E4 (rang du masque), +0x42C (1 feu, 2 glace, 3 foudre, 4 lumière)
    long weak_next, kind_next;      // GC +0x428, +0x430 : envoyés avec la décision
    long elem_timer, elem_loud;     // GC +0x518, +0x51C
    long dmg, hp_snap, hp_prev;     // GC +0x4F4, +0x4F0, +0x4F8
    float tint;                     // GC +0x4FC
    long turn_done, turn_se;        // GC +0x504, +0x508
    long foot_down[2];              // GC +0x554
    long foot_side;                 // GC +0x520
    Vec3f foot_prev, walk_delta;    // GC +0x530, +0x524
    Vec3f walk_to, jump_from;       // GC +0x484, +0x50C
    Vec3f nodes[OB_NODES];          // GC +0x59C (après le dessin)
    Vec3f nodes_prev[OB_NODES];     // GC +0x680 (image précédente)
    Vec3f drawn_at;
    void *emitter[OB_EMITTERS];     // GC +0x77C
    struct ObMag *mag[2];           // GC +0x410, +0x414
    long dead;                      // phase 0x23 atteinte
    unsigned short hitters[4];      // joueurs qui l'ont touchée (GC : tableau u16 de +0xFC)
    // tables propres (motions : vitesses de marche par forme)
    ObMotionDef motions[15];
    // stats et résistances, copiées (élément faible propre)
    unsigned long resist[8];
    // paramètres (GC +0x4B4..+0x4EC)
    long p_stomp, p_possess, p_bj_wait, p_dpb_at, p_bsk_at, p_bsk_end, p_kamae, p_pct3, p_pct6, p_info;
    float p_walk[2], p_walk3[2], p_bsk_k;
};

struct ObMag {                      // TBoss6Mag
    ObEnemy e;
    Olga2 *olga;                    // 0 : la forme n'est plus là (le mag se détruit)
    long side;                      // 0 épaule gauche (nœud 14), 1 droite (nœud 15)
    long phase, timer;              // 0 épaule, 1 retour, 2 chasse, 3 tir, 4 mort, 5 réveil
    long attached;                  // GC +0x40C : rester sur l'épaule
    long dead_wait;                 // GC +0x3C0 (MAG f0, 150 par défaut)
    float charge, charge2;          // GC +0x3B8, +0x3BC
    float speed_k;                  // GC +0x3C4 (MAG f1, 2 par défaut)
    float tint, grey;               // GC +0x3F8, +0x400
    long counter;                   // GC +0x3C8
    long hp_prev;                   // GC +0x404
    unsigned short target;          // GC +0x408
    short f_pad;
    void *emitter[4];               // 0 mort, 1 charge (DPB), 2 garde, 3 tir
    ObMotionDef motions[5];
};

struct ObMine {                     // TBoss6MagMine
    ObEnemy e;
    long phase, timer;              // 0 vol, 1 sortie, 2 armée, 3 explose, 4 détruite
    long roll;                      // GC +0x3A4 : tirage du statut (0..99)
    long spin;                      // GC +0x3AC
    float frame;                    // GC +0x398
    Vec3f vel, at;                  // GC +0x378, +0x384
    void *emitter;                  // GC +0x3B0
};

// ---- olga2.cpp ------------------------------------------------------------------------------------------------------
extern ObBp ext193b_bp;
extern void *ext193b_vt[2 + 112];
long ext193b_possessed_alive(Olga2 *o);
void ext193b_add_damage(Olga2 *o, long n);                  // dégâts d'un mag comptés à la forme (GC 802BBE3C)
extern long ext193b_rec[0x40 / 4];                          // entrée de set de la forme (copie pour les mags et mines)

// ---- olga2_fx.cpp ---------------------------------------------------------------------------------------------------
void ext193b_fx_load(void);
void ext193b_fx_release(void);
void ext193b_bind(Olga2 *o);                               // forme vivante (création), 0 à sa destruction
void *ext193b_new(unsigned long size, void *parent, void **vt, const char *name);
void ext193b_free(void *o, short del);
float ext193b_rand(void);                                  // 0..1
void ext193b_seed(long s);                                 // >= 0 : tirages d'une graine commune ; -1 : ceux du jeu
void ext193b_net_rocks(Olga2 *o, NetBits *c);
void ext193b_net_mines(Olga2 *o, NetBits *c);
void *ext193b_particle(const Vec3f *p, long genre, long once);   // genre GC ; once 1 : bouffée, 0 : émetteur
void ext193b_emit_on(void **slot, const Vec3f *p, long genre);
void ext193b_emit_off(void **slot);
void ext193b_se(long n, const Vec3f *p);
void ext193b_se_hold(long n, void *owner, const Vec3f *p);
void ext193b_strike(void *src, void *player, long amount);  // coup GC : receive_attack {0, n}
// rochers (TBoss6Rock, 32 places)
void ext193b_rocks_reset(void);
void ext193b_rocks_run(Olga2 *o);
void ext193b_rocks_render(void);
void ext193b_rocks_fall(Olga2 *o, long param);             // GC 802BA780
void ext193b_rocks_break_near(const Vec3f *p, float radius);   // GC 80352F70
long ext193b_rocks_push(Vec3f *p, float radius);           // GC 80353054
long ext193b_rock_sheltered(Olga2 *o, const Vec3f *p);     // GC 802B91FC
long ext193b_rocks_live(void);
long ext193b_rocks_wanted(void);
void ext193b_rocks_clear(void);
// objets
void ext193b_wave(Olga2 *o, long phase);                    // GC 802BB408
void ext193b_dpb(Olga2 *o, const Vec3f *at, float radius);  // GC 8035D054
void ext193b_rock_chase(Olga2 *o);                          // GC 802BA524
void ext193b_soul(Olga2 *o, const Vec3f *from, unsigned short to_player, long frames, long back);
void ext193b_hyoui(Olga2 *o, unsigned short player, long back, long frames);
// mags et mines
ObMag *ext193b_mag_create(Olga2 *o, long side);
void ext193b_mag_attach(Olga2 *o, long on);                 // GC 802BAEFC (1) et 802BAF54 (0)
long ext193b_mag_alive(ObMag *m);                           // GC 8032DB54
void ext193b_mag_kill_all(Olga2 *o);
void ext193b_mine_create(ObMag *m, const Vec3f *at);
extern long ext193b_objects;                               // objets du lot vivants (essai)

}

#endif
