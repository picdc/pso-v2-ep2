// Phase 213 (docs/dc/331-sinow-zoa.md) : Sinow Zoa et Sinow Zele (type 0xE0) de PSO Ep1&2 GameCube sur le DC.
//
// Réécriture DC de TObjEneMe3SinowZoa / TObjEneMe3SinowZoaReal (GC 80315BF8..8031A59C), d'après l'étude de
// comportement de la phase (faits lus dans PsoV3.dol). Aucun code GC recopié. Sinow Zoa est un cousin de Sinow Beat,
// prouvé octet pour octet sur le DC (decomp/tests/mwshc/units/TObjEneMe3Shinowa.cpp, même parent TObjEneDD_ST) :
// neuf de ses phases sont presque celles de Sinow Beat, qui a servi de modèle pour les appels du jeu.
//
// Objet : TObjEneDD_ST (0x3DC) + champs propres (include/zoa.h), 0x454 octets. Pas de mirage.
// Vtable : copie de celle de TObjEneDD_ST (8C26DB1C, 2 + 110 mots) faite au chargement ; slots propres :
// 0..2, 13 nom, 22 test de touche (GC 21), 37, 69..71, 93 phases, 94, 95, 109 recherche de cible, 110 et 111 édition.
// Phases (numéros GC) : 0 départ, 1 apparition au sol, 2 guet furtif, 3 apparition au plafond, 4 attente au plafond,
// 5 chute, 6 approche, 7 ruée, 8 coup d'épée, 9 saut arrière, 10 disparition, 11 soutien (Zele), 12 téléportation,
// 13 attente, 14 recul, 15 mort, 16 Barta, 17 passer furtif, 18 furtivité perdue.
// Placement : param1 0 sol + furtif, 1 plafond + furtif, 2 sol, 3 et plus plafond ; param2 + 0,3 chance de devenir
// furtif ; param3 + 0,4 chance de technique ; param4 + 0,5 chance de téléportation ; param5 + 0,1 chance de perdre la
// furtivité quand il est touché ; param6 > 0 : Sinow Zele.
// @flags -O4
// @bml213 gsl_seabed01.gsl bm_ene_me3_shinowa_zoa.bml zone213_zoa.bml
// @se213 0x4003A829 0x4003A82A 0x4003A82C 0x4003A82D 0x4003AA2B 0x4003AD2E 0x4003AD2F
#include "include/enemy213.h"
#include "include/zoa.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04;                                       // 8C45C994
extern unsigned long difficulty;                          // 8C480EC0
extern unsigned long _nj_control_3d_flag_;                // 8C58C910
extern unsigned long saved_nj_control_3d_flag;            // 8C480060
extern float online_view_far;                             // 8C2900F4
extern float online_view_near;                            // 8C2900F8
extern float _nj_unit_matrix_[16];                        // 8C411000
extern void *TObjEneDD_ST_vtable[];                       // 8C26DB1C (2 + 110 mots)
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C994 tl_04
// @sym 8C480EC0 difficulty
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C480060 saved_nj_control_3d_flag
// @sym 8C2900F4 online_view_far
// @sym 8C2900F8 online_view_near
// @sym 8C411000 _nj_unit_matrix_
// @sym 8C26DB1C TObjEneDD_ST_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);                    // 8C122AC8
// @sym 8C122AC8 THeap_heap_alloc
void THeap_heap_free(THeap *h, void *p);                              // 8C122B3C
// @sym 8C122B3C THeap_heap_free
void *syMalloc_wrap(unsigned long n);                                 // 8C011ECC
// @sym 8C011ECC syMalloc_wrap
void syFree_operator_delete(void *p);                                 // 8C011ED8
// @sym 8C011ED8 syFree_operator_delete
void *TObjEneDD_ST_ctor(void *o, void *parent);                       // 8C05C01C
// @sym 8C05C01C TObjEneDD_ST_ctor
void *TObjEneDD_ST_dtor(void *o, short del);                          // 8C05C0E0
// @sym 8C05C0E0 TObjEneDD_ST_dtor
void *TMaterialFadeAdditive_ctor(ZoaFade *f);                         // 8C114B30
// @sym 8C114B30 TMaterialFadeAdditive_ctor
void *TMaterialFadeAdditive_dtor(ZoaFade *f, short del);              // 8C114B58
// @sym 8C114B58 TMaterialFadeAdditive_dtor
void enemy_fade_start_appear(ZoaFade *f);                             // 8C114B94
// @sym 8C114B94 enemy_fade_start_appear
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);// 8C03D954
// @sym 8C03D954 TBinModel_load_bml
void TBinModel_release(void *m, long a);                              // 8C03DF84
// @sym 8C03DF84 TBinModel_release
NjObject *object_tree_get_node(NjObject *root, long n);               // 8C03F2CC
// @sym 8C03F2CC object_tree_get_node
void *node_point_table_init_with_motion(void *t, NjObject *o, NjMotion *m, float frame);// 8C0C733C
// @sym 8C0C733C node_point_table_init_with_motion
void *node_point_table_dtor(void *t, short del);                      // 8C0C7400
// @sym 8C0C7400 node_point_table_dtor
void TObjEnemy_call_init_from_enemy_entry(void *e, void *rec);        // 8C05A388
// @sym 8C05A388 TObjEnemy_call_init_from_enemy_entry
void TObjEnemy_init_position(void *e);                                // 8C059FD0
// @sym 8C059FD0 TObjEnemy_init_position
void TObjEnemy_setup_collision_spheres(void *e, ZoaSphere *s, long n);// 8C05B2BC
// @sym 8C05B2BC TObjEnemy_setup_collision_spheres
void TObjEnemy_init_battle_params(void *e, void *s, void *a, void *r);// 8C05BCAC
// @sym 8C05BCAC TObjEnemy_init_battle_params
void TObjEnemy_set_drop_rt_index(void *e, long i);                    // 8C05BC88
// @sym 8C05BC88 TObjEnemy_set_drop_rt_index
void entity_set_attribute_machine(void *e);                           // 8C05B9E8
// @sym 8C05B9E8 entity_set_attribute_machine
void TObjEnemy_set_phase(void *e, long phase);                        // 8C05A200
// @sym 8C05A200 TObjEnemy_set_phase
void TObjEnemy_clear_damage_state(void *e);                           // 8C05A480
// @sym 8C05A480 TObjEnemy_clear_damage_state
void entity_free_collision_spheres(void *e);                          // 8C052480
// @sym 8C052480 entity_free_collision_spheres
void entity_collide_with_players(void *e);                            // 8C0524FC
// @sym 8C0524FC entity_collide_with_players
void entity_collide_with_enemies(void *e);                            // 8C0525E8
// @sym 8C0525E8 entity_collide_with_enemies
void entity_collide_with_objects(void *e);                            // 8C0526D8
// @sym 8C0526D8 entity_collide_with_objects
void entity_set_collision_flags(void *e, long i, unsigned long f);    // 8C0545C8
// @sym 8C0545C8 entity_set_collision_flags
void entity_clear_collision_flags(void *e, long i, unsigned long f);  // 8C0545E8
// @sym 8C0545E8 entity_clear_collision_flags
void TObjEneDD_ST_init_retarget_interval(void *e, long n);            // 8C05C2A0
// @sym 8C05C2A0 TObjEneDD_ST_init_retarget_interval
void TObjEneDD_ST_init_los_check_interval(void *e, long n);           // 8C05C518
// @sym 8C05C518 TObjEneDD_ST_init_los_check_interval
long TObjEneDD_ST_check_target_or_retarget(void *e, float range);     // 8C05C438
// @sym 8C05C438 TObjEneDD_ST_check_target_or_retarget
long TObjEneDD_ST_check_target_visible(void *e);                      // 8C05C54C
// @sym 8C05C54C TObjEneDD_ST_check_target_visible
long TObjEneDD_ST_check_target_visible_or_any(void *e);               // 8C05C638
// @sym 8C05C638 TObjEneDD_ST_check_target_visible_or_any
void TObjEneDD_ST_target_point_from_target(void *e);                  // 8C05C4E0
// @sym 8C05C4E0 TObjEneDD_ST_target_point_from_target
void TObjEneDD_ST_update_target_direction(void *e);                   // 8C05C130
// @sym 8C05C130 TObjEneDD_ST_update_target_direction
void TObjEneDD_ST_turn_toward_target_dir(void *e, long step);         // 8C05C760
// @sym 8C05C760 TObjEneDD_ST_turn_toward_target_dir
long TObjEneDD_ST_find_nearest_target(void *e, float range);          // 8C05C334
// @sym 8C05C334 TObjEneDD_ST_find_nearest_target
long entity_is_alive(void *e);                                        // 8C05B638
// @sym 8C05B638 entity_is_alive
long entity_is_active_target(void *e);                                // 8C05B5B4
// @sym 8C05B5B4 entity_is_active_target
void entity_knock_back_target_kind18(void *e, void *t);               // 8C05B910
// @sym 8C05B910 entity_knock_back_target_kind18
void enemy_set_ai_state(void *e, long s);                             // 8C05A254
// @sym 8C05A254 enemy_set_ai_state
void enemy_on_defeated(void *e);                                      // 8C05A4F0
// @sym 8C05A4F0 enemy_on_defeated
void enemy_enable_obstacle_probe(void *e);                            // 8C05B2A4
// @sym 8C05B2A4 enemy_enable_obstacle_probe
void enemy_disable_obstacle_probe(void *e);                           // 8C05B2B0
// @sym 8C05B2B0 enemy_disable_obstacle_probe
void *enemy_move_probe_to_wall_snap_floor(void *e, float x, float z, float k);// 8C05AFCC
// @sym 8C05AFCC enemy_move_probe_to_wall_snap_floor
void *enemy_move_probe_stop_snap_floor(void *e, float x, float z, float k);// 8C05AE2C
// @sym 8C05AE2C enemy_move_probe_stop_snap_floor
void *enemy_move_slide_update_floor(void *e, float x, float z, float k);// 8C05B194
// @sym 8C05B194 enemy_move_slide_update_floor
void *enemy_move_slide_snap_floor(void *e, float x, float z, float k);// 8C05AF34
// @sym 8C05AF34 enemy_move_slide_snap_floor
void *enemy_turn_and_move_slide_snap_floor(void *e, long step, float k);// 8C05C8DC
// @sym 8C05C8DC enemy_turn_and_move_slide_snap_floor
void LockOn_offer_object_as_target_wrap(void *e);                     // 8C05A464
// @sym 8C05A464 LockOn_offer_object_as_target_wrap
long is_ultimate_difficulty(void);                                    // 8C05BF54
// @sym 8C05BF54 is_ultimate_difficulty
long clamp_technique_level(long l);                                   // 8C05BF74
// @sym 8C05BF74 clamp_technique_level
void TObjMotion_set_motion(void *e, short m);                         // 8C01C838
// @sym 8C01C838 TObjMotion_set_motion
void TObjMotion_advance_motion(void *e);                              // 8C01C5F0
// @sym 8C01C5F0 TObjMotion_advance_motion
long TObjMotion_frame_reached(void *e, float frame);                  // 8C01CF68
// @sym 8C01CF68 TObjMotion_frame_reached
void *csnVector(Vec3f *a, Vec3f *b, long mask);                       // 8C011214
// @sym 8C011214 csnVector
ZoaFloor *csnVectorUnder(Vec3f *p, void *cells, long mask);           // 8C011308
// @sym 8C011308 csnVectorUnder
void *csnVecterUnder(Vec3f *p, long mask);                            // 8C011290
// @sym 8C011290 csnVecterUnder
long scene_find_room_at_position(Vec3f *p);                           // 8C032A58
// @sym 8C032A58 scene_find_room_at_position
long is_edit_mode(void);                                              // 8C03D67C
// @sym 8C03D67C is_edit_mode
long is_online_game(void);                                            // 8C05BE44
// @sym 8C05BE44 is_online_game
long snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);         // 8C05FF54
// @sym 8C05FF54 snd_play_se_at_pos
float entity_rand_float(void *e);                                     // 8C04ADF8
// @sym 8C04ADF8 entity_rand_float
float atan2f(float y, float x);                                       // 8C130718
// @sym 8C130718 atan2f
long angle_approach(long a, long target, long step);                  // 8C0C52F4
// @sym 8C0C52F4 angle_approach
float vec3_normalize_xz(Vec3f *v);                                    // 8C0420DC
// @sym 8C0420DC vec3_normalize_xz
void vec3_rotate_y_and_add(Vec3f *v, Vec3f *add, long angle);         // 8C0424F4
// @sym 8C0424F4 vec3_rotate_y_and_add
float njSin(long a);                                                  // 8C38BA4C
// @sym 8C38BA4C njSin
float njCos(long a);                                                  // 8C399094
// @sym 8C399094 njCos
void *TParticleCtrl_spawn_once(Vec3f *p, long id);                    // 8C0A7AE0
// @sym 8C0A7AE0 TParticleCtrl_spawn_once
void *TParticleCtrl_spawn_counted(Vec3f *p, long id, long delay, long limit);// 8C0A8024
// @sym 8C0A8024 TParticleCtrl_spawn_counted
void enemy_play_warp_in_effect(Vec3f *p);                             // 8C108938
// @sym 8C108938 enemy_play_warp_in_effect
void particle_spawn_f8_at(Vec3f *p, long n);                          // 8C108850
// @sym 8C108850 particle_spawn_f8_at
void spawn_explosion_particles(Vec3f *p);                             // 8C10878C
// @sym 8C10878C spawn_explosion_particles
void TBreakUpMdl_create(void *table, const void *params, void *texlist, Vec3f *pos, long angle);// 8C108A0C
// @sym 8C108A0C TBreakUpMdl_create
void TTecGiBarta_create(void *o, Vec3f *p, long angle, long level);   // 8C0B1E04
// @sym 8C0B1E04 TTecGiBarta_create
void TTecRaBarta_create_cast(void *o, Vec3f *from, Vec3f *to, long level);// 8C0B79E8
// @sym 8C0B79E8 TTecRaBarta_create_cast
void TTecSifta_create(void *o, Vec3f *p, long level);                 // 8C0BAC8C
// @sym 8C0BAC8C TTecSifta_create
void TTecDeband_create(void *o, Vec3f *p, long level);                // 8C0B072C
// @sym 8C0B072C TTecDeband_create
void TTecZarua_create(void *o, Vec3f *from, Vec3f *to, long level);   // 8C0BB108
// @sym 8C0BB108 TTecZarua_create
void TTecJelin_create(void *o, Vec3f *from, Vec3f *to, long level);   // 8C0B3EE4
// @sym 8C0B3EE4 TTecJelin_create
void player_send_unequip_item(void *p, long id);                      // 8C022538
// @sym 8C022538 player_send_unequip_item
void player_get_technique_node_point(void *p, Vec3f *out);            // 8C0246A0
// @sym 8C0246A0 player_get_technique_node_point
void TObjEneDD_set_simple_light(void *e);                             // 8C05BD38
// @sym 8C05BD38 TObjEneDD_set_simple_light
void TObjEneDD_restore_area_light(void *e);                           // 8C05BD44
// @sym 8C05BD44 TObjEneDD_restore_area_light
void nj_control_3d_clear_0x400(void);                                 // 8C05BE04
// @sym 8C05BE04 nj_control_3d_clear_0x400
void enemy_draw_select_render_state(void);                            // 8C108AC4
// @sym 8C108AC4 enemy_draw_select_render_state
void entity_draw_simple_motion(void *e);                              // 8C01CC90
// @sym 8C01CC90 entity_draw_simple_motion
void entity_draw_easy_motion(void *e);                                // 8C01CD20
// @sym 8C01CD20 entity_draw_easy_motion
void FUN_8c39ec04(void);                                              // 8C39EC04
// @sym 8C39EC04 FUN_8c39ec04
void njPushMatrix(void *m);                                           // 8C397D24
// @sym 8C397D24 njPushMatrix
void njPushMatrixEx(void);                                            // 8C397DA8
// @sym 8C397DA8 njPushMatrixEx
void njPopMatrixEx(void);                                             // 8C397C50
// @sym 8C397C50 njPopMatrixEx
void njTranslateEx(Vec3f *v);                                         // 8C38F980
// @sym 8C38F980 njTranslateEx
void njTranslate(void *m, float x, float y, float z);                 // 8C38F8FC
// @sym 8C38F8FC njTranslate
void njRotateY(void *m, long a);                                      // 8C38AED0
// @sym 8C38AED0 njRotateY
void njSetTexture(void *texlist);                                     // 8C38F718
// @sym 8C38F718 njSetTexture
void njCnkSimpleDrawObject(NjObject *o);                              // 8C3B7656
// @sym 8C3B7656 njCnkSimpleDrawObject
void njSetCnkCurrentMotion(NjMotion *m, float frame);                 // 8C3B8838
// @sym 8C3B8838 njSetCnkCurrentMotion
void njCnkMotionTransform(void *m, NjObject *o, long f);              // 8C3B8948
// @sym 8C3B8948 njCnkMotionTransform
void njCalcPoint(void *m, Vec3f *s, Vec3f *d);                        // 8C3CB1C0
// @sym 8C3CB1C0 njCalcPoint
void enemy_camera_calc_point(Vec3f *in, Vec3f *out);                  // 8C05BCA0
// @sym 8C05BCA0 enemy_camera_calc_point
void set_object_node_callback(void (*cb)(void *));                    // 8C0C4AB8
// @sym 8C0C4AB8 set_object_node_callback

