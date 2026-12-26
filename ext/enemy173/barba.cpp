// Phase 173, lot A (docs/dc/286-barba-ray.md) : boss Barba Ray (TBoss7DeRolLeC, type 0xCB) de PSO Ep1&2 GameCube sur
// le DC.
//
// Réécriture DC de la classe GC (802E6880..802F0E00, création 802ED900) : parent DC TObjEneDD_ST, formes de
// De Rol Le DC (decomp/tests/mwshc/units/TBoss2DeRolLe.cpp, même dessin, mêmes phases de base) ; les phases
// neuves (nage en profondeur, écrevisses, pointes, frappes groupées, rayon) suivent le comportement GC. Rien
// n'est écrit dans les données de De Rol Le, aucune de ses fonctions n'est appelée.
//
// Vtable : copie de celle de TObjEneDD_ST (8C26DB1C) au chargement ; slots propres : 0..3, 13 nom, 37, 53..59,
// 69..71, 93 phases, 94 sphères, 110 et 111 mode édition.
// Étapes d'une phase : 6 avant l'entrée (cible), 4 entrée, 8 puis 0 chaque image, 9 enchaînement, 5 sortie.
// @flags -O4
// @bml173 bm_boss7_de_rol_le_c.bml zone173_barba.bml bm_boss7_crawfish.bml zone173_crawfish.bml
// @se173 0x4003B213 0x4003A312 0x4003A809 0x4003A303 0x40039704 0x40039905 0x40039906 0x40039902 0x40039E01 0x40039E00 0x40039D11 0x40039E0F 0x4003A310 0x4003A107 0x40039F08 0x40039614 0x40039E0D 0x4003990E 0x4003A80A 0x4003A80B 0x4003A80C
#include "include/enemy173.h"
#include "include/barba.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
struct WindowCtrl { char _pad_0000[0x20]; unsigned long block_flags; };
struct LightParams { Vec3f dir, vec; float specular, diffuse, ambient; };
struct DemoCam { char kind, flag; short f_02; float f_04, f_08; };
struct DemoState { char kind, flag; unsigned short flags; };
struct CsnHit { long f_00; Vec3f *point; };
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04;                                       // 8C45C994
extern WindowCtrl *window_ctrl;                           // 8C480920
extern BrObj *rader_map_core;                             // 8C4E64D8
extern BrState *map_enemy_states;                         // 8C47F810
extern LightParams light_params_8C428D80;                 // 8C428D80
extern void *light_cnk_simple;                            // 8C428DCC
extern unsigned long _nj_control_3d_flag_;                // 8C58C910
extern float _nj_unit_matrix_[];                          // 8C411000
extern unsigned long num_players;                         // 8C478374
extern BrEnemy *entity_list[];                            // 8C477D40
extern void *TObjEneDD_ST_vtable[];                       // 8C26DB1C (2 + 110 mots)
// @sym 8C4EA2E0 obj_heap
extern unsigned long difficulty;                          // 8C480EC0
// @sym 8C480EC0 difficulty
// @sym 8C45C994 tl_04
// @sym 8C480920 window_ctrl
// @sym 8C4E64D8 rader_map_core
// @sym 8C47F810 map_enemy_states
// @sym 8C428D80 light_params_8C428D80
// @sym 8C428DCC light_cnk_simple
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C411000 _nj_unit_matrix_
// @sym 8C478374 num_players
// @sym 8C477D40 entity_list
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
void *IntList_ctor(void *l, long n);                                  // 8C0F3734
// @sym 8C0F3734 IntList_ctor
void *IntList_dtor(void *l, short del);                               // 8C0F374C
// @sym 8C0F374C IntList_dtor
void int_list_clear(void *l);                                         // 8C073534
// @sym 8C073534 int_list_clear
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);// 8C03D954
// @sym 8C03D954 TBinModel_load_bml
void TBinModel_release(void *m, long a);                              // 8C03DF84
// @sym 8C03DF84 TBinModel_release
NjObject *object_tree_get_node(NjObject *root, long n);               // 8C03F2CC
// @sym 8C03F2CC object_tree_get_node

void TObjEnemy_call_init_from_enemy_entry(void *e, void *rec);        // 8C05A388
// @sym 8C05A388 TObjEnemy_call_init_from_enemy_entry
void enemy_reset_map_state_entry(void *e);                            // 8C05A2F0
// @sym 8C05A2F0 enemy_reset_map_state_entry
void TObjEnemy_init_position(void *e);                                // 8C059FD0
// @sym 8C059FD0 TObjEnemy_init_position
void TObjEnemy_setup_collision_spheres(void *e, BrSphere *s, long n); // 8C05B2BC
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
void entity_set_attribute_abeast(void *e);                            // 8C05B9D4
// @sym 8C05B9D4 entity_set_attribute_abeast
void entity_free_collision_spheres(void *e);                          // 8C052480
// @sym 8C052480 entity_free_collision_spheres
void entity_spheres_place_from_offsets(void *e, Vec3f *offs);         // 8C05B33C
// @sym 8C05B33C entity_spheres_place_from_offsets
void collision_sphere_set_high_mask(BrSphere *s);                     // 8C05B538
// @sym 8C05B538 collision_sphere_set_high_mask
void collision_sphere_set_low_mask(BrSphere *s);                      // 8C05B548
// @sym 8C05B548 collision_sphere_set_low_mask
void TObjEneDD_ST_init_retarget_interval(void *e, long n);            // 8C05C2A0
// @sym 8C05C2A0 TObjEneDD_ST_init_retarget_interval
void TObjEneDD_ST_init_los_check_interval(void *e, long n);           // 8C05C518
// @sym 8C05C518 TObjEneDD_ST_init_los_check_interval
void TObjEneDD_ST_set_target_player(void *e, void *p);                // 8C05C234
// @sym 8C05C234 TObjEneDD_ST_set_target_player
void TObjEneDD_ST_clear_target(void *e);                              // 8C05C284
// @sym 8C05C284 TObjEneDD_ST_clear_target
void TObjEneDD_ST_set_target_id(void *e, unsigned long id);           // 8C05C1F4
// @sym 8C05C1F4 TObjEneDD_ST_set_target_id
// @sym 8C05BE44 is_online_game
// @sym 8C05BE74 boss_is_floor_leader
void send_subcommand_immediate(void *cmd);                            // 8C036C30
// @sym 8C036C30 send_subcommand_immediate
extern void (*ext365_boss_net)(void *cmd);                            // zone190.cpp
long entity_is_alive(void *e);                                        // 8C05B638
// @sym 8C05B638 entity_is_alive
long entity_is_active_target(void *e);                                // 8C05B5B4
// @sym 8C05B5B4 entity_is_active_target
float entity_rand_float(void *e);                                     // 8C04ADF8
// @sym 8C04ADF8 entity_rand_float
void enemy_on_defeated(void *e);                                      // 8C05A4F0
// @sym 8C05A4F0 enemy_on_defeated
void entity_send_set_entry_cleared(void *e);                          // 8C09EA34
// @sym 8C09EA34 entity_send_set_entry_cleared
void quest_flag_set_or_send(long flag);                               // 8C177B24
// @sym 8C177B24 quest_flag_set_or_send
long boss_any_player_in_photon_chain(void);                           // 8C05BE80
// @sym 8C05BE80 boss_any_player_in_photon_chain
void LockOn_offer_object_as_target_wrap(void *e);                     // 8C05A464
// @sym 8C05A464 LockOn_offer_object_as_target_wrap
long radar_add_marker_scaled(Vec3f *p, long color, short kind, short flags, float scale);// 8C103200
// @sym 8C103200 radar_add_marker_scaled
void vec3_scale_distance_from_camera(Vec3f *p, Vec3f *out, float k);  // 8C05BE8C
// @sym 8C05BE8C vec3_scale_distance_from_camera
BrEnemy *get_player_by_id(long id);                                   // 8C021EF8
// @sym 8C021EF8 get_player_by_id
// @sym 8C428D48 local_slot
// @sym 8C45C904 current_floor
#include "include/chief.h"
void attack_probe_strike_at_point_listed(void *e, Vec3f *p, AttackDesc173 *d, void *list);// 8C05B694
// @sym 8C05B694 attack_probe_strike_at_point_listed
void attack_probe_strike2_at_point(void *e, Vec3f *p, AttackDesc173 *d);// 8C05B840
// @sym 8C05B840 attack_probe_strike2_at_point
void TObjMotion_set_motion(void *e, short m);                         // 8C01C838
// @sym 8C01C838 TObjMotion_set_motion
void TObjMotion_advance_motion(void *e);                              // 8C01C5F0
// @sym 8C01C5F0 TObjMotion_advance_motion
long TObjMotion_frame_reached(void *e, float frame);                  // 8C01CF68
// @sym 8C01CF68 TObjMotion_frame_reached
long find_floor_below_point(Vec3f *p, Vec3f *out);                    // 8C042550
// @sym 8C042550 find_floor_below_point
CsnHit *csnVector(Vec3f *a, Vec3f *b, long mask);                     // 8C011214
// @sym 8C011214 csnVector
long is_edit_mode(void);                                              // 8C03D67C
// @sym 8C03D67C is_edit_mode

void camera_quake(long k);                                            // 8C0A2234
// @sym 8C0A2234 camera_quake
void camera_set_mode(long m);                                         // 8C0A24A8
// @sym 8C0A24A8 camera_set_mode
void camera_restore_player_mode(void);                                // 8C0A2508
// @sym 8C0A2508 camera_restore_player_mode
DemoState *demo_camera_get_params(void);                              // 8C0A5748
// @sym 8C0A5748 demo_camera_get_params
void demo_camera_set_params(DemoCam *p, long fov);                    // 8C0A5764
// @sym 8C0A5764 demo_camera_set_params
void local_player_request_interaction_phase(void);                    // 8C05BEFC
// @sym 8C05BEFC local_player_request_interaction_phase
void local_player_end_interaction_phase(void);                        // 8C05BF28
// @sym 8C05BF28 local_player_end_interaction_phase
long snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);         // 8C05FF54
// @sym 8C05FF54 snd_play_se_at_pos
long snd_play_se_for_owner(long id, void *owner, Vec3f *pos, long a, long b);// 8C0600D8
// @sym 8C0600D8 snd_play_se_for_owner

void TParticleCtrl_suppress_emission(void *c);                        // 8C0A75E0
// @sym 8C0A75E0 TParticleCtrl_suppress_emission
void TParticleCtrl_or_flags(void *c, unsigned short f);               // 8C0A79A0
// @sym 8C0A79A0 TParticleCtrl_or_flags
void TParticleCtrl_set_position(void *c, Vec3f *p);                   // 8C0A796C
// @sym 8C0A796C TParticleCtrl_set_position
void TParticleCtrl_set_rotation(void *c, const long *ang);            // 8C0A79B0
// @sym 8C0A79B0 TParticleCtrl_set_rotation

float atan2f(float y, float x);                                       // 8C130718
// @sym 8C130718 atan2f
float njSin(long a);                                                  // 8C38BA4C
// @sym 8C38BA4C njSin
float njCos(long a);                                                  // 8C399094
// @sym 8C399094 njCos
float njSqrt(float x);                                                // 8C38C600
// @sym 8C38C600 njSqrt

