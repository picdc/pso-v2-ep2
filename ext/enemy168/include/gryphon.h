// Phase 168, lot A (docs/dc/280-gal-gryphon.md) : structures DC de Gal Gryphon (gryphon.cpp), de ses objets
// (gryphon_fx.cpp) et de l'essai. À inclure après enemy168.h.
// Déplacements DC : TObjEneDD_ST (decomp/tests/mwshc/units/TObjEneDD_ST_8C05C01C.cpp), TObjColli, TTecZondeEff.
#ifndef GRYPHON_H
#define GRYPHON_H

extern "C" {

struct GrySphere {                  // sphère de collision DC (0x2C)
    Vec3f local;                    // +0x00
    float r0, r1;                   // +0x0C
    long shape;                     // +0x14
    unsigned long flags;            // +0x18
    Vec3f world;                    // +0x1C
    float r2;                       // +0x28
};
struct GryMotionDef { short mode, next; long bml; float speed; unsigned long flags; };
struct GryPoly { Vec3f point; Vec3f normal; };
struct GryFloor { unsigned long attr; GryPoly *poly; };     // résultat de csnVecterUnder
struct GryFade { char _pad_0000[0x14]; void **vt; float level; };   // TMaterialFadeAlpha (0x1C, vptr +0x14)
struct GryPoint { Vec3f p; float w; };                      // point de courbe (16 octets)
struct GryState { unsigned long flags; long f_04, f_08; };  // map_enemy_states

struct GryMove {                    // trois entrées de mouvement de BattleParam (0x30 chacune)
    float cam_ground_at[2];         // [0] +0x00 : caméra du joueur, boss au sol ou en rase-mottes
    float cam_ground_eye[2];        //     +0x08
    float cam_fly_at[2];            //     +0x10 : boss en vol
    long i0[6];
    float cam_fly_eye[2];           // [1] +0x00
    float cam_high_at[2];           //     +0x08 : boss très haut
    float cam_high_eye[2];          //     +0x10
    long i1[6];
};
struct GryPower {                   // [2]
    float snarl, shockwave, tornado, lightning;   // +0x00 : puissances
    float landing_radius;           // +0x10
    float f_0014;
    long size_rump, size_feet, size_body, size_wings;   // +0x18 : sphères 5, 1..4, 0, 6..9
    long level;                     // +0x28 : niveau des scripts (0..6)
    long i_002C;
};

struct GryObj {                     // TObject : champs communs aux objets du lot et aux joueurs
    const char *name;               // +0x000
    unsigned short flags;           // +0x004 (bit 0 : à détruire ; 0x10 : pas de rendu)
    char _pad_0006[0x10 - 0x06];
    GryObj *parent;                 // +0x010
    char _pad_0014[0x18 - 0x14];
    void **vt;                      // +0x018
    unsigned short task_time;       // +0x01C
    unsigned short size;            // +0x01E
};                                  // 0x20
struct GryPlayer {
    GryObj o;
    char _pad_0020[0x3C - 0x20];
    Vec3f pos;                      // +0x03C
};
struct GryRng { char s[0xE8]; };    // PSOV2Encryption

struct GryAction { short phase, frames; union { long i; float f; } p[4]; };   // 0x14

struct Gry {
    GryObj o;
    unsigned short entity_id;       // +0x020
    char _pad_0022[0x28 - 0x22];
    NjTexList *texlist;             // +0x028
    short room;                     // +0x02C
    char _pad_002E[0x30 - 0x2E];
    long set_index;                 // +0x030 : indice dans map_enemy_states
    unsigned long entity_flags;     // +0x034
    NjObject *model;                // +0x038
    Vec3f pos;                      // +0x03C
    Vec3f prev_pos;                 // +0x048
    char _pad_0054[0x60 - 0x54];
    long angle_x, angle_y, angle_z; // +0x060
    char _pad_006C[0x78 - 0x6C];
    Vec3f effect_pos;               // +0x078
    char _pad_0084[0xDC - 0x84];
    GrySphere *spheres;             // +0x0DC
    long sphere_count;              // +0x0E0
    char _pad_00E4[0xE8 - 0xE4];
    unsigned long motion_ctrl;      // +0x0E8 (1 sans fondu, 4 en fondu, 0x10 motion finie)
    unsigned long motion_flags;     // +0x0EC
    short motion_index;             // +0x0F0
    short loaded_motion;            // +0x0F2
    char _pad_00F4[0xF8 - 0xF4];
    float motion_frame;             // +0x0F8
    float motion_frames;            // +0x0FC
    float motion_speed;             // +0x100 (0 : motion d'arrêt finie)
    char _pad_0104[0x110 - 0x104];
    GryMotionDef *motion_table;     // +0x110
    MotionEntry *motion_list;       // +0x114
    char _pad_0118[0x170 - 0x118];
    Vec3f floor_normal;             // +0x170
    char _pad_017C[0x184 - 0x17C];
    char *stats;                    // +0x184 (hauteur en +0x10)
    char _pad_0188[0x198 - 0x188];
    short max_hp;                   // +0x198
    char _pad_019A[0x30A - 0x19A];
    short phase;                    // +0x30A
    char _pad_030C[0x324 - 0x30C];
    Vec3f center;                   // +0x324
    short current_hp;               // +0x330
    char _pad_0332[0x36C - 0x332];
    void *variant_params;           // +0x36C
    float entry_param1, entry_param2;   // +0x370
    char _pad_0378[0x398 - 0x378];
    float wall_margin;              // +0x398
    long wall_frames;               // +0x39C
    long no_floor_frames;           // +0x3A0
    long probe_on;                  // +0x3A4
    unsigned short target_id;       // +0x3A8
    short f_03AA;
    void *target_entity;            // +0x3AC
    Vec3f target_pos;               // +0x3B0
    Vec3f target_dir;               // +0x3BC
    float target_distance;          // +0x3C8
    char _pad_03CC[0x3DC - 0x3CC];
    // ---- propre à Gal Gryphon (GC +0x3C0..+0x77C, resserré)
    Vec3f points[15];               // +0x3DC : nœuds du squelette (voir gry_nodes)
    Vec3f velocity;                 // +0x490
    long spin;                      // +0x49C : vitesse d'angle Y
    long aim_count;                 // +0x4A0 : cible revue toutes les 32 images
    GryAction actions[2];           // +0x4A4 : action du script, puis { 0x21 }
    GryAction *action;              // +0x4CC
    unsigned long boss_flags;       // +0x4D0
    GryObj child_root;              // +0x4D4
    long altitude;                  // +0x4F4 : 0 sol, 1 vol, 2 rase-mottes, 3 très haut
    Vec3f sphere_points[10];        // +0x4F8
    Vec3f se_pos;                   // +0x570
    void *hit_list;                 // +0x57C : IntList
    struct GryColli *colli;         // +0x580
    GryFade camera_fade;            // +0x584 (GC : quatre, un par vue d'écran partagé)
    GryRng rng;                     // +0x5A0
    const ScriptEntry *script;      // +0x688
    long step, timer, count, demo_active;   // +0x68C
    long wanted_angle;              // +0x69C
    float fall;                     // +0x6A0
    void *mouth_ptcl[3];            // +0x6A4 : émetteurs de la bouche et des serres
    void *wing_ptcl[16];            // +0x6B0
    struct GryLightning *horns[2];  // +0x6F0
    unsigned long rnd;              // +0x6F8 : tirages de l'action, en ligne les mêmes partout
    unsigned short net_target;      // +0x6FC : cible choisie par le chef
    short f_06FE;
};                                  // 0x700

#define GF_DEFEATED 1               // déjà vaincu à la création
#define GF_ACTION 2                 // action reçue
#define GF_BUSY 4                   // pas de mort en cours de phase
#define GF_DYING 8                  // script de mort lancé
#define GF_WALL 0x10                // déplacement arrêté par les murs, posé au sol
#define GF_NO_DAMP 0x20             // la phase amortit elle-même la vitesse
#define GF_DEAD 0x40
#define GF_NO_SPHERES 0x80
#define GF_CLAWS 0x100              // rase-mottes serres en avant
#define GF_SCRIPT 0x200             // bascule du choix de script

struct GryColliC {                  // TObjColli (0xE4) + décalage
    GryObj o;
    unsigned short entity_id;       // +0x20
    char _pad_0022[0x3C - 0x22];
    Vec3f pos;                      // +0x3C
    char _pad_0048[0x64 - 0x48];
    long angle_y;                   // +0x64
    char _pad_0068[0xDC - 0x68];
    GrySphere *spheres;             // +0xDC
    long sphere_count;              // +0xE0
    Vec3f offset;                   // +0xE4
};                                  // 0xF0
struct GryColli { GryObj o; GryColliC *c; };
struct GryDemo { GryObj o; float speed; long f_24; long *watch; };
struct DemoCam168 { char kind, flag; short f_02; float f_04, f_08; };

struct GryShock {                   // boule de la bouche
    GryObj o;
    long step, count, frames;       // +0x20
    unsigned short target_id;       // +0x2C
    short f_2E;
    Vec3f at;                       // +0x30
    Gry *boss;                      // +0x3C
    void *ptcl;                     // +0x40
    GryPoint curve[3];              // +0x44
};
struct GrySnarl {                   // onde de choc du rugissement
    GryObj o;
    long step, count;               // +0x20
    Vec3f at;                       // +0x28
    Gry *boss;
    void *ptcl[32];
};
struct GryTornado {
    GryObj o;
    long step, count;               // +0x20
    unsigned short target_id;       // +0x28
    short f_2A;
    Vec3f at, vel;                  // +0x2C
    Gry *boss;
    void *ptcl[2];
};
struct GryLightning {               // TBoss5GryphonLightning et ses deux dérivés (cornes, ailes)
    GryObj o;
    Vec3f start, end;               // +0x20
    void *ptcl[4];                  // +0x38
    float width, t0, t1;            // +0x48
    long n, count;                  // +0x54
    Vec3f dir;                      // +0x5C (cornes) : pas de la pointe
    long grow, life;                // +0x68 (ailes)
    GryPoint curve[4];              // +0x70
};
struct GryBolt {                    // TTecZondeEff (0x298) + compteur
    GryObj o;
    Vec3f start, dir;               // +0x20
    float length;                   // +0x38
    long point_count;               // +0x3C
    Vec3f base[13], cur[13], dirs[13];   // +0x40, +0xDC, +0x178
    float dist[13], offset[13];     // +0x214, +0x248
    float width;                    // +0x27C
    long frame_count;               // +0x280
    unsigned long fade_color;       // +0x284
    long texture_index;             // +0x288
    unsigned long fade_step;        // +0x28C
    long fade_delay, f_0294;        // +0x290
    long frames;                    // +0x298
};                                  // 0x29C

// ---- gryphon_fx.cpp
void gry_fx_load(void);
void *gry_particle(Vec3f *p, const long *ang, long id, long mode);   // mode 1 une fois, 0 émetteur
void gry_drop(void **o);                                   // fin demandée d'un objet possédé
void gry_bezier(float t, const GryPoint *p, long n, Vec3f *out);
void gry_bolt(const GryPoint *curve, long n, float t0, float t1, float width);
GryLightning *gry_horn_create(Gry *e, Vec3f *at, long angle);
GryLightning *gry_wing_create(Gry *e, Vec3f *from, Vec3f *mid, Vec3f *to, long grow, long hold);
void gry_shock_create(Gry *e, Vec3f *mouth, Vec3f *dir, Vec3f *target, unsigned short target_id);
void gry_snarl_create(Gry *e, Vec3f *at);
GryColli *gry_colli_create(void *parent);
void gry_colli_place(GryColli *c, Vec3f *pos, long angle);
void gry_colli_off(GryColli *c);
void gry_demo_create(long *watch);
void gry_lightning_hit(Gry *e, Vec3f *at, float radius);
GryPower *gry_power(void);                                 // gryphon.cpp
GryFloor *gry_floor(Vec3f *p);                             // sol sous p, seulement s'il est à 6 ou moins
float gry_rand(void);                                      // 0..1
GryPlayer *gry_player(long id);                            // nul s'il n'est pas dans l'arène

}

#endif