// ---- données propres ---------------------------------------------------------------------------
static const char zoa_class_name[] = "TObjEneMe3SinowZoaReal";
// ordre du BML GC (descripteurs 804E9700 et 804E9748 : 1 modèle, 11 motions), relu dans gsl_seabed01.gsl
static const char *const zoa_model_names[1] = { "me3_y_me3.nj" };
static const char *const zoa_motion_names[11] = {
    "t_wait_me3_y_me3.njm", "apper_me3_y_me3.njm", "backstep_me3_y_me3_1.njm", "bareta_me3_y_me3.njm",
    "damage_me3_y_me3.njm", "death_me3_y_me3.njm", "f_attack_me3_y_me3.njm", "sword_me3_y_me3.njm",
    "transform_me3_y_me3_1.njm", "wait_me3_y_me3.njm", "walk_me3_y_me3.njm" };
static const BmlDesc213 zoa_bml = { "zone213_zoa.bml", zoa_model_names, zoa_motion_names, 1, 11 };

// table de motions GC 804E9758 (13 entrées ; kind GC 0x10000 boucle -> DC 1, 0x30000 arrêt -> DC 3) ; les vitesses
// du coup d'épée (7) et du recul (4) viennent de la table de combat de la variante 0
enum { A_CEIL = 0, A_APPEAR = 1, A_GROUND = 2, A_BACKSTEP = 3, A_DAMAGE = 4, A_DEATH = 5, A_RUSH = 6, A_SWORD = 7,
       A_TRANSFORM = 8, A_WAIT = 9, A_WALK = 10, A_BARETA = 11, A_WARP = 12 };