void set_object_node_callback(void (*cb)(void));                      // 8C0C4AB8
// @sym 8C0C4AB8 set_object_node_callback
void enemy_camera_calc_point(const Vec3f *p, Vec3f *out);             // 8C05BCA0
// @sym 8C05BCA0 enemy_camera_calc_point
void enemy_load_camera_view_matrix(void);                             // 8C05BC94
// @sym 8C05BC94 enemy_load_camera_view_matrix
void render_state_8C39EBD4(void);                                     // 8C39EBD4
// @sym 8C39EBD4 render_state_8C39EBD4
void FUN_8c39ec04(void);                                              // 8C39EC04
// @sym 8C39EC04 FUN_8c39ec04
void nj_control_3d_clear_0x400(void);                                 // 8C05BE04
// @sym 8C05BE04 nj_control_3d_clear_0x400
void entity_draw_simple_motion(void *e);                              // 8C01CC90
// @sym 8C01CC90 entity_draw_simple_motion
void entity_draw_simple_multi_motion(void *e);                        // 8C01CD9C
// @sym 8C01CD9C entity_draw_simple_multi_motion
void set_area_cnk_light_intensity(void *l);                           // 8C0149C8
// @sym 8C0149C8 set_area_cnk_light_intensity
void njCnkSetSimpleLightIntensity(float d, float a);                  // 8C3B6C2C
// @sym 8C3B6C2C njCnkSetSimpleLightIntensity
void njSetConstantAttr(unsigned long a, unsigned long b);             // 8C399026
// @sym 8C399026 njSetConstantAttr
void njSetTexture(void *texlist);                                     // 8C38F718
// @sym 8C38F718 njSetTexture
void njPushMatrix(void *m);                                           // 8C397D24
// @sym 8C397D24 njPushMatrix
void njPushMatrixEx(void);                                            // 8C397DA8
// @sym 8C397DA8 njPushMatrixEx
void njPopMatrixEx(void);                                             // 8C397C50
// @sym 8C397C50 njPopMatrixEx
void njUnitMatrix(void *m);                                           // 8C388504
// @sym 8C388504 njUnitMatrix
void njGetMatrix(void *m);                                            // 8C3912E8
// @sym 8C3912E8 njGetMatrix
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
void njCalcPoint(void *m, const Vec3f *v, Vec3f *out);                // 8C3CB1C0
// @sym 8C3CB1C0 njCalcPoint
void njSetCnkCurrentMotion(void *m, float frame);                     // 8C3B8838
// @sym 8C3B8838 njSetCnkCurrentMotion
void njCnkMotionTranslate(void *m, NjObject *o, long a);              // 8C3B8CE0
// @sym 8C3B8CE0 njCnkMotionTranslate

// ---- données propres ---------------------------------------------------------------------------
static const char br_class_name[] = "TBoss7DeRolLeC";
static const char *const br_model_names[6] = {
    "boss2_b_derorure_body.nj", "boss2_b_derorure_tentacle.nj", "boss2_b_helm_break.nj", "boss2_b_shell_break.nj",
    "ikada_h_hahen.nj", "hige_at01_tentacle.nj" };
static const char *const br_motion_names[21] = {
    "beam02_boss2_b_body.njm", "beamwait_boss2_b_body.njm", "beam_a_boss2_b_body.njm", "beam_b_boss2_b_body.njm",
    "beam_c_boss2_b_body.njm", "bite_lloop_boss2_b_body.njm", "bite_rloop_boss2_b_body.njm",
    "ed_boss2_b_derorure_body.njm", "op_boss2_b_derorure_body.njm", "fd02_boss2_b_body.njm", "fjump_boss2_b_body.njm",
    "forward_boss2_b_body.njm", "lrjump_boss2_b_body.njm", "l_bite_boss2_b_body.njm", "rljump_boss2_b_body.njm",
    "r_bite_boss2_b_body.njm", "scatter_boss2_b_body.njm", "tloop_boss2_b_tentacle.njm",
    "hige_down_hige_down_tentacle.njm", "hige_up_hige_up_tentacle.njm", "hige_wait_hige_wait_tentacle.njm" };
static const BmlDesc173 br_bml = { "zone173_barba.bml", br_model_names, br_motion_names, 6, 21 };

enum { M_INTRO = 0, M_SWIM = 1, M_UPSIDE = 2, M_PADS = 3, M_LEAP = 4, M_CROSS_L = 5, M_CROSS_R = 6, M_RAM_L = 7,
       M_RAM_R = 8, M_HOLD_L = 9, M_HOLD_R = 10, M_SCATTER = 11, M_LASER_IN = 12, M_LASER = 13, M_LASER_OUT = 14,
       M_LASER_WAIT = 15, M_DEATH = 16 };
// mode 1 boucle, 2 suite, 3 arrêt ; 0x80000000 : sans fondu
static BrMotionDef br_motions[17] = {
    { 3, 0, 8, 0.7f, 0xC0000000 }, { 1, 0, 11, 0.6f, 0 }, { 1, 0, 9, 1.0f, 0 }, { 3, 0, 0, 0.4f, 0 }, { 2, 1, 10, 0.3f, 0 },
    { 2, 1, 14, 0.5f, 0 }, { 2, 1, 12, 0.5f, 0 }, { 2, 9, 15, 0.28f, 0 }, { 2, 10, 13, 0.28f, 0 }, { 1, 0, 6, 2.0f, 0 },
    { 1, 0, 5, 2.0f, 0 }, { 3, 0, 16, 0.6f, 0 }, { 2, 15, 2, 0.4f, 0 }, { 3, 0, 3, 0.3f, 0 }, { 2, 1, 4, 0.4f, 0 },
    { 1, 0, 1, 0.5f, 0 }, { 3, 0, 7, 0.7f, 0 } };
// nœud du modèle -> nodes[]
static const unsigned char br_nodes[BR_NODES + 1] = { 0x18, 0x1A, 0x1C, 0x1D, 0x1E, 0x1F, 0x22, 0x45, 0x4A, 0x5F, 0x60,
                                                      0x61, 0x62, 0x63, 0x64, 0x65, 0x66, 0x67, 0x68, 0x69, 0xFF };
enum { N_HEAD = 6, N_WAKE1 = 7, N_WAKE2 = 8, N_NEAR = 18 };
// Plaques de la carapace, cachées quand l'articulation i est brisée : surfaces 1 + 2i et 2 + 2i du modèle. Le GC coupe
// la peau des os 0x62.. et 0x19/0x1C (804736E4, 8047370C) ; ici ces os portent les sommets d'autres surfaces, il ne faut
// pas les cacher. Les surfaces, elles, n'ont aucun sommet.
#define BR_PLATE(k) (1 + (k))       // k = 2i ou 2i + 1
// couloirs autour du radeau : 0 gauche, 1 devant, 2 droite, 3 derrière, 4 centre, puis les mêmes en profondeur
static const Vec3f br_lanes[10] = {
    { -175.0f, 7.0f, 25.0f }, { 0.0f, 7.0f, 500.0f }, { 175.0f, 7.0f, 25.0f }, { 0.0f, 7.0f, -250.0f },
    { 0.0f, 7.0f, 25.0f }, { -205.0f, -100.0f, 25.0f }, { 0.0f, -100.0f, 530.0f }, { 205.0f, -100.0f, 25.0f },
    { 0.0f, -100.0f, -280.0f }, { 0.0f, -100.0f, 25.0f } };
static const Vec3f br_muzzle[4] = { { 0.0f, 0.0f, 0.0f }, { 0.0f, 0.0f, 1.0f }, { 0.0f, 0.0f, 4.0f }, { 0.0f, 0.0f, 13.0f } };
static const Vec3f br_zero = { 0.0f, 0.0f, 0.0f };
static const signed char splash_segments[3] = { 0, 5, 9 };
static const float splash_ranges[3] = { 32.0f, 30.0f, 30.0f };
static long br_variant[7] = { 0x43610000, 0, 0x600, 0, 0, 0, 0 };     // 225,0 ; rotation 0x600
static BrSphere br_sphere = { { 0.0f, 0.0f, 0.0f }, 25.0f, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f };
#define SCALE 2.5f
#define TO_ANGLE (65536.0f / 6.283184f)
enum { P_WATER1 = 0x200, P_TRAIL1 = 0x208, P_TRAIL2 = 0x209, P_DEATH = 0x20C, P_SPLASH = 0x20F };
enum { PH_INTRO = 1, PH_PADS_L = 0xF, PH_LASER = 0x18, PH_SINK = 0x1B, PH_DYING = 0x1C, PH_DEAD = 0x1D };

Bp173 br_bp;
BinModel *br_model;
static Barba *br_boss;
static void *br_vt[2 + 112];
static void (*parent_shadow)(void *);
static NjObject *shell_node, *shell_child, no_shell[11];
static long cb_node, cb_next;                       // capture des nœuds pendant le dessin
static Barba *cb_boss;

static void *barba_dtor(Barba *b, short del);
static void barba_run_task(Barba *b);
static void barba_render(Barba *b);
static void barba_shadow(Barba *b) {
    if (b->e.spheres->flags & SPH_ON)
        parent_shadow(b);
}
static void barba_run_phase(Barba *b, long phase, long step);
static void barba_spheres(Barba *b);
static void barba_on_hit(Barba *b);
static void barba_render_edit(Barba *b) {}
static void nothing(void *b) {}
static const char *barba_get_name(Barba *b) { return "Barba Ray"; }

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

void ext173_barba_load_assets(void) {
    long i;
    br_boss = 0;
    ext365_boss_net = 0;
    BinModel *m = br_model = (BinModel *)syMalloc_wrap(0x440);
    if (m == 0)
        return;
    m->entry = 0;
    m->motion = 0;
    TBinModel_load_bml(m, 1, &br_bml, 0, 0, 0);
    if (m->entry == 0 || m->motion == 0 || m->entry[0].object == 0
        || (shell_node = object_tree_get_node(m->entry[0].object, 0x4D)) == 0) {
        TBinModel_release(m, 1);                    // fichier absent ou illisible : pas de boss
        br_model = 0;
        return;
    }
    shell_child = shell_node->child;
    for (i = 0; i < 11; i++) {                      // onze nœuds vides, pour garder le rang des suivants
        NjObject *n = &no_shell[i];
        for (long k = 0; k < (long)(sizeof(NjObject) / 4); k++)
            ((long *)n)[k] = 0;
        n->evalflags = i < 10 ? 0xF : 0x1F;
        n->child = i < 10 ? n + 1 : 0;
    }
    ext173_bp_get(&br_bp);
    for (i = 0; i < 2 + 110; i++)
        br_vt[i] = TObjEneDD_ST_vtable[i];
    parent_shadow = (void (*)(void *))br_vt[2 + 3];
    br_vt[2 + 0] = (void *)barba_dtor;
    br_vt[2 + 1] = (void *)barba_run_task;
    br_vt[2 + 2] = (void *)barba_render;
    br_vt[2 + 3] = (void *)barba_shadow;
    br_vt[2 + 13] = (void *)barba_get_name;
    br_vt[2 + 37] = (void *)nothing;                // search_target
    for (i = 53; i < 60; i++)
        br_vt[2 + i] = (void *)nothing;             // statuts
    br_vt[2 + 69] = (void *)nothing;                // on_miss
    br_vt[2 + 70] = (void *)barba_on_hit;
    br_vt[2 + 71] = (void *)nothing;                // on_death
    br_vt[2 + 93] = (void *)barba_run_phase;        // nul dans la vtable DC du parent
    br_vt[2 + 94] = (void *)barba_spheres;
    br_vt[2 + 110] = (void *)nothing;
    br_vt[2 + 111] = (void *)barba_render_edit;
    br_fx_load();
    br_craw_load();
    hud_lock(1);                                    // jusqu'à la fin de la démo d'entrée, comme De Rol Le
}

