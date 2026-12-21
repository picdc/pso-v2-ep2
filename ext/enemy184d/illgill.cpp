// Phase 184, lot D : Ill Gill (type 0xE1) de PSO Ep1&2 GameCube sur le DC, et son ombre.
//
// Réécriture DC de TObjEneIllGill (GC 80364A7C..80367E5F) et de TObjIllGillKage (80364798..80364A7B), d'après le
// comportement lu dans PsoV3.dol. Aucun code GC n'est recopié. Parent TObjEnemy (0x390), comme sur GC : les formes
// DC viennent de la preuve tests/mwshc/units/TObjEneSaver.cpp de pso-v2-decomp et de Gibbles (phase 154).
//
// Objet : 0x41C octets (GC 0x420) ; parent TObjControl (0x24). Vtable : copie de celle de TObjEnemy DC (8C26C4FC,
// 2 + 89 mots) faite au chargement ; slots propres : 0, 1, 2, 13 (nom), 37 recherche, 39 portée, 45/48 paralysie et
// gel, 66..71 IA.
// Phases (GC) : 0 attente et apparition, 2 poursuite, 3 poing, 4 charge, 5 ombre, 7 recul, 8 mort. Les phases GC 1
// et 6 ne sont posées par aucune fonction lue : non portées.
// Placement : param1 différent de 0 : en colère dès le début (charges) ; param2 : élément du poing (1 gel, 2 foudre,
// 3 mort ; 0 au hasard ; entre 0 et 1, comme dans les quêtes de la Tour : coup simple avec l'effet de la mort).
// @flags -O4
// @bml184d-ill bm_ene_ill_gill.bml zone184d_illgill.bml
#include "include/enemy184d.h"

