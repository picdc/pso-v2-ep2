// Phase 173, lot A (docs/dc/286-barba-ray.md) : objets de Barba Ray : particules et éclaboussures, tentacules
// (Tentacle), pointes sorties du radeau (TentacleNeedle), lumière et rayon (LaserLight, LaserPtcl, traînées),
// onde de la charge, lanceurs et balles (PhotonPad, PhotonBullet), morceaux de coque et de carapace, articulations
// (Joint). Écrits d'après la source DC de De Rol Le (decomp/tests/mwshc/units/TBoss2*.cpp) et, pour ce qui
// est neuf, d'après le comportement de la version GC (802EB840.., 802EDB00..802F0D00, 80359CD4..8035A304).
// Omis : le bris à modèle de la pointe (ikada_h_hahen) : TParticleCtrl n'a pas de particule à modèle sur DC.
// @flags -O4
#include "include/enemy173.h"
#include "include/barba.h"

extern "C" {

struct THeap;
struct LightParams { Vec3f dir, vec; float specular, diffuse, ambient; };
struct ProbeFlags { float push; unsigned long flags; };
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_07;                                       // 8C45C9A0
extern unsigned long *particle_entries;                   // 8C47FC00 (0x98 octets par entrée)
extern float game_camera[16];                             // 8C47F984 (direction de vue en [3])
extern LightParams light_params_8C428D80;                 // 8C428D80
extern void *light_cnk_simple;                            // 8C428DCC
extern unsigned long _nj_control_3d_flag_;                // 8C58C910
extern void *TObject_vtable[];                            // 8C26CAA4 (2 + 5 mots)
extern void *TObjEneDD_vtable[];                          // 8C26DCDC (2 + 109 mots)
extern void *TObjEneDD_Damage_vtable[];                   // 8C273CF4 (2 + 18 mots)
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C9A0 tl_07
// @sym 8C47FC00 particle_entries
// @sym 8C47F984 game_camera
// @sym 8C428D80 light_params_8C428D80
// @sym 8C428DCC light_cnk_simple
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C26CAA4 TObject_vtable
// @sym 8C26DCDC TObjEneDD_vtable
// @sym 8C273CF4 TObjEneDD_Damage_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);                    // 8C122AC8
// @sym 8C122AC8 THeap_heap_alloc
void THeap_heap_free(THeap *h, void *p);                              // 8C122B3C
// @sym 8C122B3C THeap_heap_free
void *TObject_ctor(void *o, void *parent);                            // 8C0330E4
// @sym 8C0330E4 TObject_ctor
void *TObject_dtor(void *o, short del);                               // 8C03311C
// @sym 8C03311C TObject_dtor
void TObject_set_parent(void *o, void *parent);                       // 8C0333FC
// @sym 8C0333FC TObject_set_parent
void *TObjEneDD_ctor(void *o, void *parent);                          // 8C059F1C
// @sym 8C059F1C TObjEneDD_ctor
void *TObjEneDD_dtor(void *o, short del);                             // 8C059F8C
// @sym 8C059F8C TObjEneDD_dtor
void *TObjEneDD_Damage_ctor(void *o, void *parent, void *owner);      // 8C0F37C4
// @sym 8C0F37C4 TObjEneDD_Damage_ctor
void *TObjEneDD_Damage_dtor(void *o, short del);                      // 8C0F3868
// @sym 8C0F3868 TObjEneDD_Damage_dtor
long attack_probe_hit_targets_simple(void *probe, const ProbeFlags *f, AttackDesc173 *d);   // 8C0F39F8
// @sym 8C0F39F8 attack_probe_hit_targets_simple
long entity_find_floor(void *e, Vec3f *p, Vec3f *normal);             // 8C052350
// @sym 8C052350 entity_find_floor
void draw_ground_shadow_at(Vec3f *p, Vec3f *n, long a, Vec3f *size);  // 8C05BD50
// @sym 8C05BD50 draw_ground_shadow_at

void TObjEnemy_init_as_child(void *e, void *parent);                  // 8C05A410
// @sym 8C05A410 TObjEnemy_init_as_child
void TObjEnemy_init_position(void *e);                                // 8C059FD0
// @sym 8C059FD0 TObjEnemy_init_position
void TObjEnemy_setup_collision_spheres(void *e, BrSphere *s, long n); // 8C05B2BC
// @sym 8C05B2BC TObjEnemy_setup_collision_spheres
void TObjEnemy_init_battle_params(void *e, void *s, void *a, void *r);// 8C05BCAC
// @sym 8C05BCAC TObjEnemy_init_battle_params
void TObjEnemy_reload_battle_params_keep_hp(void *e, void *s, void *a, void *r);// 8C05BCD8
// @sym 8C05BCD8 TObjEnemy_reload_battle_params_keep_hp
void TObjEnemy_save_prev_phase(void *e);                              // 8C05A240
// @sym 8C05A240 TObjEnemy_save_prev_phase
void TObjEnemy_clear_damage_state(void *e);                           // 8C05A480
// @sym 8C05A480 TObjEnemy_clear_damage_state
void entity_set_attribute_abeast(void *e);                            // 8C05B9D4
// @sym 8C05B9D4 entity_set_attribute_abeast
void entity_free_collision_spheres(void *e);                          // 8C052480
// @sym 8C052480 entity_free_collision_spheres
void entity_update_collision_spheres_matrix(void *e);                 // 8C05B448
// @sym 8C05B448 entity_update_collision_spheres_matrix
void TObjEneDD_enable_hit_spheres(void *e);                           // 8C05BAA0
// @sym 8C05BAA0 TObjEneDD_enable_hit_spheres
void TObjEneDD_disable_hit_spheres(void *e);                          // 8C05BAD8
// @sym 8C05BAD8 TObjEneDD_disable_hit_spheres
void LockOn_offer_object_as_target_wrap(void *e);                     // 8C05A464
// @sym 8C05A464 LockOn_offer_object_as_target_wrap
long radar_add_marker_scaled(Vec3f *p, long color, short kind, short flags, float scale);// 8C103200
// @sym 8C103200 radar_add_marker_scaled
long is_edit_mode(void);                                              // 8C03D67C
// @sym 8C03D67C is_edit_mode
BrEnemy *get_player_by_id(long id);                                   // 8C021EF8
// @sym 8C021EF8 get_player_by_id
extern long current_floor;                                // 8C45C904
// @sym 8C45C904 current_floor
long snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);         // 8C05FF54
// @sym 8C05FF54 snd_play_se_at_pos

void *TParticleCtrl_ctor4(void *c, Vec3f *p, const long *ang, const void *entry, long mode, long delay, long limit, long own, unsigned short flags);// 8C0A74D4
// @sym 8C0A74D4 TParticleCtrl_ctor4
void TParticleCtrl_suppress_emission(void *c);                        // 8C0A75E0
// @sym 8C0A75E0 TParticleCtrl_suppress_emission
void TParticleCtrl_set_position(void *c, Vec3f *p);                   // 8C0A796C
// @sym 8C0A796C TParticleCtrl_set_position

