// Phase 168, lot A (docs/dc/280-gal-gryphon.md) : boss Gal Gryphon (TBoss5Gryphon, type 0xC0) de PSO Ep1&2
// GameCube sur le DC.
//
// Réécriture DC de la classe GC (8005D710..80066F38) d'après le comportement lu dans PsoV3.dol. Aucun code GC
// recopié : parent DC TObjEneDD_ST, formes du Dragon DC (decomp/tests/mwshc/units/TBoss1Dragon.cpp : même
// parent, même type 0xC0, mêmes étapes de phase, même capture des nœuds au rendu, même fin de combat).
//
// Objet : TObjEneDD_ST (0x3DC) + champs propres (include/gryphon.h).
// Vtable : copie de celle de TObjEneDD_ST (8C26DB1C) au chargement ; slots propres : 0..2, 13 nom, 37, 53..59, 69..71,
// 93 phases, 94 sphères, 110 et 111 mode édition : les mêmes que ceux du Dragon.
// Le boss suit des scripts (tables GC, gc_data168.cpp) : chaque entrée donne une phase, une durée et des
// paramètres tirés au hasard. La phase 0x21 choisit le script suivant.
// Étapes d'une phase : 4 entrée, 0 chaque image, 8 chaque image avant 0 (cible), 9 (fin de l'entrée), 5 sortie.
// @flags -O4
// @bml168 bm_boss5_gryphon.bml zone168_gryphon.bml zone168_grintro.bml
// @se168 0x40032D0D 0x4003A817 0x40032306 0x4003A818 0x40033C12 0x40032D10 0x40032D11 0x4003320F 0x40032D0E 0x40032802 0x40032A00 0x40033409 0x4003230C 0x40033203 0x40033204 0x40032D01 0x40032D08 0x40033C13 0x40032516 0x40032D05
#include "include/enemy168.h"
#include "include/gryphon.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
struct WindowCtrl { char _pad_0000[0x20]; unsigned long block_flags; };
struct CameraCtrl { char _pad_0000[0x90]; Vec3f eye; char _pad_009C[0xE0 - 0x9C]; GryPlayer *player; };
struct LightParams { Vec3f dir, vec; float specular, diffuse, ambient; };
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04;                                       // 8C45C994
extern WindowCtrl *window_ctrl;                           // 8C480920
extern GryObj *rader_map_core;                            // 8C4E64D8
extern CameraCtrl *camera_ctrl;                           // 8C47F980
extern GryState *map_enemy_states;                        // 8C47F810
extern LightParams light_params_8C428D80;                 // 8C428D80
extern void *light_cnk_simple;                            // 8C428DCC
extern unsigned long _nj_control_3d_flag_;                // 8C58C910
extern void *TObjEneDD_ST_vtable[];                       // 8C26DB1C (2 + 110 mots)
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C994 tl_04
// @sym 8C480920 window_ctrl
// @sym 8C4E64D8 rader_map_core
// @sym 8C47F980 camera_ctrl
// @sym 8C47F810 map_enemy_states
// @sym 8C428D80 light_params_8C428D80
// @sym 8C428DCC light_cnk_simple
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C26DB1C TObjEneDD_ST_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);                    // 8C122AC8
// @sym 8C122AC8 THeap_heap_alloc
void THeap_heap_free(THeap *h, void *p);                              // 8C122B3C
// @sym 8C122B3C THeap_heap_free
void *syMalloc_wrap(unsigned long n);                                 // 8C011ECC
// @sym 8C011ECC syMalloc_wrap
void syFree_wrap(void *p);                                            // 8C011EC0
// @sym 8C011EC0 syFree_wrap
extern void *nj_texture_buffer;                                       // 8C42D660 : 0x40000 octets
// @sym 8C42D660 nj_texture_buffer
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
void *TMaterialFadeAlpha_ctor(GryFade *f);                            // 8C1783F4
// @sym 8C1783F4 TMaterialFadeAlpha_ctor
void *TMaterialFadeAlpha_dtor(GryFade *f, short del);                 // 8C178424
// @sym 8C178424 TMaterialFadeAlpha_dtor
void camera_fade_init(GryFade *f);                                    // 8C178484
// @sym 8C178484 camera_fade_init
void camera_fade_update(GryFade *f);                                  // 8C178490
// @sym 8C178490 camera_fade_update
void camera_fade_start(GryFade *f);                                   // 8C1784C4
// @sym 8C1784C4 camera_fade_start
void camera_fade_stop(GryFade *f);                                    // 8C1784CC
// @sym 8C1784CC camera_fade_stop
long camera_fade_is_active(GryFade *f);                               // 8C1784D4
// @sym 8C1784D4 camera_fade_is_active
void *IntList_ctor(void *l, long n);                                  // 8C0F3734
// @sym 8C0F3734 IntList_ctor
void *IntList_dtor(void *l, short del);                               // 8C0F374C
// @sym 8C0F374C IntList_dtor
void int_list_clear(void *l);                                         // 8C073534
// @sym 8C073534 int_list_clear
void *PSOV2Encryption_ctor(GryRng *r);                                // 8C0380A0
// @sym 8C0380A0 PSOV2Encryption_ctor
void PSOV2Encryption_init(GryRng *r, unsigned long seed);             // 8C0380D0
// @sym 8C0380D0 PSOV2Encryption_init
unsigned long PSOV2Encryption_next(GryRng *r);                        // 8C038194
// @sym 8C038194 PSOV2Encryption_next
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);// 8C03D954
// @sym 8C03D954 TBinModel_load_bml
void TBinModel_release(void *m, long a);                              // 8C03DF84
// @sym 8C03DF84 TBinModel_release
void TBinModel_reset(void *m);                                        // 8C03DF38
// @sym 8C03DF38 TBinModel_reset

void TObjEnemy_call_init_from_enemy_entry(void *e, void *rec);        // 8C05A388
// @sym 8C05A388 TObjEnemy_call_init_from_enemy_entry
void enemy_reset_map_state_entry(void *e);                            // 8C05A2F0
// @sym 8C05A2F0 enemy_reset_map_state_entry
void TObjEnemy_init_position(void *e);                                // 8C059FD0
// @sym 8C059FD0 TObjEnemy_init_position
void TObjEnemy_setup_collision_spheres(void *e, GrySphere *s, long n);// 8C05B2BC
// @sym 8C05B2BC TObjEnemy_setup_collision_spheres
void TObjEnemy_init_battle_params(void *e, void *s, void *a, void *r);// 8C05BCAC
// @sym 8C05BCAC TObjEnemy_init_battle_params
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
void collision_sphere_set_high_mask(GrySphere *s);                    // 8C05B538
// @sym 8C05B538 collision_sphere_set_high_mask
void collision_sphere_set_low_mask(GrySphere *s);                     // 8C05B548
// @sym 8C05B548 collision_sphere_set_low_mask
void TObjEneDD_ST_init_retarget_interval(void *e, long n);            // 8C05C2A0
// @sym 8C05C2A0 TObjEneDD_ST_init_retarget_interval
void TObjEneDD_ST_init_los_check_interval(void *e, long n);           // 8C05C518
// @sym 8C05C518 TObjEneDD_ST_init_los_check_interval
long TObjEneDD_ST_check_target_or_retarget(void *e, float range);     // 8C05C438
// @sym 8C05C438 TObjEneDD_ST_check_target_or_retarget
long TObjEneDD_ST_check_target_visible(void *e);                      // 8C05C54C
// @sym 8C05C54C TObjEneDD_ST_check_target_visible
void TObjEneDD_ST_target_point_from_target(void *e);                  // 8C05C4E0
// @sym 8C05C4E0 TObjEneDD_ST_target_point_from_target
void TObjEneDD_ST_update_target_direction(void *e);                   // 8C05C130
// @sym 8C05C130 TObjEneDD_ST_update_target_direction
void enemy_turn_and_move_stop_snap_floor(void *e, long turn, float speed);// 8C05C7C0
// @sym 8C05C7C0 enemy_turn_and_move_stop_snap_floor
void enemy_compute_step_stop_at_wall(void *e, Vec3f *out, float dx, float dz, float k);// 8C05A8E0
// @sym 8C05A8E0 enemy_compute_step_stop_at_wall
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
GryPlayer *get_player_by_id(long id);                                 // 8C021EF8
// @sym 8C021EF8 get_player_by_id
long entity_is_alive(void *e);                                        // 8C05B638
// @sym 8C05B638 entity_is_alive
void attack_probe_strike_at_point_listed(void *e, Vec3f *p, AttackDesc168 *d, void *list);// 8C05B694
// @sym 8C05B694 attack_probe_strike_at_point_listed
void attack_probe_strike2_at_point_listed(void *e, Vec3f *p, AttackDesc168 *d, void *list);// 8C05B7D4
// @sym 8C05B7D4 attack_probe_strike2_at_point_listed
void attack_probe_strike2_at_owner(void *e, AttackDesc168 *d);        // 8C05B8A8
// @sym 8C05B8A8 attack_probe_strike2_at_owner
void TObjMotion_set_motion(void *e, short m);                         // 8C01C838
// @sym 8C01C838 TObjMotion_set_motion
void TObjMotion_advance_motion(void *e);                              // 8C01C5F0
// @sym 8C01C5F0 TObjMotion_advance_motion
long TObjMotion_frame_reached(void *e, float frame);                  // 8C01CF68
// @sym 8C01CF68 TObjMotion_frame_reached
GryFloor *csnVecterUnder(Vec3f *p, long mask);                        // 8C011290
// @sym 8C011290 csnVecterUnder
long is_edit_mode(void);                                              // 8C03D67C
// @sym 8C03D67C is_edit_mode

void camera_quake(long k);                                            // 8C0A2234
// @sym 8C0A2234 camera_quake
void camera_quake_custom(float amplitude, long frames);               // 8C0A22C4
// @sym 8C0A22C4 camera_quake_custom
void camera_set_mode(long m);                                         // 8C0A24A8
// @sym 8C0A24A8 camera_set_mode
void camera_restore_player_mode(void);                                // 8C0A2508
// @sym 8C0A2508 camera_restore_player_mode
void camera_set_player_relative_view(Vec3f *at, Vec3f *eye);          // 8C0A7034
// @sym 8C0A7034 camera_set_player_relative_view
void demo_camera_set_params(DemoCam168 *p, long fov);                 // 8C0A5764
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

long rand(void);                                                      // 8C12BD28
// @sym 8C12BD28 rand
float atan2f(float y, float x);                                       // 8C130718
// @sym 8C130718 atan2f
long angle_diff_s16(long a, long b);                                  // 8C0C5648 : (short)(b - a)
// @sym 8C0C5648 angle_diff_s16
float vec3_normalize_xz(Vec3f *v);                                    // 8C0420DC
// @sym 8C0420DC vec3_normalize_xz
float njSin(long a);                                                  // 8C38BA4C
// @sym 8C38BA4C njSin
float njCos(long a);                                                  // 8C399094
// @sym 8C399094 njCos
float njInvertSqrt(float x);                                          // 8C38C618
// @sym 8C38C618 njInvertSqrt

void set_object_node_callback(void (*cb)(void));                      // 8C0C4AB8
// @sym 8C0C4AB8 set_object_node_callback
void enemy_camera_calc_point(Vec3f *p, void *out);                    // 8C05BCA0
// @sym 8C05BCA0 enemy_camera_calc_point
void enemy_draw_select_render_state(void);                            // 8C108AC4
// @sym 8C108AC4 enemy_draw_select_render_state
void nj_control_3d_clear_0x400(void);                                 // 8C05BE04
// @sym 8C05BE04 nj_control_3d_clear_0x400
void entity_draw_simple_motion(void *e);                              // 8C01CC90
// @sym 8C01CC90 entity_draw_simple_motion
void FUN_8c39ec04(void);                                              // 8C39EC04
// @sym 8C39EC04 FUN_8c39ec04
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
void njUnitMatrix(void *m);                                           // 8C388504
// @sym 8C388504 njUnitMatrix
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

// en ligne
void send_subcommand_immediate(void *cmd);                            // 8C036C30
// @sym 8C036C30 send_subcommand_immediate
void enemy_send_state_6x0A(void *e, void *state);                     // 8C012E2C
// @sym 8C012E2C enemy_send_state_6x0A
void TObjEneDD_ST_set_target_id(void *e, unsigned short id);          // 8C05C1F4
// @sym 8C05C1F4 TObjEneDD_ST_set_target_id
extern void (*ext365_boss_net)(void *cmd);                            // zone190.cpp
// @sym 8C05BE44 is_online_game
// @sym 8C05BE74 boss_is_floor_leader
// @sym 8C428D48 local_slot
// @sym 8C45C904 current_floor
#include "include/chief.h"

