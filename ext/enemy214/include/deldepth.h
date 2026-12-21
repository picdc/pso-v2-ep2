// Phase 214 (docs/dc/332-deldepth.md) : structures DC de Deldepth (deldepth.cpp), de sa mine, et de son essai
// (selftest_deldepth.cpp). À inclure après enemy214.h. Déplacements DC de TObjEnemy : preuve
// decomp/tests/mwshc/units/TObjEneSlimeOne.cpp (même parent), symbols/class-fields.csv.
#ifndef DELDEPTH_H
#define DELDEPTH_H

// ---- sons ----------------------------------------------------------------------------------------
// Par défaut : sons du Pofuilly Slime DC aux mêmes places (banque 3 de la zone). Avec SE_BASE défini (une ligne
// de build), les quatre sons GC de la ligne « @se214 » de deldepth.cpp, ajoutés à la banque à SE_BASE + 0..3.
#ifdef SE_BASE
#define SE_TURN (SE_BASE + 0)                       // GC 0x4003A820 : transformation (états 4 et 5)
#define SE_SWIM (SE_BASE + 1)                       // GC 0x4003A822 : retour à la nage
#define SE_FLINCH (SE_BASE + 2)                     // GC 0x4003A321 : recul
#define SE_DEATH (SE_BASE + 2)                      // GC 0x4003A321 : fin de la motion de mort
#define SE_MINE (SE_BASE + 3)                       // GC 0x4003A81D : lancement de la mine
#else
#define SE_TURN 0x3001D                             // Slime DC : emerge, submerge
#define SE_SWIM 0                                   // Slime DC : aucun son à cette place
#define SE_FLINCH 0x3001A                           // Slime DC : flinch
#define SE_DEATH 0x3001B                            // Slime DC : dying
#define SE_MINE 0x30018                             // Slime DC : coup de queue
#endif

