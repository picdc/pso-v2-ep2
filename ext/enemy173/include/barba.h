// Phase 173, lot A (docs/dc/286-barba-ray.md) : structures DC de Barba Ray (barba.cpp), de ses objets (barba_fx.cpp),
// des écrevisses (crawfish.cpp) et de l'essai. À inclure après enemy173.h.
// Déplacements DC : TObjEneDD_ST, TObjEnemy, TObjEneDD_Damage (decomp/tests/mwshc/units).
#ifndef BARBA_H
#define BARBA_H

extern "C" {

struct BrSphere {                   // sphère de collision DC (0x2C)
    Vec3f local;                    // +0x00
    float r0, r1;                   // +0x0C
    long shape;                     // +0x14
    unsigned long flags;            // +0x18
    Vec3f world;                    // +0x1C
    float r2;                       // +0x28
};
#define SPH_ON 1
#define EF_HIDDEN 0x40000           // entity_flags : posé par make_untargetable (slot 101)
#define SPH_IGNORED 0x4000000       // sautée par find_hit_sphere
struct BrMotionDef { short mode, next; long bml; float speed; unsigned long flags; };
struct BrState { unsigned long flags; long f_04, f_08; };   // map_enemy_states

struct BrObj {                      // TObject : champs communs
    const char *name;               // +0x000
    unsigned short flags;           // +0x004 (bit 0 : à détruire ; 0x10 : pas de rendu)
    char _pad_0006[0x08 - 0x06];
    BrObj *prev;                    // +0x008 : le premier enfant pointe sur le dernier (8C0330E4)
    BrObj *next;                    // +0x00C
    BrObj *parent;                  // +0x010
    BrObj *child;                   // +0x014
    void **vt;                      // +0x018
    unsigned short task_time;       // +0x01C
    unsigned short size;            // +0x01E
};                                  // 0x20

struct BrTrapezoid { long state; float accel, decel, vmax, speed, distance, traveled, brake; };   // profil de vitesse

struct BrMoveBoss {                 // mouvement 0xF
    float laser_power, bullet_power, f_08, f_0C, f_10, f_14;
    long body, joint, shell;        // +0x18 : points du corps, d'une articulation, de la carapace
    long f_24[3];
};
struct BrMoveCraw { float speed; float f_04[5]; long wait; long f_1C[5]; };            // mouvements 8 et 9

// partie commune aux TObjEneDD et TObjEnemy du DC (joueurs compris jusqu'à +0x334)
struct BrEnemy {
    BrObj o;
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
    BrSphere *spheres;              // +0x0DC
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
    BrMotionDef *motion_table;      // +0x110
    MotionEntry *motion_list;       // +0x114
    char _pad_0118[0x130 - 0x118];
    void *cur_motion;               // +0x130
    char _pad_0134[0x198 - 0x134];
    short max_hp;                   // +0x198
    char _pad_019A[0x30A - 0x19A];
    short phase;                    // +0x30A
    char _pad_030C[0x324 - 0x30C];
    Vec3f center;                   // +0x324
    short current_hp;               // +0x330
    char _pad_0332[0x35A - 0x332];
    short prev_hp;                  // +0x35A
    char _pad_035C[0x36C - 0x35C];
    void *variant_params;           // +0x36C
    float entry_param1;             // +0x370
    char _pad_0374[0x398 - 0x374];
    float wall_margin;              // +0x398
    char _pad_039C[0x3A8 - 0x39C];
};                                  // 0x3A8 : TObjEneDD

#define BR_NODES 20
#define BR_JOINTS 10
#define BR_CRAW_IDS 36
struct Barba {                      // TObjEneDD_ST, puis champs propres
    BrEnemy e;
    unsigned short target_id;       // +0x3A8
    short f_03AA;
    BrEnemy *target_entity;         // +0x3AC
    char _pad_03B0[0x3DC - 0x3B0];
    unsigned long boss_flags;       // +0x3DC
    long script_index;              // +0x3E0
    long param;                     // +0x3E4 : paramètre de la phase du script
    BrObj child_root;               // +0x3E8 : tentacules, pads, balles, aiguilles
    Vec3f nodes[BR_NODES];          // +0x408 : nœuds du squelette (voir br_nodes), après le rendu
    Vec3f cap[4];                   // nœud 0x33, la gueule : origine, direction, deux points
    Vec3f mouth[2];                 // nœuds 0x5F et 0x71
    Vec3f se_pos, near_b, swim_se_pos;
    long swim_se_count;
    Vec3f segments[BR_JOINTS];
    struct BrJoint *joints[BR_JOINTS];
    struct BrTentacle *tentacles[4];
    float tentacle_m[4][16], shell_m[12][16];
    long lane, lane_target;
    BrTrapezoid mx, my, mz;         // déplacement en x, en y, en z
    long sub_x, sub_y, sub_z;
    float offset_y;                 // hauteur ajoutée au dessin
    long body, shell;               // points restants
    long pad_variant;
    struct BrLight *light;
    Vec3f light_pos;
    void *hit_list;                 // IntList
    struct BrTrail *trail[2];
    struct BrLaser *laser;
    BrObj *craw_root;               // conteneur des écrevisses
    void *mouth_ptcl, *wake, *splash[6];
    long splash_segment;
    long laser_count;
    // variables de phase
    long step, count, count_b, frames, hold, delay, dive_angle;
    float side, x0, y0, z0, vx, vy, vz, dvy, dvz, spin, sink, drift;
    float sx, sy, sz;               // sens des trois déplacements
    Vec3f aim, laser_end;
    unsigned char players[4];
    unsigned long rnd;              // hasard commun aux consoles : graine reçue avec chaque action
    long resend, joint_sent;        // images depuis le dernier envoi ; articulation du prochain
};

#define BF_NO_DEATH 4               // pas de mort en cours de phase
#define BF_SHELL_BROKEN 8
#define BF_LIGHT 0x10
#define BF_SHELL_HIDDEN 0x40        // coque remplacée par des nœuds vides
#define BF_SHELL_PARTS 0x80         // morceaux de coque à créer
#define BF_SWIM 0x100
#define BF_SPIN_SE 0x200            // bruit du tunnel qui tourne
#define BF_UNDER 0x400              // sous l'eau
#define BF_HURT 0x800               // touché depuis la dernière nage
#define BF_DEFEATED 0x8000          // déjà vaincu à la création

struct BrJoint { BrEnemy e; Barba *boss; long index, broken, durability; };
struct BrTentacle {
    BrObj o;
    Barba *boss;
    float *parent_m;
    long index, state, wanted, strike_step, shrink;
    float size;                     // 0..1 : rentrée ou sortie
    Vec3f node_pos[14];
    long node_ang[14];
    float frame, speed;
    long angle_y, angle_x, swing_speed, swing;
    Vec3f strike_at;
    float length, blend;
    Vec3f base;
    long count;
    float rest;
    long delay;
};
struct BrNeedle { BrObj o; Barba *boss; Vec3f at; long angle, state, count; float frame; long motion; void *ptcl; unsigned char hit[4]; };
struct BrLight { BrObj o; Vec3f *follow; long phase, request; float color[4], range[2]; void *light; };
struct BrLaser { BrObj o; long state; Vec3f origin, dir, vec; float length; void *ptcl[2]; };
struct BrTrail { BrObj o; long state, delay, kind, write, read; void *ptcl; Vec3f at[20]; };
struct BrWave { BrObj o; Barba *boss; Vec3f at; float radius; };
struct BrPad { BrObj o; Barba *boss; Vec3f *origin; Vec3f dir; long pattern, left, timer; };
struct BrBullet {
    BrObj o;                        // TObjEneDD_Damage (0xE8)
    char _pad_0020[0x3C - 0x20];
    Vec3f pos;                      // +0x3C
    char _pad_0048[0xDC - 0x48];
    BrSphere *spheres;              // +0xDC
    long sphere_count;
    void *owner;                    // +0xE4
    float speed;
    Vec3f dir, at, normal;
    long frames, on_floor;
    float fall;
    void *ptcl[2];
};
struct BrPart { Vec3f pos, vel; long ang_a, spin, ang_b; float fade; long state; };
struct BrParts { BrObj o; long timer, n; NjObject *first; Vec3f origin; float m[16]; long shell; BrPart part[28]; };

// sons, dans l'ordre de la ligne « @se173 » de barba.cpp
enum { SE_SPARK = EXT173_SE, SE_SHELL, SE_STRIKE, SE_SWIM, SE_SWIM_UNDER, SE_WATER1, SE_WATER2, SE_SURFACE, SE_SINK,
       SE_INTRO, SE_PAD, SE_CHARGE, SE_LASER, SE_RAM, SE_TUNNEL, SE_DEATH, SE_CRAW_DIVE, SE_CRAW_HURT, SE_CRAW_OUT0,
       SE_CRAW_OUT1, SE_CRAW_WALK };

// ---- barba.cpp
extern Bp173 br_bp;
extern BinModel *br_model;
BrMoveBoss *br_move(void);
void br_strike_tentacle(Barba *b, Vec3f *at);              // coup de tentacule au point donné
void br_joint_hurt(Barba *b, long damage);                 // articulation brisée touchée : la moitié au corps

// ---- barba_fx.cpp
void br_fx_load(void);                                     // après le chargement du modèle
void br_fx_release(void);
void *br_new(unsigned long size, void *parent, void **vt, const char *name);
void br_free(void *o, short del);
void br_joint_break(BrJoint *j);                           // elle perd ses plaques, sans morceaux ni bruit
BrEnemy *br_player(long id);                               // joueur présent à cet étage
float br_rand(void);                                       // 0..1
void *br_particle(Vec3f *p, const long *ang, long id, long mode, long limit, long own);   // mode 1 une fois, 0 émetteur
void br_drop(void *pp);                                    // fin demandée d'un objet possédé (void **)
void br_detach(void *ctrl);                                // gouttes d'un émetteur rendues libres, poussées vers z -
void br_splash(Vec3f *p);
void br_spark(Vec3f *p, float up, float back);
BrTentacle *br_tentacle_create(Barba *b, float *m, long i);
void br_tentacle_request(BrTentacle *t, long state);
void br_tentacle_strike(BrTentacle *t, Vec3f *p, long delay);
void br_tentacle_dying(BrTentacle *t);
void br_needle_create(Barba *b, Vec3f *p);
BrLight *br_light_create(Barba *b, Vec3f *follow);
BrLaser *br_laser_create(Barba *b, Vec3f *origin, Vec3f *aim);
void br_laser_origin(BrLaser *l, Vec3f *cap);
void br_laser_hush(BrLaser *l);
void br_laser_fire(BrLaser *l);
void br_laser_ray(BrLaser *l, Vec3f *from, Vec3f *to);
BrTrail *br_trail_create(Barba *b, long delay, long kind);
void br_trail_push(BrTrail *t, Vec3f *p);
void br_wave_create(Barba *b, Vec3f *p);
void br_pad_create(Barba *b, Vec3f *origin, Vec3f *dir, long pattern);
void br_shell_parts(Barba *b);
void br_joint_parts(Barba *b, Vec3f *p, long group);
BrJoint *br_joint_create(Barba *b, long i);

// ---- crawfish.cpp
void br_craw_load(void);
void br_craw_release(void);
long br_craw_ready(void);
void br_craw_spawn(Barba *b, long side, long place);

}

#endif