void ext173_barba_release_assets(void) {
    br_fx_release();
    br_craw_release();
    if (br_model) {
        TBinModel_release(br_model, 1);
        br_model = 0;
    }
}

// ---- appui -------------------------------------------------------------------------------------
BrMoveBoss *br_move(void) { return (BrMoveBoss *)br_bp.move[MV_BOSS]; }
static float rnd(Barba *b) { return entity_rand_float(b); }
static float rnd2(Barba *b) { return (entity_rand_float(b) - 0.5f) * 2.0f; }      // -1..1
static long frame(Barba *b, float f) { return TObjMotion_frame_reached(b, f); }
static void se(long id, Vec3f *p) { snd_play_se_at_pos(id, p, 0, 0); }
static void animate(Barba *b) { TObjMotion_advance_motion(b); }
static void flags(Barba *b, long on, long off) { b->boss_flags = (b->boss_flags & ~off) | on; }
static void splash(Barba *b, float x, float z) {
    Vec3f p;
    p.x = x;
    p.y = -5.0f;
    p.z = z;
    br_splash(&p);
}
static void middle(const Vec3f *a, const Vec3f *c, Vec3f *out) {
    out->x = (a->x + c->x) * 0.5f;
    out->y = (a->y + c->y) * 0.5f;
    out->z = (a->z + c->z) * 0.5f;
}

static void parts_call(Barba *b, long slot) {       // 101 caché, 102 visible : le corps et les articulations
    ((Fn173)VT173(b, slot))(b);
    for (long i = 0; i < BR_JOINTS; i++)
        if (b->joints[i])
            ((Fn173)VT173(b->joints[i], slot))(b->joints[i]);
}
static void show(Barba *b) { parts_call(b, 102); }
static void hide(Barba *b) { parts_call(b, 101); }

static void place(Barba *b, long lane) {
    b->e.pos = br_lanes[lane];
    b->offset_y = 0.0f;
    b->e.angle_z = 0;
}
static void place_side(Barba *b, long lane) {       // accroché au radeau, à gauche ou à droite
    b->lane = lane;
    b->side = lane == 0 ? -1.0f : 1.0f;
    b->e.pos.x = b->side * 100.0f;
    b->e.pos.z = 10.0f;
    b->e.angle_z = lane == 0 ? 0x500 : -0x500;
    b->offset_y = 4.0f;
    b->e.motion_index = lane == 0 ? M_HOLD_L : M_HOLD_R;
}
static void tentacles(Barba *b, long state) {
    for (long i = 0; i < 4; i++)
        br_tentacle_request(b->tentacles[i], state);
}
static void tentacles_shrink(Barba *b, long on) {
    for (long i = 0; i < 4; i++)
        if (b->tentacles[i])
            b->tentacles[i]->shrink = on;
}
static void clear_vars(Barba *b) {
    b->step = b->count = b->count_b = b->frames = 0;
    b->side = b->vx = b->vy = b->vz = b->dvy = b->dvz = b->spin = b->sink = b->drift = 0.0f;
}

// ---- en ligne (doc 564) : le chef de l'étage choisit chaque action et l'envoie ; les autres la jouent
struct BarbaCmd {                                   // 6x19, 16 octets
    unsigned char sub, words;
    unsigned short id;
    unsigned char phase, rank, who, seed;           // who : couloir | cible << 4 (15 : aucune)
    unsigned short body, shell, bits;               // points restants ; bits 0-9 : articulations brisées
    unsigned char joint, durability;                // une articulation par envoi, en seizièmes ; numéro du chef << 4
};
#define BC_SHRINK 0x400                             // tentacules rentrées
#define BC_SHELL 0x800                              // carapace brisée
#define BC_REPEAT 0x1000                            // rappel de l'action en cours, pour celui qui arrive
#define BC_PADS 13                                  // bits 13-14 : pad_variant
#define RESEND 150

static float net_rand(Barba *b) {
    b->rnd = b->rnd * 1103515245 + 12345;
    return (float)((b->rnd >> 16) & 0x7FFF) / 32768.0f;
}
static const Script173 *script(void) { return ext173_scripts + ext173_script_first[difficulty > 3 ? 0 : difficulty]; }

static void transmit(Barba *b, long p, long bits) {
    BarbaCmd c;
    b->resend = 0;
    if (!is_online_game())
        return;
    for (long i = 0; i < BR_JOINTS; i++)
        if (b->joints[i] && b->joints[i]->broken)
            bits |= 1 << i;
    if (b->tentacles[0] && b->tentacles[0]->shrink)
        bits |= BC_SHRINK;
    if (b->boss_flags & BF_SHELL_BROKEN)
        bits |= BC_SHELL;
    c.sub = 0x19;
    c.words = sizeof(c) / 4;
    c.id = b->e.entity_id;
    c.phase = (unsigned char)p;
    c.rank = (unsigned char)b->script_index;
    c.who = (unsigned char)(b->lane_target | (b->target_id < 4 ? b->target_id : 15) << 4);
    c.seed = (unsigned char)b->rnd;
    c.body = (unsigned short)(b->body < 0 ? 0 : b->body);
    c.shell = (unsigned short)b->shell;
    c.bits = (unsigned short)(bits | b->pad_variant << BC_PADS);
    if (++b->joint_sent >= BR_JOINTS)
        b->joint_sent = 0;
    BrJoint *j = b->joints[b->joint_sent];
    c.joint = (unsigned char)(b->joint_sent | local_slot << 4);
    c.durability = (unsigned char)(j ? (j->durability + 15) >> 4 : 0);
    send_subcommand_immediate(&c);
}
static void set_phase(Barba *b, long p) {
    if (!leads())
        return;
    barba_run_phase(b, p, 6);
    b->rnd = (unsigned long)(rnd(b) * 256.0f);
    transmit(b, p, 0);
    TObjEnemy_set_phase(b, p);
}
static void net_receive(void *cmd) {
    BarbaCmd *c = (BarbaCmd *)cmd;
    Barba *b = br_boss;
    long i;
    if (b == 0 || c->id != b->e.entity_id || (b->boss_flags & BF_DEFEATED) || (c->joint & 15) >= BR_JOINTS || !chief_heard(c->joint >> 4))
        return;
    b->body = c->body;                              // les coups voyagent un par un (6x0A) : les points se recalent ici
    b->shell = c->shell;
    if ((c->bits & BC_SHELL) && !(b->boss_flags & BF_SHELL_BROKEN))
        flags(b, BF_SHELL_BROKEN | (b->e.phase == PH_INTRO ? BF_SHELL_HIDDEN : BF_SHELL_PARTS), 0);
    for (i = 0; i < BR_JOINTS; i++)
        if ((c->bits >> i & 1) && b->joints[i] && !b->joints[i]->broken)
            br_joint_break(b->joints[i]);
    BrJoint *j = b->joints[c->joint & 15];
    if (j && !j->broken && c->durability)
        j->durability = c->durability << 4;
    if ((c->bits & BC_REPEAT) && b->e.phase != PH_INTRO)
        return;
    if (b->e.phase >= 0x3A && b->e.phase <= 0x3D)   // en retard de quelques images sur le chef : les écrevisses qui restent sortent ici
        while (b->step < 9)
            br_craw_spawn(b, b->e.phase - 0x3A, b->step++);
    i = c->who >> 4;
    TObjEneDD_ST_set_target_id(b, i == 15 ? 0xFFFF : i);
    b->lane = b->lane_target = c->who & 15;
    b->script_index = c->rank;
    b->param = script()[c->rank].param;
    b->pad_variant = c->bits >> BC_PADS & 3;
    b->rnd = c->seed;
    tentacles_shrink(b, (c->bits & BC_SHRINK) != 0);
    if (b->e.phase == PH_INTRO) {                   // arrivé en plein combat : il le montre où il est
        show(b);
        place(b, b->lane);
        b->e.motion_index = M_SWIM;
        flags(b, b->lane < 5 ? 0 : BF_UNDER, 0);
    }
    TObjEnemy_set_phase(b, c->phase);
}

// entrée suivante du script ; les codes de 0x1E à 0x27 choisissent selon le couloir ou au hasard
static void next_action(Barba *b) {
    if (!leads())
        return;
    static const unsigned char by_lane[10][2] = { { 0, 0 }, { 5, 9 }, { 0, 0 }, { 3, 0xB }, { 0, 0 }, { 4, 0xA },
                                                  { 0xF, 0x10 }, { 0x11, 0x12 }, { 0x13, 0x14 }, { 0x15, 0x16 } };
    long d = difficulty > 3 ? 0 : difficulty, a;
    long n = ext173_script_first[4] - ext173_script_first[d];
    const Script173 *s = script();
    b->script_index++;
    if (b->script_index >= n || s[b->script_index].action == 0x45)
        b->script_index = 1;
    b->param = s[b->script_index].param;
    a = s[b->script_index].action;
    if (a == 0x1E)
        a = rnd2(b) > 0.0f ? 8 : 6;
    else if (a == 0x20)
        a = rnd2(b) > 0.0f ? 0xC : 0xE;
    else if (a > 0x1E && a < 0x28 && by_lane[a - 0x1E][0])
        a = by_lane[a - 0x1E][b->lane_target != 0];
    set_phase(b, a);
}

static void random_target(Barba *b) {
    long n = (long)num_players;
    if (n > 4)
        n = 4;
    TObjEneDD_ST_clear_target(b);
    if (n <= 0)
        return;
    long k = (long)((float)n * rnd(b));
    for (long i = 0; i < n; i++, k++) {
        if (k >= n)
            k = 0;
        BrEnemy *p = entity_list[k];
        if (entity_is_alive(p) && p == br_player(p->entity_id)) {
            TObjEneDD_ST_set_target_player(b, p);
            return;
        }
    }
}

