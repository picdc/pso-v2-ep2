// Phase 174, lot A (docs/dc/288-gol-dragon.md) : boss Gol Dragon (TBoss8Dragon, type 0xCC) de PSO Ep1&2 GameCube sur
// le DC.
//
// Réécriture DC de la classe GC (802F2F30..802FD240, création 802FCE04) : parent DC TObjEneDD_ST, formes du Dragon DC
// (decomp/tests/mwshc/units/TBoss1Dragon.cpp). Neuf par rapport au Dragon : copies du boss, marches et vols qui
// s'effacent, plongeon et sortie du sol, élément tiré à chaque action, deux scripts (avant et après le palier de PV).
// Rien n'est écrit dans les données du Dragon, aucune de ses fonctions n'est appelée.
//
// Omis, parce que rien ne les appelle en jeu sur GC : pilotage par un joueur (étapes 2 et 11, phases 24 à 29, 37, 38),
// phases 1, 7, 9, 10, 14, 16 à 18 et 36, et avec la phase 9 les collisions TBoss8DragonColli (docs/dc/288, § 4).
//
// Vtable : copie de celle de TObjEneDD_ST (8C26DB1C) au chargement ; slots propres : 0 à 3, 13 nom, 53..59,
// 69..71, 93 phases, 94 sphères, 110 et 111 mode édition.
// Étapes d'une phase : 6 choix avant l'envoi, 7 réception, 5 sortie, 4 entrée, 8 puis 0 chaque image, 9 enchaînement.
// @flags -O4
// @bml174 bm_boss8_dragon.bml zone174_goldragon.bml
// @se174 0x4003A801 0x4003A804 0x4003A803 0x4003AD09 0x4003B20B 0x4003AD0C 0x4003AD0D 0x4003AD06 0x4003AD07 0x4003AD0E 0x4003AD0F 0x4003B210 0x4003A315 0x4003A814 0x4003D013
#include "include/enemy174.h"
#include "include/goldragon.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
struct WindowCtrl { char _pad_0000[0x20]; unsigned long block_flags; };
struct LightParams { Vec3f dir, vec; float specular, diffuse, ambient; };
struct DemoCam { char kind, flag; short f_02; float f_04, f_08; };
struct CameraCtrl { char _pad_0000[0x90]; Vec3f eye; char _pad_009C[0xE0 - 0x9C]; GdEnemy *player; };
struct FloorPoly { Vec3f point, normal; };
struct FloorHit { unsigned long attr; FloorPoly *poly; };     // résultat de csnVecterUnder
typedef AttackDesc174 AttackDesc;
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04;                                       // 8C45C994
extern WindowCtrl *window_ctrl;                           // 8C480920
extern GdObj *rader_map_core;                             // 8C4E64D8
extern GdState *map_enemy_states;                         // 8C47F810
extern LightParams light_params_8C428D80;                 // 8C428D80
extern void *light_cnk_simple;                            // 8C428DCC
extern CameraCtrl *camera_ctrl;                           // 8C47F980
extern unsigned long _nj_control_3d_flag_;                // 8C58C910
extern void *TObjEneDD_ST_vtable[];                       // 8C26DB1C (2 + 110 mots)
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C994 tl_04
// @sym 8C480920 window_ctrl
// @sym 8C4E64D8 rader_map_core
// @sym 8C47F810 map_enemy_states
// @sym 8C428D80 light_params_8C428D80
// @sym 8C428DCC light_cnk_simple
// @sym 8C47F980 camera_ctrl
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C26DB1C TObjEneDD_ST_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);                    // 8C122AC8
// @sym 8C122AC8 THeap_heap_alloc
void THeap_heap_free(THeap *h, void *p);                              // 8C122B3C
// @sym 8C122B3C THeap_heap_free
void *syMalloc_wrap(unsigned long n);                                 // 8C011ECC
// @sym 8C011ECC syMalloc_wrap
void *TObject_ctor(void *o, void *parent);                            // 8C0330E4
// @sym 8C0330E4 TObject_ctor
void *TObject_dtor(void *o, short del);                               // 8C03311C
// @sym 8C03311C TObject_dtor
void TObject_run_tasks(void *o);                                      // 8C0331E4
// @sym 8C0331E4 TObject_run_tasks
void TObject_render_nodes(void *o);                                   // 8C0332A4
// @sym 8C0332A4 TObject_render_nodes
void *TObjEneDD_ST_ctor(void *o, void *parent);                       // 8C05C01C
// @sym 8C05C01C TObjEneDD_ST_ctor
void *TObjEneDD_ST_dtor(void *o, short del);                          // 8C05C0E0
// @sym 8C05C0E0 TObjEneDD_ST_dtor
void int_list_clear(void *l);                                         // 8C073534
// @sym 8C073534 int_list_clear
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);// 8C03D954
// @sym 8C03D954 TBinModel_load_bml
void TBinModel_release(void *m, long a);                              // 8C03DF84
// @sym 8C03DF84 TBinModel_release
void TObjEnemy_call_init_from_enemy_entry(void *e, void *rec);        // 8C05A388
// @sym 8C05A388 TObjEnemy_call_init_from_enemy_entry
void enemy_reset_map_state_entry(void *e);                            // 8C05A2F0
// @sym 8C05A2F0 enemy_reset_map_state_entry
void TObjEnemy_init_position(void *e);                                // 8C059FD0
// @sym 8C059FD0 TObjEnemy_init_position
void TObjEnemy_setup_collision_spheres(void *e, GdSphere *s, long n); // 8C05B2BC
// @sym 8C05B2BC TObjEnemy_setup_collision_spheres
void TObjEnemy_init_battle_params(void *e, void *s, void *a, void *r);// 8C05BCAC
// @sym 8C05BCAC TObjEnemy_init_battle_params
void TObjEnemy_reload_battle_params_keep_hp(void *e, void *s, void *a, void *r);// 8C05BCD8
// @sym 8C05BCD8 TObjEnemy_reload_battle_params_keep_hp
void TObjEnemy_set_drop_rt_index(void *e, long i);                    // 8C05BC88
// @sym 8C05BC88 TObjEnemy_set_drop_rt_index
void TObjEnemy_set_phase(void *e, long phase);                        // 8C05A200
// @sym 8C05A200 TObjEnemy_set_phase
void TObjEnemy_save_prev_phase(void *e);                              // 8C05A240
// @sym 8C05A240 TObjEnemy_save_prev_phase
void TObjEnemy_clear_damage_state(void *e);                           // 8C05A480
// @sym 8C05A480 TObjEnemy_clear_damage_state
void entity_set_attribute_native(void *e);                            // 8C05B9C0
// @sym 8C05B9C0 entity_set_attribute_native
void entity_free_collision_spheres(void *e);                          // 8C052480
// @sym 8C052480 entity_free_collision_spheres
void entity_spheres_place_from_offsets(void *e, Vec3f *offs);         // 8C05B33C
// @sym 8C05B33C entity_spheres_place_from_offsets
void collision_sphere_set_high_mask(GdSphere *s);                     // 8C05B538
// @sym 8C05B538 collision_sphere_set_high_mask
void collision_sphere_set_mask_by_height(GdSphere *s, float height);  // 8C05B558
// @sym 8C05B558 collision_sphere_set_mask_by_height
void TObjEneDD_ST_init_retarget_interval(void *e, long n);            // 8C05C2A0
// @sym 8C05C2A0 TObjEneDD_ST_init_retarget_interval
void TObjEneDD_ST_init_los_check_interval(void *e, long n);           // 8C05C518
// @sym 8C05C518 TObjEneDD_ST_init_los_check_interval
long TObjEneDD_ST_check_target_or_retarget(void *e, float range);     // 8C05C438
// @sym 8C05C438 TObjEneDD_ST_check_target_or_retarget
long TObjEneDD_ST_check_target_visible(void *e);                      // 8C05C54C
// @sym 8C05C54C TObjEneDD_ST_check_target_visible
void TObjEneDD_ST_set_target_point(void *e, Vec3f *p);                // 8C05C500
// @sym 8C05C500 TObjEneDD_ST_set_target_point
void TObjEneDD_ST_target_point_from_target(void *e);                  // 8C05C4E0
// @sym 8C05C4E0 TObjEneDD_ST_target_point_from_target
void TObjEneDD_ST_update_target_direction(void *e);                   // 8C05C130
// @sym 8C05C130 TObjEneDD_ST_update_target_direction
long entity_is_alive(void *e);                                        // 8C05B638
// @sym 8C05B638 entity_is_alive
float entity_rand_float(void *e);                                     // 8C04ADF8
// @sym 8C04ADF8 entity_rand_float
void *get_enemy_by_id(unsigned short id);                             // 8C012A14
// @sym 8C012A14 get_enemy_by_id
GdEnemy *get_player_by_id(long id);                                   // 8C021EF8
// @sym 8C021EF8 get_player_by_id
// @sym 8C428D48 local_slot
// @sym 8C45C904 current_floor
#include "include/chief.h"
void enemy_on_defeated(void *e);                                      // 8C05A4F0
// @sym 8C05A4F0 enemy_on_defeated
void entity_send_set_entry_cleared(void *e);                          // 8C09EA34
// @sym 8C09EA34 entity_send_set_entry_cleared
void quest_flag_set_or_send(long flag);                               // 8C177B24
// @sym 8C177B24 quest_flag_set_or_send
// @sym 8C05BE44 is_online_game
// @sym 8C05BE74 boss_is_floor_leader
void enemy_send_state_6x0A(void *e, void *state);                     // 8C012E2C
// @sym 8C012E2C enemy_send_state_6x0A
void send_subcommand_immediate(void *cmd);                            // 8C036C30
// @sym 8C036C30 send_subcommand_immediate
extern void (*ext365_boss_net)(void *cmd);                            // zone190.cpp
void TObjEneDD_ST_set_target_id(void *e, unsigned short id);          // 8C05C1F4
// @sym 8C05C1F4 TObjEneDD_ST_set_target_id
long boss_any_player_in_photon_chain(void);                           // 8C05BE80
// @sym 8C05BE80 boss_any_player_in_photon_chain
void LockOn_offer_object_as_target_wrap(void *e);                     // 8C05A464
// @sym 8C05A464 LockOn_offer_object_as_target_wrap
long radar_add_marker_scaled(Vec3f *p, long color, short kind, short flags, float scale);// 8C103200
// @sym 8C103200 radar_add_marker_scaled
void vec3_scale_distance_from_camera(Vec3f *p, Vec3f *out, float k);  // 8C05BE8C
// @sym 8C05BE8C vec3_scale_distance_from_camera
void enemy_turn_and_move_stop_snap_floor(void *e, long turn, float speed);// 8C05C7C0
// @sym 8C05C7C0 enemy_turn_and_move_stop_snap_floor
void enemy_move_probe_stop_snap_floor(void *e, float dx, float dz, float k);// 8C05AE2C
// @sym 8C05AE2C enemy_move_probe_stop_snap_floor
void enemy_move_probe_stop_update_floor(void *e, float dx, float dz, float k);// 8C05B0F4
// @sym 8C05B0F4 enemy_move_probe_stop_update_floor
FloorHit *csnVecterUnder(Vec3f *p, long mask);                        // 8C011290
// @sym 8C011290 csnVecterUnder
void attack_probe_strike_at_point_listed(void *e, Vec3f *p, AttackDesc *d, void *list);// 8C05B694
// @sym 8C05B694 attack_probe_strike_at_point_listed
void attack_probe_strike2_at_point_listed(void *e, Vec3f *p, AttackDesc *d, void *list);// 8C05B7D4
// @sym 8C05B7D4 attack_probe_strike2_at_point_listed
void attack_probe_strike2_at_owner(void *e, AttackDesc *d);           // 8C05B8A8
// @sym 8C05B8A8 attack_probe_strike2_at_owner
void TObjMotion_set_motion(void *e, short m);                         // 8C01C838
// @sym 8C01C838 TObjMotion_set_motion
void TObjMotion_advance_motion(void *e);                              // 8C01C5F0
// @sym 8C01C5F0 TObjMotion_advance_motion
long TObjMotion_frame_reached(void *e, float frame);                  // 8C01CF68
// @sym 8C01CF68 TObjMotion_frame_reached
long is_edit_mode(void);                                              // 8C03D67C
// @sym 8C03D67C is_edit_mode
void camera_quake(long k);                                            // 8C0A2234
// @sym 8C0A2234 camera_quake
void camera_set_mode(long m);                                         // 8C0A24A8
// @sym 8C0A24A8 camera_set_mode
void camera_restore_player_mode(void);                                // 8C0A2508
// @sym 8C0A2508 camera_restore_player_mode
void camera_set_player_relative_view(Vec3f *at, Vec3f *eye);          // 8C0A7034
// @sym 8C0A7034 camera_set_player_relative_view
void demo_camera_set_params(DemoCam *p, long fov);                    // 8C0A5764
// @sym 8C0A5764 demo_camera_set_params
void demo_camera_set_origin(Vec3f *a, Vec3f *b, long *ang);           // 8C0A5A04
// @sym 8C0A5A04 demo_camera_set_origin
void local_player_request_interaction_phase(void);                    // 8C05BEFC
// @sym 8C05BEFC local_player_request_interaction_phase
void local_player_end_interaction_phase(void);                        // 8C05BF28
// @sym 8C05BF28 local_player_end_interaction_phase
void vibration_start_custom(long power, long freq, long inc);         // 8C191BBC
// @sym 8C191BBC vibration_start_custom
long snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);         // 8C05FF54
// @sym 8C05FF54 snd_play_se_at_pos
long snd_play_se_for_owner(long id, void *owner, Vec3f *pos, long a, long b);// 8C0600D8
// @sym 8C0600D8 snd_play_se_for_owner
void snd_play_adx_effect(const char *name);                           // 8C100984
// @sym 8C100984 snd_play_adx_effect
void TParticleCtrl_suppress_emission(void *c);                        // 8C0A75E0
// @sym 8C0A75E0 TParticleCtrl_suppress_emission
void TParticleCtrl_set_position(void *c, Vec3f *p);                   // 8C0A796C
// @sym 8C0A796C TParticleCtrl_set_position
void TParticleCtrl_set_rotation(void *c, const long *ang);            // 8C0A79B0
// @sym 8C0A79B0 TParticleCtrl_set_rotation
void *TMaterialFadeAlpha_ctor(GdFade *f);                             // 8C1783F4
// @sym 8C1783F4 TMaterialFadeAlpha_ctor
void *TMaterialFadeAlpha_dtor(GdFade *f, short del);                  // 8C178424
// @sym 8C178424 TMaterialFadeAlpha_dtor
void camera_fade_update(GdFade *f);                                   // 8C178490
// @sym 8C178490 camera_fade_update
void camera_fade_start(GdFade *f);                                    // 8C1784C4
// @sym 8C1784C4 camera_fade_start
void camera_fade_stop(GdFade *f);                                     // 8C1784CC
// @sym 8C1784CC camera_fade_stop
long camera_fade_is_active(GdFade *f);                                // 8C1784D4
// @sym 8C1784D4 camera_fade_is_active
void accel_profile_init(GdAccel *p, float accel, float decel, float dist, float vmax);// 8C042CAC
// @sym 8C042CAC accel_profile_init
long accel_profile_is_finished(GdAccel *p, float t);                  // 8C042DBC
// @sym 8C042DBC accel_profile_is_finished
float accel_profile_get_distance(GdAccel *p, float t);                // 8C042DC8
// @sym 8C042DC8 accel_profile_get_distance
long angle_diff_s16(long a, long b);                                  // 8C0C5648
// @sym 8C0C5648 angle_diff_s16
long angle_approach(long a, long target, long step);                  // 8C0C52F4
// @sym 8C0C52F4 angle_approach
float chord_to_radius(long angle, float step);                        // 8C0423DC
// @sym 8C0423DC chord_to_radius
void vec3_to_angles_bams(Vec3f *v, long *ax, long *az);               // 8C0C53F8
// @sym 8C0C53F8 vec3_to_angles_bams
float vec3_normalize_xz(Vec3f *v);                                    // 8C0420DC
// @sym 8C0420DC vec3_normalize_xz
void rotate_point_2d(float *x, float *z, long angle);                 // 8C042340
// @sym 8C042340 rotate_point_2d
float atan2f(float y, float x);                                       // 8C130718
// @sym 8C130718 atan2f
float njSin(long a);                                                  // 8C38BA4C
// @sym 8C38BA4C njSin
float njCos(long a);                                                  // 8C399094
// @sym 8C399094 njCos
float njSqrt(float x);                                                // 8C38C600
// @sym 8C38C600 njSqrt
float njInvertSqrt(float x);                                          // 8C38C618
// @sym 8C38C618 njInvertSqrt
void set_object_node_callback(void (*cb)(void));                      // 8C0C4AB8
// @sym 8C0C4AB8 set_object_node_callback
void enemy_camera_calc_point(const Vec3f *p, Vec3f *out);             // 8C05BCA0
// @sym 8C05BCA0 enemy_camera_calc_point
void FUN_8c39ec04(void);                                              // 8C39EC04
// @sym 8C39EC04 FUN_8c39ec04
void nj_control_3d_clear_0x400(void);                                 // 8C05BE04
// @sym 8C05BE04 nj_control_3d_clear_0x400
void enemy_draw_select_render_state(void);                            // 8C108AC4
// @sym 8C108AC4 enemy_draw_select_render_state
void entity_draw_simple_motion(void *e);                              // 8C01CC90
// @sym 8C01CC90 entity_draw_simple_motion
void set_area_cnk_light_intensity(void *l);                           // 8C0149C8
// @sym 8C0149C8 set_area_cnk_light_intensity
void njCnkSetSimpleLightIntensity(float d, float a);                  // 8C3B6C2C
// @sym 8C3B6C2C njCnkSetSimpleLightIntensity
void njSetConstantAttr(unsigned long a, unsigned long b);             // 8C399026
// @sym 8C399026 njSetConstantAttr
void njSetConstantMaterial(const float *argb);                        // 8C399030
// @sym 8C399030 njSetConstantMaterial
void njSetTexture(void *texlist);                                     // 8C38F718
// @sym 8C38F718 njSetTexture
void njPushMatrixEx(void);                                            // 8C397DA8
// @sym 8C397DA8 njPushMatrixEx
void njPopMatrixEx(void);                                             // 8C397C50
// @sym 8C397C50 njPopMatrixEx
void njTranslateEx(Vec3f *v);                                         // 8C38F980
// @sym 8C38F980 njTranslateEx
void njRotateX(void *m, long a);                                      // 8C38AC68
// @sym 8C38AC68 njRotateX
void njRotateY(void *m, long a);                                      // 8C38AED0
// @sym 8C38AED0 njRotateY
void njRotateZ(void *m, long a);                                      // 8C38AF6C
// @sym 8C38AF6C njRotateZ
void njScale(void *m, float x, float y, float z);                     // 8C38B224
// @sym 8C38B224 njScale