static ZoaMotionDef zoa_motions[13] = {
    { 1, 0, 0.5f, 0x80000000 }, { 3, 1, 0.7f, 0x80000000 }, { 1, 9, 0.5f, 0x80000000 }, { 3, 2, 0.8f, 0 },
    { 3, 4, 0.4f, 0 }, { 3, 5, 0.6f, 0 }, { 3, 6, 0.7f, 0 }, { 3, 7, 1.0f, 0 }, { 3, 8, 1.0f, 0 },
    { 1, 9, 0.5f, 0 }, { 1, 10, 1.1f, 0 }, { 3, 3, 0.7f, 0 }, { 3, 8, 1.0f, 0 },
};
// sphère GC 804E969C (rayon 12, 0x8003) ; DC : bits >= 0x100 décalés d'un rang (0x10003, comme Sinow Beat)
static const ZoaSphere zoa_sphere = { { 0.0f, 0.0f, 0.0f }, 12.0f, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f };
// paramètres de variante GC 804E9680 (225 ; 0 ; 0x600) : ceux de Sinow Beat DC (8C312AB0)
struct ZoaVariant { float search_radius; float f_04; long turn; long f_0C[5]; };
static ZoaVariant zoa_variant = { 225.0f, 0.0f, 0x600, { 0, 0, 0, 0, 0 } };
// éclatement : GC 80475B28, mêmes valeurs que Sinow Beat DC (8C290D58)
struct ZoaBreakUp { long pieces; float f[6]; };
static const ZoaBreakUp zoa_breakup = { 20, { 0.07f, 2.0f, 0.97f, 0.2f, 2.0f, 1.5f } };

#define TARGET_RANGE 200.0f
#define VIEW_DIST 250.0f
#define ZOA_VT 112
#define DROP_ZOA 0x45                               // indices GC (newserv : SINOW_ZOA, SINOW_ZELE)
#define DROP_ZELE 0x46
#define PTCL_DUST 0xF3
#define PTCL_SPLASH 0x49
#define PTCL_SPLASH_2 0xA4
#define PTCL_CLOAK 0x79
#define PTCL_THEFT 0x1D0
#define ARM_SLOT 6                                  // emplacement d'équipement volé par Zele (arme au DC)

static BinModel *zoa_model;
static Bp213 zoa_bp[2];
static TexList zoa_zele_tl;
static void *zoa_vt[2 + ZOA_VT];
static void *zoa_node_points;                       // NodePointTable (12 octets), motion de mort, dernière image
static unsigned long *zoa_node_color[3];
static unsigned long zoa_color_sink[3];
static long zoa_node;                               // rang du nœud dessiné
static Vec3f *zoa_node_out;

typedef long (*ZoaHitTest)(void *, void *, float);
typedef float (*ZoaHit)(void *, void *, float);
typedef void (*ZoaDamage)(void *, void *, float);
typedef long (*ZoaView2)(void *, float, float);
typedef long (*ZoaView3)(void *, float, float, float);
static ZoaHitTest zoa_parent_hit_test;
#define FADE(e, n) ((e)->fade.vt[2 + (n)])
#define MOVE(e) ((ZoaMove *)zoa_bp[(e)->variant].move)

static void *zoa_dtor(Zoa *e, short del);
static void zoa_run_task(Zoa *e);
static void zoa_render(Zoa *e);
static void zoa_nothing(void *e) {}
static long zoa_hit_test(Zoa *e, void *src, float k);
static void zoa_on_hit(Zoa *e);
static void zoa_on_death(Zoa *e);
static void zoa_run_phase(Zoa *e, long phase, long ev);
static void zoa_sphere_height(Zoa *e);
static void zoa_collisions(Zoa *e);
static long zoa_find_target(Zoa *e, float range);
static void zoa_render_edit_mode(Zoa *e);

// ---- chargement --------------------------------------------------------------------------------
static void zoa_motion_rate(long i, float speed) { zoa_motions[i].speed = speed < 0.1f ? 0.1f : speed; }

static const char *zoa_get_name(Zoa *e) { return e->variant ? "Sinow Zele" : "Sinow Zoa"; }

// couleur de matériau du nœud n : le premier morceau de sa liste doit être un matériau avec diffuse
static unsigned long *zoa_color_slot(NjObject *root, long n, long k) {
    NjObject *o = object_tree_get_node(root, n);
    if (o && o->model && o->model->plist) {
        unsigned long t = o->model->plist[0] & 0xFF;
        if (t >= 17 && t <= 23 && (t & 1))                // NJD_CM_D, _DA, _DS, _DAS
            return o->model->plist + 1;
    }
    return &zoa_color_sink[k];
}

void ext213_zoa_load_assets(void) {
    long i;
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m) {
        TBinModel_load_bml(m, 1, &zoa_bml, 0, 0, 0);
        if (m->entry == 0 || m->motion == 0 || m->entry[0].object == 0) {
            TBinModel_release(m, 1);                  // fichier absent ou illisible : pas de Sinow Zoa
            m = 0;
        }
    }
    zoa_model = m;
    zoa_node_points = 0;
    zoa_zele_tl.textures = 0;
    zoa_zele_tl.count = 0;
    if (m == 0)
        return;
    ext213_bp_get(0, &zoa_bp[0]);
    ext213_bp_get(1, &zoa_bp[1]);
    zoa_motion_rate(A_SWORD, ((ZoaMove *)zoa_bp[0].move)->sword_motion);
    zoa_motion_rate(A_DAMAGE, ((ZoaMove *)zoa_bp[0].move)->damage_motion);
    // Zele : copie de la texlist, textures 0 à 2 prises en 3 à 5 (GC 80543FFC)
    TexList *src = m->entry[0].texlist;
    if (src && src->count >= 6) {
        zoa_zele_tl.textures = (TexName *)syMalloc_wrap(src->count * sizeof(TexName));
        if (zoa_zele_tl.textures) {
            zoa_zele_tl.count = src->count;
            for (i = 0; i < (long)src->count; i++)
                zoa_zele_tl.textures[i] = src->textures[i];
            for (i = 0; i < 3; i++)
                zoa_zele_tl.textures[i].texaddr = src->textures[i + 3].texaddr;
        }
    }
    NjObject *root = m->entry[0].object;
    zoa_node_color[0] = zoa_color_slot(root, 9, 0);
    zoa_node_color[1] = zoa_color_slot(root, 13, 1);
    zoa_node_color[2] = zoa_color_slot(root, 38, 2);
    NjMotion *mo = m->motion[zoa_motions[A_DEATH].bml].motion;
    if (mo) {
        void *t = syMalloc_wrap(12);
        if (t)
            zoa_node_points = node_point_table_init_with_motion(t, root, mo, (float)(mo->nb_frame - 1));
    }
    for (i = 0; i < 2 + 110; i++)
        zoa_vt[i] = TObjEneDD_ST_vtable[i];
    zoa_parent_hit_test = (ZoaHitTest)TObjEneDD_ST_vtable[2 + 22];
    zoa_vt[2 + 0] = (void *)zoa_dtor;
    zoa_vt[2 + 1] = (void *)zoa_run_task;
    zoa_vt[2 + 2] = (void *)zoa_render;
    zoa_vt[2 + 13] = (void *)zoa_get_name;               // sans elle, le nom serait celui de la classe parente
    zoa_vt[2 + 22] = (void *)zoa_hit_test;               // GC 21 : toute attaque reçue
    zoa_vt[2 + 37] = (void *)zoa_nothing;                // search_target (GC 26)
    zoa_vt[2 + 69] = (void *)zoa_nothing;                // on_miss (GC 59)
    zoa_vt[2 + 70] = (void *)zoa_on_hit;                 // GC 60
    zoa_vt[2 + 71] = (void *)zoa_on_death;               // GC 61
    zoa_vt[2 + 93] = (void *)zoa_run_phase;              // GC 85 (nul dans la vtable DC du parent)
    zoa_vt[2 + 94] = (void *)zoa_sphere_height;          // GC 86
    zoa_vt[2 + 95] = (void *)zoa_collisions;             // GC 87
    zoa_vt[2 + 109] = (void *)zoa_find_target;           // GC 102
    zoa_vt[2 + 110] = (void *)zoa_nothing;               // GC 112 : réglages en direct, non portés
    zoa_vt[2 + 111] = (void *)zoa_render_edit_mode;      // GC 113
}

void ext213_zoa_release_assets(void) {
    if (zoa_node_points) {
        node_point_table_dtor(zoa_node_points, 1);
        zoa_node_points = 0;
    }
    if (zoa_zele_tl.textures) {
        syFree_operator_delete(zoa_zele_tl.textures);
        zoa_zele_tl.textures = 0;
        zoa_zele_tl.count = 0;
    }
    if (zoa_model) {
        TBinModel_release(zoa_model, 1);
        zoa_model = 0;
    }
}

// ---- fonctions d'appui -------------------------------------------------------------------------
static void zoa_vt_call(Zoa *e, long n) { ((Fn213)e->vt[2 + n])(e); }
static long zoa_land(Zoa *e) { return ((FnL213)e->vt[2 + 108])(e); }     // GC 100
static void zoa_untargetable(Zoa *e) { zoa_vt_call(e, 101); }
static void zoa_targetable(Zoa *e) { zoa_vt_call(e, 102); }
static void zoa_invincible(Zoa *e, long on) { zoa_vt_call(e, on ? 97 : 98); }    // GC 89, 90
static void zoa_update_collisions(Zoa *e) { zoa_vt_call(e, 95); }
static void zoa_update_spheres(Zoa *e) { zoa_vt_call(e, 94); }
static long zoa_motion_done(Zoa *e) { return (e->motion_ctrl & 0x10) != 0; }
static void zoa_play(Zoa *e, long id) { snd_play_se_at_pos(id, &e->pos, 0, 0); }
static void zoa_phase(Zoa *e, long p) { TObjEnemy_set_phase(e, p); }
static float zoa_rand(Zoa *e) { return entity_rand_float(e); }
static long zoa_fade_call(Zoa *e, long n) { return ((FnL213)FADE(e, n))(&e->fade); }