void *multi_light_alloc(void);                                        // 8C014D00
// @sym 8C014D00 multi_light_alloc
void multi_light_free(void *l);                                       // 8C014D64
// @sym 8C014D64 multi_light_free
void multi_light_set_position(void *l, Vec3f *pos);                   // 8C014EBC
// @sym 8C014EBC multi_light_set_position
void multi_light_set_range(void *l, float *range);                    // 8C014F10
// @sym 8C014F10 multi_light_set_range
void multi_light_switch_on(void *l);                                  // 8C014F1C
// @sym 8C014F1C multi_light_switch_on
void multi_light_switch_off(void *l);                                 // 8C014F28
// @sym 8C014F28 multi_light_switch_off
void multi_light_set_color(void *l, float *color);                    // 8C014F34
// @sym 8C014F34 multi_light_set_color

long rand(void);                                                      // 8C12BD28
// @sym 8C12BD28 rand
float atan2f(float y, float x);                                       // 8C130718
// @sym 8C130718 atan2f
float vec3_normalize_xz(Vec3f *v);                                    // 8C0420DC
// @sym 8C0420DC vec3_normalize_xz
float vec3_normalize_safe(Vec3f *v);                                  // 8C04209C (rend la longueur)
// @sym 8C04209C vec3_normalize_safe
void vec3_to_angles_bams(Vec3f *v, long *ax, long *az);               // 8C0C53F8
// @sym 8C0C53F8 vec3_to_angles_bams
void rotate_point_2d(float *x, float *z, long angle);                 // 8C042340
// @sym 8C042340 rotate_point_2d
float njSin(long a);                                                  // 8C38BA4C
// @sym 8C38BA4C njSin
float njSqrt(float x);                                                // 8C38C600
// @sym 8C38C600 njSqrt
void njSetConstantAttr(unsigned long a, unsigned long b);             // 8C399026
// @sym 8C399026 njSetConstantAttr
void njSetConstantMaterial(const float *argb);                        // 8C399030
// @sym 8C399030 njSetConstantMaterial
void njSetCnkBlendMode(unsigned long mode);                           // 8C3884A6
// @sym 8C3884A6 njSetCnkBlendMode
void njCnkSetSimpleLightIntensity(float d, float a);                  // 8C3B6C2C
// @sym 8C3B6C2C njCnkSetSimpleLightIntensity
void set_area_cnk_light_intensity(void *l);                           // 8C0149C8
// @sym 8C0149C8 set_area_cnk_light_intensity
void njSetTexture(void *texlist);                                     // 8C38F718
// @sym 8C38F718 njSetTexture
void njPushMatrixEx(void);                                            // 8C397DA8
// @sym 8C397DA8 njPushMatrixEx
void njPopMatrixEx(void);                                             // 8C397C50
// @sym 8C397C50 njPopMatrixEx
void njUnitMatrix(void *m);                                           // 8C388504
// @sym 8C388504 njUnitMatrix
void njMultiMatrix(void *m, void *n);                                 // 8C397654
// @sym 8C397654 njMultiMatrix
void njTranslateEx(Vec3f *v);                                         // 8C38F980
// @sym 8C38F980 njTranslateEx
void njTranslate(void *m, float x, float y, float z);                 // 8C38F8FC
// @sym 8C38F8FC njTranslate
void njRotateX(void *m, long a);                                      // 8C38AC68
// @sym 8C38AC68 njRotateX
void njRotateY(void *m, long a);                                      // 8C38AED0
// @sym 8C38AED0 njRotateY
void njRotateZ(void *m, long a);                                      // 8C38AF6C
// @sym 8C38AF6C njRotateZ
void njRotateEx(long *ang, long order);                               // 8C38ABD0
// @sym 8C38ABD0 njRotateEx
void njScale(void *m, float x, float y, float z);                     // 8C38B224
// @sym 8C38B224 njScale
void njCalcPoint(void *m, const Vec3f *v, Vec3f *out);                // 8C3CB1C0
// @sym 8C3CB1C0 njCalcPoint
void njCalcVector(void *m, const Vec3f *v, Vec3f *out);               // 8C3CB2CC
// @sym 8C3CB2CC njCalcVector
void njCnkSimpleDrawModel(void *model);                               // 8C3B7642
// @sym 8C3B7642 njCnkSimpleDrawModel
void njCnkSimpleDrawObject(NjObject *o);                              // 8C3B7656
// @sym 8C3B7656 njCnkSimpleDrawObject
void njCnkSimpleDrawMotion(NjObject *o, void *motion, float frame);   // 8C3BAD2A
// @sym 8C3BAD2A njCnkSimpleDrawMotion

static const char tentacle_name[] = "TBoss7Tentacle";
static const char needle_name[] = "TBoss7TentacleNeedle";
static const char light_name[] = "TBoss7LaserLight";
static const char laser_name[] = "TBoss7LaserPtcl";
static const char trail_name[] = "TBoss7ParticleTrail";
static const char wave_name[] = "TBoss7Wave";
static const char pad_name[] = "TBoss7PhotonPad";
static const char bullet_name[] = "TBoss7PhotonBullet";
static const char parts_name[] = "TBoss7BreakParts";
static const char joint_name[] = "TBoss7Joint";
static const char drops_name[] = "TBoss7Drops";

enum { P_WATER1 = 0x200, P_WATER2 = 0x201, P_BALL1 = 0x202, P_BALL2 = 0x203, P_CHARGE1 = 0x204, P_CHARGE2 = 0x205,
       P_BEAM1 = 0x206, P_BEAM2 = 0x207, P_FLASH = 0x20A, P_WAVE1 = 0x211, P_BURROW = 0x212, P_WAVE2 = 0x213,
       P_STUNG = 0x214, P_NEEDLE = 0x215 };
#define TWO_PI 6.283184f
#define TO_ANGLE (65536.0f / TWO_PI)
#define RAFT_X_MIN (-75.0f)
#define RAFT_X_MAX 76.0f

static void *tentacle_vt[2 + 5], *needle_vt[2 + 5], *light_vt[2 + 5], *laser_vt[2 + 5], *trail_vt[2 + 5];
static void *wave_vt[2 + 5], *pad_vt[2 + 5], *parts_vt[2 + 5], *drops_vt[2 + 5];
static void *bullet_vt[2 + 18], *joint_vt[2 + 109];
static BrObj *drops;                                // gouttes libres (GC : conteneur global ; DC : celui du boss 2)

static void nothing(void *o) {}