// ---- données propres ---------------------------------------------------------------------------
static const char gry_class_name[] = "TBoss5Gryphon";
// ordre du BML GC ; l'outil retire les deux modèles lo_ (écran partagé)
static const char *const gry_model_names[2] = { "boss5_s_body.nj", "boss5_ss_body.nj" };
static const char *const gry_motion_names[26] = {
    "fly_boss5_s_body.njm", "hoe_boss5_s_body.njm", "kakuin_boss5_s_body.njm", "kakuland_boss5_s_body.njm",
    "kakuout_boss5_s_body.njm", "kaku_boss5_s_body.njm", "land_boss5_s_body.njm",
    "shot_boss5_s_body.njm", "stand_boss5_s_body.njm", "takeoff_boss5_s_body.njm", "walk_boss5_s_body.njm",
    "huseout_boss5_s_body.njm", "houko_boss5_s_body.njm", "huse_boss5_s_body.njm", "husein_boss5_s_body.njm",
    "dead_boss5_s_body.njm", "kiri_boss5_s_body.njm", "kiriland_boss5_s_body.njm", "kirin_boss5_s_body.njm",
    "kiriout_boss5_s_body.njm", "run_boss5_s_body.njm", "runin_boss5_s_body.njm", "runout_boss5_s_body.njm",
    "tuno_boss5_s_body.njm", "tunoin_boss5_s_body.njm", "tunout_boss5_s_body.njm" };
static const BmlDesc168 gry_bml = { "zone168_gryphon.bml", gry_model_names, gry_motion_names, 2, 26 };
// La motion d'entrée fait 448 996 octets une fois décompressée, le tampon de TBinModel_load_bml (nj_texture_buffer)
// 0x40000 : elle a son fichier, chargé avec un tampon provisoire.
#define INTRO_BUFFER 0x70000
#define INTRO_MOTION 7                              // rang dans le BML GC, gardé par la table des motions
static const char *const gry_intro_names[1] = { "op_boss5_s_body.njm" };
static const BmlDesc168 gry_intro_bml = { "zone168_grintro.bml", 0, gry_intro_names, 0, 1 };

// motions : mode 1 boucle, 2 suite, 3 arrêt. Le mot 4 du GC (numéro de la motion) est remplacé par motion_index ;
// 0x80000000 : sans fondu.
enum { M_STAND = 0, M_WALK = 1, M_ROAR = 2, M_TAKEOFF = 3, M_FLY = 4, M_LAND = 5, M_SWOOP_IN = 6, M_SWOOP = 7,
       M_SWOOP_OUT = 8, M_SWOOP_LAND = 9, M_RUN_IN = 10, M_RUN = 11, M_RUN_OUT = 12, M_CROUCH_IN = 13,
       M_CROUCH = 14, M_CROUCH_OUT = 15, M_HORN_IN = 16, M_HORN = 17, M_HORN_OUT = 18, M_CLAW_IN = 19,
       M_CLAW = 20, M_CLAW_OUT = 21, M_CLAW_LAND = 22, M_FLINCH = 23, M_SHOT = 24, M_INTRO = 25, M_DEAD = 26 };
static GryMotionDef gry_motions[27] = {
    { 1, 0, 9, 0.8f, 0 }, { 1, 0, 11, 0.5f, 0 }, { 3, 0, 1, 0.43f, 0 }, { 3, 0, 10, 0.5f, 0 }, { 1, 0, 0, 0.77f, 0 },
    { 3, 0, 6, 0.48f, 0 }, { 2, 7, 2, 0.7f, 0 }, { 1, 0, 5, 0.9f, 0 }, { 3, 0, 4, 0.57f, 0 }, { 3, 0, 3, 0.7f, 0 },
    { 2, 11, 22, 1.0f, 0 }, { 1, 0, 21, 1.0f, 0 }, { 3, 0, 23, 1.0f, 0 }, { 2, 14, 15, 0.4f, 0 },
    { 1, 0, 14, 0.35f, 0 }, { 3, 0, 12, 0.4f, 0 }, { 2, 17, 25, 0.75f, 0 }, { 1, 0, 24, 0.35f, 0 },
    { 3, 0, 26, 0.6f, 0 }, { 2, 20, 19, 0.5f, 0 }, { 1, 0, 17, 1.0f, 0 }, { 3, 0, 20, 0.5f, 0 },
    { 3, 0, 18, 0.4f, 0 }, { 3, 0, 13, 0.35f, 0 }, { 3, 0, 8, 0.65f, 0 }, { 3, 0, 7, 1.0f, 0x80000000 },
    { 3, 0, 16, 0.5f, 0 },
};
// nœud du modèle -> points[] : 0 corps, 1-2 et 12-13 pieds, 3..6 et 7..10 ailes, 11 bouche, 14 corne
static const short gry_nodes[16] = { 0x04, 0x0B, 0x1B, 0x2B, 0x2E, 0x2F, 0x30, 0x42, 0x45, 0x46, 0x47, 0x5F, 0x80,
                                     0x90, 0x9F, 0x3E7 };
static const signed char gry_sphere_points[10] = { 0, 1, 2, 12, 13, 11, 3, 5, 7, 9 };
static const signed char gry_feet[4] = { 1, 2, 12, 13 };
// param. de variante : rayon de recherche 225, rotation 0x600
struct GryVariant { float search_radius; float f_04; long turn; long f_0C[4]; };
static GryVariant gry_variant = { 225.0f, 0.0f, 0x600, { 0, 0, 0, 0 } };
static const float gry_ground_y[4] = { 65.0f, 180.0f, 67.0f, 8000.0f };
static const float gry_damp[4][3] = { { 0.3f, 0.0f, 0.0f }, { 0.75f, 0.75f, 0.75f }, { 0.75f, 0.75f, 0.75f },
                                      { 0.0f, 0.0f, 0.0f } };       // xz, y, rotation
static const float gry_again[9] = { 0.0f, 0.0f, 0.0f, 0.0f, 0.2f, 0.3f, 0.4f, 0.5f, 0.6f };
static const float gry_horns[9] = { 0.0f, 0.0f, 0.1f, 0.2f, 0.2f, 0.3f, 0.4f, 0.4f, 0.5f };
static const Vec3f gry_horn_at[2] = { { -25.0f, 0.0f, 69.0f }, { 19.0f, 0.0f, 69.0f } };
static const Vec3f gry_camera_at = { 0.0f, 19.8f, -5.0f }, gry_camera_eye = { 0.0f, 25.43f, 45.42f };
static const float gry_shadow_color[4] = { 0.2f, 0.0f, 0.0f, 0.0f };
enum { PT_BODY = 0, PT_WING_L = 3, PT_WING_R = 7, PT_MOUTH = 11, PT_HORN = 14 };
enum { AT_BASE = 0, AT_HORN = 1, AT_LANDING = 2, AT_BODY = 3, AT_BITE = 4 };

// particules GC
enum { P_FLAP = 0x220, P_LANDING = 0x221, P_FOOT = 0x222, P_CHARGE = 0x202, P_SHOT = 0x200, P_WING = 0x207,
       P_CLAW1 = 0x223, P_CLAW2 = 0x224, P_CLAW3 = 0x225, P_DEATH = 0x201, P_DEATH2 = 0x20D };

#define SE_LAND (EXT168_SE + 0)
#define SE_FLINCH (EXT168_SE + 1)
#define SE_ROAR (EXT168_SE + 2)
#define SE_DIVE (EXT168_SE + 3)
#define SE_DIVE_BOLT (EXT168_SE + 4)
#define SE_HORN_OUT (EXT168_SE + 5)
#define SE_HORN (EXT168_SE + 6)                     // entretenu
#define SE_HORN_IN (EXT168_SE + 7)
#define SE_CROUCH (EXT168_SE + 8)
#define SE_SWOOP (EXT168_SE + 9)                    // entretenu
#define SE_INTRO_FALL (EXT168_SE + 10)
#define SE_TAKEOFF (EXT168_SE + 11)
#define SE_DEATH (EXT168_SE + 12)
#define SE_SHOT1 (EXT168_SE + 13)
#define SE_SHOT2 (EXT168_SE + 14)
#define SE_FLAP (EXT168_SE + 15)
#define SE_STEP (EXT168_SE + 16)

#define GRY_VT 112
#define TWO_PI 6.283184f
#define LOW_FLOOR 6.0f
#define DEATH_SCRIPT 0x19                           // quatre scripts de mort, un par altitude, puis plus rien
#define GC_TARGET 0x80                              // la cible seule a changé

static BinModel *gry_model, *gry_intro_model;
static MotionEntry gry_motion_list[27];              // rangs du BML GC
static Bp168 gry_bp;
static void *gry_vt[2 + GRY_VT];
static Gry *gry_boss;
static long gry_node, gry_next;                     // capture des nœuds : nœud courant, point suivant
static Vec3f *gry_out;

static void *gry_dtor(Gry *e, short del);
static void gry_run_task(Gry *e);
static void gry_render(Gry *e);
static void gry_nothing(void *e) {}
static const char *gry_get_name(Gry *e) { return "Gal Gryphon"; }
static void gry_run_phase(Gry *e, long phase, long step);
static void gry_update_spheres(Gry *e);
static void gry_render_edit_mode(Gry *e);