// ---- données propres ---------------------------------------------------------------------------
static const char gd_class_name[] = "TBoss8Dragon";
static const char gd_child_name[] = "TBoss8DragonChildren";
static const char *const gd_model_names[3] = { "boss1_s_nb_dragon.nj", "lo_boss1_s_nb_dragon.nj", "boss1_s_sd_dragon.nj" };
// l'outil ne garde du BML GC que les entrées citées ici : dix motions ne servent à aucune phase gardée
static const char *const gd_motion_names[16] = {
    "dead_boss1_s_nb_dragon.njm", "bossopgc_boss1_s_nb_dragon.njm",
    "frin_boss1_s_nb_dragon.njm", "frloop_boss1_s_nb_dragon.njm", "frout_boss1_s_nb_dragon.njm",
    "land_boss1_s_nb_dragon.njm", "lift_boss1_s_nb_dragon.njm", "nobi_boss1_s_nb_dragon.njm",
    "stand_boss1_s_nb_dragon.njm", "tatk_boss1_s_nb_dragon.njm", "walk_boss1_s_nb_dragon.njm",
    "wngclose_boss1_s_nb_dragon.njm", "fly_boss1_s_nb_dragon.njm", "kiri_boss1_s_nb_dragon.njm",
    "tobidasi_boss1_s_nb_dragon.njm", "tukomi_boss1_s_nb_dragon.njm" };
#define GD_MOTIONS 16
static const BmlDesc174 gd_bml = { "zone174_goldragon.bml", gd_model_names, gd_motion_names, 3, GD_MOTIONS };
enum { MODEL_FULL = 0, MODEL_LIGHT = 1, MODEL_SHADOW = 2 };

enum { M_STAND, M_WALK, M_ROAR, M_BREATH_IN, M_BREATH, M_BREATH_OUT, M_TAIL, M_TAKEOFF, M_FLY, M_LAND, M_SETTLE, M_DEATH,
       M_DIVE, M_DIVE_LOOP, M_EMERGE, M_SPIN, M_INTRO, M_N };
// mode 1 boucle, 2 suite, 3 arrêt ; 0x80000000 : sans fondu
static GdMotionDef gd_motions[M_N] = {
    { 1, 0, 8, 0.5f, 0 }, { 1, 0, 10, 0.5f, 0 }, { 3, 0, 7, 0.7f, 0 }, { 3, 0, 2, 0.5f, 0 }, { 1, 0, 3, 0.4f, 0 },
    { 3, 0, 4, 0.5f, 0 }, { 3, 0, 9, 0.5f, 0 }, { 3, 0, 6, 1.0f, 0 }, { 1, 0, 12, 1.0f, 0 }, { 2, M_SETTLE, 5, 1.0f, 0 },
    { 3, 0, 11, 0.5f, 0 }, { 3, 0, 0, 0.5f, 0 }, { 2, M_DIVE_LOOP, 15, 1.0f, 0 }, { 1, 0, 13, 1.0f, 0 },
    { 2, M_FLY, 14, 0.5f, 0x80000000 }, { 3, 0, 15, 1.0f, 0 }, { 3, 0, 1, 0.5f, 0x80000000 } };

// nœud du modèle -> nodes[]
static const unsigned char gd_nodes[GD_NODES + 1] = {
    0, 8, 10, 40, 41, 50, 51, 54, 55, 56, 57, 58, 67, 70, 71, 72, 74, 76, 79, 80, 81, 82, 83, 84, 85, 88, 89, 90, 91, 92,
    93, 94, 100, 102, 0xFF };
#define NODE_MOUTH 60
enum { N_FOOT_R = 3, N_FOOT_L = 5, N_BODY = 12, N_WING = 14, N_TAIL = 15 };
static const Vec3f mouth_points[3] = { { 0.0f, 0.0f, 5.0f }, { 0.0f, -0.49999f, 5.86603f }, { 0.0f, -1.0f, 1.0f } };
static const Vec3f gd_zero = { 0.0f, 0.0f, 0.0f };
static const unsigned char sphere_nodes[GD_SPHERES] = { 0, 5, 3, 1, 32, 12, 17 };
static const unsigned char sphere_sizes[GD_SPHERES] = { 2, 1, 1, 2, 2, 0, 2 };     // rang dans Move174.i
#define SPHERE(r) { { 0.0f, 0.0f, 0.0f }, r, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f }
static GdSphere gd_spheres[GD_SPHERES] = { SPHERE(10.0f), SPHERE(10.0f), SPHERE(10.0f), SPHERE(15.0f), SPHERE(15.0f),
                                           SPHERE(10.0f), SPHERE(10.0f) };
