// Phase 184, lot C : structures DC de l'Epsilon et de ses gardes (epsilon.cpp) et de leur essai.
// À inclure après enemy184c.h. Déplacements DC : TObjEneDD_ST (decomp/tests/mwshc/units/TObjEneDD_ST_8C05C01C.cpp).
#ifndef EPSILON_H
#define EPSILON_H

extern "C" {

struct EpSphere {                   // sphère de collision DC (0x2C)
    Vec3f local;                    // +0x00
    float r0, r1;                   // +0x0C
    long shape;                     // +0x14
    unsigned long flags;            // +0x18
    Vec3f world;                    // +0x1C
    float r2;                       // +0x28
};
struct EpMotionDef { unsigned long kind; long bml; float speed; unsigned long flags; };
struct EpHit { long kind; float power; };               // Attack de receive_attack (slot 25), par valeur
struct EpFade { char _pad_0000[0x10]; float speed; void **vt; float level; };   // TMaterialFade (0x1C, vptr +0x14)
struct EpPointTable { Vec3f *points; long channels, frames; float first, last, step; };   // 0x18
struct EpBreak { long frames; float fade, speed, damping, gravity, vy, vy_rand; };   // TBreakUpMdl
struct EpLine { Vec3f *p; unsigned long *col; void *tex; long num; };                // NJS_POINT3COL

struct EpBodyMove {                 // mouvement 0x23 de BattleParam (0x30)
    float f_0000;
    float aim_speed;                // +0x04 : pas du point visé par le rayon
    float beam_power;               // +0x08
    float f_000C, f_0010, f_0014;
    long aim_frames;                // +0x18 : images de visée
    long beam_delay;                // +0x1C : images entre la visée et le tir
    long shield_wait;               // +0x20 : images entre deux tirages de boucliers
    long hit_rest;                  // +0x24 : pause des boucliers après un coup
    long f_0028, f_002C;
};
struct EpGuardMove {                // mouvement 0x24 de BattleParam (0x30)
    float radius;                   // +0x00 : rayon de l'orbite
    float spread_speed;             // +0x04
    float orbit_speed;              // +0x08
    float shield_power;             // +0x0C
    float f_0010, f_0014;
    long shield_frames;             // +0x18
    long f_001C, f_0020, f_0024, f_0028, f_002C;
};

struct EpBase {                     // TObjEneDD_ST (0x3DC)
    const char *name;               // +0x000
    unsigned short flags;           // +0x004 (bit 0 : à détruire)
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x018
    unsigned short task_time;       // +0x01C
    unsigned short size;            // +0x01E
    unsigned short entity_id;       // +0x020
    char _pad_0022[0x28 - 0x22];
    NjTexList *texlist;             // +0x028
    short room;                     // +0x02C
    short wave;                     // +0x02E
    short index;                    // +0x030
    char _pad_0032[0x34 - 0x32];
    unsigned long entity_flags;     // +0x034
    NjObject *model;                // +0x038
    Vec3f pos;                      // +0x03C
    Vec3f prev_pos;                 // +0x048
    Vec3f spawn_pos;                // +0x054
    long angle_x, angle_y, angle_z; // +0x060
    char _pad_006C[0x78 - 0x6C];
    Vec3f effect_pos;               // +0x078
    char _pad_0084[0xDC - 0x84];
    EpSphere *spheres;              // +0x0DC
    long sphere_count;              // +0x0E0
    char _pad_00E4[0xE8 - 0xE4];
    unsigned long motion_ctrl;      // +0x0E8
    unsigned long motion_flags;     // +0x0EC
    short motion_index;             // +0x0F0
    char _pad_00F2[0x110 - 0xF2];
    void *motion_table;             // +0x110
    void *motion_list;              // +0x114
    char _pad_0118[0x302 - 0x118];
    short special_type;             // +0x302 : spécial de l'arme (attaquant)
    char _pad_0304[0x30A - 0x304];
    short phase;                    // +0x30A
    char _pad_030C[0x324 - 0x30C];
    Vec3f center;                   // +0x324
    short current_hp;               // +0x330
    char _pad_0332[0x36C - 0x332];
    void *variant_params;           // +0x36C
    float entry_param1, entry_param2, entry_param3, entry_param4, entry_param5;   // +0x370
    char _pad_0384[0x398 - 0x384];
    float wall_margin;              // +0x398
    char _pad_039C[0x3A8 - 0x39C];
    unsigned short target_id;       // +0x3A8
    short f_03AA;
    EpBase *target_entity;          // +0x3AC
    Vec3f target_pos;               // +0x3B0
    Vec3f target_dir;               // +0x3BC
    float target_distance;          // +0x3C8
    char _pad_03CC[0x3DC - 0x3CC];
};

struct Epsilon : EpBase {           // GC TObjEneEpsilonBody (0x514)
    EpFade camera_fade;             // +0x3DC : TMaterialFadeAlpha
    EpFade fade;                    // +0x3F8 : TMaterialFadeAdditive
    unsigned long bits;             // +0x414 (GC +0x438) : B_*
    long color;                     // +0x418 (GC +0x43E) : 0 rouge, 1 bleu, 2 jaune, 3 violet
    Vec3f rgb;                      // +0x41C (GC +0x4A4) : couleur courante (0..255)
    Vec3f rgb_step;                 // +0x428
    float speed;                    // +0x434 : param1 + 0,5
    long turn;                      // +0x438 : param2 + 512
    long beam_frames;               // +0x43C : (param3 + 20) * 30
    long open_frames;               // +0x440 : (param4 + 20) * 30
    long beam_timer;                // +0x444
    long open_timer;                // +0x448
    long shield_timer;              // +0x44C
    unsigned long tint;             // +0x450 : rougeoiement du recul
    unsigned short guards[4];       // +0x454 : identifiants
    void *ring_ptcl, *close_ptcl;   // +0x45C : émetteurs
    long step;                      // +0x464
    long timer;                     // +0x468
    float ring;                     // +0x46C : échelle de l'anneau
    long aim_step, aim_timer;       // +0x470
    unsigned long aim_count;        // +0x478
    unsigned short aim_id;          // +0x47C : joueur visé
    unsigned short f_047E;
    Vec3f aim, aim_at;              // +0x480 : point du rayon, position du joueur visé
};                                  // 0x498

struct EpGuard : EpBase {           // GC TObjEneEpsilonGuard (0x4D8)
    EpFade camera_fade;             // +0x3DC
    EpFade fade;                    // +0x3F8
    unsigned long bits;             // +0x414 (GC +0x46C) : G_*
    unsigned short body_id;         // +0x418 (GC +0x470)
    unsigned short f_041A;
    EpBase *probe;                  // +0x41C : sonde du bouclier (TObjColli)
    void *shield_ptcl;              // +0x420
    long shield_step, shield_timer; // +0x424
    float shield_frame, shield_scale;   // +0x42C
    long step, timer;               // +0x434
    long orbit, orbit_step;         // +0x43C
};                                  // 0x444

}

#endif