// ---- profil de vitesse (trapèze) -------------------------------------------------------------------
static void trap_plan(BrTrapezoid *t) {             // comme De Rol Le DC : le freinage peut commencer avant 0
    float v2 = t->speed * t->speed, nd = -t->decel;
    float k = 1.0f / t->accel - 1.0f / nd, d = v2 / (nd * -2.0f) + t->distance;
    if (d < v2 * 0.5f * k)
        t->vmax = njSqrt(d * 2.0f / k);
    t->brake = t->vmax * t->vmax * 0.5f / nd + t->distance;
}
static void trap_set(BrTrapezoid *t, float accel, float decel, float vmax, float distance) {
    t->state = 0;
    t->accel = accel;
    t->decel = decel;
    t->vmax = vmax;
    t->speed = 0.0f;
    t->distance = distance < 0.0f ? -distance : distance;
    t->traveled = 0.0f;
    trap_plan(t);
}
static long trap_step(BrTrapezoid *t) {
    switch (t->state) {
    case 0:
        t->speed += t->accel;
        if (t->speed > t->vmax) {
            t->speed = t->vmax;
            t->state = 1;
        }
        break;
    case 1:
        if (t->traveled > t->brake) {
            t->speed -= t->decel;
            t->state = 2;
        }
        break;
    case 2:
        t->speed -= t->decel;
        if (t->speed < 0.0f) {
            t->speed = 0.0f;
            t->state = 3;
        }
        break;
    }
    t->traveled += t->speed;
    if (t->traveled > t->distance)
        t->traveled = t->distance;
    return t->state;
}
static float sign(float v) { return v > 0.0f ? 1.0f : v < 0.0f ? -1.0f : 0.0f; }

// ---- gueule : gerbe qui suit la bouche -------------------------------------------------------------
static void mouth_start(Barba *b) {
    br_drop(&b->mouth_ptcl);
    b->mouth_ptcl = br_particle(&b->mouth[0], 0, P_SPLASH, 0, 0, 0);
}
static void mouth_follow(Barba *b) {
    if (b->mouth_ptcl == 0)
        return;
    float x = b->mouth[0].x - b->mouth[1].x, y = b->mouth[0].y - b->mouth[1].y, z = b->mouth[0].z - b->mouth[1].z;
    long ang[3];
    ang[0] = -0x4000 - (long)(atan2f(y, njSqrt(x * x + z * z)) * TO_ANGLE);
    ang[1] = (long)(atan2f(x, z) * TO_ANGLE);
    ang[2] = 0;
    TParticleCtrl_set_position(b->mouth_ptcl, &b->mouth[0]);
    TParticleCtrl_set_rotation(b->mouth_ptcl, ang);
}

// ---- coups -------------------------------------------------------------------------------------
static void use_attack(Barba *b, long k) {
    TObjEnemy_reload_battle_params_keep_hp(b, br_bp.stats[BP_BOSS], br_bp.attack[k], br_bp.resist[BP_BOSS]);
}
void br_strike_tentacle(Barba *b, Vec3f *at) {
    AttackDesc173 d = { 0, 0.0f, 8.0f, 5.0f, 1 };
    use_attack(b, AT_TENTACLE);
    attack_probe_strike2_at_point(b, at, &d);
    use_attack(b, AT_BODY);
}
void br_joint_hurt(Barba *b, long damage) {
    b->body -= (long)((float)damage * 0.5f);
    se(SE_SPARK, &b->e.pos);
}
static void barba_on_hit(Barba *b) {
    long damage = b->e.max_hp - b->e.current_hp;
    if (b->boss_flags & BF_SHELL_BROKEN) {
        b->body -= damage;
        br_spark(&b->e.spheres->world, 2.0f, 8.0f);
        se(SE_SPARK, &b->se_pos);
    } else if ((b->shell -= damage) < 0) {
        b->shell = 0;
        b->boss_flags |= BF_SHELL_BROKEN | BF_SHELL_PARTS;
        se(SE_SHELL, &b->e.pos);
    }
    b->e.current_hp = b->e.max_hp;
    b->boss_flags |= BF_HURT;
    TObjEnemy_clear_damage_state(b);
}

// ---- création et destruction ---------------------------------------------------------------------------
void *ext173_barba_create(void *rec) {
    long i, k;
    if (br_model == 0)
        return 0;
    Barba *b = (Barba *)THeap_heap_alloc(obj_heap, sizeof(Barba));
    if (b == 0)
        return 0;
    TObjEneDD_ST_ctor(b, tl_04);
    for (char *c = (char *)&b->boss_flags; c < (char *)(b + 1); c++)
        *c = 0;
    TObject_ctor(&b->child_root, 0);
    BrEnemy *e = &b->e;
    e->o.vt = br_vt;
    e->o.name = br_class_name;
    e->o.size = sizeof(Barba);
    if (br_boss == 0) {
        br_boss = b;
        chief_slot = -1;
        ext365_boss_net = net_receive;
    }
    TObjEnemy_call_init_from_enemy_entry(b, rec);
    i = e->set_index;
    if (i >= 0 && i <= 0xB4F && (map_enemy_states[i].flags & 0x12008) == 0x12008)
        b->boss_flags |= BF_DEFEATED;
    enemy_reset_map_state_entry(b);
    TObjEnemy_init_position(b);
    e->model = br_model->entry[0].object;
    e->texlist = br_model->entry[0].texlist;
    TObjEnemy_setup_collision_spheres(b, &br_sphere, 1);
    e->motion_ctrl = 0;
    e->motion_table = br_motions;
    e->motion_list = br_model->motion;
    e->motion_index = M_INTRO;
    TObjMotion_set_motion(b, M_INTRO);
    TObjEnemy_init_battle_params(b, br_bp.stats[BP_BOSS], br_bp.attack[AT_BODY], br_bp.resist[BP_BOSS]);
    entity_set_attribute_abeast(b);
    e->variant_params = br_variant;
    TObjEnemy_set_drop_rt_index(b, 0x49);           // indice GC (phase 202 : tables Ep2 ; avant : 45, De Rol Le)
    e->wall_margin = 20.0f;
    TObjEneDD_ST_init_retarget_interval(b, 30);
    TObjEneDD_ST_init_los_check_interval(b, 30);
    b->body = br_move()->body;
    b->shell = br_move()->shell;
    e->max_hp = e->current_hp = 20000;
    for (i = 0; i < 12; i++)
        for (k = 0; k < 16; k += 5)
            b->shell_m[i][k] = 1.0f;
    for (i = 0; i < 4; i++) {
        for (k = 0; k < 16; k += 5)
            b->tentacle_m[i][k] = 1.0f;
        b->tentacles[i] = br_tentacle_create(b, b->tentacle_m[i], i);
    }
    for (i = 0; i < BR_JOINTS; i++) {
        b->segments[i].x = b->segments[i].y = b->segments[i].z = 10000.0f;   // hors d'atteinte avant le premier dessin
        b->joints[i] = br_joint_create(b, i);
    }
    static void *plain_vt[2 + 5];
    for (i = 0; i < 2 + 5; i++)
        plain_vt[i] = b->child_root.vt[i];          // TObject
    b->craw_root = (BrObj *)br_new(sizeof(BrObj), b, plain_vt, "TBoss7Crawfishes");
    b->light = br_light_create(b, &b->light_pos);
    b->hit_list = syMalloc_wrap(0x10);
    if (b->hit_list)
        IntList_ctor(b->hit_list, 4);
    b->se_pos = b->near_b = b->swim_se_pos = e->pos;
    if (!(b->boss_flags & BF_DEFEATED)) {
        e->phase = PH_INTRO;
        barba_run_phase(b, PH_INTRO, 4);
    } else
        hud_lock(0);                                // pas de démo d'entrée pour le rendre
    return b;
}

static void *barba_dtor(Barba *b, short del) {
    if (b) {
        b->e.o.vt = br_vt;
        if (b->e.phase == PH_INTRO || b->e.phase == PH_DYING)
            hud_lock(0);                            // zone quittée pendant une démo
        br_drop(&b->mouth_ptcl);
        br_drop(&b->wake);
        for (long i = 0; i < 6; i++)
            br_drop(&b->splash[i]);
        br_fx_release();                            // gouttes libres
        if (b->hit_list) {
            IntList_dtor(b->hit_list, 1);
            b->hit_list = 0;
        }
        entity_free_collision_spheres(b);
        if (shell_node)
            shell_node->child = shell_child;        // le modèle retrouve sa coque avant TBinModel_release
        if (br_boss == b) {
            br_boss = 0;
            ext365_boss_net = 0;
        }
        TObject_dtor(&b->child_root, -1);           // tentacules, pads, balles, pointes, lumière
        TObjEneDD_ST_dtor(b, 0);                    // puis les enfants du boss : articulations, écrevisses, rayon
        if (del > 0)
            THeap_heap_free(obj_heap, b);
    }
    return b;
}

// ---- éclaboussures et sons entretenus -----------------------------------------------------------------
static void follow_water(Barba *b) {
    long i;
    Vec3f p;
    for (i = 0; i < 6; i++)
        if (b->splash[i] == 0) {
            b->splash[i] = br_particle(&b->segments[0], 0, P_WATER1, 0, 0, 1);
            if (b->splash[i] == 0) {                // plus de mémoire : rien à cette image
                while (--i >= 0)
                    TParticleCtrl_suppress_emission(b->splash[i]);
                return;
            }
            TParticleCtrl_or_flags(b->splash[i], 2);
            TParticleCtrl_suppress_emission(b->splash[i]);
        }
    for (i = 0; i < 3; i++) {
        long k = b->splash_segment;
        float w = 20.0f;
        if (k == 0) {
            k = splash_segments[i];
            float d = b->segments[k].y + 10.0f;
            w = splash_ranges[i] - (d < 0.0f ? -d : d);
            if (w <= splash_ranges[i] * 0.1f)
                w = 0.0f;
        } else if (i)
            w = 0.0f;
        void **s = &b->splash[i * 2];
        if (w > 0.0f) {                             // ce segment coupe la surface : une gerbe de chaque côté
            p = b->segments[k];
            p.y = -5.0f;
            p.x += w;
            TParticleCtrl_set_position(s[0], &p);
            p.x -= w * 2.0f;
            TParticleCtrl_set_position(s[1], &p);
        } else {
            TParticleCtrl_suppress_emission(s[0]);
            TParticleCtrl_suppress_emission(s[1]);
        }
    }
    b->splash_segment = 0;
    for (i = 0; i < 6; i++)
        br_detach(b->splash[i]);
}
static void follow_sounds(Barba *b) {
    vec3_scale_distance_from_camera(&b->e.pos, &b->se_pos, 0.3f);
    vec3_scale_distance_from_camera(&b->nodes[N_NEAR], &b->near_b, 0.3f);
    middle(&b->near_b, &b->near_b, &b->swim_se_pos);
    if ((b->boss_flags & BF_SWIM) && (frame(b, 3.0f) || frame(b, 20.0f)))
        b->swim_se_count = 0;
    if (b->swim_se_count <= 16) {
        snd_play_se_for_owner(b->boss_flags & BF_UNDER ? SE_SWIM_UNDER : SE_SWIM, b, &b->swim_se_pos, 0, 0);
        b->swim_se_count++;
    }
    if (b->boss_flags & BF_SPIN_SE)
        snd_play_se_for_owner(SE_TUNNEL, b, &b->se_pos, 0, 0);
}