void *br_new(unsigned long size, void *parent, void **vt, const char *name) {
    BrObj *o = (BrObj *)THeap_heap_alloc(obj_heap, size);
    if (o) {
        TObject_ctor(o, parent);
        o->vt = vt;
        o->name = name;
        o->size = (unsigned short)size;
        for (char *c = (char *)(o + 1); c < (char *)o + size; c++)
            *c = 0;
    }
    return o;
}
void br_free(void *o, short del) {
    TObject_dtor(o, 0);
    if (del > 0)
        THeap_heap_free(obj_heap, o);
}
static void *plain_dtor(BrObj *o, short del) {      // objets sans rien à rendre ; le vptr reste celui du lot
    if (o)
        br_free(o, del);
    return o;
}

float br_rand(void) { return (float)rand() / 32768.0f; }
static long rand_angle(void) { return (long)(br_rand() * 65536.0f); }

static NjMotion *motion(long i) { return br_model->motion[i].motion; }
static float last_frame(const NjMotion *m) { return (float)(long)(m->nb_frame - 1); }
static void texture(void) { njSetTexture(br_model->entry[0].texlist); }

// ---- particules --------------------------------------------------------------------------------
// entrée GC embarquée ; sans disque GC, les gouttes de De Rol Le. Genres sous 0x200 : table DC.
void *br_particle(Vec3f *p, const long *ang, long id, long mode, long limit, long own) {
    static const long none[3] = { 0, 0, 0 };
    const unsigned long *t = particle_entries;
    if (id < EXT173_PTCL_FIRST)
        t += id * EXT173_PTCL_WORDS;
    else if (ext173_ptcl_table)
        t = ext173_ptcl_table + (id - EXT173_PTCL_FIRST) * EXT173_PTCL_WORDS;
    else
        t += 0x121 * EXT173_PTCL_WORDS;
    void *c = THeap_heap_alloc(obj_heap, 0x68);
    if (c)
        TParticleCtrl_ctor4(c, p, ang ? ang : none, t, mode, 0, limit, own, 0x40);
    return c;
}

void br_drop(void *pp) {
    BrObj **o = (BrObj **)pp;
    if (*o) {
        (*o)->flags |= 1;
        *o = 0;
    }
}

static void *drops_dtor(BrObj *o, short del) {
    if (o) {
        if (drops == o)
            drops = 0;
        br_free(o, del);
    }
    return o;
}
void br_detach(void *c) {
    BrObj *p = (BrObj *)c;
    if (p == 0)
        return;
    if (drops == 0)
        drops = (BrObj *)br_new(0x20, tl_07, drops_vt, drops_name);
    while (p->child && drops) {
        BrObj *k = p->child;
        *(float *)((char *)k + 0x48) -= 5.0f;       // vitesse en z de la goutte : le courant du tunnel
        TObject_set_parent(k, drops);
    }
}
void br_splash(Vec3f *p) {
    void *c = br_particle(p, 0, P_WATER2, 1, 0, 1);
    if (c) {
        ((Fn173)VT173(c, 1))(c);
        br_detach(c);
    }
}
void br_spark(Vec3f *p, float up, float back) {
    Vec3f v = *p;
    v.x -= game_camera[3] * back;
    v.y -= game_camera[4] * back - up;
    v.z -= game_camera[5] * back;
    br_particle(&v, 0, 0x127, 1, 0, 0);
}

// ---- tentacule ---------------------------------------------------------------------------------
// états : 0 repos, 1 lancée par la charge, 2 vise, 3 frappe, 4 attend, 5 revient
static const short tent_y[4] = { -0x800, 0x800, -0x1300, 0x1300 };
static const short tent_x[4] = { 0x1000, -0x1000, 0x1800, -0x1800 };
static NjObject tent_nodes[14];                     // chaîne de 13 nœuds et un frère du dernier
static Vec3f tent_pos[14];
static long tent_ang[14];

static void tentacle_load(void) {
    NjObject *o = br_model->entry[1].object, *n = tent_nodes;
    long i;
    for (i = 0; i < 12; i++, n++) {
        *n = *o;
        n->child = n + 1;
        o = o->child;
    }
    *n = *o;
    n->sibling = n + 1;
    n[1] = *o->sibling;
    for (i = 0; i < 14; i++) {
        tent_nodes[i].evalflags &= ~3;              // position et rotation à appliquer
        tent_pos[i] = tent_nodes[i].pos;
        tent_ang[i] = tent_nodes[i].ang[2];
    }
}

static void tentacle_rest(BrTentacle *t) {
    for (long i = 0; i < 14; i++) {
        t->node_pos[i] = tent_pos[i];
        t->node_ang[i] = tent_ang[i];
    }
}

BrTentacle *br_tentacle_create(Barba *b, float *m, long i) {
    BrTentacle *t = (BrTentacle *)br_new(sizeof(BrTentacle), &b->child_root, tentacle_vt, tentacle_name);
    if (t) {
        t->boss = b;
        t->parent_m = m;
        t->index = i;
        t->size = 1.0f;
        tentacle_rest(t);
        t->frame = last_frame(motion(17)) * br_rand();
        t->speed = 0.8f;
        t->swing_speed = 0x5EF;
        t->swing = rand_angle();
        t->delay = 120;
    }
    return t;
}
void br_tentacle_request(BrTentacle *t, long state) {
    if (t) {
        t->wanted = state;
        t->shrink = 0;
    }
}
void br_tentacle_strike(BrTentacle *t, Vec3f *p, long delay) {
    if (t) {
        t->delay = delay <= 0 || delay >= 600 ? 120 : delay;
        t->strike_at = *p;
        br_tentacle_request(t, 2);
    }
}
void br_tentacle_dying(BrTentacle *t) {
    if (t) {
        t->speed = 1.6f;
        t->swing_speed = 0xBDE;
        t->angle_x = 0;
        t->wanted = 0;
    }
}

static long toward(long v, long to, long step) {
    if (v < to)
        return v + step > to ? to : v + step;
    return v - step < to ? to : v - step;
}

// arc de la base au point visé (distance d), plié sur dix nœuds
static void tentacle_bend(BrTentacle *t, float d) {
    float h = d * 0.5f, a = 60.0f - t->base.y, k = -(a / (h * h)), seg = t->length / 9.0f;
    float px = 0.0f, py = 0.0f, y[10];
    long i, prev = 0;
    for (i = 1; i < 10; i++) {
        float x = seg * (float)i - h;
        y[i] = (k * x * x + a) * 0.5f;
    }
    t->node_pos[2].x = t->node_pos[2].y = t->node_pos[2].z = 0.0f;
    for (i = 1; i < 10; i++) {
        float cx = seg * (float)i * 0.5f, dx = cx - px, dy = y[i] - py;
        long ang = (long)(atan2f(dy, dx) * TO_ANGLE);
        px = cx;
        py = y[i];
        t->node_ang[i + 1] = ang - prev;
        prev = ang;
        t->node_pos[i + 2].x = njSqrt(dy * dy + dx * dx);
        t->node_pos[i + 2].y = t->node_pos[i + 2].z = 0.0f;
    }
    t->node_ang[11] = t->node_ang[10];
    if (t->blend < 1.0f) {
        float w = 1.0f - t->blend;
        for (i = 2; i < 12; i++) {
            t->node_pos[i].x = t->node_pos[i].x * t->blend + w * t->rest * tent_pos[i].x;
            t->node_ang[i] = (long)((float)t->node_ang[i] * t->blend + (i == 2 ? w * 16384.0f : 0.0f));
        }
    }
}

