// Phase 154, lot A (docs/dc/256a-gibbon.md) : structures DC de Ul Gibbon / Zol Gibbon (gibbon.cpp), de
// Gibbles (gibbles.cpp) et de leur essai sous qemu-sh4 (selftest.cpp).
// Déplacements DC : TObjEneDD_ST (preuve tests/mwshc/units/TObjEneBm5Wolf.cpp de pso-v2-decomp), TObjEnemy
// (preuve TObjEneMoja.cpp, symbols/class-fields.csv). Champs propres : à partir de 0x3DC (Gibbon) et 0x390
// (Gibbles), dans l'ordre des champs GC (GC + 0x1C) quand c'est possible.
#ifndef ENEMY154A_H
#define ENEMY154A_H

extern "C" {

struct Vec3f { float x, y, z; };
struct Vec3i { long x, y, z; };
struct NjObject;
struct NjMotion { void *mdata; unsigned long nb_frame; };
struct BmlEntry { long flags, f_0004; NjObject *object; void *texlist; };
struct MotionEntry { long f_0000; NjMotion *motion; };
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
struct MotionDef { unsigned long kind; long bml; float speed; unsigned long flags; };          // 0x10
struct Sphere { float x, y, z, radius; long f_0010, f_0014; unsigned long flags; long f_001C[4]; };   // 0x2C
struct CharStats {                  // fiche de BattleParam (0x24)
    short atp, mst, evp, hp, dfp, ata, lck, f_000E;
    float height;                   // +0x10
    float f_0014;
    long tech_level;                // +0x18
    long exp;                       // +0x1C
    long f_0020;
};
struct BpAttack { short power, f_0002; long f_0004; float range; long half_angle; float f_0010; long f_0014[7]; };   // 0x30
struct VariantParams { float view_range; float speed; long turn; long f_000C, f_0010, f_0014, f_0018; };
struct DamageArg { long kind; float amount; };
struct CsnHit { unsigned long flags; Vec3f *point; };
struct TechTarget { unsigned short id; short active; long f_0004; };
struct TechTargets { long count; TechTarget slots[11]; };   // liste de Gizonde (preuve TBoss3VoloptP01)

struct Fade {                       // TMaterialFadeAdditive (vtable 8C27531C) ou TMaterialFadeAlpha, vptr en +0x14
    float color[4];
    float speed;
    void **vt;
    float level;
};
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
    char _pad_00E4[0x1AA - 0xE4];
    short cur_atp;                  // +0x1AA (GC +0x2C8, supposé)
    short cur_mst;                  // +0x1AC (GC +0x2CA, supposé)
    short cur_evp;                  // +0x1AE
    short cur_dfp;                  // +0x1B0
    char _pad_01B2[0x324 - 0x1B2];
    Vec3f center;                   // +0x324
    char _pad_0330[0x37C - 0x330];
    unsigned long floor;            // +0x37C (joueur)
};

struct Colli {                      // TObjColli (8C052214, 0xE4 octets)
    char _pad_0000[0x18];
    void **vt;
    char _pad_001C[0x3C - 0x1C];
    Vec3f pos;                      // +0x3C
    char _pad_0048[0xDC - 0x48];
    Sphere *spheres;                // +0xDC
    long sphere_count;              // +0xE0
};

// Champs communs de TObjEnemy (0x390) : Gibbon (via TObjEneDD_ST) et Gibbles.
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
    char _pad_0188[0x1B0 - 0x188]; \
    short cur_dfp;                  /* +0x1B0 */ \
    char _pad_01B2[0x1B6 - 0x1B2]; \
    unsigned short killer_id;       /* +0x1B6 */ \
    char _pad_01B8[0x2BC - 0x1B8]; \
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

struct GibNode { GibNode *prev; GibNode *next; unsigned short id; short f_000A; };   // maillon (comme le loup)