// entrée de phase : motion, phase de retour après un recul, bits 1 et 2 ôtés (comme Sinow Beat DC) puis posés
static void zoa_enter(Zoa *e, long anim, long ai, unsigned long on) {
    e->motion_index = (short)anim;
    enemy_set_ai_state(e, ai);
    e->zoa_flags = (e->zoa_flags & ~(Z_FIRM | Z_HIDDEN)) | on;
    e->step = 0;
    e->counter = 0;
}

static void zoa_face(Zoa *e) {
    TObjEneDD_ST_target_point_from_target(e);
    TObjEneDD_ST_update_target_direction(e);
}
static long zoa_dir_angle(Zoa *e) {
    return (long)(atan2f(e->target_dir.x, e->target_dir.z) * 65536.0f / 6.283184f);
}
static float zoa_facing(Zoa *e) { return e->target_dir.x * njSin(e->angle_y) + e->target_dir.z * njCos(e->angle_y); }
static long zoa_angle_gap(long a, long b) {
    long d = (short)(a - b);
    return d < 0 ? -d : d;
}

// sonde (Sinow Beat DC 8C0D4FE4) : la sphère 0 devient un segment de longueur n dans la direction a
static long zoa_probe(Zoa *e, long a, float n) {
    ZoaSphere *s = e->spheres;
    if (s == 0)
        return 0;
    long saved_angle = e->angle_y;
    unsigned long saved_flags = s->flags;
    float half = n * 0.5f;
    s->local.x = 0.0f;
    s->local.z = half;
    s->r0 = half;
    s->r1 = 8.0f;
    s->shape = 1;
    s->flags = 0x13A01;
    e->angle_y = a;
    entity_collide_with_enemies(e);
    unsigned long hit = s->flags & 0x700000;
    *s = zoa_sphere;
    s->flags = saved_flags;
    e->angle_y = saved_angle;
    return hit != 0;
}

// sol trouvé en p (y + 20) et même salle
static long zoa_floor_ok(Zoa *e, Vec3f *p) {
    Vec3f q = *p;
    q.y += 20.0f;
    if (csnVecterUnder(&q, 0x15) == 0)
        return 0;
    return scene_find_room_at_position(p) == scene_find_room_at_position(&e->pos);
}

// ---- furtivité --------------------------------------------------------------------------------
static void zoa_stealth_on(Zoa *e) {
    e->stealth = 1;
    e->zoa_flags |= Z_NO_LOCK;
    entity_set_collision_flags(e, 0, STEALTH_COLLI);
}

// à l'entrée d'une attaque : un furtif se montre à 0,2 (4 images), le temps de l'action
static void zoa_reveal_start(Zoa *e) {
    if (!e->stealth || e->reveal)
        return;
    e->fade.speed = 0.05f;
    zoa_fade_call(e, 3);                                  // niveau 0
    e->zoa_flags |= Z_REVEALED | Z_NO_LOCK;
    entity_clear_collision_flags(e, 0, STEALTH_COLLI);
    e->reveal = 1;
}
static void zoa_reveal_end(Zoa *e) {
    if (e->reveal == 1 || e->reveal == 2) {
        e->fade.speed = 0.05f;
        e->reveal = 3;
    }
}
static void zoa_reveal_tick(Zoa *e) {
    if (e->reveal == 1) {
        zoa_fade_call(e, 5);
        if (e->fade.level >= 0.2f)
            e->reveal = 2;
    } else if (e->reveal == 3 && zoa_fade_call(e, 4)) {
        e->zoa_flags &= ~Z_REVEALED;
        e->reveal = 0;
        if (e->stealth)
            zoa_stealth_on(e);
    }
}

// GC 80319FD0 : un état subi (paralysie, gel) révèle ; sinon la sphère suit la furtivité
static void zoa_status(Zoa *e) {
    if ((e->entity_flags & STATUS_REVEAL) && (e->stealth || (e->zoa_flags & (Z_REVEALED | Z_FADING)))) {
        zoa_fade_call(e, 2);                              // pleinement visible
        e->zoa_flags &= ~Z_REVEALED;
        e->reveal = 0;
        e->stealth = 0;
        entity_clear_collision_flags(e, 0, STEALTH_COLLI);
        if (e->phase == 17)
            zoa_phase(e, 18);
    } else if (!(e->zoa_flags & (Z_REVEALED | Z_FADING))) {
        if (e->stealth)
            entity_set_collision_flags(e, 0, STEALTH_COLLI);
        else
            entity_clear_collision_flags(e, 0, STEALTH_COLLI);
    }
}

static long zoa_try_lose_stealth(Zoa *e) {
    if (e->stealth && !(zoa_rand(e) > e->stealth_off)) {
        zoa_phase(e, 18);
        return 1;
    }
    return 0;
}

// ---- sol : poussière, éclaboussures ----------------------------------------------------------------
static long zoa_splash(Zoa *e) {                          // GC 803159EC : 1 si l'ennemi est dans l'eau
    Vec3f p = e->pos;
    p.y += 15.0f;
    ZoaFloor *f = csnVectorUnder(&p, e->floor_cells, 0x15);
    if (f == 0 || !(f->attr & 6))
        return 0;
    p.y = f->poly->point.y;
    TParticleCtrl_spawn_once(&p, PTCL_SPLASH);
    TParticleCtrl_spawn_once(&p, PTCL_SPLASH_2);
    return 1;
}
static void zoa_dust(Zoa *e) {                            // GC 80315B58
    if (!zoa_splash(e))
        TParticleCtrl_spawn_once(&e->pos, PTCL_DUST);
}
static void zoa_land_sound(Zoa *e) {
    zoa_play(e, SE_LAND);
    zoa_dust(e);
}
static void zoa_steps(Zoa *e) {                           // GC 80315B9C : images 12 et 28
    if (TObjMotion_frame_reached(e, 12.0f) || TObjMotion_frame_reached(e, 28.0f))
        zoa_splash(e);
}

// ---- création ----------------------------------------------------------------------------------
void *ext213_zoa_create(void *rec) {
    if (zoa_model == 0)
        return 0;
    Zoa *e = (Zoa *)THeap_heap_alloc(obj_heap, sizeof(Zoa));
    if (e == 0)
        return 0;
    TObjEneDD_ST_ctor(e, tl_04);
    e->vt = zoa_vt;
    TMaterialFadeAdditive_ctor(&e->fade);
    e->name = zoa_class_name;
    e->size = sizeof(Zoa);
    TObjEnemy_call_init_from_enemy_entry(e, rec);
    // GC 80319D7C
    float p1 = e->entry_param1;
    e->stealth = p1 < 2.0f;
    e->ground = p1 < 1.0f || (p1 >= 2.0f && p1 < 3.0f);
    e->stealth_on = e->entry_param2 + 0.3f;
    e->tech_chance = e->entry_param3 + 0.4f;
    e->warp_chance = e->entry_param4 + 0.5f;
    e->stealth_off = e->entry_param5 + 0.1f;
    e->variant = e->entry_param6 > 0;
    // GC 8031A2E4
    TObjEnemy_init_position(e);
    e->model = zoa_model->entry[0].object;
    e->texlist = e->variant && zoa_zele_tl.textures ? &zoa_zele_tl : zoa_model->entry[0].texlist;
    TObjEnemy_set_drop_rt_index(e, e->variant ? DROP_ZELE : DROP_ZOA);
    TObjEnemy_setup_collision_spheres(e, (ZoaSphere *)&zoa_sphere, 1);
    e->motion_ctrl = 0;
    e->motion_table = zoa_motions;
    e->motion_list = zoa_model->motion;
    e->motion_index = A_CEIL;
    TObjMotion_set_motion(e, e->motion_index);
    Bp213 *bp = &zoa_bp[e->variant];
    TObjEnemy_init_battle_params(e, bp->stats, bp->attack, bp->resist);
    entity_set_attribute_machine(e);
    e->variant_params = &zoa_variant;
    e->wall_margin = 10.0f;
    TObjEneDD_ST_init_retarget_interval(e, 30);
    TObjEneDD_ST_init_los_check_interval(e, 30);
    e->zoa_flags = 0;
    e->home_y = e->pos.y;
    e->drop_height = 0.0f;
    e->fade_color = 0;
    e->attack_count = 0;
    zoa_fade_call(e, 3);
    e->reveal = 0;
    e->step = 0;
    e->counter = 0;
    e->alpha = 0;
    e->aim = 0;
    e->speed = 0.0f;
    e->root_y = 0.0f;
    e->dot = 0.0f;
    e->cast_point = e->pos;
    e->center = e->pos;
    e->phase = 0;
    zoa_run_phase(e, e->phase, 4);
    return e;
}

