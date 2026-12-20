// Phase 184, lot D : structures communes à l'Ill Gill (illgill.cpp), au Del Lily (lily.cpp) et à leur essai
// sous qemu-sh4 (selftest_184d.cpp). Symboles exportés : préfixe ext184d_.
// Déplacements DC : TObjEnemy (preuves TObjEneSaver.cpp et TObjEneMoja.cpp, symbols/class-fields.csv),
// TObjEneRe2Flower (preuve TObjEneRe2Flower.cpp), TObjAction (preuve TObjAction_8C043774.cpp).
#ifndef ENEMY184D_H
#define ENEMY184D_H

extern "C" {

struct Vec3f { float x, y, z; };
struct Ang3 { long x, y, z; };
struct NjObject;
struct BmlEntry { long flags, f_0004; NjObject *object; void *texlist; };
struct MotionEntry { long f_0000; void *motion; };
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
// descripteur de TBinModel_load_bml (8C03D954) : fichier libre, modèles et motions dans l'ordre du BML
struct BmlDesc { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
struct MotionDef { short mode, next; long bml; float speed; unsigned long flags; };          // 0x10
struct Sphere { float x, y, z, radius; long f_0010, f_0014; unsigned long flags; long f_001C[4]; };   // 0x2C
struct CharStats {                  // fiche de BattleParam (0x24)
    short atp, mst, evp, hp, dfp, ata, lck, esp;
    float height;                   // +0x10
    float f_0014;
    long tech_level;                // +0x18
    long exp;                       // +0x1C
    long f_0020;
};
struct BpAttack { short power, f_0002; long f_0004; float range; long half_angle; float f_0010; long f_0014[7]; };   // 0x30
struct BpMove { float f[6]; long i[6]; };                                                      // 0x30
struct VariantParams { float view_range; float speed; long turn; };
struct Attack { long kind; float power; };   // passé par valeur au slot 25

struct Fade {                       // TMaterialFadeAdditive (vtable 8C27531C), vptr en +0x14
    float color[4];
    float speed;
    void **vt;
    float level;
};
#define FADE_FRAMES 1
#define FADE_SHOW 2
#define FADE_HIDE 3
#define FADE_OUT 4
#define FADE_IN 5
#define FADE_BEGIN 6
#define FADE_END 7
#define FADE_VISIBLE 8

struct Ent {                        // champs DC lus sur une cible (joueur ou ennemi)
    const char *name;               // +0x000
    unsigned short flags;           // +0x004
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x018
    char _pad_001C[0x20 - 0x1C];
    unsigned short entity_id;       // +0x020
    char _pad_0022[0x34 - 0x22];
    unsigned long entity_flags;     // +0x034
    char _pad_0038[0x3C - 0x38];
    Vec3f pos;                      // +0x03C
    char _pad_0048[0x64 - 0x48];
    long angle_y;                   // +0x064
    char _pad_0068[0xDC - 0x68];
    Sphere *spheres;                // +0x0DC
    long sphere_count;              // +0x0E0
    char _pad_00E4[0x1CC - 0xE4];
    short res_thunder;              // +0x1CC
    short res_ice;                  // +0x1CE
    short res_dark;                 // +0x1D0
    char _pad_01D2[0x308 - 0x1D2];
    short player_type;              // +0x308
    char _pad_030A[0x324 - 0x30A];
    Vec3f center;                   // +0x324
    char _pad_0330[0x350 - 0x330];
    unsigned long player_flags;     // +0x350 (joueur ; 1 : immobilisé par 6x2C)
    char _pad_0354[0x37C - 0x354];
    unsigned long floor;            // +0x37C (joueur)
};

// Champs communs de TObjEnemy (0x390).
#define ENEMY_FIELDS \
    const char *name;               /* +0x000 */ \
    unsigned short flags;           /* +0x004 */ \
    char _pad_0006[0x18 - 0x06]; \
    void **vt;                      /* +0x018 */ \
    unsigned short task_time;       /* +0x01C */ \
    unsigned short size;            /* +0x01E */ \
    unsigned short entity_id;       /* +0x020 */ \
    char _pad_0022[0x28 - 0x22]; \
    void *texlist;                  /* +0x028 */ \
    char _pad_002C[0x34 - 0x2C]; \
    unsigned long entity_flags;     /* +0x034 */ \
    NjObject *model;                /* +0x038 */ \
    Vec3f pos;                      /* +0x03C */ \
    Vec3f prev_pos;                 /* +0x048 */ \
    Vec3f spawn_pos;                /* +0x054 */ \
    long angle_x;                   /* +0x060 */ \
    long angle_y;                   /* +0x064 */ \
    long angle_z;                   /* +0x068 */ \
    Vec3f scale;                    /* +0x06C */ \
    Vec3f effect_pos;               /* +0x078 */ \
    void *set_entry;                /* +0x084 */ \
    char _pad_0088[0x94 - 0x88]; \
    Vec3f floor_hit;                /* +0x094 */ \
    char _pad_00A0[0xDC - 0xA0]; \
    Sphere *spheres;                /* +0x0DC */ \
    long sphere_count;              /* +0x0E0 */ \
    char _pad_00E4[0xE8 - 0xE4]; \
    unsigned long motion_ctrl;      /* +0x0E8 (0x10 : motion finie, 4 : en pause) */ \
    long motion_flags;              /* +0x0EC (drapeaux de l'entrée : 4 attaque, 8 dégât) */ \
    short motion_index;             /* +0x0F0 */ \
    char _pad_00F2[0xF8 - 0xF2]; \
    float motion_frame;             /* +0x0F8 */ \
    float motion_frame_count;       /* +0x0FC */ \
    float motion_speed;             /* +0x100 */ \
    char _pad_0104[0x108 - 0x104]; \
    float move_speed;               /* +0x108 */ \
    char _pad_010C[0x110 - 0x10C]; \
    MotionDef *motion_table;        /* +0x110 */ \
    MotionEntry *motion_list;       /* +0x114 */ \
    char _pad_0118[0x158 - 0x118]; \
    Vec3f move_origin;              /* +0x158 */ \
    Vec3f dest;                     /* +0x164 */ \
    Vec3f floor_normal;             /* +0x170 */ \
    long dest_move_frames;          /* +0x17C */ \
    float action_frames;            /* +0x180 */ \
    CharStats *stats;               /* +0x184 */ \
    char _pad_0188[0x198 - 0x188]; \
    short max_hp;                   /* +0x198 */ \
    char _pad_019A[0x1B0 - 0x19A]; \
    short cur_dfp;                  /* +0x1B0 */ \
    char _pad_01B2[0x1B6 - 0x1B2]; \
    unsigned short killer_id;       /* +0x1B6 */ \
    unsigned long hit_flags;        /* +0x1B8 */ \
    char _pad_01BC[0x2BC - 0x1BC]; \
    unsigned long attribute_flags;  /* +0x2BC */ \
    char _pad_02C0[0x308 - 0x2C0]; \
    short player_type;              /* +0x308 */ \
    short phase;                    /* +0x30A */ \
    short phase_step;               /* +0x30C */ \
    char _pad_030E[0x318 - 0x30E]; \
    Vec3f velocity;                 /* +0x318 */ \
    Vec3f center;                   /* +0x324 */ \
    short current_hp;               /* +0x330 */ \
    short current_tp;               /* +0x332 */ \
    Ent *target;                    /* +0x334 */ \
    char _pad_0338[0x33C - 0x338]; \
    BpAttack *bp_attack;            /* +0x33C */ \
    char _pad_0340[0x350 - 0x340]; \
    long variant;                   /* +0x350 */ \
    unsigned short target_id;       /* +0x354 */ \
    short idle_wait_frames;         /* +0x356 */ \
    short phase_timer;              /* +0x358 */ \
    short prev_hp;                  /* +0x35A */ \
    char _pad_035C[0x36C - 0x35C]; \
    VariantParams *variant_params;  /* +0x36C */ \
    float entry_param1;             /* +0x370 */ \
    float entry_param2;             /* +0x374 */ \
    float entry_param3;             /* +0x378 */ \
    float entry_param4;             /* +0x37C */ \
    float entry_param5;             /* +0x380 */ \
    long entry_param6;              /* +0x384 */ \
    long entry_param7;              /* +0x388 */ \
    long drop_rt_index;             /* +0x38C */

struct Ill {                        // Ill Gill : TObjEnemy (0x390) + champs GC (GC + 0x1C)
    ENEMY_FIELDS
    Fade fade;                      // +0x390 (GC 0x374)
    long appearing;                 // +0x3AC (GC 0x390)
    long attack_index;              // +0x3B0 (GC 0x394 : 0, 1 poing, 2 ombre, 3 charge)
    long punch;                     // +0x3B4 (GC 0x398 : 1 gel, 2 foudre, 3 mort, autre : coup simple)
    long timer;                     // +0x3B8 (GC 0x39C)
    long death_timer;               // +0x3BC (GC 0x3A0)
    long hit_frame;                 // +0x3C0 (GC 0x3A4)
    long vis;                       // +0x3C4 (GC 0x3A8)
    float rush_dist;                // +0x3C8 (GC 0x3AC)
    Vec3f hand;                     // +0x3CC (GC 0x3B0 : nœud 0x32)
    Vec3f muzzle;                   // +0x3D8 (GC 0x3BC : nœud 0x2C)
    Vec3f trail0;                   // +0x3E4 (GC 0x3C8 : nœud 0x28)
    Vec3f trail1;                   // +0x3F0 (GC 0x3D4 : nœud 0x1B)
    Ent *rushed[4];                 // +0x3FC (GC 0x3E0 : joueurs déjà touchés par la charge)
    long rush_frames;               // +0x40C (GC 0x410)
    void *fx[3];                    // +0x410 (GC 0x414)
};                                  // 0x41C

struct Kage {                       // ombre : TObjControl (0x24) + champs ; GC TObjBase, 0x9C octets
    const char *name;
    unsigned short flags;           // +0x04
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x18
    char _pad_001C[0x24 - 0x1C];
    Vec3f pos;                      // +0x24
    long state;                     // +0x30 (GC 0x90 : 0 pose, 1 tient, 2 fin)
    long frames;                    // +0x34 (GC 0x94 : 180)
    unsigned short id;              // +0x38 (GC 0x98)
    short f_003A;
};                                  // 0x3C

struct Lily {                       // TObjEneRe2Flower DC, 0x448 octets
    ENEMY_FIELDS
    char _pad_0390[0x394 - 0x390];
    long after_flinch_phase;        // +0x394
    char _pad_0398[0x3AC - 0x398];
    Ent *flower_target;             // +0x3AC
    char _pad_03B0[0x3E0 - 0x3B0];
    unsigned long flower_flags;     // +0x3E0 (2 rafale demandée, 4 en rafale, 8 fondu, 0x400 Nar, 0x800 Del)
    char _pad_03E4[0x3F0 - 0x3E4];
    long hit_effect_delay;          // +0x3F0
    long burst_tint;                // +0x3F4
    Vec3f bomb_origin;              // +0x3F8
    Vec3f charge_pos;               // +0x404
    Fade fade;                      // +0x410
    long frames;                    // +0x42C
    long counter;                   // +0x430
    long melee_ends;                // +0x434
    long f_0438;                    // +0x438
    long burst_spin;                // +0x43C
    float sink_depth;               // +0x440
    Ent *charge_particles;          // +0x444
};                                  // 0x448

typedef void (*Fn)(void *);
typedef long (*FnL)(void *);
#define VT(o, n) (((Ent *)(o))->vt[2 + (n)])
#define FADE_CALL(f, n) (((FnL)(f)->vt[2 + (n)])(f))

// ---- données du disque GC (générées par tools/dc/enemy184d.py, hors dépôt) ---------------------
// 4 difficultés, BattleParamEntry_lab.dat ; 0 sans table (bp_dc.cpp) : fiches DC.
// Ill Gill : stats 9, attaques 4 x 12, résistances 8, mouvement 12 mots. Del Lily : 9, 12, 8, 12.
extern const unsigned long *const ext184d_ill_bp_table;
extern const unsigned long *const ext184d_lily_bp_table;
#define ILL_BP_WORDS (9 + 48 + 8 + 12)
#define LILY_BP_WORDS (9 + 12 + 8 + 12)
// Particules GC 0x222..0x224 (particleentrya35.dat) au format DC (0x98 octets). 0 : particules DC voisines.
extern const unsigned long *const ext184d_particle_table;

// ---- interface ----------------------------------------------------------------------------------
void ext184d_illgill_load_assets(void);
void ext184d_illgill_release_assets(void);
void *ext184d_illgill_create(void *rec);
void ext184d_lily_load_assets(void);
void ext184d_lily_release_assets(void);
void *ext184d_lily_create(void *rec);

}

#endif