static long gd_variant[7] = { 0x43610000, 0, 0x600, 0x500050, 0, 0, 0 };           // 225,0 ; rotation 0x600
static const float gd_shadow_color[4] = { 0.2f, 0.0f, 0.0f, 0.0f };
#define SCALE 2.0f
#define TO_ANGLE (65536.0f / 6.283184f)
#define UNDER_Y (-400.0f)
#define AIR_Y 180.0f
#define ROOM 120.0f                 // distance gardée entre deux dragons
#define FLOOR_MASK 0x16EF

enum { PH_NEXT = 0, PH_WALK = 2, PH_BREATH = 3, PH_TAIL = 4, PH_TAKEOFF = 5, PH_FLY = 6, PH_LAND = 8, PH_LAND_HALF = 11,
       PH_LAND_DEATH = 12, PH_ROAR = 13, PH_DIVE = 15, PH_EMERGE = 19, PH_DYING = 21, PH_VANISH = 22, PH_DEAD = 23,
       PH_INTRO = 30, PH_SPIN = 35, PH_WALK_OUT = 39, PH_WALK_IN = 40, PH_FLY_OUT = 41, PH_FLY_IN = 42, PH_COPIES = 43 };
// Scripts du boss avant et après le palier de PV, et script d'une copie. 0xFF : au début du premier ; 0xFE : au
// début du second. Une copie disparaît d'elle-même à la fin du sien (PH_VANISH).
static const unsigned char script_first[] = { 3, 39, 40, 41, 42, 3, 5, 6, 35, 8, 0xFF };
static const unsigned char script_second[] = { 5, 6, 15, 43, 19, 8, 39, 40, 3, 5, 6, 35, 8, 3, 2, 41, 42, 39, 40, 3, 5, 6,
                                               35, 8, 39, 40, 3, 2, 0xFE };
static const unsigned char script_copy[] = { 19, 8, 39, 40, 3, 39, 40, 3, 2, 3, 39, 40, 5, 6, 35, 8, 3, 5, 6, 35, 8, 2, 3,
                                             5, 6, 15, 22, 0xFF };
#define STAGE_SECOND 50

Bp174 gd_bp;
static BinModel *gd_model;
static Gol *gd_boss;                                // le vrai, pas une copie
static long gd_rec[0x40 / 4];                       // sa fiche, pour créer les copies
static void *gd_vt[2 + 112], *gd_root_vt[2 + 5];
static long cb_node, cb_next;                       // capture des nœuds pendant le dessin
static Gol *cb_boss;

static void *gol_dtor(Gol *b, short del);
static void gol_run_task(Gol *b);
static void gol_render(Gol *b);
static void gol_run_phase(Gol *b, long phase, long step);
static void gol_spheres(Gol *b);
static void nothing(void *b) {}
static const char *gol_get_name(Gol *b) { return "Gol Dragon"; }

// ---- chargement --------------------------------------------------------------------------------
static void hud_lock(long on) {                     // fenêtres et radar cachés pendant les démos
    if (window_ctrl) {
        if (on)
            window_ctrl->block_flags |= 1;
        else
            window_ctrl->block_flags &= ~1;
        if (rader_map_core) {
            if (on)
                rader_map_core->flags |= 0x10;
            else
                rader_map_core->flags &= ~0x10;
        }
    }
}

void ext174_dragon_load_assets(void) {
    long i;
    gd_boss = 0;
    ext365_boss_net = 0;
    BinModel *m = gd_model = (BinModel *)syMalloc_wrap(0x440);
    if (m == 0)
        return;
    m->entry = 0;
    m->motion = 0;
    TBinModel_load_bml(m, 1, &gd_bml, 0, 0, 0);
    if (m->entry == 0 || m->motion == 0 || m->entry[0].object == 0) {
        TBinModel_release(m, 1);                    // fichier absent ou illisible : pas de boss
        gd_model = 0;
        return;
    }
    ext174_bp_get(&gd_bp);
    for (i = 0; i < 2 + 110; i++)
        gd_vt[i] = TObjEneDD_ST_vtable[i];
    gd_vt[2 + 0] = (void *)gol_dtor;
    gd_vt[2 + 1] = (void *)gol_run_task;
    gd_vt[2 + 2] = (void *)gol_render;
    gd_vt[2 + 3] = (void *)nothing;                 // l'ombre est dessinée par gol_render, comme le Dragon DC
    gd_vt[2 + 13] = (void *)gol_get_name;
    for (i = 53; i < 60; i++)
        gd_vt[2 + i] = (void *)nothing;             // statuts
    for (i = 69; i < 72; i++)
        gd_vt[2 + i] = (void *)nothing;             // on_miss, on_hit, on_death
    gd_vt[2 + 93] = (void *)gol_run_phase;          // nul dans la vtable DC du parent
    gd_vt[2 + 94] = (void *)gol_spheres;
    gd_vt[2 + 110] = (void *)nothing;
    gd_vt[2 + 111] = (void *)nothing;
    gd_fx_load();
    hud_lock(1);                                    // jusqu'à la fin de la démo d'entrée, comme le Dragon
}

void ext174_dragon_release_assets(void) {
    ext365_boss_net = 0;                            // le module va être déchargé
    if (gd_model) {
        TBinModel_release(gd_model, 1);
        gd_model = 0;
    }
}

// ---- appui -------------------------------------------------------------------------------------
static Move174 *mv_main(void) { return gd_bp.move[MV_MAIN]; }
static long frame(Gol *b, float f) { return TObjMotion_frame_reached(b, f); }
static void animate(Gol *b) { TObjMotion_advance_motion(b); }
static long finished(Gol *b) { return (b->e.motion_ctrl & 0x10) != 0; }
static long blending(Gol *b) { return (b->e.motion_ctrl & 4) != 0; }
static void motion(Gol *b, long m) { b->e.motion_index = (short)m; }
static void flags(Gol *b, unsigned long on, unsigned long off) { b->boss_flags = (b->boss_flags & ~off) | on; }
static void se(Gol *b, long id) { snd_play_se_at_pos(id, &b->se_pos, 0, 0); }
static void se_hold(Gol *b, long id) { snd_play_se_for_owner(id, b, &b->se_pos, 0, 0); }
static void slot(Gol *b, long n) { ((Fn174)VT174(b, n))(b); }
static long to_angle(float x, float z) { return (long)(atan2f(x, z) * TO_ANGLE); }
static long is_copy(Gol *b) { return (b->boss_flags & GF_COPY) != 0; }
static long first_half(Gol *b) { return b->stage < STAGE_SECOND; }
static long iabs(long v) { return v < 0 ? -v : v; }
static float absf(float v) { return v < 0.0f ? -v : v; }
static void advance(Vec3f *p, const Vec3f *v, float k) { p->x += v->x * k; p->y += v->y * k; p->z += v->z * k; }

enum { SL_INVINCIBLE = 97, SL_VULNERABLE, SL_SPHERES_ON, SL_SPHERES_OFF, SL_HIDE_TARGET, SL_SHOW_TARGET };

static void at_ground(Gol *b) { b->boss_flags |= GF_ABOVE; b->where = CAM_GROUND; b->e.pos.y = 0.0f; }
static void at_air(Gol *b) { b->boss_flags |= GF_ABOVE; b->where = CAM_AIR; b->e.pos.y = AIR_Y; }
static void at_under(Gol *b) { b->boss_flags &= ~GF_ABOVE; b->where = CAM_UNDER; b->e.pos.y = UNDER_Y; }

// points d'une courbe de Bézier sur la hauteur ; t de 0 à 1
static float bezier(const float *p, long n, float t) {
    float q[4];
    long i, k;
    for (i = 0; i < n; i++)
        q[i] = p[i];
    for (k = n - 1; k > 0; k--)
        for (i = 0; i < k; i++)
            q[i] += (q[i + 1] - q[i]) * t;
    return q[0];
}

static void fade_speed(Gol *b, float v) { b->fade.speed = v; b->boss_flags |= GF_FADING; }
static long fade_call(Gol *b, long n) { return ((FnL174)b->fade.vt[2 + n])(&b->fade); }
static void fade_out(Gol *b) { fade_call(b, 4); }
static void fade_in(Gol *b) { fade_call(b, 5); }
static long visible(Gol *b) { return fade_call(b, 8); }

// ---- les dragons présents : le boss et ses copies, aux identifiants qui suivent le sien ---------------------
static Gol *member(long i) {
    if (gd_boss == 0)
        return 0;
    Gol *g = (Gol *)get_enemy_by_id((unsigned short)(gd_boss->e.entity_id + i));
    return g && g->e.o.vt == gd_vt ? g : 0;
}
static long copies_alive(void) {
    long n = 0;
    for (long i = 1; i <= GD_COPIES; i++)
        n += member(i) != 0;
    return n;
}
static float to_member(Gol *b, Gol *g, Vec3f *v) {
    v->x = g->e.pos.x - b->e.pos.x;
    v->y = 0.0f;
    v->z = g->e.pos.z - b->e.pos.z;
    return vec3_normalize_xz(v);
}
static long crowded(Gol *b, long push) {            // trop près d'un autre ; push : s'en écarte
    Vec3f v;
    for (long i = 0; i <= GD_COPIES; i++) {
        Gol *g = member(i);
        if (g == 0 || g == b)
            continue;
        float d = to_member(b, g, &v) - ROOM;
        if (d < 0.0f) {
            if (push)
                advance(&b->e.pos, &v, d);
            return 1;
        }
    }
    return 0;
}

static void move_by(Gol *b, float dx, float dz) {
    Vec3f old = b->e.pos, v;
    v.x = dx;
    v.y = 0.0f;
    v.z = dz;
    float d = vec3_normalize_xz(&v);
    enemy_move_probe_stop_snap_floor(b, v.x, v.z, d);
    b->e.pos.y = old.y;
    if (crowded(b, 1) && crowded(b, 0))
        b->e.pos = old;
}
static void move_to(Gol *b, float x, float z) {
    Vec3f old = b->e.pos, v;
    v.x = x - old.x;
    v.y = 0.0f;
    v.z = z - old.z;
    float d = vec3_normalize_xz(&v);
    enemy_move_probe_stop_snap_floor(b, v.x, v.z, d);
    b->e.pos.y = old.y;
    if (crowded(b, 0))
        b->e.pos = old;
}

// ---- choix d'action ------------------------------------------------------------------------------
static void action_point(Gol *b, const Vec3f *p) { b->action.x = p->x; b->action.z = p->z; }
static void take_point(Gol *b) { b->target_point.x = b->received.x; b->target_point.z = b->received.z; }
static void take_pos(Gol *b) { b->e.pos.x = b->received.x; b->e.pos.z = b->received.z; }

// GC : paquet 6xA8 (phase, rang du script, cible, point, élément), envoyé par le chef de l'étage. Phase 365 (docs/dc/563-gol-dragon-a-deux.md) :
// le DC n'a pas 6xA8 ; 6x19 (Dark Falz, jamais dans la même arène) a 16 octets que le serveur relaie sans les lire. En plus du GC :
// une graine de hasard (copies, barrage), la position et l'orientation, pour borner l'écart entre consoles.
struct GolCmd {
    unsigned char sub, words;
    unsigned short id;
    unsigned char phase, element, stage, seed;      // element : bits 0-1, numéro du chef : bits 2-3, cible : bits 4-7 (15 : aucune)
    unsigned char point[3], pos[3];                 // x et z sur 12 bits, en quarts : jusqu'à 511, l'arène s'arrête vers 400
    short angle;
};
#define NET_DRIFT 4.0f