// ---- chargement --------------------------------------------------------------------------------
static void gry_hud_lock(long on) {                 // fenêtres et radar cachés pendant les démos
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

void ext168_gryphon_release_assets(void);
void ext168_gryphon_load_assets(void) {
    long i;
    gry_boss = 0;
    gry_model = 0;
    BinModel *m = gry_intro_model = (BinModel *)syMalloc_wrap(0x440);
    void *big = syMalloc_wrap(INTRO_BUFFER);
    if (m) {
        m->motion = 0;
        if (big) {
            void *old = nj_texture_buffer;
            nj_texture_buffer = big;
            TBinModel_load_bml(m, 1, &gry_intro_bml, 0, 0, 0);
            nj_texture_buffer = old;
        } else {
            TBinModel_reset(m);
        }
    }
    if (big)
        syFree_wrap(big);
    if (m && m->motion && m->motion[0].motion) {
        gry_model = m = (BinModel *)syMalloc_wrap(0x440);
        if (m)
            TBinModel_load_bml(m, 1, &gry_bml, 0, 0, 0);
    }
    if (gry_model == 0 || m->entry == 0 || m->motion == 0 || m->entry[0].object == 0) {
        ext168_gryphon_release_assets();            // fichier absent ou illisible : pas de boss
        return;
    }
    for (i = 0; i < 27; i++)
        gry_motion_list[i] = i == INTRO_MOTION ? gry_intro_model->motion[0] : m->motion[i - (i > INTRO_MOTION)];
    ext168_bp_get(&gry_bp);
    for (i = 0; i < 2 + 110; i++)
        gry_vt[i] = TObjEneDD_ST_vtable[i];
    gry_vt[2 + 0] = (void *)gry_dtor;
    gry_vt[2 + 1] = (void *)gry_run_task;
    gry_vt[2 + 2] = (void *)gry_render;
    gry_vt[2 + 13] = (void *)gry_get_name;          // nom de la cible ; celui du parent vient de la table du Dragon
    gry_vt[2 + 37] = (void *)gry_nothing;           // search_target
    for (i = 53; i < 60; i++)
        gry_vt[2 + i] = (void *)gry_nothing;        // statuts : poison, paralysie, lenteur, confusion, gel, choc
    for (i = 69; i < 72; i++)
        gry_vt[2 + i] = (void *)gry_nothing;        // on_miss, on_hit, on_death
    gry_vt[2 + 93] = (void *)gry_run_phase;         // nul dans la vtable DC du parent
    gry_vt[2 + 94] = (void *)gry_update_spheres;
    gry_vt[2 + 110] = (void *)gry_nothing;
    gry_vt[2 + 111] = (void *)gry_render_edit_mode;
    gry_fx_load();
    ext365_boss_net = 0;
    gry_hud_lock(1);                                // jusqu'à la fin de la démo d'entrée, comme le Dragon
}

void ext168_gryphon_release_assets(void) {
    ext365_boss_net = 0;                            // le module va être déchargé
    if (gry_model) {
        TBinModel_release(gry_model, 1);
        gry_model = 0;
    }
    if (gry_intro_model) {
        TBinModel_release(gry_intro_model, 1);
        gry_intro_model = 0;
    }
}

void *ext168_gryphon_get(void) { return gry_boss; }

GryPower *gry_power(void) { return (GryPower *)gry_bp.move[2]; }

void ext168_gryphon_get_camera_points(Vec3f *at, Vec3f *eye) {
    Gry *e = gry_boss;
    if (e == 0) {
        *at = gry_camera_at;
        *eye = gry_camera_eye;
        return;
    }
    GryMove *a = (GryMove *)gry_bp.move[0];
    float *b = (float *)gry_bp.move[1];
    float *p, *q;
    if (e->altitude == 1) {
        p = a->cam_fly_at;
        q = b;
    } else if (e->altitude == 3) {
        p = b + 2;
        q = b + 4;
    } else {
        p = a->cam_ground_at;
        q = a->cam_ground_eye;
    }
    at->x = 0.0f;
    at->y = p[0];
    at->z = p[1];
    eye->x = 0.0f;
    eye->y = q[0];
    eye->z = q[1];
}

// ---- fonctions d'appui -------------------------------------------------------------------------
GryPlayer *gry_player(long id) { return chief_here(id) ? get_player_by_id(id) : 0; }    // joueur présent dans l'arène
float gry_rand(void) { return (float)rand() / 32768.0f; }
static float gry_roll(Gry *e) { return (float)(PSOV2Encryption_next(&e->rng) >> 16) / 65536.0f; }
static long gry_angle(float x, float z) { return (long)(atan2f(x, z) * 65536.0f / TWO_PI); }
static void gry_vt_call(Gry *e, long n) { ((Fn168)e->o.vt[2 + n])(e); }
static long gry_frame(Gry *e, float f) { return TObjMotion_frame_reached(e, f); }
static long gry_motion_done(Gry *e) { return e->motion_speed <= 0.0f; }
static void gry_play(Gry *e, long id) { snd_play_se_at_pos(id, &e->se_pos, 0, 0); }
static void gry_hold(Gry *e, long id) { snd_play_se_for_owner(id, e, &e->se_pos, 0, 0); }

GryFloor *gry_floor(Vec3f *p) {
    GryFloor *f = csnVecterUnder(p, 0x16EF);
    return f && f->poly->point.y <= LOW_FLOOR ? f : 0;
}

static void gry_altitude(Gry *e, long a) {
    e->altitude = a;
    e->pos.y = gry_ground_y[a];
}

static void gry_damping(Gry *e, float xz, float y, float angle) {
    e->velocity.x *= xz;
    e->velocity.y *= y;
    e->velocity.z *= xz;
    e->spin = (long)((float)e->spin * angle);
}

static void gry_accel(Gry *e, float a, long angle) {
    e->velocity.x += a * njSin(angle);
    e->velocity.z += a * njCos(angle);
}
static void gry_forward(Gry *e, float a) { gry_accel(e, a, e->angle_y); }

static void gry_turn_to(Gry *e, long max, long angle) {      // vitesse d'angle vers 0,6 fois l'écart, bornée à max
    long d = angle_diff_s16((long)((float)angle_diff_s16(e->angle_y, angle) * 0.6f), e->spin);
    if (d < -max)
        d = -max;
    else if (d > max)
        d = max;
    e->spin -= d;
}
static long gry_target_angle(Gry *e) {
    TObjEneDD_ST_update_target_direction(e);
    return gry_angle(e->target_dir.x, e->target_dir.z);
}
static void gry_turn_to_target(Gry *e, long max) { gry_turn_to(e, max, gry_target_angle(e)); }

static void gry_move(Gry *e) {
    e->angle_y += e->spin;
    e->pos.y += e->velocity.y;
    if (e->boss_flags & GF_WALL) {
        Vec3f d, to;
        d.x = e->velocity.x;
        d.y = 0.0f;
        d.z = e->velocity.z;
        float k = vec3_normalize_xz(&d);
        enemy_compute_step_stop_at_wall(e, &to, d.x, d.z, k);
        GryFloor *f = csnVecterUnder(&to, 0x16EF);
        if (f) {
            e->prev_pos = e->pos;
            e->pos.x = to.x;
            e->pos.z = to.z;
            e->floor_normal = f->poly->normal;
            e->no_floor_frames = 0;
        } else
            e->no_floor_frames++;
    } else {
        e->pos.x += e->velocity.x;
        e->pos.z += e->velocity.z;
    }
    if (!(e->boss_flags & GF_NO_DAMP)) {
        const float *k = gry_damp[e->altitude];
        gry_damping(e, k[0], k[1], k[2]);
    }
}

static void gry_send(Gry *e, long entry, long only);
#define NET_BEAT 150
static long net_beat;                               // le chef redit « je mène » : celui qui revient ne prend pas le rôle
static void gry_aim(Gry *e) {                       // étape 8 : cible, revue toutes les 32 images
    if (leads()) {
        TObjEneDD_ST_check_target_or_retarget(e, 1000.0f);
        if (e->target_id != e->net_target)          // en ligne, une seule console choisit la cible
            gry_send(e, 0, GC_TARGET);
    } else if (e->target_id != e->net_target)
        TObjEneDD_ST_set_target_id(e, e->net_target);
    if ((e->aim_count & 0x1F) == 0) {
        if (TObjEneDD_ST_check_target_visible(e))
            TObjEneDD_ST_target_point_from_target(e);
        else {                                      // centre de l'arène
            e->target_pos.x = 0.0f;
            e->target_pos.y = 0.0f;
            e->target_pos.z = 0.0f;
        }
    }
    e->aim_count++;
}

// ---- coups -------------------------------------------------------------------------------------
static void gry_desc(AttackDesc168 *d, long type, float power, float radius, float push) {
    d->type = type;
    d->power = power;
    d->radius = radius;
    d->push = push;
    d->flags = 1;                                   // joueurs
}
static void gry_attack(Gry *e, long n) { TObjEnemy_init_battle_params(e, 0, gry_bp.attack[n], 0); }
static void gry_push_ground(Vec3f *p, AttackDesc168 *d) {
    if (ext168_arena.push)
        ext168_arena.push(p, d);
}
static void gry_push_pillars(Vec3f *p, AttackDesc168 *d) {
    if (ext168_arena.pillars)
        ext168_arena.pillars(p, d);
}

static void gry_foot(Gry *e, long n) {
    AttackDesc168 d;
    Vec3f *p = &e->points[gry_feet[n]];
    gry_desc(&d, 0, 10.0f, 15.0f, 8.0f);
    int_list_clear(e->hit_list);
    gry_attack(e, AT_BASE);
    gry_push_ground(p, &d);
    attack_probe_strike2_at_point_listed(e, p, &d, e->hit_list);
    gry_particle(p, 0, P_FOOT, 1);
    // GC : en plus, des éclats de roche (particule à modèle 0x210) ; le DC n'a pas de particule à modèle
}
static void gry_steps(Gry *e, float f0, float f1, float f2, float f3) {
    if (gry_frame(e, f0))
        gry_foot(e, 0);
    else if (gry_frame(e, f1))
        gry_foot(e, 1);
    else if (gry_frame(e, f2))
        gry_foot(e, 2);
    else if (gry_frame(e, f3))
        gry_foot(e, 3);
    else
        return;
    gry_play(e, SE_STEP);
}

static void gry_landing_hit(Gry *e) {
    AttackDesc168 d;
    gry_desc(&d, 0, 0.0f, gry_power()->landing_radius, 7.0f);
    gry_attack(e, AT_LANDING);
    gry_push_ground(&e->pos, &d);
    attack_probe_strike2_at_owner(e, &d);
    gry_attack(e, AT_BASE);
}
static void gry_ground_burst(Gry *e) {
    Vec3f p = e->pos;
    p.y = 0.0f;
    gry_particle(&p, 0, P_LANDING, 1);
}
static void gry_touch_down(Gry *e) {
    gry_altitude(e, 0);
    gry_play(e, SE_LAND);
    gry_ground_burst(e);
    camera_quake(1);
    gry_landing_hit(e);
}

static void gry_flap(Gry *e) {                      // battement d'ailes : souffle au sol
    Vec3f p = e->pos;
    GryFloor *f = gry_floor(&p);
    if (f) {
        p.y = f->poly->point.y;
        gry_particle(&p, 0, P_FLAP, 1);
        gry_play(e, SE_FLAP);
    }
}
static void gry_flap_flying(Gry *e) {
    if (gry_frame(e, 14.0f))
        gry_flap(e);
}

static void gry_mid(const Vec3f *a, const Vec3f *b, float k, Vec3f *out) {
    out->x = a->x + (b->x - a->x) * k;
    out->y = a->y + (b->y - a->y) * k;
    out->z = a->z + (b->z - a->z) * k;
}

static void gry_bite(Gry *e) {                      // course : entre le corps et la bouche
    AttackDesc168 d;
    Vec3f p;
    gry_mid(&e->points[PT_MOUTH], &e->points[PT_BODY], 0.5f, &p);
    gry_desc(&d, 0, 10.0f, 35.0f, 10.0f);
    int_list_clear(e->hit_list);
    gry_attack(e, AT_BITE);
    attack_probe_strike2_at_point_listed(e, &p, &d, e->hit_list);
    gry_attack(e, AT_BASE);
}
static void gry_horn_touch(Gry *e) {                // pointe de la corne près du sol
    AttackDesc168 d;
    if (e->points[PT_HORN].y > 15.0f)
        return;
    gry_desc(&d, 0, 10.0f, 5.0f, 10.0f);
    int_list_clear(e->hit_list);
    gry_attack(e, AT_HORN);
    attack_probe_strike2_at_point_listed(e, &e->points[PT_HORN], &d, e->hit_list);
    gry_attack(e, AT_BASE);
}
static void gry_sweep_hit(Gry *e, Vec3f *p, float radius) {
    AttackDesc168 d;
    gry_desc(&d, 0, 0.0f, radius, 7.0f);
    gry_push_pillars(p, &d);
    attack_probe_strike2_at_point_listed(e, p, &d, e->hit_list);
}
static void gry_claws_hit(Gry *e) {
    int_list_clear(e->hit_list);
    gry_attack(e, AT_BODY);
    gry_sweep_hit(e, &e->points[PT_MOUTH], 30.0f);
    gry_sweep_hit(e, &e->points[PT_BODY], 50.0f);
    gry_attack(e, AT_BASE);
}
static void gry_wings_hit(Gry *e) {                 // cinq points par aile
    static const float radius[5] = { 20.0f, 30.0f, 50.0f, 30.0f, 20.0f };
    Vec3f p;
    int_list_clear(e->hit_list);
    gry_attack(e, AT_BODY);
    for (long i = 0; i < 5; i++)
        for (long side = 0; side < 2; side++) {
            Vec3f *w = &e->points[side ? PT_WING_R : PT_WING_L];
            if (i == 0)
                p = w[0];
            else if (i == 4)
                p = w[3];
            else
                gry_mid(&w[i - 1], &w[i], 0.5f, &p);
            gry_sweep_hit(e, &p, radius[i]);
        }
    gry_attack(e, AT_BASE);
}

void gry_lightning_hit(Gry *e, Vec3f *at, float radius) {
    AttackDesc168 d;
    gry_desc(&d, 3, gry_power()->lightning, radius, 20.0f);
    attack_probe_strike_at_point_listed(e, at, &d, 0);
}

// ---- émetteurs du vol en rase-mottes -----------------------------------------------------------
static void gry_emitter(void **slot, Vec3f *p, const long *ang, long id) {
    if (*slot == 0)
        *slot = gry_particle(p, ang, id, 0);
    else
        TParticleCtrl_set_position(*slot, p);
    if (*slot && ang)
        TParticleCtrl_set_rotation(*slot, ang);
}
static void gry_drop_all(void **slots, long n) {
    while (n > 0)
        gry_drop(&slots[--n]);
}
static void gry_hush(void **slots, long n) {        // une image sans émission, hors de la vue
    Vec3f away;
    away.x = 0.0f;
    away.y = -10000.0f;
    away.z = 0.0f;
    for (long i = 0; i < n; i++)
        if (slots[i]) {
            TParticleCtrl_set_position(slots[i], &away);
            TParticleCtrl_suppress_emission(slots[i]);
        }
}
static void gry_claw_wake(Gry *e) {                 // 40 devant la bouche
    long ang[3];
    Vec3f p = e->points[PT_MOUTH];
    p.x += njSin(e->angle_y) * 40.0f;
    p.z += njCos(e->angle_y) * 40.0f;
    ang[0] = 0x4000;
    ang[1] = e->angle_y;
    ang[2] = 0;
    gry_emitter(&e->mouth_ptcl[0], &p, ang, P_CLAW1);
    gry_emitter(&e->mouth_ptcl[1], &p, 0, P_CLAW2);
    gry_emitter(&e->mouth_ptcl[2], &p, ang, P_CLAW3);
}
static void gry_wing_wake(Gry *e) {                 // huit points par aile, posés sur le sol
    Vec3f p[8];
    void **slot = e->wing_ptcl;
    for (long side = 0; side < 2; side++) {
        Vec3f *w = &e->points[side ? PT_WING_R : PT_WING_L];
        long i;
        for (i = 0; i < 4; i++)
            p[i] = w[i];
        gry_mid(&w[0], &w[1], 1.0f / 3.0f, &p[4]);
        gry_mid(&w[0], &w[1], 2.0f / 3.0f, &p[5]);
        gry_mid(&w[1], &w[2], 0.5f, &p[6]);
        gry_mid(&w[2], &w[3], 0.5f, &p[7]);
        for (i = 0; i < 8; i++) {
            GryFloor *f = csnVecterUnder(&p[i], 0x16EF);
            if (f == 0)
                p[i].y = -1000.0f;
            else
                p[i].y = f->poly->point.y <= LOW_FLOOR ? f->poly->point.y : LOW_FLOOR;
            gry_emitter(slot++, &p[i], 0, P_WING);
        }
    }
}
static void gry_low_flight_effects(Gry *e) {
    if (e->boss_flags & GF_CLAWS) {
        gry_claws_hit(e);
        gry_claw_wake(e);
    } else {
        gry_wings_hit(e);
        gry_wing_wake(e);
        gry_hold(e, SE_SWOOP);
    }
}

// ---- scripts -----------------------------------------------------------------------------------
static float gry_dice(Gry *e) {                     // tirages d'une action : les mêmes sur toutes les consoles
    e->rnd = e->rnd * 1103515245 + 12345;
    return (float)((e->rnd >> 16) & 0x7FFF) / 32768.0f;
}
static long gry_int(Gry *e, const ScriptEntry *s, long k) { return s->i[k].v + (long)((float)s->i[k].rnd * gry_dice(e)); }
static float gry_float(Gry *e, const ScriptEntry *s, long k) { return s->f[k].v + s->f[k].rnd * gry_dice(e); }
static long gry_sign(Gry *e, const ScriptEntry *s, long k) {        // 1, -1, ou au hasard si 0
    long v = s->i[k].v;
    if (v)
        return v > 0 ? 1 : -1;
    return gry_dice(e) < 0.5f ? -1 : 1;
}

// entrée de script -> action (GC 8005EE7C et ses aides)
static void gry_make_action(Gry *e, const ScriptEntry *s, GryAction *a) {
    a->phase = (short)s->phase;
    a->frames = s->frames + (short)((float)s->frames_rnd * gry_dice(e));
    for (long i = 0; i < 4; i++)
        a->p[i].i = 0;
    switch (s->phase) {
    case 8:                                         // rotation, vitesse
        a->p[0].i = gry_int(e, s, 1) * gry_sign(e, s, 0);
        a->p[1].f = gry_float(e, s, 0);
        break;
    case 9:                                         // rotation max, sens, vitesse, rayon
        a->p[0].i = gry_int(e, s, 1);
        a->p[1].i = gry_sign(e, s, 0);
        a->p[2].f = gry_float(e, s, 0);
        a->p[3].f = gry_float(e, s, 1);
        break;
    case 0xA: {                                     // but x, but z, vitesse, rotation max
        long kind = gry_int(e, s, 0);
        if (kind == 1) {
            a->p[0].f = gry_float(e, s, 1);
            a->p[1].f = gry_float(e, s, 2);
        } else if (kind == 0) {                     // même direction depuis le centre, à un rayon donné
            long ang = gry_angle(e->pos.x, e->pos.z);
            float r = gry_float(e, s, 1);
            a->p[0].f = r * njSin(ang);
            a->p[1].f = r * njCos(ang);
        }
        a->p[2].f = gry_float(e, s, 0);
        a->p[3].i = gry_int(e, s, 1);
        break;
    }
    case 0xE: {                                     // pas de rotation, vitesse, carré du rayon
        float r = gry_float(e, s, 1);
        a->p[2].f = r * r;
        a->p[1].f = gry_float(e, s, 0);
        a->p[0].i = gry_int(e, s, 1) * gry_sign(e, s, 0);
        break;
    }
    case 0x1B: case 0x1E:                           // graine des éclairs
        gry_dice(e);
        a->p[0].i = e->rnd;
        break;
    }
}

static void gry_script(Gry *e, long n) { e->script = ext168_scripts + ext168_script_first[n]; }

static void gry_default_script(Gry *e) {
    static const unsigned char n[4] = { 0x10, 2, 0x17, 0x18 };
    gry_script(e, n[e->altitude]);
}

static long gry_level(void) {
    long l = gry_power()->level;
    return l < 0 ? 0 : l > 8 ? 8 : l;
}

// fin d'un script (entrée 0x21) : script suivant d'après son groupe (GC 8005F130)
static void gry_choose_script(Gry *e) {
    static const float cut3[4] = { 0.3f, 0.4f, 0.6f, 0.8f };
    float r = gry_rand();
    long lv = gry_level(), n;
    switch (e->script->i[0].v) {
    case 0:
        n = r < 0.6f ? 2 : r < 0.9f ? 3 : 4;
        break;
    case 1:
        if ((e->boss_flags & GF_SCRIPT) && lv > 4) {
            e->boss_flags &= ~GF_SCRIPT;
            n = 9;
            break;
        }
        e->boss_flags |= GF_SCRIPT;
        if (r < gry_again[lv])
            n = 9;
        else {
            float life = (float)e->current_hp / (float)e->max_hp;
            n = gry_horns[lv] <= gry_rand() ? 5 : 7;
            if (life <= gry_rand())
                n++;
        }
        break;
    case 2:
        n = r < gry_again[lv] ? 9 : 0xA;
        break;
    case 3:
        for (n = 0; n < 4 && r >= cut3[n]; n++)
            ;
        n += 0xB;
        break;
    case 4:
        if (r < 0.2f)
            n = lv < 2 ? 0x10 : 0x13;
        else if (r < 0.6f)
            n = lv < 4 ? 0x11 : 0x14;
        else
            n = lv < 6 ? 0x12 : 0x15;
        break;
    case 5:
        n = 0x16;
        break;
    case 6:
        n = 4;
        break;
    default:
        gry_default_script(e);
        return;
    }
    gry_script(e, n);
}

// ---- en ligne (doc 565) : le chef choisit chaque entrée de script et l'envoie avec une graine ; les autres refont les mêmes tirages
struct GryCmd {                                     // 6x19, 16 octets
    unsigned char sub, words;
    unsigned short id;
    unsigned char entry, who;                       // entrée du script ; cible (15 : aucune) | altitude << 4 | GC_*
    unsigned short seed;
    unsigned char xz[3], from;                      // place sur 12 bits : jusqu'à 2047 ; numéro du chef | GC_TARGET
    short angle;
    signed char vx, vz;                             // vitesse, en quarts
};
#define GC_CLAWS 0x40
#define GC_SCRIPT 0x80
#define NET_DRIFT 4.0f

static long gry_pack(float v) { return (long)(v < -2047.0f ? -2047.0f : v > 2047.0f ? 2047.0f : v) & 0xFFF; }
static signed char gry_pack_speed(float v) { return (signed char)((v < -31.0f ? -31.0f : v > 31.0f ? 31.0f : v) * 4.0f); }
static float gry_unpack(long v) { return (float)(((v & 0xFFF) ^ 0x800) - 0x800); }

static void gry_send(Gry *e, long entry, long only) {
    e->net_target = e->target_id;
    net_beat = 0;
    if (!is_online_game())
        return;
    GryCmd c;
    long k = gry_pack(e->pos.x) | gry_pack(e->pos.z) << 12;
    c.sub = 0x19;
    c.words = sizeof(c) / 4;
    c.id = e->entity_id;
    c.entry = (unsigned char)entry;
    c.who = (unsigned char)((e->target_id < 4 ? e->target_id : 15) | e->altitude << 4);
    if (e->boss_flags & GF_CLAWS)
        c.who |= GC_CLAWS;
    if (e->boss_flags & GF_SCRIPT)
        c.who |= GC_SCRIPT;
    c.seed = (unsigned short)e->rnd;
    c.xz[0] = (unsigned char)k;
    c.xz[1] = (unsigned char)(k >> 8);
    c.xz[2] = (unsigned char)(k >> 16);
    c.from = (unsigned char)(local_slot | only);
    c.angle = (short)e->angle_y;
    c.vx = gry_pack_speed(e->velocity.x);
    c.vz = gry_pack_speed(e->velocity.z);
    send_subcommand_immediate(&c);
}
static void gry_take_entry(Gry *e, const ScriptEntry *s) {
    gry_make_action(e, s, &e->actions[0]);
    e->script = s->phase != 0x22 ? s + 1 : s;
    e->action = &e->actions[0];
    e->boss_flags |= GF_ACTION;
    if (is_online_game())
        e->aim_count = 0;                           // la cible est relue aux mêmes images partout
}
static void gry_net_receive(void *cmd) {
    GryCmd *c = (GryCmd *)cmd;
    Gry *e = gry_boss;
    if (e == 0 || c->id != e->entity_id || (e->boss_flags & GF_DEFEATED) || !chief_heard(c->from & 3))
        return;
    long k = c->who & 15;
    e->net_target = (unsigned short)(k == 15 ? 0xFFFF : k);
    TObjEneDD_ST_set_target_id(e, e->net_target);
    if (c->from & GC_TARGET)
        return;
    const ScriptEntry *s = ext168_scripts + c->entry;
    TObjEnemy_set_phase(e, 0x21);                   // finit la phase en cours, ou la démo d'entrée de celui qui arrive
    gry_altitude(e, c->who >> 4 & 3);
    e->boss_flags &= ~(GF_CLAWS | GF_SCRIPT);
    if (c->who & GC_CLAWS)
        e->boss_flags |= GF_CLAWS;
    if (c->who & GC_SCRIPT)
        e->boss_flags |= GF_SCRIPT;
    if (s >= ext168_scripts + ext168_script_first[DEATH_SCRIPT])
        e->boss_flags |= GF_DYING;
    k = c->xz[0] | c->xz[1] << 8 | c->xz[2] << 16;
    float x = gry_unpack(k), z = gry_unpack(k >> 12), dx = x - e->pos.x, dz = z - e->pos.z;
    if (dx * dx + dz * dz > NET_DRIFT * NET_DRIFT) {
        e->pos.x = x;
        e->pos.z = z;
    }
    e->velocity.x = (float)c->vx / 4.0f;
    e->velocity.z = (float)c->vz / 4.0f;
    e->angle_y = c->angle;
    e->rnd = c->seed;
    gry_take_entry(e, s);
    TObjEnemy_set_phase(e, e->action->phase);
}

// action suivante du script, appliquée tout de suite
static void gry_next_action(Gry *e) {
    if (e->script == 0)
        gry_default_script(e);
    while (e->script->phase == 0x21)
        gry_choose_script(e);
    e->rnd = (unsigned long)rand() & 0xFFFF;
    if (is_online_game())                           // le total des dégâts, pour celui dont le boss est neuf
        enemy_send_state_6x0A(e, 0);
    gry_send(e, e->script - ext168_scripts, 0);
    gry_take_entry(e, e->script);
    if (e->phase != e->action->phase)
        TObjEnemy_set_phase(e, e->action->phase);
}
static void gry_start_script(Gry *e, long n) {
    gry_script(e, n);
    gry_next_action(e);
}

static void gry_end_action(Gry *e) {                // passe à la phase 0x21, d'où part l'action suivante
    if (e->action < &e->actions[1])
        e->action++;
    if (e->phase != e->action->phase)
        TObjEnemy_set_phase(e, e->action->phase);
}
static void gry_countdown(Gry *e) {
    if (e->phase != 4 && e->action->frames > 0 && --e->action->frames == 0)
        gry_end_action(e);
}

// ---- phases ------------------------------------------------------------------------------------
static void gry_play_motion(Gry *e, long m, long altitude) {    // entrée commune des phases
    e->motion_index = (short)m;
    gry_vt_call(e, 102);                            // make_targetable
    gry_altitude(e, altitude);
}

// courbe en deux moitiés d'une descente ou d'une remontée en rase-mottes : sens 1 descend, -1 remonte
static void gry_swoop_curve(Gry *e, float half, float amp, float sense, float tilt) {
    float t = (float)e->timer, side = 1.0f;
    if (t >= half) {
        t = half * 2.0f - t;
        side = -1.0f;
    }
    e->pos.y = 67.0f + amp + amp * sense * side * njCos((long)(t * 16384.0f / half));
    e->angle_x = (long)(t * tilt / half);
    e->timer++;
}
static float gry_sine(float f, float n) { return njSin((long)(f * 16384.0f / n)); }

static void gry_stand(Gry *e, long step) {          // 1
    if (step == 0)
        TObjMotion_advance_motion(e);
    else if (step == 4)
        gry_play_motion(e, M_STAND, 0);
}

static void gry_walk(Gry *e, long step) {           // 2
    switch (step) {
    case 0: {
        TObjMotion_advance_motion(e);
        TObjEneDD_ST_update_target_direction(e);
        gry_steps(e, 21.0f, 5.0f, 20.0f, 8.0f);
        float f = e->motion_frame;
        if (f < 4.0f || (f >= 10.0f && f < 18.0f) || f >= 25.0f)
            enemy_turn_and_move_stop_snap_floor(e, 0x100, 1.8f);
        break;
    }
    case 4:
        gry_play_motion(e, M_WALK, 0);
        e->boss_flags |= GF_WALL;
        e->aim_count = 0;
        break;
    case 5:
        e->boss_flags &= ~GF_WALL;
        break;
    case 8:
        gry_aim(e);
        break;
    }
}

static void gry_set_intro_end(Gry *e) {             // place du boss à la fin de la démo d'entrée
    e->pos.x = 23.0f;
    e->pos.y = 180.0f;
    e->pos.z = 991.0f;
    e->angle_x = -0xB70;
    e->angle_y = 0x8F7E;
    e->angle_z = 0;
}
static void gry_intro(Gry *e, long step) {          // 4
    Vec3f p;
    switch (step) {
    case 4:
        e->motion_index = M_STAND;
        gry_altitude(e, 1);
        TObjMotion_advance_motion(e);
        e->pos.x = 0.0f;
        e->pos.y = 0.0f;
        e->pos.z = 0.0f;
        e->angle_x = 0;
        e->angle_y = 0;
        e->angle_z = 0;
        e->step = 0;
        e->timer = 0;
        e->boss_flags |= GF_NO_SPHERES;
        e->demo_active = 1;
        gry_demo_create(&e->demo_active);
        e->motion_index = M_INTRO;                  // la motion porte tout le déplacement
        gry_hud_lock(1);
        local_player_request_interaction_phase();
        break;
    case 0:
        if (e->step == 1) {
            gry_set_intro_end(e);
            TObjMotion_advance_motion(e);
            break;
        }
        TObjMotion_advance_motion(e);
        if (e->motion_ctrl & 0x10) {
            e->step = 1;
            gry_hud_lock(0);
            e->motion_index = M_FLY;
        }
        if (gry_frame(e, 68.0f)) {
            p.x = 27.0f;
            p.y = 0.0f;
            p.z = 175.0f;
            gry_particle(&p, 0, P_LANDING, 1);
            vibration_start_custom(1, 5, 30);
        } else {
            p.x = 153.0f;
            p.y = 437.0f;
            p.z = 1347.0f;
            if (gry_frame(e, 210.0f)) {
                gry_particle(&p, 0, P_LANDING, 1);
                vibration_start_custom(1, 5, 30);
            } else if (gry_frame(e, 420.0f) || gry_frame(e, 463.0f))
                gry_particle(&p, 0, P_FLAP, 1);
        }
        if (gry_frame(e, 290.0f)) {
            snd_play_se_at_pos(SE_INTRO_FALL, 0, 0, 0);
            vibration_start_custom(1, 5, 30);
        }
        if (gry_frame(e, 100.0f) || gry_frame(e, 405.0f))
            snd_play_se_at_pos(SE_TAKEOFF, 0, 0, 0);
        if (gry_frame(e, 210.0f))
            snd_play_se_at_pos(SE_LAND, 0, 0, 0);
        if (gry_frame(e, 455.0f)) {
            snd_play_se_at_pos(SE_TAKEOFF, 0, 0, 0);
            vibration_start_custom(1, 5, 30);
        }
        if (gry_frame(e, 265.0f) && ext168_arena.pillar_demo)
            ext168_arena.pillar_demo();
        break;
    case 9:
        if (e->step == 1 && chief_free()) {
            gry_set_intro_end(e);                   // la place part avec l'action
            gry_start_script(e, 0);
        }
        break;
    case 5:
        gry_set_intro_end(e);
        e->demo_active = 0;                         // la démo rend la caméra
        e->boss_flags &= ~GF_NO_SPHERES;
        gry_hud_lock(0);
        local_player_end_interaction_phase();
        break;
    }
}

static void gry_dying(Gry *e, long step) {          // 5
    switch (step) {
    case 4: {
        e->motion_index = M_DEAD;
        gry_vt_call(e, 101);                        // make_untargetable
        gry_altitude(e, 1);
        e->boss_flags |= GF_DEAD | GF_NO_SPHERES | GF_BUSY;
        e->step = 0;
        e->timer = 0;
        e->angle_y = gry_angle(-e->pos.x, -e->pos.z);   // chute vers le centre, depuis 600
        e->pos.x = -600.0f * njSin(e->angle_y);
        e->pos.y = 360.0f;
        e->pos.z = -600.0f * njCos(e->angle_y);
        snd_play_adx_effect("dradeath.adx");
        gry_hud_lock(1);
        DemoCam168 cam;
        cam.kind = 2;
        cam.flag = 0;
        cam.f_02 = 0;
        cam.f_04 = 0.0f;
        cam.f_08 = 0.5f;
        camera_set_mode(2);
        demo_camera_set_params(&cam, 0x31C7);
        demo_camera_set_origin(&e->pos, &e->pos, &e->angle_x);
        break;
    }
    case 0:
        TObjMotion_advance_motion(e);
        if (gry_frame(e, 110.0f)) {
            Vec3f p = e->pos;
            p.y = -30.0f;
            gry_particle(&p, 0, P_DEATH, 1);
            for (long i = 0; i < 3; i++)
                gry_particle(&p, 0, P_DEATH2, 1);
            snd_play_se_at_pos(SE_DEATH, 0, 0, 0);
        }
        if (e->step == 1) {
            if (++e->timer >= 50)
                gry_end_action(e);
        } else if (e->motion_ctrl & 0x10) {
            e->step = 1;
            e->timer = 0;
        }
        break;
    case 5: {
        Vec3f at = e->pos;                          // objet laissé au centre de l'arène
        e->boss_flags &= ~(GF_BUSY | GF_NO_SPHERES);
        e->pos.x = 0.0f;
        e->pos.y = 2.0f;
        e->pos.z = 0.0f;
        e->center = e->pos;
        enemy_on_defeated(e);
        quest_flag_set_or_send(0x52);
        e->pos = at;
        e->center = at;
        e->entity_flags = 0x12008;
        ((void (*)(void *, long))e->o.vt[2 + 81])(e, 0);
        gry_hud_lock(0);
        camera_restore_player_mode();
        break;
    }
    }
}

static void gry_take_off(Gry *e, long step) {       // 6
    float f;
    switch (step) {
    case 4:
        gry_play_motion(e, M_TAKEOFF, 0);
        e->step = 0;
        break;
    case 0:
        TObjMotion_advance_motion(e);
        f = e->motion_frame;
        if (e->step == 0) {
            if (gry_frame(e, 25.0f)) {
                gry_forward(e, 5.0f);
                e->boss_flags |= GF_BUSY;
                gry_foot(e, 0);
                gry_foot(e, 1);
                e->altitude = 1;
                camera_quake_custom(0.15f, 0x14);
                gry_play(e, SE_TAKEOFF);
                e->step = 1;
            }
        } else {
            gry_forward(e, 1.0f);
            if (e->step == 1) {
                e->pos.y = (f - 25.0f) * (f - 25.0f) * 12.5f + 65.0f;
                if (gry_frame(e, 27.0f))
                    e->step = 2;
            } else if (e->step == 2) {
                e->pos.y = 180.0f - (30.0f - f) * (30.0f - f) * 65.0f / 9.0f;
                if (gry_frame(e, 30.0f)) {
                    e->pos.y = 180.0f;
                    e->step = 3;
                }
            } else if (gry_motion_done(e))
                gry_end_action(e);
        }
        if (gry_frame(e, 20.0f) || gry_frame(e, 28.0f))
            gry_flap(e);
        break;
    case 5:
        gry_altitude(e, 1);
        e->boss_flags &= ~GF_BUSY;
        break;
    }
}

static void gry_shoot(Gry *e, long step) {          // 7 : boule de la bouche
    Vec3f *mouth = &e->points[PT_MOUTH];
    switch (step) {
    case 4:
        gry_play_motion(e, M_SHOT, 1);
        e->step = 0;
        e->aim_count = 0;
        gry_drop(&e->mouth_ptcl[0]);
        break;
    case 0: {
        TObjMotion_advance_motion(e);
        if (e->step == 2) {
            if (gry_motion_done(e))
                gry_end_action(e);
            break;
        }
        e->step = 1;
        if (gry_frame(e, 8.0f))
            gry_play(e, SE_SHOT1);
        if (gry_frame(e, 20.0f))
            gry_play(e, SE_SHOT2);
        if (gry_frame(e, 12.0f))
            gry_flap(e);
        float f = e->motion_frame;
        if (f > 18.0f)
            gry_drop(&e->mouth_ptcl[0]);
        else if (f >= 8.0f)
            gry_emitter(&e->mouth_ptcl[0], mouth, 0, P_CHARGE);
        if (gry_frame(e, 20.5f)) {
            Vec3f to = e->target_pos, dir;
            to.y = 0.0f;
            dir.x = njSin(e->angle_y) * 150.0f;
            dir.y = mouth->y * -0.5f;
            dir.z = njCos(e->angle_y) * 150.0f;
            gry_shock_create(e, mouth, &dir, &to, e->target_id);
            gry_particle(mouth, 0, P_SHOT, 1);
            e->step = 2;
        }
        break;
    }
    case 5:
        gry_drop(&e->mouth_ptcl[0]);
        break;
    case 8:
        gry_aim(e);
        break;
    }
}

static void gry_fly_turn(Gry *e, long step) {       // 8 : vol en tournant
    if (step == 0) {
        TObjMotion_advance_motion(e);
        gry_flap_flying(e);
        gry_forward(e, e->action->p[1].f);
        e->spin += e->action->p[0].i;
    } else if (step == 4)
        gry_play_motion(e, M_FLY, 1);
}

static void gry_fly_circle(Gry *e, long step) {     // 9 : cercle autour du centre, face à la cible
    switch (step) {
    case 0: {
        TObjMotion_advance_motion(e);
        gry_flap_flying(e);
        GryAction *a = e->action;
        float r = a->p[3].f;
        long side = r * r < e->pos.x * e->pos.x + e->pos.z * e->pos.z ? 0x5000 : 0x4000;
        if (a->p[1].i <= 0)
            side = -side;
        gry_accel(e, a->p[2].f, gry_angle(e->pos.x, e->pos.z) + side);
        gry_turn_to_target(e, a->p[0].i);
        break;
    }
    case 4:
        gry_play_motion(e, M_FLY, 1);
        e->aim_count = 0;
        break;
    case 8:
        gry_aim(e);
        break;
    }
}

static void gry_fly_to(Gry *e, long step) {         // 0xA : vol vers un point
    if (step == 0) {
        TObjMotion_advance_motion(e);
        gry_flap_flying(e);
        GryAction *a = e->action;
        float x = a->p[0].f - e->pos.x, z = a->p[1].f - e->pos.z;
        gry_turn_to(e, a->p[3].i, e->wanted_angle);
        gry_accel(e, a->p[2].f, gry_angle(x, z));
        if (x * x + z * z < 10.0f)
            gry_end_action(e);
    } else if (step == 4) {
        gry_play_motion(e, M_FLY, 1);
        e->wanted_angle = gry_angle(e->action->p[0].f - e->pos.x, e->action->p[1].f - e->pos.z);
    }
}

static void gry_land(Gry *e, long step) {           // 0xB
    switch (step) {
    case 4:
        gry_play_motion(e, M_LAND, 1);
        e->boss_flags |= GF_BUSY;
        e->step = 0;
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->step == 0) {
            gry_forward(e, 0.75f);
            if (gry_frame(e, 1.0f))
                e->step = 1;
        } else if (e->step == 1) {
            float f = e->motion_frame - 1.0f;
            e->pos.y = 180.0f - f * f * 115.0f / 484.0f;
            gry_forward(e, 0.75f);
            if (gry_frame(e, 23.0f)) {
                gry_touch_down(e);
                e->step = 2;
            }
        } else if (gry_motion_done(e))
            gry_end_action(e);
        if (gry_frame(e, 24.0f))
            gry_flap(e);
        break;
    case 5:
        gry_altitude(e, 0);
        e->boss_flags &= ~GF_BUSY;
        break;
    }
}

