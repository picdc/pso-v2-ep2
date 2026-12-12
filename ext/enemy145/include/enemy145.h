// Phase 145 (docs/250-ennemi-ep2-1.md) : structures DC du Dolmolm (dolmolm.cpp) et de son essai
// sous qemu-sh4 (selftest.cpp). Déplacements DC : TObjEnePackBase (preuve TObjEnePackBase_8C0E3A94.cpp),
// TObjEnemy (symbols/class-fields.csv).
#ifndef ENEMY145_H
#define ENEMY145_H

extern "C" {

struct Vec3f { float x, y, z; };
struct CnkModel { long *vlist; short *plist; };
struct NjObject {
    unsigned long evalflags; CnkModel *model; float pos[3]; long ang[3]; float scl[3];
    NjObject *child; NjObject *sibling;
};
struct BmlEntry { long flags, f_0004; NjObject *object; void *texlist; };
struct MotionEntry { long f_0000; void *motion; };
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
struct CharStats { char _pad_0000[0x10]; float height; };
struct BpAttack { short min_atp, max_atp, min_ata, max_ata; float distance_x; long angle; };
struct PackParams { float search_radius; float home_radius; long turn_speed; long f_000C, f_0010, f_0014, f_0018; };
struct Sphere { float x, y, z, radius; long f_0010, f_0014; unsigned long flags; long f_001C[4]; };   // 0x2C
struct MotionDef { unsigned long kind; long bml; float speed; unsigned long flags; };                // 0x10
struct Move {                       // entrée de mouvement de BattleParam (0x30)
    float step, motion_speed, step_alt, motion_speed_alt;
    float grab_radius;              // +0x10 (GC : rayon de la danse)
    float f_0014;
    long grab_angle;                // +0x18 (GC : écart d'angle toléré, sur 0x10000)
    long hold_seconds;              // +0x1C (GC : durée de la retenue)
    long f_0020[4];
};
struct Fade {                       // TMaterialFadeAdditive (vtable 8C27531C), vptr en +0x14
    char _pad_0000[0x14];
    void **vt;
    float level;
    long f_001C;
};

struct Obj {                        // champs DC lus par l'ennemi (cible, joueur)
    const char *name;               // +0x00
    unsigned short flags;           // +0x04
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x18
    char _pad_001C[0x20 - 0x1C];
    unsigned short entity_id;       // +0x20
    char _pad_0022[0x34 - 0x22];
    unsigned long game_flags;       // +0x34
    char _pad_0038[0x3C - 0x38];
    Vec3f pos;                      // +0x3C
    char _pad_0048[0xDC - 0x48];
    Sphere *spheres;                // +0xDC
    long sphere_count;              // +0xE0
    char _pad_00E4[0x324 - 0xE4];
    Vec3f center;                   // +0x324
    char _pad_0330[0x350 - 0x330];
    unsigned long player_flags;     // +0x350 (joueur : bit 1 = retenu, sub6x2C_handler)
    char _pad_0354[0x37C - 0x354];
    unsigned long floor;            // +0x37C (joueur)
};

struct Dolm {
    const char *name;               // +0x000
    unsigned short flags;           // +0x004
    unsigned short f_0006;
    char _pad_0008[0x18 - 0x08];
    void **vt;                      // +0x018
    unsigned short task_time;       // +0x01C
    unsigned short size;            // +0x01E
    unsigned short entity_id;       // +0x020
    char _pad_0022[0x28 - 0x22];
    void *texlist;                  // +0x028
    char _pad_002C[0x34 - 0x2C];
    unsigned long game_flags;       // +0x034
    NjObject *model;                // +0x038
    Vec3f pos;                      // +0x03C
    Vec3f prev_pos;                 // +0x048
    Vec3f spawn_pos;                // +0x054
    char _pad_0060[0x64 - 0x60];
    long angle_y;                   // +0x064
    char _pad_0068[0x78 - 0x68];
    Vec3f effect_pos;               // +0x078
    char _pad_0084[0xDC - 0x84];
    Sphere *spheres;                // +0x0DC
    char _pad_00E0[0xEC - 0xE0];
    long motion_flags;              // +0x0EC
    short motion_index;             // +0x0F0
    char _pad_00F2[0xF8 - 0xF2];
    float motion_frame;             // +0x0F8
    char _pad_00FC[0x100 - 0xFC];
    float motion_speed;             // +0x100
    char _pad_0104[0x110 - 0x104];
    void *motion_table;             // +0x110
    void *motion_list;              // +0x114
    char _pad_0118[0x158 - 0x118];
    Vec3f move_origin;              // +0x158
    Vec3f dest;                     // +0x164
    char _pad_0170[0x17C - 0x170];
    long dest_move_frames;          // +0x17C
    float action_frames;            // +0x180
    CharStats *stats;               // +0x184
    char _pad_0188[0x2BC - 0x188];
    unsigned long attribute_flags;  // +0x2BC
    char _pad_02C0[0x30A - 0x2C0];
    short phase;                    // +0x30A
    short phase_step;               // +0x30C
    char _pad_030E[0x318 - 0x30E];
    Vec3f velocity;                 // +0x318
    Vec3f center;                   // +0x324
    short current_hp;               // +0x330
    char _pad_0332[0x334 - 0x332];
    Obj *target;                    // +0x334
    char _pad_0338[0x33C - 0x338];
    BpAttack *bp_attack;            // +0x33C
    char _pad_0340[0x350 - 0x340];
    long variant;                   // +0x350
    unsigned short target_id;       // +0x354
    short idle_wait_frames;         // +0x356
    short phase_timer;              // +0x358
    short prev_hp;                  // +0x35A
    char _pad_035C[0x368 - 0x35C];
    void *group_child;              // +0x368
    PackParams *params;             // +0x36C
    float entry_param1, entry_param2, entry_param3, entry_param4, entry_param5;   // +0x370..+0x380
    long entry_param6;              // +0x384
    long entry_param7;              // +0x388
    long drop_rt_index;             // +0x38C
    short provoked_frames;          // +0x390
    short f_0392;                   // +0x392
    long has_group_parent;          // +0x394
    long group_child_count;         // +0x398
    float sink_offset;              // +0x39C
    float sink_speed;               // +0x3A0
    float sink_limit;               // +0x3A4
    unsigned long blocked_frames;   // +0x3A8
    long appear_pending;            // +0x3AC
    float return_step;              // +0x3B0
    float move_step;                // +0x3B4
    float move_step_alt;            // +0x3B8
    float motion_speed_normal;      // +0x3BC
    float motion_speed_alt;         // +0x3C0
    // ---- propre au Dolmolm
    Fade fade;                      // +0x3C4 (0x20)
    Obj *traces[2];                 // +0x3E4
    float back_chance;              // +0x3EC (GC +0x3CC : entry_param3 + 0.3)
    float grab_chance;              // +0x3F0 (GC +0x3D0 : entry_param4 + 0.3)
    float back_dist;                // +0x3F4 (GC +0x3D4 : distance parcourue en recul)
    Move *move;                     // +0x3F8
    long f_03FC;
};

typedef void (*Fn)(void *);
typedef long (*FnL)(void *);
#define VT(o, n) (((Obj *)(o))->vt[2 + (n)])

}

#endif
