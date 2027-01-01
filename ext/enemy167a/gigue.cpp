// Phase 167, lot A (docs/dc/277-gi-gue.md) : Gi Gue (type 0xDA) de PSO Ep1&2 GameCube sur le DC.
//
// Réécriture DC de TObjEneMe1GiGue (GC 802CA218..802CD2AC), de son tir guidé (802CD2B0..802CD81B), de
// TObjEneMe1GiGueMissile (802CD81C..802CDCA3) et de TObjEneMe1GiGueBarrier (80324C5C..80325043), d'après le
// comportement lu dans PsoV3.dol. Aucun code GC recopié : les phases reprennent les formes du Nano Dragon DC,
// jumeau prouvé (decomp/tests/mwshc/units/TObjEneNanoDrago.cpp : même parent, même vol, même recul).
//
// Parent : TObjEnemyCustom (0x3A8 octets, vtable 8C271B2C, 2 + 89 mots), comme sur GC. Objet : 0x474 octets.
// Phases : 0 repos, 1 recherche de la cible, 3 attente, 4 recul, 5 mort, 7 apparition, 9 tirs guidés,
// 10 missile, 11 techniques (Zalure et Jellen), 12 barrière, 13 vol d'approche, 14 arrivée par le ciel.
// Placement : param1 > 0 arrivée par le ciel ; param2 rayon de ronde ; param3 + 150 hauteur d'arrivée ;
// param4 + 0,5 chance de barrière ; param5 + 0,5 chance de techniques ; param6 non lu (remis à 0, comme le GC).
// @flags -O4
// @bml167a bm_ene_gi_gue.bml zone167a_gigue.bml
// @se167a 0x0003A345 0x0003A819 0x0003AF1C 0x0003A818 0x0003A344 0x0003A820 0x0003A81D 0x0003A31E 0x0003A81F 0x0003A346
#include "include/enemy167a.h"
#include "include/gigue.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04, *tl_07;                               // 8C45C994, 8C45C9A0
extern float _nj_unit_matrix_[16];                        // 8C411000
extern unsigned long _nj_control_3d_flag_;                // 8C58C910
extern unsigned long saved_nj_control_3d_flag;            // 8C480060
extern unsigned long local_slot;                          // 8C428D48
extern Gigue *entity_list[];                              // 8C477D40 : joueurs, ennemis, objets
extern long num_players, num_enemies;                     // 8C478374, 8C478378
extern void *TObjEnemyCustom_vtable[];                    // 8C271B2C (2 + 89 mots)
extern void *TObjColli_vtable[];                          // 8C26D6EC (2 + 15 mots)
extern void *TObjMotion_vtable[];                         // 8C26C7B8 (2 + 15 mots)
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C994 tl_04
// @sym 8C45C9A0 tl_07
// @sym 8C411000 _nj_unit_matrix_
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C480060 saved_nj_control_3d_flag
// @sym 8C428D48 local_slot
// @sym 8C477D40 entity_list
// @sym 8C478374 num_players
// @sym 8C478378 num_enemies
// @sym 8C271B2C TObjEnemyCustom_vtable
// @sym 8C26D6EC TObjColli_vtable
// @sym 8C26C7B8 TObjMotion_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);
void THeap_heap_free(THeap *h, void *p);
void *syMalloc_wrap(unsigned long n);
void *TObjControl_ctor(void *o, void *parent);
void *TObjEnemyCustom_ctor(void *o, void *parent, unsigned short a, long b);
void *TObjEnemyCustom_dtor(void *o, short del);
void *TObjColli_ctor(void *o, void *parent);
void *TObjColli_dtor(void *o, short del);
void *TObjMotion_ctor(void *o, void *parent);
void *TObjMotion_dtor(void *o, short del);
void *TMaterialFadeAdditive_ctor(GigueFade *f);
void *TMaterialFadeAdditive_dtor(GigueFade *f, short del);
void *TMaterialFadeAlpha_ctor(GigueFade *f);
void *TMaterialFadeAlpha_dtor(GigueFade *f, short del);
void camera_fade_init(GigueFade *f);
void camera_fade_update(GigueFade *f);
long camera_fade_check(GigueFade *f, Vec3f *p);
void enemy_fade_start_appear(GigueFade *f);
void enemy_play_emerge_effect(Vec3f *p);
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);
void TBinModel_release(void *m, long a);
void node_point_table_init(void *t, NjObject *o);
void *TTecRaFoieExplosion_ctor(void *o, Vec3f *p, unsigned long tier, void *parent, float size);
void TTecZarua_create(void *e, Vec3f *from, Vec3f *to, long level);
void TTecJelin_create(void *e, Vec3f *from, Vec3f *to, long level);
void TBreakUpMdl_create(void *t, void *params, void *texlist, Vec3f *pos, long angle);
void TObjEnemy_call_init_from_enemy_entry(void *e, void *rec);
void TObjEnemy_set_battle_params(void *e, void *s, void *a, void *r);
void entity_register(void *e);
GigueSphere *entity_alloc_collision_spheres(void *e, GigueSphere *s, long n);
void entity_free_collision_spheres(void *e);
void entity_update_collision_spheres(void *e);
void TObjEnemyCustom_drop_dead_target(void *e);
void TObjEnemyCustom_state_wait(void *e);
long enemy_acquire_target_player(void *e, float r);
unsigned short entity_find_nearest_player_in_view(void *e, void *out, float r);
float TObjAction_take_physical_damage(void *e, void *src, float k);
float TObjAction_receive_attack(void *e, void *src, GigueHit h, GigueSphere *s);
float TObjAction_receive_player_attack(void *e, void *src, GigueSphere *s);
long TObjAction_update_paralysis(void *e);
void TObjAction_show_miss_text(void *e, Vec3f *p);
void entity_send_set_entry_cleared(void *e);
void enemy_award_exp_and_request_drop(void *e);
void TObjMotion_set_motion(void *e, short m);
void TObjMotion_advance_motion(void *e);
long TObjMotion_frame_reached(void *e, float frame);
void entity_capture_node_matrices_shared(void *e, float frame);
void entity_apply_gravity_and_land(void *e, float h, void *a);
void entity_collide_with_players_and_enemies(void *e);
void entity_collide_with_players(void *e);
void entity_collide_with_enemies(void *e);
void entity_collide_with_objects(void *e);
void entity_wander_around_home(void *e, float speed, float a, float b, long turn);
void entity_turn_toward_destination(void *e, long step);
void entity_turn_halfway_toward_destination(void *e);
long entity_turn_toward_direction(void *e, long step, Vec3f *dir);
void entity_set_velocity_from_angle(void *e, float speed, long angle);
void entity_set_xz_velocity_toward(void *e, Vec3f from, Vec3f to, float speed);
void entity_move_with_floor(void *e);
long entity_is_view_blocked(void *e, Vec3f *p);
long entity_find_floor(void *e, Vec3f *p, void *normal);
float entity_rand_float(void *e);
long entity_is_alive(void *e);
void *get_entity_by_id(unsigned short id);
void *get_player_by_id(long id);
GigueSphere *entity_spheres_collide(void *a, void *b, float d2);
void collision_hit_list_clear(void);
GigueCsnHit *csnVector(Vec3f *a, Vec3f *b, long mask);
GigueCsnHit *csnVectorUnder(Vec3f *p, void *cells, unsigned long mask);
void LockOn_offer_object_as_target(void *o);
void radar_add_marker(Vec3f *pos, long color, long a, long b);
void camera_quake(long k);
long is_edit_mode(void);
void snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);
void snd_play_se_for_owner(long id, void *owner, Vec3f *pos, long a, long b);
void *TParticleCtrl_spawn_once(Vec3f *p, long kind);
void *TParticleCtrl_spawn_emitter_rot_flags(Vec3f *p, Ang3 *a, long kind, long flags);
void TParticleCtrl_set_entry(void *c, const void *entry);
void TParticleCtrl_set_rotation(void *c, Ang3 *a);
void TParticleCtrl_set_position(void *c, Vec3f *p);
void TParticleCtrl_suppress_emission(void *c);
float vec3_dist_sq_xz_8C03F3E4(Vec3f *a, Vec3f *b);
float vec3_dist_sq(Vec3f *a, Vec3f *b);
float vec3_dist_xz(Vec3f *a, Vec3f *b);
void vec3_set_length(Vec3f *v, float len);
long angle_diff_abs(long a, long b);
float atan2f(float y, float x);
float fabsf(float x);
float njScalor(Vec3f *v);
float njSin(long a);
float njCos(long a);
void njAddVector(Vec3f *a, Vec3f *b);
void njSubVector(Vec3f *a, Vec3f *b);
void njPushMatrix(void *m);
void njPushMatrixEx(void);
void njPopMatrixEx(void);
void njTranslate(void *m, float x, float y, float z);
void njTranslateEx(Vec3f *v);
void njRotateX(void *m, long a);
void njRotateY(void *m, long a);
void njCalcPoint(void *m, Vec3f *v, Vec3f *out);
void njSetTexture(void *texlist);
void njCnkSimpleDrawObject(NjObject *o);
void njCnkSimpleDrawMotion(NjObject *o, void *motion, float frame);
void set_entity_cnk_simple_light(void *e);
void set_area_cnk_light(void);
void nj_control_3d_clear_0x400(void);
void FUN_8c39ec04(void);
void enemy_draw_select_render_state(void);
void entity_draw_simple_motion(void *e);
void entity_draw_easy_motion(void *e);
void entity_draw_ground_shadow(void *e, Vec3f *size);
// @sym 8C122AC8 THeap_heap_alloc
// @sym 8C122B3C THeap_heap_free
// @sym 8C011ECC syMalloc_wrap
// @sym 8C0130AC TObjControl_ctor
// @sym 8C0C26B8 TObjEnemyCustom_ctor
// @sym 8C0C272C TObjEnemyCustom_dtor
// @sym 8C052214 TObjColli_ctor
// @sym 8C052284 TObjColli_dtor
// @sym 8C01C488 TObjMotion_ctor
// @sym 8C01C500 TObjMotion_dtor
// @sym 8C114B30 TMaterialFadeAdditive_ctor
// @sym 8C114B58 TMaterialFadeAdditive_dtor
// @sym 8C1783F4 TMaterialFadeAlpha_ctor
// @sym 8C178424 TMaterialFadeAlpha_dtor
// @sym 8C178484 camera_fade_init
// @sym 8C178490 camera_fade_update
// @sym 8C1784E0 camera_fade_check
// @sym 8C114B94 enemy_fade_start_appear
// @sym 8C1088C4 enemy_play_emerge_effect
// @sym 8C03D954 TBinModel_load_bml
// @sym 8C03DF84 TBinModel_release
// @sym 8C0C72F0 node_point_table_init
// @sym 8C0B8330 TTecRaFoieExplosion_ctor
// @sym 8C0BB108 TTecZarua_create
// @sym 8C0B3EE4 TTecJelin_create
// @sym 8C108A0C TBreakUpMdl_create
// @sym 8C05A388 TObjEnemy_call_init_from_enemy_entry
// @sym 8C0121A0 TObjEnemy_set_battle_params
// @sym 8C054290 entity_register
// @sym 8C0523F4 entity_alloc_collision_spheres
// @sym 8C052480 entity_free_collision_spheres
// @sym 8C053FCC entity_update_collision_spheres
// @sym 8C0C3A38 TObjEnemyCustom_drop_dead_target
// @sym 8C0C2BB4 TObjEnemyCustom_state_wait
// @sym 8C0C348C enemy_acquire_target_player
// @sym 8C04A888 entity_find_nearest_player_in_view
// @sym 8C0477B8 TObjAction_take_physical_damage
// @sym 8C047E80 TObjAction_receive_attack
// @sym 8C048F80 TObjAction_receive_player_attack
// @sym 8C045A00 TObjAction_update_paralysis
// @sym 8C046578 TObjAction_show_miss_text
// @sym 8C09EA34 entity_send_set_entry_cleared
// @sym 8C0129F4 enemy_award_exp_and_request_drop
// @sym 8C01C838 TObjMotion_set_motion
// @sym 8C01C5F0 TObjMotion_advance_motion
// @sym 8C01CF68 TObjMotion_frame_reached
// @sym 8C01CFC0 entity_capture_node_matrices_shared
// @sym 8C04A798 entity_apply_gravity_and_land
// @sym 8C0524DC entity_collide_with_players_and_enemies
// @sym 8C0524FC entity_collide_with_players
// @sym 8C0525E8 entity_collide_with_enemies
// @sym 8C0526D8 entity_collide_with_objects
// @sym 8C044A54 entity_wander_around_home
// @sym 8C044284 entity_turn_toward_destination
// @sym 8C044374 entity_turn_halfway_toward_destination
// @sym 8C044310 entity_turn_toward_direction
// @sym 8C04476C entity_set_velocity_from_angle
// @sym 8C04467C entity_set_xz_velocity_toward
// @sym 8C0447E4 entity_move_with_floor
// @sym 8C044438 entity_is_view_blocked
// @sym 8C052350 entity_find_floor
// @sym 8C04ADF8 entity_rand_float
// @sym 8C05B638 entity_is_alive
// @sym 8C0540E0 get_entity_by_id
// @sym 8C021EF8 get_player_by_id
// @sym 8C0529A4 entity_spheres_collide
// @sym 8C0540C0 collision_hit_list_clear
// @sym 8C011214 csnVector
// @sym 8C011308 csnVectorUnder
// @sym 8C027090 LockOn_offer_object_as_target
// @sym 8C103098 radar_add_marker
// @sym 8C0A2234 camera_quake
// @sym 8C03D67C is_edit_mode
// @sym 8C05FF54 snd_play_se_at_pos
// @sym 8C0600D8 snd_play_se_for_owner
// @sym 8C0A7AE0 TParticleCtrl_spawn_once
// @sym 8C0A7C34 TParticleCtrl_spawn_emitter_rot_flags
// @sym 8C0A7954 TParticleCtrl_set_entry
// @sym 8C0A79B0 TParticleCtrl_set_rotation
// @sym 8C0A796C TParticleCtrl_set_position
// @sym 8C0A75E0 TParticleCtrl_suppress_emission
// @sym 8C03F3E4 vec3_dist_sq_xz_8C03F3E4
// @sym 8C03F3B8 vec3_dist_sq
// @sym 8C03F3FC vec3_dist_xz
// @sym 8C03F41C vec3_set_length
// @sym 8C0C5658 angle_diff_abs
// @sym 8C130718 atan2f
// @sym 8C12CAF8 fabsf
// @sym 8C38B3C0 njScalor
// @sym 8C38BA4C njSin
// @sym 8C399094 njCos
// @sym 8C3CAEA0 njAddVector
// @sym 8C38C630 njSubVector
// @sym 8C397D24 njPushMatrix
// @sym 8C397DA8 njPushMatrixEx
// @sym 8C397C50 njPopMatrixEx
// @sym 8C38F8FC njTranslate
// @sym 8C38F980 njTranslateEx
// @sym 8C38AC68 njRotateX
// @sym 8C38AED0 njRotateY
// @sym 8C3CB1C0 njCalcPoint
// @sym 8C38F718 njSetTexture
// @sym 8C3B7656 njCnkSimpleDrawObject
// @sym 8C3BAD2A njCnkSimpleDrawMotion
// @sym 8C013C58 set_entity_cnk_simple_light
// @sym 8C013E74 set_area_cnk_light
// @sym 8C05BE04 nj_control_3d_clear_0x400
// @sym 8C39EC04 FUN_8c39ec04
// @sym 8C108AC4 enemy_draw_select_render_state
// @sym 8C01CC90 entity_draw_simple_motion
// @sym 8C01CD20 entity_draw_easy_motion
// @sym 8C04AD3C entity_draw_ground_shadow