// 0xC ailes, 0x11 serres : montée, puis descente en rase-mottes
static void gry_swoop_in(Gry *e, long step, long claws) {
    switch (step) {
    case 4:
        gry_play_motion(e, claws ? M_CLAW_IN : M_SWOOP_IN, 1);
        e->boss_flags |= claws ? GF_BUSY | GF_CLAWS : GF_BUSY;
        e->step = 0;
        break;
    case 0: {
        float top = claws ? 9.0f : 18.0f, speed = 2.1f;
        long half = claws ? 10 : 15;
        TObjMotion_advance_motion(e);
        if (e->step == 0) {
            speed = 0.25f;
            e->pos.y = 180.0f + (claws ? 20.0f : 120.0f) * gry_sine(e->motion_frame, top);
            if (gry_frame(e, top)) {
                e->step = 1;
                e->timer = 0;
            }
        } else if (e->step == 1) {
            gry_swoop_curve(e, (float)half, claws ? 66.5f : 116.5f, 1.0f, 6144.0f);
            if (e->timer > half * 2) {
                gry_altitude(e, 2);
                e->angle_x = 0;
                e->step = 2;
            }
        } else if (e->motion_index == (claws ? M_CLAW : M_SWOOP))
            gry_end_action(e);
        gry_forward(e, speed);
        if (gry_frame(e, claws ? 5.0f : 10.0f))
            gry_flap(e);
        break;
    }
    case 5:
        e->boss_flags &= ~GF_BUSY;
        gry_altitude(e, 2);
        e->angle_x = 0;
        break;
    }
}