static void *zoa_dtor(Zoa *e, short del) {
    if (e) {
        e->vt = zoa_vt;
        entity_free_collision_spheres(e);
        TMaterialFadeAdditive_dtor(&e->fade, -1);
        TObjEneDD_ST_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

// ---- slots simples -----------------------------------------------------------------------------
// GC 21 (toute attaque reçue) : test du parent, puis la furtivité peut tomber ; au guet, il se retourne
static long zoa_hit_test(Zoa *e, void *src, float k) {
    long r = zoa_parent_hit_test ? zoa_parent_hit_test(e, src, k) : 0;
    if (!zoa_try_lose_stealth(e) && e->phase == 2)
        zoa_phase(e, 6);
    return r;
}

static void zoa_on_hit(Zoa *e) {                          // GC 60
    if (!(e->zoa_flags & Z_FIRM)) {
        if (e->phase != 14)
            zoa_phase(e, 14);
        return;
    }
    TObjEnemy_clear_damage_state(e);
    zoa_try_lose_stealth(e);
}

static void zoa_on_death(Zoa *e) {                        // GC 61
    if (e->phase != 15)
        zoa_phase(e, 15);
}

static void zoa_sphere_height(Zoa *e) {                   // GC 86
    if (e->spheres)
        e->spheres->local.y = e->center.y - e->pos.y;
}

static void zoa_collisions(Zoa *e) {                      // GC 87
    zoa_sphere_height(e);
    entity_collide_with_players(e);
    entity_collide_with_enemies(e);
    entity_collide_with_objects(e);
}

static long zoa_find_target(Zoa *e, float range) {        // GC 102
    return TObjEneDD_ST_find_nearest_target(e, range);
}

// GC 8031A144
static void zoa_run_task(Zoa *e) {
    if (is_edit_mode()) {
        zoa_vt_call(e, 110);
        return;
    }
    if (((FnL213)e->vt[2 + 89])(e) != 4)                  // 4 : immobilisé
        zoa_vt_call(e, 91);                               // update_phase
    zoa_reveal_tick(e);
    zoa_status(e);
    e->center = e->pos;
    e->center.y += e->drop_height + 12.0f;
    e->effect_pos = e->center;
    zoa_update_spheres(e);
    if (e->zoa_flags & Z_NO_LOCK)
        e->zoa_flags &= ~Z_NO_LOCK;
    else
        LockOn_offer_object_as_target_wrap(e);
    if (!e->stealth || (e->zoa_flags & (Z_FADING | Z_REVEALED)))
        zoa_vt_call(e, 106);                              // repère radar
}

// ---- attaques ----------------------------------------------------------------------------------
// coup reçu par la cible (slots DC 22, 24, 27 : sphère, dégâts physiques, recul) ; dégâts rendus
static float zoa_strike(Zoa *e) {
    ZoaObj *t = e->target_entity;
    if (!entity_is_active_target(t) || !((ZoaHitTest)t->vt[2 + 22])(t, e, 1.0f))
        return -1.0f;
    float dmg = ((ZoaHit)t->vt[2 + 24])(t, e, 1.0f);
    ((ZoaDamage)t->vt[2 + 27])(t, e, 3.0f);
    return dmg;
}

// Zele : l'arme du joueur de cette console est ôtée (GC : emplacement 6 de +0xD04)
static void zoa_steal(Zoa *e) {
    ZoaObj *t = e->target_entity;
    if (t == 0 || t->entity_id >= 0x1000 || t->player_type != 1)
        return;
    ZoaItem *it = t->equip[ARM_SLOT];
    if (it == 0)
        return;
    player_send_unequip_item(t, it->item_id);
    Vec3f p;
    player_get_technique_node_point(t, &p);
    TParticleCtrl_spawn_once(&p, PTCL_THEFT);
}

// GC 803199FC (slot 103) : coup d'épée aux images 15 et 23
static void zoa_sword_hit(Zoa *e) {
    long second = TObjMotion_frame_reached(e, 23.0f);
    if (!TObjMotion_frame_reached(e, 15.0f) && !second)
        return;
    float dmg = zoa_strike(e);
    if (dmg > 0.0f) {
        if (e->variant)
            zoa_steal(e);
        else if (second && !(zoa_rand(e) > 0.1666f))
            entity_knock_back_target_kind18(e, e->target_entity);
    }
    zoa_play(e, SE_SWORD);
}

// GC 80319988 (slot 104) : ruée possible
static long zoa_can_rush(Zoa *e) {
    if (e->zoa_flags & Z_NO_RUSH)
        return 0;
    if (!(e->target_distance > 50.0f) || !(e->target_distance < 150.0f))
        return 0;
    return !zoa_probe(e, e->angle_y, e->target_distance - 20.0f);
}

static long zoa_can_lunge(Zoa *e) {
    return !(e->target_distance > 25.0f) && !(njCos(0x1E00) > zoa_facing(e));
}

// GC 803195FC : techniques de soutien (Zele)
static void zoa_cast_support(Zoa *e) {
    long l = clamp_technique_level(MOVE(e)->tech_level);
    if (!e->variant)
        return;                                           // GC : Resta, jamais atteint (phase 11 : Zele seulement)
    if (difficulty == 3) {
        TTecSifta_create(e, &e->pos, l);
        TTecDeband_create(e, &e->pos, l);
    } else {
        ZoaObj *t = e->target_entity;
        Vec3f *to = t ? &t->center : &e->center;
        TTecZarua_create(e, &e->center, to, l);
        TTecJelin_create(e, &e->center, to, l);
    }
}

static void zoa_cast_barta(Zoa *e) {
    long l = clamp_technique_level(MOVE(e)->barta_level);
    if (difficulty == 3)
        TTecRaBarta_create_cast(e, &e->cast_point, &e->target_pos, l);
    else
        TTecGiBarta_create(e, &e->cast_point, e->angle_y, l);
}

// GC 80319CFC : hauteur du nœud enfant de la racine, motion courante (Sinow Beat DC)
static float zoa_root_y(Zoa *e) {
    Vec3f p;
    p.x = 0.0f;
    p.y = 0.0f;
    p.z = 0.0f;
    if (e->motion == 0 || e->model == 0)
        return 0.0f;
    njPushMatrix(_nj_unit_matrix_);
    njSetCnkCurrentMotion(e->motion, e->motion_frame);
    njCnkMotionTransform(0, e->model, 0);
    if (e->model->child)
        njCnkMotionTransform(0, e->model->child, 0);
    njCalcPoint(0, &p, &p);
    njPopMatrixEx();
    return p.y;
}

// ---- téléportation (GC 80316EAC) ------------------------------------------------------------------
static long zoa_try_point(Zoa *e, long k) {
    ZoaObj *t = e->target_entity;
    long th = t->angle_y + (k + 1) * 0x4000;
    Vec3f p;
    p.x = t->pos.x + 20.0f * njCos(th);
    p.y = t->pos.y + 5.0f;
    p.z = t->pos.z - 20.0f * njSin(th);
    Vec3f saved = e->pos;
    e->pos = p;
    long hit = zoa_probe(e, th + 0xC000, 40.0f);
    e->pos = saved;
    if (hit || csnVector(&t->center, &p, 0x88E0) || csnVectorUnder(&p, e->floor_cells, 0x15) == 0
        || scene_find_room_at_position(&p) != scene_find_room_at_position(&e->pos))
        return 0;
    e->pos = p;
    e->prev_pos = p;
    e->angle_y = th + 0xC000;                             // face à la cible
    return 1;
}

static void zoa_warp(Zoa *e) {
    long a = (long)(zoa_rand(e) * 3.0f) - 1;
    long b = (long)(zoa_rand(e) * 2.0f) - 1;
    if (b <= a)                                           // comme le GC : a et b peuvent être égaux
        b++;
    long c = -(a + b);
    if (!zoa_try_point(e, a) && !zoa_try_point(e, b))
        zoa_try_point(e, c);
}

// ---- phases -------------------------------------------------------------------------------------
static void zoa_state_start(Zoa *e, long ev) {            // 0
    switch (ev) {
    case 4:
        e->motion_index = e->ground ? A_GROUND : A_CEIL;
        enemy_set_ai_state(e, e->ground ? 1 : 3);
        zoa_untargetable(e);
        e->zoa_flags = (e->zoa_flags & ~(Z_FIRM | Z_FADING | Z_REVEALED)) | Z_HIDDEN;
        if (is_ultimate_difficulty())
            e->zoa_flags &= ~Z_NO_RUSH;
        e->reveal = 0;
        e->pos = e->spawn_pos;
        e->prev_pos = e->spawn_pos;
        e->center = e->spawn_pos;
        e->home_y = e->pos.y;
        e->fade_color = 0;
        e->attack_count = 0;
        e->counter = 0;
        break;
    case 3:
        if (e->counter > 5)
            zoa_phase(e, e->ground ? 1 : 3);
        break;
    case 0:
        if (++e->counter == 1) {
            e->home_y = e->pos.y;
            zoa_land(e);
            e->drop_height = e->home_y - e->pos.y;
        }
        break;
    }
}

static void zoa_state_appear_ground(Zoa *e, long ev) {   // 1
    switch (ev) {
    case 4: {
        zoa_enter(e, A_GROUND, 0, Z_FIRM | Z_FADING);
        enemy_fade_start_appear(&e->fade);
        Vec3f p = e->pos;
        if (e->stealth)
            TParticleCtrl_spawn_counted(&p, PTCL_CLOAK, 0, 15);
        else {
            p.y = e->home_y - 20.0f;
            enemy_play_warp_in_effect(&p);
        }
        break;
    }
    case 3:
        if (zoa_fade_call(e, 5))
            zoa_phase(e, e->stealth ? 2 : 13);
        break;
    case 0:
        if (e->fade.level >= -0.75f)
            TObjMotion_advance_motion(e);
        zoa_land(e);
        break;
    case 5:
        e->zoa_flags &= ~Z_FADING;
        break;
    }
}

static void zoa_state_lurk(Zoa *e, long ev) {             // 2
    switch (ev) {
    case 4:
        zoa_enter(e, A_WAIT, 0xD, 0);
        zoa_targetable(e);
        e->alpha = 0;
        e->dot = 0.0f;
        break;
    case 3:
        if (!zoa_find_target(e, TARGET_RANGE)) {
            if (e->counter > 3600)
                zoa_phase(e, 13);
        } else if (e->target_distance > 40.0f) {
            if (--e->alpha <= 0 && zoa_can_rush(e)) {   // minuterie (GC +0x438)
                e->alpha = 60;
                if (!(zoa_rand(e) > 0.01f))
                    zoa_phase(e, 7);
            }
        } else
            zoa_phase(e, 13);
        break;
    case 0:
        e->counter++;
        TObjMotion_advance_motion(e);
        if (TObjEneDD_ST_check_target_or_retarget(e, TARGET_RANGE)) {
            zoa_face(e);
            e->dot = zoa_facing(e);
            if (e->dot < njCos(0x1000))
                TObjEneDD_ST_turn_toward_target_dir(e, 0x500);
        }
        zoa_land(e);
        zoa_update_collisions(e);
        break;
    }
}

static void zoa_state_appear_ceiling(Zoa *e, long ev) {  // 3
    switch (ev) {
    case 4: {
        zoa_enter(e, A_CEIL, 0, Z_FIRM | Z_HIDDEN | Z_FADING);
        enemy_fade_start_appear(&e->fade);
        Vec3f p = e->pos;
        p.y = e->home_y - 10.0f;
        enemy_play_warp_in_effect(&p);
        break;
    }
    case 3:
        if (zoa_fade_call(e, 5))
            zoa_phase(e, 4);
        break;
    case 5:
        e->zoa_flags &= ~Z_FADING;
        break;
    }
}

static void zoa_spheres_by_height(Zoa *e) {
    zoa_land(e);
    zoa_vt_call(e, e->home_y - e->pos.y > 30.0f ? 103 : 104);     // en l'air, au sol
    zoa_update_collisions(e);
    e->drop_height = e->home_y - e->pos.y;
}

static void zoa_state_ceiling(Zoa *e, long ev) {          // 4 (Sinow Beat DC : state_idle)
    switch (ev) {
    case 4:
        zoa_enter(e, A_CEIL, 5, 0);
        zoa_untargetable(e);
        e->alpha = 0;
        break;
    case 3:
        if (e->counter > 30)
            zoa_phase(e, 5);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->counter == 0) {
            if (TObjEneDD_ST_check_target_or_retarget(e, TARGET_RANGE)) {
                e->counter = 1;
                e->fade_color = 0xFFFF1C00 & 0xFFFFFF;
                e->alpha = 0;
            }
        } else {
            e->counter++;
            e->alpha += 16;
            if (e->alpha > 255)
                e->alpha = 255;
            e->fade_color = (e->fade_color & 0xFFFFFF) | ((unsigned long)e->alpha << 24);
            if (!TObjEneDD_ST_check_target_visible(e)) {
                e->counter = 0;
                e->fade_color = 0;
            }
        }
        zoa_spheres_by_height(e);
        break;
    case 5:
        e->fade_color = 0xFFFF1C00;
        e->drop_height = 0.0f;
        break;
    }
}

static void zoa_state_drop(Zoa *e, long ev) {             // 5 (Sinow Beat DC : state_jump)
    switch (ev) {
    case 4:
        zoa_enter(e, A_APPEAR, 0xD, Z_FIRM);
        zoa_targetable(e);
        e->speed = 0.0f;
        if (entity_is_alive(e->target_entity)) {
            zoa_face(e);
            e->aim = zoa_dir_angle(e);
        } else
            e->aim = e->angle_y;
        break;
    case 3:
        if (e->step == 3)
            zoa_phase(e, 13);
        break;
    case 0:
        switch (e->step) {
        case 0: {
            float y0 = zoa_root_y(e);
            TObjMotion_advance_motion(e);
            e->root_y = zoa_root_y(e);
            e->home_y += y0 - e->root_y;
            e->step = 1;
            break;
        }
        case 1: {
            TObjMotion_advance_motion(e);
            if (e->motion_frame > 29.0f)
                e->motion_frame = 29.0f;
            e->angle_y = angle_approach(e->angle_y, e->aim, 0x800);
            e->speed -= 0.3f;
            if (e->speed < -5.0f)
                e->speed = -5.0f;
            e->home_y += e->speed;
            float y = zoa_root_y(e);
            e->home_y -= y - e->root_y;
            e->root_y = y;
            if (e->home_y < e->pos.y) {
                e->home_y = e->pos.y;
                e->step = 2;
                zoa_land_sound(e);
            }
            break;
        }
        case 2:
            if (zoa_motion_done(e)) {
                e->motion_index = A_WAIT;
                e->step = 3;
                e->home_y = e->pos.y;
            }
            TObjMotion_advance_motion(e);
            break;
        }
        zoa_spheres_by_height(e);
        break;
    case 5:
        e->zoa_flags &= ~Z_FIRM;
        e->drop_height = 0.0f;
        break;
    }
}

static void zoa_state_approach(Zoa *e, long ev) {         // 6
    switch (ev) {
    case 4:
        zoa_enter(e, A_WALK, 6, 0);
        zoa_targetable(e);
        e->target_distance = 300.0f;
        e->speed = MOVE(e)->walk_speed;
        e->dot = 0.0f;
        break;
    case 3: {
        if (e->target_entity == 0) {
            zoa_phase(e, 13);
            break;
        }
        // GC 80319B7C : écart de hauteur, tirage de téléportation ; une demande suivante l'emporte (set_phase DC)
        ZoaObj *t = e->target_entity;
        float dy = t->pos.y - e->pos.y;
        if ((dy >= 20.0f || dy <= -20.0f) && !(zoa_rand(e) > e->warp_chance))
            zoa_phase(e, 12);
        if (zoa_can_lunge(e))
            zoa_phase(e, 8);
        else if (zoa_can_rush(e))
            zoa_phase(e, 7);
        break;
    }
    case 0:
        TObjMotion_advance_motion(e);
        if (TObjEneDD_ST_check_target_or_retarget(e, TARGET_RANGE)) {
            zoa_face(e);
            zoa_steps(e);
            e->dot = zoa_facing(e);
            if (e->dot < njCos(0x1000)) {
                TObjEneDD_ST_turn_toward_target_dir(e, 0x500);
                zoa_land(e);
            } else
                enemy_turn_and_move_slide_snap_floor(e, 0x500, e->speed);
            zoa_update_collisions(e);
        }
        break;
    }
}

static void zoa_state_rush(Zoa *e, long ev) {             // 7 (Sinow Beat DC : state_slash)
    switch (ev) {
    case 4:
        zoa_enter(e, A_RUSH, 6, 0);
        zoa_targetable(e);
        e->zoa_flags |= Z_NO_RUSH;
        e->speed = 0.0f;
        enemy_enable_obstacle_probe(e);
        break;
    case 3:
        if (e->step == 7 || zoa_motion_done(e))
            zoa_phase(e, zoa_land(e) ? 6 : 10);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        switch (e->step) {
        case 0:
            if (e->motion_ctrl & 8)
                e->step = 1;
            zoa_land(e);
            zoa_update_collisions(e);
            break;
        case 1:
            if (TObjEneDD_ST_check_target_visible_or_any(e)) {
                zoa_face(e);
                e->aim = zoa_dir_angle(e);
            } else
                e->aim = e->angle_y;
            e->angle_y = angle_approach(e->angle_y, e->aim, 0x1000);
            if (TObjMotion_frame_reached(e, 10.0f))
                e->step = 2;
            zoa_land(e);
            zoa_update_collisions(e);
            break;
        case 2:
            if (TObjEneDD_ST_check_target_visible_or_any(e))
                zoa_face(e);
            if (e->motion_frame + e->motion_speed >= 14.0f) {
                float k = e->target_distance - 20.0f;
                Vec3f p = e->pos;
                p.x += e->target_dir.x * k;
                p.z += e->target_dir.z * k;
                if (zoa_probe(e, e->angle_y, k) || !zoa_floor_ok(e, &p))
                    e->step = 7;                          // abandon
                else {
                    e->speed = k / 12.857143f;
                    zoa_invincible(e, 1);
                    zoa_play(e, SE_RUSH);
                    e->step = 4;
                    if (e->stealth) {
                        zoa_reveal_start(e);
                        e->step = 3;
                    }
                }
            }
            zoa_land(e);
            zoa_update_collisions(e);
            break;
        case 3:                                           // se montre pendant le bond
            if (e->reveal == 2)
                e->step = 4;
        case 4:
            if (e->motion_frame + e->motion_speed >= 23.0f) {
                zoa_invincible(e, 0);
                zoa_land_sound(e);
                e->step = 6;
                if (e->reveal) {
                    zoa_reveal_end(e);
                    e->step = 5;
                }
            }
            enemy_move_slide_update_floor(e, e->target_dir.x, e->target_dir.z, e->speed);
            zoa_update_spheres(e);
            break;
        case 5:                                           // redevient furtif (après l'image 15, fondu sortant fini)
        case 6:
            if (TObjMotion_frame_reached(e, 25.0f)) {
                zoa_strike(e);
                zoa_play(e, SE_SWORD);
            }
            e->speed *= 0.85f;
            enemy_move_slide_snap_floor(e, e->target_dir.x, e->target_dir.z, e->speed);
            zoa_update_collisions(e);
            if (e->step == 5 && e->reveal == 0)
                e->step = 6;
            break;
        }
        break;
    case 5:
        e->home_y = e->pos.y;
        e->drop_height = 0.0f;
        zoa_invincible(e, 0);
        enemy_disable_obstacle_probe(e);
        zoa_reveal_end(e);
        break;
    }
}

// fin d'une attaque révélée : attente du fondu sortant (sous-étape « fade »), puis sous-étape « then »
static void zoa_unreveal_then(Zoa *e, long fade, long then) {
    if (e->reveal) {
        zoa_reveal_end(e);
        e->step = fade;
    } else
        e->step = then;
}

static void zoa_end_attack(Zoa *e) {                      // GC 80315BF8 (slot 105 du réel)
    e->attack_count++;
    if (e->attack_count > 1 || zoa_rand(e) < 0.5f)
        zoa_phase(e, 9);
    else
        zoa_phase(e, 6);
}

static void zoa_state_sword(Zoa *e, long ev) {            // 8 (Sinow Beat DC : state_lunge)
    switch (ev) {
    case 4:
        zoa_enter(e, A_SWORD, 0xC, 0);
        zoa_targetable(e);
        e->zoa_flags |= Z_NO_RUSH;
        zoa_reveal_start(e);
        break;
    case 3:
        if (e->step == 4) {
            e->zoa_flags |= Z_ATTACKED;
            zoa_end_attack(e);
        }
        break;
    case 0:
        if (e->reveal == 1)                               // GC sous-étape 0 : attend la montée à 0,2
            break;
        TObjMotion_advance_motion(e);
        switch (e->step) {
        case 0:
            zoa_sword_hit(e);
            if (e->motion_frame < 20.0f) {
                if (TObjEneDD_ST_check_target_visible_or_any(e)) {
                    zoa_face(e);
                    e->aim = zoa_dir_angle(e);
                } else
                    e->aim = e->angle_y;
                e->angle_y = angle_approach(e->angle_y, e->aim, 0x300);
                e->target_dir.x = njSin(e->angle_y);
                e->target_dir.z = njCos(e->angle_y);
            }
            zoa_steps(e);
            if (e->motion_frame >= 0.0f && e->motion_frame <= 5.0f)
                enemy_move_probe_stop_snap_floor(e, e->target_dir.x, e->target_dir.z, MOVE(e)->sword_step);
            else
                zoa_land(e);
            if (zoa_motion_done(e)) {
                e->step = 2;
                e->counter = 0;
            }
            break;
        case 2:
            if (++e->counter > MOVE(e)->hold_frames)
                zoa_unreveal_then(e, 3, 4);
            zoa_land(e);
            break;
        case 3:
            if (e->reveal == 0)
                e->step = 4;
            zoa_land(e);
            break;
        }
        zoa_update_collisions(e);
        break;
    case 5:
        zoa_reveal_end(e);
        break;
    }
}

static void zoa_state_back_hop(Zoa *e, long ev) {         // 9 (Sinow Beat DC : state_back_hop)
    switch (ev) {
    case 4:
        zoa_enter(e, A_BACKSTEP, 6, 0);
        zoa_targetable(e);
        e->attack_count = 0;
        e->step = 3;
        if (zoa_find_target(e, TARGET_RANGE)) {
            zoa_face(e);
            e->aim = zoa_dir_angle(e);
            if (!zoa_probe(e, e->aim + 0x8000, 80.0f)) {
                e->target_dir.x *= -1.0f;
                e->target_dir.z *= -1.0f;
                e->step = 0;
                e->speed = 7.111111f;
            }
        }
        enemy_enable_obstacle_probe(e);
        break;
    case 3:
        if (e->step != 3)
            break;
        if (!e->stealth && !(zoa_rand(e) > e->stealth_on))
            zoa_phase(e, 17);
        else if (!(zoa_rand(e) > e->tech_chance))
            zoa_phase(e, e->variant && !(zoa_rand(e) > MOVE(e)->support_chance) ? 11 : 16);
        else
            zoa_phase(e, !(zoa_rand(e) > e->warp_chance) ? 12 : 6);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        switch (e->step) {
        case 0:
            e->angle_y = angle_approach(e->angle_y, e->aim, 0x31C7);
            if (e->motion_frame + e->motion_speed >= 15.0f) {
                e->step = 1;
                zoa_invincible(e, 1);
                zoa_play(e, SE_HOP);
            }
            zoa_land(e);
            zoa_update_collisions(e);
            break;
        case 1:
            if (e->motion_frame + e->motion_speed >= 24.0f) {
                e->step = 2;
                zoa_invincible(e, 0);
                zoa_land_sound(e);
            }
            enemy_move_probe_to_wall_snap_floor(e, e->target_dir.x, e->target_dir.z, e->speed);
            zoa_update_spheres(e);
            break;
        case 2:
            if (zoa_motion_done(e))
                e->step = 3;
            zoa_land(e);
            zoa_update_collisions(e);
            break;
        }
        break;
    case 5:
        zoa_invincible(e, 0);
        enemy_disable_obstacle_probe(e);
        break;
    }
}

static void zoa_state_vanish(Zoa *e, long ev) {           // 10 (Sinow Beat DC : state_fade_out_to_spawn)
    switch (ev) {
    case 4:
        zoa_enter(e, A_TRANSFORM, 6, Z_FADING);
        zoa_untargetable(e);
        ((void (*)(ZoaFade *, long))FADE(e, 1))(&e->fade, 30);
        zoa_fade_call(e, 2);
        e->step = 1;
        break;
    case 3:
        if (e->step == 2)
            zoa_phase(e, 0);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->step == 1 && zoa_fade_call(e, 4))
            e->step = 2;
        zoa_land(e);
        break;
    case 5:
        e->zoa_flags &= ~Z_FADING;
        break;
    }
}

