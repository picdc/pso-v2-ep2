// Phase 154, lot B (docs/dc/256b-merillia-gee-berill.md) : structures DC de Merillia / Meriltas (merillia.cpp)
// et de son essai sous qemu-sh4 (selftest_merillia.cpp). Types communs : enemy154b.h (à inclure avant).
// Déplacements DC : TObjEnePackBase (preuve decomp/tests/mwshc/units/TObjEnePackBase_8C0E3A94.cpp),
// TObjEnemy (decomp/symbols/class-fields.csv) ; TTecTargetPointBase (preuve TTecJelin.cpp, class-fields.csv).
// Champs GC (TObjEneMerillLia, objet de 0x3DC) : GC +0x334..+0x3A4 = DC +0x350..+0x3C0 (décalage 0x1C).
#ifndef MERILLIA_H
#define MERILLIA_H

extern "C" {

struct MerilStats { char _pad_0000[0x10]; float height; char _pad_0014[0x18 - 0x14]; long level; };   // +0x18 : niveau (GC FUN_800d50c8)
struct MerilSphere { float x, y, z, radius; long f_0010, f_0014; unsigned long flags; long f_001C[4]; };   // 0x2C
struct MerilMotionDef { unsigned long kind; long bml; float speed; unsigned long flags; };                // 0x10
struct MerilParams { float search_radius; float home_radius; long turn_speed; long f_000C, f_0010, f_0014, f_0018; };
struct MerilMove {                  // entrée de mouvement de BattleParam (0x30)
    float step, motion_speed, step_alt, motion_speed_alt;
    float spore_power;              // +0x10 : puissance des spores (GC : 1er argument de FUN_802a8ea4)
    float flee_step;                // +0x14 : pas de la fuite (GC +0x3D4 ; 0 : pas ordinaire)
    long hp_percent;                // +0x18 : seuil de PV (en %) des réactions au coup (GC +0x3CC = / 100)
    long f_001C[5];
};
struct MerilFade {                  // TMaterialFadeAdditive (vtable 8C27531C), vptr en +0x14
    char _pad_0000[0x14];
    void **vt;
    float level;
    long f_001C;
};
struct MerilAttack { long type; float power; };   // Attack de receive_attack (slot 25), passée par valeur

struct MerilObj {                   // champs DC lus sur la cible (joueur)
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
    MerilSphere *spheres;           // +0xDC
    long sphere_count;              // +0xE0
    char _pad_00E4[0x324 - 0xE4];
    Vec3f center;                   // +0x324
    char _pad_0330[0x37C - 0x330];
    unsigned long floor;            // +0x37C (joueur)
};

struct Meril {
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
    MerilSphere *spheres;           // +0x0DC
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
    MerilStats *stats;              // +0x184
    char _pad_0188[0x198 - 0x188];
    short max_hp;                   // +0x198
    char _pad_019A[0x2BC - 0x19A];
    unsigned long attribute_flags;  // +0x2BC
    char _pad_02C0[0x30A - 0x2C0];
    short phase;                    // +0x30A
    short phase_step;               // +0x30C
    char _pad_030E[0x318 - 0x30E];
    Vec3f velocity;                 // +0x318
    Vec3f center;                   // +0x324
    short current_hp;               // +0x330
    char _pad_0332[0x334 - 0x332];
    MerilObj *target;               // +0x334
    char _pad_0338[0x350 - 0x338];
    long variant;                   // +0x350
    unsigned short target_id;       // +0x354
    short idle_wait_frames;         // +0x356
    short phase_timer;              // +0x358
    short prev_hp;                  // +0x35A
    char _pad_035C[0x368 - 0x35C];
    void *group_child;              // +0x368
    MerilParams *params;            // +0x36C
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
    long appear_pending;            // +0x3AC (GC +0x390 : enfouie / à faire sortir)
    float return_step;              // +0x3B0
    float move_step;                // +0x3B4
    float move_step_alt;            // +0x3B8
    float motion_speed_normal;      // +0x3BC
    float motion_speed_alt;         // +0x3C0
    // ---- propre à Merillia (GC +0x3A8..+0x3DC)
    MerilFade fade;                 // +0x3C4 (GC +0x3A8)
    float flee_chance;              // +0x3E4 (GC +0x3C4 : param1 - 0,2, au moins 0)
    float shoot_chance;             // +0x3E8 (GC +0x3C8 : param3 - 0,2, au moins 0)
    float hp_ratio;                 // +0x3EC (GC +0x3CC : mouvement +0x18 / 100)
    float detect_radius;            // +0x3F0 (GC +0x3D0 : param5 + 100, au moins 15)
    float flee_step;                // +0x3F4 (GC +0x3D4 : mouvement +0x14)
    short flee_frames;              // +0x3F8 (GC +0x3D8 : (int)param4 + 300)
    short blink;                    // +0x3FA (DC : clignotement de l'apparition, GC bit 9 de TObject)
    MerilMove *move;                // +0x3FC
};

// TTecTargetPointBase (vtable 8C271314, 0x108 octets) + champs des spores (GC TTecKafun, 0x100 octets)
struct MerilSpore {
    const char *name;               // +0x00
    unsigned short flags;           // +0x04 (bit 0 : à détruire)
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x18
    char _pad_001C[0x1E - 0x1C];
    unsigned short size;            // +0x1E
    void *owner;                    // +0x20
    Vec3f pos;                      // +0x24
    char _pad_0030[0x7E - 0x30];
    short level;                    // +0x7E
    char _pad_0080[0xD0 - 0x80];
    unsigned short owner_id;        // +0xD0
    char _pad_00D2[0xD4 - 0xD2];
    long hit_sphere;                // +0xD4
    char _pad_00D8[0x104 - 0xD8];
    MerilObj *colli;                // +0x104 (TObjColli, sphères en +0xDC)
    float power;                    // +0x108 (GC +0xEC)
    long kind;                      // +0x10C (GC +0xF8 : 15 = poison)
};

}

#endif