struct Gib {                        // Ul Gibbon / Zol Gibbon : TObjEneDD_ST (0x3DC) + champs GC
    ENEMY_FIELDS
    char _pad_0390[0x394 - 0x390];
    long resume_phase;              // +0x394
    float wall_margin;              // +0x398
    char _pad_039C[0x3AC - 0x39C];
    Ent *target_ent;                // +0x3AC
    Vec3f target_pt;                // +0x3B0
    Vec3f target_dir;               // +0x3BC
    float target_dist;              // +0x3C8
    char _pad_03CC[0x3DC - 0x3CC];
    // ---- propre au Gibbon (GC + 0x1C sauf mention)
    GibNode node;                   // +0x3DC (GC 0x3C0) : liste de tous les Gibbons
    GibNode leader_node;            // +0x3E8 (GC 0x3CC) : liste des chefs
    Fade fade;                      // +0x3F4 (GC 0x3D8) : apparition sur place
    Fade cam_fade;                  // +0x410 (GC 0x3F4 : 4 fondus de caméra, un seul sur le DC)
    long is_leader;                 // +0x42C (GC 0x464 / 0x468)
    long group;                     // +0x430 (GC 0x46C)
    long spot_appear;               // +0x434 (GC 0x470)
    unsigned short leader_id;       // +0x438 (GC 0x474)
    short f_043A;
    long head_angle;                // +0x43C (GC 0x478)
    Vec3f home;                     // +0x440 (GC 0x47C)
    Vec3f group_home;               // +0x44C (GC 0x488)
    float target_speed;             // +0x458 (GC 0x494)
    float current_speed;            // +0x45C (GC 0x498)
    float run_accum;                // +0x460 (GC 0x49C)
    float backjump_chance;          // +0x464 (GC 0x4A0 : param3 + 0.4)
    float runfoie_chance;           // +0x468 (GC 0x4A4 : param4 + 0.3)
    float backfoie_chance;          // +0x46C (GC 0x4A8 : param5 + 0.3)
    unsigned long gflags;           // +0x470 (GC 0x4AC : 1 réveil, 2 caché)
    TechTargets zonde_targets;      // +0x474 (GC 0x4B0)
    Colli *attack_colli;            // +0x4D0 (GC 0x50C)
    long rage_timer;                // +0x4D4 (GC 0x510)
    unsigned short rage_killer;     // +0x4D8 (GC 0x514)
    short f_04DA;
    long c0;                        // +0x4DC (GC 0x518)
    long c1;                        // +0x4E0 (GC 0x51C)
    long c2;                        // +0x4E4 (GC 0x520)
    long c3;                        // +0x4E8 (GC 0x524)
    long a0;                        // +0x4EC (GC 0x528)
    long a1;                        // +0x4F0 (GC 0x52C)
    float f0;                       // +0x4F4 (GC 0x530)
    float f1;                       // +0x4F8 (GC 0x534)
    float sink;                     // +0x4FC (GC 0x538)
    float f3;                       // +0x500 (GC 0x53C)
    Vec3f v0;                       // +0x504 (GC 0x540)
    Vec3f v1;                       // +0x510 (GC 0x54C)
    long near_target;               // +0x51C (GC 0x564)
};

struct Gbl {                        // Gibbles : TObjEnemy (0x390) + champs GC
    ENEMY_FIELDS
    // ---- propre à Gibbles (GC + 0x1C)
    unsigned long gflags;           // +0x390 (GC 0x374 : 1 caché, 2 attente, 4 actif, 8 jauge vide, 0x10 saut,
                                    //         0x20 garde, 0x40 sans cible, 0x80, 0x100 attaque en cours)
    unsigned long target_mask;      // +0x394 (GC 0x378)
    short attack_index;             // +0x398 (GC 0x37C)
    short punch_count;              // +0x39A (GC 0x37E)
    long stun_state;                // +0x39C (GC 0x380)
    long stun_shown;                // +0x3A0 (GC 0x384)
    short gauge;                    // +0x3A4 (GC 0x388 : jauge de garde)
    short gauge_max;                // +0x3A6 (GC 0x38A)
    float yoff;                     // +0x3A8 (GC 0x38C : hauteur du saut, de l'apparition)
    float yspeed;                   // +0x3AC (GC 0x390)
    float jump_chance;              // +0x3B0 (GC 0x394 : param3)
    float flinch_jump_chance;       // +0x3B4 (GC 0x398 : param4)
    long mask_bit;                  // +0x3B8 (GC 0x39C : param2 borné à 0..8)
    float accum;                    // +0x3BC (GC 0x3A0)
    long wait_count;                // +0x3C0 (GC 0x3A4)
    long wait_frames;               // +0x3C4 (GC 0x3A8)
    Ent *guard_attacker;            // +0x3C8 (GC 0x3B0)
    Colli *colli_hand;              // +0x3CC (GC 0x3B4 : rayon 15)
    Colli *colli_big;               // +0x3D0 (GC 0x3B8 : rayon 30)
    long head_angle;                // +0x3D4 (GC 0x3BC)
    Fade fade;                      // +0x3D8 (GC 0x3C0)
    Fade cam_fade;                  // +0x3F4 (GC 0x3DC : 4 fondus de caméra, un seul sur le DC)
};

typedef void (*Fn)(void *);
typedef long (*FnL)(void *);
#define VT(o, n) (((Ent *)(o))->vt[2 + (n)])

// Table de BattleParam GC générée au build (tools/dc/enemy154a.py) : 4 difficultés x 5 entrées (0x3B, 0x3C,
// 0x3D, 0x3E, 0x3F) x 41 mots (fiche 0x24, attaque 0x30, résistance 0x20, mouvement 0x30). 0 sans table
// (bp_dc.cpp) : valeurs DC du loup (Gibbon) et du Hildebear (Gibbles).
extern const unsigned long *const ext154a_bp_table;
#define BP_WORDS 41
#define BP_STATS 0
#define BP_ATTACK 9
#define BP_RESIST 21
#define BP_MOVE 29

// Sons : banque de zone construite par tools/dc/enemy154a.py (ids 0x30050..0x3005F).
#define SE154A_BASE 0x30050

}

#endif