// sans dépliage automatique : 4 Ko de moins sur le lot
#pragma auto_inline off

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04;                                       // 8C45C994
extern unsigned long difficulty;                          // 8C480EC0
extern unsigned long local_slot;                          // 8C428D48
extern unsigned long current_floor;                       // 8C45C904
extern Ent *entity_list[];                                // 8C477D40
extern long num_players, num_enemies;                     // 8C478374, 8C478378
extern float _nj_unit_matrix_[16];                        // 8C411000
extern unsigned long _nj_control_3d_flag_;                // 8C58C910
extern unsigned long _nj_constant_attr_and_;              // 8C58C944
extern unsigned long _nj_constant_attr_or_;               // 8C58C948
extern unsigned long saved_nj_control_3d_flag;            // 8C480060
extern unsigned long saved_nj_constant_attr_and;          // 8C480074
extern unsigned long saved_nj_constant_attr_or;           // 8C480078
extern float game_camera[];                               // 8C47F984
extern void *ext184d_enemy_vtable[];                      // 8C26C4FC (2 + 89 mots)
extern void *ext184d_control_vtable[];                    // 8C26C4E0 (2 + 5 mots)
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C994 tl_04
// @sym 8C480EC0 difficulty
// @sym 8C428D48 local_slot
// @sym 8C45C904 current_floor
// @sym 8C477D40 entity_list
// @sym 8C478374 num_players
// @sym 8C478378 num_enemies
// @sym 8C411000 _nj_unit_matrix_
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C58C944 _nj_constant_attr_and_
// @sym 8C58C948 _nj_constant_attr_or_
// @sym 8C480060 saved_nj_control_3d_flag
// @sym 8C480074 saved_nj_constant_attr_and
// @sym 8C480078 saved_nj_constant_attr_or
// @sym 8C47F984 game_camera
// @sym 8C26C4FC ext184d_enemy_vtable
// @sym 8C26C4E0 ext184d_control_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);
void THeap_heap_free(THeap *h, void *p);
void *syMalloc_wrap(unsigned long n);
void *TObjControl_ctor(void *c, void *parent);
void TObjEnemy_ctor(void *e, void *parent);
void TObjEnemy_dtor(void *e, short del);
void *TMaterialFadeAdditive_ctor(Fade *f);
void *TMaterialFadeAdditive_dtor(Fade *f, short del);
void enemy_fade_start_appear(Fade *f);
void enemy_play_appear_effect(Vec3f *p);
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);
void TBinModel_release(void *m, long a);
void *battle_param_get_stats(long k);
void *battle_param_get_attack_data(long k);
void *battle_param_get_resist_data(long k);
void *battle_param_get_movement_data(long k);
long is_edit_mode(void);
float atan2f(float y, float x);
float fabsf(float x);
float njSqrt(float x);
long angle_diff_abs(long a, long b);
long angle_approach(long from, long to, long step);
float vec3_dist_sq_xz(Vec3f *a, Vec3f *b);
float entity_rand_float(void *e);
Ent *get_player_by_id(unsigned long id);
Ent *get_enemy_by_id(unsigned short id);
unsigned short entity_find_nearest_player_in_view(void *e, void *out, float r);
long entity_is_view_blocked(void *e, Vec3f *p);
long entity_find_floor(void *e, Vec3f *p, void *normal);
float entity_distance_to_entity(void *a, void *b, Vec3f *d);
long entity_try_set_destination(void *e, Vec3f p);
long entity_save_position_if_on_floor(void *e, Vec3f p);
float entity_follow_point(void *e, long turn, Vec3f p, float speed);
float entity_steer_toward_point(void *e, long turn, Vec3f p, float speed, float radius);
void entity_wander_around_home(void *e, float speed, float a, float b, long turn);
long entity_turn_toward_direction(void *e, long step, Vec3f *dir);
void entity_turn_toward_destination(void *e, long step);
void entity_set_velocity_from_angle(void *e, float speed, long angle);
void entity_move_with_floor(void *e);
void entity_apply_gravity_and_land(void *e, float h, void *a);
void entity_update_collision_spheres(void *e);
void entity_alloc_collision_spheres(void *o, Sphere *desc, long n);
void entity_free_collision_spheres(void *o);
Sphere *entity_spheres_collide(void *a, void *b, float d2);
void entity_set_collision_flags(void *e, long i, unsigned long f);
void entity_clear_collision_flags(void *e, long i, unsigned long f);
void entity_collide_with_players_and_enemies(void *e);
void entity_register(void *e);
void TObjEnemy_set_battle_params(void *e, void *s, void *a, void *r);
long TObjAction_update_paralysis(void *e);
long TObjAction_update_freeze(void *e);
void TObjMotion_set_motion(void *e, short m);
void TObjMotion_advance_motion(void *e);
long TObjMotion_frame_reached(void *e, float f);
void enemy_award_exp_and_request_drop(void *e);
void entity_send_set_entry_cleared(void *e);
void ext184d_dead_spot_dark(Vec3f *p, long a);
void enemy_death_effect_e8_ec(Vec3f *p);
void TEffHit_create(Vec3f *p);
void *TParticleCtrl_create(Vec3f *p, long kind);
void *TParticleCtrl_spawn_once(Vec3f *p, long kind);
void *TParticleCtrl_spawn_once_rot(Vec3f *p, Ang3 *a, long kind);
void *TParticleCtrl_spawn_emitter_rot(Vec3f *p, Ang3 *a, long kind);
void TParticleCtrl_set_entry(void *c, const void *entry);
void TParticleCtrl_set_position(void *c, Vec3f *p);
void TObject_queue_destruction_safe(void *o);
void player_send_impose_hold(void *p, Vec3f *pos, long frames, float radius);
void snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);
void snd_play_se_for_owner(long id, void *owner, Vec3f *pos, long a, long b);
void camera_quake(long n);
void radar_add_marker(Vec3f *pos, long color, long a, long b);
void LockOn_offer_object_as_target(void *e);
void set_entity_cnk_simple_light(void *e);
void set_area_cnk_light(void);
void camera_transform_point(void *cam, Vec3f *in, Vec3f *out);
void set_object_node_callback(void (*cb)(void *));
void enemy_draw_select_render_state(void);
void entity_draw_simple_motion(void *e);
void entity_draw_easy_motion(void *e);
void FUN_8c39ec04(void);
void njSetTexture(void *texlist);
void njPushMatrix(void *m);
void njPushMatrixEx(void);
void njPopMatrixEx(void);
void njTranslateEx(Vec3f *v);
void njRotateY(void *m, long a);
void njScale(void *m, float x, float y, float z);
void njCalcPoint(void *m, Vec3f *v, Vec3f *out);
void njSubVector(Vec3f *a, Vec3f *b);
void njAddVector(Vec3f *a, Vec3f *b);
// @sym 8C122AC8 THeap_heap_alloc
// @sym 8C122B3C THeap_heap_free
// @sym 8C011ECC syMalloc_wrap
// @sym 8C0130AC TObjControl_ctor
// @sym 8C012008 TObjEnemy_ctor
// @sym 8C0120F4 TObjEnemy_dtor
// @sym 8C114B30 TMaterialFadeAdditive_ctor
// @sym 8C114B58 TMaterialFadeAdditive_dtor
// @sym 8C114B94 enemy_fade_start_appear
// @sym 8C1089AC enemy_play_appear_effect
// @sym 8C03D954 TBinModel_load_bml
// @sym 8C03DF84 TBinModel_release
// @sym 8C179860 battle_param_get_stats
// @sym 8C179874 battle_param_get_attack_data
// @sym 8C179888 battle_param_get_resist_data
// @sym 8C17989C battle_param_get_movement_data
// @sym 8C03D67C is_edit_mode
// @sym 8C130718 atan2f
// @sym 8C12CAF8 fabsf
// @sym 8C38C600 njSqrt
// @sym 8C0C5658 angle_diff_abs
// @sym 8C0C52F4 angle_approach
// @sym 8C0C57C4 vec3_dist_sq_xz
// @sym 8C04ADF8 entity_rand_float
// @sym 8C021EF8 get_player_by_id
// @sym 8C012A14 get_enemy_by_id
// @sym 8C04A888 entity_find_nearest_player_in_view
// @sym 8C044438 entity_is_view_blocked
// @sym 8C052350 entity_find_floor
// @sym 8C04421C entity_distance_to_entity
// @sym 8C044534 entity_try_set_destination
// @sym 8C0443FC entity_save_position_if_on_floor
// @sym 8C045368 entity_follow_point
// @sym 8C044F30 entity_steer_toward_point
// @sym 8C044A54 entity_wander_around_home
// @sym 8C044310 entity_turn_toward_direction
// @sym 8C044284 entity_turn_toward_destination
// @sym 8C04476C entity_set_velocity_from_angle
// @sym 8C0447E4 entity_move_with_floor
// @sym 8C04A798 entity_apply_gravity_and_land
// @sym 8C053FCC entity_update_collision_spheres
// @sym 8C0523F4 entity_alloc_collision_spheres
// @sym 8C052480 entity_free_collision_spheres
// @sym 8C0529A4 entity_spheres_collide
// @sym 8C0545C8 entity_set_collision_flags
// @sym 8C0545E8 entity_clear_collision_flags
// @sym 8C0524DC entity_collide_with_players_and_enemies
// @sym 8C054290 entity_register
// @sym 8C0121A0 TObjEnemy_set_battle_params
// @sym 8C045A00 TObjAction_update_paralysis
// @sym 8C045D34 TObjAction_update_freeze
// @sym 8C01C838 TObjMotion_set_motion
// @sym 8C01C5F0 TObjMotion_advance_motion
// @sym 8C01CF68 TObjMotion_frame_reached
// @sym 8C0129F4 enemy_award_exp_and_request_drop
// @sym 8C09EA34 entity_send_set_entry_cleared
// @sym 8C108664 ext184d_dead_spot_dark
// @sym 8C1087C0 enemy_death_effect_e8_ec
// @sym 8C0A0980 TEffHit_create
// @sym 8C0A7A00 TParticleCtrl_create
// @sym 8C0A7AE0 TParticleCtrl_spawn_once
// @sym 8C0A7E1C TParticleCtrl_spawn_once_rot
// @sym 8C0A7BC0 TParticleCtrl_spawn_emitter_rot
// @sym 8C0A7954 TParticleCtrl_set_entry
// @sym 8C0A796C TParticleCtrl_set_position
// @sym 8C0A7F14 TObject_queue_destruction_safe
// @sym 8C02671C player_send_impose_hold
// @sym 8C05FF54 snd_play_se_at_pos
// @sym 8C0600D8 snd_play_se_for_owner
// @sym 8C0A2234 camera_quake
// @sym 8C103098 radar_add_marker
// @sym 8C027090 LockOn_offer_object_as_target
// @sym 8C013C58 set_entity_cnk_simple_light
// @sym 8C013E74 set_area_cnk_light
// @sym 8C0422CC camera_transform_point
// @sym 8C0C4AB8 set_object_node_callback
// @sym 8C108AC4 enemy_draw_select_render_state
// @sym 8C01CC90 entity_draw_simple_motion
// @sym 8C01CD20 entity_draw_easy_motion
// @sym 8C39EC04 FUN_8c39ec04
// @sym 8C38F718 njSetTexture
// @sym 8C397D24 njPushMatrix
// @sym 8C397DA8 njPushMatrixEx
// @sym 8C397C50 njPopMatrixEx
// @sym 8C38F980 njTranslateEx
// @sym 8C38AED0 njRotateY
// @sym 8C38B224 njScale
// @sym 8C3CB1C0 njCalcPoint
// @sym 8C38C630 njSubVector
// @sym 8C3CAEA0 njAddVector