static void tentacle_strike_step(BrTentacle *t) {
    static const Vec3f zero = { 0.0f, 0.0f, 0.0f };
    Vec3f v, hit = t->strike_at;
    njPushMatrixEx();
    njUnitMatrix(0);
    njMultiMatrix(0, t->parent_m);
    njCalcPoint(0, &zero, &t->base);
    njPopMatrixEx();
    v.x = hit.x - t->base.x;
    v.y = 0.0f;
    v.z = hit.z - t->base.z;
    float d = vec3_normalize_xz(&v);
    if (d < 1.0f)                                   // écart : pas de division par zéro si la base est au-dessus
        d = 1.0f;
    t->angle_y = (long)(atan2f(v.x, v.z) * TO_ANGLE) + 0x8000;
    switch (t->strike_step) {
    case 0:
        t->rest -= 0.1f;
        if (t->rest <= 0.1f) {
            t->rest = 0.1f;
            t->count = 0;
            t->strike_step = 1;
        }
        for (long i = 2; i < 12; i++)
            t->node_pos[i].x = t->rest * tent_pos[i].x;
        t->node_ang[2] = 0x4000;
        return;
    case 1:
        t->length += 8.0f;
        if (t->length > d) {
            t->length = d;
            t->count = 0;
            t->strike_step = 2;
            br_strike_tentacle(t->boss, &hit);
            snd_play_se_at_pos(SE_STRIKE, &hit, 0, 0);
        }
        t->angle_x = toward(t->angle_x, tent_x[t->index], 0x100);
        break;
    case 2:
        if (++t->count > t->delay) {
            t->count = 0;
            t->rest = 1.0f;
            t->strike_step = 3;
        }
        return;
    default:
        t->length -= 8.0f;
        if (t->length < 20.0f) {
            t->length = 20.0f;
            t->strike_step = 2;
            br_tentacle_request(t, 4);
        }
        t->angle_x = toward(t->angle_x, 0, 0x100);
        break;
    }
    t->blend = t->length >= d * 0.4f ? 1.0f : t->length / (d * 0.4f);
    tentacle_bend(t, d);
}

static void tentacle_run_task(BrTentacle *t) {
    if (t->wanted != t->state) {
        t->state = t->wanted;
        t->angle_y = t->state == 1 || t->state == 2 ? tent_y[t->index] : 0;
        t->angle_x = t->state == 2 || t->state == 4 || t->state == 5 ? 0x4000 : 0;
        t->strike_step = 0;
        if (t->state == 3) {
            tentacle_rest(t);
            t->length = 20.0f;
            t->count = 0;
            t->blend = 0.0f;
            t->rest = 1.0f;
        }
    }
    if (t->state != 2 && t->state != 3) {
        float n = last_frame(motion(17));
        t->frame += t->speed;
        if (t->frame >= n)
            t->frame -= n;
    }
    switch (t->state) {
    case 0:
        t->swing += t->swing_speed;
        t->angle_y = (long)((njSin(t->swing) + 1.0f) * 1365.0f);
        if (!(t->index & 1))
            t->angle_y = -t->angle_y;
        break;
    case 1:
        t->angle_x = toward(t->angle_x, 0x4000, 0x280);
        break;
    case 2:
        t->angle_y = toward(t->angle_y, 0, 0x80);
        if (t->angle_y == 0)
            br_tentacle_request(t, 3);
        break;
    case 3:
        tentacle_strike_step(t);
        break;
    case 4:
        t->angle_y = toward(t->angle_y, tent_y[t->index], 0x80);
        break;
    case 5:
        t->angle_x = toward(t->angle_x, 0, 0x280);
        if (t->angle_x == 0)
            br_tentacle_request(t, 0);
        break;
    }
    if (t->shrink) {
        t->size -= 0.1f;
        if (t->size < 0.0f)
            t->size = 0.0f;
    } else {
        t->size += 0.2f;
        if (t->size > 1.0f)
            t->size = 1.0f;
    }
}

static void tentacle_render(BrTentacle *t) {
    if (br_model == 0 || t->size <= 0.0f)
        return;
    texture();
    njPushMatrixEx();
    if (t->state == 3) {
        njTranslateEx(&t->base);
        njScale(0, 2.0f, 2.0f, 2.0f);
        njRotateY(0, t->angle_y);
        njRotateZ(0, t->angle_x);
        for (long i = 0; i < 14; i++) {
            tent_nodes[i].pos = t->node_pos[i];
            tent_nodes[i].ang[2] = t->node_ang[i];
        }
        njScale(0, t->size, t->size, t->size);
        njCnkSimpleDrawObject(tent_nodes);
    } else {
        njMultiMatrix(0, t->parent_m);
        if (t->state != 0)
            njRotateX(0, t->angle_x);
        njRotateY(0, t->angle_y);
        njScale(0, t->size, t->size, t->size);
        if (t->state == 2)
            njCnkSimpleDrawObject(br_model->entry[1].object);
        else
            njCnkSimpleDrawMotion(br_model->entry[1].object, motion(17), t->frame);
    }
    njPopMatrixEx();
}