static long pack(float v) { return (long)((v < -511.0f ? -511.0f : v > 511.0f ? 511.0f : v) * 4.0f) & 0xFFF; }
static void pack_xz(unsigned char *p, const Vec3f *v) {
    long k = pack(v->x) | pack(v->z) << 12;
    p[0] = (unsigned char)k;
    p[1] = (unsigned char)(k >> 8);
    p[2] = (unsigned char)(k >> 16);
}
static void unpack_xz(const unsigned char *p, Vec3f *v) {
    long k = p[0] | p[1] << 8 | p[2] << 16;
    v->x = (float)(((k & 0xFFF) ^ 0x800) - 0x800) / 4.0f;
    v->z = (float)(((k >> 12) ^ 0x800) - 0x800) / 4.0f;
}

static float gol_rand(Gol *b) {
    b->rnd = b->rnd * 1103515245 + 12345;
    return (float)((b->rnd >> 16) & 0x7FFF) / 32768.0f;
}
static void apply(Gol *b, long p, long element, long seed) {
    b->rnd = seed;
    gol_run_phase(b, p, 7);
    b->element = &gd_elements[element];
    if (b->e.phase != p)
        TObjEnemy_set_phase(b, p);
}
static void transmit(Gol *b, long p) {              // chez le chef seulement (étapes 8 et 9)
    long element = (long)(gd_rand() * 3.0f), seed = (long)(gd_rand() * 256.0f);
    b->received = b->action;
    if (is_online_game()) {
        GolCmd c;
        c.sub = 0x19;
        c.words = sizeof(c) / 4;
        c.id = b->e.entity_id;
        c.phase = (unsigned char)p;
        c.element = (unsigned char)(element | local_slot << 2 | (b->target_id < 4 ? b->target_id : 15) << 4);
        c.stage = (unsigned char)b->stage;
        c.seed = (unsigned char)seed;
        pack_xz(c.point, &b->action);
        pack_xz(c.pos, &b->e.pos);
        c.angle = (short)b->e.angle_y;
        send_subcommand_immediate(&c);
    }
    apply(b, p, element, seed);
}
#define PH_BEAT 0xFF                                // paquet sans action : « je mène », pour celui qui revient
#define BEAT 150
static long chief_beat;
static void announce(Gol *b) {
    GolCmd c;
    chief_beat = 0;
    if (!is_online_game())
        return;
    c.sub = 0x19;
    c.words = sizeof(c) / 4;
    c.id = b->e.entity_id;
    c.phase = PH_BEAT;
    c.element = (unsigned char)(local_slot << 2);
    send_subcommand_immediate(&c);
}
static void send(Gol *b, long p) {
    gol_run_phase(b, p, 6);
    if (is_online_game())                           // le total des dégâts : celui qui arrive a un boss neuf, et son premier coup le soignerait
        enemy_send_state_6x0A(b, 0);
    transmit(b, p);
}

static Gol *copy_new(long i, float x, float z, long angle);
static void net_receive(void *cmd) {
    GolCmd *c = (GolCmd *)cmd;
    if (gd_boss == 0 || !chief_heard(c->element >> 2 & 3) || c->phase == PH_BEAT)
        return;
    Gol *b = (Gol *)get_enemy_by_id(c->id);
    long i = c->id - gd_boss->e.entity_id;
    Vec3f at;
    unpack_xz(c->pos, &at);
    if (b == 0 && i > 0 && i <= GD_COPIES && c->phase != PH_VANISH && c->phase != PH_DEAD)
        b = copy_new(i, at.x, at.z, c->angle);    // arrivé après la naissance de cette copie
    if (b == 0 || b->e.o.vt != gd_vt || (b->boss_flags & GF_DEFEATED) || (c->element & 3) > 2)
        return;
    i = c->element >> 4;
    TObjEneDD_ST_set_target_id(b, i == 15 ? 0xFFFF : i);
    b->stage = c->stage;
    unpack_xz(c->point, &b->action);
    b->received = b->action;
    b->e.angle_y = c->angle;
    if (absf(b->e.pos.x - at.x) + absf(b->e.pos.z - at.z) > NET_DRIFT) {
        b->e.pos.x = at.x;
        b->e.pos.z = at.z;
    }
    apply(b, c->phase, c->element & 3, c->seed);
}

static void next_action(Gol *b) {
    const unsigned char *s = script_copy;
    long i = b->stage;
    if (!is_copy(b)) {
        s = script_first;
        if (!first_half(b)) {
            s = script_second;
            i -= STAGE_SECOND;
        }
    }
    b->stage++;
    if (s[i] >= 0xFE) {
        b->stage = (s[i] == 0xFE ? STAGE_SECOND : 0) + 1;
        i = 0;
    }
    send(b, s[i]);
}

static long half_check(Gol *b) {                    // palier de PV : il rugit, puis passe au second script
    if (is_copy(b) || b->e.current_hp > b->hp_floor)
        return 0;
    b->e.current_hp = b->hp_floor;
    b->stage = STAGE_SECOND;
    send(b, b->where == CAM_GROUND ? PH_ROAR : PH_LAND_HALF);
    return 1;
}

static void check(Gol *b) {
    long dead = !(b->boss_flags & GF_NO_DEATH) && b->e.current_hp < 1;
    if (is_copy(b)) {
        if (dead) {
            send(b, PH_VANISH);
            return;
        }
    } else if (first_half(b)) {
        if (!(b->boss_flags & GF_NO_HALF) && half_check(b))
            return;
    } else if (dead) {
        send(b, b->where == CAM_AIR ? PH_LAND_DEATH : PH_DYING);
        return;
    }
    gol_run_phase(b, b->e.phase, 9);
}

// ---- cibles --------------------------------------------------------------------------------------
static long look_for_target(Gol *b) { return TObjEneDD_ST_check_target_or_retarget(b, 1000.0f); }
static void aim_at(Gol *b, long found) {            // la cible, sinon le centre de l'arène
    if (found)
        TObjEneDD_ST_target_point_from_target(b);
    else
        TObjEneDD_ST_set_target_point(b, (Vec3f *)&gd_zero);
    action_point(b, &b->target_point);
}
static void aim_now(Gol *b) {
    b->retarget_counter = b->retarget_period;
    aim_at(b, look_for_target(b));
}
static void ahead(Gol *b, float d, const Vec3f *from, Vec3f *out) {
    out->x = njSin(b->e.angle_y) * d + from->x;
    out->z = njCos(b->e.angle_y) * d + from->z;
}
// un des douze secteurs de l'arène, à une distance tirée une fois pour toutes
static void sector_point(Gol *b, Vec3f *p) {
    long i = (long)(entity_rand_float(b) * 12.0f);
    if (i > 11)
        i = 11;
    if (b->sector_fill < 12) {
        b->sector_fill++;
        while (b->sector_radius[i] != 0.0f)
            if (++i > 11)
                i = 0;
        b->sector_radius[i] = entity_rand_float(b) * 120.0f + 100.0f;
    }
    p->x = njSin(i * 0x1555) * b->sector_radius[i];
    p->y = 0.0f;
    p->z = njCos(i * 0x1555) * b->sector_radius[i];
}

// ---- coups -------------------------------------------------------------------------------------
static void use_attack(Gol *b, long k) { TObjEnemy_init_battle_params(b, 0, gd_bp.attack[k], 0); }
static void use_stats(Gol *b, long k) {
    TObjEnemy_reload_battle_params_keep_hp(b, gd_bp.stats, gd_bp.attack[k], gd_bp.resist);
}
static void strike_here(Gol *b, long k, float radius, float push) {
    AttackDesc d = { 0, 0.0f, 0.0f, 0.0f, 1 };
    d.radius = radius;
    d.push = push;
    use_stats(b, k);
    attack_probe_strike2_at_owner(b, &d);
    use_stats(b, AT_BODY);
}
static void strike_at(Gol *b, Vec3f *p, float radius, float push, void *list) {
    AttackDesc d = { 0, 10.0f, 0.0f, 0.0f, 1 };
    d.radius = radius;
    d.push = push;
    attack_probe_strike2_at_point_listed(b, p, &d, list);
}
static void once(Gol *b, Vec3f *p, long k) { gd_particle(p, 0, b->element->ptcl[k], 1); }
static void shock(Gol *b, Vec3f *p) { once(b, p, 2); once(b, &b->e.pos, 3); }
static void pillars(Gol *b, Vec3f *p) { ext174_arena_pillar_hit(p, 100.0f, b->e.entity_id); }
void ext174_dragon_pillar_strike(void *enemy, Vec3f *pos, float radius) {
    AttackDesc d = { 0, 0.0f, 0.0f, 10.0f, 1 };
    Gol *b = (Gol *)enemy;
    if (b == 0 || b->e.o.vt != gd_vt)
        return;
    d.power = mv_main()->f[2];
    d.radius = radius;
    attack_probe_strike_at_point_listed(b, pos, &d, b->hit_list);
}
long ext174_dragon_intro_over(void) { return gd_boss && gd_boss->e.phase != PH_INTRO; }
static void burst(Gol *b) {                         // entrée ou sortie du sol
    strike_here(b, AT_BURST, 25.0f, 7.5f);
    int_list_clear(b->hit_list);
    pillars(b, &b->e.pos);
}
static void foot(Gol *b, long n) {
    int_list_clear(b->hit_list);
    use_attack(b, AT_BODY);
    strike_at(b, &b->nodes[n], 15.0f, 8.0f, b->hit_list);
    strike_at(b, &b->nodes[n + 1], 15.0f, 8.0f, b->hit_list);
    once(b, &b->nodes[n + 1], 4);
}
static void dust(Gol *b) {
    Vec3f p = b->e.pos;
    FloorHit *f = csnVecterUnder(&p, FLOOR_MASK);
    if (f && f->poly->point.y <= 30.0f) {
        p.y = f->poly->point.y;
        once(b, &p, 1);
    }
}
static void flap(Gol *b) {                          // vol sur place ou en ligne
    if (frame(b, 5.0f))
        se(b, SE_FLAP);
    if (frame(b, 14.0f))
        dust(b);
}

// ---- création et destruction ---------------------------------------------------------------------------
static Gol *gol_new(void *rec, long copy) {
    long i;
    if (gd_model == 0)
        return 0;
    Gol *b = (Gol *)THeap_heap_alloc(obj_heap, sizeof(Gol));
    if (b == 0)
        return 0;
    TObjEneDD_ST_ctor(b, tl_04);
    for (char *c = (char *)&b->boss_flags; c < (char *)(b + 1); c++)
        *c = 0;
    TObject_ctor(&b->child_root, 0);
    for (i = 0; i < 2 + 5; i++)
        gd_root_vt[i] = b->child_root.vt[i];
    b->child_root.name = gd_child_name;
    GdEnemy *e = &b->e;
    e->o.vt = gd_vt;
    e->o.name = gd_class_name;
    e->o.size = sizeof(Gol);
    TObjEnemy_call_init_from_enemy_entry(b, rec);
    if (copy)
        b->boss_flags = GF_COPY;
    else {
        if (gd_boss == 0) {
            gd_boss = b;
            chief_slot = -1;
            ext365_boss_net = net_receive;
            for (i = 0; i < 0x40 / 4; i++)
                gd_rec[i] = ((long *)rec)[i];
        }
        i = e->set_index;
        if (i >= 0 && i <= 0xB4F && (map_enemy_states[i].flags & 0x12008) == 0x12008)
            b->boss_flags |= GF_DEFEATED;
    }
    enemy_reset_map_state_entry(b);
    TObjEnemy_init_position(b);
    e->model = gd_model->entry[MODEL_FULL].object;
    e->texlist = gd_model->entry[MODEL_FULL].texlist;
    e->scale.x = e->scale.y = e->scale.z = SCALE;
    TObjEnemy_setup_collision_spheres(b, gd_spheres, GD_SPHERES);
    e->motion_ctrl = 0;
    e->motion_table = gd_motions;
    e->motion_list = gd_model->motion;
    motion(b, M_STAND);
    TObjMotion_set_motion(b, M_STAND);
    TObjEnemy_init_battle_params(b, gd_bp.stats, gd_bp.attack[AT_BODY], gd_bp.resist);
    entity_set_attribute_native(b);
    e->variant_params = gd_variant;
    TObjEnemy_set_drop_rt_index(b, 0x4C);           // indice GC (phase 202 : tables Ep2 ; avant : 44, Dragon)
    e->wall_margin = 20.0f;
    TObjEneDD_ST_init_retarget_interval(b, 10);
    TObjEneDD_ST_init_los_check_interval(b, 10);
    b->boss_flags |= GF_ABOVE;
    b->mouth = b->breath_fx = b->drawn_at = b->se_pos = e->pos;
    for (i = 0; i < GD_NODES; i++)
        b->nodes[i] = e->pos;
    e->stats[4] = 10.0f;
    if (copy) {
        e->max_hp = e->current_hp = (short)mv_main()->i[3];
        b->hp_floor = -1;
    } else
        b->hp_floor = (short)(gd_bp.move[MV_COPY]->f[2] * (float)e->max_hp / 100.0f);
    b->element = &gd_elements[2];
    b->hit_list = gd_list_new();
    b->tail = gd_tail_create(b);
    TMaterialFadeAlpha_ctor(&b->fade);
    e->phase = b == gd_boss ? PH_INTRO : PH_NEXT;   // le constructeur du jeu ne pose pas la phase
    if (!(b->boss_flags & GF_DEFEATED))
        gol_run_phase(b, e->phase, 4);
    else
        hud_lock(0);                                // pas de démo d'entrée pour le rendre
    return b;
}