// ---- données propres ---------------------------------------------------------------------------
static const char gg_class_name[] = "TObjEneMe1GiGue";
static const char gg_shot_class_name[] = "TObjEneMe1GiGue_SHOT";        // classe GC sans nom
static const char gg_missile_class_name[] = "TObjEneMe1GiGueMissile";
static const char gg_barrier_class_name[] = "TObjEneMe1GiGueBarrier";
static const char gg_display_name[] = "Gi Gue";
static const char gg_bml_name[] = "zone167a_gigue.bml";
// ordre du BML GC (descripteur 804E2150 : 3 modèles, 9 motions)
static const char *const gg_model_names[3] = { "gi_gue_all.nj", "gi_gue_missile.nj", "gi_gue_barrier.nj" };
static const char *const gg_motion_names[9] = {
    "damage_gi_gue_all.njm", "fire_gi_gue_all.njm", "missile_gi_gue_all.njm", "move_gi_gue_all.njm",
    "wait_gi_gue_all.njm", "rot_gi_gue_missile.njm", "exp_exp_barrier.njm", "on_on_barrier.njm",
    "redu_redu_barrier.njm" };
static const BmlDesc167a gg_bml = { gg_bml_name, gg_model_names, gg_motion_names, 3, 9 };

// table de motions GC 804E21A8 : 0 attente, 1 marche, 2 missile, 3 tir, 4 recul au sol, 5 recul en vol,
// 6 envol, 7 vol, 8 atterrissage
static GigueMotionDef gg_motions[9] = {
    { 2, 0, 4, 0.7f, 0 }, { 1, 1, 3, 0.7f, 1 }, { 2, 0, 2, 0.6f, 4 }, { 2, 7, 1, 0.6f, 4 },
    { 2, 0, 0, 0.5f, 8 }, { 2, 7, 0, 0.5f, 8 }, { 2, 7, 3, 0.7f, 1 }, { 1, 7, 3, 0.7f, 1 },
    { 2, 0, 3, 0.7f, 1 },
};
// barrière GC 804EDC18 : 0 apparition, 1 maintien, 2 fin
static GigueMotionDef gg_barrier_motions[3] = { { 3, 0, 6, 1.0f, 1 }, { 1, 0, 7, 1.0f, 0 }, { 3, 0, 8, 1.0f, 1 } };
// sphères GC 804E2254 (drapeaux GC 0x8001, 0x0A000002 -> DC 0x10001, 0x14000002, ceux du Nano Dragon DC)
static GigueSphere gg_spheres[2] = {
    { { 0.0f, 15.0f, 0.0f }, 15.0f, 0.0f, 0, 0x10001, { 0.0f, 0.0f, 0.0f }, 0.0f },
    { { 0.0f, 15.0f, 0.0f }, 12.0f, 0.0f, 0, 0x14000002, { 0.0f, 0.0f, 0.0f }, 0.0f },
};
// boîte du missile : GC TNeedleShoot r0 5 puis 1 (802CDBBC), r1 1 ; drapeaux DC de l'aiguille du Gee (phase 154)
static GigueSphere gg_missile_box = { { 0.0f, 0.0f, 0.0f }, 1.0f, 1.0f, 1, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f };
static GigueParams gg_params = { 150.0f, 0.46296296f, 0x300 };   // GC 804E2238