static void zoa_state_support(Zoa *e, long ev) {          // 11 (Sinow Beat DC : state_cast_support)
    switch (ev) {
    case 4:
        zoa_enter(e, A_TRANSFORM, 0xB, 0);
        zoa_targetable(e);
        zoa_reveal_start(e);
        break;
    case 3:
        if (e->counter > MOVE(e)->cast_frames)
            zoa_phase(e, 6);
        break;
    case 0:
        if (e->reveal == 1)
            break;
        TObjMotion_advance_motion(e);
        switch (e->step) {
        case 0:
            if (zoa_motion_done(e)) {
                zoa_cast_support(e);
                e->counter = 0;
                if (is_ultimate_difficulty())
                    e->step = 3;
                else
                    zoa_unreveal_then(e, 4, 2);
            }
            break;
        case 2:
            e->counter++;
            break;
        case 3: {
            long l = clamp_technique_level(MOVE(e)->tech_level);
            if (++e->counter == 5)
                TTecSifta_create(e, &e->pos, l);
            else if (e->counter == 10) {
                TTecDeband_create(e, &e->pos, l);
                zoa_unreveal_then(e, 4, 2);
            }
            break;
        }
        case 4:
            e->counter++;
            if (e->reveal == 0)
                e->step = 2;
            break;
        }
        zoa_land(e);
        break;
    case 5:
        zoa_reveal_end(e);
        break;
    }
}