void *ext174_dragon_create(void *rec) { return gol_new(rec, 0); }

static void drop_emitters(Gol *b) {
    for (long i = 0; i < 3; i++)
        gd_drop(&b->emitter[i]);
}

static void *gol_dtor(Gol *b, short del) {
    if (b) {
        b->e.o.vt = gd_vt;
        if (!is_copy(b) && (b->e.phase == PH_INTRO || b->e.phase == PH_DYING))
            hud_lock(0);                            // zone quittée pendant une démo
        drop_emitters(b);
        if (b->demo)
            b->demo->boss = 0;
        gd_list_delete(&b->hit_list);
        gd_tail_delete(b->tail);
        b->tail = 0;
        entity_free_collision_spheres(b);
        if (gd_boss == b) {
            gd_boss = 0;
            ext365_boss_net = 0;
        }
        TMaterialFadeAlpha_dtor(&b->fade, -1);
        TObject_dtor(&b->child_root, -1);           // souffle et boules
        TObjEneDD_ST_dtor(b, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, b);
    }
    return b;
}

static Gol *copy_new(long i, float x, float z, long angle) {
    long rec[0x40 / 4];
    short *s = (short *)rec;
    for (long k = 0; k < 0x40 / 4; k++)
        rec[k] = gd_rec[k];
    s[0] += (short)i;                               // rang dans l'état de la carte
    s[1] = 0;                                       // pas d'identifiant gardé
    s[3] += (short)i;                               // identifiant
    ((float *)rec)[4] = x;
    ((float *)rec)[5] = gd_boss->e.pos.y;
    ((float *)rec)[6] = z;
    rec[8] = angle & 0xFFFF;
    return gol_new(rec, 1);
}

// n copies réparties sur un cercle de 320 avec le boss, tournées vers le centre
static void make_copies(long n) {
    long i, a, step;
    Gol *b = gd_boss;
    if (b == 0 || n > GD_COPIES || n < 0)
        return;
    a = (long)(gol_rand(b) * 65535.0f);
    step = 0x10000 / (n + 1);
    b->e.pos.x = njSin(a) * 320.0f;
    b->e.pos.z = njCos(a) * 320.0f;
    b->e.angle_y = (a + 0x8000) & 0xFFFF;
    for (i = 1; i <= n; i++) {
        a += step;
        copy_new(i, njSin(a) * 320.0f, njCos(a) * 320.0f, a + 0x8000);
    }
}

// ---- tâche -------------------------------------------------------------------------------------
static void gol_spheres(Gol *b) {
    Vec3f p[GD_SPHERES];
    GdSphere *s = b->e.spheres;
    long i;
    if (s == 0)
        return;
    for (i = 0; i < GD_SPHERES; i++)
        p[i] = b->nodes[sphere_nodes[i]];
    entity_spheres_place_from_offsets(b, p);
    for (i = 0; i < GD_SPHERES; i++) {
        if (i == 3 || i == 4)
            collision_sphere_set_high_mask(&s[i]);
        else
            collision_sphere_set_mask_by_height(&s[i], 30.0f);
        s[i].r2 = (float)mv_main()->i[sphere_sizes[i]];
    }
}

// Caméra du joueur. GC : demandée par la caméra ; ici le boss la règle à chaque image, comme Gal Gryphon.
static void player_camera(Gol *b) {
    static const float at[3][2] = { { 23.0f, -3.0f }, { 32.0f, 0.0f }, { 25.0f, -5.0f } };
    static const float eye[3][2] = { { 11.0f, 40.0f }, { 5.0f, 35.0f }, { 50.0f, 60.0f } };
    const float *p, *q, *c = gd_bp.move[MV_CAMERA]->f;
    Vec3f a, e;
    if (b->e.phase == PH_INTRO || b->e.phase == PH_DYING)
        return;
    if (copies_alive()) {
        p = c + 4;
        q = gd_bp.move[MV_COPY]->f;
    } else if (b->e.phase == PH_DEAD) {
        p = c;
        q = c + 2;
    } else {
        p = at[b->where];
        q = eye[b->where];
    }
    a.x = e.x = 0.0f;
    a.y = p[0];
    a.z = p[1];
    e.y = q[0];
    e.z = q[1];
    if (b->barrage) {
        e.y += 10.0f;
        e.z += 10.0f;
    }
    camera_set_player_relative_view(&a, &e);
}

static void gol_run_task(Gol *b) {
    long p = b->e.phase;
    if (is_edit_mode())
        return;
    if (b->boss_flags & GF_DEFEATED) {
        entity_send_set_entry_cleared(b);
        b->e.o.flags |= 1;
        return;
    }
    long chain = boss_any_player_in_photon_chain();
    slot(b, 50);
    slot(b, 51);
    if (!chain) {
        if (p == PH_DYING || p == PH_VANISH || p == PH_DEAD)
            b->e.entity_flags |= 0x800;
        else
            b->e.entity_flags &= ~0x800;
        if (!is_copy(b) && ((FnL174)VT174(b, 41))(b) && first_half(b)) {
            if (b->e.current_hp < b->hp_floor)
                b->e.current_hp = b->hp_floor;      // le premier script ne va pas plus bas
            TObjEnemy_clear_damage_state(b);
        }
        if (p == PH_INTRO) {                        // ni palier ni mort : ses points peuvent venir d'un combat déjà commencé
            if (chief_free())
                gol_run_phase(b, p, 9);
        } else if (leads()) {
            if (b == gd_boss && ++chief_beat >= BEAT)
                announce(b);
            check(b);
            gol_run_phase(b, b->e.phase, 8);
        }
        gol_run_phase(b, b->e.phase, 0);
    }
    TObjEnemy_save_prev_phase(b);
    gol_spheres(b);
    b->e.center = b->e.effect_pos = b->nodes[0];
    LockOn_offer_object_as_target_wrap(b);
    radar_add_marker_scaled(&b->e.pos, -0x5DB4, 1, 1, 2.0f);
    if (!chain)
        TObject_run_tasks(&b->child_root);
    vec3_scale_distance_from_camera(&b->e.pos, &b->se_pos, 0.4f);
    if (!(b->boss_flags & GF_FADING))
        camera_fade_update(&b->fade);
    if (b == gd_boss)
        player_camera(b);
}

// ---- marche ------------------------------------------------------------------------------------
static float walk_reach(void) {                     // rayon du virage, plus 5 ; sans virage possible, pas de limite
    float v = mv_main()->f[4];
    if (v <= 0.0f)
        return 1.0e9f;
    return chord_to_radius((long)(v * 320.0f), v) + 5.0f;
}
static void walk(Gol *b) {
    float v = mv_main()->f[4] + 0.8f, f;
    long turn = (long)(v * 320.0f);
    b->e.motion_speed = v * (blending(b) ? 0.125f : 0.6f);
    animate(b);
    if (frame(b, 4.0f) || frame(b, 24.5f))
        se(b, SE_STEP);
    TObjEneDD_ST_update_target_direction(b);
    if (frame(b, 24.0f))
        foot(b, N_FOOT_L);
    else if (frame(b, 3.0f))
        foot(b, N_FOOT_R);
    Vec3f old = b->e.pos;
    f = b->e.motion_frame;
    if (f < 4.0f || (f >= 19.0f && f < 24.0f))
        enemy_move_probe_stop_snap_floor(b, njSin(b->e.angle_y), njCos(b->e.angle_y), v);
    else if ((f >= 9.0f && f < 19.0f) || f >= 30.0f)
        enemy_turn_and_move_stop_snap_floor(b, turn, v);
    float dx = b->e.pos.x - old.x, dz = b->e.pos.z - old.z;
    b->e.pos = old;
    move_by(b, dx, dz);                             // le même pas, sans entrer dans un autre dragon
}
static void walk_enter(Gol *b) {
    motion(b, M_WALK);
    slot(b, SL_SHOW_TARGET);
    at_ground(b);
    flags(b, 0, 0x36);
    b->count = 0;
    b->speed = walk_reach();
}
static void walk_aim(Gol *b) {                      // étape 8
    look_for_target(b);
    b->count++;
    if (b->count % 20 == 19) {
        aim_at(b, TObjEneDD_ST_check_target_visible(b));
        transmit(b, b->e.phase);
    }
}
static void ph_walk(Gol *b, long step) {
    switch (step) {
    case 0:
        if (is_copy(b))
            se_hold(b, SE_COPY);
        walk(b);
        break;
    case 4:
        walk_enter(b);
        break;
    case 6:
        aim_now(b);
        break;
    case 7:
        take_point(b);
        break;
    case 8:
        walk_aim(b);
        break;
    case 9: {
        long done = b->count >= 300;
        if (b->count >= 150 && b->target_entity) {
            done = b->target_distance < b->speed || b->count >= 600;
            if (!done) {                            // la cible est devant, à portée du souffle
                Vec3f v;
                ahead(b, 185.0f, &b->e.pos, &v);
                v.x -= b->target_point.x;
                v.y = 0.0f;
                v.z -= b->target_point.z;
                done = vec3_normalize_xz(&v) <= 35.0f;
            }
        }
        if (done)
            next_action(b);
        break;
    }
    }
}
static void ph_walk_out(Gol *b, long step) {        // il s'efface en marchant
    switch (step) {
    case 0:
        walk(b);
        fade_out(b);
        break;
    case 4:
        walk_enter(b);
        fade_speed(b, 0.02f);
        break;
    case 5:
        b->boss_flags &= ~GF_FADING;
        break;
    case 6:
        aim_now(b);
        break;
    case 7:
        take_point(b);
        break;
    case 8:
        walk_aim(b);
        break;
    case 9:
        if (!visible(b))
            next_action(b);
        break;
    }
}
static void ph_walk_in(Gol *b, long step) {         // il revient à mi-chemin de sa cible
    switch (step) {
    case 0:
        walk(b);
        fade_in(b);
        break;
    case 4:
        walk_enter(b);
        move_to(b, b->target_point.x, b->target_point.z);
        fade_speed(b, 0.02f);
        se(b, SE_APPEAR);
        break;
    case 5:
        b->boss_flags &= ~GF_FADING;
        break;
    case 6: {
        Vec3f v;
        float d = 120.0f;
        aim_now(b);
        v.x = b->target_point.x - b->e.pos.x;
        v.y = 0.0f;
        v.z = b->target_point.z - b->e.pos.z;
        if (iabs((short)(to_angle(v.x, v.z) - b->e.angle_y)) <= 0x2000)
            d = vec3_normalize_xz(&v) * 0.5f;
        else {
            v.x = njSin(b->e.angle_y);
            v.z = njCos(b->e.angle_y);
        }
        b->target_point.x = v.x * d + b->e.pos.x;
        b->target_point.z = v.z * d + b->e.pos.z;
        action_point(b, &b->target_point);
        break;
    }
    case 7:
        take_point(b);
        break;
    case 9:
        if (!camera_fade_is_active(&b->fade))
            next_action(b);
        break;
    }
}