// ---- pointe ------------------------------------------------------------------------------------
// états : 0 sous le radeau, 1 sort (motion 19), 2 dehors (20), 3 rentre (18)
void br_needle_create(Barba *b, Vec3f *p) {
    BrNeedle *e = (BrNeedle *)br_new(sizeof(BrNeedle), &b->child_root, needle_vt, needle_name);
    if (e) {
        e->boss = b;
        e->at.x = p->x + br_rand() * 5.0f - 2.5f;
        e->at.y = p->y;
        e->at.z = p->z + br_rand() * 5.0f - 2.5f;
        e->angle = rand_angle();
        e->motion = 19;
        e->ptcl = br_particle(p, 0, P_BURROW, 0, 0, 0);
    }
}
static void *needle_dtor(BrNeedle *e, short del) {
    if (e) {
        br_drop(&e->ptcl);
        br_free(e, del);
    }
    return e;
}
static void needle_next(BrNeedle *e, long state, long m) {
    e->state = state;
    e->motion = m;
    e->count = 0;
    e->frame = 0.0f;
}
typedef long (*RollHit)(void *, void *, long, float);
typedef float (*TakeDamage)(void *, void *, float);
struct DamageArg { long kind; float amount; };
typedef float (*ReceiveAttack)(void *, void *, BrSphere *, DamageArg);
static void needle_hit(BrNeedle *e) {
    for (long i = 0; i < 4; i++) {
        BrEnemy *p = br_player(i);
        if (p == 0)
            continue;
        float dx = p->pos.x - e->at.x, dz = p->pos.z - e->at.z;
        if (dx * dx + dz * dz >= 100.0f)
            continue;
        if (e->count == 0 && ((RollHit)VT173(p, 29))(p, e->boss, 0, 10.0f))
            ((TakeDamage)VT173(p, 24))(p, e->boss, 1.0f);
        if (!(p->entity_flags & 0x801)) {
            DamageArg d;
            d.kind = 0xF;                           // poison
            d.amount = 100.0f;
            ((ReceiveAttack)VT173(p, 25))(p, e->boss, 0, d);
            if (!e->hit[i]) {
                e->hit[i] = 1;
                br_particle(&p->center, 0, P_STUNG, 1, 0, 0);
            }
        }
    }
}
static void needle_run_task(BrNeedle *e) {
    float n = last_frame(motion(e->motion));
    switch (e->state) {
    case 0:
        if (++e->count > 30) {
            e->state = 1;
            e->frame = 14.0f;
        }
        break;
    case 1:
        if (e->frame > 24.5f && e->frame <= 25.5f) {
            br_drop(&e->ptcl);
            br_particle(&e->at, 0, P_NEEDLE, 1, 0, 0);
            snd_play_se_at_pos(SE_STRIKE, &e->at, 0, 0);
        }
        e->frame += 1.0f;
        if (e->frame >= n)
            needle_next(e, 2, 20);
        break;
    case 2:
        e->frame += 0.6f;
        if (e->frame >= n)
            e->frame -= n;
        needle_hit(e);
        if (++e->count > 60)
            needle_next(e, 3, 18);
        break;
    default:
        e->frame += 1.0f;
        if (e->frame >= n) {
            e->frame = 0.0f;
            e->o.flags |= 0x11;
        }
        break;
    }
}
static void needle_render(BrNeedle *e) {
    if (br_model == 0)
        return;
    texture();
    njPushMatrixEx();
    njTranslateEx(&e->at);
    njRotateY(0, e->angle);
    njCnkSimpleDrawMotion(br_model->entry[5].object, motion(e->motion), e->frame);
    njPopMatrixEx();
}

// ---- lumière du rayon ---------------------------------------------------------------------------
BrLight *br_light_create(Barba *b, Vec3f *follow) {
    BrLight *l = (BrLight *)br_new(sizeof(BrLight), &b->child_root, light_vt, light_name);
    if (l) {
        l->follow = follow;
        l->color[0] = 1.0f;
        l->color[1] = 1.0f;
        l->color[2] = 0.2f;
        l->color[3] = 2.0f;
        l->light = multi_light_alloc();             // aucune lumière libre : l'objet reste, sans effet
        if (l->light) {
            multi_light_switch_off(l->light);
            multi_light_set_color(l->light, l->color);
            multi_light_set_range(l->light, l->range);
        }
    }
    return l;
}
static void *light_dtor(BrLight *l, short del) {
    if (l) {
        if (l->light) {
            multi_light_switch_off(l->light);
            multi_light_free(l->light);
            l->light = 0;
        }
        br_free(l, del);
    }
    return l;
}
static void light_run_task(BrLight *l) {            // request 1 allumer, 2 éteindre ; phase 0 éteinte, 1 monte, 2, 3 baisse
    if (l->light == 0)
        return;
    if (l->request == 1 && (l->phase == 0 || l->phase == 3)) {
        l->request = 0;
        l->phase = 1;
        multi_light_switch_on(l->light);
    } else if (l->request == 2 && (l->phase == 1 || l->phase == 2)) {
        l->request = 0;
        l->phase = 3;
    }
    if (l->phase == 0)
        return;
    if (l->phase != 2) {
        float r = l->range[0] + (l->phase == 1 ? 3.0f : -3.0f);
        if (r >= 60.0f) {
            l->phase = 2;
            r = 60.0f;
        } else if (r <= 0.0f) {
            l->phase = 0;
            r = 0.0f;
            multi_light_switch_off(l->light);
        }
        l->range[0] = r;
        l->range[1] = r + 40.0f;
        multi_light_set_range(l->light, l->range);
    }
    multi_light_set_position(l->light, l->follow);
}

// ---- rayon -------------------------------------------------------------------------------------
// états : 0 charge, 1 tir (le rayon s'allonge), 2 fini
static void laser_aim(BrLaser *l) {
    l->vec.x = l->dir.x * l->length;
    l->vec.y = -10.0f - l->origin.y;
    l->vec.z = l->dir.z * l->length;
}
BrLaser *br_laser_create(Barba *b, Vec3f *origin, Vec3f *aim) {
    BrLaser *l = (BrLaser *)br_new(sizeof(BrLaser), b, laser_vt, laser_name);
    if (l) {
        l->length = 80.0f;
        l->origin = *origin;
        l->dir = *aim;
        laser_aim(l);
        l->ptcl[0] = br_particle(origin, 0, P_CHARGE1, 0, 0, 0);
        l->ptcl[1] = br_particle(origin, 0, P_CHARGE2, 0, 0, 0);
    }
    return l;
}
void br_laser_hush(BrLaser *l) {
    br_drop(&l->ptcl[0]);
    br_drop(&l->ptcl[1]);
}
void br_laser_origin(BrLaser *l, Vec3f *cap) {
    l->origin.x = cap[1].x * 10.0f + cap[0].x;
    l->origin.y = cap[1].y * 5.0f + cap[0].y;
    l->origin.z = cap[1].z * 5.0f + cap[0].z;
}
void br_laser_fire(BrLaser *l) {                    // dir valait le point visé ; elle devient une direction
    br_laser_hush(l);
    l->dir.x -= l->origin.x;
    l->dir.z -= l->origin.z;
    l->dir.y = 0.0f;
    vec3_normalize_xz(&l->dir);
    br_particle(&l->origin, 0, P_FLASH, 1, 0, 0);
    l->ptcl[0] = br_particle(&l->origin, 0, 0x177, 0, 0, 0);
    l->state = 1;
}
void br_laser_ray(BrLaser *l, Vec3f *from, Vec3f *to) {
    float k = (10.0f - l->origin.y) / (-10.0f - l->origin.y);
    from->x = l->vec.x * k + l->origin.x;
    from->y = l->vec.y * k + l->origin.y;
    from->z = l->vec.z * k + l->origin.z;
    to->x = l->vec.x + l->origin.x;
    to->y = l->vec.y + l->origin.y;
    to->z = l->vec.z + l->origin.z;
}
static void *laser_dtor(BrLaser *l, short del) {
    if (l) {
        br_laser_hush(l);
        br_free(l, del);
    }
    return l;
}
#define BEAM_STEP 20.0f                             // GC : 8 ; écart : le pas de De Rol Le sur DC
static void laser_run_task(BrLaser *l) {
    for (long i = 0; i < 2; i++)
        if (l->ptcl[i])
            TParticleCtrl_set_position(l->ptcl[i], &l->origin);
    if (l->state != 1)
        return;
    l->length += 30.0f;
    laser_aim(l);
    Vec3f v = l->vec, p = l->origin;
    long ang[3];
    vec3_normalize_safe(&v);
    vec3_to_angles_bams(&v, &ang[0], &ang[2]);
    ang[1] = (long)(atan2f(v.x, v.z) * TO_ANGLE);
    for (float f = 0.0f; f < l->length; f += BEAM_STEP) {
        br_particle(&p, ang, P_BEAM1, 1, 0, 0);
        br_particle(&p, ang, P_BEAM2, 1, 0, 0);
        p.x += v.x * BEAM_STEP;
        p.y += v.y * BEAM_STEP;
        p.z += v.z * BEAM_STEP;
    }
    if (l->length >= 500.0f) {
        l->state = 2;
        br_laser_hush(l);
    }
}