// ---- tâche -------------------------------------------------------------------------------------
static void barba_spheres(Barba *b) {
    BrSphere *s = b->e.spheres;
    if (s == 0)
        return;
    entity_spheres_place_from_offsets(b, &b->nodes[N_HEAD]);
    if (b->e.pos.y < -35.0f) {
        s->flags &= ~7;                             // sous l'eau
        return;
    }
    if (!(b->e.entity_flags & EF_HIDDEN))           // écart : le GC la rallume même pendant les démos
        s->flags |= SPH_ON;
    if (b->e.pos.y < 30.0f)
        collision_sphere_set_low_mask(s);
    else
        collision_sphere_set_high_mask(s);
}

static void barba_run_task(Barba *b) {
    if (is_edit_mode())
        return;
    if (b->boss_flags & BF_DEFEATED) {
        entity_send_set_entry_cleared(b);
        b->e.o.flags |= 1;
        return;
    }
    if (b->boss_flags & BF_SHELL_PARTS) {           // après un dessin : les matrices de la coque sont captées
        flags(b, BF_SHELL_HIDDEN, BF_SHELL_PARTS);
        br_shell_parts(b);
    }
    long chain = boss_any_player_in_photon_chain();
    ((Fn173)VT173(b, 50))(b);
    ((Fn173)VT173(b, 51))(b);
    if (!chain) {
        long p = b->e.phase;
        if (p == PH_SINK || p == PH_DYING || p == PH_DEAD)
            b->e.entity_flags |= 0x800;
        else
            b->e.entity_flags &= ~0x800;
        if (b->body < 1 && !(b->boss_flags & BF_NO_DEATH)) {
            if (p == 0x13 || p == 0x14)
                next_action(b);                     // il lâche d'abord le radeau
            else if (p == 0x15 || p == 0x16)
                set_phase(b, PH_DYING);
            else if (p != PH_DYING && p != PH_DEAD)
                set_phase(b, PH_SINK);
        } else
            barba_run_phase(b, p, 9);
        if (((FnL173)VT173(b, 41))(b))
            barba_on_hit(b);
        barba_run_phase(b, b->e.phase, 8);
        barba_run_phase(b, b->e.phase, 0);
        if (b->e.phase != PH_INTRO && leads() && ++b->resend >= RESEND)
            transmit(b, b->e.phase, BC_REPEAT);
        follow_sounds(b);
    }
    TObjEnemy_save_prev_phase(b);
    barba_spheres(b);
    b->e.center = b->e.effect_pos = b->e.pos;
    if (b->e.spheres && (b->e.spheres->flags & SPH_ON)) {
        LockOn_offer_object_as_target_wrap(b);
        radar_add_marker_scaled(&b->e.pos, -0x5DB4, 1, 1, 2.0f);
    }
    follow_water(b);
    if (!chain)
        TObject_run_tasks(&b->child_root);
}

// ---- phases ------------------------------------------------------------------------------------
static void demo_camera(long kind) {
    DemoCam c;
    c.kind = (char)kind;
    c.flag = 0;
    c.f_02 = 0;
    c.f_04 = 0.0f;
    c.f_08 = 0.7f;
    camera_set_mode(2);
    demo_camera_set_params(&c, 0x1C71);
}

static void ph_intro(Barba *b, long step) {
    Vec3f p = { 0.0f, 0.0f, -600.0f };
    switch (step) {
    case 4:
        b->e.motion_index = M_INTRO;
        hide(b);
        flags(b, 0, BF_NO_DEATH | BF_SWIM);
        b->offset_y = 0.0f;
        b->step = 0;
        b->count = 0;
        hud_lock(1);
        local_player_request_interaction_phase();
        break;
    case 0:
        if (b->count == 0) {
            if (!boss_any_player_in_photon_chain()) {
                demo_camera(1);
                b->count = 1;
            }
            break;
        }
        if (b->step)
            break;
        animate(b);
        if (frame(b, 60.0f))
            se(SE_INTRO, 0);
        if (frame(b, 83.0f))
            mouth_start(b);
        if (frame(b, 105.0f))
            br_drop(&b->mouth_ptcl);
        if (frame(b, 85.0f))
            br_particle(&p, 0, P_SPLASH, 1, 0, 0);
        if (frame(b, 98.0f)) {
            p.z = -275.0f;
            br_particle(&p, 0, P_SPLASH, 1, 0, 0);
            se(SE_WATER2, 0);
        }
        mouth_follow(b);
        if (demo_camera_get_params()->flags & 1) {
            camera_restore_player_mode();
            b->step = 1;
        }
        break;
    case 9:
        if (b->step) {
            b->lane = 0;
            b->lane_target = 0;
            next_action(b);
        }
        break;
    case 5:
        camera_restore_player_mode();
        hud_lock(0);
        local_player_end_interaction_phase();
        br_drop(&b->mouth_ptcl);
        break;
    }
}

// fin d'une nage ou d'une traversée : touché entre-temps, il répond par les balles
static void answer(Barba *b) {
    if (b->boss_flags & BF_HURT) {
        flags(b, 0, BF_HURT);
        if (b->lane_target == 0 || b->lane_target == 2) {
            set_phase(b, b->lane_target == 0 ? PH_PADS_L : PH_PADS_L + 1);
            return;
        }
    }
    next_action(b);
}

static void speed_up(Barba *b) {
    b->e.motion_speed += 0.1f;
    if (b->e.motion_speed > 0.9f)
        b->e.motion_speed = 0.9f;
}
static void swim_x(Barba *b) { if (trap_step(&b->mx) == 3) b->sub_x = 2; }
static void swim_z(Barba *b) { if (trap_step(&b->mz) == 3) b->sub_z = 4; }

// nage d'un couloir à l'autre ; count : 0 vers un côté depuis l'arrière, 1 vers l'avant, 2 vers un côté depuis
// l'avant, 3 vers l'arrière, 4 entre surface et profondeur
static void ph_swim(Barba *b, long step, long from, long to) {
    const Vec3f *a, *t;
    long done;
    switch (step) {
    case 4: {
        b->e.motion_index = M_SWIM;
        show(b);
        flags(b, BF_SWIM, BF_NO_DEATH);
        b->lane = from;
        b->lane_target = to;
        place(b, from);
        a = &br_lanes[from];
        t = &br_lanes[to];
        b->step = 0;
        b->x0 = a->x;
        b->y0 = a->y;
        b->z0 = a->z;
        b->sx = sign(t->x - a->x);
        b->sy = sign(t->y - a->y);
        b->sz = sign(t->z - a->z);
        float k = to < 5 ? 1.0f : 2.0f;
        trap_set(&b->mx, 0.08f * k, 0.08f * k, 3.0f * k, t->x - a->x);
        trap_set(&b->my, 0.08f * k, 0.08f * k, 3.0f * k, t->y - a->y);
        if (b->sz > 0.0f)
            trap_set(&b->mz, 0.08f * k, 0.08f * k, 5.0f * k, t->z - a->z);
        else
            trap_set(&b->mz, 0.2f * k, 0.05f, 7.0f * k, t->z - a->z);
        b->sub_x = b->sz == 0.0f;
        b->sub_y = 0;
        b->sub_z = b->sz <= 0.0f ? (b->sx == 0.0f ? 2 : 0) : (b->sx == 0.0f ? 3 : 1);
        if (b->sy != 0.0f) {
            b->count = 4;
            if (b->sy < 0.0f) {
                tentacles_shrink(b, 1);
                se(SE_SINK, &b->se_pos);
                flags(b, BF_UNDER, 0);
            } else {
                tentacles_shrink(b, 0);
                se(SE_SURFACE, &b->se_pos);
                flags(b, 0, BF_UNDER);
            }
        } else if (from == 1 || from == 6)
            b->count = 2;
        else if (from == 3 || from == 8)
            b->count = 0;
        else
            b->count = to == 1 || to == 6 ? 1 : 3;
        break;
    }
    case 9:
        if (b->step)
            answer(b);
        break;
    case 0:
        animate(b);
        if (b->step)
            break;
        if (trap_step(&b->my) == 3)
            b->sub_y = 1;
        done = 0;
        switch (b->count) {
        case 0:
            trap_step(&b->mx);
            if (b->sub_z == 1) {                    // il recule un peu avant d'avancer
                b->mz.speed -= 0.1f;
                if (b->mz.speed < -4.0f)
                    b->mz.speed = -4.0f;
                b->mz.traveled += b->mz.speed;
                if (b->mx.traveled > 30.0f)
                    b->sub_z = 3;
            } else if (b->sub_z == 3)
                swim_z(b);
            else if (b->sub_z != 4)
                b->sub_z = 3;                       // écart : le GC resterait bloqué ; aucun trajet n'y mène
            speed_up(b);
            done = b->sub_z == 4;
            break;
        case 1:
            trap_step(&b->mz);
            if (b->sub_x == 0) {
                if (b->mz.traveled > 380.0f)
                    b->sub_x = 1;
            } else if (b->sub_x == 1)
                swim_x(b);
            speed_up(b);
            done = b->sub_x == 2;
            break;
        case 2:
            trap_step(&b->mx);
            if (b->sub_z == 0) {
                if (b->mx.traveled > 160.0f)
                    b->sub_z = 2;
            } else if (b->sub_z == 2) {
                b->e.motion_speed = 0.3f;
                b->sub_z = 3;
            } else if (b->sub_z == 3) {
                swim_z(b);
                if (b->mz.traveled > 200.0f)
                    speed_up(b);
            }
            done = b->sub_z == 4;
            break;
        case 3:
            trap_step(&b->mz);
            if (b->sub_x == 0) {
                b->e.motion_speed = 0.3f;
                if (b->mz.traveled > 100.0f)
                    b->sub_x = 1;
            } else if (b->sub_x == 1)
                swim_x(b);
            if (b->mz.traveled > 100.0f)
                b->e.motion_speed = 0.9f;
            done = b->sub_x == 2;
            break;
        default:
            done = (trap_step(&b->mx) == 3) & (trap_step(&b->mz) == 3);
            if (done && b->sub_y) {                 // il reprend sa vitesse de nage avant de finir
                b->e.motion_speed += 0.1f;
                done = b->e.motion_speed > 0.9f;
            } else if (b->sy < 0.0f)
                b->e.motion_speed = 0.3f;
            break;
        }
        b->step = done && b->sub_y;
        b->e.pos.x = b->mx.traveled * b->sx + b->x0;
        b->e.pos.y = b->my.traveled * b->sy + b->y0;
        b->e.pos.z = b->mz.traveled * b->sz + b->z0;
        break;
    case 5:
        b->lane = b->lane_target;
        break;
    }
}

// hauteur du premier nœud dans la motion courante
static float motion_height(Barba *b) {
    Vec3f v;
    njPushMatrix(_nj_unit_matrix_);
    njScale(0, SCALE, SCALE, SCALE);
    njSetCnkCurrentMotion(b->e.cur_motion, b->e.motion_frame);
    njCnkMotionTranslate(0, b->e.model, 0);
    njCalcPoint(0, &br_zero, &v);
    njPopMatrixEx();
    return v.y;
}
static void settle(Barba *b) {                      // offset_y revient à 0
    if (b->offset_y > 0.4f)
        b->offset_y -= 0.4f;
    else if (b->offset_y < -0.4f)
        b->offset_y += 0.4f;
    else
        b->offset_y = 0.0f;
}
static long under_water(Barba *b, Vec3f *p) {       // premier segment de l'autre côté de la surface
    *p = b->e.pos;
    for (long i = 0; i < BR_JOINTS; i++) {
        if (b->segments[i].y * p->y < 0.0f)
            return i;
        *p = b->segments[i];
    }
    return BR_JOINTS;
}