// ---- souffle -----------------------------------------------------------------------------------
static void ph_breath(Gol *b, long step) {
    long i, ang[3];
    switch (step) {
    case 0:
        animate(b);
        if (is_copy(b))
            se_hold(b, SE_COPY);
        switch (b->step) {
        case 0:
            TObjEneDD_ST_update_target_direction(b);
            b->e.angle_y = (short)angle_approach(b->e.angle_y, to_angle(b->target_dir.x, b->target_dir.z), 0xA0);
            if (finished(b)) {
                motion(b, M_BREATH);
                b->step = 1;
            }
            break;
        case 1:
            if (++b->count_b >= 120) {
                motion(b, M_BREATH_OUT);
                drop_emitters(b);
                b->step = 2;
                b->count = 0;
                break;
            }
            if (blending(b))
                break;
            se_hold(b, SE_BREATH);
            ang[1] = 0;
            vec3_to_angles_bams(&b->mouth_dir, &ang[0], &ang[2]);
            if (++b->count > 1) {
                gd_breath_create(b);
                b->count = 0;
            }
            for (i = 0; i < 3; i++)
                if (b->emitter[i]) {
                    TParticleCtrl_set_position(b->emitter[i], &b->breath_fx);
                    TParticleCtrl_set_rotation(b->emitter[i], ang);
                } else {
                    b->emitter[i] = gd_particle(&b->mouth, ang, b->element->ptcl[5 + i], 0);
                    if (b->emitter[i])
                        TParticleCtrl_suppress_emission(b->emitter[i]);
                }
            break;
        case 2:
            if (++b->count < 30)
                se_hold(b, SE_BREATH);
            if (finished(b))
                b->step = 3;
            break;
        }
        break;
    case 4:
        motion(b, M_BREATH_IN);
        slot(b, SL_SHOW_TARGET);
        at_ground(b);
        flags(b, 0, 0x36);
        b->step = b->count_b = 0;
        b->count = 2;
        drop_emitters(b);
        break;
    case 5:
        drop_emitters(b);
        break;
    case 6:
        if (TObjEneDD_ST_check_target_visible(b))
            TObjEneDD_ST_target_point_from_target(b);
        else
            ahead(b, 115.0f, &b->mouth, &b->target_point);
        action_point(b, &b->target_point);
        break;
    case 7:
        take_point(b);
        break;
    case 9:
        if (b->step == 3)
            next_action(b);
        break;
    }
}

// ---- queue -------------------------------------------------------------------------------------
static void ph_tail(Gol *b, long step) {
    switch (step) {
    case 0:
        animate(b);
        b->count++;
        if (frame(b, 0.0f) || frame(b, 12.0f))
            se(b, SE_TAIL);
        if (b->count > 1) {
            if (frame(b, 10.0f))
                gd_tail_sweep(b->tail, 0);
            else if (frame(b, 23.0f))
                gd_tail_sweep(b->tail, 1);
            gd_tail_run(b->tail);
        }
        break;
    case 4:
        motion(b, M_TAIL);
        slot(b, SL_SHOW_TARGET);
        at_ground(b);
        flags(b, 2, 0x34);
        b->count = 0;
        gd_tail_sweep(b->tail, 1);
        break;
    case 9:
        if (finished(b))
            next_action(b);
        break;
    }
}

// ---- envol, vol, atterrissage --------------------------------------------------------------------
static const float takeoff_curve[4] = { 0.0f, 280.0f, 190.0f, AIR_Y };
static const float landing_curve[3] = { AIR_Y, 500.0f, 0.0f };
static const float dive_curve[3] = { AIR_Y, 900.0f, UNDER_Y };

static void ph_takeoff(Gol *b, long step) {
    long fading = b->e.phase == PH_FLY_OUT;
    switch (step) {
    case 0:
        if (fading && b->step == 1)
            fade_out(b);
        animate(b);
        if (frame(b, 14.0f))
            se(b, SE_FLAP);
        if (frame(b, 42.0f))
            se(b, SE_TAKEOFF);
        if (frame(b, 46.0f))
            dust(b);
        if (b->step == 1) {
            b->count++;                             // le GC prolonge la courbe au-delà de 40 pendant le fondu
            b->e.pos.y = bezier(takeoff_curve, 4, (float)b->count / 40.0f);
        } else if (frame(b, 35.0f)) {
            flags(b, 0x30, 0);
            b->where = CAM_AIR;
            b->step = 1;
            b->count = 0;
        }
        break;
    case 4:
        motion(b, M_TAKEOFF);
        animate(b);
        slot(b, SL_SHOW_TARGET);
        at_ground(b);
        flags(b, 0, 0x36);
        b->step = b->count = 0;
        break;
    case 5:
        b->boss_flags &= ~GF_FADING;
        break;
    case 6:
        action_point(b, &b->e.pos);
        break;
    case 7:
        take_pos(b);
        break;
    case 9:
        if (fading ? !visible(b) : b->count > 39)
            next_action(b);
        break;
    }
}
static void ph_fly_out(Gol *b, long step) {
    ph_takeoff(b, step);
    if (step == 4)
        fade_speed(b, 0.08f);
}

static void ph_fly(Gol *b, long step) {
    float v = mv_main()->f[5] + 2.0f, d;
    long a;
    switch (step) {
    case 0:
        animate(b);
        flap(b);
        if (b->step == 0) {
            b->speed += 1.0f;
            b->e.angle_y = (long)((float)b->turn_sign * accel_profile_get_distance(&b->fly_turn, b->speed)
                                  + (float)b->aim_angle);
            if (accel_profile_is_finished(&b->fly_turn, b->speed)) {
                b->speed = 0.0f;
                b->step = 1;
            }
        } else if (b->step == 1) {
            d = accel_profile_get_distance(&b->fly_move, b->speed);
            b->speed += 1.0f;
            d = accel_profile_get_distance(&b->fly_move, b->speed) - d;
            move_by(b, b->target_dir.x * d, b->target_dir.z * d);
            if (accel_profile_is_finished(&b->fly_move, b->speed))
                b->step = 2;
        }
        break;
    case 4:
        motion(b, M_FLY);
        slot(b, SL_SHOW_TARGET);
        at_air(b);
        flags(b, 0, 0x36);
        TObjEneDD_ST_update_target_direction(b);
        accel_profile_init(&b->fly_move, 0.1f, -0.1f, b->target_distance, v);
        a = angle_diff_s16(b->e.angle_y, to_angle(b->target_dir.x, b->target_dir.z));
        b->turn_sign = a < 0 ? -1 : 1;
        accel_profile_init(&b->fly_turn, 16.0f, -16.0f, (float)iabs(a), (float)(long)(v * 256.0f));
        b->aim_angle = b->e.angle_y;
        b->step = 0;
        b->speed = 0.0f;
        break;
    case 6:                                         // à l'opposé, puis au centre dans la seconde moitié
        b->target_point = gd_zero;
        if (first_half(b)) {
            Vec3f p = b->e.pos;
            p.y = 0.0f;
            vec3_normalize_xz(&p);
            b->target_point.x = p.x * -100.0f;
            b->target_point.z = p.z * -100.0f;
        }
        action_point(b, &b->target_point);
        break;
    case 7:
        take_point(b);
        break;
    case 9:
        if (b->step == 2)
            next_action(b);
        break;
    }
}

static void ph_land(Gol *b, long step) {
    switch (step) {
    case 0:
        animate(b);
        if (b->step)
            break;
        b->e.pos.y = bezier(landing_curve, 3, blending(b) ? 0.0f : b->e.motion_frame / 50.0f);
        if (frame(b, 2.0f))
            se(b, SE_FLAP);
        if (frame(b, 11.0f))
            dust(b);
        if (frame(b, 50.0f)) {
            int_list_clear(b->hit_list);
            pillars(b, &b->e.pos);
            shock(b, &b->e.pos);
            se(b, SE_LAND);
            camera_quake(1);
            strike_here(b, AT_LAND, mv_main()->f[3], 7.0f);
            at_ground(b);
            b->step = 1;
        }
        break;
    case 4:
        motion(b, M_LAND);
        slot(b, SL_SHOW_TARGET);
        at_air(b);
        flags(b, 0x36, 0);
        b->step = 0;
        break;
    case 5:
        at_ground(b);
        break;
    case 6:
        action_point(b, &b->e.pos);
        break;
    case 7:
        take_pos(b);
        break;
    case 9:
        if (!finished(b))
            break;
        if (b->e.phase == PH_LAND_HALF)
            send(b, PH_ROAR);
        else if (b->e.phase == PH_LAND_DEATH)
            send(b, PH_DYING);
        else
            next_action(b);
        break;
    }
}
// Il réapparaît là où il s'est envolé. Le GC tire aussi un point près de la cible, mais ne s'en sert pas (étape 7 :
// il « va » à sa propre position).
static void ph_fly_in(Gol *b, long step) {
    switch (step) {
    case 0:
        fade_in(b);
        ph_land(b, 0);
        break;
    case 4:
        fade_speed(b, 0.008f);
        ph_land(b, 4);
        se(b, SE_APPEAR_AIR);
        break;
    case 5:
        b->boss_flags &= ~GF_FADING;
        ph_land(b, 5);
        break;
    default:
        ph_land(b, step);
        break;
    }
}

static void ph_roar(Gol *b, long step) {
    switch (step) {
    case 0:
        animate(b);
        if (frame(b, 20.0f))
            snd_play_adx_effect("draroar.adx");
        break;
    case 4:
        motion(b, M_ROAR);
        slot(b, SL_HIDE_TARGET);
        at_ground(b);
        flags(b, 0x30, 6);
        slot(b, SL_INVINCIBLE);
        break;
    case 5:
        slot(b, SL_VULNERABLE);
        break;
    case 6:
        action_point(b, &b->e.pos);
        break;
    case 7:
        take_pos(b);
        break;
    case 9:
        if (finished(b))
            next_action(b);
        break;
    }
}

// ---- plongeon, copies, sortie du sol ----------------------------------------------------------------
static void under_enter(Gol *b) {
    slot(b, SL_SHOW_TARGET);
    at_under(b);
    flags(b, 0x30, 7);
}

// virage en 60 images : accélération sur 35, freinage sur 25
static void turn_start(Gol *b, long to) {
    float d = (float)angle_diff_s16(b->e.angle_y, to), r = b->turn_rate;
    b->turn_a2 = -((d - r * 0.5f * 35.0f) * 2.0f) / 1500.0f;
    b->turn_v2 = -(b->turn_a2 * 25.0f);
    b->turn_a1 = -(b->turn_a2 * 25.0f + r) / 35.0f;
    b->turn_off = (b->turn_a1 * 0.5f * 35.0f + r) * 35.0f;
    b->turn_from = b->e.angle_y;
    b->turn_frame = 0.0f;
}
static long turn_step(Gol *b) {
    float f = b->turn_frame += 1.0f;
    if (f > 60.0f)
        return 1;
    if (f <= 35.0f)
        b->e.angle_y = b->turn_from + (long)(f * (b->turn_a1 * 0.5f * f + b->turn_rate));
    else {
        f -= 35.0f;
        b->e.angle_y = b->turn_from + (long)(f * (b->turn_a2 * 0.5f * f + b->turn_v2) + b->turn_off);
    }
    return 0;
}

