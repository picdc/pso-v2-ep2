// Phase 184, lot A (docs/dc/298-tour.md) : structures DC du Delbiter (delbiter.cpp), de son rayon, et de son essai
// (selftest_delbiter.cpp). À inclure après enemy184a.h. Déplacements DC : TObjEneDD_ST
// (decomp/tests/mwshc/units/TObjEneDD_ST_8C05C01C.cpp), TObjEneDD_Damage et TObjEneDf2Bringer (même dossier).
#ifndef DELBITER_H
#define DELBITER_H

// Premier numéro DC des neuf sons : seule ligne à changer pour les déplacer (banque 4, entrée 0x22).
#ifndef SE_BASE
#define SE_BASE 0x30016
#endif

extern "C" {

struct BiterSphere {                // sphère de collision DC (0x2C)
    Vec3f local;                    // +0x00
    float r0, r1;                   // +0x0C
    long shape;                     // +0x14
    unsigned long flags;            // +0x18
    Vec3f world;                    // +0x1C
    float r2;                       // +0x28
};
struct BiterMotionDef { unsigned long kind; long bml; float speed; unsigned long flags; };
struct BiterHit { long kind; float power; };            // attaque du slot 25, par valeur
struct BiterPush { float push; unsigned long flags; };  // bit 0 : joueurs, bit 1 : ennemis
struct BiterPoly { Vec3f point; Vec3f normal; unsigned long mask; void *poly; };   // CsnHitOut (str_csnVector)
struct BiterFloor { long hit; BiterPoly *poly; };   // résultat de csnVectorUnder (CsnQuery) ; attribut : poly->mask (+0x18)
struct BiterFade { char _pad_0000[0x14]; void **vt; float level; };    // TMaterialFade (0x1C, vptr +0x14)
struct BiterList { long *data; long fill, count, capacity; };          // liste d'entiers (0x10)
struct BiterUv { long nstrips, nverts; void *pairs; short *uv; long f_10; };   // StripUvTable (0x14)

struct BiterMove {                  // entrée de mouvement de BattleParam (0x30), lue comme le GC
    float rush_speed;               // +0x00
    float walk_speed;               // +0x04
    float slash_motion;             // +0x08 : vitesse de la motion du coup
    float beam_motion;              // +0x0C : vitesse de la motion du rayon
    float rush_length;              // +0x10 : course avant la glissade (4 : une seule image)
    float rush_range;               // +0x14 : au-delà de cette distance, il charge
    long slash_rest;                // +0x18 : images d'attente après le coup
    long shock_power;               // +0x1C : puissance de la charge électrique
    long rush_power;                // +0x20
    long beam_power;                // +0x24
    long slash_range;               // +0x28
    long shock_seconds;             // +0x2C
};

struct BiterObj {                   // champs DC lus sur une entité (joueur, sonde)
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
    char _pad_0048[0x64 - 0x48];
    long angle_y;                   // +0x064
    char _pad_0068[0xDC - 0x68];
    BiterSphere *spheres;           // +0x0DC
    long sphere_count;              // +0x0E0
    char _pad_00E4[0x308 - 0xE4];
    short player_type;              // +0x308 (1 : joueur de cette console)
    char _pad_030A[0x324 - 0x30A];
    Vec3f center;                   // +0x324
};

struct Biter {
    const char *name;               // +0x000
    unsigned short flags;           // +0x004
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x018
    unsigned short task_time;       // +0x01C
    unsigned short size;            // +0x01E
    unsigned short entity_id;       // +0x020
    char _pad_0022[0x28 - 0x22];
    NjTexList *texlist;             // +0x028
    char _pad_002C[0x34 - 0x2C];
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
    BiterSphere *spheres;           // +0x0DC
    long sphere_count;              // +0x0E0
    char _pad_00E4[0xE8 - 0xE4];
    unsigned long motion_ctrl;      // +0x0E8 (0x10 : motion finie)
    char _pad_00EC[0xF0 - 0xEC];
    short motion_index;             // +0x0F0
    char _pad_00F2[0xF8 - 0xF2];
    float motion_frame;             // +0x0F8
    char _pad_00FC[0x110 - 0xFC];
    void *motion_table;             // +0x110
    void *motion_list;              // +0x114
    char _pad_0118[0x198 - 0x118];
    short max_hp;                   // +0x198
    char _pad_019A[0x1B6 - 0x19A];
    unsigned short attacker_id;     // +0x1B6
    char _pad_01B8[0x30A - 0x1B8];
    short phase;                    // +0x30A
    char _pad_030C[0x318 - 0x30C];
    Vec3f velocity;                 // +0x318 : recul
    Vec3f center;                   // +0x324
    short current_hp;               // +0x330
    char _pad_0332[0x36C - 0x332];
    void *variant_params;           // +0x36C
    float entry_param1, entry_param2, entry_param3, entry_param4, entry_param5;   // +0x370
    long entry_param6;              // +0x384
    char _pad_0388[0x394 - 0x388];
    long flinch_return_phase;       // +0x394 (enemy_set_ai_state)
    float wall_margin;              // +0x398
    char _pad_039C[0x3AC - 0x39C];
    BiterObj *target_entity;        // +0x3AC
    Vec3f target_pos;               // +0x3B0
    Vec3f target_dir;               // +0x3BC
    float target_distance;          // +0x3C8
    char _pad_03CC[0x3DC - 0x3CC];
    // ---- propre au Delbiter (GC +0x3C0..+0x4E0, resserré : un fondu de caméra au lieu de quatre)
    unsigned long biter_flags;      // +0x3DC : B_HIDDEN, B_FADING, B_FIRM, B_REVENGE, B_SHOCK
    BiterFade fade;                 // +0x3E0 : TMaterialFadeColorAlpha (apparition, mort)
    BiterFade camera_fade;          // +0x3FC : TMaterialFadeAlpha
    Vec3f points[3];                // +0x418 : gueule (nœud 12) et griffes (nœuds 22 et 32), relevés au dessin
    long turn_rate;                 // +0x43C : torsion du cou
    long slash_count;               // +0x440
    long rush_count;                // +0x444
    long shock_frames;              // +0x448
    BiterObj *claw;                 // +0x44C : TObjEneDD_Damage, sphère du coup
    BiterObj *ram;                  // +0x450 : TObjColli, sphère de la charge
    BiterList *hits;                // +0x454 : déjà touchés par l'attaque en cours
    float howl_chance;              // +0x458 : param1 + 0,3
    float confuse_chance;           // +0x45C : param2 + 0,3
    float confuse_range;            // +0x460 : param3 + 30, au moins 10
    float beam_chance;              // +0x464 : param4 + 0,3
    float shock_chance;             // +0x468 : param5 + 0,05
    long runner;                    // +0x46C : param6 > 0
    BiterObj *howl_ptcl;            // +0x470 : émetteurs
    BiterObj *shock_ptcl[2];        // +0x474
    long step;                      // +0x47C
    long timer;                     // +0x480
    long aim;                       // +0x484
    float speed;                    // +0x488
    float travelled;                // +0x48C
    long uv;                        // +0x490 : défilement de la texture 0
};                                  // 0x494

// rayon (GC TObjEneDellBiter_Eff_TpAbsorb1, 0xD0), base DC TObjEneDD_Damage (0xE8)
struct BiterBeam {
    const char *name;               // +0x00
    unsigned short flags;           // +0x04
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x18
    char _pad_001C[0x1E - 0x1C];
    unsigned short size;            // +0x1E
    char _pad_0020[0x3C - 0x20];
    Vec3f pos;                      // +0x3C
    char _pad_0048[0xDC - 0x48];
    BiterSphere *spheres;           // +0xDC
    long sphere_count;              // +0xE0
    void *owner;                    // +0xE4
    Vec3f dir;                      // +0xE8
    BiterList *hits;                // +0xF4 : liste du Delbiter
    float length, cursor;           // +0xF8 : pose de la particule tous les 16
    float power;                    // +0x100
    BiterObj *ptcl;                 // +0x104
    long frames;                    // +0x108
};                                  // 0x10C

}

#endif