// ---- traînée : un émetteur refait, en retard, le chemin du point d'impact ---------------------------------
BrTrail *br_trail_create(Barba *b, long delay, long kind) {
    BrTrail *t = (BrTrail *)br_new(sizeof(BrTrail), b, trail_vt, trail_name);
    if (t) {
        t->delay = delay;
        t->kind = kind;
    }
    return t;
}
void br_trail_push(BrTrail *t, Vec3f *p) {
    t->at[t->write] = *p;
    t->at[t->write].y += 5.0f;
    if (++t->write >= 20)
        t->write = 0;
}
static void *trail_dtor(BrTrail *t, short del) {
    if (t) {
        br_drop(&t->ptcl);
        br_free(t, del);
    }
    return t;
}
static void trail_run_task(BrTrail *t) {
    if (t->ptcl == 0) {
        t->ptcl = br_particle(&t->at[0], 0, t->kind, 0, 0, 0);
        if (t->ptcl == 0)
            return;
    }
    if (t->state == 1) {
        TParticleCtrl_set_position(t->ptcl, &t->at[t->read]);
        if (++t->read >= 20)
            t->read = 0;
        if (t->read == t->write)
            t->state = 2;
        return;
    }
    if (t->state == 0 && t->delay <= t->write)
        t->state = 1;
    TParticleCtrl_suppress_emission(t->ptcl);
}

// ---- onde de la charge ---------------------------------------------------------------------------
void br_wave_create(Barba *b, Vec3f *p) {
    BrWave *w = (BrWave *)br_new(sizeof(BrWave), b, wave_vt, wave_name);
    if (w) {
        w->boss = b;
        w->at = *p;
        br_particle(p, 0, P_WAVE1, 1, 0, 0);
        br_particle(p, 0, P_WAVE2, 0, 30, 0);
    }
}
static void wave_run_task(BrWave *w) {
    w->radius += 20.0f;
    for (long i = 0; i < 4; i++) {
        BrEnemy *p = br_player(i);
        if (p) {
            float dx = p->center.x - w->at.x, dy = p->center.y - w->at.y, dz = p->center.z - w->at.z;
            float r = w->radius + 5.0f;             // rayon du joueur, environ
            if (dx * dx + dy * dy + dz * dz < r * r)
                br_strike_tentacle(w->boss, &p->pos);
        }
    }
    if (w->radius > 60.0f)
        w->o.flags |= 1;
}

// ---- lanceurs et balles ----------------------------------------------------------------------------
struct PadPattern { short shots, gap; long angle, step; float speed; };   // step : angle / shots
static const PadPattern pads[3] = { { 3, 1, 0x3000, 0x1000, 5.25f }, { 5, 1, 0x2000, 0x666, 7.5f },
                                    { 5, 1, 0x4000, 0xCCC, 7.5f } };
#define BULLET_Y 18.7f                              // au-dessus du pont du radeau

void br_pad_create(Barba *b, Vec3f *origin, Vec3f *dir, long pattern) {
    BrPad *p = (BrPad *)br_new(sizeof(BrPad), &b->child_root, pad_vt, pad_name);
    if (p) {
        p->boss = b;
        p->origin = origin;
        p->dir = *dir;
        p->pattern = pattern;
        p->left = pads[pattern].shots;
        rotate_point_2d(&p->dir.x, &p->dir.z, -(pads[pattern].angle >> 1));
    }
}
static void pad_run_task(BrPad *p) {
    const PadPattern *k = &pads[p->pattern];
    if (--p->timer > 0)
        return;
    BrBullet *s = (BrBullet *)THeap_heap_alloc(obj_heap, sizeof(BrBullet));
    if (s) {
        TObjEneDD_Damage_ctor(s, &p->boss->child_root, p->boss);
        s->o.vt = bullet_vt;
        s->o.name = bullet_name;
        s->o.size = sizeof(BrBullet);
        s->speed = k->speed;
        s->dir = p->dir;
        s->pos = s->at = *p->origin;
        s->normal.x = s->normal.y = s->normal.z = 0.0f;
        s->frames = 0;
        s->on_floor = 0;
        s->fall = 0.0f;
        if (s->spheres)
            s->spheres->r0 = 3.0f;
        s->ptcl[0] = br_particle(&s->at, 0, P_BALL1, 0, 0, 0);
        s->ptcl[1] = br_particle(&s->at, 0, P_BALL2, 0, 0, 0);
    }
    p->timer = k->gap;
    rotate_point_2d(&p->dir.x, &p->dir.z, k->step);
    if (--p->left <= 0)
        p->o.flags |= 1;
}
static void *bullet_dtor(BrBullet *s, short del) {
    if (s) {
        br_drop(&s->ptcl[0]);
        br_drop(&s->ptcl[1]);
        TObjEneDD_Damage_dtor(s, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, s);
    }
    return s;
}
static void bullet_run_task(BrBullet *s) {
    static const ProbeFlags probe = { 3.0f, 1 };
    float v = s->speed;
    if (s->at.y > BULLET_Y) {
        s->fall += 0.05f;
        if (s->fall > 3.0f)
            s->fall = 3.0f;
        s->at.y -= s->fall;
        v = 2.0f;
    } else
        s->at.y = BULLET_Y;
    s->at.x += s->dir.x * v;
    s->at.z += s->dir.z * v;
    s->pos.x = s->at.x;
    s->pos.z = s->at.z;
    for (long i = 0; i < 2; i++)
        if (s->ptcl[i])
            TParticleCtrl_set_position(s->ptcl[i], &s->at);
    if ((s->frames & 15) == 0)
        s->on_floor = entity_find_floor(s, &s->pos, &s->normal) != 0;
    if (s->pos.x <= RAFT_X_MAX && s->pos.x >= RAFT_X_MIN) {
        AttackDesc173 d = { 0, 0.0f, 3.0f, 3.0f, 1 };
        d.power = br_move()->bullet_power;
        if (attack_probe_hit_targets_simple(s, &probe, &d)) {
            s->o.flags |= 1;
            return;
        }
    }
    if (++s->frames >= 120)
        s->o.flags |= 1;
}
static void bullet_render(BrBullet *s) {
    Vec3f one = { 1.0f, 1.0f, 1.0f };
    if (s->on_floor)
        draw_ground_shadow_at(&s->pos, &s->normal, 0, &one);
}

