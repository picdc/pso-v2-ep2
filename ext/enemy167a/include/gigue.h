// Phase 167, lot A (docs/dc/277-gi-gue.md) : structures DC du Gi Gue, de son tir guidé, de son missile et de sa
// barrière. À inclure après enemy167a.h.
// Déplacements DC : TObjEneNanoDrago, jumeau prouvé (decomp/tests/mwshc/units/TObjEneNanoDrago.cpp, base
// TObjEnemyCustom de 0x3A8 octets). Champs propres du GC : GC +0x390..+0x457 = DC +0x3AC..+0x473 (+0x1C).
#ifndef GIGUE_H
#define GIGUE_H

extern "C" {

struct GigueSphere {                // sphère de collision DC (0x2C)
    Vec3f local;                    // +0x00
    float r0, r1;                   // +0x0C
    long shape;                     // +0x14 (0 sphère, 1 boîte)
    unsigned long flags;            // +0x18
    Vec3f world;                    // +0x1C
    float r2;                       // +0x28
};
struct GigueMotionDef { short mode, next; long bml; float speed; unsigned long flags; };   // 0x10
struct GigueFade { char _pad_0000[0x14]; void **vt; char _pad_0018[4]; };   // 0x1C, vptr en +0x14
struct GigueHit { long kind; float power; };      // Attack de receive_attack (slot 25), par valeur
struct GigueCsnOut { Vec3f point; Vec3f normal; unsigned long mask; void *poly; };   // CsnHitOut (str_csnVector) ; mask : attribut
struct GigueCsnHit { long hit; GigueCsnOut *out; };  // CsnQuery : rendu par csnVector et csnVectorUnder (phase 230 : mask lu ici)
struct GigueParams { float view_range; float walk_speed; long turn; };
struct GigueAttack { char _pad_0000[8]; float range; long angle; char _pad_0010[0x20]; };   // 0x30
struct GigueMove { float f[6]; long i[6]; };      // 0x30
struct GigueStats { char _pad_0000[0x10]; float height; };
struct GigueRec { char _pad_0000[0x3E]; short param7; };

struct Gigue {
    const char *name;               // +0x00
    unsigned short flags;           // +0x04 (bit 0 : à détruire)
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x18
    unsigned short task_time;       // +0x1C
    unsigned short size;            // +0x1E
    unsigned short entity_id;       // +0x20
    char _pad_0022[0x28 - 0x22];
    void *texlist;                  // +0x28
    char _pad_002C[0x34 - 0x2C];
    unsigned long entity_flags;     // +0x34
    NjObject *model;                // +0x38
    Vec3f pos;                      // +0x3C
    Vec3f prev_pos;                 // +0x48
    Vec3f spawn;                    // +0x54
    char _pad_0060[0x64 - 0x60];
    long angle_y;                   // +0x64
    char _pad_0068[0x6C - 0x68];
    float scale;                    // +0x6C
    char _pad_0070[0x94 - 0x70];
    char floor_cells[0xDC - 0x94];  // +0x94 : cellules de sol gardées par csnVectorUnder
    GigueSphere *spheres;           // +0xDC
    char _pad_00E0[0xE8 - 0xE0];
    unsigned long motion_ctrl;      // +0xE8
    long motion_flags;              // +0xEC
    short motion_index;             // +0xF0
    char _pad_00F2[0xF8 - 0xF2];
    float motion_frame;             // +0xF8
    char _pad_00FC[0x100 - 0xFC];
    float motion_speed;             // +0x100
    float default_motion_speed;     // +0x104
    char _pad_0108[0x110 - 0x108];
    GigueMotionDef *motion_table;   // +0x110
    MotionEntry *motion_list;       // +0x114
    char _pad_0118[0x158 - 0x118];
    Vec3f move_from;                // +0x158
    Vec3f dest;                     // +0x164
    char _pad_0170[0x184 - 0x170];
    GigueStats *stats;              // +0x184
    char _pad_0188[0x198 - 0x188];
    short hp_max;                   // +0x198
    short tp_max;                   // +0x19A
    char _pad_019C[0x1B6 - 0x19C];
    unsigned short killer_id;       // +0x1B6
    char _pad_01B8[0x2BC - 0x1B8];
    unsigned long attribute;        // +0x2BC
    char _pad_02C0[0x30A - 0x2C0];
    short phase;                    // +0x30A
    char _pad_030C[0x318 - 0x30C];
    Vec3f vel;                      // +0x318
    Vec3f center;                   // +0x324
    short hp;                       // +0x330
    short tp;                       // +0x332
    Gigue *target;                  // +0x334
    char _pad_0338[0x354 - 0x338];
    unsigned short target_id;       // +0x354
    short idle_wait;                // +0x356
    short phase_timer;              // +0x358
    short prev_hp;                  // +0x35A
    char _pad_035C[0x36C - 0x35C];
    GigueParams *params;            // +0x36C
    float param1, param2, param3, param4, param5;   // +0x370..+0x380
    long param6;                    // +0x384
    long param7;                    // +0x388
    long drop_rt;                   // +0x38C
    long requested_phase;           // +0x390
    long target_phase;              // +0x394
    long ai_state;                  // +0x398
    long prev_phase;                // +0x39C
    long timer;                     // +0x3A0
    unsigned long custom;           // +0x3A4 : 1 demandes bloquées, 4 fondu, 0x10000 touché, 0x40000 embusqué,
                                    //          0x80000 barrière
    // ---- propre au Gi Gue (GC +0x38C..)
    long f_03A8;
    Vec3f fly_point;                // +0x3AC
    Vec3f missile_point;            // +0x3B8 : nœud 0x2A
    Vec3f shot_point;               // +0x3C4 : nœud 0x16
    Vec3f root_point;               // +0x3D0 : nœud 0
    long target_count;              // +0x3DC
    unsigned short targets[12];     // +0x3E0
    long circle_angle;              // +0x3F8
    float walk_distance;            // +0x3FC
    float walk_speed;               // +0x400
    float sink_y;                   // +0x404
    float hover;                    // +0x408
    float f_040C;
    long quake_cooldown;            // +0x410
    long attack_count;              // +0x414
    GigueFade color_fade;           // +0x418 : TMaterialFadeAdditive
    GigueFade fade;                 // +0x434 : TMaterialFadeAlpha (près de la caméra)
    long view_angle;                // +0x450
    float view_range;               // +0x454
    float start_height;             // +0x458 : param3 + 150
    float barrier_chance;           // +0x45C : param4 + 0,5
    float tech_chance;              // +0x460 : param5 + 0,5
    long shot_count;                // +0x464
    long barrier_frames;            // +0x468
    long attack_frames;             // +0x46C
    long takeoff_timer;             // +0x470
};                                  // 0x474

struct GigueColli {                 // base TObjColli (0xE4)
    const char *name;
    unsigned short flags;           // +0x04
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x18
    unsigned short task_time, size; // +0x1C
    unsigned short entity_id;       // +0x20
    char _pad_0022[0x28 - 0x22];
    void *texlist;                  // +0x28
    short room;                     // +0x2C
    char _pad_002E[0x34 - 0x2E];
    unsigned long entity_flags;     // +0x34
    NjObject *model;                // +0x38
    Vec3f pos;                      // +0x3C
    char _pad_0048[0x64 - 0x48];
    long angle_y;                   // +0x64
    char _pad_0068[0xDC - 0x68];
    GigueSphere *spheres;           // +0xDC
    long sphere_count;              // +0xE0
};                                  // 0xE4

struct GigueShot {                  // tir guidé (GC vtable 804E2438, 0x10C ; DC : TObjEneNanoDragoLaser)
    GigueColli base;
    Vec3f pos;                      // +0xE4
    Vec3f prev;                     // +0xF0
    Vec3f dir;                      // +0xFC
    Vec3f *start;                   // +0x108
    long timer;                     // +0x10C
    float accel;                    // +0x110
    void *trail[2];                 // +0x114
    long state;                     // +0x11C
    long special;                   // +0x120 : second coup de type 0x12
    unsigned short target_id;       // +0x124
    unsigned short shooter_id;      // +0x126
};                                  // 0x128

struct GigueMissile {               // GC TObjEneMe1GiGueMissile (TNeedleShoot, 0xC4)
    GigueColli base;
    Vec3f tip;                      // +0xE4
    Vec3f prev_tip;                 // +0xF0
    Vec3f dir;                      // +0xFC
    long rot_x, rot_y;              // +0x108
    float speed;                    // +0x110
    float travelled;                // +0x114
    float power;                    // +0x118
    float frame;                    // +0x11C : image de la motion 5 (boucle de 20)
    unsigned short owner_id;        // +0x120
    short f_0122;
};                                  // 0x124

struct GigueBarrier {               // GC TObjEneMe1GiGueBarrier (TObjMotion, 0x10C)
    GigueColli base;
    long f_00E4;
    unsigned long motion_ctrl;      // +0xE8
    long motion_flags;              // +0xEC
    short motion_index;             // +0xF0
    char _pad_00F2[0x110 - 0xF2];
    GigueMotionDef *motion_table;   // +0x110
    MotionEntry *motion_list;       // +0x114
    char _pad_0118[0x134 - 0x118];
    unsigned short owner_id;        // +0x134
    short f_0136;
    long state;                     // +0x138
    long frames;                    // +0x13C
};                                  // 0x140

}

#endif