static void gry_low_flight(Gry *e, long step) {     // 0xD : tout droit, coups des ailes ou du corps
    if (step == 0) {
        TObjMotion_advance_motion(e);
        gry_forward(e, 3.5f);
        gry_low_flight_effects(e);
    } else if (step == 4) {
        gry_play_motion(e, e->boss_flags & GF_CLAWS ? M_CLAW : M_SWOOP, 2);
        e->timer = 0;
    }
}

static void gry_low_circle(Gry *e, long step) {     // 0xE : tour de l'arène, penché dans le virage
    if (step == 0) {
        GryAction *a = e->action;
        TObjMotion_advance_motion(e);
        long side = a->p[2].f < e->pos.x * e->pos.x + e->pos.z * e->pos.z ? 0x5000 : 0x4000;
        long from = gry_angle(e->pos.x, e->pos.z), turn = a->p[0].i, d;
        float speed = a->p[1].f;
        if (turn < 1) {
            d = angle_diff_s16(e->angle_y, from - side);
            if (d < 0)
                e->spin += turn;
        } else {
            d = angle_diff_s16(e->angle_y, from + side);
            if (d > 0)
                e->spin += turn;
        }
        if (d > 6144 || d < -6144)
            speed *= 0.8f;
        gry_forward(e, speed);
        long left = a->frames;
        if (left <= 6) {                            // se redresse avant la fin
            if (left > 0)
                e->angle_z -= e->angle_z / left;
        } else {
            long lean = e->spin * -4;
            lean = lean < -0x600 ? -0x600 : lean > 0x600 ? 0x600 : lean;
            e->angle_z += (long)((float)angle_diff_s16(e->angle_z, lean) * 0.2f);
        }
        gry_low_flight_effects(e);
    } else if (step == 4)
        gry_play_motion(e, e->boss_flags & GF_CLAWS ? M_CLAW : M_SWOOP, 2);
    else if (step == 5)
        e->angle_z = 0;
}