// après une téléportation : technique ou retour au sol
static void zoa_choose_technique(Zoa *e) {
    if (zoa_rand(e) > e->tech_chance)
        zoa_phase(e, 1);
    else
        zoa_phase(e, e->variant && !(zoa_rand(e) > MOVE(e)->support_chance) ? 11 : 16);
}

static void zoa_state_teleport(Zoa *e, long ev) {         // 12
    switch (ev) {
    case 4:
        zoa_enter(e, A_WARP, 0xC, Z_FIRM);
        zoa_untargetable(e);
        break;
    case 3:
        if (e->step == 2) {
            zoa_stealth_on(e);                            // toujours furtif, même si param1 l'interdit
            zoa_choose_technique(e);
        }
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->step == 0) {
            if (zoa_motion_done(e)) {
                e->zoa_flags |= Z_FADING;
                zoa_play(e, SE_CLOAK);
                ((void (*)(ZoaFade *, long))FADE(e, 1))(&e->fade, 30);
                zoa_fade_call(e, 2);
                e->step = 1;
            }
        } else if (e->step == 1 && zoa_fade_call(e, 4)) {
            e->zoa_flags |= Z_HIDDEN;
            if (zoa_find_target(e, TARGET_RANGE) && e->target_entity) {
                zoa_warp(e);
                e->step = 2;
            }
        }
        zoa_land(e);
        break;
    case 5:
        e->zoa_flags &= ~Z_FADING;
        break;
    }
}

static void zoa_state_wait(Zoa *e, long ev) {             // 13 (Sinow Beat DC : state_land)
    switch (ev) {
    case 4:
        zoa_enter(e, A_WAIT, 0xD, 0);
        zoa_untargetable(e);
        e->attack_count = 0;
        break;
    case 3:
        if (TObjEneDD_ST_check_target_or_retarget(e, TARGET_RANGE))
            zoa_phase(e, 6);
        else if (e->counter > 0x59)
            zoa_phase(e, 10);
        break;
    case 0:
        e->counter++;
        TObjMotion_advance_motion(e);
        zoa_land(e);
        break;
    }
}

static void zoa_state_flinch(Zoa *e, long ev) {           // 14 (Sinow Beat DC : state_flinch)
    switch (ev) {
    case 4:
        e->motion_index = A_DAMAGE;
        zoa_play(e, SE_FLINCH);
        TObjMotion_advance_motion(e);
        enemy_enable_obstacle_probe(e);
        break;
    case 3:
        if (zoa_motion_done(e) && !zoa_try_lose_stealth(e))
            zoa_phase(e, e->flinch_return_phase);
        break;
    case 0: {
        TObjMotion_advance_motion(e);
        Vec3f v = e->velocity;
        float s = vec3_normalize_xz(&v);
        enemy_move_probe_to_wall_snap_floor(e, v.x, v.z, s);
        e->velocity.x *= 0.8f;
        e->velocity.z *= 0.8f;
        zoa_update_collisions(e);
        break;
    }
    case 5:
        TObjEnemy_clear_damage_state(e);
        enemy_disable_obstacle_probe(e);
        break;
    }
}