// ---- données propres ---------------------------------------------------------------------------
static const char ill_class_name[] = "TObjEneIllGill";
static const char ill_kage_class_name[] = "TObjIllGillKage";
static const char ill_display_name[] = "Ill Gill";
static const char ill_bml_name[] = "zone184d_illgill.bml";
static const char *const ill_model_names[1] = { "darkand_body.nj" };
// ordre du descripteur GC 804F3D4C, celui du BML
static const char *const ill_motion_names[10] = {
    "wait_darkand_body.njm", "walk_darkand_body.njm", "kamae_darkand_body.njm", "tackle_darkand_body.njm",
    "lattack_darkand_body.njm", "rattack_darkand_body.njm", "damage_darkand_body.njm",
    "prekamae_darkand_body.njm", "kage_darkand_body.njm", "dead_darkand_body.njm" };
static const BmlDesc ill_bml = { ill_bml_name, ill_model_names, ill_motion_names, 1, 10 };

// table de motions GC 804F3D5C : 0 attente, 1 marche, 2 poing gauche, 3 poing droit, 4 ombre, 5 recul, 6 mort,
// 7 et 8 prise d'élan, 9 charge
static MotionDef ill_motions[10] = {
    { 1, 0, 0, 0.6f, 1 }, { 1, 1, 1, 0.8f, 1 }, { 2, 0, 4, 1.0f, 4 }, { 2, 0, 5, 1.0f, 4 }, { 2, 0, 8, 1.0f, 4 },
    { 2, 0, 6, 1.0f, 8 }, { 3, 5, 9, 1.0f, 0x10 }, { 2, 8, 7, 1.0f, 0x20 }, { 3, 9, 2, 1.0f, 0x20 },
    { 2, 0, 3, 1.0f, 0x20 },
};
// sphère GC 804F3E18 (drapeaux GC 0x8003 -> DC 0x10003)
static Sphere ill_sphere = { 0.0f, 13.2f, 0.0f, 7.2f, 0, 0, 0x10003, { 0, 0, 0, 0 } };
static VariantParams ill_params = { 400.0f, 0.9f, 0x400 };   // GC 804F3DFC

// sons : un id DC par id GC de la liste SE_ILL de tools/dc/enemy184d.py, dans le même ordre
#define SE_BASE 0x30001
#define SE_STEP (SE_BASE + 0)           // GC 0x3A34D
#define SE_WINDUP (SE_BASE + 1)         // GC 0x3A34E : prise d'élan
#define SE_RUSH (SE_BASE + 2)           // GC 0x3A34F : charge (par propriétaire)
#define SE_FLINCH (SE_BASE + 3)         // GC 0x3A350
#define SE_FALL (SE_BASE + 4)           // GC 0x3A351
#define SE_CHARGE (SE_BASE + 5)         // GC 0x3A352 : poing chargé
#define SE_SWING (SE_BASE + 6)          // GC 0x3A353
#define SE_KAGE (SE_BASE + 7)           // GC 0x3A356 : ombre lancée (par propriétaire)
#define SE_HOLD (SE_BASE + 8)           // GC 0x3A357 : ombre sur le joueur (par propriétaire)
#define SE_VANISH (SE_BASE + 9)         // GC 0x3A358
#define SE_HIT (SE_BASE + 10)           // GC 0x39E54
#define SE_HIT_DEATH (SE_BASE + 11)     // GC 0x39E55
#define SE(e, id) snd_play_se_at_pos(id, &(e)->pos, 0, 0)

#define ILL_DROP_RT 0x52                // indice GC (phase 202 : tables Ep2 ; avant : 30, Delsaber)
#define BAMS(r) ((long)((r) * 65536.0f / 6.283184f))
#define ILL_HIDDEN 0x4040000            // entity_flags : intouchable, hors de la recherche de cible
#define ILL_INVINCIBLE 0x4000000
#define ILL_ATTACKING 0x200000
#define ILL_RAGE 0x2000                 // entity_flags : ne fait plus que charger
#define SPH_INVINCIBLE 0x100            // sphère : coup sans effet (GC 0x80)
#define SPH_HIT 0x8000000               // sphère : touchée (GC 0x4000000)

static BinModel *ill_model;
static void *ill_stats, *ill_resist;
static BpAttack *ill_attack[4];
static BpMove *ill_move;
static void *ill_vt[2 + 89];
static void *ill_kage_vt[2 + 5];
static long ill_node;
static Vec3f ill_points[4];             // main, départ de l'ombre, deux traînées : remplis par le rappel de nœud

// ---- fonctions d'appui -------------------------------------------------------------------------
static void ill_update_center(Ill *e) {
    e->center = e->pos;
    if (e->stats)
        e->center.y += e->stats->height * 0.5f;
    e->effect_pos = e->center;
}

static void ill_radar(Ill *e) { radar_add_marker(&e->pos, 0xFFFFA24C, 1, 0); }
static void ill_gravity(Ill *e) { entity_apply_gravity_and_land(e, 0.0f, 0); }

static void ill_drop_fx(Ill *e) {
    for (long i = 0; i < 3; i++) {
        TObject_queue_destruction_safe(e->fx[i]);
        e->fx[i] = 0;
    }
}
static void ill_move_fx(Ill *e, long i, Vec3f *p) {
    Ent *c = (Ent *)e->fx[i];
    if (c && !(c->flags & 1))
        TParticleCtrl_set_position(c, p);
}
static void ill_make_fx(Ill *e, long i, Vec3f *p, long kind) {
    if (e->fx[i] == 0)
        e->fx[i] = TParticleCtrl_create(p, kind);
}
// genres GC 0x222..0x224 : hors de la table d'effets DC (512 entrées). L'émetteur naît avec un genre DC, puis
// reçoit l'entrée GC convertie ; sans table, le genre DC reste
static void *ill_gc_entry(void *c, long gc) {
    if (c && ext184d_particle_table)
        TParticleCtrl_set_entry(c, ext184d_particle_table + (gc - 0x222) * (0x98 / 4));
    return c;
}

static void ill_clear_rushed(Ill *e) {
    for (long i = 0; i < 4; i++)
        e->rushed[i] = 0;
}

static void ill_lose_target(Ill *e) {
    e->target_id = 0xFFFF;
    e->target = 0;
}

// cible relue par son identifiant ; les attaques à distance ne visent que les joueurs
static void ill_refresh_target(Ill *e, long players_only) {
    unsigned long id = e->target_id;
    if (id < 0x1000) {
        Ent *p = get_player_by_id(id);
        e->target = p && p->floor == current_floor ? p : 0;
    } else if (id < 0x4000 && !players_only)
        e->target = get_enemy_by_id(id);
    else
        ill_lose_target(e);
}

static void ill_end_attack(Ill *e) {
    e->entity_flags &= ~ILL_ATTACKING;
    e->timer = 0;
}

static void ill_to_target(Ill *e, Vec3f *d) {
    *d = e->target->center;
    njSubVector(d, &e->center);
}

// tourne vers la cible ; vrai quand elle est dans l'angle
static long ill_face_target(Ill *e, long step, long half_angle, Vec3f *d) {
    ill_to_target(e, d);
    return entity_turn_toward_direction(e, step, d) < half_angle;
}

static void ill_rage(Ill *e) {
    e->entity_flags |= ILL_RAGE;
    ill_lose_target(e);
    e->move_origin = e->dest = e->center;
    e->rush_dist = 0.0f;
}

