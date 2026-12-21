// Phase 231 (scratch/p231/doc.md) : structures DC du Morfos, de son bras et de son tir (morfos.cpp) et de leur
// essai (selftest_morfos.cpp). Symboles exportés : préfixe ext231_.
// Déplacements DC : TObjEneDD_ST (decomp/tests/mwshc/units/TObjEneDD_ST_8C05C01C.cpp, TObjEneBm5Wolf.cpp),
// TObjMotion (0x134, comme ext/enemy167a), TObject (0x20). Champs propres : dans l'ordre du GC (GC + 0x1C).
#ifndef ENEMY231_H
#define ENEMY231_H

extern "C" {

struct Vec3f { float x, y, z; };
struct Vec3i { long x, y, z; };
struct NjModel { void *vlist; short *plist; Vec3f center; float r; };             // modèle chunk
struct NjObject { unsigned long evalflags; NjModel *model; float pos[3]; long ang[3]; float scl[3];
                  NjObject *child; NjObject *sibling; };
struct NjTexList;
struct BmlEntry { long flags, f_0004; NjObject *object; NjTexList *texlist; };    // TBinModel +0x42C, 0x10
struct MotionEntry { long f_0000; void *motion; };                                 // TBinModel +0x430, 8
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
// descripteur de TBinModel_load_bml (8C03D954) : fichier, noms des modèles et des motions dans l'ordre du BML
struct BmlDesc231 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };

struct MorfSphere {                 // sphère de collision DC (0x2C)
    Vec3f local;                    // +0x00
    float r0, r1;                   // +0x0C
    long shape;                     // +0x14
    unsigned long flags;            // +0x18
    Vec3f world;                    // +0x1C
    float r2;                       // +0x28
};
struct MorfMotionDef { unsigned long kind; long bml; float speed; unsigned long flags; };
struct MorfHit { long kind; float power; };          // Attack de receive_attack (slot 25), par valeur
struct MorfPoly { Vec3f point; Vec3f normal; unsigned long mask; void *poly; };   // CsnHitOut (str_csnVector)
struct MorfFloor { long hit; MorfPoly *out; };      // résultat de csnVectorUnder ; attribut : out->mask (+0x18)
struct MorfFade { float color[4]; float speed; void **vt; float level; };   // TMaterialFade (0x1C, vptr +0x14)
struct MorfVariant { float search_radius; float speed; long turn; long f_0C[4]; };
struct MorfMove {                   // entrée de mouvement 0x40 de BattleParamEntry_lab.dat (0x30), lue comme le GC
    float shot_speed;               // +0x00 : vitesse du tir (7 à 10)
    float shot_power;               // +0x04 : puissance du tir (210 à 1800)
    float f_08[4];
    long turn_slow;                 // +0x18 : virage en marche (BAMS par image)
    long turn_fast;                 // +0x1C : virage pour viser
    long shot_wait;                 // +0x20 : images entre deux salves
    long spin_frames;               // +0x24 : images de la toupie avant le tir
    long spin_step;                 // +0x28 : pas de la toupie (BAMS par image)
    long f_2C;
};