static void ph_dive(Gol *b, long step) {
    float f;
    switch (step) {
    case 0:
        animate(b);
        switch (b->step) {
        case 0:
            flap(b);
            if (turn_step(b)) {
                b->turn_rate = 0.0f;
                b->e.angle_y = b->aim_angle;
                b->step = 2;
                motion(b, M_DIVE);
            }
            break;
        case 2:
            if (frame(b, 14.0f)) {
                flags(b, 0x30, 0);
                b->count = 0;
                b->step = 3;
            }
            break;
        case 3:
            b->speed += b->speed_c;
            enemy_move_probe_stop_update_floor(b, b->target_dir.x, b->target_dir.z, b->speed);
            b->e.pos.y = bezier(dive_curve, 3, (float)b->count / 60.0f);
            b->count++;
            if (frame(b, 39.0f)) {
                b->step = 4;
                se(b, SE_DIVE);
            }
            break;
        case 4:
        case 5:
            enemy_move_probe_stop_update_floor(b, b->target_dir.x, b->target_dir.z, b->speed_b);
            b->e.angle_x = angle_approach(b->e.angle_x, 0x4000, 0x400);
            if (b->roll < 0x2811)
                b->roll += 0x117;
            b->e.angle_z += b->roll;
            b->e.pos.y = bezier(dive_curve, 3, (float)b->count / 60.0f);
            b->count++;
            if (b->mouth.y <= -50.0f && b->step == 4) {
                b->step = 5;
                se(b, SE_BURST);
            }
            if (b->e.pos.y <= 0.0f && !b->landed) {
                burst(b);
                b->landed = 1;
                slot(b, SL_INVINCIBLE);
                slot(b, SL_SPHERES_OFF);
                b->where = CAM_UNDER;
            }
            if (b->count > 59) {
                b->step = 6;
                b->boss_flags &= ~GF_ABOVE;
            }
            break;
        }
        break;
    case 4:
        motion(b, M_FLY);
        slot(b, SL_SHOW_TARGET);
        at_air(b);
        flags(b, 0, 0x36);
        b->step = b->count = b->landed = b->roll = 0;
        b->aim_angle = to_angle(b->target_dir.x, b->target_dir.z);
        b->target_distance += 5.0f;
        turn_start(b, b->aim_angle);
        if (b->target_distance >= 50.0f) {
            f = (50.0f - (b->target_distance - 50.0f)) * 2.0f / 30.0f;
            b->speed_b = 5.0f / 3.0f;
            b->speed_c = f / 30.0f;
            b->speed = 5.0f / 3.0f - f;
        } else {
            b->speed = b->speed_b = b->target_distance / 60.0f;
            b->speed_c = 0.0f;
        }
        break;
    case 5:
        b->e.angle_x = b->e.angle_z = 0;
        break;
    case 6:
        sector_point(b, &b->target_point);
        action_point(b, &b->target_point);
        break;
    case 7:
        take_point(b);
        TObjEneDD_ST_update_target_direction(b);
        break;
    case 9:
        if (b->step == 6)
            next_action(b);
        break;
    }
}

static void ph_copies(Gol *b, long step) {          // attend la fin des copies, puis en laisse de nouvelles en sortant
    switch (step) {
    case 4:
        under_enter(b);
        slot(b, SL_INVINCIBLE);
        slot(b, SL_SPHERES_OFF);
        break;
    case 5:
        if (b->e.current_hp > 0)
            make_copies(mv_main()->i[4]);
        slot(b, SL_VULNERABLE);
        slot(b, SL_SPHERES_ON);
        break;
    case 9:
        if (!copies_alive())
            next_action(b);
        break;
    }
}

#define GRAVITY (-0.4017857f)
static void ph_emerge(Gol *b, long step) {
    Vec3f *p = &b->e.pos;
    switch (step) {
    case 0:
        switch (b->step) {
        case 0:
            if (++b->count >= 100) {                // vise le centre, à 110 au plus
                b->step = 1;
                b->boss_flags |= GF_ABOVE;
                b->vel.x = -p->x;
                b->vel.y = 0.0f;
                b->vel.z = -p->z;
                float d = vec3_normalize_xz(&b->vel);
                if (d > 110.0f)
                    d = 110.0f;
                b->speed = 0.0f;
                b->e.angle_x = 0;
                if (d > 100.0f) {
                    b->speed = d / (njSqrt(298.66666f) + 37.333333f);
                    b->e.angle_x = to_angle(b->speed, 15.0f);
                }
                b->e.angle_y = to_angle(b->vel.x, b->vel.z);
                b->speed_b = 15.0f;
                b->vel.x *= b->speed;
                b->vel.z *= b->speed;
                advance(p, &b->vel, -11.333333f);
                p->y = -170.0f;
            }
            break;
        case 1:
            if (p->y > 0.0f) {
                b->step = 2;
                slot(b, SL_VULNERABLE);
                slot(b, SL_SPHERES_ON);
                b->where = CAM_AIR;
                burst(b);
                se(b, SE_BURST);
            }
            break;
        case 2:
            if (p->y > 110.0f)
                b->step = 3;
            break;
        case 3:
            if (b->speed_b < 0.0f && p->y < 220.0f) {
                b->step = 4;
                b->speed_c = b->speed_b * b->speed_b / 80.0f;
            }
            break;
        case 4:
            if (b->speed_b > 0.0f) {
                b->step = 5;
                b->speed_b = 0.0f;
                b->count = 0;
            }
            break;
        }
        switch (b->step) {
        case 1:
            advance(p, &b->vel, 1.0f);
            p->y += b->speed_b;
            break;
        case 2:
            advance(p, &b->vel, 1.0f);
            b->speed_b += GRAVITY;
            p->y += b->speed_b;
            break;
        case 3:
            animate(b);
            b->speed_b += GRAVITY;
            if (b->e.motion_frame >= 15.0f) {
                b->vel.x *= 0.98f;
                b->vel.z *= 0.98f;
            }
            advance(p, &b->vel, 1.0f);
            p->y += b->speed_b;
            b->e.angle_x = angle_approach(b->e.angle_x, 0, 0x80);
            break;
        case 4:
            animate(b);
            if (b->e.motion_index == M_FLY && frame(b, 5.0f))
                se(b, SE_FLAP);
            b->speed_b += b->speed_c;
            p->y += b->speed_b;
            b->vel.x *= 0.98f;
            b->vel.z *= 0.98f;
            advance(p, &b->vel, 1.0f);
            break;
        case 5:
            animate(b);
            if (frame(b, 5.0f))
                se(b, SE_FLAP);
            if (++b->count > 49)
                b->step = 6;
            break;
        }
        break;
    case 4:
        motion(b, M_EMERGE);
        animate(b);
        under_enter(b);
        b->step = b->count = 0;
        break;
    case 5:
        b->e.angle_x = 0;
        break;
    case 9:
        if (b->step == 6)
            send(b, PH_LAND);                       // l'atterrissage est aussi l'entrée suivante du script
        break;
    }
}

// ---- barrage : il tourne sur lui-même et crache quarante boules -------------------------------------------
static void barrage_shot(Gol *b) {
    Vec3f p;
    GdEnemy *t = b->shots & 1 ? 0 : get_player_by_id((b->shots >> 1) & 3);
    if (t && entity_is_alive(t)) {
        p = t->pos;
        p.x += (gol_rand(b) - 0.5f) * 100.0f;
        p.z += (gol_rand(b) - 0.5f) * 100.0f;
    } else {
        p.x = (gol_rand(b) - 0.5f) * 700.0f;
        p.y = 0.0f;
        p.z = (gol_rand(b) - 0.5f) * 700.0f;
    }
    gd_bullet_create(b, &p);
}
static void ph_spin(Gol *b, long step) {
    GdEnemy *e = &b->e;
    float f;
    switch (step) {
    case 0:
        switch (b->step) {
        case 0:
            animate(b);
            if (frame(b, 39.0f)) {
                b->step = 1;
                se(b, SE_DIVE);
            }
            break;
        case 1:
            animate(b);
            if (e->motion_frame > 22.0f)
                e->angle_x = (long)((e->motion_frame - 22.0f) / (e->motion_frames - 22.0f) * -16384.0f);
            if (finished(b)) {
                motion(b, M_EMERGE);
                b->step = 2;
            }
            break;
        case 2:
            animate(b);
            e->angle_x = 0;
            if (e->motion_frame > 22.0f) {
                b->roll = 0x1000;
                b->step = 3;
                b->barrage = 1;
            }
            break;
        case 3:
            b->roll += 0x40;
            if (b->roll > 0x2000)
                b->roll = 0x2000;
            if (++b->count > 3) {
                b->count = 0;
                if (++b->shots > 39) {
                    b->step = 4;
                    b->barrage = 0;
                }
                barrage_shot(b);
            }
            e->angle_x -= b->roll;
            break;
        case 4:
            b->roll -= 0x50;
            if (b->roll < 0x1300) {
                b->roll = 0x1300;
                e->angle_x -= b->roll;
                if (iabs((short)e->angle_x) <= 0x1300) {
                    e->angle_x = 0;
                    b->aim_angle = to_angle(-e->pos.x, -e->pos.z);
                    b->step = 5;
                }
            } else
                e->angle_x -= b->roll;
            break;
        case 5:
            animate(b);
            f = (float)angle_diff_s16(e->angle_y, b->aim_angle) * 0.3f;
            if ((f < 512.0f && f >= -512.0f) || finished(b)) {
                e->angle_y = b->aim_angle;
                b->step = 6;
            } else
                e->angle_y += (long)f;
            break;
        case 6:
            animate(b);
            break;
        }
        if (b->step == 1 || b->step == 2) {
            b->speed -= 0.5f;
            if (b->speed < 0.0f)
                b->speed = 0.0f;
            e->pos.y += b->speed;
        } else if (b->step >= 3 && b->step <= 5)
            e->pos.y -= 1.0f;
        if (b->step >= 1 && b->step <= 5 && e->pos.y < AIR_Y)
            e->pos.y = AIR_Y;
        break;
    case 4:
        motion(b, M_SPIN);
        slot(b, SL_SHOW_TARGET);
        at_air(b);
        flags(b, 0x30, 6);
        b->step = b->count = b->shots = b->roll = 0;
        b->speed = 13.0f;
        break;
    case 5:
        e->angle_x = 0;
        b->barrage = 0;
        break;
    case 9:
        if (b->step == 6)
            next_action(b);
        break;
    }
}

// ---- démos, mort ---------------------------------------------------------------------------------
static void ph_intro(Gol *b, long step) {
    Vec3f p;
    switch (step) {
    case 0:
        if (b->step)
            animate(b);
        else {
            animate(b);
            if (finished(b)) {
                b->step = 1;
                hud_lock(0);
                motion(b, M_STAND);
            }
            if (frame(b, 2.0f))
                snd_play_se_at_pos(SE_FLAP, 0, 0, 0);
            if (frame(b, 60.0f))
                snd_play_se_at_pos(SE_LAND, 0, 0, 0);
            if (frame(b, 63.0f)) {                  // il se pose : entre les deux pieds
                p.x = (b->nodes[N_FOOT_R].x + b->nodes[N_FOOT_L].x) * 0.5f;
                p.y = 0.0f;
                int_list_clear(b->hit_list);
                p.z = (b->nodes[N_FOOT_R].z + b->nodes[N_FOOT_L].z) * 0.5f;
                pillars(b, &p);
                shock(b, &b->e.pos);
            }
            if (frame(b, 75.0f))
                snd_play_se_at_pos(SE_GROWL, 0, 0, 0);
            if (frame(b, 105.0f))
                snd_play_adx_effect("dradeath.adx");
        }
        break;
    case 4:
        motion(b, M_STAND);
        b->where = CAM_GROUND;
        animate(b);
        b->step = 0;
        b->demo = gd_demo_create(b);
        motion(b, M_INTRO);
        hud_lock(1);
        local_player_request_interaction_phase();
        break;
    case 5:
        if (b->demo)
            b->demo->boss = 0;                      // elle rend la caméra à la prochaine image
        b->demo = 0;
        hud_lock(0);
        local_player_end_interaction_phase();
        break;
    case 9:
        if (b->step == 1)
            send(b, PH_NEXT);
        break;
    }
}

