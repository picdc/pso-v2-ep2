// Phase 174, lot A (docs/dc/288-gol-dragon.md) : structures DC du Gol Dragon (goldragon.cpp), de ses objets
// (goldragon_fx.cpp) et de l'essai. À inclure après enemy174.h.
// Déplacements DC : TObjEneDD_ST, TObjEneDD_Damage (decomp/tests/mwshc/units).
#ifndef GOLDRAGON_H
#define GOLDRAGON_H

extern "C" {

struct GdSphere {                   // sphère de collision DC (0x2C)
    Vec3f local;                    // +0x00
    float r0, r1;                   // +0x0C
    long shape;                     // +0x14
    unsigned long flags;            // +0x18
    Vec3f world;                    // +0x1C
    float r2;                       // +0x28
};
struct GdMotionDef { short mode, next; long bml; float speed; unsigned long flags; };
struct GdState { unsigned long flags; long f_04, f_08; };   // map_enemy_states
struct GdFade { float argb[4]; float speed; void **vt; long shown; };   // TMaterialFadeAlpha : argb[0] de -1 (caché) à 0
struct GdAccel { char f[0x24]; };   // AccelProfile

struct GdObj {                      // TObject : champs communs
    const char *name;               // +0x000
    unsigned short flags;           // +0x004 (bit 0 : à détruire ; 0x10 : pas de rendu)
    char _pad_0006[0x08 - 0x06];
    GdObj *prev;                    // +0x008 : le premier enfant pointe sur le dernier (8C0330E4)
    GdObj *next;                    // +0x00C
    GdObj *parent;                  // +0x010
    GdObj *child;                   // +0x014
    void **vt;                      // +0x018
    unsigned short task_time;       // +0x01C
    unsigned short size;            // +0x01E
};                                  // 0x20

// partie commune aux TObjEneDD du DC (joueurs compris jusqu'à +0x334)
struct GdEnemy {
    GdObj o;
    unsigned short entity_id;       // +0x020
    char _pad_0022[0x28 - 0x22];
    NjTexList *texlist;             // +0x028
    short room;                     // +0x02C
    char _pad_002E[0x30 - 0x2E];
    short set_index;                // +0x030 : indice dans map_enemy_states
    short f_0032;
    unsigned long entity_flags;     // +0x034
    NjObject *model;                // +0x038
    Vec3f pos;                      // +0x03C
    Vec3f prev_pos;                 // +0x048
    char _pad_0054[0x60 - 0x54];
    long angle_x, angle_y, angle_z; // +0x060
    Vec3f scale;                    // +0x06C
    Vec3f effect_pos;               // +0x078
    char _pad_0084[0xDC - 0x84];
    GdSphere *spheres;              // +0x0DC
    long sphere_count;              // +0x0E0
    char _pad_00E4[0xE8 - 0xE4];
    unsigned long motion_ctrl;      // +0x0E8 (4 en fondu, 0x10 motion finie)
    unsigned long motion_flags;     // +0x0EC
    short motion_index;             // +0x0F0
    short loaded_motion;            // +0x0F2
    char _pad_00F4[0xF8 - 0xF4];
    float motion_frame;             // +0x0F8
    float motion_frames;            // +0x0FC
    float motion_speed;             // +0x100
    char _pad_0104[0x110 - 0x104];
    GdMotionDef *motion_table;      // +0x110
    MotionEntry *motion_list;       // +0x114
    char _pad_0118[0x184 - 0x118];
    float *stats;                   // +0x184
    char _pad_0188[0x198 - 0x188];
    short max_hp;                   // +0x198
    char _pad_019A[0x30A - 0x19A];
    short phase;                    // +0x30A
    char _pad_030C[0x318 - 0x30C];
    Vec3f push;                     // +0x318 : poussée reçue
    Vec3f center;                   // +0x324
    short current_hp;               // +0x330
    char _pad_0332[0x36C - 0x332];
    void *variant_params;           // +0x36C
    float entry_param1;             // +0x370
    char _pad_0374[0x398 - 0x374];
    float wall_margin;              // +0x398
    char _pad_039C[0x3A8 - 0x39C];
};                                  // 0x3A8 : TObjEneDD

#define GD_NODES 34
#define GD_SPHERES 7
#define GD_COPIES 5                 // identifiants gardés après celui du boss
enum { CAM_GROUND = 0, CAM_AIR = 1, CAM_UNDER = 2 };
struct GdElement { long type; short ptcl[8]; short bullet[3]; };   // -1 : pas de particule

struct Gol {                        // TObjEneDD_ST, puis champs propres
    GdEnemy e;
    unsigned short target_id;       // +0x3A8
    short f_03AA;
    GdEnemy *target_entity;         // +0x3AC
    Vec3f target_point;             // +0x3B0
    Vec3f target_dir;               // +0x3BC
    float target_distance;          // +0x3C8
    long retarget_counter;          // +0x3CC
    long retarget_period;           // +0x3D0
    char _pad_03D4[0x3DC - 0x3D4];
    unsigned long boss_flags;       // +0x3DC
    long where;                     // CAM_* : au sol, en l'air, sous terre
    const GdElement *element;       // tiré à chaque action
    GdObj child_root;               // souffle et boules
    Vec3f mouth, mouth_dir, breath_fx;                  // nœud 60
    Vec3f nodes[GD_NODES];          // voir gd_nodes, après le rendu
    Vec3f drawn_at;                 // position pour laquelle nodes est juste
    Vec3f se_pos;
    Vec3f action, received;         // x et z seulement : ce que le GC envoie en 6xA8
    GdAccel fly_move, fly_turn;
    float turn_rate, turn_a1, turn_a2, turn_v2, turn_off, turn_frame;       // virage lissé
    long turn_from, turn_sign;
    long stage;                     // rang dans le script ; 50 et plus : seconde moitié
    short hp_floor, f_hp;
    struct GdTail *tail;
    void *hit_list;                 // IntList
    long sector_fill;
    float sector_radius[12];
    GdFade fade;
    struct GdDemo *demo;
    long barrage;                   // 1 : caméra reculée
    // variables de phase
    long step, count, count_b, shots, landed;
    long aim_angle, roll;
    float speed, speed_b, speed_c;
    Vec3f vel;
    void *emitter[3];
    unsigned long rnd;              // phase 365 : hasard commun aux consoles, reçu avec chaque action
};

#define GF_ABOVE 1                  // hors du sol
#define GF_DEFEATED 8               // déjà vaincu à la création
#define GF_NO_HALF 0x10             // palier de PV pas regardé
#define GF_NO_DEATH 0x20            // mort pas regardée
#define GF_COPY 0x40
#define GF_FADING 0x100             // la phase règle le fondu

struct GdBreath { GdObj o; Vec3f at, vel; long type; unsigned short owner; void *hit_list; };
struct GdBullet {
    GdObj o;
    Vec3f at, dir;
    long count, state;
    float done, length;
    const GdElement *element;
    unsigned short owner;
    void *ptcl[2];
};
struct GdDemo { GdObj o; Gol *boss; };
struct GdTail {
    GdObj o;                        // TObjEneDD_Damage (0xE8)
    char _pad_0020[0x3C - 0x20];
    Vec3f pos;                      // +0x3C
    char _pad_0048[0x64 - 0x48];
    long angle_y;                   // +0x64
    char _pad_0068[0xDC - 0x68];
    GdSphere *spheres;              // +0xDC
    long sphere_count;              // +0xE0
    void *owner;                    // +0xE4
    Gol *boss;                      // +0xE8
    void *hit_list;
    long sweep;                     // sens du balayage
    Vec3f vel;
};
#define GD_TAIL_SPHERES 17

// sons, dans l'ordre de la ligne « @se174 » de goldragon.cpp
enum { SE_STEP = EXT174_SE, SE_FLAP, SE_TAKEOFF, SE_TAIL, SE_SHOT, SE_IMPACT, SE_BREATH, SE_GROWL, SE_FALL, SE_LAND,
       SE_BURST, SE_DIVE, SE_APPEAR, SE_APPEAR_AIR, SE_COPY };

// ---- goldragon.cpp
extern Bp174 gd_bp;

// ---- goldragon_fx.cpp
extern const GdElement gd_elements[3];                     // feu, glace, foudre
void gd_fx_load(void);
void *gd_new(unsigned long size, void *parent, void **vt, const char *name);
void gd_free(void *o, short del);
float gd_rand(void);                                       // 0..1
void *gd_list_new(void);                                   // IntList de 4
void gd_list_delete(void **list);
void *gd_particle(Vec3f *p, const long *ang, long id, long mode);   // mode 1 une fois, 0 émetteur ; id -1 : rien
void gd_drop(void *pp);                                    // fin demandée d'un objet possédé (void **)
void gd_breath_create(Gol *b);
void gd_bullet_create(Gol *b, Vec3f *to);
GdTail *gd_tail_create(Gol *b);
void gd_tail_delete(GdTail *t);
void gd_tail_sweep(GdTail *t, long sense);
void gd_tail_run(GdTail *t);
GdDemo *gd_demo_create(Gol *b);

}

#endif
