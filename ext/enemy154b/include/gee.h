// Phase 154, lot B (docs/dc/256b-merillia-gee-berill.md) : structures DC du Gee (gee.cpp) et de son aiguille,
// et de son essai sous qemu-sh4 (selftest_gee.cpp). Types communs : enemy154b.h (à inclure avant).
// Déplacements DC : TObjEneDD_ST (preuve decomp/tests/mwshc/units/TObjEneDD_ST_8C05C01C.cpp) et la Canadine
// DC, frère prouvé du Gee (decomp/tests/mwshc/units/TObjEneMe1Canadin.cpp : mêmes champs jusqu'à +0x430).
// Champs propres du Gee GC (TObjEneMe1Gee, objet de 0x490) : GC +0x3C0..+0x48C = DC +0x3DC..+0x4A8 (décalage
// 0x1C, celui de TObjEneDD_ST : GC 0x3C0 octets, DC 0x3DC). Aiguille : base DC TObjColli (0xE4 octets).
#ifndef GEE_H
#define GEE_H

extern "C" {

struct GeeSphere {                  // sphère de collision DC (0x2C)
    Vec3f local;                    // +0x00
    float r0, r1;                   // +0x0C (r0 : rayon ou demi-longueur ; r1 : demi-largeur d'une boîte)
    long shape;                     // +0x14 (0 sphère, 1 boîte)
    unsigned long flags;            // +0x18
    Vec3f world;                    // +0x1C
    float r2;                       // +0x28
};
struct GeeMotionDef { unsigned long kind; long bml; float speed; unsigned long flags; };   // 0x10
struct GeeColor { float a, r, g, b; };
struct GeeCsnHit { long f_0000; Vec3f *point; };   // résultat de csnVector (8C011214) : point touché
struct GeeHit { long kind; float power; };   // Attack de receive_attack (slot 25), passée par valeur
struct GeeMove {                    // entrée de mouvement de BattleParam (0x30), lue comme le GC
    float chase_speed;              // +0x00 : vitesse d'approche du combattant rapproché
    float needle_power;             // +0x04 : puissance de l'aiguille
    long f_0008[4];
    long aim_frames;                // +0x18 : visée avant le tir
    long f_001C;
    long reload_frames;             // +0x20 : attente après un tir
    long shot_count;                // +0x24 : tirs par salve
    long flinch_frames;             // +0x28 : attente au sol après un recul
    long f_002C;
};
struct GeeFade {                    // TMaterialFadeAdditive (0x1C, vptr en +0x14)
    char _pad_0000[0x14];
    void **vt;                      // +0x14 : 1 set_fade_frames, 2 show, 4 is_faded_out, 5 is_faded_in,
    char _pad_0018[0x1C - 0x18];    //         6 begin_draw, 7 end_draw
};
struct GeeObj {                     // champs DC lus sur une entité (joueur visé, propriétaire)
    const char *name;               // +0x00
    unsigned short flags;           // +0x04
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x18
    char _pad_001C[0x20 - 0x1C];
    unsigned short entity_id;       // +0x20
    char _pad_0022[0x2C - 0x22];
    short room;                     // +0x2C
    char _pad_002E[0x34 - 0x2E];
    unsigned long entity_flags;     // +0x34
    char _pad_0038[0x3C - 0x38];
    Vec3f pos;                      // +0x3C
    char _pad_0048[0x324 - 0x48];
    Vec3f center;                   // +0x324
};

struct Gee {
    const char *name;               // +0x000
    unsigned short flags;           // +0x004 (bit 0 : à détruire)
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x018
    unsigned short task_time;       // +0x01C
    unsigned short size;            // +0x01E
    unsigned short entity_id;       // +0x020
    char _pad_0022[0x28 - 0x22];
    void *texlist;                  // +0x028
    short room;                     // +0x02C
    char _pad_002E[0x34 - 0x2E];
    unsigned long entity_flags;     // +0x034 (GC +0x30)
    NjObject *model;                // +0x038 (GC +0x34)
    Vec3f pos;                      // +0x03C (GC +0x38) : au sol ; le corps est dessiné à pos.y + hover
    Vec3f prev_pos;                 // +0x048
    Vec3f spawn_pos;                // +0x054 (GC +0x50)
    char _pad_0060[0x64 - 0x60];
    long angle_y;                   // +0x064 (GC +0x60)
    long angle_z;                   // +0x068
    char _pad_006C[0x78 - 0x6C];
    Vec3f effect_pos;               // +0x078 (GC +0x74)
    char _pad_0084[0xDC - 0x84];
    GeeSphere *spheres;             // +0x0DC (GC +0xA4)
    long sphere_count;              // +0x0E0
    char _pad_00E4[0xF0 - 0xE4];
    short motion_index;             // +0x0F0 (GC +0xB8)
    char _pad_00F2[0xF8 - 0xF2];
    float motion_frame;             // +0x0F8
    char _pad_00FC[0x100 - 0xFC];
    float motion_speed;             // +0x100
    char _pad_0104[0x110 - 0x104];
    void *motion_table;             // +0x110
    void *motion_list;              // +0x114
    char _pad_0118[0x30A - 0x118];
    short phase;                    // +0x30A (GC +0x326)
    char _pad_030C[0x318 - 0x30C];
    Vec3f velocity;                 // +0x318 (GC +0x308)
    Vec3f center;                   // +0x324 (GC +0x2FC)
    short current_hp;               // +0x330
    char _pad_0332[0x36C - 0x332];
    void *variant_params;           // +0x36C (GC +0x350)
    float entry_param1, entry_param2, entry_param3, entry_param4, entry_param5;   // +0x370 (GC +0x354)
    long entry_param6;              // +0x384
    char _pad_0388[0x390 - 0x388];
    long requested_phase;           // +0x390
    long flinch_return_phase;       // +0x394 (GC +0x378)
    float wall_margin;              // +0x398 (GC +0x37C)
    char _pad_039C[0x3AC - 0x39C];
    GeeObj *target_entity;          // +0x3AC (GC +0x390)
    Vec3f target_pos;               // +0x3B0 (GC +0x394)
    Vec3f target_dir;               // +0x3BC (GC +0x3A0)
    float target_distance;          // +0x3C8 (GC +0x3AC)
    char _pad_03CC[0x3DC - 0x3CC];
    // ---- propre au Gee (GC +0x3C0..+0x48C)
    Gee *group_leader;              // +0x3DC : soi-même (pas de meneur Gee sur GC : code mort)
    long in_group;                  // +0x3E0 : 0 (GC 1 et 2 : jamais créés)
    unsigned long type_flags;       // +0x3E4 : 0x100 IN, 0x200 OUT, 0x2000000 LOW, 0x4000000 HIGH APPEAR,
                                    //   0x80000 hauteur atteinte, 0x40000 cible tenue, 0x400000 caché,
                                    //   0x1000000 sol trouvé, 0x100000 seul, 0x40 ordre de fuite
    GeeFade fade;                   // +0x3E8 (GC +0x3CC)
    float raised_height;            // +0x404 (GC +0x3E8) : 45
    float cruise_height;            // +0x408 : 15
    float random_height;            // +0x40C : 15..20
    float hover_height;             // +0x410 : center_height - pos.y
    float center_height;            // +0x414 (GC +0x3F8) : altitude réelle du corps
    float needle_speed;             // +0x418 (GC +0x3FC) : param4 + 6
    float appear_speed;             // +0x41C (GC +0x400) : param3 + 1
    long start_timer;               // +0x420 (GC +0x404)
    long attack_count;              // +0x424 (GC +0x408)
    long f_0428;
    unsigned long tint_color;       // +0x42C
    Vec3f node_pos[2];              // +0x430 (GC +0x414 : capture de nœuds non lue, gardée pour la forme)
    GeeMove *move;                  // +0x448 (GC +0x42C)
    long choose_counter;            // +0x44C (GC +0x430)
    long step;                      // +0x450 (GC +0x434)
    long timer;                     // +0x454 (GC +0x438)
    long side;                      // +0x458 (GC +0x43C) : côté du coup / nombre de passes
    long f_045C;
    long angle_step;                // +0x460 (GC +0x444)
    float fa;                       // +0x464 (GC +0x448) : vitesse (élan, recul), sin (bascule)
    float fb;                       // +0x468 (GC +0x44C) : montée, rayon, cos
    float fc;                       // +0x46C (GC +0x450) : vitesse radiale
    Vec3f aim;                      // +0x470 (GC +0x454) : point visé / direction de la ronde
    void *effect0;                  // +0x47C (GC +0x460)
    void *effect1;                  // +0x480 (GC +0x464)
    GeeColor glow;                  // +0x484 (GC +0x468)
    unsigned long glow_material;    // +0x494 (GC +0x478)
    long glow_mode;                 // +0x498 (GC +0x47C) : 1 s'éteint, 2 s'allume, 3 clignote
    long blink_pattern;             // +0x49C
    long blink_timer;               // +0x4A0
    long blink_index;               // +0x4A4
    unsigned short leader_id;       // +0x4A8 (GC +0x48C)
    short f_04AA;
};                                  // 0x4AC

// aiguille (GC TObjEneMe1Gee_NEEDLE 0xC4, base TNeedleShoot) : réécrite sur TObjColli DC (0xE4)
struct GeeNeedle {
    const char *name;               // +0x00
    unsigned short flags;           // +0x04 (bit 0 : à détruire)
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x18
    unsigned short task_time;       // +0x1C
    unsigned short size;            // +0x1E
    unsigned short entity_id;       // +0x20
    char _pad_0022[0x2C - 0x22];
    short room;                     // +0x2C
    char _pad_002E[0x34 - 0x2E];
    unsigned long entity_flags;     // +0x34
    char _pad_0038[0x3C - 0x38];
    Vec3f pos;                      // +0x3C : milieu du dernier pas (boîte de collision)
    char _pad_0048[0x64 - 0x48];
    long angle_y;                   // +0x64 : cap de la boîte
    char _pad_0068[0xDC - 0x68];
    GeeSphere *spheres;             // +0xDC
    long sphere_count;              // +0xE0
    // ---- propre (GC +0x6C..+0xC0)
    Vec3f tip;                      // +0xE4 (GC +0x6C) : pointe
    Vec3f prev_tip;                 // +0xF0 (GC +0x28)
    Vec3f dir;                      // +0xFC (GC +0x94)
    long rot_x;                     // +0x108 (GC +0xA0)
    long rot_y;                     // +0x10C (GC +0xA4)
    float speed;                    // +0x110 (GC +0xAC)
    float range;                    // +0x114 (GC +0x20) : 1000
    float travelled;                // +0x118 (GC +0x24)
    float power;                    // +0x11C (GC +0xBC)
    long life;                      // +0x120 (GC +0xC0) : 150 images après l'arrêt
    long active;                    // +0x124 (GC +0xB8)
    unsigned short owner_id;        // +0x128 (GC +0x34)
    short f_012A;
};                                  // 0x12C

}

#endif
