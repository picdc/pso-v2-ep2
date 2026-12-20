// Phase 184, lot B (scratch/p184/b/doc.md) : structures DC de la Recobox, du Recon et de sa bombe (recobox.cpp)
// et de leur essai (selftest_recobox.cpp). À inclure après enemy184b.h.
// Déplacements DC : TObjEneDD_ST (decomp/tests/mwshc/units/TObjEneDD_ST_8C05C01C.cpp, TObjEneBm3Fly.cpp).
#ifndef RECOBOX_H
#define RECOBOX_H

extern "C" {

struct RecSphere {                  // sphère de collision DC (0x2C)
    Vec3f local;                    // +0x00
    float r0, r1;                   // +0x0C
    long shape;                     // +0x14
    unsigned long flags;            // +0x18
    Vec3f world;                    // +0x1C
    float r2;                       // +0x28
};
struct RecMotionDef { unsigned long kind; long bml; float speed; unsigned long flags; };
struct RecHit { long kind; float power; };           // Attack de receive_attack (slot 25), par valeur
struct RecPoly { Vec3f point; Vec3f normal; };
struct RecFloor { unsigned long attr; RecPoly *poly; };
struct RecFade { float color[4]; float speed; void **vt; float level; };   // TMaterialFade (0x1C, vptr +0x14)
struct RecDist { unsigned short id; short pad; float dist; };   // players_sorted_by_distance
struct RecNodes { long count; void *points; void **vt; };       // table de nœuds (8C0C72F0), vptr en +8
struct RecBreak { long frames; float fade, speed, damping, gravity, vy, vy_rand; };   // TBreakUpMdl_create
struct RecChip {                    // paramètres de TObjChip (8C0880F0), 0x4C
    float bounce, drag, gravity;
    Vec3f start;
    float spread_x, launch_y, spread_z;
    long spin_x, spin_y, spin_z;
    long count, lifetime;
    float floor_y, scale;
    void *model, *texlist;
    unsigned short flags;
};
struct RecAttack { short power; short f_02[3]; float range; long angle; float radius; };   // début de l'entrée d'attaque
struct RecMove {                    // entrée de mouvement du Recon (0x30), lue comme le GC
    float speed;                    // +0x00 : vol en approche
    float bomb_radius;              // +0x04
    float bomb_power;               // +0x08
    float bomb_speed;               // +0x0C
    float f_10, f_14;
    long bomb_seconds;              // +0x18 : durée de la bombe (s)
    long lance_wait;                // +0x1C : images d'attente avant le coup
    long f_20[4];
};
struct RecVariant { float search_radius; float speed; long turn; long f_0C[4]; };

// ennemi DC, commun aux deux classes (0x3DC)
#define REC_BASE                                                                                       \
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
    short state_index;              /* +0x030 : rang dans map_enemy_states */                          \
    short f_0032;                                                                                      \
    unsigned long entity_flags;     /* +0x034 */                                                       \
    NjObject *model;                /* +0x038 */                                                       \
    Vec3f pos;                      /* +0x03C */                                                       \
    Vec3f prev_pos;                 /* +0x048 */                                                       \
    char _pad_0054[0x64 - 0x54];                                                                       \
    long angle_y;                   /* +0x064 */                                                       \
    char _pad_0068[0x78 - 0x68];                                                                       \
    Vec3f effect_pos;               /* +0x078 */                                                       \
    void *set_entry;                /* +0x084 : fiche (0 pour un enfant) */                            \
    char _pad_0088[0x94 - 0x88];                                                                       \
    char floor_cells[0x40];         /* +0x094 : tampon de csnVectorUnder */                            \
    char _pad_00D4[0xDC - 0xD4];                                                                       \
    RecSphere *spheres;             /* +0x0DC */                                                       \
    long sphere_count;              /* +0x0E0 */                                                       \
    char _pad_00E4[0xE8 - 0xE4];                                                                       \
    unsigned long motion_ctrl;      /* +0x0E8 (0x10 : motion finie) */                                 \
    unsigned long motion_flags;     /* +0x0EC */                                                       \
    short motion_index;             /* +0x0F0 */                                                       \
    char _pad_00F2[0x110 - 0xF2];                                                                      \
    void *motion_table;             /* +0x110 */                                                       \
    void *motion_list;              /* +0x114 */                                                       \
    char _pad_0118[0x170 - 0x118];                                                                     \
    Vec3f floor_normal;             /* +0x170 */                                                       \
    char _pad_017C[0x1B8 - 0x17C];                                                                     \
    unsigned long hit_flags;        /* +0x1B8 */                                                       \
    char _pad_01BC[0x30A - 0x1BC];                                                                     \
    short phase;                    /* +0x30A */                                                       \
    char _pad_030C[0x318 - 0x30C];                                                                     \
    Vec3f velocity;                 /* +0x318 */                                                       \
    Vec3f center;                   /* +0x324 */                                                       \
    short current_hp;               /* +0x330 */                                                       \
    char _pad_0332[0x33C - 0x332];                                                                     \
    RecAttack *attack;              /* +0x33C */                                                       \
    char _pad_0340[0x36C - 0x340];                                                                     \
    RecVariant *variant_params;     /* +0x36C */                                                       \
    float entry_param1, entry_param2, entry_param3, entry_param4, entry_param5;   /* +0x370 */         \
    long entry_param6;              /* +0x384 */                                                       \
    char _pad_0388[0x390 - 0x388];                                                                     \
    long requested_phase;           /* +0x390 */                                                       \
    long flinch_return_phase;       /* +0x394 (enemy_set_ai_state) */                                  \
    float wall_margin;              /* +0x398 */                                                       \
    char _pad_039C[0x3A8 - 0x39C];                                                                     \
    unsigned short target_id;       /* +0x3A8 */                                                       \
    short f_03AA;                                                                                      \
    struct RecObj *target_entity;   /* +0x3AC */                                                       \
    Vec3f target_pos;               /* +0x3B0 */                                                       \
    Vec3f target_dir;               /* +0x3BC */                                                       \
    float target_distance;          /* +0x3C8 (dans le plan) */                                        \
    long retarget_counter;          /* +0x3CC */                                                       \
    char _pad_03D0[0x3DC - 0x3D0];

struct RecObj { REC_BASE };         // entité quelconque (joueur, ennemi)

#define RECO_ACTIVE 6               // Recons en vol en même temps, au plus
#define RECO_TOTAL 30               // Recons sur la vie de la boîte, au plus

struct Recobox {                    // GC TObjEneRecobox (0x4F4)
    REC_BASE
    RecFade fade;                   // +0x3DC : TMaterialFadeAdditive (apparition)
    RecFade camera_fade;            // +0x3F8 : TMaterialFadeAlpha (le GC en a quatre, un par vue)
    long mount;                     // +0x414 : 0 sol, 1 plafond, 2 mur
    long total_limit;               // +0x418
    long active_limit;              // +0x41C
    unsigned long box_flags;        // +0x420 (1 : cachée)
    long active;                    // +0x424
    long spawned;                   // +0x428
    unsigned short active_ids[RECO_ACTIVE];   // +0x42C
    unsigned short slots[RECO_TOTAL];         // +0x438 : identifiants pris, 0xFFFF libre
    float height_offset;            // +0x474 : param1
    float radius_offset;            // +0x478 : param2
    long timer, interval;           // +0x47C
};                                  // 0x484

struct Recon {                      // GC TObjEneRecon (0x4E4)
    REC_BASE
    long sub;                       // +0x3DC (GC +0x3C0)
    long count;                     // +0x3E0
    long striking;                  // +0x3E4 : la lance porte
    unsigned long lance_hits;       // +0x3E8 : joueurs déjà touchés par ce coup (un bit)
    long orbit_angle, orbit_speed, bob;        // +0x3EC
    float fall, slide;              // +0x3F8
    Vec3f launch;                   // +0x400 (GC +0x428)
    unsigned short box_id;          // +0x40C (GC +0x434)
    short f_040E;
    unsigned long fly_flags;        // +0x410 (GC +0x444) : 1 caché, 2 sol dessous (ombre)
    float fly_y;                    // +0x414 (GC +0x448)
    Vec3f heading;                  // +0x418 (GC +0x44C)
    float cruise_height;            // +0x424 (GC +0x460), absolue
    float attack_height;            // +0x428 (GC +0x464), au-dessus des pieds de la cible
    float orbit_radius;             // +0x42C (GC +0x468)
    long lance_swing, bomb_swing;   // +0x430 (GC +0x46C, +0x470) : angle parcouru depuis la dernière attaque
    long attacking;                 // +0x438 (GC +0x474)
    void *trail;                    // +0x43C
    long trail_side;                // +0x440
    RecFade fade;                   // +0x444 : TMaterialFadeAdditive (rentrée)
};                                  // 0x460

struct RecBomb {                    // GC TObjEneReconBomb (0x364, TObjAction) ; DC : TObject simple
    const char *name;
    unsigned short flags;           // +0x04
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x18
    char _pad_001C[0x1E - 0x1C];
    unsigned short size;            // +0x1E
    unsigned short owner_id;        // +0x20
    unsigned short state;           // +0x22 : 0 vol, 1 a rebondi, 2 posée, 3 explose
    long angle_y;                   // +0x24
    Vec3f pos;                      // +0x28
    Vec3f vel;                      // +0x34
    Vec3f normal;                   // +0x40
    float floor_y;                  // +0x4C
    float radius, power;            // +0x50
    long frames, life;              // +0x58
    long armed;                     // +0x60 : posée au moins une image (le GC ne connaît son centre qu'alors)
};                                  // 0x64

}

#endif