// ennemi DC (TObjEneDD_ST, 0x3DC)
#define MORF_BASE                                                                                      \
    const char *name;               /* +0x000 */                                                       \
    unsigned short flags;           /* +0x004 (bit 0 : à détruire) */                                  \
    char _pad_0006[0x18 - 0x06];                                                                       \
    void **vt;                      /* +0x018 */                                                       \
    unsigned short task_time;       /* +0x01C */                                                       \
    unsigned short size;            /* +0x01E */                                                       \
    unsigned short entity_id;       /* +0x020 */                                                       \
    char _pad_0022[0x28 - 0x22];                                                                       \
    NjTexList *texlist;             /* +0x028 */                                                       \
    short room;                     /* +0x02C */                                                       \
    short f_002E;                                                                                      \
    short state_index;              /* +0x030 */                                                       \
    short f_0032;                                                                                      \
    unsigned long entity_flags;     /* +0x034 */                                                       \
    NjObject *model;                /* +0x038 */                                                       \
    Vec3f pos;                      /* +0x03C */                                                       \
    Vec3f prev_pos;                 /* +0x048 */                                                       \
    Vec3f spawn_pos;                /* +0x054 */                                                       \
    long angle_x;                   /* +0x060 */                                                       \
    long angle_y;                   /* +0x064 */                                                       \
    long angle_z;                   /* +0x068 */                                                       \
    char _pad_006C[0x78 - 0x6C];                                                                       \
    Vec3f effect_pos;               /* +0x078 */                                                       \
    void *set_entry;                /* +0x084 */                                                       \
    char _pad_0088[0x94 - 0x88];                                                                       \
    char floor_cells[0x40];         /* +0x094 : tampon de csnVectorUnder */                            \
    char _pad_00D4[0xDC - 0xD4];                                                                       \
    MorfSphere *spheres;            /* +0x0DC */                                                       \
    long sphere_count;              /* +0x0E0 */                                                       \
    char _pad_00E4[0xE8 - 0xE4];                                                                       \
    unsigned long motion_ctrl;      /* +0x0E8 (0x10 : motion finie, 4 : en pause) */                   \
    unsigned long motion_flags;     /* +0x0EC */                                                       \
    short motion_index;             /* +0x0F0 */                                                       \
    char _pad_00F2[0x100 - 0xF2];                                                                      \
    float motion_speed;             /* +0x100 */                                                       \
    char _pad_0104[0x110 - 0x104];                                                                     \
    MorfMotionDef *motion_table;    /* +0x110 */                                                       \
    MotionEntry *motion_list;       /* +0x114 */                                                       \
    char _pad_0118[0x198 - 0x118];                                                                     \
    short max_hp;                   /* +0x198 (GC 0x2B8) */                                            \
    char _pad_019A[0x1B6 - 0x19A];                                                                     \
    unsigned short killer_id;       /* +0x1B6 (GC 0x2D4 : dernier attaquant) */                        \
    char _pad_01B8[0x30A - 0x1B8];                                                                     \
    short phase;                    /* +0x30A */                                                       \
    char _pad_030C[0x318 - 0x30C];                                                                     \
    Vec3f velocity;                 /* +0x318 */                                                       \
    Vec3f center;                   /* +0x324 */                                                       \
    short current_hp;               /* +0x330 */                                                       \
    char _pad_0332[0x36C - 0x332];                                                                     \
    MorfVariant *variant_params;    /* +0x36C */                                                       \
    float entry_param1, entry_param2, entry_param3, entry_param4, entry_param5;   /* +0x370 */         \
    long entry_param6;              /* +0x384 */                                                       \
    char _pad_0388[0x390 - 0x388];                                                                     \
    long requested_phase;           /* +0x390 */                                                       \
    long resume_phase;              /* +0x394 (enemy_set_ai_state) */                                  \
    float wall_margin;              /* +0x398 */                                                       \
    char _pad_039C[0x3A8 - 0x39C];                                                                     \
    unsigned short target_id;       /* +0x3A8 */                                                       \
    short f_03AA;                                                                                      \
    struct MorfObj *target_entity;  /* +0x3AC */                                                       \
    Vec3f target_pos;               /* +0x3B0 */                                                       \
    Vec3f target_dir;               /* +0x3BC */                                                       \
    float target_distance;          /* +0x3C8 (dans le plan) */                                        \
    long retarget_counter;          /* +0x3CC */                                                       \
    char _pad_03D0[0x3DC - 0x3D0];

struct MorfObj { MORF_BASE };       // entité quelconque (joueur, ennemi)

// drapeaux propres (GC +0x3C0)
#define MF_HIDDEN 1                 // pas dessiné
#define MF_FADE 2                   // dessiné à travers le fondu (apparition, disparition, mort)
#define MF_SPIN 4                   // toupie : un coup dans le dos ne fait pas reculer
#define MF_GUARD 0x10               // mur dressé : les coups de face sont arrêtés
#define MF_BROKEN 0x20              // mur brisé par un coup dans le dos