#define GG_DROP_RT 0x37                             // indice GC (phase 202 : tables Ep2 ; avant : 0x0F, Nano Dragon)
#define GG_SE_LAND (EXT167A_SE_GIGUE + 0)           // GC 0x3A345 : fin d'apparition, atterrissage
#define GG_SE_FLY (EXT167A_SE_GIGUE + 1)            // GC 0x3A819 : vol (par propriétaire)
#define GG_SE_DEATH (EXT167A_SE_GIGUE + 2)          // GC 0x3AF1C
#define GG_SE_TAKEOFF (EXT167A_SE_GIGUE + 3)        // GC 0x3A818
#define GG_SE_TECH (EXT167A_SE_GIGUE + 4)           // GC 0x3A344
#define GG_SE_SHOT (EXT167A_SE_GIGUE + 5)           // GC 0x3A820 : charge et départ du tir guidé
#define GG_SE_CHARGE (EXT167A_SE_GIGUE + 6)         // GC 0x3A81D : charge du missile
#define GG_SE_MISSILE (EXT167A_SE_GIGUE + 7)        // GC 0x3A31E
#define GG_SE_BLAST (EXT167A_SE_GIGUE + 8)          // GC 0x3A81F
#define GG_SE_BARRIER (EXT167A_SE_GIGUE + 9)        // GC 0x3A346
#define GG_SE_ROCKET 0x20000                        // GC 0x4002A600 : banque commune 2, entrée 0, sur les deux jeux

#define GG_AIR 0x1000000                            // entity_flags : en vol
#define GG_HIDDEN 0x40000                           // custom : embusqué
#define GG_BARRIER 0x80000                          // custom : barrière levée

static BinModel *gg_model;
static void *gg_breakup;                            // table de points du corps (TBreakUpMdl)
static void *gg_stats, *gg_resist;
static GigueAttack *gg_attack;
static GigueMove *gg_move;
// globales GC 805D2A70..805D2A84
static float gg_missile_speed, gg_shot_speed, gg_shot_accel, gg_shot_accel_step;
static long gg_missile_power, gg_shot_power;
static void *gg_vt[2 + 89];
static void gg_no_confusion(void *e) {}
static void *gg_shot_vt[2 + 15];
static void *gg_missile_vt[2 + 15];
static void *gg_barrier_vt[2 + 15];

typedef long (*GgTest)(void *);
typedef long (*GgFrame)(void *, long);
typedef long (*GgView3)(void *, float, float, float);
typedef void (*GgNode)(void *, long, Vec3f *);
typedef float (*GgRecv)(void *, void *, GigueHit, GigueSphere *);
#define GG_FADE(f, n) ((f).vt[2 + (n)])

static void *gg_dtor(Gigue *e, short del);
static void gg_run_task(Gigue *e);
static void gg_render(Gigue *e);
static const char *gg_get_name(Gigue *e);
static float gg_take_physical_damage(Gigue *e, void *src, float k);
static float gg_receive_attack(Gigue *e, void *src, GigueHit h, GigueSphere *s);
static float gg_receive_player_attack(Gigue *e, void *src, GigueSphere *s);
static long gg_update_paralysis(Gigue *e);
static void gg_nothing(Gigue *e);
static void gg_on_hit(Gigue *e);
static void gg_on_death(Gigue *e);
static void *gg_shot_dtor(GigueShot *t, short del);
static void gg_shot_run_task(GigueShot *t);
static void *gg_missile_dtor(GigueMissile *m, short del);
static void gg_missile_run_task(GigueMissile *m);
static void gg_missile_render(GigueMissile *m);
static void *gg_barrier_dtor(GigueBarrier *b, short del);
static void gg_barrier_run_task(GigueBarrier *b);
static void gg_barrier_render(GigueBarrier *b);

// ---- chargement --------------------------------------------------------------------------------
void ext167a_gigue_load_assets(void) {
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m)
        TBinModel_load_bml(m, 1, &gg_bml, 0, 0, 0);
    gg_model = m;
    if (m && (m->entry == 0 || m->motion == 0 || m->entry[0].object == 0 || m->entry[1].object == 0
              || m->entry[2].object == 0)) {
        TBinModel_release(m, 1);                          // fichier absent ou illisible : pas de Gi Gue
        gg_model = 0;
    }
    if (gg_model == 0)
        return;
    Bp167a bp;
    ext167a_bp_get(&bp);
    gg_stats = bp.stats;
    gg_attack = (GigueAttack *)bp.attack;
    gg_resist = bp.resist;
    gg_move = (GigueMove *)bp.move;
    void *t = syMalloc_wrap(12);
    if (t)
        node_point_table_init(t, gg_model->entry[0].object);
    gg_breakup = t;
    for (long i = 0; i < 2 + 89; i++)
        gg_vt[i] = TObjEnemyCustom_vtable[i];
    gg_vt[2 + 0] = (void *)gg_dtor;
    gg_vt[2 + 1] = (void *)gg_run_task;
    gg_vt[2 + 2] = (void *)gg_render;
    gg_vt[2 + 13] = (void *)gg_get_name;
    gg_vt[2 + 56] = (void *)gg_no_confusion;             // insensible à la confusion, comme la GC (bit 0x10 de l'attribut, testé par inflict_confusion ; phase 498)
    gg_vt[2 + 24] = (void *)gg_take_physical_damage;      // GC 20
    gg_vt[2 + 25] = (void *)gg_receive_attack;            // GC 21
    gg_vt[2 + 26] = (void *)gg_receive_player_attack;     // GC 22
    gg_vt[2 + 45] = (void *)gg_update_paralysis;          // GC 34
    gg_vt[2 + 66] = (void *)gg_nothing;                   // ai_idle (GC 56)
    gg_vt[2 + 67] = (void *)gg_nothing;                   // ai_move (GC 57)
    gg_vt[2 + 68] = (void *)gg_nothing;                   // ai_attack (GC 58)
    gg_vt[2 + 69] = (void *)gg_nothing;                   // on_miss (GC 59)
    gg_vt[2 + 70] = (void *)gg_on_hit;                    // GC 60
    gg_vt[2 + 71] = (void *)gg_on_death;                  // GC 61
    for (long i = 0; i < 2 + 15; i++) {
        gg_shot_vt[i] = TObjColli_vtable[i];
        gg_missile_vt[i] = TObjColli_vtable[i];
        gg_barrier_vt[i] = TObjMotion_vtable[i];
    }
    gg_shot_vt[2 + 0] = (void *)gg_shot_dtor;
    gg_shot_vt[2 + 1] = (void *)gg_shot_run_task;
    gg_missile_vt[2 + 0] = (void *)gg_missile_dtor;
    gg_missile_vt[2 + 1] = (void *)gg_missile_run_task;
    gg_missile_vt[2 + 2] = (void *)gg_missile_render;
    gg_barrier_vt[2 + 0] = (void *)gg_barrier_dtor;
    gg_barrier_vt[2 + 1] = (void *)gg_barrier_run_task;
    gg_barrier_vt[2 + 2] = (void *)gg_barrier_render;
}

void ext167a_gigue_release_assets(void) {
    if (gg_breakup) {
        void **vt = *(void ***)((char *)gg_breakup + 8);  // vptr en +8 (12 octets sur DC)
        ((void *(*)(void *, short))vt[2])(gg_breakup, 1);
        gg_breakup = 0;
    }
    if (gg_model) {
        TBinModel_release(gg_model, 1);
        gg_model = 0;
    }
}

// ---- fonctions d'appui -------------------------------------------------------------------------
// demande de phase (custom bit 0 : demandes bloquées) et demande forcée
static void gg_force_phase(Gigue *e, long p) {
    if (e->phase != p) {
        e->prev_phase = e->phase;
        e->requested_phase = p;
    }
}
static void gg_request_phase(Gigue *e, long p) {
    if (!(e->custom & 1))
        gg_force_phase(e, p);
}

static void gg_play(long id, Vec3f *p) { snd_play_se_at_pos(id, p, 0, 0); }
static void gg_play_owned(Gigue *e, long id) { snd_play_se_for_owner(id, e, &e->pos, 0, 0); }

// particules GC 0x201..0x206 : la table d'effets DC s'arrête à 0x1FF. L'émetteur naît avec un genre DC, puis
// reçoit l'entrée GC convertie ; sans table, le genre DC reste
static const unsigned char gg_dc_kind[6] = { 0xF4, 0xF4, 0xF7, 0xF7, 0xFB, 0xFC };
static void *gg_set_gc_entry(void *c, long gc) {
    if (c && ext167a_particle_table)
        TParticleCtrl_set_entry(c, ext167a_particle_table + (gc - 0x201) * (0x98 / 4));
    return c;
}
static void *gg_particle(Vec3f *p, long gc) {
    return gg_set_gc_entry(TParticleCtrl_spawn_once(p, gg_dc_kind[gc - 0x201]), gc);
}