// saut par-dessus le radeau, d'un côté à l'autre
static void ph_cross(Barba *b, long step, long from, long to) {
    Vec3f p;
    float f = b->e.motion_frame, s = b->side;
    switch (step) {
    case 4:
        show(b);
        flags(b, BF_NO_DEATH, BF_SWIM);
        b->lane = from;
        b->lane_target = to;
        place(b, from);
        clear_vars(b);
        b->side = from == 0 ? -1.0f : 1.0f;
        b->e.motion_index = from == 0 ? M_CROSS_L : M_CROSS_R;
        break;
    case 9:
        if (b->step == 2)
            answer(b);
        break;
    case 0:
        if (b->step == 2)
            break;
        animate(b);
        f = b->e.motion_frame;
        if (b->step == 0) {
            if (!(b->e.motion_ctrl & 4))
                b->step = 1;
            break;
        }
        switch (b->count) {
        case 0:
            if (f >= 10.0f) {
                b->count = 1;
                b->vx = s * 3.25f;
            }
            break;
        case 1:
            if (f >= 20.0f) {
                b->count = 2;
                b->vx = s * -5.625f;
                b->dvz = (270.0f - b->e.pos.z - b->vz * 72.666664f) / 1034.6666f;
                mouth_start(b);
            }
            break;
        case 2:
            if (f >= 28.0f) {
                b->count = 3;
                b->vy = (motion_height(b) - b->vy) / 2.5f;
                b->dvy = b->vy * 2.0f / 56.666664f;
                b->vx = s * -6.5294123f;
                b->frames = 0;
            }
            break;
        case 3:
            if (f >= 45.0f) {
                b->count = 4;
                b->vx = s * -15.0f;
                trap_set(&b->mz, 0.2f, 0.05f, 7.0f, 25.0f - b->e.pos.z);
                b->mz.speed = b->vz * -0.5f;
                b->vz = b->e.pos.z;
                br_drop(&b->mouth_ptcl);
            }
            break;
        case 4:
            if (f >= 46.0f) {
                b->count = 5;
                b->vx = (-175.0f - b->e.pos.x * s) / 36.0f * s;
            }
            break;
        case 5:
            if (f >= 64.0f)
                b->count = 6;
            break;
        }
        mouth_follow(b);
        b->frames++;
        if (b->e.motion_index != M_SWIM) {
            if (frame(b, 10.0f) || frame(b, 41.0f))
                se(SE_WATER1, &b->se_pos);
            else if (frame(b, 25.0f))
                se(SE_WATER2, &b->se_pos);
        }
        if (b->count != 6 && b->frames >= 3) {
            if (f >= 24.0f && f <= 32.0f) {
                b->frames = 0;
                under_water(b, &p);
                splash(b, p.x - s * (rnd(b) * 20.0f + 40.0f), p.z + rnd2(b) * 20.0f + 70.0f);
            } else if (f >= 41.0f && f <= 46.0f) {
                b->frames = 0;
                splash(b, b->e.pos.x + s * (rnd(b) * 20.0f + 20.0f), b->e.pos.z + rnd2(b) * 60.0f + 10.0f);
            }
        }
        if (b->count == 0)
            b->vz -= 0.2f;
        else if (b->count < 6)
            b->e.pos.x += b->vx;
        if (b->count == 2) {
            b->vz += b->dvz;
            b->vy = motion_height(b);
        } else if (b->count == 3) {
            b->e.motion_frame -= 0.2f;
            b->offset_y += b->vy;
            b->vy -= b->dvy;
        }
        if (b->count < 4) {
            b->e.pos.z += b->vz;
            break;
        }
        settle(b);
        if (trap_step(&b->mz) == 3 && b->count == 6) {
            b->step = 2;
            b->e.pos.x = br_lanes[b->lane_target].x;
        }
        b->e.pos.z = b->vz - b->mz.traveled;
        if (b->count == 6 && b->e.motion_index == M_SWIM)
            flags(b, BF_SWIM, 0);
        break;
    case 5:
        b->lane = b->lane_target;
        flags(b, 0, BF_NO_DEATH);
        br_drop(&b->mouth_ptcl);
        break;
    }
}

// saut d'arrière en avant, au-dessus du radeau
static void ph_leap(Barba *b, long step) {
    float f;
    switch (step) {
    case 4:
        b->e.motion_index = M_SWIM;
        show(b);
        flags(b, BF_NO_DEATH, BF_SWIM);
        b->lane = 3;
        b->lane_target = 1;
        place(b, 3);
        clear_vars(b);
        break;
    case 9:
        if (b->step == 3)
            next_action(b);
        break;
    case 0:
        animate(b);
        f = b->e.motion_frame;
        if (b->step == 0 && ++b->count_b > 20) {
            b->e.motion_index = M_LEAP;
            b->step = 1;
        } else if (b->step == 1 && !(b->e.motion_ctrl & 4))
            b->step = 2;
        if (b->step == 2) {
            switch (b->count) {
            case 0:
                if (f >= 10.5f) {
                    b->count = 1;
                    b->dvz = (300.0f - b->e.pos.z - b->vz * 49.102562f) / 732.1581f;
                    b->frames = 0;
                }
                break;
            case 1:
                if (f >= 16.0f) {
                    b->count = 2;
                    b->vy = (40.0f - b->e.pos.y) * 4.0f / 30.76923f;
                    b->dvy = b->vy * 2.0f / 30.76923f;
                    b->frames = 0;
                }
                break;
            case 2:
                if (f >= 22.0f) {
                    b->count = 3;
                    b->vz *= 0.5f;
                    b->dvz = 0.0f;
                }
                break;
            }
            if (b->e.motion_index != M_SWIM) {
                if (frame(b, 4.0f) || frame(b, 22.0f))
                    se(SE_WATER1, &b->se_pos);
                else if (frame(b, 14.0f))
                    se(SE_WATER2, &b->se_pos);
            }
            if (b->count && ++b->frames >= 2) {
                if (b->count == 1 && f >= 13.5f) {
                    b->frames = 0;
                    splash(b, b->e.pos.x + rnd2(b) * 50.0f, b->e.pos.z + 180.0f);
                } else if (b->count > 1 && f >= 21.0f && f <= 26.0f) {
                    b->frames = 0;
                    splash(b, b->e.pos.x + rnd2(b) * 50.0f, b->e.pos.z - 20.0f);
                }
            }
        }
        if (b->step == 1)
            break;
        if (b->step == 0 || b->count == 0) {
            b->vz -= 0.2f;
            if (b->vz < -7.0f)
                b->vz = -7.0f;
            b->e.pos.z += b->vz;
        } else if (b->count == 1) {
            b->vz += b->dvz;
            b->e.pos.z += b->vz;
        } else if (b->count == 2) {
            b->e.pos.z += b->vz;
            b->offset_y += b->vy;
            b->vy -= b->dvy;
            b->e.motion_frame -= 0.105f;
        } else if (b->step == 2) {
            if (b->dvz <= 0.0f) {
                b->vz -= 0.2f;
                if (b->vz <= 0.0f) {
                    b->dvz = 1.0f;
                    trap_set(&b->mz, 0.2f, 0.05f, 7.0f, 500.0f - b->e.pos.z);
                    b->vz = b->e.pos.z;
                } else
                    b->e.pos.z += b->vz;
            } else if (trap_step(&b->mz) == 3)
                b->step = 3;
            else
                b->e.pos.z = b->vz - b->mz.traveled;
            settle(b);
        }
        break;
    case 5:
        b->lane = 1;
        flags(b, 0, BF_NO_DEATH);
        break;
    }
}

// charge contre le radeau : il s'y accroche, le tunnel se met à tourner
static void ph_ram(Barba *b, long step, long lane) {
    float f, g;
    switch (step) {
    case 4:
        b->e.motion_index = M_SWIM;
        show(b);
        flags(b, BF_NO_DEATH, BF_SWIM);
        b->lane = lane;
        b->lane_target = lane;
        place(b, lane);
        clear_vars(b);
        b->dvz = -0.2f;
        b->z0 = b->e.pos.z;
        br_drop(&b->wake);
        break;
    case 9:
        if (b->e.motion_index == M_HOLD_L || b->e.motion_index == M_HOLD_R)
            next_action(b);
        break;
    case 0:
        animate(b);
        f = b->e.motion_frame;
        switch (b->step) {
        case 0:
            if (++b->count > 10) {
                b->step = 1;
                b->side = lane == 0 ? -1.0f : 1.0f;
                b->e.motion_index = lane == 0 ? M_RAM_L : M_RAM_R;
            }
            break;
        case 1:
            if (!(b->e.motion_ctrl & 4))
                b->step = 2;
            break;
        case 2:
            if (f >= 6.0f) {
                b->step = 3;
                b->x0 = b->e.pos.x;
                b->z0 = b->e.pos.z;
                b->vx = (b->side * 100.0f - b->x0) / 7.0f;
                b->dvz = b->vz / -7.0f;
            }
            break;
        case 3:
            if (f >= 13.0f) {
                b->step = 4;
                b->x0 = b->side * 100.0f;
                b->z0 = b->e.pos.z;
                b->vx = b->side * 5.0f;
                b->dvz = (10.0f - b->z0) * 2.0f / 144.0f;
            }
            break;
        case 4:
            if (f >= 20.0f) {
                b->step = 5;
                b->x0 = b->side * 135.0f;
                b->vx = b->side * -7.0f;
                b->spin = b->side * -256.0f;
            }
            break;
        case 5:
            if (f >= 25.0f) {
                b->step = 6;
                camera_quake(1);
                if (lane == 0)
                    ext173_tunnel_spin_negative();
                else
                    ext173_tunnel_spin_positive();
                se(SE_RAM, &b->se_pos);
                flags(b, BF_SPIN_SE, 0);
                br_wave_create(b, &b->cap[0]);
                tentacles(b, 1);
            }
            break;
        }
        b->count_b++;
        if (b->step > 1) {
            if (f >= 15.0f && f <= 17.0f && b->count_b >= 2) {
                b->count_b = 0;
                splash(b, b->cap[0].x - b->side * (rnd(b) * 50.0f), b->cap[0].z + 40.0f);
            }
            if (frame(b, 15.0f))
                se(SE_WATER1, &b->se_pos);
            if (b->wake == 0)
                b->wake = br_particle(&b->e.pos, 0, 0x161, 0, 0, 0);
            if (b->wake) {
                long k = f >= 24.0f && f <= 30.0f ? ++b->frames & 3 : 1;
                if (k & 1)
                    TParticleCtrl_suppress_emission(b->wake);
                else
                    TParticleCtrl_set_position(b->wake, &b->nodes[k ? N_WAKE2 : N_WAKE1]);
            }
        }
        switch (b->step) {
        case 0:
        case 1:
        case 2:
            b->vz += b->dvz;
            if (b->vz < -7.0f)
                b->vz = -7.0f;
            b->e.pos.z += b->vz;
            break;
        case 3:
            f -= 6.0f;
            b->e.pos.x = b->vx * f + b->x0;
            b->e.pos.z = (b->dvz * 0.5f * f - 7.0f) * f + b->z0;
            if (frame(b, 8.5f))
                se(SE_WATER2, &b->se_pos);
            break;
        case 4:
        case 5:
            g = f - 13.0f;
            b->e.pos.x = b->vx * (b->step == 4 ? g : f - 20.0f) + b->x0;
            b->e.pos.z = b->dvz * 0.5f * g * g + b->z0;
            if (b->step == 4)
                b->offset_y = g * 28.0f > 4.0f ? 4.0f : g * 28.0f;
            else
                b->e.angle_z = (long)(b->spin * (f - 20.0f));
            break;
        }
        break;
    case 5:
        flags(b, 0, BF_NO_DEATH);
        br_drop(&b->wake);
        break;
    }
}