struct Morfos {                     // GC TObjEneMorfos (0x4D8)
    MORF_BASE
    unsigned long mflags;           // +0x3DC (GC 0x3C0)
    unsigned long floor_attr;       // +0x3E0 (GC 0x3C4 : attribut du sol sous le Morfos)
    Vec3f floor_point;              // +0x3E4 (GC 0x3C8)
    long scroll;                    // +0x3F0 (GC 0x3D4 : défilement des textures, 0 à 12)
    float step_speed;               // +0x3F4 (GC 0x3D8 : param1 + 0.28, au moins 0.1)
    float step_length;              // +0x3F8 (GC 0x3DC : param2 + 20, au moins 5)
    float guard_chance;             // +0x3FC (GC 0x3E0 : param3 + 0.1)
    float spin_chance;              // +0x400 (GC 0x3E4 : param4 + 0.1)
    long mobile;                    // +0x404 (GC 0x3E8 : param6 < 1)
    MorfFade fade;                  // +0x408 (GC 0x3EC : TMaterialFadeColorAlpha, corps)
    MorfFade glow;                  // +0x424 (GC 0x408 : TMaterialFadeAdditive, mur)
    MorfFade camera_fade;           // +0x440 (GC 0x424 : quatre, un par vue ; un seul sur le DC)
    void *charge_ptcl;              // +0x45C (GC 0x494 : émetteur de la toupie)
    Vec3f muzzle;                   // +0x460 (GC 0x498 : nœud 6, bouche du tir et pied du mur)
    Vec3f arm_point;                // +0x46C (GC 0x4A4 : nœud 10, attache du bras)
    long sub;                       // +0x478 (GC 0x4B0)
    long count;                     // +0x47C (GC 0x4B4)
    long count2;                    // +0x480 (GC 0x4B8)
    long aim;                       // +0x484 (GC 0x4BC : angle visé)
    long prev_angle;                // +0x488 (GC 0x4C0)
    float accum;                    // +0x48C (GC 0x4C4)
    long f_0490;                    // +0x490 (GC 0x4C8)
    float step_x;                   // +0x494 (GC 0x4CC)
    float f_0498;                   // +0x498 (GC 0x4D0)
    float step_z;                   // +0x49C (GC 0x4D4)
};                                  // 0x4A0

struct MorfArm {                    // GC TObjEneMorfosArm (TObjMotion, 0x104)
    const char *name;
    unsigned short flags;           // +0x004
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x018
    unsigned short task_time, size; // +0x01C
    char _pad_0020[0x28 - 0x20];
    NjTexList *texlist;             // +0x028
    char _pad_002C[0x38 - 0x2C];
    NjObject *model;                // +0x038
    Vec3f pos;                      // +0x03C
    char _pad_0048[0x64 - 0x48];
    long angle_y;                   // +0x064
    char _pad_0068[0xE8 - 0x68];
    unsigned long motion_ctrl;      // +0x0E8
    unsigned long motion_flags;     // +0x0EC
    short motion_index;             // +0x0F0
    char _pad_00F2[0x110 - 0xF2];
    MorfMotionDef *motion_table;    // +0x110
    MotionEntry *motion_list;       // +0x114
    char _pad_0118[0x134 - 0x118];
    Morfos *owner;                  // +0x134 (GC 0xFC)
    unsigned short owner_id;        // +0x138 (GC 0x100)
    short f_013A;
};                                  // 0x13C

struct MorfShot {                   // GC vtable 804F0008 (TObjColli, 0xFC) ; DC : TObject simple
    const char *name;
    unsigned short flags;           // +0x04
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x18
    char _pad_001C[0x1E - 0x1C];
    unsigned short size;            // +0x1E
    unsigned short owner_id;        // +0x20 (GC 0xF8)
    short f_0022;
    Vec3f pos;                      // +0x24 (GC 0xAC)
    Vec3f vel;                      // +0x30 (GC 0xB8)
    float traveled;                 // +0x3C (GC 0xDC)
    struct MorfObjBase *trail;      // +0x40 (GC 0xE0 : émetteur de la traînée)
};                                  // 0x44

struct MorfObjBase { const char *name; unsigned short flags; };   // TObject : drapeau 1 = à détruire

// ---- particules ---------------------------------------------------------------------------------
// Entrées GC 0x212 (charge), 0x213 (rayon), 0x214 (mur), 0x21A (mur 2) de particleentrya29.dat (Fonds marins bas ;
// hors des 512 entrées du DC), 0x98 octets chacune. Table générée par tools/dc/enemy231.py (gc_data231.cpp) ; 0 sans
// elle (gc_none.cpp) : entrées DC voisines.
#define EXT231_PTCL_N 4
#define EXT231_PTCL_WORDS 38
extern const unsigned long *const ext231_ptcl_table;

typedef void (*Fn231)(void *);
typedef long (*FnL231)(void *);
#define VT231(o, n) ((*(void ***)((char *)(o) + 0x18))[2 + (n)])

void *ext231_morfos_create(void *rec);
void ext231_morfos_load_assets(void);
void ext231_morfos_release_assets(void);

}

#endif