extern "C" {

struct DdSphere {                   // sphère de collision DC (0x2C)
    Vec3f local;                    // +0x00
    float r0, r1;                   // +0x0C
    long shape;                     // +0x14
    unsigned long flags;            // +0x18
    Vec3f world;                    // +0x1C
    float r2;                       // +0x28
};
struct DdMotionDef { unsigned long kind; long bml; float speed; unsigned long flags; };   // 0x10
struct DdStats { short atp, mst, evp, hp, dfp, ata, lck, esp; float height; };        // BattleParam (0x24)
struct DdHitOut { Vec3f pos; Vec3f normal; unsigned long mask; void *poly; };         // résultat csn (+4)
struct DdHit { long hit; DdHitOut *out; };                                             // 8C428A80
struct DdEnemyState { unsigned long flags; short f_04; short f_06; long f_08; };       // map_enemy_states (0xC)

// Champs communs de TObjEnemy (0x390), ceux qu'on lit.
#define DD_ENEMY_FIELDS \
    const char *name;               /* +0x000 */ \
    unsigned short flags;           /* +0x004 (bit 0 : à détruire) */ \
    char _pad_0006[0x18 - 0x06]; \
    void **vt;                      /* +0x018 */ \
    unsigned short task_time;       /* +0x01C */ \
    unsigned short size;            /* +0x01E */ \
    unsigned short entity_id;       /* +0x020 */ \
    char _pad_0022[0x28 - 0x22]; \
    void *texlist;                  /* +0x028 */ \
    char _pad_002C[0x30 - 0x2C]; \
    short set_index;                /* +0x030 */ \
    char _pad_0032[0x34 - 0x32]; \
    unsigned long entity_flags;     /* +0x034 */ \
    NjObject *model;                /* +0x038 */ \
    Vec3f pos;                      /* +0x03C */ \
    Vec3f prev_pos;                 /* +0x048 */ \
    Vec3f spawn_pos;                /* +0x054 */ \
    long angle_x;                   /* +0x060 */ \
    long angle_y;                   /* +0x064 */ \
    long angle_z;                   /* +0x068 */ \
    Vec3f scale;                    /* +0x06C */ \
    Vec3f effect_pos;               /* +0x078 */ \
    char _pad_0084[0x94 - 0x84]; \
    void *floor_cells[0x12];        /* +0x094 : tampon de cellules (entity_find_floor, csnVectorUnder) */ \
    DdSphere *spheres;              /* +0x0DC */ \
    long sphere_count;              /* +0x0E0 */ \
    char _pad_00E4[0xE8 - 0xE4]; \
    unsigned long motion_ctrl;      /* +0x0E8 (0x10 : motion finie) */ \
    char _pad_00EC[0xF0 - 0xEC]; \
    short motion_index;             /* +0x0F0 */ \
    char _pad_00F2[0xF8 - 0xF2]; \
    float motion_frame;             /* +0x0F8 */ \
    char _pad_00FC[0x110 - 0xFC]; \
    DdMotionDef *motion_table;      /* +0x110 */ \
    MotionEntry *motion_list;       /* +0x114 */ \
    char _pad_0118[0x170 - 0x118]; \
    Vec3f floor_normal;             /* +0x170 */ \
    char _pad_017C[0x184 - 0x17C]; \
    DdStats *stats;                 /* +0x184 */ \
    char _pad_0188[0x2BC - 0x188]; \
    unsigned long attribute_flags;  /* +0x2BC (8 : Dark) */ \
    char _pad_02C0[0x308 - 0x2C0]; \
    short player_type;              /* +0x308 (1 : joueur de cette console) */ \
    char _pad_030A[0x318 - 0x30A]; \
    Vec3f velocity;                 /* +0x318 */ \
    Vec3f center;                   /* +0x324 */ \
    short current_hp;               /* +0x330 */ \
    char _pad_0332[0x334 - 0x332]; \
    void *target;                   /* +0x334 */ \
    char _pad_0338[0x35A - 0x338]; \
    short prev_hp;                  /* +0x35A */ \
    char _pad_035C[0x36C - 0x35C]; \
    void *variant_params;           /* +0x36C */ \
    float entry_param1, entry_param2, entry_param3, entry_param4, entry_param5;   /* +0x370 */ \
    long entry_param6;              /* +0x384 */ \
    long entry_param7;              /* +0x388 */ \
    long drop_rt_index;             /* +0x38C */

struct DdObj { DD_ENEMY_FIELDS };   // joueur ou ennemi vu de l'extérieur

struct Dd;
struct DdAnim {                     // animateur (GC 0x2C, DC slime_anim 0x34) : corps < 6, disque 6..9, double >= 10
    Dd *obj;                        // +0x00
    long anim;                      // +0x04
    NjObject *object1;              // +0x08 : disque
    void *texlist1;                 // +0x0C
    NjMotion *motion1;              // +0x10
    NjObject *object2;              // +0x14 : corps (double)
    void *texlist2;                 // +0x18
    NjMotion *motion2;              // +0x1C
    float speed;                    // +0x20
    float duration;                 // +0x24
    float frame;                    // +0x28
};                                  // 0x2C

struct Dd {                         // TObjEnemy (0x390) + champs GC (GC +0x374 -> DC +0x390)
    DD_ENEMY_FIELDS
    long state;                     // +0x390 (GC 0x374)
    long step;                      // +0x394 (GC 0x378 : sous-étape de la mort)
    DdAnim *anim;                   // +0x398 (GC 0x37C)
    DdSphere *sphere;               // +0x39C (GC 0x380)
    long timer;                     // +0x3A0 (GC 0x384)
    long action_timer;              // +0x3A4 (GC 0x388)
    float progress;                 // +0x3A8 (GC 0x38C : émersion, ou distance de nage)
    float mine_speed;               // +0x3AC (GC 0x390 : p1 + 0,6)
    long phase;                     // +0x3B0 (GC 0x394 : onde de nage, budget de rotation)
    float alpha;                    // +0x3B4 (GC 0x398)
    float y_offset;                 // +0x3B8 (GC 0x39C)
    Vec3f body_scale;               // +0x3BC (GC 0x3A0)
    float swim_speed;               // +0x3C8 (GC 0x3AC)
    Vec3f swim_dir;                 // +0x3CC (GC 0x3B0)
    long turn_speed;                // +0x3D8 (GC 0x3BC)
    long failed_search;             // +0x3DC (GC 0x3C0)
    long target_id;                 // +0x3E0 (GC 0x3C4)
    unsigned long floor_attr;       // +0x3E4 (GC 0x3E0)
    Vec3f floor_point;              // +0x3E8 (GC 0x3E4)
    long targetable;                // +0x3F4 (GC 0x3F0)
};                                  // 0x3F8

struct DdMine {                     // TObjEneDelDepthBomb ; base DC TObjEnemy comme la bombe d'eau du Slime
    DD_ENEMY_FIELDS
    Vec3f vel;                      // +0x390 (GC 0x334)
    float floor_y;                  // +0x39C (GC 0x340)
    float travel;                   // +0x3A0 (GC 0x344)
    Dd *owner;                      // +0x3A4 (GC 0x348)
    long age;                       // +0x3A8 (GC 0x34C)
    long level;                     // +0x3AC (GC 0x350)
    float speed;                    // +0x3B0 (GC 0x354)
};                                  // 0x3B4

// accès pour l'essai (selftest_deldepth.cpp) : entrée dans un état, demande d'animation
void ext214_deldepth_enter(void *e, long state);
void ext214_deldepth_anim(DdAnim *a, long anim);

}

#endif