static void aim_point(Barba *b, Vec3f *v) {         // le joueur visé, ou un point du radeau au hasard
    if (entity_is_alive(b->target_entity)) {
        *v = b->target_entity->pos;
        return;
    }
    float r = net_rand(b) * 120.0f;
    long a = (long)(net_rand(b) * 65535.0f);
    v->x = r * njSin(a);
    v->y = -1.85f;
    v->z = r * njCos(a);
    find_floor_below_point(v, v);
}
// accroché au radeau, les tentacules frappent : une par une, ou toutes ensemble sur le même point
static void ph_tentacles(Barba *b, long step, long lane, long together) {
    Vec3f v;
    long i;
    switch (step) {
    case 6:
        random_target(b);
        break;
    case 4:
        show(b);
        flags(b, 0, BF_NO_DEATH | BF_SWIM);
        place_side(b, lane);
        b->lane_target = lane;
        b->step = b->count = b->count_b = 0;
        b->hold = 180;
        b->delay = 120;
        break;
    case 9:
        if (b->step == 3)
            next_action(b);
        break;
    case 0:
        animate(b);
        b->count++;
        if (b->step == 0) {
            if (b->count > (together ? b->param * 30 : 40)) {
                b->step = 1;
                b->count = 0;
            }
        } else if (b->step == 1 && b->count >= b->hold) {
            b->count = 0;
            if (together && b->count_b) {
                b->step = 2;
                break;
            }
            aim_point(b, &v);
            if (together) {
                for (i = 0; i < 4; i++)
                    br_tentacle_strike(b->tentacles[i], &v, b->delay);
                b->count_b = 1;
            } else {
                br_tentacle_strike(b->tentacles[b->count_b], &v, b->delay);
                if (++b->count_b >= 4)
                    b->step = 2;
            }
        } else if (b->step == 2) {
            for (i = 0; i < 4 && (b->tentacles[i] == 0 || b->tentacles[i]->state == 4); i++)
                ;
            if (i == 4 || b->count > 600)
                b->step = 3;
        }
        break;
    case 5:
        tentacles(b, 5);
        break;
    }
}

// il lâche le radeau, plonge sur le dos et remonte dans son couloir
static void ph_dive(Barba *b, long step, long lane) {
    switch (step) {
    case 4:
        show(b);
        flags(b, BF_NO_DEATH, BF_SWIM | BF_SPIN_SE);
        clear_vars(b);
        place_side(b, lane);
        b->lane_target = lane;
        b->sink = -1.0f;
        b->dive_angle = 0x500;
        tentacles(b, 5);
        ext173_tunnel_stop_spin();
        break;
    case 9:
        if (b->step == 2)
            next_action(b);
        break;
    case 0:
        animate(b);
        if (b->step == 0) {
            b->vz += 0.2f;
            b->e.pos.z -= b->vz;
            b->drift += 0.08f;
            b->e.pos.x += b->drift * b->side;
            b->sink += 0.1f;
            b->offset_y -= b->sink;
            b->dive_angle += 0x100;
            if (b->dive_angle > 0x4000)
                b->dive_angle = 0x4000;
            b->e.angle_z = lane == 0 ? b->dive_angle : -b->dive_angle;
            if (b->count == 0 && b->dive_angle >= 0x2200) {
                b->count = 1;
                se(SE_WATER2, &b->se_pos);
            }
            if (b->offset_y < -137.0f) {
                b->step = 1;
                place(b, lane);
                b->offset_y = -137.0f;
                b->e.motion_index = M_SWIM;
                flags(b, BF_SWIM, BF_NO_DEATH);
            }
        } else if (b->step == 1) {
            b->offset_y += 2.0f;
            if (b->offset_y >= 0.0f) {
                b->offset_y = 0.0f;
                b->step = 2;
            }
        }
        break;
    case 5:
        flags(b, 0, BF_NO_DEATH);
        break;
    }
}

static void fire_pad(Barba *b) {                    // les balles partent de l'articulation count
    long n = b->count, a = 0x3800 - n * 51;
    Vec3f v;
    v.x = b->lane == 2 ? -njSin(a) : njSin(a);
    v.y = 0.0f;
    v.z = njCos(a);
    br_pad_create(b, &b->segments[n], &v, b->pad_variant);
    se(SE_PAD, &b->segments[n]);
}
static void ph_pads(Barba *b, long step, long lane) {
    switch (step) {
    case 4:
        b->e.motion_index = M_PADS;
        show(b);
        flags(b, 0, BF_NO_DEATH | BF_SWIM);
        b->lane = lane;
        b->lane_target = lane;
        place(b, lane);
        b->step = b->count = 0;
        if (++b->pad_variant >= 3)
            b->pad_variant = 0;
        break;
    case 9:
        if (b->e.motion_ctrl & 0x10)
            next_action(b);
        break;
    case 0:
        animate(b);
        if (b->step == 0) {
            if (!(b->e.motion_ctrl & 4)) {
                fire_pad(b);
                b->step = 1;
            }
        } else if (b->step == 1 && b->segments[b->count].y < b->segments[b->count + 1].y) {
            if (++b->count >= 4)                    // la vague passe à l'articulation suivante
                b->step = 2;
            fire_pad(b);
        }
        break;
    }
}

// ---- rayon
static void behind(Barba *b, long motion) {
    show(b);
    flags(b, BF_SWIM, BF_NO_DEATH);
    b->e.motion_index = (short)motion;
    b->lane = 3;
    b->lane_target = 3;
    place(b, 3);
    b->step = b->count = 0;
}
static void ph_laser_intro(Barba *b, long step) {
    float f;
    switch (step) {
    case 4:
        behind(b, M_LASER_IN);
        b->laser_count = 0;
        break;
    case 9:
        if (b->e.motion_index == M_LASER_WAIT)
            next_action(b);
        break;
    case 0:
        animate(b);
        f = b->e.motion_frame;
        if (++b->count >= 3 && f >= 10.0f && f <= 14.0f) {
            b->count = 0;
            splash(b, b->e.pos.x + rnd2(b) * 30.0f, b->e.pos.z + 80.0f);
        }
        if (frame(b, 10.0f))
            se(SE_WATER1, &b->se_pos);
        break;
    }
}
static void light_follow(Barba *b) {
    b->light_pos.x = b->cap[0].x + b->cap[1].x * 30.0f;
    b->light_pos.y = b->cap[0].y + b->cap[1].y * 30.0f;
    b->light_pos.z = b->cap[0].z + b->cap[1].z * 30.0f;
}
static void laser_beam(Barba *b) {
    static const short delay[2] = { 6, 15 };
    AttackDesc173 d = { 0, 0.0f, 16.0f, 20.0f, 1 };
    Vec3f from;
    if (b->laser == 0) {
        b->step = 3;
        return;
    }
    br_laser_origin(b->laser, b->cap);
    br_laser_ray(b->laser, &from, &b->laser_end);
    CsnHit *h = csnVector(&from, &b->laser_end, 0x16EF);
    if (h) {
        b->laser_end = *h->point;
        for (long i = 0; i < 2; i++) {
            if (b->trail[i])
                br_trail_push(b->trail[i], &b->laser_end);
            else
                b->trail[i] = br_trail_create(b, delay[i], P_TRAIL1 + i);
        }
    }
    d.power = br_move()->laser_power;
    attack_probe_strike_at_point_listed(b, &b->laser_end, &d, b->hit_list);
    if (b->laser->state == 2)
        b->step = 3;
}
static void ph_laser(Barba *b, long step) {
    switch (step) {
    case 6:
        random_target(b);
        break;
    case 4:
        behind(b, M_LASER_WAIT);
        int_list_clear(b->hit_list);
        break;
    case 9:
        if (b->step == 4)
            next_action(b);
        break;
    case 0:
        animate(b);
        b->splash_segment = 6;
        switch (b->step) {
        case 0:                                     // charge
            if (++b->count >= 20) {
                b->step = 1;
                int_list_clear(b->hit_list);
                b->e.motion_index = M_LASER;
                b->aim = br_zero;
                if (entity_is_active_target(b->target_entity))
                    b->aim = b->target_entity->pos;
                br_drop(&b->laser);
                b->laser = br_laser_create(b, &b->cap[0], &b->aim);
                light_follow(b);
                if (b->light)
                    b->light->request = 1;
                flags(b, BF_LIGHT, 0);
                se(SE_CHARGE, &b->se_pos);
            }
            break;
        case 1:
            if (b->laser) {
                br_laser_origin(b->laser, b->cap);
                if (b->e.motion_frame > 12.0f)
                    br_laser_hush(b->laser);
            }
            light_follow(b);
            if (b->e.motion_frame >= 13.0f) {
                b->e.motion_frame = 13.0f;
                b->step = 2;
                if (b->laser)
                    br_laser_fire(b->laser);
                se(SE_LASER, &b->se_pos);
            }
            break;
        case 2:                                     // tir : la motion attend que le rayon ait balayé le radeau
            b->e.motion_frame = 13.0f;
            laser_beam(b);
            break;
        case 3:
            if (b->e.motion_ctrl & 0x10)
                b->step = 4;
            break;
        }
        break;
    case 5:
        b->laser_count++;
        if (b->light)
            b->light->request = 2;
        flags(b, 0, BF_LIGHT);
        br_drop(&b->laser);
        br_drop(&b->trail[0]);
        br_drop(&b->trail[1]);
        break;
    }
}
static void ph_laser_end(Barba *b, long step) {
    switch (step) {
    case 4:
        behind(b, M_LASER_OUT);
        break;
    case 9:
        if (b->e.motion_index == M_SWIM)
            next_action(b);
        break;
    case 0:
        animate(b);
        if (b->e.motion_index == M_LASER_OUT && frame(b, 8.0f))
            se(SE_WATER2, &b->se_pos);
        break;
    }
}

