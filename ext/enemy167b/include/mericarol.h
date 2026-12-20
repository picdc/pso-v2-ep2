// Phase 167, lot B (docs/dc/274-mericarol.md) : structures DC de Mericarol (mericarol.cpp), de sa bombe, de sa
// malédiction et de son gaz, et de son essai (selftest_mericarol.cpp). À inclure après enemy167b.h.
// Déplacements DC : TObjEneDD_ST (decomp/tests/mwshc/units/TObjEneDD_ST_8C05C01C.cpp), sonde et bombe :
// TObjEneDD_Damage (TObjEneDD_Damage.cpp, TObjEneRe2Flower.cpp), gaz : TTecTargetPointBase.
#ifndef MERICAROL_H
#define MERICAROL_H

extern "C" {

struct MeriSphere {                 // sphère de collision DC (0x2C)
    Vec3f local;                    // +0x00
    float r0, r1;                   // +0x0C
    long shape;                     // +0x14
    unsigned long flags;            // +0x18
    Vec3f world;                    // +0x1C
    float r2;                       // +0x28
};
struct MeriMotionDef { unsigned long kind; long bml; float speed; unsigned long flags; };
struct MeriHit { long kind; float power; };          // Attack de receive_attack (slot 25), par valeur
struct MeriPush { float push; unsigned long flags; };   // descripteur de TObjEneDD_Damage (bit 0 : joueurs)
struct MeriPoly { Vec3f point; Vec3f normal; };
struct MeriFloor { unsigned long attr; MeriPoly *poly; };   // résultat de csnVecterUnder / csnVectorUnder
struct MeriFade { char _pad_0000[0x14]; void **vt; float level; };   // TMaterialFade (0x1C, vptr +0x14)
struct MeriPointTable { Vec3f *points; long channels, frames; float first, last, step; };   // 0x18

struct MeriMove {                   // entrée de mouvement de BattleParam (0x30), lue comme le GC
    float dash_power;               // +0x00 : puissance de la charge
    float gas_power;                // +0x04 : puissance du gaz (mort subite)
    float bomb_power;               // +0x08
    float bomb_speed;               // +0x0C
    float gas_radius;               // +0x10
    float gas_release;              // +0x14 : chance de lâcher le gaz si le tirage la dépasse
    long f_0018, f_001C;
    long spit_delay;                // +0x20 : images de poursuite avant un crachat
    long gas_frames;                // +0x24 : images de charge du gaz
    long claw_rest;                 // +0x28 : images d'attente après les griffes
    long confuse_percent;           // +0x2C : chance de confusion de la bombe (%)
};

struct MeriObj {                    // champs DC lus sur une entité (joueur, sonde)
    const char *name;               // +0x000
    unsigned short flags;           // +0x004 (bit 0 : à détruire)
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x018
    char _pad_001C[0x20 - 0x1C];
    unsigned short entity_id;       // +0x020
    char _pad_0022[0x34 - 0x22];
    unsigned long entity_flags;     // +0x034
    char _pad_0038[0x3C - 0x38];
    Vec3f pos;                      // +0x03C
    char _pad_0048[0xDC - 0x48];
    MeriSphere *spheres;            // +0x0DC
    long sphere_count;              // +0x0E0
    char _pad_00E4[0x308 - 0xE4];
    short player_type;              // +0x308 (2 : ennemi ou joueur à terre)
    char _pad_030A[0x324 - 0x30A];
    Vec3f center;                   // +0x324
    short current_hp;               // +0x330
    short current_tp;               // +0x332
};

struct Meri {
    const char *name;               // +0x000
    unsigned short flags;           // +0x004
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x018
    unsigned short task_time;       // +0x01C
    unsigned short size;            // +0x01E
    unsigned short entity_id;       // +0x020
    char _pad_0022[0x28 - 0x22];
    NjTexList *texlist;             // +0x028
    short room;                     // +0x02C
    char _pad_002E[0x34 - 0x2E];
    unsigned long entity_flags;     // +0x034
    NjObject *model;                // +0x038
    Vec3f pos;                      // +0x03C
    Vec3f prev_pos;                 // +0x048
    Vec3f spawn_pos;                // +0x054
    char _pad_0060[0x64 - 0x60];
    long angle_y;                   // +0x064
    char _pad_0068[0x78 - 0x68];
    Vec3f effect_pos;               // +0x078
    char _pad_0084[0x94 - 0x84];
    char floor_cells[0x40];         // +0x094 : tampon de csnVectorUnder
    char _pad_00D4[0xDC - 0xD4];
    MeriSphere *spheres;            // +0x0DC
    long sphere_count;              // +0x0E0
    char _pad_00E4[0xE8 - 0xE4];
    unsigned long motion_ctrl;      // +0x0E8 (0x10 : motion finie)
    unsigned long motion_flags;     // +0x0EC
    short motion_index;             // +0x0F0
    char _pad_00F2[0xF8 - 0xF2];
    float motion_frame;             // +0x0F8
    float motion_frames;            // +0x0FC : nombre d'images de la motion
    float motion_speed;             // +0x100
    char _pad_0104[0x110 - 0x104];
    void *motion_table;             // +0x110
    void *motion_list;              // +0x114
    char _pad_0118[0x184 - 0x118];
    char *stats;                    // +0x184 (niveau en +0x18)
    char _pad_0188[0x198 - 0x188];
    short max_hp;                   // +0x198
    char _pad_019A[0x30A - 0x19A];
    short phase;                    // +0x30A
    char _pad_030C[0x318 - 0x30C];
    Vec3f velocity;                 // +0x318
    Vec3f center;                   // +0x324
    short current_hp;               // +0x330
    char _pad_0332[0x36C - 0x332];
    void *variant_params;           // +0x36C
    float entry_param1, entry_param2, entry_param3, entry_param4, entry_param5;   // +0x370
    long entry_param6;              // +0x384
    char _pad_0388[0x390 - 0x388];
    long requested_phase;           // +0x390
    long flinch_return_phase;       // +0x394 (enemy_set_ai_state)
    float wall_margin;              // +0x398
    char _pad_039C[0x3A8 - 0x39C];
    unsigned short target_id;       // +0x3A8
    short f_03AA;
    MeriObj *target_entity;         // +0x3AC
    Vec3f target_pos;               // +0x3B0
    Vec3f target_dir;               // +0x3BC
    float target_distance;          // +0x3C8
    char _pad_03CC[0x3DC - 0x3CC];
    // ---- propre à Mericarol (GC +0x3C0..+0x4AC, resserré : un fondu de caméra au lieu de quatre)
    MeriObj *traces[2];             // +0x3DC (GC +0x3C0) : TAttackTrace_Polygon des deux griffes
    MeriFade camera_fade;           // +0x3E4 (GC +0x3C8) : TMaterialFadeAlpha
    MeriFade fade;                  // +0x400 (GC +0x46C) : TMaterialFadeAdditive (apparition)
    unsigned long meri_flags;       // +0x41C (GC +0x438) : 2 bombe au but, 8 en fondu, 0x10 cible tenue,
                                    //   0x20 coup reçu sans recul
    float charge_chance;            // +0x420 (GC +0x440) : param1 + 0,5
    float dash_speed;               // +0x424 (GC +0x444) : param2 + 3, au moins 1
    float gas_chance;               // +0x428 (GC +0x448) : param3 + 0,1
    long retarget_count;            // +0x42C (GC +0x450)
    long variant;                   // +0x430 (GC +0x45C) : 0 Mericarol, 1 Merikle, 2 Mericus
    Vec3f mouth;                    // +0x434 (GC +0x460) : départ de la bombe
    MeriObj *probe;                 // +0x440 (GC +0x48C) : sonde des griffes (TObjColli, rayon 50)
    long step;                      // +0x444 (GC +0x490)
    long timer;                     // +0x448 (GC +0x494)
    long timer2;                    // +0x44C (GC +0x498)
    long wanted_angle;              // +0x450 (GC +0x4A0)
    float fa;                       // +0x454 (GC +0x4A4) : vitesse de fin de charge / enfoncement du corps
    float travelled;                // +0x458 (GC +0x4A8)
    unsigned long hit_players;      // +0x45C (GC : liste d'entiers +0x488) : joueurs déjà heurtés (un bit)
};                                  // 0x460

// bombe (GC TObjEneBm9Mericarol_Bomb 0x118), base DC TObjEneDD_Damage (0xE8)
struct MeriBomb {
    const char *name;               // +0x00
    unsigned short flags;           // +0x04
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x18
    char _pad_001C[0x1E - 0x1C];
    unsigned short size;            // +0x1E
    char _pad_0020[0x3C - 0x20];
    Vec3f pos;                      // +0x3C : au sol, sous la bombe
    char _pad_0048[0xDC - 0x48];
    MeriSphere *spheres;            // +0xDC
    long sphere_count;              // +0xE0
    void *owner;                    // +0xE4
    unsigned short owner_id;        // +0xE8
    short has_floor;                // +0xEA
    Vec3f at;                       // +0xEC : la bombe
    Vec3f vel;                      // +0xF8
    Vec3f look;                     // +0x104 : pas du test de décor (vitesse + 3)
    Vec3f normal;                   // +0x110
    MeriPush push;                  // +0x11C
    MeriHit hit;                    // +0x124
    long confuse;                   // +0x12C
    float fall;                     // +0x130
    long frames;                    // +0x134
    long trail_id;                  // +0x138
    void *head;                     // +0x13C : émetteurs
    void *trail;                    // +0x140
};                                  // 0x144

// malédiction (GC TObjEneBm9Mericarol_EffCurse3, 0x28)
struct MeriCurse {
    const char *name;
    unsigned short flags;           // +0x04
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x18
    char _pad_001C[0x1E - 0x1C];
    unsigned short size;            // +0x1E
    long frames;                    // +0x20
    MeriObj *target;                // +0x24
    void *ptcl;                     // +0x28
};                                  // 0x2C

// gaz (GC TTecKafun), base DC TTecTargetPointBase (0x108)
struct MeriGas {
    const char *name;
    unsigned short flags;           // +0x04
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x18
    char _pad_001C[0x1E - 0x1C];
    unsigned short size;            // +0x1E
    void *owner;                    // +0x20
    Vec3f pos;                      // +0x24
    char _pad_0030[0xD0 - 0x30];
    unsigned short owner_id;        // +0xD0
    char _pad_00D2[0xD4 - 0xD2];
    MeriSphere *hit_sphere;         // +0xD4
    char _pad_00D8[0x104 - 0xD8];
    MeriObj *colli;                 // +0x104
    float power;                    // +0x108
    long kind;                      // +0x10C
};                                  // 0x110

struct MeriCamera { char _pad_0000[0x90]; Vec3f eye; };

}

#endif