// ---- ombre (TObjIllGillKage) -------------------------------------------------------------------
// posée sur le joueur visé : il ne peut plus marcher pendant 180 images. Le GC passe aussi un genre d'immobilisation
// (3) à la commande 6x2C ; la commande DC n'en a pas
static void ill_kage_run_task(Kage *k) {
    if (k->state == 1) {
        snd_play_se_for_owner(SE_HOLD, k, &k->pos, 0, 0);
        if (k->frames-- < 0)
            k->state = 2;
    } else if (k->state == 0) {
        k->state = 1;
        Ent *p = k->id == local_slot ? get_player_by_id(k->id) : 0;   // chaque console ne tient que son joueur
        if (p && !(p->flags & 1) && !(p->entity_flags & 0x800))
            player_send_impose_hold(p, &p->pos, k->frames, 0.0f);
    } else
        k->flags |= 1;
}

static void ill_kage_create(Ent *t) {
    Kage *k = (Kage *)THeap_heap_alloc(obj_heap, sizeof(Kage));
    if (k == 0)
        return;
    TObjControl_ctor(k, tl_04);
    k->vt = ill_kage_vt;
    k->name = ill_kage_class_name;
    k->pos = t->pos;
    k->state = 0;
    k->frames = 180;
    k->id = t->entity_id;
}

// ---- phase 0 : apparition, attente, retour au point de départ ----------------------------------
// essaie un pas dans la direction a : vrai et avance si le sol existe
static long ill_try_step(Ill *e, long a) {
    Vec3f p;
    p.x = p.y = 0.0f;
    p.z = e->variant_params->speed;
    njPushMatrix(_nj_unit_matrix_);
    njRotateY(0, a);
    njCalcPoint(0, &p, &p);
    njPopMatrixEx();
    njAddVector(&p, &e->pos);
    if (!entity_find_floor(e, &p, 0))
        return 0;
    e->motion_index = 1;
    e->pos = p;
    e->angle_y = angle_approach(e->angle_y, a, e->variant_params->turn);
    return 1;
}

static void ill_return_home(Ill *e) {
    e->dest = e->spawn_pos;
    e->move_origin = e->center;
    e->prev_pos = e->pos;
    Vec3f d = e->spawn_pos;
    njSubVector(&d, &e->pos);
    long ax = BAMS(atan2f(d.x, 0.0f)), az = BAMS(atan2f(0.0f, d.z));
    long x_first = fabsf(d.x) < fabsf(d.z);
    if (!ill_try_step(e, BAMS(atan2f(d.x, d.z))) && !ill_try_step(e, x_first ? ax : az)
        && !ill_try_step(e, x_first ? az : ax))
        e->motion_index = 0;
    entity_turn_toward_destination(e, e->variant_params->turn);
    entity_set_velocity_from_angle(e, e->variant_params->speed, e->angle_y);
    e->center.y += 5.0f;
    entity_move_with_floor(e);
}

static void ill_ph_idle(Ill *e) {                           // GC 80366D78
    TObjMotion_advance_motion(e);
    switch (e->phase_step) {
    case 0:
        e->entity_flags |= ILL_HIDDEN;
        enemy_fade_start_appear(&e->fade);
        enemy_play_appear_effect(&e->pos);
        e->phase_step = 1;
        break;
    case 1:
        e->entity_flags |= ILL_HIDDEN;
        if (FADE_CALL(&e->fade, FADE_IN) == 1) {
            e->phase_step = 2;
            e->motion_index = 1;
            e->appearing = 0;
        }
        break;
    case 2:
        e->entity_flags &= ~ILL_HIDDEN;
        e->motion_index = 1;
        if (vec3_dist_sq_xz(&e->pos, &e->spawn_pos) <= 10000.0f) {
            e->center.y += 5.0f;
            entity_wander_around_home(e, e->variant_params->speed * 0.25f, 100.0f, 50.0f, e->variant_params->turn);
        } else
            ill_return_home(e);
        entity_update_collision_spheres(e);
        break;
    default:
        e->motion_index = 0;
        if (!(e->entity_flags & 0x800000))
            ill_gravity(e);
        break;
    }
    ill_radar(e);
    e->entity_flags &= ~ILL_ATTACKING;
}

// ---- phase 2 : poursuite -----------------------------------------------------------------------
static void ill_ph_chase(Ill *e) {                          // GC 8036697C
    VariantParams *v = e->variant_params;
    e->entity_flags &= ~ILL_HIDDEN;
    TObjMotion_advance_motion(e);
    if (e->target) {
        float d2;
        e->center.y += 5.0f;
        if (e->phase_step != 2) {                           // tourne presque sur place jusqu'à voir la cible de face
            Vec3f d;
            e->phase_step = 0;
            d2 = entity_follow_point(e, v->turn, e->target->center, v->speed * 0.125f);
            ill_to_target(e, &d);
            if (angle_diff_abs(e->angle_y, BAMS(atan2f(d.x, d.z))) < e->bp_attack->half_angle)
                e->phase_step = 2;
        } else {
            entity_steer_toward_point(e, v->turn, e->target->center, v->speed, 40.0f);
            d2 = vec3_dist_sq_xz(&e->dest, &e->center);
            float r = v->speed + e->spheres->radius;
            if (d2 < r * r) {
                if (e->target_id == 0xFFFF)
                    e->target = 0;
                else
                    e->phase_step = 0;
            }
        }
        if (d2 > v->view_range * v->view_range)
            e->target = 0;
        if (TObjMotion_frame_reached(e, 0.0f) || TObjMotion_frame_reached(e, 15.0f))
            SE(e, SE_STEP);
    }
    entity_collide_with_players_and_enemies(e);
    ill_radar(e);
}

// ---- phase 3 : poing ---------------------------------------------------------------------------
// Effets du poing. Le GC passe par la réception des attaques de joueur (slot GC 22) avec un type spécial ; la
// fonction DC (8C048F80) ne marche que pour un joueur attaquant : les effets GC sont refaits ici.
static float ill_physical(Ill *e, float k) {
    return ((float (*)(void *, void *, float))VT(e->target, 24))(e->target, e, k);
}
static void ill_element(Ill *e, long kind, float power) {
    Attack a;
    a.kind = kind;
    a.power = power;
    ((float (*)(void *, void *, Sphere *, Attack))VT(e->target, 25))(e->target, e, 0, a);
}

static void ill_hit_freeze(Ill *e) {
    Ent *t = e->target;
    float c;
    if (t->entity_id < 0x1000)
        c = 0.75f - t->res_ice * 0.01f;
    else {
        float max = difficulty == 3 ? 0.2f : 0.4f;
        CharStats *s = ((Ill *)t)->stats;
        c = (ill_move->i[0] - (s ? s->esp : 0)) * 0.01f;
        if (c > max)
            c = max;
    }
    if (entity_rand_float(e) < c) {
        TEffHit_create(&t->center);
        ((void (*)(void *, Sphere *))VT(t, 57))(t, 0);
    }
    ill_physical(e, 0.6f);
}