// ---- mort
static void ph_sink(Barba *b, long step) {
    switch (step) {
    case 4:
        flags(b, BF_NO_DEATH, BF_SWIM);
        hide(b);
        b->e.angle_x = 0;
        b->offset_y = 0.0f;
        break;
    case 8:
        if (b->offset_y < -200.0f)
            set_phase(b, PH_DYING);
        break;
    case 0:
        b->offset_y -= 2.0f;
        break;
    }
}
static void ph_dying(Barba *b, long step) {
    Vec3f p = { 0.0f, 0.0f, -520.0f };
    long i;
    switch (step) {
    case 4:
        flags(b, BF_NO_DEATH, BF_SWIM | BF_SPIN_SE);
        hide(b);
        b->e.motion_index = M_DEATH;
        b->lane = 3;
        place(b, 3);
        b->e.angle_x = 0;
        b->step = 0;
        b->body = 0;
        for (i = 0; i < 4; i++)
            br_tentacle_dying(b->tentacles[i]);
        if (b->craw_root)
            for (BrObj *o = b->craw_root->child; o; o = o->next)
                o->flags |= 1;
        ext173_tunnel_stop_spin();
        hud_lock(1);
        demo_camera(2);
        break;
    case 0:
        if (b->step)
            break;
        animate(b);
        if (demo_camera_get_params()->flags & 1) {
            b->step = 1;
            hud_lock(0);
            camera_restore_player_mode();
        }
        if (frame(b, 85.0f)) {
            br_particle(&p, 0, P_DEATH, 0, 160, 0);
            se(SE_DEATH, 0);
        }
        if (frame(b, 20.0f))
            mouth_start(b);
        if (frame(b, 123.0f))
            br_drop(&b->mouth_ptcl);
        mouth_follow(b);
        break;
    case 9:
        if (b->step)
            set_phase(b, PH_DEAD);
        break;
    case 5: {
        Vec3f saved = b->e.pos;
        b->e.pos.x = 0.0f;                          // le butin tombe au bout du radeau
        b->e.pos.y = 12.0f;
        b->e.pos.z = -90.0f;
        enemy_on_defeated(b);
        quest_flag_set_or_send(0x4C);
        b->e.pos = saved;
        b->e.entity_flags = 0x12008;
        ((void (*)(void *, long))VT173(b, 81))(b, 0);
        hud_lock(0);
        camera_restore_player_mode();
        br_drop(&b->mouth_ptcl);
        break;
    }
    }
}
static void ph_dead(Barba *b, long step) {
    if (step == 4) {
        b->e.motion_index = M_DEATH;
        hide(b);
        flags(b, BF_NO_DEATH, BF_SWIM);
        ext173_tunnel_stop_scroll();
    } else if (step == 0)
        b->e.o.flags |= 1;
}

// ---- phases propres à Barba Ray
static void ph_crawfish(Barba *b, long step, long side) {     // neuf places, une toutes les six images
    if (step == 4) {
        b->step = 0;
        b->count = 0;
        b->e.motion_index = M_SWIM;
    } else if (step == 0) {
        animate(b);
        if (b->step >= 9)
            next_action(b);
        else if (b->count > 0)
            b->count--;
        else {
            br_craw_spawn(b, side, b->step++);
            b->count = 5;
        }
    }
}
static void ph_wait_crawfish(Barba *b, long step) {
    if (step == 0) {
        animate(b);
        if (b->craw_root == 0 || b->craw_root->child == 0)
            next_action(b);
    }
}
static void ph_wait(Barba *b, long step) {
    if (step == 4)
        b->step = b->param * 30;
    else if (step == 0) {
        animate(b);
        if (b->step-- <= 0)
            next_action(b);
    }
}
static void ph_needles(Barba *b, long step) {       // douze pointes sous les joueurs, chacun son tour
    long i;
    switch (step) {
    case 6:
        random_target(b);
        break;
    case 4: {
        long n = 0;
        b->e.motion_index = M_SWIM;
        place(b, 9);
        b->step = 12;
        b->count = 20;
        for (i = 0; i < 4; i++)
            if (br_player(i))
                b->players[n++] = (unsigned char)i;
        if (n == 0)
            b->players[n++] = 0;
        for (i = n; i < 4; i++)
            b->players[i] = b->players[i - n];
        break;
    }
    case 0:
        animate(b);
        if (b->step <= 0)
            break;
        if (b->count == 0) {
            b->count = 20;
            b->step--;
            BrEnemy *p = br_player(b->players[b->step & 3]);
            if (p)
                br_needle_create(b, &p->pos);
        } else
            b->count--;
        break;
    case 9:
        if (b->step == 0)
            next_action(b);
        break;
    }
}
static void ph_tentacle_size(Barba *b, long step, long small) {
    if (step == 0) {
        animate(b);
        tentacles_shrink(b, small);
        next_action(b);
    }
}

static void barba_run_phase(Barba *b, long phase, long step) {
    // nages : départ << 4 | arrivée, phases 3 à 0xE puis 0x2A à 0x39
    static const unsigned char surface[12] = { 0x01, 0, 0x03, 0x12, 0, 0x10, 0x23, 0, 0x21, 0x30, 0, 0x32 };
    static const unsigned char deep[16] = { 0x67, 0x78, 0x85, 0x56, 0x65, 0x58, 0x87, 0x76, 0x69, 0x98, 0x89, 0x96, 0x59, 0x97,
                                            0x79, 0x95 };
    long k = 0, lane = 0;
    if (phase >= 0xF && phase <= 0x16)
        lane = phase & 1 ? 0 : 2;
    switch (phase) {
    case 0:
        if (step == 4)
            b->e.motion_index = M_SWIM;
        else if (step == 0)
            animate(b);
        return;
    case PH_INTRO: ph_intro(b, step); return;
    case 4: ph_cross(b, step, 0, 2); return;
    case 0xA: ph_cross(b, step, 2, 0); return;
    case 0xD: ph_leap(b, step); return;
    case 0xF: case 0x10: ph_pads(b, step, lane); return;
    case 0x11: case 0x12: ph_ram(b, step, lane); return;
    case 0x13: case 0x14: ph_tentacles(b, step, lane, 0); return;
    case 0x15: case 0x16: ph_dive(b, step, lane); return;
    case 0x17: ph_laser_intro(b, step); return;
    case PH_LASER: ph_laser(b, step); return;
    case 0x19: case 0x1A: ph_laser_end(b, step); return;
    case PH_SINK: ph_sink(b, step); return;
    case PH_DYING: ph_dying(b, step); return;
    case PH_DEAD: ph_dead(b, step); return;
    case 0x28: case 0x29:                           // plonge ou remonte sur place
        if (step == 4)
            b->lane_target = b->lane < 5 ? b->lane + 5 : b->lane - 5;
        ph_swim(b, step, b->lane, b->lane_target);
        return;
    case 0x3A: case 0x3B: case 0x3C: case 0x3D: ph_crawfish(b, step, phase - 0x3A); return;
    case 0x3E: ph_wait_crawfish(b, step); return;
    case 0x3F: ph_wait(b, step); return;
    case 0x40: case 0x41: ph_tentacles(b, step, phase == 0x40 ? 0 : 2, 1); return;
    case 0x42: case 0x43: ph_tentacle_size(b, step, phase == 0x42); return;
    case 0x44: ph_needles(b, step); return;
    }
    if (phase >= 3 && phase <= 0xE)
        k = surface[phase - 3];
    else if (phase >= 0x2A && phase <= 0x39)
        k = deep[phase - 0x2A];
    if (k)
        ph_swim(b, step, k >> 4, k & 15);
    else if (step == 0 && phase)
        next_action(b);                             // phase inconnue : le script continue
}

// ---- dessin ------------------------------------------------------------------------------------
static void capture_matrix(float *m) {
    njPushMatrixEx();
    enemy_load_camera_view_matrix();
    njGetMatrix(m);
    njPopMatrixEx();
}
static void node_callback(void) {                   // appelé à chaque nœud, matrice courante en place
    Barba *b = cb_boss;
    long n = cb_node++;
    if (n == br_nodes[cb_next])
        enemy_camera_calc_point(&br_zero, &b->nodes[cb_next++]);
    if (n == 0x5F)
        enemy_camera_calc_point(&br_zero, &b->mouth[0]);
    else if (n == 0x71)
        enemy_camera_calc_point(&br_zero, &b->mouth[1]);
    else if (n == 0x33) {
        for (long i = 0; i < 4; i++)
            enemy_camera_calc_point(&br_muzzle[i], &b->cap[i]);
        b->cap[1].x -= b->cap[0].x;
        b->cap[1].y -= b->cap[0].y;
        b->cap[1].z -= b->cap[0].z;
    } else if (n >= 0x1D && n <= 0x20)
        capture_matrix(b->tentacle_m[n - 0x1D]);
    else if ((b->boss_flags & BF_SHELL_PARTS) && n >= 0x4D && n <= 0x58)
        capture_matrix(b->shell_m[n - 0x4D]);
}

static void plates_hide(Barba *b, unsigned long *saved, long on) {
    NjObject *root = b->e.model;
    for (long i = 0; i < BR_JOINTS * 2; i++) {
        BrJoint *j = b->joints[i >> 1];
        if (j == 0 || !j->broken)
            continue;
        NjObject *o = object_tree_get_node(root, BR_PLATE(i));
        if (o == 0)
            continue;
        if (on) {
            saved[i] = o->evalflags;
            o->evalflags |= 8;                      // le nœud garde ses enfants
        } else
            o->evalflags = saved[i];
    }
}

static void barba_render(Barba *b) {
    unsigned long plates[BR_JOINTS * 2];
    long i;
    if (br_model == 0 || is_edit_mode())
        return;
    ((long (*)(void *, float, float))VT173(b, 11))(b, 1000.0f, 1000.0f);
    unsigned long saved = _nj_control_3d_flag_;
    nj_control_3d_clear_0x400();
    render_state_8C39EBD4();
    njPushMatrixEx();
    Vec3f at = b->e.pos;
    at.y += b->offset_y;
    njTranslateEx(&at);
    njRotateY(0, b->e.angle_y);
    njRotateX(0, b->e.angle_x);
    njRotateZ(0, b->e.angle_z);
    njScale(0, SCALE, SCALE, SCALE);
    njCnkSetSimpleLightIntensity(light_params_8C428D80.diffuse * 0.5f, light_params_8C428D80.ambient * 0.5f);
    plates_hide(b, plates, 1);
    shell_node->child = b->boss_flags & BF_SHELL_HIDDEN ? no_shell : shell_child;
    cb_boss = b;
    cb_node = cb_next = 0;
    njSetTexture(b->e.texlist);
    set_object_node_callback(node_callback);
    if (b->light && b->light->phase)
        entity_draw_simple_multi_motion(b);
    else
        entity_draw_simple_motion(b);
    set_object_node_callback(0);
    shell_node->child = shell_child;
    plates_hide(b, plates, 0);
    set_area_cnk_light_intensity(light_cnk_simple);
    njPopMatrixEx();
    njSetConstantAttr(0xFF00, 0);
    _nj_control_3d_flag_ = saved;
    FUN_8c39ec04();
    middle(&b->nodes[0], &b->nodes[9], &b->segments[0]);
    middle(&b->nodes[9], &b->nodes[11], &b->segments[1]);
    for (i = 0; i < 8; i++)
        middle(&b->nodes[11 + i], &b->nodes[12 + i], &b->segments[2 + i]);
    TObject_render_nodes(&b->child_root);
}

}