static void fall_hit(Gol *b, float x, float z, float radius) {
    Vec3f p;
    p.x = x;
    p.y = 0.0f;
    p.z = z;
    rotate_point_2d(&p.x, &p.z, b->e.angle_y);
    advance(&p, &b->e.pos, 1.0f);
    use_attack(b, AT_FALL);
    strike_at(b, &p, radius, 50.0f, 0);
    use_attack(b, AT_BODY);
    shock(b, &p);
}
static void body_hit(Gol *b) {                      // tout le corps touche le sol
    static const unsigned char at[7] = { N_BODY, 7, 9, 14, 15, 16, 17 };
    static const float radius[7] = { 15.0f, 12.0f, 12.0f, 11.0f, 11.0f, 11.0f, 11.0f };
    use_attack(b, AT_FALL);
    int_list_clear(b->hit_list);
    for (long i = 0; i < 7; i++)
        strike_at(b, &b->nodes[at[i]], radius[i], 50.0f, b->hit_list);
    use_attack(b, AT_BODY);
}
static void ph_dying(Gol *b, long step) {
    long i, ang[3];
    float f;
    switch (step) {
    case 0:
        animate(b);
        if (b->step) {
            if (++b->count == 50) {
                hud_lock(0);
                camera_restore_player_mode();
            }
            break;
        }
        if (frame(b, 60.0f) || frame(b, 98.0f)) {
            snd_play_se_at_pos(SE_FALL, 0, 0, 0);
            vibration_start_custom(5, 15, 3);
        }
        f = b->e.motion_frame;
        if (f < 25.0f || f >= 40.0f)
            gd_drop(&b->emitter[0]);
        else {                                      // dernier souffle
            ang[1] = 0;
            vec3_to_angles_bams(&b->mouth_dir, &ang[0], &ang[2]);
            if (b->emitter[0] == 0)
                b->emitter[0] = gd_particle(&b->mouth, ang, b->element->ptcl[7], 0);
            if (b->emitter[0]) {
                TParticleCtrl_set_position(b->emitter[0], &b->breath_fx);
                TParticleCtrl_set_rotation(b->emitter[0], ang);
            }
        }
        if (frame(b, 57.0f))
            fall_hit(b, -35.0f, 10.0f, 12.0f);
        if (frame(b, 88.0f))
            fall_hit(b, -60.0f, -20.0f, 25.0f);
        if (frame(b, 97.0f))
            body_hit(b);
        if (finished(b)) {
            b->step = 1;
            b->count = 0;
        }
        break;
    case 4: {
        DemoCam c = { 2, 0, 0, 0.0f, 0.5f };
        motion(b, M_DEATH);
        slot(b, SL_HIDE_TARGET);
        at_ground(b);
        flags(b, 0x36, 0);
        b->step = b->count = 0;
        snd_play_adx_effect("goldeath.adx");
        hud_lock(1);
        camera_set_mode(2);
        demo_camera_set_params(&c, 0x31C7);
        demo_camera_set_origin(&b->e.pos, &b->e.pos, &b->e.angle_x);
        break;
    }
    case 5:
        enemy_on_defeated(b);
        quest_flag_set_or_send(0x4F);
        b->e.entity_flags = 0x12008;
        ((void (*)(void *, long))VT174(b, 81))(b, 0);
        hud_lock(0);
        camera_restore_player_mode();
        drop_emitters(b);
        break;
    case 8:                                         // les copies meurent avec lui
        for (i = 1; i <= GD_COPIES; i++) {
            Gol *g = member(i);
            if (g && g->e.phase != PH_VANISH)
                send(g, PH_VANISH);
        }
        break;
    case 9:
        if (b->count > 49)
            send(b, PH_DEAD);
        break;
    }
}
static void ph_vanish(Gol *b, long step) {          // une copie s'étire et disparaît en six images
    float f;
    switch (step) {
    case 0:
        f = (float)b->count / 6.0f;
        b->e.scale.x = b->e.scale.z = (1.0f - f) * SCALE;
        b->e.scale.y = (f * 3.0f + 1.0f) * SCALE;
        b->count++;
        break;
    case 4:
        slot(b, SL_HIDE_TARGET);
        at_ground(b);
        flags(b, 0xB6, 0);
        b->count = 0;
        break;
    case 5:
        b->e.o.flags |= 1;
        break;
    case 9:
        if (b->count > 5)
            send(b, PH_DEAD);
        break;
    }
}
static void ph_dead(Gol *b, long step) {
    if (step == 4) {
        motion(b, M_DEATH);
        slot(b, SL_HIDE_TARGET);
        at_ground(b);
        flags(b, 0x36, 0);
        fade_speed(b, 0.005f);
    } else if (step == 0) {
        animate(b);
        if (fade_call(b, 4))
            b->e.o.flags |= 1;
    }
}

static void gol_run_phase(Gol *b, long phase, long step) {
    switch (phase) {
    case PH_NEXT:
        if (step == 9)
            next_action(b);
        break;
    case PH_WALK: ph_walk(b, step); break;
    case PH_BREATH: ph_breath(b, step); break;
    case PH_TAIL: ph_tail(b, step); break;
    case PH_TAKEOFF: ph_takeoff(b, step); break;
    case PH_FLY: ph_fly(b, step); break;
    case PH_LAND:
    case PH_LAND_HALF:
    case PH_LAND_DEATH: ph_land(b, step); break;
    case PH_ROAR: ph_roar(b, step); break;
    case PH_DIVE: ph_dive(b, step); break;
    case PH_EMERGE: ph_emerge(b, step); break;
    case PH_DYING: ph_dying(b, step); break;
    case PH_VANISH: ph_vanish(b, step); break;
    case PH_DEAD: ph_dead(b, step); break;
    case PH_INTRO: ph_intro(b, step); break;
    case PH_SPIN: ph_spin(b, step); break;
    case PH_WALK_OUT: ph_walk_out(b, step); break;
    case PH_WALK_IN: ph_walk_in(b, step); break;
    case PH_FLY_OUT: ph_fly_out(b, step); break;
    case PH_FLY_IN: ph_fly_in(b, step); break;
    case PH_COPIES: ph_copies(b, step); break;
    }
}

// ---- rendu -------------------------------------------------------------------------------------
static void node_callback(void) {                   // appelée avant chaque nœud dessiné
    Gol *b = cb_boss;
    long n = cb_node++;
    if (n == NODE_MOUTH) {
        enemy_camera_calc_point(&mouth_points[0], &b->mouth);
        enemy_camera_calc_point(&mouth_points[1], &b->mouth_dir);
        enemy_camera_calc_point(&mouth_points[2], &b->breath_fx);
        advance(&b->mouth_dir, &b->mouth, -1.0f);
    }
    if (n == gd_nodes[cb_next])
        enemy_camera_calc_point(&gd_zero, &b->nodes[cb_next++]);
}

// Le GC fait un dessin à blanc avec un arbre sans polygones ; quand le boss est invisible, ses points suivent sa position.
static void shift_points(Gol *b) {
    Vec3f d = b->e.pos;
    advance(&d, &b->drawn_at, -1.0f);
    advance(&b->mouth, &d, 1.0f);
    advance(&b->breath_fx, &d, 1.0f);
    for (long i = 0; i < GD_NODES; i++)
        advance(&b->nodes[i], &d, 1.0f);
    b->drawn_at = b->e.pos;
}

// un pied entre la caméra et le joueur ?
static long hides_player(Gol *b) {
    long p = b->e.phase;
    Vec3f eye, v, w;
    if (p == PH_DEAD)
        return 1;
    if (camera_ctrl == 0 || camera_ctrl->player == 0 || p == PH_INTRO || p == PH_DYING || p == PH_VANISH
        || b->where != CAM_GROUND)
        return 0;
    eye = camera_ctrl->eye;
    v.x = camera_ctrl->player->pos.x - eye.x;
    v.y = 0.0f;
    v.z = camera_ctrl->player->pos.z - eye.z;
    float far = vec3_normalize_xz(&v);
    for (long i = N_FOOT_R; i < N_FOOT_R + 4; i++) {
        w.x = b->nodes[i].x - eye.x;
        w.y = 0.0f;
        w.z = b->nodes[i].z - eye.z;
        float d = vec3_normalize_xz(&w);
        if (d + 12.0f < far && d * njInvertSqrt(d * d + 144.0f) <= w.x * v.x + w.z * v.z)
            return 1;
    }
    return 0;
}

static void place_model(Gol *b, float y, float flat) {
    Vec3f p = b->e.pos;
    p.y = y;
    njPushMatrixEx();
    njTranslateEx(&p);
    if (flat != 1.0f)                               // ombre : aplatie dans le repère du monde
        njScale(0, 1.0f, flat, 1.0f);
    njRotateY(0, b->e.angle_y);
    njRotateX(0, b->e.angle_x);
    njRotateZ(0, b->e.angle_z);
    njScale(0, b->e.scale.x, b->e.scale.y, b->e.scale.z);
}

static void draw_shadow(Gol *b) {
    unsigned long saved = _nj_control_3d_flag_;
    place_model(b, 2.0f, 0.0005f);
    b->e.model = gd_model->entry[MODEL_SHADOW].object;
    _nj_control_3d_flag_ |= 0x10;
    njSetConstantMaterial(gd_shadow_color);
    entity_draw_simple_motion(b);
    _nj_control_3d_flag_ = saved;
    njPopMatrixEx();
}

static void gol_render(Gol *b) {
    unsigned long saved;
    if (is_edit_mode() || (b->boss_flags & GF_DEFEATED))
        return;
    saved = _nj_control_3d_flag_;
    if (b->e.pos.y > UNDER_Y && visible(b)) {
        if (b->e.pos.y >= -5.0f && b->e.phase != PH_VANISH && !(b->boss_flags & GF_FADING))
            draw_shadow(b);
        njSetTexture(b->e.texlist);
        nj_control_3d_clear_0x400();
        if (hides_player(b))
            camera_fade_start(&b->fade);
        else
            camera_fade_stop(&b->fade);
        if (camera_fade_is_active(&b->fade))
            fade_call(b, 6);
        // au-delà de deux dragons, modèle allégé : même squelette
        b->e.model = gd_model->entry[copies_alive() >= 2 ? MODEL_LIGHT : MODEL_FULL].object;
        place_model(b, b->e.pos.y, 1.0f);
        njCnkSetSimpleLightIntensity(light_params_8C428D80.diffuse * 0.5f, light_params_8C428D80.ambient * 0.5f);
        cb_boss = b;
        cb_node = cb_next = 0;
        set_object_node_callback(node_callback);
        enemy_draw_select_render_state();
        entity_draw_simple_motion(b);
        FUN_8c39ec04();
        set_object_node_callback(0);
        set_area_cnk_light_intensity(light_cnk_simple);
        njPopMatrixEx();
        njSetConstantAttr(0xFF00, 0);
        b->drawn_at = b->e.pos;
    } else
        shift_points(b);
    _nj_control_3d_flag_ = saved | 0x400;
    TObject_render_nodes(&b->child_root);
    _nj_control_3d_flag_ = saved;
}

}
