// Phase 213 (docs/dc/331-sinow-zoa.md) : structures DC de Sinow Zoa / Sinow Zele (zoa.cpp) et de son essai
// (selftest_zoa.cpp). À inclure après enemy213.h. Déplacements DC : TObjEneDD_ST
// (decomp/tests/mwshc/units/TObjEneDD_ST_8C05C01C.cpp) et TObjEneMe3Shinowa (même dossier).
#ifndef ZOA_H
#define ZOA_H

// Premier numéro DC des sept sons : seule ligne à changer pour les déplacer (banque 3, entrées 0x44..0x4A : à la suite des 68 entrées des MLT de zone DC).
#ifndef SE_BASE
#define SE_BASE 0x30044
#endif

// sons (GC entre parenthèses) et bits de Zoa::zoa_flags, partagés avec l'essai
#define SE_HOP (SE_BASE + 0)                        // GC 0x4003A829 : saut arrière
#define SE_LAND (SE_BASE + 1)                       // GC 0x4003A82A : atterrissage, chutes de la mort
#define SE_RUSH (SE_BASE + 2)                       // GC 0x4003A82C : départ de la ruée
#define SE_FLINCH (SE_BASE + 3)                     // GC 0x4003A82D : recul
#define SE_SWORD (SE_BASE + 4)                      // GC 0x4003AA2B : coup d'épée
#define SE_BREAK (SE_BASE + 5)                      // GC 0x4003AD2E : éclatement
#define SE_CLOAK (SE_BASE + 6)                      // GC 0x4003AD2F : passer furtif, téléportation

#define Z_FIRM 1                                    // coup reçu sans recul
#define Z_HIDDEN 2                                  // pas dessiné
#define Z_FADING 4                                  // dessiné en fondu
#define Z_NO_RUSH 0x10000                           // plus de ruée (ôté en phase 0, en Ultime seulement)
#define Z_NO_LOCK 0x40000                           // pas offert au verrouillage cette image
#define Z_ATTACKED 0x80000                          // écrit seulement
#define Z_REVEALED 0x100000                         // furtif qui se montre le temps d'une attaque
#define STEALTH_COLLI 0x10000000                    // GC 0x8000000 (sphère du furtif), décalé d'un rang
#define STATUS_REVEAL 0x24                          // états subis qui révèlent (paralysie, gel)

extern "C" {

struct ZoaSphere {                  // sphère de collision DC (0x2C)
    Vec3f local;                    // +0x00
    float r0, r1;                   // +0x0C
    long shape;                     // +0x14
    unsigned long flags;            // +0x18
    Vec3f world;                    // +0x1C
    float r2;                       // +0x28
};
struct ZoaMotionDef { unsigned long kind; long bml; float speed; unsigned long flags; };
struct ZoaPoly { Vec3f point; Vec3f normal; };
struct ZoaFloor { unsigned long attr; ZoaPoly *poly; };                 // résultat de csnVectorUnder
// TMaterialFadeAdditive (0x1C, vptr +0x14) : couleur, vitesse, niveau (0 invisible, 1 plein, 2 fin du fondu entrant)
struct ZoaFade { float color[4]; float speed; void **vt; float level; };

struct ZoaMove {                    // entrée de mouvement de BattleParam (0x30), lue comme le GC
    float walk_speed;               // +0x00 : approche
    float f_04;                     // +0x04
    float sword_step;               // +0x08 : avance du coup d'épée (images 0 à 5)
    float sword_motion;             // +0x0C : vitesse de la motion du coup (variante 0 seulement)
    float damage_motion;            // +0x10 : vitesse de la motion du recul (variante 0 seulement)
    float support_chance;           // +0x14 : Zele, soutien plutôt que Barta
    long tech_level;                // +0x18 : niveau du soutien
    long cast_frames;               // +0x1C : attente après le soutien
    long hold_frames;               // +0x20 : attente après le coup d'épée
    long barta_level;               // +0x24
    long f_28, f_2C;
};

struct ZoaItem { char _pad_0000[0xE8]; long item_id; };                  // TItem : id +0xE8

struct ZoaObj {                     // champs DC lus sur une entité (joueur, cible)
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
    char _pad_0068[0x308 - 0x68];
    short player_type;              // +0x308 (1 : joueur de cette console)
    char _pad_030A[0x324 - 0x30A];
    Vec3f center;                   // +0x324
    char _pad_0330[0xBCC - 0x330];
    ZoaItem *equip[13];             // +0xBCC : équipement d'un joueur (6 : arme)
};

struct Zoa {
    const char *name;               // +0x000
    unsigned short flags;           // +0x004
    char _pad_0006[0x18 - 0x06];
    void **vt;                      // +0x018
    unsigned short task_time;       // +0x01C
    unsigned short size;            // +0x01E
    unsigned short entity_id;       // +0x020
    char _pad_0022[0x28 - 0x22];
    TexList *texlist;               // +0x028
    char _pad_002C[0x34 - 0x2C];
    unsigned long entity_flags;     // +0x034 (0x24 : paralysé ou gelé)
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
    ZoaSphere *spheres;             // +0x0DC
    long sphere_count;              // +0x0E0
    char _pad_00E4[0xE8 - 0xE4];
    unsigned long motion_ctrl;      // +0x0E8 (8 : repère de motion, 0x10 : motion finie)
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
    NjMotion *motion;               // +0x130
    char _pad_0134[0x198 - 0x134];
    short max_hp;                   // +0x198
    char _pad_019A[0x30A - 0x19A];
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
    ZoaObj *target_entity;          // +0x3AC
    Vec3f target_pos;               // +0x3B0
    Vec3f target_dir;               // +0x3BC
    float target_distance;          // +0x3C8
    char _pad_03CC[0x3DC - 0x3CC];
    // ---- propre à Sinow Zoa (GC +0x3C0..+0x444, renommé ; noms GC entre parenthèses)
    long variant;                   // +0x3DC : 0 Zoa, 1 Zele (GC +0x3C8)
    unsigned long zoa_flags;        // +0x3E0 : Z_* (GC +0x3CC)
    long stealth;                   // +0x3E4 : furtif maintenant (GC +0x3C0)
    long ground;                    // +0x3E8 : apparition au sol (GC +0x3C4)
    float home_y;                   // +0x3EC : hauteur de la fiche ou de la chute (GC +0x3E0)
    float drop_height;              // +0x3F0 : décalage du modèle (GC +0x3E4)
    float tech_chance;              // +0x3F4 : param3 + 0,4 (GC +0x3E8)
    float stealth_on;               // +0x3F8 : param2 + 0,3 (GC +0x3EC)
    float stealth_off;              // +0x3FC : param5 + 0,1 (GC +0x3F0)
    float warp_chance;              // +0x400 : param4 + 0,5 (GC +0x3F4)
    unsigned long fade_color;       // +0x404 : couleur des nœuds 9, 13, 38 (GC +0x3F8)
    long attack_count;              // +0x408 (GC +0x3FC)
    ZoaFade fade;                   // +0x40C (GC +0x414)
    long reveal;                    // +0x428 : 0, 1 montée, 2 révélé, 3 descente
    long step;                      // +0x42C : sous-étape
    long counter;                   // +0x430 : compteur, minuterie (GC +0x438)
    long alpha;                     // +0x434
    long aim;                       // +0x438 (GC +0x43C)
    float speed;                    // +0x43C (GC +0x440, +0x444)
    float root_y;                   // +0x440
    float dot;                      // +0x444
    Vec3f cast_point;               // +0x448 : nœud 3, relevé au dessin
};                                  // 0x454

}

#endif
