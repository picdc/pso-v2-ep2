// Phase 193, lot 193a (docs/dc/313a-olga-forme1.md) : structures DC de la première forme d'Olga Flow (olga1.cpp), de ses
// objets (olga1_fx.cpp) et de l'essai. Interface avec le contrôleur : olga193.h (lien vers ext/enemy193/include/olga193.h), inclus en premier.
// Symboles exportés : préfixe ext193a_. Déplacements DC : TObjEneDD_ST (decomp/tests/mwshc/units).
#ifndef OLGA1_H
#define OLGA1_H

#include "include/olga193.h"
#include "include/net193.h"

extern "C" {

struct OlSphere {                   // sphère de collision DC (0x2C)
    Vec3f local;                    // +0x00
    float r0, r1;                   // +0x0C
    long shape;                     // +0x14
    unsigned long flags;            // +0x18 : bit 1, la sphère compte
    Vec3f world;                    // +0x1C
    float r2;                       // +0x28
};

struct OlObj {                      // TObject : champs communs
    const char *name;               // +0x000
    unsigned short flags;           // +0x004 (bit 0 : à détruire ; 0x10 : pas de rendu)
    char _pad_0006[0x08 - 0x06];
    OlObj *prev, *next, *parent, *child;  // +0x008
    void **vt;                      // +0x018
    unsigned short task_time;       // +0x01C
    unsigned short size;            // +0x01E
};                                  // 0x20

struct OlEnemy {                    // TObjEneDD_ST du DC jusqu'à +0x3DC
    OlObj o;
    unsigned short entity_id;       // +0x020
    char _pad_0022[0x28 - 0x22];
    NjTexList *texlist;             // +0x028
    short room;                     // +0x02C
    char _pad_002E[0x30 - 0x2E];
    short set_index;                // +0x030 : rang dans map_enemy_states
    short f_0032;
    unsigned long entity_flags;     // +0x034
    NjObject *model;                // +0x038
    Vec3f pos;                      // +0x03C
    Vec3f prev_pos;                 // +0x048
    char _pad_0054[0x60 - 0x54];
    long angle_x, angle_y, angle_z; // +0x060
    Vec3f scale;                    // +0x06C
    Vec3f effect_pos;               // +0x078
    char _pad_0084[0xDC - 0x84];
    OlSphere *spheres;              // +0x0DC
    long sphere_count;              // +0x0E0
    char _pad_00E4[0xE8 - 0xE4];
    unsigned long motion_ctrl;      // +0x0E8 (4 : fondu entre deux motions)
    char _pad_00EC[0xF8 - 0xEC];
    float motion_frame;             // +0x0F8 (en fondu : taux)
    char _pad_00FC[0x11C - 0xFC];
    NjMotion *link_motion[2];       // +0x11C : NJS_MOTION_LINK lu par entity_draw_simple_motion en fondu
    float link_frame[2];            // +0x124
    char _pad_012C[0x130 - 0x12C];
    NjMotion *motion;               // +0x130
    char _pad_0134[0x184 - 0x134];
    float *stats;                   // +0x184
    char _pad_0188[0x198 - 0x188];
    short max_hp;                   // +0x198
    char _pad_019A[0x30A - 0x19A];
    short phase;                    // +0x30A : copie de la phase GC, pour qui la lit
    char _pad_030C[0x324 - 0x30C];
    Vec3f center;                   // +0x324
    short current_hp;               // +0x330
    char _pad_0332[0x3DC - 0x332];
};                                  // 0x3DC

// canal de motion (GC +0x444 et +0x460, 0x1C) : 0 jambes, 1 corps
struct OlChan { NjMotion *motion; float frame, speed, fade, fade_speed; NjMotion *prev; float prev_frame; };

#define OL_BODY 11                  // points du corps (GC +0x578)
#define OL_LEGS 7                   // points des jambes (GC +0x5FC)
#define OL_HIST 32
#define OL_EMIT 4

struct Olga1 {                      // TBoss6Type1 (GC 0x684)
    OlEnemy e;
    long phase;                     // GC +0x374
    long hist[OL_HIST];             // GC +0x378 : dernières phases, la plus récente en tête
    long duration, left;            // GC +0x40C, +0x410
    long mode;                      // GC +0x414 : 0 en haut, 1 en bas
    unsigned long spheres_on;       // GC +0x418 : bit 1 corps, bit 2 jambes
    long rnd;                       // GC +0x41C : octet tiré à chaque envoi (0..126)
    Vec3f target;                   // GC +0x420
    long flipped;                   // GC +0x438 : angle_x vers 0x8000
    long motion_set, motion_mode;   // GC +0x43C, +0x440
    OlChan chan[2];                 // GC +0x444, +0x460
    long mv[12];                    // GC +0x47C..+0x4A8, voir MV_*
    long bp_kakusan, bp_mine;       // dégâts des tirs éparpillés (0x2B f1) et des mines (0x2D f0)
    float bp_homing;                // virage des tirs éparpillés (0x2F f4)
    long weak;                      // GC +0x4AC
    long marked_hp;                 // GC +0x4B0
    float centop_k;                 // GC +0x4B4
    long n_float, n_top, n_top_d, n_btm_d;  // GC +0x4B8..+0x4C4
    Vec3f laser_prev;               // GC +0x4C8
    float flash, hp_ratio, ray;     // GC +0x4D4, +0x4D8, +0x4DC
    long mines, mines_dead;         // GC +0x4E0, +0x4E4
    float bob;                      // GC +0x4E8 : flottement
    long bob_a, bob_v, bob_t;
    void *emit[OL_EMIT];            // GC +0x4F8
    Vec3f strike_at;                // GC +0x56C
    Vec3f body[OL_BODY], legs[OL_LEGS];
    void *zanzo[2];                 // GC +0x400, +0x404 : traînées TBoss6Zanzo (zanzo193.cpp)
    UvScroll193 uv[2];              // GC +0x658, +0x66C
    OlObj *csn;                     // GC +0x680
    long frame;                     // GC +0x408
    OlObj child_root;               // traînées, tirs, boule
    void *hit_list;                 // IntList
    void *plot;                     // GC +0x3F8
    long rec[0x40 / 4];             // fiche DC de la forme, pour créer les mines
};

enum { MV_STRIKE = 0, MV_LASER, MV_RAY, MV_TKOF, MV_HURT0, MV_HURT1, MV_HURT_TOP, MV_HURT_BOMB, MV_SCREAM_A,
       MV_SCREAM_B, MV_MOVE1, MV_MOVE1_WEAK };

// ---- objets (olga1_fx.cpp) ----------------------------------------------------------------------------------------
struct OlKakusan {                  // TBoss6Kakusan (GC 0x58)
    OlObj o;
    unsigned short player;          // 0xFFFF : ne vise personne
    long damage, count;
    float step, homing;
    Vec3f at, vel, prev;
    void *ptcl;
};
struct OlShot {                     // TBoss6SwordShot (GC 0x38)
    OlObj o;
    Vec3f at;
    float radius;
    long count, damage;
};
struct OlGrav {                     // TBoss6GravBall (GC 0xF8)
    OlObj o;
    long state, count, count_b, round;
    float pull;
    long burst;
    Vec3f at;
    void *ptcl[9];
};
struct OlMine {                     // TBoss6Mine (GC 0x3D0)
    OlEnemy e;
    long counted;                   // GC +0x378 : prévient la forme à sa fin
    long angle;                     // GC +0x37C
    long state, count;              // GC +0x380, +0x38C
    unsigned long seed;             // GC +0x388
    long damage;                    // GC +0x384
    long rot_y, rot_x, spin;        // GC +0x390..+0x398
    float anim;                     // GC +0x39C
    long wait_a, spread, wait_b;    // GC +0x3A0..+0x3A8
    float reach;                    // GC +0x3AC
    Vec3f base;                     // GC +0x3B0
    Vec3f to;                       // GC +0x3BC
    float flash;                    // GC +0x3C8
    void *ptcl;                     // GC +0x3CC
};

void ol_fx_load(void);
void *ol_new(unsigned long size, void *parent, void **vt, const char *name);
void ol_free(void *o, short del);
void ol_drop(void *pp);
void *ol_particle(Vec3f *p, const long *ang, long id, long mode);
void ol_once(Vec3f *p, long id);
void *ol_list_new(void);
void ol_list_delete(void **list);
float ol_rand(void);
void ol_hurt(void *attacker, void *player, long type, long amount, void *list);   // sonde de coup DC au joueur
void ol_kakusan_create(Olga1 *b, Vec3f *at, Vec3f *vel, unsigned short player);
void ol_shot_create(Olga1 *b, Vec3f *at, float radius, long show);
void ol_grav_create(Olga1 *b, Vec3f *at);
long ol_mine_create(Olga1 *b, Vec3f *at, Vec3f *to, long angle, unsigned long seed);
long ol_boss_phase(void);           // phase de la forme vivante, -1 sans elle
void ol_mine_dead(void);            // une mine finie

extern Olga1 *ol_boss;
extern void *ol_vt[2 + 112];

// ---- données du disque GC ------------------------------------------------------------------------------------------
// tools/dc/enemy193a.py (convert) génère gc_data193a.cpp, qui remplace bp_dc.cpp (replis DC, sans disque).
// Entrées GC de BattleParamEntry_lab.dat : stats, attaques, résistances 0x2B (forme) et 0x2D (mines) ;
// mouvements 0x2B, 0x2D, 0x2F.
enum { BP_FORM = 0, BP_MINE = 1 };
enum { MOVE_FORM = 0, MOVE_MINE = 1, MOVE_EXTRA = 2 };
#define EXT193A_BP_WORDS (2 * 9 + 2 * 12 + 2 * 8 + 3 * 12)
extern const unsigned long *const ext193a_bp_table;        // [4 difficultés][EXT193A_BP_WORDS] ; 0 : entrées DC
struct Move193a { float f[6]; long i[6]; };
struct Bp193a { void *stats[2]; void *attack[2]; void *resist[2]; Move193a *move[3]; };
void ext193a_bp_get(Bp193a *out);                          // difficulté courante (8C480EC0)
// entrées GC de particleentrya31.dat citées par la ligne « @part193a » de olga1_fx.cpp, 0x98 octets ; 0 : repli
#define EXT193A_PTCL_N 15
#define EXT193A_PTCL_WORDS 38
extern const unsigned long *const ext193a_ptcl_table;

// ---- sons ----------------------------------------------------------------------------------------------------------
// Premier id DC des sons du lot : ligne « @se193a » de olga1.cpp, dans l'ordre de l'énumération. À accorder avec le
// paramètre first de add_sounds (tools/dc/enemy193a.py) ; le dernier numéro doit rester sous 0x80 (sdShotPlay).
#define EXT193A_SE 0x30038
enum { SE_GLIDE, SE_THUD, SE_TAKEOFF, SE_BOMB_LOOP, SE_BOMB, SE_LAND_LOOP, SE_FLOAT_LOOP, SE_SCREAM_LOOP, SE_RAY_LOOP,
       SE_SCREAM, SE_CHARGE, SE_SHOT_READY, SE_SWORD_READY, SE_TURN, SE_VOICE, SE_RISE, SE_HIT, SE_LASER, SE_SHOT,
       SE_SWING, SE_STRIKE, SE_MINES, SE_KAKUSAN, SE_GRAV_LOOP, SE_GRAV_END, SE_GRAV_PULL, SE_GRAV_GRAB, SE_MINE_BOOM,
       SE_MINE_DIVE, SE_MINE_RISE, SE_N };

typedef void (*Fn193a)(void *);
typedef long (*FnL193a)(void *);
#define VT193A(o, n) ((*(void ***)((char *)(o) + 0x18))[2 + (n)])

}

#endif