// ---- morceaux ------------------------------------------------------------------------------------
// coque (entrée 2, 28 morceaux) et carapace d'une articulation (entrée 3, six groupes)
static BrParts *parts_create(Barba *b, NjObject *first) {
    BrParts *p = first ? (BrParts *)br_new(sizeof(BrParts), b, parts_vt, parts_name) : 0;
    if (p)
        p->first = first;
    return p;
}
static void part_launch(BrPart *k, NjObject *o) {
    k->vel = o->pos;
    vec3_normalize_xz(&k->vel);
    k->vel.x *= 1.1f;
    k->vel.y = 0.0f;
    k->vel.z *= 1.1f;
}
static void part_throw(BrPart *k) {
    k->vel.y = br_rand() * 4.0f + 2.0f;
    k->vel.z -= br_rand() * 4.0f + 1.0f;
    k->spin = (long)((br_rand() - 0.5f) * 6800.0f);
    k->fade = 1.0f;
}
void br_shell_parts(Barba *b) {
    static const Vec3f zero = { 0.0f, 0.0f, 0.0f };
    BrParts *p = parts_create(b, br_model->entry[2].object->child);
    if (p == 0)
        return;
    p->shell = 1;
    for (long i = 0; i < 16; i++)
        p->m[i] = b->shell_m[0][i];
    njPushMatrixEx();
    njUnitMatrix(0);
    njMultiMatrix(0, p->m);
    njCalcPoint(0, &zero, &p->origin);
    for (NjObject *o = p->first; o && p->n < 28; o = o->sibling, p->n++) {
        BrPart *k = &p->part[p->n];
        njCalcPoint(0, &o->pos, &k->pos);
        part_launch(k, o);
        njCalcVector(0, &k->vel, &k->vel);
        part_throw(k);
    }
    njPopMatrixEx();
}
void br_joint_parts(Barba *b, Vec3f *at, long group) {
    NjObject *g = br_model->entry[3].object->child;
    for (; g && group > 0; group--)
        g = g->sibling;
    BrParts *p = parts_create(b, g ? g->child : 0);
    if (p == 0)
        return;
    for (NjObject *o = p->first; o && p->n < 28; o = o->sibling, p->n++) {
        BrPart *k = &p->part[p->n];
        k->pos.x = at->x + o->pos.x * 2.5f;
        k->pos.y = at->y + o->pos.y * 2.5f;
        k->pos.z = at->z + o->pos.z * 2.5f;
        part_launch(k, o);
        part_throw(k);
        k->ang_a = rand_angle();
        k->ang_b = rand_angle();
    }
}
// 1 quand le morceau vient de tomber à l'eau ; états : 0 chute, 1 coule, 2 s'efface sur le radeau, 3 fini
static long part_step(BrPart *k) {
    long wet = 0;
    if (k->state == 1) {
        k->pos.y += k->vel.y * 0.2f;
        k->pos.z += k->vel.z;
        return 0;
    }
    if (k->state == 3)
        return 0;
    k->vel.y -= 0.2f;
    k->pos.x += k->vel.x;
    k->pos.y += k->vel.y;
    k->pos.z += k->vel.z;
    k->ang_a += k->spin;
    k->ang_b += k->spin * 2;
    if (k->state == 2) {
        k->fade -= 0.05f;
        if (k->fade < 0.0f) {
            k->fade = 0.0f;
            k->state = 3;
        }
    } else if (k->vel.y < 0.0f && k->pos.y < 1.15f) {
        if (k->pos.x <= RAFT_X_MAX && k->pos.x >= RAFT_X_MIN && k->pos.z <= RAFT_X_MAX && k->pos.z >= RAFT_X_MIN) {
            k->vel.y *= -0.8f;
            k->state = 2;
        } else if (k->pos.y < -10.0f) {
            k->state = 1;
            wet = 1;
        }
    }
    return wet;
}
static void parts_run_task(BrParts *p) {
    if (++p->timer >= 160) {
        p->o.flags |= 1;
        return;
    }
    for (long i = 0; i < p->n; i++)
        if (part_step(&p->part[i]) && !(i & 1))
            br_particle(&p->part[i].pos, 0, P_WATER1, 1, 0, 0);
}
static void parts_render(BrParts *p) {
    float argb[4] = { 1.0f, 1.0f, 1.0f, 1.0f };
    NjObject *o = p->first;
    if (br_model == 0)
        return;
    njCnkSetSimpleLightIntensity(light_params_8C428D80.diffuse * 0.5f, light_params_8C428D80.ambient * 0.5f);
    texture();
    for (long i = 0; i < p->n; i++, o = o->sibling) {
        BrPart *k = &p->part[i];
        if (k->state == 3 || (o->evalflags & 8))
            continue;
        njPushMatrixEx();
        njTranslateEx(&k->pos);
        if (p->shell) {
            njRotateZ(0, k->ang_b);
            njRotateX(0, k->ang_a);
            njTranslate(0, -p->origin.x, -p->origin.y, -p->origin.z);
            njMultiMatrix(0, p->m);
        } else {
            njRotateEx(&k->ang_a, 0);
            njScale(0, 2.5f, 2.5f, 2.5f);
        }
        if (k->state == 2) {
            unsigned long saved = _nj_control_3d_flag_;
            _nj_control_3d_flag_ |= 0x8810;
            argb[0] = k->fade;
            njSetConstantMaterial(argb);
            njSetConstantAttr(0xFF00, 0x800);
            njSetCnkBlendMode(0x2500);
            njCnkSimpleDrawModel(o->model);
            njSetConstantAttr(0xFF00, 0);
            _nj_control_3d_flag_ = saved;
        } else
            njCnkSimpleDrawModel(o->model);
        njPopMatrixEx();
    }
    set_area_cnk_light_intensity(light_cnk_simple);
}

// ---- articulation de la carapace --------------------------------------------------------------------
static long no_variant[7] = { 0x43610000, 0, 0x600, 0, 0, 0, 0 };   // 225,0 ; rotation 0x600