static void ill_hit_thunder(Ill *e) {
    Ent *t = e->target;
    long n = (short)ill_move->i[0];
    float div = n < 5 ? (float)(5 - n) : 1.0f;
    // le slot 25 DC ajoute la moitié de la MST : elle est retirée ici pour garder la puissance GC
    ill_element(e, 3, ((n + 1) * 20 + (long)(e->stats->tech_level / div)) * 5 - e->stats->mst * 0.5f);
    if (t->entity_id < 0x1000 && entity_rand_float(e) < 0.75f - t->res_thunder * 0.01f)
        ((Fn)VT(t, 58))(t);
}

static void ill_hit_death(Ill *e) {
    float p = (float)(short)ill_move->i[1];
    if (e->target->entity_id < 0x1000)
        p -= 50.0f;                                         // GC : une demi-chance de moins contre un joueur
    ill_element(e, 5, p);
    ill_physical(e, 1.0f);                                  // sans effet si la mort a pris
}

static void ill_punch_lands(Ill *e) {
    Ent *t = e->target;
    if (t == 0 || !((long (*)(void *, void *, float))VT(t, 22))(t, e, 1.0f))
        return;
    long se = SE_HIT;
    switch (e->punch) {
    case 1: ill_hit_freeze(e); break;
    case 2: ill_hit_thunder(e); break;
    case 3:
        ill_hit_death(e);
        se = SE_HIT_DEATH;
        break;
    default:
        ((void (*)(void *, void *, float))VT(t, 27))(t, e, ill_physical(e, 1.0f));
        break;
    }
    SE(e, se);
}

static void ill_pick_punch(Ill *e) {
    if (e->entry_param2 != 0.0f)
        e->punch = (long)e->entry_param2;
    else if (entity_rand_float(e) <= 0.35f)
        e->punch = 3;
    else
        e->punch = entity_rand_float(e) <= 0.5f ? 2 : 1;
    if (e->punch == 1 || e->punch == 2) {
        e->motion_index = 2;
        ill_make_fx(e, 0, &e->hand, e->punch == 2 ? 0xA1 : 0x1E);
        ill_make_fx(e, 1, &e->hand, e->punch == 2 ? 0x188 : 0x1F);
        e->hit_frame = 30;
    } else {
        e->motion_index = 3;
        ill_make_fx(e, 0, &e->hand, 0x1C4);
        ill_make_fx(e, 1, &e->hand, 0x1C5);
        ill_make_fx(e, 2, &e->hand, 0x1C8);
        e->hit_frame = 35;
    }
    SE(e, SE_CHARGE);
}

static void ill_ph_punch(Ill *e) {                          // GC 80365ED8
    Vec3f d;
    ill_refresh_target(e, 0);
    e->entity_flags &= ~ILL_HIDDEN;
    e->motion_speed = ill_move->f[1] * ill_motions[e->motion_index].speed;
    TObjMotion_advance_motion(e);
    switch (e->phase_step) {
    case 2:
        ill_gravity(e);
        if (TObjMotion_frame_reached(e, 5.0f))
            SE(e, SE_SWING);
        if (TObjMotion_frame_reached(e, (float)e->hit_frame)) {
            e->hit_frame = 0;
            ill_punch_lands(e);
        }
        for (long i = 0; i < 3; i++)
            ill_move_fx(e, i, &e->hand);
        if (e->motion_flags != 4) {
            e->phase_step = 3;
            e->motion_index = 0;
            e->timer = 30;
            ill_drop_fx(e);
        }
        break;
    case 3:
        ill_gravity(e);
        if (--e->timer < 0)
            ill_end_attack(e);
        break;
    default:
        e->phase_step = 0;
        if (e->target == 0) {
            ill_end_attack(e);
            break;
        }
        long faced = ill_face_target(e, e->variant_params->turn, e->bp_attack->half_angle, &d);
        ill_gravity(e);
        if (faced) {
            e->phase_step = 2;
            ill_pick_punch(e);
        }
        break;
    }
    entity_collide_with_players_and_enemies(e);
    ill_radar(e);
}

// ---- phase 4 : charge --------------------------------------------------------------------------
static void ill_rush_stop(Ill *e) {
    if (e->target_id == 0xFFFF)
        e->target = 0;
    else {
        e->phase_step = 4;
        e->motion_index = 9;
        e->timer = (long)ill_move->f[0];
    }
    ill_clear_rushed(e);
}

// vise derrière la cible, sinon la cible même ; 0 tant qu'elle n'est pas de face, -1 si aucun chemin
static long ill_rush_aim(Ill *e) {
    Vec3f d, v;
    if (!ill_face_target(e, e->variant_params->turn * 2, e->bp_attack->half_angle, &d))
        return 0;
    long a = BAMS(atan2f(d.x, d.z));
    e->rush_dist = njSqrt(entity_distance_to_entity(e, e->target, &v)) + e->spheres->radius + 30.0f;
    if (e->rush_dist < 100.0f)
        e->rush_dist = 100.0f;
    d.x = 0.0f;
    d.z = e->rush_dist;
    njPushMatrix(_nj_unit_matrix_);
    njRotateY(0, a);
    njCalcPoint(0, &d, &d);
    njPopMatrixEx();
    njAddVector(&d, &e->center);
    if (entity_try_set_destination(e, d) || entity_try_set_destination(e, e->target->center))
        return 1;
    ill_rush_stop(e);
    return -1;
}

static void ill_rush_hits(Ill *e) {
    for (long i = 0; i < 4; i++) {
        if (e->rushed[i])
            continue;
        Ent *p = entity_list[i];
        if (p == 0 || p->entity_id > 0xFFF)
            break;
        if (entity_spheres_collide(e, p, 10000.0f) && ((long (*)(void *, void *, float))VT(p, 22))(p, e, 1.0f)) {
            float k = ((float (*)(void *, void *, float))VT(p, 24))(p, e, 1.0f);
            p->entity_flags |= 0x400;
            ((void (*)(void *, void *, float))VT(p, 27))(p, e, k * 2.0f);
            e->rushed[i] = p;
            if (p->entity_id == local_slot)
                camera_quake(1);
        }
    }
}

static void ill_rush_vulnerable(Ill *e) {
    e->entity_flags &= ~ILL_INVINCIBLE;
    entity_clear_collision_flags(e, 0, SPH_INVINCIBLE);
}
static void ill_rush_invincible(Ill *e) {
    e->entity_flags |= ILL_INVINCIBLE;
    entity_set_collision_flags(e, 0, SPH_INVINCIBLE);
}

