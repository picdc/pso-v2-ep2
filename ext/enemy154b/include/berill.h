// Phase 154, lot B (docs/dc/256b-merillia-gee-berill.md) : structures DC du Sinow Berill / Sinow Spigell
// (berill.cpp) et de son essai sous qemu-sh4 (selftest_berill.cpp). À inclure après enemy154b.h.
// Déplacements DC : TObjEneDD_ST (preuve decomp/tests/mwshc/units/TObjEneDD_ST_8C05C01C.cpp, 0x3DC octets),
// champs de la base relevés dans la preuve de TObjEneMe3Shinowa (decomp/tests/mwshc/units/TObjEneMe3Shinowa.cpp).
// Champs propres : ceux de TObjEneMe3Stelth GC (0x3C0..0x44C), décalés de +0x1C comme toute la plage
// TObjEnemy / TObjEneDD_ST (analysis/gc-dc-fields.tsv : GC +0x330.. -> DC +0x34C..).
#ifndef BERILL_H
#define BERILL_H

extern "C" {

struct BerSphere {                  // sphère de collision (0x2C), comme ShinowaSphere DC
    float w0;
    float height;                   // +0x04 (slot 94 : center.y - pos.y)
    float w2, w3, w4;
    long w5;
    unsigned long flags;            // +0x18 (bits GC >= 0x100 décalés d'un rang sur DC)
    Vec3f pos;                      // +0x1C
    long w10;
};
struct BerMotionDef { unsigned long kind; long bml; float speed; unsigned long flags; };   // 0x10 (DC)
struct BerVariantParams { float search; float speed; long turn; long f_000C, f_0010, f_0014, f_0018; };
struct BerAttack { short min_atp, max_atp, min_ata, max_ata; float distance_x; long angle; };
// entrée de mouvement de BattleParam (0x30), champs lus par TObjEneMe3Stelth GC
struct BerMove {
    float approach_speed;           // +0x00 phase 6
    float f_0004;
    float lunge_step;               // +0x08 phase 8 (images 0 à 5)
    float lunge_motion_speed;       // +0x0C vitesse de la motion 7
    float damage_motion_speed;      // +0x10 vitesse de la motion 4
    float support_chance;           // +0x14 Spigell : chance de Shifta/Deband au lieu de Gi Foie
    long support_level;             // +0x18 niveau de Resta / Shifta / Deband
    long support_frames;            // +0x1C attente après le soutien (phase 11)
    long lunge_hold;                // +0x20 images figées à la fin du coup (phase 8)
    long foie_level;                // +0x24 niveau de Gi Foie / Ra Foie
    long f_0028, f_002C;
};
struct TexName154b { void *filename; unsigned long attr; unsigned long texaddr; };
struct TexList154b { TexName154b *textures; unsigned long count; };
struct NjMotion154b { void *mdata; unsigned long nb_frame; };
struct BerFade {                    // TMaterialFadeAdditive (0x1C) : couleur +0x00, vptr +0x14, niveau +0x18
    float a, r, g, b;               // +0x00 (a : -1 caché .. 0 visible)
    float step;                     // +0x10
    void **vt;                      // +0x14 (slots : 2 show, 3 hide, 4 fade_out, 5 fade_in, 6 begin, 7 end)
    float level;                    // +0x18
};

struct BerObj {                     // champs lus sur une cible (joueur ou ennemi)
    const char *name;               // +0x000
    unsigned short flags;           // +0x004
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x018
    char _pad_001C[0x20 - 0x1C];
    unsigned short entity_id;       // +0x020
    char _pad_0022[0x3C - 0x22];
    Vec3f pos;                      // +0x03C
    char _pad_0048[0x64 - 0x48];
    long angle_y;                   // +0x064
    char _pad_0068[0x308 - 0x68];
    short player_type;              // +0x308 (joueur : 1 = joueur local)
    char _pad_030A[0x324 - 0x30A];
    Vec3f center;                   // +0x324
    char _pad_0330[0xBCC - 0x330];
    char inventory[4];              // +0xBCC (joueur)
};

struct Berill {
    const char *name;               // +0x000
    unsigned short flags;           // +0x004 (bit 0 : destruction demandée)
    unsigned short f_0006;
    char _pad_0008[0x18 - 0x08];
    void **vt;                      // +0x018
    unsigned short task_time;       // +0x01C
    unsigned short size;            // +0x01E
    unsigned short entity_id;       // +0x020
    char _pad_0022[0x28 - 0x22];
    void *texlist;                  // +0x028
    short room_id;                  // +0x02C
    char _pad_002E[0x34 - 0x2E];
    unsigned long game_flags;       // +0x034
    NjObject *model;                // +0x038
    Vec3f pos;                      // +0x03C
    Vec3f prev_pos;                 // +0x048
    Vec3f spawn_pos;                // +0x054
    long angle_x;                   // +0x060
    long angle_y;                   // +0x064
    long angle_z;                   // +0x068
    char _pad_006C[0x78 - 0x6C];
    Vec3f effect_pos;               // +0x078
    char _pad_0084[0xDC - 0x84];
    BerSphere *spheres;             // +0x0DC
    char _pad_00E0[0xE8 - 0xE0];
    unsigned long motion_ctrl;      // +0x0E8 (0x10 : motion finie, 8 : marque d'attaque)
    char _pad_00EC[0xF0 - 0xEC];
    short motion_index;             // +0x0F0
    char _pad_00F2[0xF8 - 0xF2];
    float motion_frame;             // +0x0F8
    char _pad_00FC[0x100 - 0xFC];
    float motion_speed;             // +0x100
    char _pad_0104[0x110 - 0x104];
    void *motion_table;             // +0x110
    void *motion_list;              // +0x114
    char _pad_0118[0x130 - 0x118];
    NjMotion154b *motion;           // +0x130
    char _pad_0134[0x1AE - 0x134];
    short cur_evp;                  // +0x1AE
    char _pad_01B0[0x30A - 0x1B0];
    short phase;                    // +0x30A
    short phase_step;               // +0x30C
    char _pad_030E[0x318 - 0x30E];
    Vec3f velocity;                 // +0x318
    Vec3f center;                   // +0x324
    short current_hp;               // +0x330
    char _pad_0332[0x33C - 0x332];
    BerAttack *bp_attack;           // +0x33C
    char _pad_0340[0x36C - 0x340];
    BerVariantParams *variant_params;   // +0x36C
    float entry_param1, entry_param2, entry_param3, entry_param4, entry_param5;   // +0x370..+0x380
    long entry_param6;              // +0x384
    long entry_param7;              // +0x388
    long drop_rt_index;             // +0x38C
    long requested_phase;           // +0x390
    long after_flinch_phase;        // +0x394
    float wall_margin;              // +0x398
    char _pad_039C[0x3A8 - 0x39C];
    unsigned short target_id;       // +0x3A8
    short f_03AA;
    BerObj *target_entity;          // +0x3AC
    Vec3f target_point;             // +0x3B0
    Vec3f target_dir;               // +0x3BC
    float target_distance;          // +0x3C8
    long retarget_counter;          // +0x3CC
    long retarget_interval;         // +0x3D0
    long los_check_counter;         // +0x3D4
    long los_check_interval;        // +0x3D8
    // ---- TObjEneMe3Stelth (GC +0x3C0 .. +0x44C)
    long stealth;                   // +0x3DC (GC +0x3C0) 1 : invisible
    long appear_ground;             // +0x3E0 (GC +0x3C4) 1 : sort du sol, 0 : tombe du plafond
    long kind;                      // +0x3E4 (GC +0x3C8) 0 Berill, 1 Spigell
    unsigned long sflags;           // +0x3E8 (GC +0x3CC) 1 occupé, 2 caché, 4 fondu, 8 transition,
                                    //        0x10000 pas de bond, 0x40000 pas de verrouillage cette image
    float home_y;                   // +0x3EC (GC +0x3D0)
    float height;                   // +0x3F0 (GC +0x3D4) décalage vertical du dessin
    float tech_chance;              // +0x3F4 (GC +0x3D8) param3 + 0.4
    float cloak_chance;             // +0x3F8 (GC +0x3DC) param2 + 0.3
    float decloak_chance;           // +0x3FC (GC +0x3E0) param5 + 0.1
    float warp_chance;              // +0x400 (GC +0x3E4) param4 + 0.5
    unsigned long eye_color;        // +0x404 (GC +0x3E8)
    long attack_count;              // +0x408 (GC +0x3EC)
    long tex_variant;               // +0x40C (GC +0x3F0) = param6
    short saved_evp;                // +0x410 (GC +0x3F4)
    short f_0412;
    Vec3f tech_point;               // +0x414 (GC +0x3F8)
    BerFade fade;                   // +0x420 (GC +0x404 ; vptr +0x434)
    long flicker;                   // +0x43C (GC +0x420)
    long step;                      // +0x440 (GC +0x424)
    long frames;                    // +0x444 (GC +0x428)
    long dir_angle;                 // +0x448 (GC +0x42C)
    float speed;                    // +0x44C (GC +0x430)
    float aux;                      // +0x450 (GC +0x434) : produit scalaire, racine, glissade
    long f_0454, f_0458, f_045C;    // +0x454 (GC +0x438..+0x440)
    BerObj *child0;                 // +0x460 (GC +0x444)
    BerObj *child1;                 // +0x464 (GC +0x448)
};

struct BerItem { char _pad_0000[0xE8]; unsigned long item_id; };   // objet d'inventaire (id +0xE8)
struct BerAttackArg { long w0, w1; };   // structure Attack passée par valeur à receive_attack (8 octets)

void *ext154b_berill_create(void *rec);
void ext154b_berill_load_assets(void);
void ext154b_berill_release_assets(void);

#define BER_VT(o, n) ((*(void ***)((char *)(o) + 0x18))[2 + (n)])

}

#endif