BrJoint *br_joint_create(Barba *b, long i) {
    static BrSphere sphere = { { 0.0f, 0.0f, 0.0f }, 50.0f, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f };
    BrJoint *j = (BrJoint *)THeap_heap_alloc(obj_heap, sizeof(BrJoint));
    if (j == 0)
        return 0;
    TObjEneDD_ctor(j, b);
    BrEnemy *e = &j->e;
    e->o.vt = joint_vt;
    e->o.name = joint_name;
    e->o.size = sizeof(BrJoint);
    TObjEnemy_init_as_child(j, b);
    e->entity_id = (unsigned short)(b->e.entity_id + 1 + i);
    e->set_index = (short)(b->e.set_index + 1 + i);
    j->boss = b;
    j->index = i;
    j->broken = 0;
    TObjEnemy_init_position(j);
    e->model = 0;
    e->texlist = 0;
    TObjEnemy_setup_collision_spheres(j, &sphere, 1);
    TObjEnemy_init_battle_params(j, br_bp.stats[BP_BOSS], br_bp.attack[AT_BODY], br_bp.resist[BP_BOSS]);
    e->max_hp = e->current_hp = e->prev_hp = 20000;
    entity_set_attribute_abeast(j);
    e->variant_params = no_variant;
    e->wall_margin = 3.0f;
    ((Fn173)VT173(j, 102))(j);
    e->phase = 0;
    j->durability = br_move()->joint;
    return j;
}
static void *joint_dtor(BrJoint *j, short del) {
    if (j) {
        entity_free_collision_spheres(j);
        TObjEneDD_dtor(j, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, j);
    }
    return j;
}
static void joint_spheres(BrJoint *j) {
    float y = j->e.pos.y;
    if (j->e.spheres == 0)
        return;
    if (y < -60.0f) {
        TObjEneDD_disable_hit_spheres(j);
        j->e.spheres->flags &= ~6;
    } else {
        if (!(j->e.entity_flags & EF_HIDDEN))
            TObjEneDD_enable_hit_spheres(j);
        ((Fn173)VT173(j, y >= 30.0f ? 103 : 104))(j);
    }
    entity_update_collision_spheres_matrix(j);
}
static void joint_enable(BrJoint *j) {              // sous l'eau, rien ne rallume la sphère
    if (j->e.spheres && (j->e.spheres->flags & 6))
        TObjEneDD_enable_hit_spheres(j);
    else if (j->e.spheres)
        TObjEneDD_disable_hit_spheres(j);
}
static void joint_run_task(BrJoint *j) {
    if (is_edit_mode())
        return;
    j->e.pos = j->boss->segments[j->index];
    ((Fn173)VT173(j, 89))(j);
    TObjEnemy_save_prev_phase(j);
    j->e.center = j->e.pos;
    j->e.effect_pos = j->e.pos;
    joint_spheres(j);
    if (j->e.spheres && (j->e.spheres->flags & SPH_ON)) {
        LockOn_offer_object_as_target_wrap(j);
        radar_add_marker_scaled(&j->e.pos, -0x5DB4, 1, 1, 1.2f);
    }
}
BrEnemy *br_player(long id) {                       // en ligne, un joueur en ville garde sa place dans la liste
    BrEnemy *p = get_player_by_id(id);
    return p && *(long *)((char *)p + 0x37C) == current_floor ? p : 0;
}
void br_joint_break(BrJoint *j) {
    j->durability = 0;
    j->broken = 1;
    TObjEnemy_reload_battle_params_keep_hp(j, br_bp.stats[BP_BROKEN], br_bp.attack[AT_BODY], br_bp.resist[BP_BROKEN]);
    j->e.max_hp = 20000;
}
static void joint_on_hit(BrJoint *j) {
    long damage = j->e.max_hp - j->e.current_hp;
    if (j->broken) {
        br_spark(&j->e.pos, 15.0f, 12.0f);
        br_joint_hurt(j->boss, damage);
    } else if ((j->durability -= damage) <= 0) {
        br_joint_break(j);
        if (j->index < 6)
            br_joint_parts(j->boss, &j->e.pos, j->index);
        snd_play_se_at_pos(SE_SHELL, &j->e.pos, 0, 0);
    }
    j->boss->boss_flags |= BF_HURT;
    j->e.current_hp = j->e.max_hp;
    TObjEnemy_clear_damage_state(j);
}

// ---- tables --------------------------------------------------------------------------------------
static void table(void **vt, void **from, long n, void *dtor, void *task, void *render) {
    for (long i = 0; i < 2 + n; i++)
        vt[i] = from[i];
    vt[2] = dtor;
    vt[3] = task;
    vt[4] = render;
}
void br_fx_load(void) {
    long i;
    drops = 0;
    tentacle_load();
    table(tentacle_vt, TObject_vtable, 5, (void *)plain_dtor, (void *)tentacle_run_task, (void *)tentacle_render);
    table(needle_vt, TObject_vtable, 5, (void *)needle_dtor, (void *)needle_run_task, (void *)needle_render);
    table(light_vt, TObject_vtable, 5, (void *)light_dtor, (void *)light_run_task, (void *)nothing);
    table(laser_vt, TObject_vtable, 5, (void *)laser_dtor, (void *)laser_run_task, (void *)nothing);
    table(trail_vt, TObject_vtable, 5, (void *)trail_dtor, (void *)trail_run_task, (void *)nothing);
    table(wave_vt, TObject_vtable, 5, (void *)plain_dtor, (void *)wave_run_task, (void *)nothing);
    table(pad_vt, TObject_vtable, 5, (void *)plain_dtor, (void *)pad_run_task, (void *)nothing);
    table(parts_vt, TObject_vtable, 5, (void *)plain_dtor, (void *)parts_run_task, (void *)parts_render);
    table(drops_vt, TObject_vtable, 5, (void *)drops_dtor, (void *)nothing, (void *)nothing);
    table(bullet_vt, TObjEneDD_Damage_vtable, 18, (void *)bullet_dtor, (void *)bullet_run_task, (void *)bullet_render);
    table(joint_vt, TObjEneDD_vtable, 109, (void *)joint_dtor, (void *)joint_run_task, (void *)nothing);
    joint_vt[2 + 37] = (void *)nothing;             // search_target
    for (i = 53; i < 60; i++)
        joint_vt[2 + i] = (void *)nothing;          // statuts
    joint_vt[2 + 69] = (void *)nothing;             // on_miss
    joint_vt[2 + 70] = (void *)joint_on_hit;
    joint_vt[2 + 71] = (void *)nothing;             // on_death
    joint_vt[2 + 93] = (void *)nothing;             // run_phase : nul dans la vtable DC du parent
    joint_vt[2 + 94] = (void *)joint_spheres;
    joint_vt[2 + 99] = (void *)joint_enable;
}
void br_fx_release(void) { br_drop(&drops); }

}