static void ill_ph_rush(Ill *e) {                           // GC 80364A7C
    VariantParams *v = e->variant_params;
    float speed = ill_motions[e->motion_index].speed;
    ill_refresh_target(e, 1);
    e->entity_flags &= ~0x40000;
    if (e->target == 0) {                                   // plus de joueur : la colère tombe aussi
        e->target_id = 0xFFFF;
        e->entity_flags &= ~(ILL_INVINCIBLE | ILL_ATTACKING | ILL_RAGE);
        e->timer = 0;
        return;
    }
    switch (e->phase_step) {
    case 1:                                                 // élan : invincible
        ill_rush_invincible(e);
        ill_rush_aim(e);
        TObjMotion_advance_motion(e);
        ill_gravity(e);
        if (--e->timer < 0) {
            e->phase_step = 2;
            e->motion_index = 9;
            ill_rush_vulnerable(e);
            for (long i = 0; i < 2; i++)
                if (e->fx[i] == 0)
                    e->fx[i] = ill_gc_entry(TParticleCtrl_create(i ? &e->trail1 : &e->trail0, 0xF4), 0x222);
        }
        break;
    case 2: {
        ill_rush_vulnerable(e);
        e->motion_speed = speed;
        TObjMotion_advance_motion(e);
        ill_rush_hits(e);
        speed = v->speed * 4.5f;
        entity_turn_toward_destination(e, (long)(v->turn * 4.5f));
        entity_set_velocity_from_angle(e, speed, e->angle_y);
        entity_move_with_floor(e);
        float d2 = vec3_dist_sq_xz(&e->dest, &e->center);
        float r = speed + e->spheres->radius;
        if (d2 >= r * r && d2 <= v->view_range * v->view_range && e->rush_frames <= 120)
            e->rush_frames++;
        else {
            if (e->target_id != 0xFFFF)
                ill_drop_fx(e);
            ill_rush_stop(e);
            e->rush_frames = 0;
        }
        snd_play_se_for_owner(SE_RUSH, e, &e->pos, 0, 0);
        ill_move_fx(e, 0, &e->trail0);
        ill_move_fx(e, 1, &e->trail1);
        break;
    }
    case 4:
        ill_rush_vulnerable(e);
        e->motion_speed = speed * 2.0f;
        TObjMotion_advance_motion(e);
        ill_gravity(e);
        if (--e->timer < 0) {
            ill_end_attack(e);
            ill_lose_target(e);
        }
        break;
    default:
        e->phase_step = 0;
        ill_rush_vulnerable(e);
        e->motion_speed = speed * 2.0f;
        TObjMotion_advance_motion(e);
        ill_gravity(e);
        if (ill_rush_aim(e) > 0) {
            e->phase_step = 1;
            e->motion_index = 8;
            ill_rush_invincible(e);
            entity_save_position_if_on_floor(e, e->center);
            e->timer = 10;
            SE(e, SE_WINDUP);
        }
        break;
    }
    entity_update_collision_spheres(e);
    ill_radar(e);
}

// ---- phase 5 : ombre ---------------------------------------------------------------------------
static void ill_ph_kage(Ill *e) {                           // GC 80365498
    Vec3f d;
    ill_refresh_target(e, 1);
    e->entity_flags &= ~ILL_HIDDEN;
    TObjMotion_advance_motion(e);
    switch (e->phase_step) {
    case 0:
        if (e->target == 0) {
            ill_end_attack(e);
            break;
        }
        {
            long faced = ill_face_target(e, e->variant_params->turn, ill_attack[2]->half_angle, &d);
            ill_gravity(e);
            if (faced) {
                e->phase_step = 1;
                e->motion_index = 4;
                e->timer = 0;
            }
        }
        break;
    case 1:
        if (TObjMotion_frame_reached(e, 10.0f)) {
            e->phase_step = 2;
            e->timer = 0;
            if (e->target == 0)                             // le GC lit la cible sans la tester
                break;
            Ang3 r;
            d = e->target->center;
            njSubVector(&d, &e->muzzle);
            r.x = BAMS(atan2f(d.z, njSqrt(d.x * d.x + d.y * d.y)));
            r.y = 0;
            r.z = -BAMS(atan2f(d.x, d.y));
            if (e->fx[0] == 0)
                e->fx[0] = ill_gc_entry(TParticleCtrl_spawn_emitter_rot(&e->muzzle, &r, 0xF7), 0x224);
            ill_gc_entry(TParticleCtrl_spawn_once_rot(&e->muzzle, &r, 0xF7), 0x223);
        }
        break;
    case 2:
        snd_play_se_for_owner(SE_KAGE, e, &e->pos, 0, 0);
        ill_gravity(e);
        if (e->target) {
            ill_to_target(e, &d);
            if (angle_diff_abs(e->angle_y, BAMS(atan2f(d.x, d.z))) < ill_attack[2]->half_angle) {
                if (e->motion_flags != 4 && !(e->target->entity_flags & ILL_INVINCIBLE))
                    ill_kage_create(e->target);
            } else
                e->motion_flags &= ~4;                      // sortie de l'angle : l'ombre est perdue
        } else
            e->motion_flags &= ~4;
        if (e->motion_flags != 4) {
            e->phase_step = 4;
            e->motion_index = 0;
            e->timer = 10;
        }
        break;
    case 4:
        ill_gravity(e);
        if (--e->timer < 0) {
            ill_end_attack(e);
            ill_drop_fx(e);
        }
        break;
    }
    entity_collide_with_players_and_enemies(e);
    ill_radar(e);
}

// ---- phases 7 et 8 : recul, mort ---------------------------------------------------------------
static void ill_ph_flinch(Ill *e) {                         // GC 80365BAC
    e->entity_flags &= ~ILL_HIDDEN;
    TObjMotion_advance_motion(e);
    e->velocity.x = e->velocity.z = 0.0f;
    ill_gravity(e);
    entity_collide_with_players_and_enemies(e);
    if (TObjMotion_frame_reached(e, 30.0f))
        SE(e, SE_FLINCH);
    if (e->motion_flags != 8) {
        e->entity_flags &= ~0x600;
        e->spheres->flags &= ~SPH_HIT;
        if (e->current_hp < e->max_hp * 0.25f)
            ill_rage(e);
        e->prev_hp = e->current_hp;
    }
    ill_radar(e);
}

static void ill_ph_death(Ill *e) {                          // GC 803659A8
    e->entity_flags |= ILL_HIDDEN;
    TObjMotion_advance_motion(e);
    switch (e->phase_step) {
    case 2:
        e->center.y += 5.0f;
        entity_move_with_floor(e);
        e->velocity.x *= 0.5f;
        e->velocity.z *= 0.5f;
        if (TObjMotion_frame_reached(e, 30.0f)) {
            e->phase_step = 3;
            TParticleCtrl_spawn_once(&e->pos, 0xF0);
        }
        break;
    case 3:
        if (TObjMotion_frame_reached(e, 52.0f)) {
            SE(e, SE_VANISH);
            ext184d_dead_spot_dark(&e->pos, 10);
            enemy_death_effect_e8_ec(&e->pos);
            e->phase_step = 4;
            e->death_timer = 10;
        }
        break;
    case 4:
        if (--e->death_timer < 0)
            e->flags |= 1;
        break;
    default:
        e->phase_step = 0;
        ill_gravity(e);
        if (TObjMotion_frame_reached(e, 10.0f)) {
            SE(e, SE_FALL);
            e->phase_step = 2;
        }
        break;
    }
}