static void zoa_state_dying(Zoa *e, long ev) {            // 15 (Sinow Beat DC : state_dying)
    e->stealth = 0;
    switch (ev) {
    case 4:
        e->motion_index = A_DEATH;
        enemy_on_defeated(e);
        zoa_vt_call(e, 100);                              // plus de sphères (GC 92)
        e->zoa_flags &= ~(Z_FIRM | Z_HIDDEN | Z_REVEALED);
        e->reveal = 0;
        e->step = 0;
        e->counter = 0;
        break;
    case 0:
        switch (e->step) {
        case 0:
            TObjMotion_advance_motion(e);
            if (TObjMotion_frame_reached(e, 18.0f) || TObjMotion_frame_reached(e, 28.0f))
                zoa_play(e, SE_LAND);
            if (zoa_motion_done(e)) {
                e->step = 1;
                e->counter = 0;
                Vec3f p;
                p.x = 0.0f;
                p.y = 10.0f;
                p.z = 20.0f;
                vec3_rotate_y_and_add(&p, &e->pos, e->angle_y);
                particle_spawn_f8_at(&p, 20);
            }
            break;
        case 1:
            if (++e->counter >= 20) {
                e->step = 2;
                e->zoa_flags |= Z_HIDDEN;
                if (zoa_node_points)
                    TBreakUpMdl_create(zoa_node_points, &zoa_breakup, e->texlist, &e->pos, e->angle_y);
                Vec3f p = e->pos;
                p.x += njSin(e->angle_y) * 20.0f;
                p.z += njCos(e->angle_y) * 20.0f;
                spawn_explosion_particles(&p);
                zoa_play(e, SE_BREAK);
            }
            zoa_land(e);
            break;
        case 2:
            e->flags |= 1;
            break;
        }
        break;
    }
}

static void zoa_state_barta(Zoa *e, long ev) {            // 16
    switch (ev) {
    case 4:
        zoa_enter(e, A_WALK, 6, 0);
        zoa_targetable(e);
        e->zoa_flags |= Z_NO_RUSH;
        if (e->target_entity)
            zoa_face(e);
        break;
    case 3:
        if (e->step == 5)
            zoa_phase(e, 6);
        break;
    case 0:
        switch (e->step) {
        case 0:                                           // se tourne sans avancer
            TObjMotion_advance_motion(e);
            if (TObjEneDD_ST_check_target_visible_or_any(e))
                zoa_face(e);
            e->aim = zoa_dir_angle(e);
            e->angle_y = angle_approach(e->angle_y, e->aim, zoa_variant.turn);
            if (zoa_angle_gap(e->angle_y, e->aim) < 0x100) {
                e->motion_index = A_TRANSFORM;
                e->step = 2;
                if (e->stealth) {
                    zoa_reveal_start(e);
                    e->step = 1;
                }
            }
            break;
        case 1:
            if (e->reveal == 2)
                e->step = 2;
            break;
        case 2:
            TObjMotion_advance_motion(e);
            if (TObjMotion_frame_reached(e, 10.0f)) {
                if (TObjEneDD_ST_check_target_visible_or_any(e)) {
                    zoa_face(e);
                    e->aim = zoa_dir_angle(e);
                }
                long cone = ((long *)zoa_bp[e->variant].attack)[3];          // attaque +0x0C, moitié :
                cone = (cone < 0 ? cone + 1 : cone) >> 1;                     // division sans aide d'exécution
                if (e->target_entity && zoa_angle_gap(e->angle_y, e->aim) < cone)
                    zoa_cast_barta(e);
                else {
                    zoa_unreveal_then(e, 4, 5);
                    break;
                }
            }
            if (zoa_motion_done(e)) {
                e->step = 3;
                e->counter = 0;
            }
            break;
        case 3:
            if (++e->counter >= 40)
                zoa_unreveal_then(e, 4, 5);
            break;
        case 4:
            if (e->reveal == 0)
                e->step = 5;
            break;
        }
        zoa_land(e);
        break;
    case 5:
        zoa_reveal_end(e);
        break;
    }
}

static void zoa_state_cloak(Zoa *e, long ev) {            // 17
    switch (ev) {
    case 4:
        zoa_enter(e, A_WARP, 6, Z_FIRM | Z_FADING);
        zoa_targetable(e);
        ((void (*)(ZoaFade *, long))FADE(e, 1))(&e->fade, 30);
        zoa_fade_call(e, 2);
        zoa_play(e, SE_CLOAK);
        break;
    case 3:
        if (e->step == 1 && zoa_fade_call(e, 4)) {
            zoa_stealth_on(e);
            zoa_phase(e, 6);
        }
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (zoa_motion_done(e))
            e->step = 1;
        zoa_land(e);
        break;
    case 5:
        e->zoa_flags &= ~Z_FADING;
        break;
    }
}

static void zoa_state_uncloak(Zoa *e, long ev) {          // 18 (« bareta »)
    switch (ev) {
    case 4:
        zoa_enter(e, A_BARETA, 6, Z_FIRM | Z_FADING);
        zoa_targetable(e);
        ((void (*)(ZoaFade *, long))FADE(e, 1))(&e->fade, 30);
        zoa_fade_call(e, 3);
        e->stealth = 0;
        e->reveal = 0;
        e->zoa_flags &= ~Z_REVEALED;
        entity_clear_collision_flags(e, 0, STEALTH_COLLI);
        break;
    case 3:
        if (e->step == 1 && zoa_fade_call(e, 5))
            zoa_phase(e, 6);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (zoa_motion_done(e))
            e->step = 1;
        zoa_land(e);
        break;
    case 5:
        e->zoa_flags &= ~Z_FADING;
        break;
    }
}

static void zoa_run_phase(Zoa *e, long phase, long ev) {  // GC 803194D4
    switch (phase) {
    case 0: zoa_state_start(e, ev); break;
    case 1: zoa_state_appear_ground(e, ev); break;
    case 2: zoa_state_lurk(e, ev); break;
    case 3: zoa_state_appear_ceiling(e, ev); break;
    case 4: zoa_state_ceiling(e, ev); break;
    case 5: zoa_state_drop(e, ev); break;
    case 6: zoa_state_approach(e, ev); break;
    case 7: zoa_state_rush(e, ev); break;
    case 8: zoa_state_sword(e, ev); break;
    case 9: zoa_state_back_hop(e, ev); break;
    case 10: zoa_state_vanish(e, ev); break;
    case 11: zoa_state_support(e, ev); break;
    case 12: zoa_state_teleport(e, ev); break;
    case 13: zoa_state_wait(e, ev); break;
    case 14: zoa_state_flinch(e, ev); break;
    case 15: zoa_state_dying(e, ev); break;
    case 16: zoa_state_barta(e, ev); break;
    case 17: zoa_state_cloak(e, ev); break;
    case 18: zoa_state_uncloak(e, ev); break;
    }
}

// ---- rendu ----------------------------------------------------------------------------------------
// appelée pour chaque nœud, matrice du nœud en place : relevé du point de lancement (nœud 3)
static void zoa_node_callback(void *node) {
    static Vec3f origin;
    if (zoa_node == 3 && zoa_node_out)
        enemy_camera_calc_point(&origin, zoa_node_out);
    zoa_node++;
}

static void zoa_render(Zoa *e) {                          // GC 80316BC8
    long vis = 0;
    if (is_edit_mode()) {
        zoa_render_edit_mode(e);
        return;
    }
    unsigned long fading = e->zoa_flags & (Z_FADING | Z_REVEALED);
    if (!(e->zoa_flags & Z_HIDDEN) && (!e->stealth || fading)) {
        if (is_online_game())
            vis = ((ZoaView3)e->vt[2 + 12])(e, online_view_near, online_view_far, 15.0f);
        else
            vis = ((ZoaView2)e->vt[2 + 11])(e, VIEW_DIST, 15.0f) != 0;
    }
    if (!vis) {
        e->cast_point = e->center;
        return;
    }
    njSetTexture(e->texlist);
    TObjEneDD_set_simple_light(e);
    saved_nj_control_3d_flag = _nj_control_3d_flag_;
    nj_control_3d_clear_0x400();
    enemy_draw_select_render_state();
    for (long i = 0; i < 3; i++)
        *zoa_node_color[i] = e->fade_color;
    if (fading)
        zoa_fade_call(e, 6);                              // begin_material
    njPushMatrixEx();
    njTranslateEx(&e->pos);
    njTranslate(0, 0.0f, e->drop_height, 0.0f);
    njRotateY(0, e->angle_y);
    zoa_node = 0;
    zoa_node_out = &e->cast_point;
    set_object_node_callback(zoa_node_callback);
    if (vis == 1)
        entity_draw_simple_motion(e);
    else
        entity_draw_easy_motion(e);
    set_object_node_callback(0);
    zoa_node_out = 0;
    njPopMatrixEx();
    if (fading)
        zoa_fade_call(e, 7);                              // end_material
    _nj_control_3d_flag_ = saved_nj_control_3d_flag;
    TObjEneDD_restore_area_light(e);
    FUN_8c39ec04();
}

static void zoa_render_edit_mode(Zoa *e) {
    if (!((ZoaView2)e->vt[2 + 11])(e, VIEW_DIST, 15.0f))
        return;
    enemy_draw_select_render_state();
    njSetTexture(e->texlist);
    njPushMatrixEx();
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    njCnkSimpleDrawObject(e->model);
    njPopMatrixEx();
    FUN_8c39ec04();
}

}