// 0xF ailes, 0x12 serres : pose au sol en fin de rase-mottes
static void gry_swoop_land(Gry *e, long step, long claws) {
    static const GryPoint wing_y[4] = { { { 0.0f, 67.0f, 0.0f }, 0.0f }, { { 0.0f, 107.0f, 0.0f }, 0.0f },
                                        { { 0.0f, 147.0f, 0.0f }, 0.0f }, { { 0.0f, 65.0f, 0.0f }, 0.0f } };
    static const GryPoint claw_y[4] = { { { 0.0f, 67.0f, 0.0f }, 0.0f }, { { 0.0f, 157.0f, 0.0f }, 0.0f },
                                        { { 0.0f, 307.0f, 0.0f }, 0.0f }, { { 0.0f, 65.0f, 0.0f }, 0.0f } };
    switch (step) {
    case 4:
        gry_play_motion(e, claws ? M_CLAW_LAND : M_SWOOP_LAND, 1);
        e->boss_flags |= GF_BUSY;
        gry_hush(e->mouth_ptcl, 3);
        gry_hush(e->wing_ptcl, 16);
        e->step = 0;
        break;
    case 0: {
        float end = claws ? 17.0f : 20.0f;
        TObjMotion_advance_motion(e);
        if (e->step == 0) {
            Vec3f p;
            gry_forward(e, 1.5f);
            gry_bezier(e->motion_frame / end, claws ? claw_y : wing_y, 4, &p);
            e->pos.y = p.y;
            if (gry_frame(e, end)) {
                gry_touch_down(e);
                e->step = 1;
            }
        } else if (gry_motion_done(e))
            gry_end_action(e);
        if (claws && gry_frame(e, 4.0f))
            gry_flap(e);
        break;
    }
    case 5:
        e->boss_flags &= ~(GF_BUSY | GF_CLAWS);
        gry_drop_all(e->mouth_ptcl, 3);
        gry_drop_all(e->wing_ptcl, 16);
        break;
    }
}

// 0x10 ailes, 0x13 serres : remontée
static void gry_swoop_out(Gry *e, long step, long claws) {
    switch (step) {
    case 4:
        gry_play_motion(e, claws ? M_CLAW : M_SWOOP, 1);
        e->boss_flags |= GF_BUSY;
        gry_hush(e->mouth_ptcl, 3);
        gry_hush(e->wing_ptcl, 16);
        e->step = 0;
        e->timer = 0;
        break;
    case 0: {
        float speed = 2.3f;
        float from = claws ? 11.0f : 10.0f, top = claws ? 230.0f : 300.0f;
        TObjMotion_advance_motion(e);
        if (e->step == 0) {
            gry_swoop_curve(e, 19.5f, claws ? 81.5f : 116.5f, -1.0f, -5120.0f);
            if (e->timer == (claws ? 11 : 17))
                e->motion_index = claws ? M_CLAW_OUT : M_SWOOP_OUT;
            else if (e->timer > 39) {
                e->pos.y = top;
                e->angle_x = 0;
                e->step = 1;
            }
            if (claws && gry_frame(e, 7.0f))
                gry_flap(e);
        } else {
            speed = 0.25f;
            float f = e->motion_frame < from ? 0.0f : e->motion_frame - from;
            e->pos.y = top - (top - 180.0f) * gry_sine(f, e->motion_frames - from);
            if (!claws && gry_frame(e, 17.0f))
                gry_flap(e);
            if (gry_motion_done(e))
                gry_end_action(e);
        }
        gry_forward(e, speed);
        break;
    }
    case 5:
        e->boss_flags &= ~(GF_BUSY | GF_CLAWS);
        gry_drop_all(e->mouth_ptcl, 3);
        gry_drop_all(e->wing_ptcl, 16);
        e->pos.y = 180.0f;
        e->angle_x = 0;
        break;
    }
}

static void gry_run_in(Gry *e, long step) {         // 0x14
    if (step == 0) {
        TObjMotion_advance_motion(e);
        if (e->motion_index == M_RUN)
            gry_end_action(e);
    } else if (step == 4)
        gry_play_motion(e, M_RUN_IN, 0);
}

static void gry_run(Gry *e, long step) {            // 0x15 : charge et morsure
    switch (step) {
    case 4:
        gry_play_motion(e, M_RUN, 0);
        e->boss_flags |= GF_WALL | GF_NO_DAMP;
        break;
    case 0: {
        TObjMotion_advance_motion(e);
        TObjEneDD_ST_update_target_direction(e);
        gry_bite(e);
        gry_steps(e, 12.0f, 8.0f, 15.0f, 11.0f);
        float f = e->motion_frame, speed = 0.0f, keep = 0.9f;
        long turn = 0;
        if (f >= 10.0f && f < 17.0f) {
            turn = 0xD0;
            speed = 1.0f;
            keep = 0.86f;
        }
        if (gry_frame(e, 0.5f)) {                   // détente
            turn += 0x500;
            speed += 9.0f;
        }
        gry_damping(e, keep, 0.75f, 0.75f);
        gry_forward(e, speed);
        gry_turn_to_target(e, turn);
        break;
    }
    case 5:
        e->boss_flags &= ~(GF_WALL | GF_NO_DAMP);
        break;
    case 8:
        gry_aim(e);
        break;
    }
}

static void gry_run_out(Gry *e, long step) {        // 0x16 : dernier bond
    switch (step) {
    case 4:
        gry_play_motion(e, M_RUN_OUT, 0);
        e->boss_flags |= GF_WALL | GF_NO_DAMP;
        break;
    case 0:
        TObjMotion_advance_motion(e);
        gry_damping(e, e->motion_frame >= 15.0f ? 0.86f : 0.9f, 0.75f, 0.75f);
        if (gry_frame(e, 3.0f))
            gry_forward(e, 11.0f);
        if (gry_frame(e, 15.0f)) {
            gry_ground_burst(e);
            gry_landing_hit(e);
            gry_play(e, SE_LAND);
        }
        if (gry_motion_done(e))
            gry_end_action(e);
        break;
    case 5:
        e->boss_flags &= ~(GF_WALL | GF_NO_DAMP);
        break;
    }
}

// 0x17, 0x18, 0x19 : accroupi, tête baissée ; la collision avant reste posée
static void gry_crouch(Gry *e, long step, long part) {
    static const unsigned char motion[3] = { M_CROUCH_IN, M_CROUCH, M_CROUCH_OUT };
    if (step == 4) {
        gry_play_motion(e, motion[part], 0);
        if (part)
            gry_colli_place(e->colli, &e->pos, e->angle_y);
    } else if (step == 5)
        gry_colli_off(e->colli);
    else if (step == 0) {
        TObjMotion_advance_motion(e);
        gry_horn_touch(e);
        if (part == 0) {
            if (gry_frame(e, 7.0f))
                gry_colli_place(e->colli, &e->pos, e->angle_y);
            if (gry_frame(e, 1.0f))
                gry_play(e, SE_CROUCH);
            if (e->motion_index == M_CROUCH)
                gry_end_action(e);
        } else if (part == 2) {
            if (gry_frame(e, 5.0f))
                gry_colli_off(e->colli);
            if (gry_motion_done(e))
                gry_end_action(e);
        }
    }
}

static void gry_horn_in(Gry *e, long step) {        // 0x1A
    if (step == 0) {
        TObjMotion_advance_motion(e);
        if (gry_frame(e, 19.0f))
            gry_play(e, SE_HORN_IN);
        if (e->motion_index == M_HORN)
            gry_end_action(e);
    } else if (step == 4)
        gry_play_motion(e, M_HORN_IN, 0);
}