// ---- tâche (slot 1) ----------------------------------------------------------------------------
static void ill_run_task(Ill *e) {                          // GC 803677B0
    if (is_edit_mode() == 1)
        return;
    switch (e->phase) {
    case 0: ill_ph_idle(e); break;
    case 2: ill_ph_chase(e); break;
    case 3: ill_ph_punch(e); break;
    case 4: ill_ph_rush(e); break;
    case 5: ill_ph_kage(e); break;
    case 7: ill_ph_flinch(e); break;
    case 8: ill_ph_death(e); break;
    }
    if (e->target && (e->target->entity_flags & 0x2000800)) {
        ill_end_attack(e);
        e->target = 0;
    }
    ill_update_center(e);
    LockOn_offer_object_as_target(e);
    e->action_frames += 1.0f;
}

// ---- IA (slots 37..71) -------------------------------------------------------------------------
static void ill_search(Ill *e) {                            // GC 803673D0
    if (!((long (*)(void *, long))VT(e, 20))(e, 30))
        return;
    if (e->appearing) {
        ill_lose_target(e);
        return;
    }
    if (e->entity_flags & 0x10) {                           // confus : toute entité
        unsigned short best_id = 0xFFFF;
        float best = e->variant_params->view_range * e->variant_params->view_range;
        for (long i = 0; i < num_players + num_enemies; i++) {
            Ent *x = entity_list[i];
            if (x && x->entity_id < 0x4000 && x->entity_id != e->entity_id && !(x->entity_flags & 0x2000800)) {
                float d2 = vec3_dist_sq_xz(&x->center, &e->center);
                if (d2 < best && !entity_is_view_blocked(e, &x->center)) {
                    best = d2;
                    best_id = x->entity_id;
                }
            }
        }
        e->target_id = best_id;
    } else
        e->target_id = entity_find_nearest_player_in_view(e, 0, e->variant_params->view_range);
    if (e->target_id >= 0x4000)
        return;
    ill_refresh_target(e, 0);
    if (e->target || e->target_id >= 0x1000)
        e->entity_flags &= ~ILL_HIDDEN;
    else
        e->entity_flags |= ILL_HIDDEN;
}

static long ill_use_attack(Ill *e, long i) {
    e->attack_index = i;
    TObjEnemy_set_battle_params(e, 0, ill_attack[i], 0);
    return 1;
}

static long ill_in_range(Ill *e) {                          // GC 80366664
    Vec3f d;
    Ent *t = e->target;
    if (t == 0 || e->bp_attack == 0 || (t->entity_flags & 0x2000800))
        return 0;
    if (e->entity_flags & ILL_RAGE)
        return ill_use_attack(e, 3);
    float d2 = entity_distance_to_entity(e, t, &d);
    long a = angle_diff_abs(e->angle_y, BAMS(atan2f(d.x, d.z)));
    float rad = t->spheres ? t->spheres->radius - 1.0f : 10.0f;
    // une cible déjà tenue par l'ombre, ou un ennemi, ne reçoit que le poing
    long n = t->entity_id < 0x1000 && !(t->player_flags & 1) ? 4 : 1;
    for (long i = 0; i < n; i++) {
        float r = rad + ill_attack[i]->range;
        if (d2 <= r * r && a <= ill_attack[i]->half_angle)
            return ill_use_attack(e, i);
    }
    return 0;
}

static long ill_wake(Ill *e) {
    if (e->phase == 0) {
        e->appearing = 0;
        e->phase_step = 0;
        e->motion_index = 1;
        e->entity_flags &= ~ILL_HIDDEN;
    }
    return 1;
}
static long ill_paralysis(Ill *e) { return TObjAction_update_paralysis(e) ? ill_wake(e) : 0; }
static long ill_freeze(Ill *e) { return TObjAction_update_freeze(e) ? ill_wake(e) : 0; }

static void ill_ai_idle(Ill *e) {
    short step = e->appearing ? 0 : 2;
    if (e->phase == 0) {
        if (e->phase_step < 0 || e->phase_step > 1)
            e->phase_step = step;
        return;
    }
    e->phase = 0;
    e->phase_step = step;
    e->motion_index = 1;
    ill_drop_fx(e);
}

static void ill_ai_move(Ill *e) {
    if (e->phase == 2)
        return;
    e->phase = 2;
    e->phase_step = 0;
    e->motion_index = 1;
    e->entity_flags &= ~ILL_HIDDEN;
    ill_drop_fx(e);
}

static void ill_ai_attack(Ill *e) {
    e->phase_step = 0;
    e->motion_index = 1;
    if (e->attack_index == 2)
        e->phase = 5;
    else if (e->attack_index == 3) {
        e->phase = 4;
        e->motion_index = 7;
        e->rush_dist = 0.0f;
        ill_clear_rushed(e);
    } else
        e->phase = 3;
    e->entity_flags = (e->entity_flags | ILL_ATTACKING) & ~0x40000;
}

static void ill_on_miss(Ill *e) { e->entity_flags &= ~0x100; }

static void ill_on_hit(Ill *e) {                            // GC 80365D00
    if (e->motion_index == 2 || e->motion_index == 3) {     // pendant le coup de poing : pas de recul
        e->prev_hp = e->current_hp;
        e->entity_flags &= ~0x200;
        e->hit_flags = 0;
        e->spheres->flags &= ~SPH_HIT;
        return;
    }
    if (e->phase != 7) {
        e->phase = 7;
        e->motion_index = 5;
        ill_drop_fx(e);
    }
    e->entity_flags &= ~(0x40000 | ILL_ATTACKING);
}

static void ill_on_death(Ill *e) {
    if (e->phase == 8)
        return;
    e->phase = 8;
    e->phase_step = 0;
    e->motion_index = 6;
    e->spheres->flags &= ~0x10001;
    ill_drop_fx(e);
    TParticleCtrl_spawn_once(&e->center, 0xF2);
    enemy_award_exp_and_request_drop(e);
    entity_send_set_entry_cleared(e);
}

// ---- rendu (slot 2) ----------------------------------------------------------------------------
static void ill_node_cb(void *) {                           // GC 803658B4
    long i = ill_node == 0x32 ? 0 : ill_node == 0x2C ? 1 : ill_node == 0x28 ? 2 : ill_node == 0x1B ? 3 : -1;
    if (i >= 0) {
        Vec3f *p = &ill_points[i];
        p->x = p->y = p->z = 0.0f;
        camera_transform_point(game_camera, p, p);
    }
    ill_node++;
}