static void gg_apply_move(Gigue *e) {
    gg_missile_speed = gg_move->f[1];
    gg_shot_speed = gg_move->f[2];
    gg_shot_accel = gg_move->f[3];
    gg_shot_accel_step = gg_move->f[4];
    gg_missile_power = gg_move->i[0];
    gg_shot_power = gg_move->i[1];
    e->barrier_frames = gg_move->i[3] * 30;
    e->attack_frames = gg_move->i[4];
}

static void gg_visible(Gigue *e) { e->entity_flags &= 0xFBFBFFFF; }

// points de tir du corps à l'image courante
static void gg_capture_points(Gigue *e) {
    njPushMatrix(_nj_unit_matrix_);
    njTranslate(0, e->pos.x, e->pos.y + e->sink_y + e->hover, e->pos.z);
    njRotateY(0, e->angle_y);
    entity_capture_node_matrices_shared(e, e->motion_frame);
    njPopMatrixEx();
    ((GgNode)VT167A(e, 76))(e, 0, &e->root_point);
    ((GgNode)VT167A(e, 76))(e, 0x2A, &e->missile_point);
    ((GgNode)VT167A(e, 76))(e, 0x16, &e->shot_point);
}

// vrai si o est dans le secteur d'attaque (distance au plan et angle)
static long gg_angle_to(Gigue *e, Gigue *o, long *diff) {
    Vec3f d = o->pos;
    njSubVector(&d, &e->pos);
    if (d.x * d.x + d.z * d.z > e->view_range * e->view_range)
        return 0;
    *diff = angle_diff_abs(-(long)(atan2f(d.z, d.x) * 65536.0f / 6.283184f) + 0x4000, e->angle_y);
    return 1;
}

// cibles du tir : toutes les entités du secteur, joueurs et ennemis (comme le GC et le laser du Nano Dragon)
static long gg_collect_targets(Gigue *e) {
    e->target_count = 0;
    for (long i = 0; i < num_players + num_enemies; i++) {
        Gigue *o = entity_list[i];
        long a;
        if (e->target_count >= 12 || o == 0 || o == e || (o->entity_flags & 0x6000800))
            continue;
        if (gg_angle_to(e, o, &a) && a <= (e->view_angle >> 1))
            e->targets[e->target_count++] = o->entity_id;
    }
    return e->target_count;
}

// sol sans eau sous le point : poussière possible (drapeau 4 : eau)
static long gg_dry_floor(Gigue *e) {
    GigueCsnHit *h = csnVectorUnder(&e->pos, e->floor_cells, 5);
    return h && !(h->out->mask & 4);
}
static void gg_dust(Gigue *e) {
    if (gg_dry_floor(e))
        TParticleCtrl_spawn_once(&e->pos, 0xF0);
}

// retour au repos, ou barrière selon param4 (jamais deux à la fois)
static void gg_rest_or_barrier(Gigue *e) {
    if ((e->custom & GG_BARRIER) || entity_rand_float(e) > e->barrier_chance)
        gg_request_phase(e, 0);
    else
        gg_request_phase(e, 12);
}

static void gg_wander(Gigue *e, float b) {
    entity_wander_around_home(e, e->walk_speed, 100.0f, b, e->params->turn);
    TObjMotion_advance_motion(e);
    entity_apply_gravity_and_land(e, 0.0f, 0);
}

static void gg_collide_all(Gigue *e) {
    entity_collide_with_players(e);
    entity_collide_with_enemies(e);
    entity_collide_with_objects(e);
}

// secousse quand le joueur 0 est touché (GC 802CADB4, DC nano_drago_quake_on_player_hit)
static void gg_quake(Gigue *e, void *p) {
    if (p == get_player_by_id(0) && e->quake_cooldown < 1) {
        e->quake_cooldown = 30;
        camera_quake(1);
    }
}

static void gg_start_from_sky(Gigue *e) {
    e->prev_pos = e->pos;
    e->entity_flags |= GG_AIR;
    gg_request_phase(e, 14);
    e->target_phase = 1;
    entity_update_collision_spheres(e);
}

// point d'approche : le plus dégagé de trois directions autour du Gi Gue (GC 802CA52C)
static void gg_pick_approach_point(Gigue *e, Vec3f *dir) {
    long a = (long)(atan2f(dir->x, dir->z) * 65536.0f / 6.283184f);
    long best_a = a;
    float best = 0.0f;
    Vec3f v, w;
    v.x = 200.0f;
    v.y = 0.0f;
    v.z = 0.0f;
    njPushMatrix(_nj_unit_matrix_);
    njRotateY(0, a);
    for (long i = 0; i < 3; i++) {
        njCalcPoint(0, &v, &e->fly_point);
        njAddVector(&e->fly_point, &e->center);
        GigueCsnHit *h = csnVector(&e->center, &e->fly_point, -1);
        if (h == 0) {
            njPopMatrixEx();
            return;
        }
        float d = vec3_dist_xz(&e->pos, &h->out->point) - 20.0f;
        if (d > best) {
            best = d;
            best_a = a;
        }
        njRotateY(0, 0x5555);
        a += 0x5555;
    }
    njPopMatrixEx();
    w.x = best;
    w.y = 0.0f;
    w.z = 0.0f;
    njPushMatrix(_nj_unit_matrix_);
    njRotateY(0, best_a);
    njCalcPoint(0, &w, &e->fly_point);
    njAddVector(&e->fly_point, &e->center);
    njPopMatrixEx();
}

// ---- création ----------------------------------------------------------------------------------
static void gg_init(Gigue *e, void *rec) {
    TObjEnemy_call_init_from_enemy_entry(e, rec);
    e->dest = e->pos;
    e->move_from = e->pos;
    e->motion_list = gg_model->motion;
    e->param6 = 0;
    e->phase = 0;                                         // le parent ne la pose pas : reste d'un Gi Gue mort (5), il mourait en naissant
    e->attribute |= 1;                                    // natif (GC : bits 0x11)
    e->param7 = ((GigueRec *)rec)->param7;
    e->model = gg_model->entry[0].object;
    e->texlist = gg_model->entry[0].texlist;
    e->motion_table = gg_motions;
    entity_alloc_collision_spheres(e, gg_spheres, 2);
    e->spheres[1].flags &= ~1;
    e->params = &gg_params;
    TObjEnemy_set_battle_params(e, gg_stats, gg_attack, gg_resist);
    e->view_range = gg_attack->range;
    e->view_angle = gg_attack->angle;
    gg_apply_move(e);
    e->motion_index = 0;
    TObjMotion_set_motion(e, 0);
    e->hp = e->hp_max;
    e->tp = e->tp_max;
    e->prev_hp = e->hp;
    e->center = e->pos;
    if (e->stats)
        e->center.y += e->stats->height * 0.5f;
    entity_register(e);
    e->f_03A8 = 0;
    e->scale = 1.0f;
    e->walk_speed = e->params->walk_speed * e->scale;
    e->spawn = e->pos;
    e->fly_point = e->pos;
    e->barrier_chance = e->param4 + 0.5f;
    e->tech_chance = e->param5 + 0.5f;
    e->start_height = e->param3 + 150.0f;
    if (e->start_height < 0.0f)
        e->start_height = 0.0f;
    if ((long)e->param1 > 0) {
        e->custom |= GG_HIDDEN;
        if (e->param2 < 1.0f)
            e->param2 = 50.0f;
        e->entity_flags |= 0x4040000;
    }
    e->quake_cooldown = 0;
    e->attack_count = 0;
    e->drop_rt = GG_DROP_RT;
    e->sink_y = 0.0f;
    e->f_040C = 0.0f;
    e->shot_count = 0;
    e->target_count = 0;
    e->circle_angle = 0;
    e->walk_distance = 0.0f;
    e->takeoff_timer = 0;
    e->missile_point = e->pos;
    e->shot_point = e->pos;
    e->root_point = e->pos;
    if (e->custom & GG_HIDDEN)
        gg_start_from_sky(e);
    else {
        gg_force_phase(e, 7);                             // comme TObjEnemyCustom_request_appear_phase
        e->custom |= 1;
    }
    entity_find_floor(e, &e->pos, 0);
    e->hover = 0.0f;
    camera_fade_init(&e->fade);
    e->entity_flags |= GG_AIR;
    e->prev_pos = e->pos;
}

void *ext167a_gigue_create(void *rec) {
    if (gg_model == 0)
        return 0;
    void *ctrl = THeap_heap_alloc(obj_heap, 0x20);        // TObjControl, comme la création du Nano Dragon
    if (ctrl)
        TObjControl_ctor(ctrl, tl_04);
    Gigue *e = (Gigue *)THeap_heap_alloc(obj_heap, sizeof(Gigue));
    if (e == 0) {
        if (ctrl)
            ((Gigue *)ctrl)->flags |= 1;
        return 0;
    }
    TObjEnemyCustom_ctor(e, ctrl, (unsigned short)(unsigned long)rec, 0);
    e->vt = gg_vt;
    TMaterialFadeAdditive_ctor(&e->color_fade);
    TMaterialFadeAlpha_ctor(&e->fade);
    e->name = gg_class_name;
    e->size = sizeof(Gigue);
    gg_init(e, rec);
    return e;
}