// éclair d'une corne vers un joueur du bon côté, sinon au hasard (GC 8005DA34)
static void gry_horn_bolt(Gry *e, long side, long player) {
    GryLightning *h = e->horns[side];
    Vec3f from, mid, to;
    float r = gry_roll(e) * 100.0f + 100.0f;
    long ang = (long)(gry_roll(e) * 45056.0f) + e->angle_y, found = 0;
    if (h == 0)
        return;
    from = h->start;
    GryPlayer *p = gry_player(player);
    if (p) {
        float x = p->pos.x - e->pos.x, z = p->pos.z - e->pos.z;
        if (x * x + z * z >= 10000.0f) {
            long d = angle_diff_s16(gry_angle(p->pos.x - from.x, p->pos.z - from.z), e->angle_y) & 0xFFFF;
            found = side ? d >= 0x5000 : d <= 0xB000;
            to = p->pos;
        }
    }
    if (!found) {
        if (side == 0)
            ang += 0x5000;
        to.x = r * njSin(ang) + e->pos.x;
        to.y = e->pos.y;
        to.z = r * njCos(ang) + e->pos.z;
        if (gry_floor(&to) == 0) {                  // hors de l'arène : plus près
            to.x = 100.0f * njSin(ang) + e->pos.x;
            to.z = 100.0f * njCos(ang) + e->pos.z;
        }
    }
    gry_mid(&from, &to, 0.5f, &mid);
    mid.y = from.y + 250.0f;
    gry_wing_create(e, &from, &mid, &to, 0x14, 0x11);
}

static void gry_halo_bolt(Gry *e) {                 // éclair entre deux points d'un cercle de 70
    GryPoint c[3];
    long a[3];
    a[0] = (long)(gry_rand() * 65536.0f);
    a[2] = (long)(gry_rand() * 65536.0f);
    a[1] = (a[0] + a[2]) / 2;
    if (gry_rand() > 0.5f)
        a[1] += 0x8000;
    for (long i = 0; i < 3; i++) {
        c[i].p.x = njSin(a[i]) * 70.0f + e->pos.x;
        c[i].p.y = i == 1 ? 10.0f : 0.0f;
        c[i].p.z = njCos(a[i]) * 70.0f + e->pos.z;
        c[i].w = 0.0f;
    }
    gry_bolt(c, 3, 0.0f, 1.0f, 8.0f);
}

static void gry_horn_storm(Gry *e, long step) {     // 0x1B : éclairs des cornes
    switch (step) {
    case 4: {
        Vec3f p[2];
        long i;
        gry_play_motion(e, M_HORN, 0);
        gry_colli_place(e->colli, &e->pos, e->angle_y);
        e->count = 0;
        njPushMatrixEx();
        njUnitMatrix(0);
        njTranslateEx(&e->pos);
        njRotateY(0, e->angle_y);
        for (i = 0; i < 2; i++)
            njCalcPoint(0, &gry_horn_at[i], &p[i]);
        njPopMatrixEx();
        for (i = 0; i < 2; i++)
            e->horns[i] = gry_horn_create(e, &p[i], e->angle_y);
        PSOV2Encryption_init(&e->rng, e->action->p[0].i);
        break;
    }
    case 0: {
        long lv = gry_level();
        TObjMotion_advance_motion(e);
        gry_horn_touch(e);
        if (lv > 1) {
            gry_halo_bolt(e);
            gry_lightning_hit(e, &e->pos, 60.0f);
        }
        if (lv > 3 && e->count % 20 == 0)
            gry_horn_bolt(e, e->count / 20 & 1, (long)(gry_roll(e) * 4.0f));
        gry_hold(e, SE_HORN);
        e->count++;
        break;
    }
    case 5:
        gry_drop((void **)&e->horns[0]);
        gry_drop((void **)&e->horns[1]);
        gry_colli_off(e->colli);
        break;
    }
}

static void gry_horn_out(Gry *e, long step) {       // 0x1C
    if (step == 0) {
        TObjMotion_advance_motion(e);
        if (gry_frame(e, 6.0f))
            gry_play(e, SE_HORN_OUT);
        if (gry_motion_done(e))
            gry_end_action(e);
    } else if (step == 4)
        gry_play_motion(e, M_HORN_OUT, 0);
}

static void gry_climb(Gry *e, long step) {          // 0x1D : disparaît vers le haut
    switch (step) {
    case 4:
        gry_play_motion(e, M_CLAW_IN, 1);
        e->boss_flags |= GF_BUSY;
        e->step = 0;
        e->timer = 0;
        break;
    case 0:
        TObjMotion_advance_motion(e);
        gry_forward(e, 0.28f);
        if (e->step == 0) {
            e->pos.y = e->motion_frame * e->motion_frame * 2.4f + 180.0f;
            if (gry_frame(e, 5.0f))
                e->step = 1;
        } else {
            e->pos.y += 40.0f;
            if (++e->timer >= 40)
                gry_end_action(e);
        }
        break;
    case 5:
        e->boss_flags &= ~GF_BUSY;
        gry_altitude(e, 3);
        e->angle_x = 0x4000;
        break;
    }
}

// point visé par un éclair de la chute : près d'un joueur une fois sur deux, sinon au hasard dans l'arène
static void gry_dive_target(Gry *e, Vec3f *out) {
    long ang = (long)(gry_roll(e) * 65536.0f), i;
    float r = gry_roll(e);
    if (gry_roll(e) > 0.5f) {
        GryPlayer *p = gry_player((long)(gry_roll(e) * 4.0f));
        if (p && entity_is_alive(p))
            for (i = 0; i < 8; i++, ang += 0x2000) {
                out->x = r * 50.0f * njSin(ang) + p->pos.x;
                out->y = p->pos.y + 50.0f;
                out->z = r * 50.0f * njCos(ang) + p->pos.z;
                if (gry_floor(out))
                    return;
            }
    }
    for (r *= 360.0f; r > 0.0f; r -= 4.0f) {
        out->x = r * njSin(ang);
        out->y = 60.0f;
        out->z = r * njCos(ang);
        if (gry_floor(out))
            return;
    }
    out->x = 0.0f;
    out->z = 0.0f;
}

static void gry_dive(Gry *e, long step) {           // 0x1E : chute en vrille depuis 8000, éclairs au sol
    switch (step) {
    case 4:
        gry_play_motion(e, M_CLAW, 3);
        e->boss_flags |= GF_BUSY;
        gry_play(e, SE_DIVE);
        PSOV2Encryption_init(&e->rng, e->action->p[0].i);
        e->angle_x = 0x4000;
        e->count = 0;
        e->timer = e->action->frames - 75;
        e->fall = 7935.0f / ((float)e->action->frames - 32.5f);
        e->step = 0;
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->step == 0) {
            if (e->pos.x * e->pos.x + e->pos.z * e->pos.z > 102400.0f)
                gry_turn_to(e, 0x100, gry_angle(-e->pos.x, -e->pos.z));
            else
                gry_turn_to_target(e, 0x100);
            gry_accel(e, 3.0f, gry_target_angle(e));
            e->pos.y -= e->fall;
            e->angle_z += 0x3311;
            if (e->count >= e->timer) {
                e->motion_index = M_CLAW_LAND;
                e->motion_ctrl = (e->motion_ctrl & ~4) | 1;     // sans fondu
                e->step = 1;
            }
            Vec3f to, from;
            gry_dive_target(e, &to);
            long a = gry_angle(to.x - e->pos.x, to.z - e->pos.z);
            from.x = njSin(a) * 50.0f + e->pos.x;
            from.y = e->pos.y + 50.0f;
            from.z = njCos(a) * 50.0f + e->pos.z;
            if (e->count % 5 == 0) {
                Vec3f mid = to;
                mid.y = from.y;
                gry_wing_create(e, &from, &mid, &to, 0x28, 0x11);
            }
            if (e->count == 20)
                gry_play(e, SE_DIVE_BOLT);
            e->count++;
        } else if (e->step == 1) {                  // se redresse
            float f = e->motion_frame, g = 7.0f - f;
            gry_forward(e, 1.0f);
            e->pos.y -= e->fall;
            e->angle_x = 0x4000 + (long)(f / 7.0f * 49152.0f);
            e->angle_z = (long)(g * 933.7857f * g);
            if (gry_frame(e, 7.0f)) {
                e->angle_x = 0;
                e->angle_z = 0;
                e->step = 2;
            }
        } else if (e->step == 2) {
            gry_forward(e, 1.0f);
            e->pos.y -= e->fall;
            if (gry_frame(e, 17.0f)) {
                gry_touch_down(e);
                e->step = 3;
            }
        }
        if (e->pos.y < 65.0f)
            e->pos.y = 65.0f;
        break;
    case 5:
        e->motion_ctrl &= ~1;
        gry_altitude(e, 0);
        e->angle_x = 0;
        e->angle_z = 0;
        e->boss_flags &= ~GF_BUSY;
        break;
    case 8:
        if (e->step < 2)
            gry_aim(e);
        break;
    }
}

static void gry_roar(Gry *e, long step) {           // 0x1F : onde de choc
    if (step == 0) {
        TObjMotion_advance_motion(e);
        if (gry_frame(e, 22.0f)) {
            Vec3f p;
            gry_mid(&e->points[1], &e->points[2], 0.5f, &p);
            gry_snarl_create(e, &p);
            camera_quake(1);
            gry_play(e, SE_ROAR);
        }
        if (gry_motion_done(e))
            gry_end_action(e);
    } else if (step == 4)
        gry_play_motion(e, M_ROAR, 0);
}

static void gry_flinch(Gry *e, long step) {         // 0x20 : après la chute
    if (step == 0) {
        TObjMotion_advance_motion(e);
        if (gry_frame(e, 12.0f))
            gry_play(e, SE_FLINCH);
        if (gry_motion_done(e))
            gry_end_action(e);
    } else if (step == 4) {
        gry_play_motion(e, M_FLINCH, 0);
        e->boss_flags &= ~GF_BUSY;
    } else if (step == 5)
        gry_altitude(e, 0);
}

static void gry_between(Gry *e, long step) {        // 0x21 : entre deux actions
    if (step == 0) {
        TObjMotion_advance_motion(e);
        if (e->altitude == 1)
            gry_flap_flying(e);
        else if (e->altitude == 2)
            gry_forward(e, 3.0f);
    } else if (step == 4) {
        if (e->altitude == 1)
            e->motion_index = M_FLY;
        else if (e->altitude == 0)
            e->motion_index = M_STAND;
        else if (e->altitude == 2)
            e->motion_index = M_SWOOP;
    }
}

static void gry_run_phase(Gry *e, long phase, long step) {
    switch (phase) {
    case 1: gry_stand(e, step); break;
    case 2: gry_walk(e, step); break;
    case 4: gry_intro(e, step); break;
    case 5: gry_dying(e, step); break;
    case 6: gry_take_off(e, step); break;
    case 7: gry_shoot(e, step); break;
    case 8: gry_fly_turn(e, step); break;
    case 9: gry_fly_circle(e, step); break;
    case 0xA: gry_fly_to(e, step); break;
    case 0xB: gry_land(e, step); break;
    case 0xC: gry_swoop_in(e, step, 0); break;
    case 0xD: gry_low_flight(e, step); break;
    case 0xE: gry_low_circle(e, step); break;
    case 0xF: gry_swoop_land(e, step, 0); break;
    case 0x10: gry_swoop_out(e, step, 0); break;
    case 0x11: gry_swoop_in(e, step, 1); break;
    case 0x12: gry_swoop_land(e, step, 1); break;
    case 0x13: gry_swoop_out(e, step, 1); break;
    case 0x14: gry_run_in(e, step); break;
    case 0x15: gry_run(e, step); break;
    case 0x16: gry_run_out(e, step); break;
    case 0x17: case 0x18: case 0x19: gry_crouch(e, step, phase - 0x17); break;
    case 0x1A: gry_horn_in(e, step); break;
    case 0x1B: gry_horn_storm(e, step); break;
    case 0x1C: gry_horn_out(e, step); break;
    case 0x1D: gry_climb(e, step); break;
    case 0x1E: gry_dive(e, step); break;
    case 0x1F: gry_roar(e, step); break;
    case 0x20: gry_flinch(e, step); break;
    case 0x21: gry_between(e, step); break;
    case 0x22:                                      // fin
        if (step == 4) {
            e->boss_flags |= GF_NO_SPHERES;
            e->o.flags |= 1;
        }
        break;
    }
}