static void ill_render(Ill *e) {                            // GC 803675FC
    e->vis = ((long (*)(void *, float, float, float))VT(e, 12))(e, 250.0f, 500.0f, 40.0f);
    if (!e->vis) {                                          // le GC garde les derniers points dessinés
        e->hand = e->muzzle = e->trail0 = e->trail1 = e->center;
        return;
    }
    set_entity_cnk_simple_light(e);
    njSetTexture(e->texlist);
    njPushMatrixEx();
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    njScale(0, e->scale.x, e->scale.y, e->scale.z);
    for (long i = 0; i < 4; i++)
        ill_points[i] = e->center;
    ill_node = 0;
    set_object_node_callback(ill_node_cb);
    enemy_draw_select_render_state();
    if (e->appearing) {
        if (FADE_CALL(&e->fade, FADE_VISIBLE)) {
            saved_nj_control_3d_flag = _nj_control_3d_flag_;
            saved_nj_constant_attr_and = _nj_constant_attr_and_;
            saved_nj_constant_attr_or = _nj_constant_attr_or_;
            FADE_CALL(&e->fade, FADE_BEGIN);
            entity_draw_simple_motion(e);
            FADE_CALL(&e->fade, FADE_END);
            _nj_constant_attr_and_ = saved_nj_constant_attr_and;
            _nj_constant_attr_or_ = saved_nj_constant_attr_or;
            _nj_control_3d_flag_ = saved_nj_control_3d_flag;
        }
    } else if (e->vis == 1)
        entity_draw_simple_motion(e);
    else
        entity_draw_easy_motion(e);
    FUN_8c39ec04();
    set_object_node_callback(0);
    e->hand = ill_points[0];
    e->muzzle = ill_points[1];
    e->trail0 = ill_points[2];
    e->trail1 = ill_points[3];
    njPopMatrixEx();
    set_area_cnk_light();
}

static const char *ill_get_name(Ill *) { return ill_display_name; }

// ---- création, destruction ---------------------------------------------------------------------
static void *ill_dtor(Ill *e, short del) {
    if (e) {
        e->vt = ill_vt;
        ill_drop_fx(e);
        entity_free_collision_spheres(e);
        TMaterialFadeAdditive_dtor(&e->fade, -1);
        TObjEnemy_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

static void ill_ctor(Ill *e, void *ctrl, void *rec) {       // GC 80367980
    TObjEnemy_ctor(e, ctrl);
    e->vt = ill_vt;
    TMaterialFadeAdditive_ctor(&e->fade);
    e->name = ill_class_name;
    e->size = sizeof(Ill);
    e->drop_rt_index = ILL_DROP_RT;
    ((void (*)(void *, void *))VT(e, 88))(e, rec);
    e->prev_pos = e->move_origin = e->dest = e->pos;
    ill_gravity(e);
    e->model = ill_model->entry[0].object;
    e->texlist = ill_model->entry[0].texlist;
    e->motion_table = ill_motions;
    e->motion_list = ill_model->motion;
    e->motion_index = 0;
    TObjMotion_set_motion(e, 0);
    e->scale.x = e->scale.y = e->scale.z = 1.2f;
    e->attribute_flags |= 8;
    entity_alloc_collision_spheres(e, &ill_sphere, 1);
    ill_update_center(e);
    entity_register(e);
    e->variant_params = &ill_params;
    TObjEnemy_set_battle_params(e, ill_stats, ill_attack[0], ill_resist);
    e->prev_hp = e->current_hp;
    ill_update_center(e);
    e->phase = 0;
    e->phase_step = 0;
    e->attack_index = e->punch = e->timer = e->death_timer = e->hit_frame = e->vis = 0;
    e->rush_dist = 0.0f;
    e->rush_frames = 0;
    e->hand = e->muzzle = e->trail0 = e->trail1 = e->center;
    e->fx[0] = e->fx[1] = e->fx[2] = 0;
    ill_clear_rushed(e);
    FADE_CALL(&e->fade, FADE_HIDE);
    e->appearing = 1;
    if (e->entry_param1 != 0.0f)
        ill_rage(e);
}

void *ext184d_illgill_create(void *rec) {
    if (ill_model == 0)
        return 0;
    void *ctrl = THeap_heap_alloc(obj_heap, 0x24);
    if (ctrl)
        TObjControl_ctor(ctrl, tl_04);
    Ill *e = (Ill *)THeap_heap_alloc(obj_heap, sizeof(Ill));
    if (e)
        ill_ctor(e, ctrl, rec);
    return e;
}

// ---- chargement --------------------------------------------------------------------------------
void ext184d_illgill_load_assets(void) {
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m)
        TBinModel_load_bml(m, 1, &ill_bml, 0, 0, 0);
    if (m && (m->entry == 0 || m->motion == 0 || m->entry[0].object == 0)) {
        TBinModel_release(m, 1);                            // fichier absent ou illisible : pas d'Ill Gill
        m = 0;
    }
    ill_model = m;
    if (m == 0)
        return;
    if (ext184d_ill_bp_table) {
        unsigned long d = difficulty;
        const unsigned long *p = ext184d_ill_bp_table + (d > 3 ? 0 : d) * ILL_BP_WORDS;
        ill_stats = (void *)p;
        for (long i = 0; i < 4; i++)
            ill_attack[i] = (BpAttack *)(p + 9 + i * 12);
        ill_resist = (void *)(p + 57);
        ill_move = (BpMove *)(p + 65);
    } else {                                                // fiches du Delsaber DC (8C0BCD04)
        ill_stats = battle_param_get_stats(82);
        for (long i = 0; i < 4; i++)
            ill_attack[i] = (BpAttack *)battle_param_get_attack_data(87);
        ill_resist = battle_param_get_resist_data(81);
        ill_move = (BpMove *)battle_param_get_movement_data(81);
    }
    for (long i = 0; i < 2 + 89; i++)
        ill_vt[i] = ext184d_enemy_vtable[i];
    ill_vt[2 + 0] = (void *)ill_dtor;
    ill_vt[2 + 1] = (void *)ill_run_task;
    ill_vt[2 + 2] = (void *)ill_render;
    ill_vt[2 + 13] = (void *)ill_get_name;
    ill_vt[2 + 37] = (void *)ill_search;
    ill_vt[2 + 39] = (void *)ill_in_range;
    ill_vt[2 + 45] = (void *)ill_paralysis;
    ill_vt[2 + 48] = (void *)ill_freeze;
    ill_vt[2 + 66] = (void *)ill_ai_idle;
    ill_vt[2 + 67] = (void *)ill_ai_move;
    ill_vt[2 + 68] = (void *)ill_ai_attack;
    ill_vt[2 + 69] = (void *)ill_on_miss;
    ill_vt[2 + 70] = (void *)ill_on_hit;
    ill_vt[2 + 71] = (void *)ill_on_death;
    for (long i = 0; i < 2 + 5; i++)
        ill_kage_vt[i] = ext184d_control_vtable[i];
    ill_kage_vt[2 + 1] = (void *)ill_kage_run_task;
}

void ext184d_illgill_release_assets(void) {
    if (ill_model) {
        TBinModel_release(ill_model, 1);
        ill_model = 0;
    }
}

}