static void *gg_dtor(Gigue *e, short del) {
    if (e) {
        e->vt = gg_vt;
        entity_free_collision_spheres(e);
        TMaterialFadeAlpha_dtor(&e->fade, -1);
        TMaterialFadeAdditive_dtor(&e->color_fade, -1);
        TObjEnemyCustom_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

// ---- slots : dégâts, statuts ---------------------------------------------------------------------
static const char *gg_get_name(Gigue *e) { return gg_display_name; }
static void gg_nothing(Gigue *e) {}

// barrière levée : « MISS » et riposte au missile
static long gg_barrier_blocks(Gigue *e) {
    if (!(e->custom & GG_BARRIER))
        return 0;
    TObjAction_show_miss_text(e, &e->center);
    gg_force_phase(e, 10);
    return 1;
}
static float gg_take_physical_damage(Gigue *e, void *src, float k) {
    return gg_barrier_blocks(e) ? 0.0f : TObjAction_take_physical_damage(e, src, k);
}
static float gg_receive_attack(Gigue *e, void *src, GigueHit h, GigueSphere *s) {
    return gg_barrier_blocks(e) ? 0.0f : TObjAction_receive_attack(e, src, h, s);
}
static float gg_receive_player_attack(Gigue *e, void *src, GigueSphere *s) {
    return gg_barrier_blocks(e) ? 0.0f : TObjAction_receive_player_attack(e, src, s);
}

static long gg_update_paralysis(Gigue *e) {
    if (TObjAction_update_paralysis(e) == 0)
        return 0;
    if (e->custom & GG_HIDDEN) {
        e->custom &= ~GG_HIDDEN;
        e->pos = e->spawn;
        entity_find_floor(e, &e->pos, 0);
    } else if (e->requested_phase == 7) {
        e->custom &= ~1;
        gg_request_phase(e, 0);
    }
    return 1;
}

static void gg_on_hit(Gigue *e) {
    if (e->phase == 10 || e->phase == 11 || e->phase == 13) {   // pas de recul
        e->prev_hp = e->hp;
        e->entity_flags &= ~0x200;
        return;
    }
    gg_force_phase(e, 4);
    e->prev_phase = e->target_phase;
    e->target_phase = 4;
    e->custom |= 0x10001;
}

static void gg_on_death(Gigue *e) {
    gg_force_phase(e, 5);
    e->prev_phase = e->target_phase;
    e->target_phase = 5;
    e->custom |= 1;
}

// ---- phases -------------------------------------------------------------------------------------
static void gg_detect_player(Gigue *e) {
    float r = e->params->view_range;
    if (e->phase == 0) {
        if (((GgFrame)VT167A(e, 20))(e, 30) == 0)
            return;
        if (entity_find_nearest_player_in_view(e, 0, r) == 0xFFFF)
            return;
        enemy_acquire_target_player(e, r);
        if (e->custom & GG_HIDDEN)
            gg_start_from_sky(e);
        else
            gg_request_phase(e, 1);
    } else if (e->phase == 1) {
        if (entity_find_nearest_player_in_view(e, 0, 50.0f) != 0xFFFF) {
            if (entity_rand_float(e) > e->tech_chance) {
                gg_request_phase(e, 13);
                e->target_phase = 1;
            } else
                gg_request_phase(e, 11);
        } else if (entity_find_nearest_player_in_view(e, 0, r + 50.0f) == 0xFFFF)
            gg_request_phase(e, 0);
    }
}

static void gg_circle_home(Gigue *e, Vec3f *home, float r) {
    if (vec3_dist_sq_xz_8C03F3E4(&e->pos, &e->fly_point) < 400.0f) {
        long a = (long)(entity_rand_float(e) * 65536.0f);
        float d = r * (entity_rand_float(e) + 1.0f) * 0.4f;
        e->fly_point.x = d * njCos(a) + home->x;
        e->fly_point.z = d * njSin(a) + home->z;
    }
    e->dest = e->fly_point;
    entity_turn_toward_destination(e, e->params->turn);
    entity_set_velocity_from_angle(e, e->walk_speed, e->angle_y);
    entity_move_with_floor(e);
}

static void gg_state_idle(Gigue *e) {
    if (e->custom & GG_HIDDEN)
        return;
    switch (e->ai_state) {
    case 0:
        e->motion_index = 1;
        e->ai_state = 1;
        e->timer = 150;
        gg_visible(e);
    case 1:
        TObjMotion_advance_motion(e);
        gg_circle_home(e, &e->spawn, e->param2);
        if (--e->timer < 1) {
            e->motion_index = 0;
            e->ai_state = 2;
            e->timer = 90;
        }
        gg_collide_all(e);
        entity_apply_gravity_and_land(e, 0.0f, 0);
        break;
    case 2:
        TObjMotion_advance_motion(e);
        gg_collide_all(e);
        if (--e->timer < 1)
            e->ai_state = 0;
        break;
    }
}

static void gg_state_search(Gigue *e) {
    long a;
    e->entity_flags &= ~GG_AIR;
    switch (e->ai_state) {
    case 0:
        e->custom &= ~GG_HIDDEN;
        gg_visible(e);
        e->motion_index = 1;
        e->circle_angle = 0;
        if (e->target)
            e->dest = e->target->center;
        e->ai_state = 1;
    case 1:
        TObjMotion_advance_motion(e);
        entity_apply_gravity_and_land(e, 0.0f, 0);
        if (e->target && gg_angle_to(e, e->target, &a) && a < (e->view_angle >> 1)) {
            // deux séries de tirs, puis un vol
            if (++e->attack_count < 3) {
                e->shot_count = 0;
                gg_request_phase(e, 9);
            } else {
                e->attack_count = 0;
                gg_request_phase(e, 13);
            }
            break;
        }
        e->angle_y += e->params->turn >> 1;
        entity_set_velocity_from_angle(e, e->walk_speed, e->angle_y);
        entity_move_with_floor(e);
        e->circle_angle += e->params->turn >> 1;
        if (e->circle_angle > 0x10000) {
            e->walk_distance = 0.0f;
            e->ai_state = 2;
        }
        break;
    case 2:
        gg_wander(e, 50.0f);
        e->walk_distance += e->walk_speed;
        if (e->walk_distance > 100.0f) {
            if (enemy_acquire_target_player(e, e->params->view_range)) {
                e->circle_angle = 0;
                e->ai_state = 1;
            } else
                gg_request_phase(e, 0);
        }
        gg_collide_all(e);
        break;
    }
}

static void gg_state_flinch(Gigue *e) {
    switch (e->ai_state) {
    case 0:
        e->entity_flags &= 0xFFDFFFFF;
        e->motion_index = (e->entity_flags & GG_AIR) ? 5 : 4;
        TParticleCtrl_spawn_once(&e->center, 0xF2);
        e->ai_state = 1;
    case 1:
        TObjMotion_advance_motion(e);
        if (!(e->entity_flags & GG_AIR)) {
            Vec3f p = e->center;
            p.x += e->vel.x;
            p.z += e->vel.z;
            if (!entity_is_view_blocked(e, &p))
                entity_move_with_floor(e);
            else
                e->vel.x = e->vel.z = 0.0f;
            e->vel.x *= 0.5f;
            e->vel.z *= 0.5f;
        }
        entity_apply_gravity_and_land(e, 0.0f, 0);
        entity_collide_with_players_and_enemies(e);
        if (e->motion_flags != 8)
            e->ai_state = -1;
        break;
    case -1: {
        Gigue *k = 0;
        e->entity_flags &= ~0x200;
        e->custom &= ~1;
        e->target_phase = 1;
        // gros coup (plus du quart des PV) : riposte immédiate sur l'attaquant
        if (e->prev_hp - e->hp > (e->prev_hp >> 2) && !(e->entity_flags & 2))
            k = (Gigue *)get_entity_by_id(e->killer_id);
        if (k && (e->entity_flags & GG_AIR) && vec3_dist_sq_xz_8C03F3E4(&e->pos, &k->pos) > 400.0f)
            k = 0;
        if (k) {
            e->target_id = e->killer_id;
            e->requested_phase = 9;
        } else if (e->entity_flags & GG_AIR) {
            gg_request_phase(e, 13);
            e->target_phase = e->prev_phase;
        } else
            gg_request_phase(e, 0);
        e->prev_hp = e->hp;
        break;
    }
    }
}

static void gg_state_dying(Gigue *e) {
    Vec3f p = e->pos;
    p.y += e->hover + 40.0f;
    TBreakUpMdl_create(gg_breakup, 0, e->texlist, &p, e->angle_y);
    enemy_award_exp_and_request_drop(e);
    entity_send_set_entry_cleared(e);
    gg_particle(&p, 0x205);
    gg_particle(&p, 0x206);
    gg_play(GG_SE_DEATH, &p);
    e->flags |= 1;
}

static void gg_state_appear(Gigue *e) {
    switch (e->ai_state) {
    case 0:
        e->custom |= 4;
        e->entity_flags |= 0x4000000;
        e->motion_index = 0;
        enemy_play_emerge_effect(&e->center);
        enemy_fade_start_appear(&e->color_fade);
        e->ai_state = 1;
    case 1:
        TObjMotion_advance_motion(e);
        if (((GgTest)GG_FADE(e->color_fade, 5))(&e->color_fade) == 1) {
            e->ai_state = -1;
            gg_play(GG_SE_LAND, &e->pos);
        }
        entity_collide_with_players_and_enemies(e);
        break;
    case -1:
        e->custom &= ~5;
        e->entity_flags &= ~0x4000000;
        gg_request_phase(e, 0);
        break;
    }
}

// descente commune aux phases 13 et 14 ; vrai quand le sol est atteint et la motion d'atterrissage finie
static long gg_descend(Gigue *e) {
    e->spheres[1].flags |= 1;
    TObjMotion_advance_motion(e);
    e->hover += -2.3f;
    if (e->hover > 0.0f) {
        if (e->motion_index == 7) {
            if (e->hover <= (1.0f / e->default_motion_speed + 40.0f) * 2.3f)
                e->motion_index = 8;
        } else if ((long)e->motion_frame == 20 || (long)e->motion_frame == 40)
            gg_dust(e);
        return 0;
    }
    e->hover = 0.0f;
    e->entity_flags |= 0x800000;
    e->entity_flags &= ~GG_AIR;
    e->vel.y = 0.0f;
    return e->motion_index != 8;
}

static void gg_state_from_sky(Gigue *e) {
    switch (e->ai_state) {
    case 0:
        e->fly_point = e->spawn;
        entity_set_xz_velocity_toward(e, e->pos, e->fly_point, e->walk_speed);
        e->custom &= ~GG_HIDDEN;
        gg_visible(e);
        e->hover = e->start_height;
        e->motion_index = 7;
        e->ai_state = 1;
    case 1:
        if (gg_descend(e)) {
            e->ai_state = -1;
            gg_play(GG_SE_LAND, &e->pos);
        }
        gg_play_owned(e, GG_SE_FLY);
        entity_collide_with_players_and_enemies(e);
        break;
    case -1:
        gg_request_phase(e, 1);
        break;
    }
    entity_apply_gravity_and_land(e, 0.0f, 0);
}

static void gg_fire_shot(Gigue *e, long i);
static void gg_spawn_missile(Gigue *e, Vec3f *to);
static void gg_spawn_barrier(Gigue *e);

// pas d'animation commun des attaques au sol
static void gg_attack_step(Gigue *e) {
    TObjMotion_advance_motion(e);
    entity_apply_gravity_and_land(e, 0.0f, 0);
    entity_collide_with_players_and_enemies(e);
}

static void gg_state_shots(Gigue *e) {
    switch (e->ai_state) {
    case 0: {
        long n = 0;
        gg_visible(e);
        if (!(e->entity_flags & GG_AIR))
            n = gg_collect_targets(e);
        if (n > 0) {
            e->motion_index = 3;
            e->timer = e->attack_frames < 21 ? 20 : e->attack_frames;
            e->ai_state = 1;
        } else if (e->entity_flags & GG_AIR)
            gg_request_phase(e, 13);
        else
            gg_rest_or_barrier(e);
        e->custom &= ~GG_HIDDEN;
        break;
    }
    case 1:
    case 2:
    case 3:
        if (e->ai_state == 1) {
            if (e->motion_frame >= 5.0f) {
                gg_capture_points(e);
                e->ai_state = 2;
            }
        } else if (e->ai_state == 2) {
            gg_play_owned(e, GG_SE_SHOT);
            if (e->motion_frame >= 10.0f) {
                gg_capture_points(e);
                long i = (long)((float)e->target_count * entity_rand_float(e));
                gg_fire_shot(e, i < e->target_count ? i : 0);   // tirage égal à 1 : la première
                e->ai_state = 3;
            }
        }
        gg_attack_step(e);
        if (--e->timer < 1) {
            if (++e->shot_count < 3) {                    // trois tirs par série
                e->ai_state = 0;
                e->motion_frame = 0.0f;
            } else {
                e->timer = 45;
                e->motion_index = 1;
                e->ai_state = 4;
            }
        }
        break;
    case 4:
        gg_wander(e, 100.0f);
        entity_collide_with_players_and_enemies(e);
        if (--e->timer < 1)
            gg_rest_or_barrier(e);
        break;
    }
}

static void gg_state_missile(Gigue *e) {
    switch (e->ai_state) {
    case 0:
        gg_visible(e);
        e->timer = e->attack_frames < 41 ? 40 : e->attack_frames;
        if (!(e->entity_flags & GG_AIR)) {
            e->motion_index = 2;
            e->ai_state = 1;
            TObjMotion_advance_motion(e);
        } else
            gg_request_phase(e, 13);
        e->custom &= ~GG_HIDDEN;
        break;
    case 1:
    case 2:
    case 3:
        if (e->target == 0) {
            e->ai_state = 4;
            break;
        }
        if (e->ai_state == 1) {
            if (e->motion_frame >= 5.0f) {
                gg_capture_points(e);
                e->ai_state = 2;
            }
        } else if (e->ai_state == 2) {
            gg_play_owned(e, GG_SE_CHARGE);
            if (e->motion_frame >= 20.0f) {
                gg_capture_points(e);
                void *c = gg_particle(&e->missile_point, 0x203);
                if (c) {
                    Ang3 r;
                    r.x = 0x4000;
                    r.y = 0;
                    r.z = 0;
                    TParticleCtrl_set_rotation(c, &r);
                }
                gg_spawn_missile(e, &e->target->center);
                gg_play(GG_SE_MISSILE, &e->pos);
                e->ai_state = 3;
            }
        }
        e->dest = e->target->center;
        entity_turn_halfway_toward_destination(e);
        TObjMotion_advance_motion(e);
        if (!(e->entity_flags & GG_AIR))
            entity_apply_gravity_and_land(e, 0.0f, 0);
        entity_collide_with_players_and_enemies(e);
        if (--e->timer < 1)
            e->ai_state = 4;
        break;
    case 4:
        if (e->entity_flags & GG_AIR) {
            e->target_phase = 0;
            gg_request_phase(e, 13);
        } else
            gg_rest_or_barrier(e);
        break;
    }
}

static void gg_state_techniques(Gigue *e) {
    switch (e->ai_state) {
    case 0: {
        long n = 0;
        gg_visible(e);
        if (!(e->entity_flags & GG_AIR))
            n = gg_collect_targets(e);
        if (n > 0) {
            e->ai_state = 1;
            e->motion_index = 3;
        } else if (e->entity_flags & GG_AIR)
            gg_request_phase(e, 13);
        else
            gg_request_phase(e, 0);
        e->custom &= ~GG_HIDDEN;
        break;
    }
    case 1:
    case 2:
    case 3:
        if (e->ai_state == 1) {
            if (e->motion_frame >= 5.0f) {
                gg_capture_points(e);
                gg_particle(&e->shot_point, 0x204);
                e->ai_state = 2;
            }
        } else if (e->ai_state == 2) {
            gg_play(GG_SE_TECH, &e->pos);
            if (e->motion_frame >= 10.0f) {
                gg_capture_points(e);
                e->ai_state = 3;
                TTecZarua_create(e, &e->center, &e->center, gg_move->i[2]);
                TTecJelin_create(e, &e->center, &e->center, gg_move->i[2]);
            }
        }
        gg_attack_step(e);
        if (e->motion_index != 3)
            gg_request_phase(e, 13);
        break;
    }
}

static void gg_state_barrier(Gigue *e) {
    switch (e->ai_state) {
    case 0:
        gg_visible(e);
        e->custom &= ~GG_HIDDEN;
        e->motion_index = 1;
        e->ai_state = 1;
        break;
    case 1:
        gg_spawn_barrier(e);
        e->ai_state = 2;
        e->timer = 45;
        gg_attack_step(e);
        break;
    case 2:
        gg_wander(e, 100.0f);
        entity_collide_with_players_and_enemies(e);
        if (--e->timer < 1)
            gg_request_phase(e, 0);
        break;
    }
}

static void gg_state_fly(Gigue *e) {
    float m;
    switch (e->ai_state) {
    case 0:
        e->entity_flags |= 0x800000;
        e->entity_flags &= ~GG_AIR;
        e->ai_state = 1;
        e->motion_index = 1;
        e->hover = 0.0f;
        e->takeoff_timer = 60;
        gg_visible(e);
        break;
    case 1:                                               // marche une seconde avant l'envol
        e->entity_flags &= ~GG_AIR;
        gg_wander(e, 50.0f);
        if (--e->takeoff_timer < 1) {
            e->ai_state = 2;
            gg_play(GG_SE_TAKEOFF, &e->pos);
            e->entity_flags |= GG_AIR;
            e->entity_flags &= 0xFF7FFFFF;
            enemy_acquire_target_player(e, e->params->view_range);
            if (e->target) {
                Vec3f d = e->pos;
                njSubVector(&d, &e->target->pos);
                gg_pick_approach_point(e, &d);
            } else
                e->fly_point = e->spawn;
            entity_set_xz_velocity_toward(e, e->pos, e->fly_point, e->walk_speed);
        }
        gg_collide_all(e);
        break;
    case 2:                                               // montée
        e->entity_flags &= 0xFF7FFFFF;
        TObjMotion_advance_motion(e);
        entity_set_xz_velocity_toward(e, e->pos, e->fly_point, gg_move->f[0]);
        if (e->motion_index != 6 || e->motion_frame >= 22.0f)
            e->hover += 2.2f;
        entity_collide_with_players_and_enemies(e);
        m = e->motion_frame;
        if (e->motion_index == 1 && m >= 22.0f && m < 22.0f + e->motion_speed)
            gg_dust(e);
        if (e->hover >= 50.0f)
            e->ai_state = 3;
        gg_play_owned(e, GG_SE_FLY);
        break;
    case 3:                                               // vol vers le point d'approche
        TObjMotion_advance_motion(e);
        entity_set_xz_velocity_toward(e, e->pos, e->fly_point, gg_move->f[0]);
        e->vel.y = 0.0f;
        e->prev_pos = e->pos;
        njAddVector(&e->pos, &e->vel);
        m = e->walk_speed + 10.0f;
        if (csnVector(&e->prev_pos, &e->pos, 0x400008E0)) {   // GC 0x88E0 : même masque, bit 15 -> 30
            e->pos = e->prev_pos;
            e->ai_state = 4;
            e->vel.x = e->vel.z = 0.0f;
        } else if (vec3_dist_sq_xz_8C03F3E4(&e->pos, &e->fly_point) <= m * m) {
            e->ai_state = 4;
            e->vel.x = e->vel.z = 0.0f;
        }
        if (TObjMotion_frame_reached(e, 10.0f))
            gg_dust(e);
        entity_update_collision_spheres(e);
        if (e->hover > 15.0f)
            entity_turn_toward_direction(e, e->params->turn << 1, &e->vel);
        gg_play_owned(e, GG_SE_FLY);
        entity_find_floor(e, &e->pos, 0);
        break;
    case 4:                                               // descente
        e->entity_flags &= 0xFF7FFFFF;
        if (gg_descend(e))
            gg_rest_or_barrier(e);
        gg_play_owned(e, GG_SE_FLY);
        gg_collide_all(e);
        entity_apply_gravity_and_land(e, 0.0f, 0);
        break;
    case -1:
        if (e->requested_phase != 4 && e->requested_phase != 5)
            e->hover = 0.0f;
        e->spheres[1].flags &= ~1;
        e->custom &= ~GG_HIDDEN;
        e->attack_count = 0;
        break;
    }
}

// ---- tâche ---------------------------------------------------------------------------------------
static void gg_dispatch_phase(Gigue *e) {
    switch (e->phase) {
    case 0: gg_state_idle(e); break;
    case 1: gg_state_search(e); break;
    case 3: TObjEnemyCustom_state_wait(e); break;
    case 4: gg_state_flinch(e); break;
    case 5: gg_state_dying(e); break;
    case 7: gg_state_appear(e); break;
    case 9: gg_state_shots(e); break;
    case 10: gg_state_missile(e); break;
    case 11: gg_state_techniques(e); break;
    case 12: gg_state_barrier(e); break;
    case 13: gg_state_fly(e); break;
    case 14: gg_state_from_sky(e); break;
    }
}

static void gg_run_task(Gigue *e) {
    if (is_edit_mode() == 1) {
        gg_apply_move(e);
        return;
    }
    e->target = (Gigue *)get_entity_by_id(e->target_id);
    TObjEnemyCustom_drop_dead_target(e);
    gg_detect_player(e);
    if (e->phase != e->requested_phase) {
        if (e->ai_state != -1) {
            e->ai_state = -1;
            gg_dispatch_phase(e);
        }
        e->phase = (short)e->requested_phase;
        e->ai_state = 0;
    }
    gg_dispatch_phase(e);
    if (e->ai_state == -1) {
        gg_dispatch_phase(e);
        e->phase = (short)e->requested_phase;
        e->ai_state = 0;
    }
    e->center = e->pos;
    e->center.y += e->hover + 15.0f;
    e->spheres[0].local.y = e->hover + 25.0f;
    if (!(e->custom & GG_HIDDEN)) {
        LockOn_offer_object_as_target(e);
        radar_add_marker(&e->pos, 0xFFFFA24C, 1, 0);
    }
    if (e->quake_cooldown > 0)
        e->quake_cooldown--;
    e->spheres[0].flags &= ~6;
    e->spheres[0].flags |= e->hover > 5.0f ? 4 : 2;
    camera_fade_update(&e->fade);
    if (vec3_dist_sq_xz_8C03F3E4(&e->pos, &e->prev_pos) > 2500.0f)
        e->pos = e->prev_pos;
    e->prev_pos = e->pos;
}

// ---- rendu ----------------------------------------------------------------------------------------
static void gg_draw_body(Gigue *e, long vis) {
    if (vis == 1)
        entity_draw_simple_motion(e);
    else
        entity_draw_easy_motion(e);
}

static void gg_render(Gigue *e) {
    if (e->entity_flags & 0x2000000)
        return;
    long vis = ((GgView3)VT167A(e, 12))(e, 150.0f, 400.0f, 20.0f);
    if (!vis)
        return;
    long edit = is_edit_mode();
    if (edit != 1 && (e->custom & GG_HIDDEN))
        return;
    saved_nj_control_3d_flag = _nj_control_3d_flag_;
    if (camera_fade_check(&e->fade, &e->center))
        ((Fn167a)GG_FADE(e->fade, 6))(&e->fade);          // begin
    njSetTexture(e->texlist);
    set_entity_cnk_simple_light(e);
    enemy_draw_select_render_state();
    long shadow = 1;
    njPushMatrixEx();
    njTranslate(0, e->pos.x, e->hover + e->pos.y + e->sink_y, e->pos.z);
    njRotateY(0, e->angle_y);
    _nj_control_3d_flag_ &= ~0x400;
    if (edit == 1)
        njCnkSimpleDrawObject(e->model);
    else if (!(e->custom & 4))
        gg_draw_body(e, vis);
    else if (((GgTest)GG_FADE(e->color_fade, 8))(&e->color_fade)) {   // is_active
        ((Fn167a)GG_FADE(e->color_fade, 6))(&e->color_fade);
        gg_draw_body(e, vis);
        ((Fn167a)GG_FADE(e->color_fade, 7))(&e->color_fade);
    } else
        shadow = 0;
    njPopMatrixEx();
    set_area_cnk_light();
    FUN_8c39ec04();
    if (!(e->entity_flags & 0x800) && shadow) {
        Vec3f sz;
        sz.x = sz.y = sz.z = (1.0f - e->hover * 0.01f) * (e->scale * 5.0f);
        entity_draw_ground_shadow(e, &sz);
    }
    ((Fn167a)GG_FADE(e->fade, 7))(&e->fade);              // end
    _nj_control_3d_flag_ = saved_nj_control_3d_flag;
}

// ---- tir guidé -------------------------------------------------------------------------------------
static void *gg_shot_trail(Vec3f *p, Ang3 *r, long gc) {
    return gg_set_gc_entry(TParticleCtrl_spawn_emitter_rot_flags(p, r, gg_dc_kind[gc - 0x201], 2), gc);
}

static void gg_fire_shot(Gigue *e, long i) {
    Gigue *t = (Gigue *)get_entity_by_id(e->targets[i]);
    if (t == 0)
        return;
    GigueShot *s = (GigueShot *)THeap_heap_alloc(obj_heap, sizeof(GigueShot));
    if (s == 0)
        return;
    TObjColli_ctor(s, tl_04);
    s->base.vt = gg_shot_vt;
    s->base.name = gg_shot_class_name;
    s->base.size = sizeof(GigueShot);
    s->target_id = e->targets[i];
    s->shooter_id = e->entity_id;
    s->special = entity_rand_float(e) <= gg_move->f[5];
    Vec3f *from = &e->shot_point;
    s->start = from;
    s->pos = *from;
    s->prev = *from;
    Vec3f v;
    v.x = 0.0f;
    v.y = 0.0f;
    v.z = gg_shot_speed;
    njPushMatrix(_nj_unit_matrix_);
    njRotateY(0, e->angle_y + ((i & 1) ? -0x2000 : 0x2000));
    njCalcPoint(0, &v, &s->dir);
    njPopMatrixEx();
    s->timer = i * 3;
    Vec3f *c = &t->center;
    Ang3 r;
    r.x = 0;
    r.y = (long)(atan2f(c->x - from->x, c->z - from->z) * 65536.0f / 6.283184f) + 0x4000;
    r.z = 0x4000 - (long)(atan2f(c->y - from->y, vec3_dist_xz(c, from)) * 65536.0f / 6.283184f);
    s->trail[0] = gg_shot_trail(from, &r, 0x201);
    s->trail[1] = gg_shot_trail(from, &r, 0x202);
    s->accel = gg_shot_accel;
    if (vec3_dist_sq_xz_8C03F3E4(c, from) < 22500.0f)
        s->accel *= 2.0f;
    s->state = 0;
}

static void *gg_shot_dtor(GigueShot *s, short del) {
    if (s) {
        s->base.vt = gg_shot_vt;
        for (long i = 0; i < 2; i++)
            if (s->trail[i]) {
                ((GigueColli *)s->trail[i])->flags |= 1;
                s->trail[i] = 0;
            }
        TObjColli_dtor(s, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, s);
    }
    return s;
}

static void gg_shot_run_task(GigueShot *s) {
    Gigue *owner = (Gigue *)get_entity_by_id(s->shooter_id);
    if (owner == 0) {
        s->base.flags |= 1;
        return;
    }
    Gigue *t = (Gigue *)get_entity_by_id(s->target_id);
    long i;
    if (s->state == 0) {
        if (--s->timer < 1) {
            s->timer = 0;
            s->pos = *s->start;
            s->state = 1;
            gg_play(GG_SE_SHOT, &s->pos);
        } else
            for (i = 0; i < 2; i++)
                if (s->trail[i])
                    TParticleCtrl_suppress_emission(s->trail[i]);
        return;
    }
    if (++s->timer >= 90) {
        s->base.flags |= 1;
        return;
    }
    if (t) {
        Vec3f d = t->center;
        njSubVector(&d, &s->pos);
        vec3_set_length(&d, s->accel);
        s->accel += gg_shot_accel_step;
        njAddVector(&s->dir, &d);
        vec3_set_length(&s->dir, gg_shot_speed);
    }
    s->prev = s->pos;
    njAddVector(&s->pos, &s->dir);
    for (i = 0; i < 2; i++)
        if (s->trail[i])
            TParticleCtrl_set_position(s->trail[i], &s->pos);
    if (csnVector(&s->prev, &s->pos, -1)) {
        s->base.flags |= 1;
        return;
    }
    if (t == 0 || (t->entity_flags & 0x4000A00)
        || vec3_dist_sq(&s->pos, &t->center) > gg_shot_speed * gg_shot_speed)
        return;
    GigueHit h;
    h.kind = 1;
    h.power = (float)gg_shot_power;
    ((GgRecv)VT167A(t, 25))(t, owner, h, 0);
    if (s->special == 1) {
        h.kind = 0x12;                                    // confusion (slot 56)
        ((GgRecv)VT167A(t, 25))(t, owner, h, 0);
    }
    TParticleCtrl_spawn_once(&t->center, 0x8E);
    if (local_slot == (unsigned long)s->target_id)
        gg_quake(owner, t);
    s->base.flags |= 1;
}

// ---- missile ---------------------------------------------------------------------------------------
static void gg_spawn_missile(Gigue *e, Vec3f *to) {
    GigueMissile *m = (GigueMissile *)THeap_heap_alloc(obj_heap, sizeof(GigueMissile));
    if (m == 0)
        return;
    TObjColli_ctor(m, tl_04);
    m->base.vt = gg_missile_vt;
    m->base.name = gg_missile_class_name;
    m->base.size = sizeof(GigueMissile);
    m->base.entity_flags = 0;
    m->base.room = ((GigueColli *)e)->room;
    m->owner_id = e->entity_id;
    m->f_0122 = 0;
    m->tip = e->missile_point;
    m->prev_tip = m->tip;
    m->base.pos = m->tip;
    Vec3f d = *to;
    njSubVector(&d, &m->tip);
    m->rot_x = (long)(atan2f(fabsf(d.y), fabsf(d.z)) * 65536.0f / 6.283184f);
    m->rot_y = (long)(atan2f(d.x, d.z) * 65536.0f / 6.283184f);
    m->base.angle_y = m->rot_y;
    float len = njScalor(&d);
    if (len != 0.0f) {
        d.x /= len;
        d.y /= len;
        d.z /= len;
    }
    m->dir = d;
    m->speed = gg_missile_speed;
    m->power = (float)gg_missile_power;
    m->travelled = 0.0f;
    m->frame = 0.0f;
    entity_alloc_collision_spheres(m, &gg_missile_box, 1);
    gg_play(GG_SE_ROCKET, &m->tip);
}

static void *gg_missile_dtor(GigueMissile *m, short del) {
    if (m) {
        m->base.vt = gg_missile_vt;
        entity_free_collision_spheres(m);
        TObjColli_dtor(m, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, m);
    }
    return m;
}

// explosion : tous les joueurs à 40 au plus prennent la puissance entière
static void gg_missile_explode(GigueMissile *m, Gigue *owner, Vec3f *at) {
    void *x = THeap_heap_alloc(obj_heap, 0x64);
    if (x)
        TTecRaFoieExplosion_ctor(x, at, 0, tl_07, 40.0f);
    for (long i = 0; i < 4; i++) {
        Gigue *p = (Gigue *)get_player_by_id(i);
        if (p == 0 || vec3_dist_sq_xz_8C03F3E4(&p->pos, at) > 1600.0f)
            continue;
        GigueHit h;
        h.kind = 0;
        h.power = m->power;
        if (((GgRecv)VT167A(p, 25))(p, owner, h, 0) > 0.0f)
            p->entity_flags |= 0x600;                     // gros coup : le joueur est renversé
        gg_play(GG_SE_BLAST, &p->pos);
    }
    m->base.flags |= 1;
}

static void gg_missile_run_task(GigueMissile *m) {
    Gigue *owner = (Gigue *)get_entity_by_id(m->owner_id);
    if (owner == 0) {
        m->base.flags |= 1;
        return;
    }
    m->frame += 1.0f;
    if (m->frame >= 20.0f)
        m->frame -= 20.0f;
    m->prev_tip = m->tip;
    m->tip.x += m->dir.x * m->speed;
    m->tip.y += m->dir.y * m->speed;
    m->tip.z += m->dir.z * m->speed;
    GigueCsnHit *h = csnVector(&m->prev_tip, &m->tip, 0x100);
    if (h) {
        m->tip = h->out->point;
        gg_missile_explode(m, owner, &m->tip);
        return;
    }
    if (m->travelled > 1000.0f) {
        m->base.flags |= 1;
        return;
    }
    m->travelled += m->speed;
    // boîte au milieu du dernier pas, orientée sur le cap
    m->base.pos.x = (m->prev_tip.x + m->tip.x) * 0.5f;
    m->base.pos.y = (m->prev_tip.y + m->tip.y) * 0.5f;
    m->base.pos.z = (m->prev_tip.z + m->tip.z) * 0.5f;
    collision_hit_list_clear();
    for (long i = 0; i < 4; i++) {
        Gigue *p = (Gigue *)get_player_by_id(i);
        if (p && entity_spheres_collide(m, p, 10000.0f) && entity_is_alive(p)) {
            gg_missile_explode(m, owner, &p->pos);
            return;
        }
    }
}

static void gg_missile_render(GigueMissile *m) {
    if (gg_model == 0) {
        m->base.flags |= 1;
        return;
    }
    saved_nj_control_3d_flag = _nj_control_3d_flag_;
    njPushMatrixEx();
    njTranslateEx(&m->tip);
    njRotateY(0, m->rot_y);
    njRotateX(0, m->rot_x);
    njSetTexture(gg_model->entry[1].texlist);
    nj_control_3d_clear_0x400();
    njCnkSimpleDrawMotion(gg_model->entry[1].object, gg_model->motion[5].motion, m->frame);
    FUN_8c39ec04();
    njPopMatrixEx();
    _nj_control_3d_flag_ = saved_nj_control_3d_flag;
}

// ---- barrière --------------------------------------------------------------------------------------
static void gg_spawn_barrier(Gigue *e) {
    GigueBarrier *b = (GigueBarrier *)THeap_heap_alloc(obj_heap, sizeof(GigueBarrier));
    if (b == 0)
        return;
    TObjMotion_ctor(b, e);                                // enfant du Gi Gue : détruite avec lui
    b->base.vt = gg_barrier_vt;
    b->base.name = gg_barrier_class_name;
    b->base.size = sizeof(GigueBarrier);
    b->owner_id = e->entity_id;
    b->f_0136 = 0;
    gg_capture_points(e);
    b->base.pos = e->root_point;
    b->base.angle_y = e->angle_y;
    b->frames = e->barrier_frames;
    e->custom |= GG_BARRIER;
    b->state = 0;
    b->base.model = gg_model->entry[2].object;
    b->base.texlist = gg_model->entry[2].texlist;
    b->motion_table = gg_barrier_motions;
    b->motion_list = gg_model->motion;
    b->motion_index = 0;
    TObjMotion_set_motion(b, 0);
}

static void *gg_barrier_dtor(GigueBarrier *b, short del) {
    if (b) {
        Gigue *e = (Gigue *)get_entity_by_id(b->owner_id);
        b->base.vt = gg_barrier_vt;
        if (e)
            e->custom &= ~GG_BARRIER;
        TObjMotion_dtor(b, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, b);
    }
    return b;
}

static void gg_barrier_run_task(GigueBarrier *b) {
    Gigue *e = (Gigue *)get_entity_by_id(b->owner_id);
    if (e == 0) {
        b->base.flags |= 1;
        return;
    }
    gg_capture_points(e);
    b->base.pos = e->root_point;
    b->base.angle_y = e->angle_y;
    TObjMotion_advance_motion(b);
    b->frames--;
    switch (b->state) {
    case 0:
        if (b->motion_ctrl & 0x10) {                      // motion finie
            b->state = 1;
            b->motion_index = 1;
            gg_play(GG_SE_BARRIER, &b->base.pos);
        }
        break;
    case 1:
        if (b->frames < 1 || e->phase == 9 || e->phase == 10 || e->phase == 11 || e->phase == 4 || e->phase == 5) {
            b->state = 2;
            b->motion_index = 2;
        }
        break;
    case 2:
        if (b->motion_ctrl & 0x10)
            b->base.flags |= 1;
        break;
    }
}

static void gg_barrier_render(GigueBarrier *b) {
    if (gg_model == 0) {
        b->base.flags |= 1;
        return;
    }
    if (((GgView3)VT167A(b, 12))(b, 150.0f, 400.0f, 20.0f) == 0)
        return;
    njPushMatrixEx();
    njTranslateEx(&b->base.pos);
    njRotateY(0, b->base.angle_y);
    njSetTexture(b->base.texlist);
    FUN_8c39ec04();
    entity_draw_simple_motion(b);
    njPopMatrixEx();
}

}