// ---- création ----------------------------------------------------------------------------------
void *ext168_gryphon_create(void *rec) {
    long i;
    if (gry_model == 0)
        return 0;
    Gry *e = (Gry *)THeap_heap_alloc(obj_heap, sizeof(Gry));
    if (e == 0)
        return 0;
    TObjEneDD_ST_ctor(e, tl_04);
    e->o.vt = gry_vt;
    TObject_ctor(&e->child_root, 0);
    TMaterialFadeAlpha_ctor(&e->camera_fade);
    PSOV2Encryption_ctor(&e->rng);
    e->o.name = gry_class_name;
    e->o.size = sizeof(Gry);
    if (gry_boss == 0) {
        gry_boss = e;
        chief_slot = -1;
        ext365_boss_net = gry_net_receive;
    }
    TObjEnemy_call_init_from_enemy_entry(e, rec);
    char *c;
    for (c = (char *)&e->velocity; c < (char *)&e->child_root; c++)
        *c = 0;                                     // dont boss_flags
    for (c = (char *)&e->step; c < (char *)(e + 1); c++)
        *c = 0;
    if (e->set_index >= 0 && e->set_index <= 0xB4F && (map_enemy_states[e->set_index].flags & 0x12008) == 0x12008)
        e->boss_flags |= GF_DEFEATED;
    enemy_reset_map_state_entry(e);
    TObjEnemy_init_position(e);
    e->model = gry_model->entry[0].object;
    e->texlist = gry_model->entry[0].texlist;
    GrySphere s[10];
    for (i = 0; i < 10; i++) {                      // corps, pieds et croupe : 10 ; ailes : 15
        s[i].local.x = 0.0f;
        s[i].local.y = 0.0f;
        s[i].local.z = 0.0f;
        s[i].r0 = i < 6 ? 10.0f : 15.0f;
        s[i].r1 = 0.0f;
        s[i].shape = 0;
        s[i].flags = 0x10003;                       // GC 0x8003, bits >= 0x100 décalés d'un rang
        s[i].world = s[i].local;
        s[i].r2 = 0.0f;
    }
    TObjEnemy_setup_collision_spheres(e, s, 10);
    e->motion_ctrl = 0;
    e->motion_table = gry_motions;
    e->motion_list = gry_motion_list;
    e->motion_index = M_STAND;
    TObjMotion_set_motion(e, e->motion_index);
    TObjEnemy_init_battle_params(e, gry_bp.stats, gry_bp.attack[AT_BASE], gry_bp.resist);
    entity_set_attribute_abeast(e);
    e->variant_params = &gry_variant;
    TObjEnemy_set_drop_rt_index(e, 0x4D);           // indice GC (phase 202 : tables Ep2 ; avant : 44, Dragon)
    e->wall_margin = 20.0f;
    e->target_pos.x = 0.0f;
    e->target_pos.y = 0.0f;
    e->target_pos.z = 0.0f;
    TObjEneDD_ST_init_retarget_interval(e, 10);
    TObjEneDD_ST_init_los_check_interval(e, 10);
    for (i = 0; i < 2; i++) {
        e->actions[i].phase = 0x21;
        e->actions[i].frames = -1;
    }
    e->action = &e->actions[0];
    e->altitude = 0;
    for (i = 0; i < 15; i++)
        e->points[i] = e->pos;
    for (i = 0; i < 10; i++)
        e->sphere_points[i] = e->pos;
    e->se_pos = e->pos;
    *(float *)(e->stats + 0x10) = 10.0f;
    e->hit_list = syMalloc_wrap(0x10);
    if (e->hit_list)
        IntList_ctor(e->hit_list, 4);
    e->colli = gry_colli_create(&e->child_root);
    camera_fade_init(&e->camera_fade);
    e->script = 0;
    e->net_target = 0xFFFF;
    e->phase = 4;
    if (e->boss_flags & GF_DEFEATED)
        gry_hud_lock(0);
    else
        gry_run_phase(e, 4, 4);
    return e;
}

static void *gry_dtor(Gry *e, short del) {
    if (e) {
        e->o.vt = gry_vt;
        gry_drop_all(e->wing_ptcl, 16);
        gry_drop_all(e->mouth_ptcl, 3);
        if (e->hit_list) {
            IntList_dtor(e->hit_list, 1);
            e->hit_list = 0;
        }
        entity_free_collision_spheres(e);
        if (gry_boss == e) {
            gry_boss = 0;
            ext365_boss_net = 0;
        }
        TMaterialFadeAlpha_dtor(&e->camera_fade, -1);
        TObject_dtor(&e->child_root, -1);           // détruit aussi la collision avant et les attaques en vol
        TObjEneDD_ST_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

// ---- tâche -------------------------------------------------------------------------------------
static void gry_update_spheres(Gry *e) {
    GrySphere *s = e->spheres;
    long i;
    if (e->boss_flags & GF_NO_SPHERES) {
        for (i = 0; i < 10; i++)
            s[i].flags &= ~1;
        return;
    }
    GryPower *p = gry_power();
    entity_spheres_place_from_offsets(e, e->sphere_points);
    for (i = 0; i < 10; i++) {
        s[i].flags |= 1;
        if (s[i].local.y + s[i].world.y < 30.0f)
            collision_sphere_set_low_mask(&s[i]);
        else
            collision_sphere_set_high_mask(&s[i]);
        if (i < 4) {
            if (e->altitude == 2)                   // rase-mottes : tout le corps à portée, GC 0x300
                s[i].flags |= 0x600;
            else
                s[i].flags &= ~0x600;
        }
        s[i].r2 = (float)(i == 0 ? p->size_body : i < 5 ? p->size_feet : i == 5 ? p->size_rump : p->size_wings);
    }
    s[0].r0 = 10.0f;
    if (e->altitude == 2) {
        for (i = 0; i < 4; i++)
            collision_sphere_set_low_mask(&s[i]);
        for (i = 6; i < 10; i++)
            s[i].flags &= ~1;
        s[0].r0 = 110.0f;
    }
}

static void gry_run_task(Gry *e) {
    if (is_edit_mode()) {
        gry_vt_call(e, 110);
        return;
    }
    if (e->boss_flags & GF_DEFEATED) {
        entity_send_set_entry_cleared(e);
        e->o.flags |= 1;
        return;
    }
    long chain = boss_any_player_in_photon_chain();
    gry_vt_call(e, 50);
    gry_vt_call(e, 51);
    if (!chain) {
        if (e->boss_flags & GF_DEAD)
            e->entity_flags |= 0x800;
        else
            e->entity_flags &= ~0x800;
        if (((FnL168)e->o.vt[2 + 41])(e))
            TObjEnemy_clear_damage_state(e);
        long mine = e->phase != 4 && leads();       // celui qui arrive ne mène pas pendant sa démo d'entrée
        if (mine && ++net_beat >= NET_BEAT)
            gry_send(e, 0, GC_TARGET);
        if (mine && !(e->boss_flags & (GF_BUSY | GF_DYING)) && e->current_hp < 1) {
            static const unsigned char death[4] = { DEATH_SCRIPT, 0x1A, 0x1C, 0x1B };
            e->boss_flags |= GF_DYING;
            gry_start_script(e, death[e->altitude]);
        } else
            gry_run_phase(e, e->phase, 9);
        if ((e->boss_flags & GF_ACTION) && e->action >= &e->actions[1] && leads())
            gry_next_action(e);
        gry_run_phase(e, e->phase, 8);
        gry_run_phase(e, e->phase, 0);
    }
    TObjEnemy_save_prev_phase(e);
    gry_move(e);
    gry_countdown(e);
    gry_update_spheres(e);
    e->center = e->points[PT_BODY];
    e->effect_pos = e->center;
    LockOn_offer_object_as_target_wrap(e);
    radar_add_marker_scaled(&e->pos, -0x5DB4, 1, 1, 2.0f);
    if (!chain)
        TObject_run_tasks(&e->child_root);
    vec3_scale_distance_from_camera(&e->pos, &e->se_pos, 0.4f);
    camera_fade_update(&e->camera_fade);
    if (e->altitude != 0) {                         // les piliers sous le corps tombent
        AttackDesc168 d;
        gry_desc(&d, 0, 0.0f, 80.0f, 0.0f);
        d.flags = 0;
        gry_push_pillars(&e->points[PT_BODY], &d);
    }
    if (e->phase != 4 && !(e->boss_flags & GF_DEAD)) {
        Vec3f at, eye;
        ext168_gryphon_get_camera_points(&at, &eye);
        camera_set_player_relative_view(&at, &eye);
    }
}

// ---- rendu -------------------------------------------------------------------------------------
static void gry_node_callback(void) {               // appelée avant chaque nœud dessiné
    static Vec3f zero = { 0.0f, 0.0f, 0.0f };
    if (gry_node == gry_nodes[gry_next]) {
        enemy_camera_calc_point(&zero, gry_out++);
        gry_next++;
    }
    gry_node++;
}

static void gry_place_model(Gry *e, float y, long flat) {
    Vec3f p = e->pos;
    p.y = y;
    njPushMatrixEx();
    njTranslateEx(&p);
    if (flat)                                       // ombre : aplatie dans le repère du monde
        njScale(0, 1.0f, 0.0005f, 1.0f);
    njRotateY(0, e->angle_y);
    njRotateX(0, e->angle_x);
    njRotateZ(0, e->angle_z);
    njScale(0, 2.0f, 2.0f, 2.0f);
}

static void gry_draw_shadow(Gry *e) {
    Vec3f p = e->pos;
    GryFloor *f = gry_floor(&p);
    if (f == 0)
        return;
    NjObject *m = e->model;
    unsigned long saved = _nj_control_3d_flag_;
    gry_place_model(e, f->poly->point.y + 2.0f, 1);
    e->model = gry_model->entry[1].object;
    _nj_control_3d_flag_ |= 0x10;
    njSetConstantMaterial(gry_shadow_color);
    entity_draw_simple_motion(e);
    _nj_control_3d_flag_ = saved;
    e->model = m;
    njPopMatrixEx();
}

// un pied entre la caméra et le joueur ?
static long gry_hides_player(Gry *e) {
    if (camera_ctrl == 0 || camera_ctrl->player == 0 || e->phase == 4 || e->altitude != 0 ||
        (e->boss_flags & GF_DEAD))
        return 0;
    Vec3f eye = camera_ctrl->eye, v, w;
    v.x = camera_ctrl->player->pos.x - eye.x;
    v.y = 0.0f;
    v.z = camera_ctrl->player->pos.z - eye.z;
    float far = vec3_normalize_xz(&v);
    for (long i = 0; i < 4; i++) {
        Vec3f *p = &e->points[gry_feet[i]];
        w.x = p->x - eye.x;
        w.y = 0.0f;
        w.z = p->z - eye.z;
        float d = vec3_normalize_xz(&w);
        if (d + 12.0f < far && d * njInvertSqrt(d * d + 144.0f) <= w.x * v.x + w.z * v.z)
            return 1;
    }
    return 0;
}

static void gry_render(Gry *e) {
    if (is_edit_mode()) {
        gry_vt_call(e, 111);
        return;
    }
    unsigned long saved;
    if (e->boss_flags & GF_DEFEATED)
        return;
    if (e->altitude == 0)
        e->pos.y = gry_ground_y[0];
    if (e->altitude != 3 && e->phase != 4 && e->phase != 5)
        gry_draw_shadow(e);
    njSetTexture(e->texlist);
    saved = _nj_control_3d_flag_;
    nj_control_3d_clear_0x400();
    if (gry_hides_player(e))
        camera_fade_start(&e->camera_fade);
    else
        camera_fade_stop(&e->camera_fade);
    if (camera_fade_is_active(&e->camera_fade))
        ((Fn168)e->camera_fade.vt[2 + 6])(&e->camera_fade);
    gry_place_model(e, e->pos.y, 0);
    njCnkSetSimpleLightIntensity(light_params_8C428D80.diffuse * 0.5f, light_params_8C428D80.ambient * 0.5f);
    gry_node = 0;
    gry_next = 0;
    gry_out = e->points;
    set_object_node_callback(gry_node_callback);
    enemy_draw_select_render_state();
    entity_draw_simple_motion(e);
    FUN_8c39ec04();
    set_object_node_callback(0);
    set_area_cnk_light_intensity(light_cnk_simple);
    njPopMatrixEx();
    njSetConstantAttr(0xFF00, 0);
    for (long i = 0; i < 10; i++)
        e->sphere_points[i] = e->points[gry_sphere_points[i]];
    _nj_control_3d_flag_ = saved | 0x400;
    TObject_render_nodes(&e->child_root);
    _nj_control_3d_flag_ = saved;
}

static void gry_render_edit_mode(Gry *e) {          // éditeur de placement : le modèle à l'arrêt
    njSetTexture(e->texlist);
    gry_place_model(e, e->pos.y, 0);
    nj_control_3d_clear_0x400();
    entity_draw_simple_motion(e);
    njPopMatrixEx();
}

}
