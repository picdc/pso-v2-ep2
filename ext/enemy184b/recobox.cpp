// Phase 184, lot B (scratch/p184/b/doc.md) : Recobox, ses Recons et leurs bombes (type GC 0xDF) de PSO Ep1&2
// GameCube sur le DC.
//
// Réécriture DC de TObjEneRecobox (GC 8031DB4C..8031F6AC), de TObjEneRecon (8031AFF0..8031DB4C) et de
// TObjEneReconBomb (8031A974..8031AF98), d'après le comportement lu dans PsoV3.dol. Aucun code GC recopié : les
// phases sont écrites avec les fonctions DC de TObjEneDD_ST et les formes du nid de Mothmants et du Mothmant
// (decomp/tests/mwshc/units/TObjEneBm3FlyNest.cpp, TObjEneBm3Fly.cpp), dont les deux classes GC descendent.
//
// Objets : TObjEneDD_ST (0x3DC) + champs propres (include/recobox.h) : boîte 0x484, Recon 0x460, bombe 0x64.
// Vtables : copies de celle de TObjEneDD_ST (8C26DB1C, 2 + 110 mots) et de TObject, faites au chargement.
// Phases de la boîte : 0 cachée, 1 apparition, 2 fermée, 3 ouverture, 4 ouverte (un Recon toutes les 30 images),
//   5 fermeture, 6 morte (attend la fin de ses Recons).
// Phases du Recon : 0 sortie, 1 guet, 2 lance, 3 bombe, 4 vol autour de la cible, 5 rentrée, 6 recul, 7 chute, 8 fin.
// Fiche : num_children (+6 de l'entrée) - 1 = Recons sur la vie de la boîte, au plus 30 ; 0 ou 1 enfant : boîte
//   inerte, qui ne s'ouvre jamais. param1 : hauteur de vol, absolue : 45 + param1. param2 : rayon du vol,
//   50 + param2 (au moins -30). param4 : Recons en même temps, partie entière, 0 à 6 (0 : boîte inerte).
//   param6 : <= 0 au sol, 1 au plafond, >= 2 au mur. param3, param5 et param7 : sans effet, comme sur GC.
// Identifiants : boîte + 1, + 2... Un Recon rentré rend le sien ; un Recon abattu le garde.
// @flags -O4
// @bml184b gsl_jungle07.gsl bm_ene_recobox.bml zone184b_reco.bml
// @se184b 0x0003A80F 0x0003A808 0x0003A809 0x0003A80A 0x0003A80B 0x0003A80C 0x0003A80D 0x0003AD07 0x0003B206 0x0003E425
#include "include/enemy184b.h"
#include "include/recobox.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04;                                       // 8C45C994
extern void *tl_05;                                       // 8C45C998
extern long num_players;                                  // 8C478374
extern RecObj *entity_list[];                             // 8C477D40
extern unsigned long *particle_entries;                   // 8C47FC00 (0x98 octets par entrée)
extern unsigned long _nj_control_3d_flag_;                // 8C58C910
extern unsigned long saved_nj_control_3d_flag;            // 8C480060
extern void *TObjEneDD_ST_vtable[];                       // 8C26DB1C (2 + 110 mots)
extern void *TObject_vtable[];                            // 8C26CAA4 (2 + 5 mots)
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C994 tl_04
// @sym 8C45C998 tl_05
// @sym 8C478374 num_players
// @sym 8C477D40 entity_list
// @sym 8C47FC00 particle_entries
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C480060 saved_nj_control_3d_flag
// @sym 8C26DB1C TObjEneDD_ST_vtable
// @sym 8C26CAA4 TObject_vtable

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
void *TObjEneDD_ST_ctor(void *o, void *parent);                       // 8C05C01C
// @sym 8C05C01C TObjEneDD_ST_ctor
void *TObjEneDD_ST_dtor(void *o, short del);                          // 8C05C0E0
// @sym 8C05C0E0 TObjEneDD_ST_dtor
void *TMaterialFadeAdditive_ctor(RecFade *f);                        // 8C114B30
// @sym 8C114B30 TMaterialFadeAdditive_ctor
void *TMaterialFadeAdditive_dtor(RecFade *f, short del);             // 8C114B58
// @sym 8C114B58 TMaterialFadeAdditive_dtor
void *TMaterialFadeAlpha_ctor(RecFade *f);                           // 8C1783F4
// @sym 8C1783F4 TMaterialFadeAlpha_ctor
void *TMaterialFadeAlpha_dtor(RecFade *f, short del);                // 8C178424
// @sym 8C178424 TMaterialFadeAlpha_dtor
void camera_fade_update(RecFade *f);                                 // 8C178490
// @sym 8C178490 camera_fade_update
long camera_fade_check(RecFade *f, Vec3f *p);                        // 8C1784E0
// @sym 8C1784E0 camera_fade_check
void enemy_fade_start_appear(RecFade *f);                            // 8C114B94
// @sym 8C114B94 enemy_fade_start_appear
void enemy_tint_proxy_init(void);                                     // 8C0C798C
// @sym 8C0C798C enemy_tint_proxy_init
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);// 8C03D954
// @sym 8C03D954 TBinModel_load_bml
void TBinModel_release(void *m, long a);                              // 8C03DF84
// @sym 8C03DF84 TBinModel_release
void *TParticleCtrl_ctor4(void *c, Vec3f *p, const long *ang, const void *entry, long mode, long delay, long limit, long own, unsigned short flags);// 8C0A74D4
// @sym 8C0A74D4 TParticleCtrl_ctor4
void TParticleCtrl_suppress_emission(void *c);                        // 8C0A75E0
// @sym 8C0A75E0 TParticleCtrl_suppress_emission
void TParticleCtrl_set_position(void *c, Vec3f *p);                   // 8C0A796C
// @sym 8C0A796C TParticleCtrl_set_position
void TObjEnemy_call_init_from_enemy_entry(void *e, void *rec);        // 8C05A388
// @sym 8C05A388 TObjEnemy_call_init_from_enemy_entry
void TObjEnemy_init_position(void *e);                                // 8C059FD0
// @sym 8C059FD0 TObjEnemy_init_position
void TObjEnemy_setup_collision_spheres(void *e, RecSphere *s, long n);// 8C05B2BC
// @sym 8C05B2BC TObjEnemy_setup_collision_spheres
void TObjEnemy_init_battle_params(void *e, void *s, void *a, void *r);// 8C05BCAC
// @sym 8C05BCAC TObjEnemy_init_battle_params
void TObjEnemy_set_drop_rt_index(void *e, long i);                    // 8C05BC88
// @sym 8C05BC88 TObjEnemy_set_drop_rt_index
void TObjEnemy_set_phase(void *e, long phase);                        // 8C05A200
// @sym 8C05A200 TObjEnemy_set_phase
void TObjEnemy_clear_damage_state(void *e);                           // 8C05A480
// @sym 8C05A480 TObjEnemy_clear_damage_state
void entity_free_collision_spheres(void *e);                          // 8C052480
// @sym 8C052480 entity_free_collision_spheres
void entity_update_collision_spheres_matrix(void *e);                 // 8C05B448
// @sym 8C05B448 entity_update_collision_spheres_matrix
void TObjEneDD_ST_init_retarget_interval(void *e, long n);            // 8C05C2A0
// @sym 8C05C2A0 TObjEneDD_ST_init_retarget_interval
void TObjEneDD_ST_init_los_check_interval(void *e, long n);           // 8C05C518
// @sym 8C05C518 TObjEneDD_ST_init_los_check_interval
long TObjEneDD_ST_check_target_visible_or_any(void *e);               // 8C05C638
// @sym 8C05C638 TObjEneDD_ST_check_target_visible_or_any
void TObjEneDD_ST_target_point_from_target(void *e);                  // 8C05C4E0
// @sym 8C05C4E0 TObjEneDD_ST_target_point_from_target
void TObjEneDD_ST_update_target_direction(void *e);                   // 8C05C130
// @sym 8C05C130 TObjEneDD_ST_update_target_direction
void TObjEneDD_ST_set_target_id(void *e, unsigned short id);          // 8C05C1F4
// @sym 8C05C1F4 TObjEneDD_ST_set_target_id
void TObjEneDD_ST_clear_target(void *e);                              // 8C05C284
// @sym 8C05C284 TObjEneDD_ST_clear_target
long entity_is_alive(void *e);                                        // 8C05B638
// @sym 8C05B638 entity_is_alive
RecObj *get_entity_by_id(unsigned short id);                         // 8C0540E0
// @sym 8C0540E0 get_entity_by_id
void enemy_set_ai_state(void *e, long s);                             // 8C05A254
// @sym 8C05A254 enemy_set_ai_state
void enemy_enable_obstacle_probe(void *e);                            // 8C05B2A4
// @sym 8C05B2A4 enemy_enable_obstacle_probe
void LockOn_offer_object_as_target_wrap(void *e);                     // 8C05A464
// @sym 8C05A464 LockOn_offer_object_as_target_wrap
void TObjMotion_set_motion(void *e, short m);                         // 8C01C838
// @sym 8C01C838 TObjMotion_set_motion
void TObjMotion_advance_motion(void *e);                              // 8C01C5F0
// @sym 8C01C5F0 TObjMotion_advance_motion
long TObjMotion_frame_reached(void *e, float frame);                  // 8C01CF68
// @sym 8C01CF68 TObjMotion_frame_reached
void *csnVector(Vec3f *a, Vec3f *b, long mask);                       // 8C011214
// @sym 8C011214 csnVector
RecFloor *csnVectorUnder(Vec3f *p, void *cells, long mask);          // 8C011308
// @sym 8C011308 csnVectorUnder
long is_edit_mode(void);                                              // 8C03D67C
// @sym 8C03D67C is_edit_mode
long is_online_game(void);                                            // 8C05BE44
// @sym 8C05BE44 is_online_game
long snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);         // 8C05FF54
// @sym 8C05FF54 snd_play_se_at_pos
long snd_play_se_for_owner(long id, void *owner, Vec3f *pos, long a, long b);// 8C0600D8
// @sym 8C0600D8 snd_play_se_for_owner
float entity_rand_float(void *e);                                     // 8C04ADF8
// @sym 8C04ADF8 entity_rand_float
float atan2f(float y, float x);                                       // 8C130718
// @sym 8C130718 atan2f
float fabsf(float x);                                                 // 8C12CAF8
// @sym 8C12CAF8 fabsf
long angle_approach(long a, long target, long step);                  // 8C0C52F4
// @sym 8C0C52F4 angle_approach
long angle_diff_abs(long a, long b);                                  // 8C0C5658
// @sym 8C0C5658 angle_diff_abs
float vec3_dist_sq_xz(Vec3f *a, Vec3f *b);                            // 8C0C57C4
// @sym 8C0C57C4 vec3_dist_sq_xz
float njSin(long a);                                                  // 8C38BA4C
// @sym 8C38BA4C njSin
float njCos(long a);                                                  // 8C399094
// @sym 8C399094 njCos
void TObjEneDD_draw_ground_shadow(void *e, Vec3f *size);              // 8C05BDF8
// @sym 8C05BDF8 TObjEneDD_draw_ground_shadow
void draw_ground_shadow_at(Vec3f *p, Vec3f *normal, long angle, Vec3f *size);// 8C05BD50
// @sym 8C05BD50 draw_ground_shadow_at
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
void njPushMatrixEx(void);                                            // 8C397DA8
// @sym 8C397DA8 njPushMatrixEx
void njPopMatrixEx(void);                                             // 8C397C50
// @sym 8C397C50 njPopMatrixEx
void njTranslateEx(Vec3f *v);                                         // 8C38F980
// @sym 8C38F980 njTranslateEx
void njRotateY(void *m, long a);                                      // 8C38AED0
// @sym 8C38AED0 njRotateY
void njSetTexture(void *texlist);                                     // 8C38F718
// @sym 8C38F718 njSetTexture
void njCnkSimpleDrawObject(NjObject *o);                              // 8C3B7656
// @sym 8C3B7656 njCnkSimpleDrawObject
void TObjEnemy_init_as_child(void *e, void *parent);                  // 8C05A410
// @sym 8C05A410 TObjEnemy_init_as_child
long TObjEnemy_send_state_update(void *e, long kind);                 // 8C012CFC
// @sym 8C012CFC TObjEnemy_send_state_update
void entity_set_attribute_machine(void *e);                           // 8C05B9E8
// @sym 8C05B9E8 entity_set_attribute_machine
void entity_set_collision_sphere_world_pos(void *e, Vec3f *p, long n);// 8C05B2DC
// @sym 8C05B2DC entity_set_collision_sphere_world_pos
long entity_find_floor(void *e, Vec3f *p, Vec3f *normal);             // 8C052350
// @sym 8C052350 entity_find_floor
long entity_is_action_object(void *e);                                // 8C0B65F0
// @sym 8C0B65F0 entity_is_action_object
void entity_send_set_entry_cleared(void *e);                          // 8C09EA34
// @sym 8C09EA34 entity_send_set_entry_cleared
void enemy_award_exp_and_request_drop(void *e);                       // 8C0129F4
// @sym 8C0129F4 enemy_award_exp_and_request_drop
float entity_rand_symmetric(void *e);                                 // 8C05BC1C
// @sym 8C05BC1C entity_rand_symmetric
long is_ultimate_difficulty(void);                                    // 8C05BF54
// @sym 8C05BF54 is_ultimate_difficulty
long players_sorted_by_distance(void *e, RecDist *out, float range);  // 8C05A644
// @sym 8C05A644 players_sorted_by_distance
long TObjEneDD_ST_find_nearest_target(void *e, float range);          // 8C05C334
// @sym 8C05C334 TObjEneDD_ST_find_nearest_target
long TObjEneDD_ST_find_nearest_player_target(void *e, float range);   // 8C05C3D8
// @sym 8C05C3D8 TObjEneDD_ST_find_nearest_player_target
void TObjEneDD_update_collisions(void *e);                            // 8C05B4C8
// @sym 8C05B4C8 TObjEneDD_update_collisions
void *enemy_move_slide_update_floor(void *e, float x, float z, float k);// 8C05B194
// @sym 8C05B194 enemy_move_slide_update_floor
void *enemy_move_slide_snap_floor(void *e, float x, float z, float k);// 8C05AF34
// @sym 8C05AF34 enemy_move_slide_snap_floor
void *enemy_turn_and_move_slide_update_floor(void *e, long turn, float k);// 8C05C9F8
// @sym 8C05C9F8 enemy_turn_and_move_slide_update_floor
long all_parents_unqueued_for_destruction(void *o);                   // 8C03347C
// @sym 8C03347C all_parents_unqueued_for_destruction
void camera_fade_init(RecFade *f);                                    // 8C178484
// @sym 8C178484 camera_fade_init
void *node_point_table_init(RecNodes *t, NjObject *o);                // 8C0C72F0
// @sym 8C0C72F0 node_point_table_init
void TBreakUpMdl_create(RecNodes *t, const RecBreak *p, NjTexList *tex, Vec3f *pos, long angle);// 8C108A0C
// @sym 8C108A0C TBreakUpMdl_create
void *TObjChip_ctor(void *o, void *parent, RecChip *p);               // 8C0880F0
// @sym 8C0880F0 TObjChip_ctor
void *TParticleCtrl_spawn_once_flags(Vec3f *p, long id, unsigned short flags);// 8C0A7B4C
// @sym 8C0A7B4C TParticleCtrl_spawn_once_flags
void *TParticleCtrl_spawn_counted(Vec3f *p, long id, long delay, long count);// 8C0A8024
// @sym 8C0A8024 TParticleCtrl_spawn_counted
float vec3_normalize_xz(Vec3f *v);                                    // 8C0420DC
// @sym 8C0420DC vec3_normalize_xz
float njInnerProduct(Vec3f *a, Vec3f *b);                             // 8C391530
// @sym 8C391530 njInnerProduct
void njTranslate(void *m, float x, float y, float z);                 // 8C38F8FC
// @sym 8C38F8FC njTranslate
void njRotateX(void *m, long a);                                      // 8C38AC68
// @sym 8C38AC68 njRotateX
RecFloor *csnVecterUnder(Vec3f *p, long mask);                       // 8C011290
// @sym 8C011290 csnVecterUnder

// ---- données propres ---------------------------------------------------------------------------
static const char box_class_name[] = "TObjEneRecobox";
static const char recon_class_name[] = "TObjEneRecon";
static const char bomb_class_name[] = "TObjEneReconBomb";
// ordre du BML GC (6 modèles, 10 motions) ; l'outil renomme les .gj convertis en .nj
static const char *const reco_model_names[6] = {
    "me7_all.nj", "me7_box_all.nj", "bomb_body.nj", "b_parts_b_parts01.nj", "b_parts_b_parts02.nj",
    "b_parts_b_parts03.nj" };
static const char *const reco_motion_names[10] = {
    "close_me7_box_all.njm", "close_only_me7_box_all.njm", "open_me7_box_all.njm", "open_only_me7_box_all.njm",
    "attack_me7_all.njm", "b_attack_me7_all.njm", "damage_me7_all.njm", "dethpose_me7_all.njm",
    "start_me7_all.njm", "wait_me7_all.njm" };
static const BmlDesc184b reco_bml = { "zone184b_reco.bml", reco_model_names, reco_motion_names, 6, 10 };
enum { MDL_RECON = 0, MDL_BOX = 1, MDL_BOMB = 2, MDL_PART = 3 };

// tables de motions GC 804ED638 (boîte) et 804ED310 (Recon) ; kind : moitié basse = mode (1 boucle, 2 suite,
// 3 arrêt), haute = motion suivante
enum { B_CLOSED = 0, B_OPENING = 1, B_OPEN = 2, B_CLOSING = 3 };
static RecMotionDef box_motions[4] = {
    { 0x00000001, 1, 0.1f, 0 }, { 0x00010003, 2, 0.6f, 0 }, { 0x00020001, 3, 0.1f, 0 }, { 0x00030003, 0, 0.6f, 0 },
};
enum { R_START = 0, R_FLY = 1, R_LANCE = 2, R_BOMB = 3, R_DAMAGE = 4, R_DEAD = 5 };
static RecMotionDef recon_motions[6] = {
    { 0x00000001, 8, 0.7f, 0 }, { 0x00010001, 9, 0.7f, 0 }, { 0x00020003, 4, 0.8f, 0 }, { 0x00030003, 5, 0.7f, 0 },
    { 0x00040003, 6, 0.6f, 0 }, { 0x00050001, 7, 0.7f, 0 },
};
// sphères GC 804ED55C (boîte, rayon 10) et 804ED2E4 (Recon, rayon 5) ; DC : bits >= 0x100 décalés d'un rang
static RecSphere box_sphere = { { 0.0f, 0.0f, 0.0f }, 10.0f, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f };
static RecSphere recon_sphere = { { 0.0f, 0.0f, 0.0f }, 5.0f, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f };
static RecVariant box_variant = { 225.0f, 0.0f, 0x600, { 0, 0, 0, 0 } };
static RecVariant recon_variant = { 225.0f, 0.925926f, 0x600, { 0, 0, 0, 0 } };
static const RecBreak recon_break = { 20, 0.05f, 1.2f, 0.9f, 0.12f, 0.55f, 0.5f };     // GC 80475DF8
// éclats de la boîte (GC 80476024, 80476070, 804760BC) : le modèle est MDL_PART + rang
struct RecChipKind { float spread_x, launch_y, spread_z; short spin_xz, spin_y; long count; float scale; };
static const RecChipKind box_chips[3] = {
    { 5.0f, 5.0f, 5.0f, 0x400, 0x100, 5, 0.6f }, { 4.0f, 4.5f, 4.0f, 0x200, 0x100, 6, 0.5f },
    { 4.0f, 4.5f, 4.0f, 0x200, 0x100, 6, 0.5f } };
// raretés DC du nid et du Mothmant (GC 0x43, 0x44 : hors de la table DC 8C2EE5A0)
#define DROP_BOX 0x43                                // indices GC (phase 202 : tables Ep2 ; avant : 4 et 3)
#define DROP_RECON 0x44
// entrées de particules DC de remplacement (sans la table GC) : traînée du Mothmant, étincelle d'explosion
static const long reco_dc_ptcl[EXT184B_PTCL_N] = { 199, 0x45 };
enum { P_TRAIL = 0x217, P_SPARK = 0x218 };

// ---- sons : tous les numéros DC dérivent de SE_BASE ; ids GC : ligne « @se184b », dans l'ordre. Dans la Tour
// (zone GC 0x23) le jeu GC ajoute 0x28 à l'octet bas : l'outil le fait (tools/dc/enemy184b.py, se_ids).
#define SE_BASE 0x30029
#define SE_LAUNCH (SE_BASE + 0)                     // GC 0x3A80F : un Recon sort
#define SE_READY (SE_BASE + 1)                      // GC 0x3A808 : lance ou bombe préparée
#define SE_LANCE (SE_BASE + 2)                      // GC 0x3A809 : coup de lance
#define SE_DROP (SE_BASE + 3)                       // GC 0x3A80A : bombe larguée
#define SE_BOMB (SE_BASE + 4)                       // GC 0x3A80B : bombe explose
#define SE_FALL (SE_BASE + 5)                       // GC 0x3A80C : Recon abattu
#define SE_BURST (SE_BASE + 6)                      // GC 0x3A80D : Recon explose
#define SE_ATTACK_LOOP (SE_BASE + 7)                // GC 0x3AD07 : entretenu pendant la lance
#define SE_FLY_LOOP (SE_BASE + 8)                   // GC 0x3B206 : entretenu en vol
#define SE_DAMAGE (SE_BASE + 9)                     // GC 0x3E425 : recul

#define NO_ID 0xFFFF
#define HIDDEN 1
#define ON_FLOOR 2
#define RECO_VT 112
#define BAMS (65536.0f / 6.283184f)

static BinModel *reco_model;
static RecNodes *recon_nodes;                       // nœuds du Recon, pour ses éclats
static Bp184b reco_bp[EXT184B_BP_N];
static void *box_vt[2 + RECO_VT];
static void *recon_vt[2 + RECO_VT];
static void *bomb_vt[2 + 5];

typedef long (*RecTest)(void *);
typedef long (*RecFind)(void *, float);
typedef long (*RecView2)(void *, float, float);
typedef long (*RecView3)(void *, float, float, float);
typedef void (*RecKnock)(void *, void *, float);
typedef float (*RecRecv)(void *, void *, RecSphere *, RecHit);
#define FADE(f, n) ((f).vt[2 + (n)])

static void *box_dtor(Recobox *e, short del);
static void box_run_task(Recobox *e);
static void box_render(Recobox *e);
static void box_run_phase(Recobox *e, long phase, long ev);
static void box_update_spheres(Recobox *e);
static void *recon_dtor(Recon *e, short del);
static void recon_run_task(Recon *e);
static void recon_render(Recon *e);
static void recon_run_phase(Recon *e, long phase, long ev);
static void *bomb_dtor(RecBomb *b, short del);
static void bomb_run_task(RecBomb *b);
static void bomb_render(RecBomb *b);
static void reco_nothing(void *e) {}
static const char *box_get_name(void *e) { return "Recobox"; }
static const char *recon_get_name(void *e) { return "Recon"; }

static void vcall(void *e, long n) { ((Fn184b)VT184B(e, n))(e); }
static void reco_play(long id, Vec3f *p) { snd_play_se_at_pos(id, p, 0, 0); }

// ---- slots simples -----------------------------------------------------------------------------
static void box_on_hit(Recobox *e) { TObjEnemy_clear_damage_state(e); }      // jamais de recul

static void box_on_death(Recobox *e) {
    if (e->phase != 6)
        TObjEnemy_set_phase(e, 6);
}

static void recon_on_hit(Recon *e) {
    if (e->phase != 6)
        TObjEnemy_set_phase(e, 6);
}

static void recon_on_death(Recon *e) {
    if (e->phase != 7 && e->phase != 8)
        TObjEnemy_set_phase(e, 7);
}

static long recon_find_target(Recon *e, float range) {
    if (((RecTest)e->vt[2 + 105])(e))                     // confus : les ennemis aussi
        return TObjEneDD_ST_find_nearest_target(e, range);
    return TObjEneDD_ST_find_nearest_player_target(e, range);
}

static void recon_update_spheres(Recon *e) {
    if (e->phase == 2 && e->target_entity)
        e->pos.y = e->target_entity->pos.y;
    else {
        Vec3f p = e->pos;
        p.y = e->fly_y;                                   // entity_find_floor cherche de p.y + 10 vers le bas
        if (entity_find_floor(e, &p, &e->floor_normal))
            e->pos.y = p.y;
    }
    float h = e->fly_y - e->pos.y;
    vcall(e, h < 30.0f ? 104 : 103);                      // sphères au ras du sol ou en l'air
    e->spheres->local.y = h;
}

// ---- chargement --------------------------------------------------------------------------------
static void copy_vtable(void **to, void **from, long n) {
    for (long i = 0; i < n; i++)
        to[i] = from[i];
}

void ext184b_recobox_load_assets(void) {
    long i;
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    reco_model = 0;
    recon_nodes = 0;
    if (m == 0)
        return;
    m->entry = 0;
    m->motion = 0;
    TBinModel_load_bml(m, 1, &reco_bml, 0, 0, 0);
    if (m->entry == 0 || m->motion == 0 || m->entry[MDL_RECON].object == 0 || m->entry[MDL_BOX].object == 0) {
        TBinModel_release(m, 1);                  // fichier absent ou illisible : pas de Recobox
        return;
    }
    reco_model = m;
    for (i = 0; i < EXT184B_BP_N; i++)
        ext184b_bp_get(i, &reco_bp[i]);
    enemy_tint_proxy_init();
    recon_nodes = (RecNodes *)syMalloc_wrap(sizeof(RecNodes));
    if (recon_nodes)
        node_point_table_init(recon_nodes, m->entry[MDL_RECON].object);

    copy_vtable(box_vt, TObjEneDD_ST_vtable, 2 + 110);
    copy_vtable(recon_vt, TObjEneDD_ST_vtable, 2 + 110);
    copy_vtable(bomb_vt, TObject_vtable, 2 + 5);
    box_vt[2 + 0] = (void *)box_dtor;
    box_vt[2 + 1] = (void *)box_run_task;
    box_vt[2 + 2] = (void *)box_render;
    box_vt[2 + 13] = (void *)box_get_name;
    box_vt[2 + 37] = (void *)reco_nothing;                // search_target (GC 26)
    box_vt[2 + 69] = (void *)reco_nothing;                // on_miss (GC 59)
    box_vt[2 + 70] = (void *)box_on_hit;                  // GC 60
    box_vt[2 + 71] = (void *)box_on_death;                // GC 61
    box_vt[2 + 93] = (void *)box_run_phase;               // GC 85
    box_vt[2 + 94] = (void *)box_update_spheres;          // GC 86
    box_vt[2 + 110] = (void *)reco_nothing;               // modes édition (GC 103, 104) : non repris
    box_vt[2 + 111] = (void *)reco_nothing;
    recon_vt[2 + 0] = (void *)recon_dtor;
    recon_vt[2 + 1] = (void *)recon_run_task;
    recon_vt[2 + 2] = (void *)recon_render;
    recon_vt[2 + 13] = (void *)recon_get_name;
    recon_vt[2 + 37] = (void *)reco_nothing;
    recon_vt[2 + 69] = (void *)reco_nothing;
    recon_vt[2 + 70] = (void *)recon_on_hit;
    recon_vt[2 + 71] = (void *)recon_on_death;
    recon_vt[2 + 93] = (void *)recon_run_phase;
    recon_vt[2 + 94] = (void *)recon_update_spheres;
    recon_vt[2 + 109] = (void *)recon_find_target;        // GC 102
    recon_vt[2 + 110] = (void *)reco_nothing;
    recon_vt[2 + 111] = (void *)reco_nothing;
    bomb_vt[2 + 0] = (void *)bomb_dtor;
    bomb_vt[2 + 1] = (void *)bomb_run_task;
    bomb_vt[2 + 2] = (void *)bomb_render;
}

void ext184b_recobox_release_assets(void) {
    if (recon_nodes) {
        ((void *(*)(void *, short))recon_nodes->vt[2])(recon_nodes, 1);
        recon_nodes = 0;
    }
    if (reco_model) {
        TBinModel_release(reco_model, 1);
        reco_model = 0;
    }
}

// ---- appui ---------------------------------------------------------------------------------------
// particule GC 0x217 ou 0x218 : entrée de la table générée, sinon entrée DC voisine (le DC n'a que 512 entrées)
static void *reco_particle(Vec3f *p, long id, long mode) {
    static const long none[3] = { 0, 0, 0 };
    long k = id - EXT184B_PTCL_FIRST;
    const unsigned long *t = ext184b_ptcl_table;
    if (t)
        t += k * EXT184B_PTCL_WORDS;
    else
        t = particle_entries + reco_dc_ptcl[k] * EXT184B_PTCL_WORDS;
    void *c = THeap_heap_alloc(obj_heap, 0x68);
    if (c)
        TParticleCtrl_ctor4(c, p, none, t, mode, 0, 0, 0, 0);
    return c;
}

static void reco_explosion(Vec3f *p) {
    TParticleCtrl_spawn_once_flags(p, 0x45, 0x40);
    TParticleCtrl_spawn_once_flags(p, 0x46, 0x40);
}

// joueur vivant de rang i dans la liste des entités (triée : les joueurs d'abord), 0 sinon
static RecObj *reco_player(long i) {
    RecObj *t = entity_list[i];
    if (t && t->entity_id < 0x1000 && entity_is_action_object(t) && entity_is_alive(t))
        return t;
    return 0;
}

static void reco_strike(RecObj *t, void *by, float power, float push) {
    RecHit h;
    h.kind = 0;
    h.power = power;
    ((RecRecv)VT184B(t, 25))(t, by, 0, h);
    ((RecKnock)VT184B(t, 27))(t, by, push);
}

static Recobox *recon_box(Recon *e) {
    Recobox *b = (Recobox *)get_entity_by_id(e->box_id);
    return b && b->name == box_class_name ? b : 0;
}

// ---- boîte : comptes et identifiants de ses Recons --------------------------------------------
static Recon *box_child(Recobox *e, long i) {
    if (e->active_ids[i] == NO_ID)
        return 0;
    Recon *r = (Recon *)get_entity_by_id(e->active_ids[i]);
    return r && r->name == recon_class_name ? r : 0;
}

static void box_remove_child(Recobox *e, Recon *r, long reuse_id) {
    for (long i = 0; i < e->active; i++) {
        if (e->active_ids[i] != r->entity_id)
            continue;
        e->active--;
        e->active_ids[i] = e->active_ids[e->active];
        e->active_ids[e->active] = NO_ID;
        if (reuse_id) {                                   // rentré : sa place et son identifiant resservent
            long k = r->entity_id - e->entity_id - 1;
            if (k >= 0 && k < RECO_TOTAL)
                e->slots[k] = NO_ID;
            if (e->spawned > 0)
                e->spawned--;
        }
        return;
    }
}

static long box_child_returning(Recobox *e) {
    for (long i = 0; i < e->active; i++) {
        Recon *r = box_child(e, i);
        if (r && r->phase == 5)
            return 1;
    }
    return 0;
}

// moins de deux Recons (quatre en Ultime) attaquent déjà ce joueur
static long box_target_has_room(Recobox *e, unsigned short id) {
    long n = 0;
    for (long i = 0; i < e->active; i++) {
        Recon *r = box_child(e, i);
        if (r && r->attacking && r->target_id == id)
            n++;
    }
    return n < (is_ultimate_difficulty() ? 4 : 2);
}

static void *recon_create(Recobox *box, long slot, Vec3f *launch);

static void box_spawn(Recobox *e) {
    e->timer++;
    if (e->timer < e->interval)
        return;
    e->timer = 0;
    if (e->active >= e->active_limit || e->spawned >= e->total_limit)
        return;
    long k = 0;
    while (k < e->total_limit && e->slots[k] != NO_ID)
        k++;
    if (k >= e->total_limit) {                            // plus d'identifiant
        e->spawned = e->total_limit;
        return;
    }
    Vec3f v;
    v.x = 0.0f;
    v.y = e->mount == 0 ? 5.0f : e->mount == 1 ? -5.0f : 0.0f;
    v.z = 0.0f;
    if (e->mount == 2) {
        v.x = njSin(e->angle_y) * 2.0f;
        v.z = njCos(e->angle_y) * 2.0f;
    }
    Recon *r = (Recon *)recon_create(e, k, &v);
    if (r == 0)
        return;
    e->slots[k] = r->entity_id;
    e->active_ids[e->active++] = r->entity_id;
    e->spawned++;
    reco_play(SE_LAUNCH, &e->pos);
}

// ---- boîte : création ----------------------------------------------------------------------------
static void box_init_params(Recobox *e, long num_children) {
    e->mount = e->entry_param6 < 1 ? 0 : e->entry_param6 == 1 ? 1 : 2;
    e->height_offset = e->entry_param1;
    e->radius_offset = e->entry_param2 < -30.0f ? -30.0f : e->entry_param2;
    long n = (long)e->entry_param4;
    e->active_limit = n < 0 ? 0 : n > RECO_ACTIVE ? RECO_ACTIVE : n;
    long total = num_children < 2 ? 0 : num_children - 1;
    if (total > RECO_TOTAL)
        total = RECO_TOTAL;
    if (e->active_limit == 0)
        total = 0;
    e->total_limit = total;
    if (e->active_limit > total)
        e->active_limit = total;
}

void *ext184b_recobox_create(void *rec) {
    long i;
    if (reco_model == 0)
        return 0;
    Recobox *e = (Recobox *)THeap_heap_alloc(obj_heap, sizeof(Recobox));
    if (e == 0)
        return 0;
    TObjEneDD_ST_ctor(e, tl_04);
    e->vt = box_vt;
    TMaterialFadeAdditive_ctor(&e->fade);
    TMaterialFadeAlpha_ctor(&e->camera_fade);
    e->name = box_class_name;
    e->size = sizeof(Recobox);
    TObjEnemy_call_init_from_enemy_entry(e, rec);
    TObjEnemy_init_position(e);
    e->model = reco_model->entry[MDL_BOX].object;
    e->texlist = reco_model->entry[MDL_BOX].texlist;
    TObjEnemy_setup_collision_spheres(e, &box_sphere, 1);
    e->center.y = e->pos.y + 20.0f;
    box_init_params(e, ((short *)rec)[1]);                // num_children : +6 de l'entrée, +2 ici
    box_update_spheres(e);
    e->motion_table = box_motions;
    e->motion_list = reco_model->motion;
    e->motion_index = B_CLOSED;
    TObjMotion_set_motion(e, e->motion_index);
    Bp184b *bp = &reco_bp[EXT184B_BP_BOX];
    TObjEnemy_init_battle_params(e, bp->stats, bp->attack, bp->resist);
    entity_set_attribute_machine(e);
    e->variant_params = &box_variant;
    TObjEnemy_set_drop_rt_index(e, DROP_BOX);
    e->wall_margin = 10.0f;
    e->box_flags = HIDDEN;
    e->active = 0;
    e->spawned = 0;
    for (i = 0; i < RECO_ACTIVE; i++)
        e->active_ids[i] = NO_ID;
    for (i = 0; i < RECO_TOTAL; i++)
        e->slots[i] = NO_ID;
    e->timer = 0;
    e->interval = 0;
    enemy_fade_start_appear(&e->fade);
    camera_fade_init(&e->camera_fade);
    e->phase = 0;
    box_run_phase(e, e->phase, 4);
    return e;
}

static void *box_dtor(Recobox *e, short del) {
    if (e) {
        e->vt = box_vt;
        entity_free_collision_spheres(e);
        TMaterialFadeAlpha_dtor(&e->camera_fade, -1);
        TMaterialFadeAdditive_dtor(&e->fade, -1);
        TObjEneDD_ST_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

static void box_update_spheres(Recobox *e) {
    Vec3f p = e->center;
    p.y += e->mount == 1 ? -5.0f : 5.0f;
    RecFloor *f = (RecFloor *)csnVectorUnder(&p, e->floor_cells, 0x15);
    if (f == 0 || e->center.y >= f->poly->point.y + 40.0f)
        vcall(e, 103);                                    // hors de portée des armes de mêlée basses
    entity_set_collision_sphere_world_pos(e, &e->center, 0);
}

static void box_run_task(Recobox *e) {
    if (is_edit_mode())
        return;
    if (((FnL184b)e->vt[2 + 89])(e) == 4) {               // immobilisée
        if (e->phase == 1)
            TObjEnemy_set_phase(e, 0);
    } else
        vcall(e, 91);                                     // update_phase
    vcall(e, 94);
    e->effect_pos = e->center;
    LockOn_offer_object_as_target_wrap(e);
    vcall(e, 106);                                        // repère radar
}

// ---- boîte : phases --------------------------------------------------------------------------------
static void box_explode(Recobox *e) {
    reco_explosion(&e->pos);
    for (long i = 0; i < 3; i++) {
        const RecChipKind *k = &box_chips[i];
        RecChip c;
        c.bounce = 0.5f;
        c.drag = 0.07f;
        c.gravity = 0.26f;
        c.start = e->pos;
        c.spread_x = k->spread_x;
        c.launch_y = k->launch_y;
        c.spread_z = k->spread_z;
        c.spin_x = k->spin_xz;
        c.spin_y = k->spin_y;
        c.spin_z = k->spin_xz;
        c.count = k->count;
        c.lifetime = 50;
        c.floor_y = e->pos.y;
        c.scale = k->scale;
        c.model = reco_model->entry[MDL_PART + i].object;
        c.texlist = reco_model->entry[MDL_PART].texlist;
        c.flags = 0;
        if (c.model == 0 || c.texlist == 0)
            continue;
        void *o = THeap_heap_alloc(obj_heap, 0x78);
        if (o)
            TObjChip_ctor(o, tl_05, &c);
    }
}

static long box_may_open(Recobox *e) {
    return e->spawned < e->total_limit && e->active <= (e->active_limit >> 1) && !box_child_returning(e);
}

// entrée commune des phases visibles 2 à 5
static void box_enter(Recobox *e, long motion, long ai) {
    e->box_flags &= ~HIDDEN;
    e->motion_index = motion;
    vcall(e, 102);                                        // ciblable
    enemy_set_ai_state(e, ai);
}

static void box_run_phase(Recobox *e, long phase, long ev) {
    if (ev == 0 && phase >= 1 && phase <= 5)
        TObjMotion_advance_motion(e);
    switch (phase) {
    case 0:                                               // cachée
        if (ev == 4) {
            e->box_flags |= HIDDEN;
            e->motion_index = B_CLOSED;
            vcall(e, 101);                                // intouchable
            enemy_set_ai_state(e, 0);
        } else if (ev == 3)
            TObjEnemy_set_phase(e, 1);
        break;
    case 1:                                               // apparition
        if (ev == 4) {
            e->box_flags &= ~HIDDEN;
            e->motion_index = B_CLOSED;
            vcall(e, 101);
            enemy_set_ai_state(e, 0);
            enemy_fade_start_appear(&e->fade);
        } else if (ev == 3 && ((RecTest)FADE(e->fade, 5))(&e->fade))
            TObjEnemy_set_phase(e, 2);
        break;
    case 2:                                               // fermée
        if (ev == 4)
            box_enter(e, B_CLOSED, 2);
        else if (ev == 3 && ((RecFind)e->vt[2 + 109])(e, 500.0f) && box_may_open(e))
            TObjEnemy_set_phase(e, 3);
        break;
    case 3:                                               // s'ouvre
        if (ev == 4)
            box_enter(e, B_OPENING, 3);
        else if (ev == 3 && (e->motion_ctrl & 0x10)) {
            e->timer = 0;
            e->interval = 30;
            TObjEnemy_set_phase(e, 4);
        }
        break;
    case 4:                                               // ouverte
        if (ev == 4)
            box_enter(e, B_OPEN, 2);
        else if (ev == 3) {
            if (e->active >= e->active_limit || e->spawned >= e->total_limit || box_child_returning(e))
                TObjEnemy_set_phase(e, 5);
        } else if (ev == 0)
            box_spawn(e);
        break;
    case 5:                                               // se ferme
        if (ev == 4)
            box_enter(e, B_CLOSING, 5);
        else if (ev == 3 && (e->motion_ctrl & 0x10))
            TObjEnemy_set_phase(e, 2);
        break;
    case 6:                                               // morte : ses Recons tombent d'abord
        if (ev == 4) {
            enemy_award_exp_and_request_drop(e);
            e->box_flags |= HIDDEN;
            box_explode(e);
            vcall(e, 101);
        } else if (ev == 3 && e->active == 0) {
            entity_send_set_entry_cleared(e);             // la vague avance
            e->flags |= 1;
        }
        break;
    }
}

// ---- rendu commun ------------------------------------------------------------------------------------
static long reco_in_view(void *e, float far_, float near_online, float far_online, float r) {
    if (is_online_game())
        return ((RecView3)VT184B(e, 12))(e, near_online, far_online, r);
    return ((RecView2)VT184B(e, 11))(e, far_, r) != 0;
}

static void reco_draw(RecObj *e, float y, long tilt, RecFade *f, long vis) {
    TObjEneDD_set_simple_light(e);
    saved_nj_control_3d_flag = _nj_control_3d_flag_;
    njSetTexture(e->texlist);
    njPushMatrixEx();
    njTranslate(0, e->pos.x, y, e->pos.z);
    njRotateY(0, e->angle_y);
    if (tilt)
        njRotateX(0, tilt);
    nj_control_3d_clear_0x400();
    enemy_draw_select_render_state();
    if (f)
        ((Fn184b)FADE(*f, 6))(f);                         // begin_material
    if (vis == 1)
        entity_draw_simple_motion(e);
    else
        entity_draw_easy_motion(e);
    if (f)
        ((Fn184b)FADE(*f, 7))(f);                         // end_material
    FUN_8c39ec04();
    njPopMatrixEx();
    _nj_control_3d_flag_ = saved_nj_control_3d_flag;
    TObjEneDD_restore_area_light(e);
}

static void box_render(Recobox *e) {
    if (is_edit_mode())
        return;
    if (!(e->box_flags & HIDDEN)) {
        long vis = reco_in_view(e, 500.0f, 180.0f, 360.0f, 120.0f);
        if (vis) {
            RecFade *f = 0;
            long draw = 1;
            if (e->phase == 1) {
                f = &e->fade;
                draw = ((RecTest)FADE(e->fade, 8))(f);    // is_visible
            }
            camera_fade_update(&e->camera_fade);
            if (camera_fade_check(&e->camera_fade, &e->center) && f == 0)
                f = &e->camera_fade;
            if (draw)
                reco_draw((RecObj *)e, e->pos.y, e->mount == 1 ? 0x8000 : e->mount == 2 ? 0x4000 : 0, f, vis);
        }
    }
    e->center = e->pos;                                   // comme le GC : le premier rendu ramène le centre au pied
}

static void recon_render(Recon *e) {
    if (is_edit_mode() || (e->fly_flags & HIDDEN))
        return;
    long vis = reco_in_view(e, 400.0f, 155.0f, 310.0f, 15.0f);
    if (!vis)
        return;
    if (e->fly_flags & ON_FLOOR) {
        Vec3f s;
        s.x = 0.8f;
        s.y = 1.0f;
        s.z = 0.8f;
        TObjEneDD_draw_ground_shadow(e, &s);
    }
    RecFade *f = e->phase == 5 && ((RecTest)FADE(e->fade, 8))(&e->fade) ? &e->fade : 0;
    reco_draw((RecObj *)e, e->fly_y, 0, f, vis);
}

// ---- Recon : création ----------------------------------------------------------------------------------
static void *recon_create(Recobox *box, long slot, Vec3f *launch) {
    Recon *e = (Recon *)THeap_heap_alloc(obj_heap, sizeof(Recon));
    if (e == 0)
        return 0;
    TObjEneDD_ST_ctor(e, tl_04);
    e->vt = recon_vt;
    TMaterialFadeAdditive_ctor(&e->fade);
    e->name = recon_class_name;
    e->size = sizeof(Recon);
    e->box_id = box->entity_id;
    TObjEnemy_init_as_child(e, box);
    e->entity_id = box->entity_id + slot + 1;             // réservé par le jeu avec celui de la boîte
    e->state_index = box->state_index + slot + 1;
    e->pos = box->pos;
    e->launch = *launch;
    TObjEnemy_init_position(e);
    e->model = reco_model->entry[MDL_RECON].object;
    e->texlist = reco_model->entry[MDL_RECON].texlist;
    TObjEnemy_setup_collision_spheres(e, &recon_sphere, 1);
    e->motion_table = recon_motions;
    e->motion_list = reco_model->motion;
    e->motion_index = R_START;
    TObjMotion_set_motion(e, e->motion_index);
    Bp184b *bp = &reco_bp[EXT184B_BP_RECON];
    TObjEnemy_init_battle_params(e, bp->stats, bp->attack, bp->resist);
    entity_set_attribute_machine(e);
    e->variant_params = &recon_variant;
    TObjEnemy_set_drop_rt_index(e, DROP_RECON);
    e->wall_margin = 5.0f;
    TObjEneDD_ST_init_retarget_interval(e, 10);
    TObjEneDD_ST_init_los_check_interval(e, 10);
    enemy_enable_obstacle_probe(e);
    e->entity_flags |= 0x1000000;
    e->fly_flags = ON_FLOOR;
    e->fly_y = e->pos.y;
    e->heading.x = 0.0f;
    e->heading.y = 0.0f;
    e->heading.z = 0.0f;
    e->cruise_height = entity_rand_symmetric(e) * 2.0f + 45.0f + box->height_offset;
    e->attack_height = entity_rand_symmetric(e) * 2.0f + 15.0f;
    e->orbit_radius = entity_rand_symmetric(e) * 5.0f + 50.0f + box->radius_offset;
    e->sub = 0;
    e->count = 0;
    e->striking = 0;
    e->lance_hits = 0;
    e->orbit_angle = 0;
    e->orbit_speed = 0;
    e->bob = 0;
    e->fall = 0.0f;
    e->slide = 0.0f;
    e->lance_swing = 0;
    e->bomb_swing = 0;
    e->attacking = 0;
    e->trail = 0;
    e->trail_side = 0;
    ((Fn184b)FADE(e->fade, 2))(&e->fade);                 // show
    e->set_entry = 0;
    e->phase = 0;
    recon_run_phase(e, e->phase, 4);
    return e;
}

static void *recon_dtor(Recon *e, short del) {
    if (e) {
        e->vt = recon_vt;
        if (e->trail) {
            ((RecObj *)e->trail)->flags |= 1;
            e->trail = 0;
        }
        entity_free_collision_spheres(e);
        TMaterialFadeAdditive_dtor(&e->fade, -1);
        TObjEneDD_ST_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

// ---- Recon : tâche ---------------------------------------------------------------------------------------
static void recon_trail(Recon *e) {
    if (e->trail == 0) {
        e->trail = reco_particle(&e->center, P_TRAIL, 0);
        if (e->trail)
            TParticleCtrl_suppress_emission(e->trail);
    } else if (e->phase == 7 || e->phase == 8)
        TParticleCtrl_suppress_emission(e->trail);
    else {                                                // un réacteur puis l'autre
        float d = e->trail_side ? -3.0f : 3.0f;
        Vec3f p = e->center;
        e->trail_side ^= 1;
        if (is_ultimate_difficulty())
            d *= 3.0f;
        p.x += d * njCos(e->angle_y);
        p.y -= 1.5f;
        p.z -= d * njSin(e->angle_y);
        TParticleCtrl_set_position(e->trail, &p);
    }
}

static void recon_run_task(Recon *e) {
    if (is_edit_mode())
        return;
    Recobox *box = recon_box(e);
    if (box == 0 || !all_parents_unqueued_for_destruction(box)) {
        e->flags |= 1;
        return;
    }
    if (box->phase == 6 && e->phase != 7 && e->phase != 8) {    // boîte détruite : il tombe
        e->hit_flags |= 4;
        e->current_hp = 0;
        e->entity_flags |= 0xA00;
        TObjEnemy_send_state_update(e, 0);
    }
    if (((FnL184b)e->vt[2 + 89])(e) == 4) {
        if (e->trail)
            TParticleCtrl_suppress_emission(e->trail);
    } else {
        vcall(e, 91);
        recon_trail(e);
    }
    e->center.x = e->pos.x;
    e->center.z = e->pos.z;
    e->effect_pos = e->center;
    LockOn_offer_object_as_target_wrap(e);
    vcall(e, 106);
}

// ---- Recon : vol -------------------------------------------------------------------------------------------
static void recon_floor(Recon *e, void *f) {
    if (f)
        e->fly_flags |= ON_FLOOR;
    else
        e->fly_flags &= ~ON_FLOOR;
}

static void recon_land(Recon *e) { recon_floor(e, ((void *(*)(void *))e->vt[2 + 108])(e)); }

static void recon_keep_above(Recon *e) {
    if (e->fly_y < e->pos.y + 5.0f)
        e->fly_y = e->pos.y + 5.0f;
    e->center.y = e->fly_y;
}

static float approach_height(float y, float to) {
    float d = to - y;
    if (fabsf(d) < 0.2f)
        return to;
    d *= 0.1f;
    return y + (d > 1.5f ? 1.5f : d < -1.5f ? -1.5f : d);
}

static void recon_hum(Recon *e, long id) { snd_play_se_for_owner(id, e, &e->pos, 0, 0); }

// entrée commune : motion, visible, ombre
static void recon_enter(Recon *e, long motion, long slot) {
    e->motion_index = motion;
    vcall(e, slot);
    e->fly_flags = (e->fly_flags & ~HIDDEN) | ON_FLOOR;
}

static long recon_see_or_find(Recon *e) {
    return TObjEneDD_ST_check_target_visible_or_any(e) || ((RecFind)e->vt[2 + 109])(e, 200.0f);
}

// attaque (phase 2 ou 3) si moins de deux Recons visent déjà ce joueur, sinon un autre joueur, sinon vol
static void recon_try_attack(Recon *e, long phase) {
    RecDist near_[8];                                     // quatre joueurs au plus
    Recobox *box = recon_box(e);
    long i, n;
    if (box == 0) {
        e->flags |= 1;
        return;
    }
    if (!box_target_has_room(box, e->target_id)) {
        n = num_players > 8 ? 0 : players_sorted_by_distance(e, near_, 10000.0f);
        for (i = 0; i < n; i++)
            if (near_[i].id != e->target_id && box_target_has_room(box, near_[i].id))
                break;
        if (i >= n) {
            TObjEnemy_set_phase(e, 4);
            e->attacking = 0;
            return;
        }
        TObjEneDD_ST_set_target_id(e, near_[i].id);
    }
    if (phase == 2)
        e->lance_swing = 0;
    else
        e->bomb_swing = 0;
    TObjEnemy_set_phase(e, phase);
}

static void recon_state_leave(Recon *e, long ev) {
    if (ev == 4) {
        recon_enter(e, R_FLY, 101);                       // intouchable pendant la sortie
        e->entity_flags |= 0x1000000;
        e->sub = 0;
        e->angle_y = (long)(atan2f(e->launch.x, e->launch.z) * BAMS);
        TObjEneDD_ST_clear_target(e);
    } else if (ev == 3) {
        if (e->sub == 2)
            TObjEnemy_set_phase(e, 1);
    } else if (ev == 0) {
        TObjMotion_advance_motion(e);
        Vec3f *v = &e->launch;
        float d = v->x * v->x + v->z * v->z;
        // Le GC visait toujours cruise_height : sous le plancher (sol + 5), il restait bloqué ici.
        float to = e->cruise_height < e->pos.y + 5.0f ? e->pos.y + 5.0f : e->cruise_height;
        enemy_move_slide_snap_floor(e, v->x, v->z, d);
        if (e->sub == 0) {
            e->fly_y += v->y;
            float left = to - e->fly_y;
            if (fabsf(left) < 0.001f) {
                e->fly_y = to;
                e->sub = 1;
            } else {
                float s = left > 0.0f ? 1.0f : -1.0f;     // vitesse verticale ramenée vers 0,3 dans le bon sens
                float u = v->y * s;
                v->x *= 0.95f;
                v->z *= 0.95f;
                if (u >= 0.3f) {
                    u *= 0.9f;
                    if (u < 0.3f)
                        u = 0.3f;
                } else {
                    u += 0.1f;
                    if (u > 0.3f)
                        u = 0.3f;
                }
                if (u > left * s)
                    u = left * s;
                v->y = u * s;
            }
        } else if (e->sub == 1) {
            if (d > 0.01f) {
                v->x *= 0.95f;
                v->z *= 0.95f;
            } else
                e->sub = 2;
        }
        recon_land(e);
        e->prev_pos.x = e->center.x;
        e->prev_pos.z = e->center.z;
        recon_keep_above(e);
        vcall(e, 94);
    }
}

static void recon_state_watch(Recon *e, long ev) {
    if (ev == 4) {
        recon_enter(e, R_FLY, 102);
        e->entity_flags |= 0x1000000;
    } else if (ev == 3) {
        if (e->retarget_counter > 149)                    // images sans cible, cumulées comme sur GC
            TObjEnemy_set_phase(e, 5);
    } else if (ev == 0) {
        TObjMotion_advance_motion(e);
        if (recon_see_or_find(e))
            TObjEnemy_set_phase(e, 4);
        else
            e->retarget_counter++;
        if (e->target_entity)
            TObjEneDD_ST_target_point_from_target(e);
        e->target_pos.y = e->cruise_height;
        TObjEneDD_ST_update_target_direction(e);
        e->angle_y = (e->angle_y + 0x400) & 0xFFFF;
        vcall(e, 95);
        recon_hum(e, SE_FLY_LOOP);
    }
}

static void recon_spark(Recon *e) { reco_particle(&e->center, P_SPARK, 1); }

static void recon_lance_hit(Recon *e) {
    Vec3f p;
    p.x = e->pos.x;                                       // racine du modèle : le GC la relève au rendu
    p.y = e->fly_y;
    p.z = e->pos.z;
    float r = e->attack->radius;
    for (long i = 0; i < num_players; i++) {
        RecObj *t = reco_player(i);
        if (t == 0)
            continue;
        unsigned long bit = 1u << (t->entity_id & 31);
        if ((e->lance_hits & bit) || vec3_dist_sq_xz(&t->center, &p) > r * r)
            continue;
        e->lance_hits |= bit;                             // une fois par coup (le GC frappe à chaque image)
        reco_strike(t, e, (float)e->attack->power, 7.0f);
    }
}

static long recon_lance_ready(Recon *e) {
    return e->target_distance < e->attack->range + 5.0f && fabsf(e->fly_y - e->target_pos.y) < 1.0f
           && njInnerProduct(&e->heading, &e->target_dir) >= njCos(e->attack->angle);
}

static void recon_state_lance(Recon *e, long ev) {
    RecMove *mv = (RecMove *)reco_bp[EXT184B_BP_RECON].move;
    switch (ev) {
    case 4:
        recon_enter(e, R_FLY, 102);
        e->entity_flags &= ~0x1000000;
        e->count = 0;
        e->sub = 0;
        e->striking = 0;
        e->attacking = 1;
        break;
    case 5:
        e->attacking = 0;
        break;
    case 3:
        if (e->target_distance > 450.0f || (e->sub < 2 && e->target_entity == 0))
            TObjEnemy_set_phase(e, 1);
        else if (e->sub == 3)
            TObjEnemy_set_phase(e, 4);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (!TObjEneDD_ST_check_target_visible_or_any(e))
            TObjEneDD_ST_clear_target(e);
        if (e->sub == 0) {                                // approche
            if (e->target_entity) {
                TObjEneDD_ST_target_point_from_target(e);
                e->target_pos.y += e->attack_height;
            }
            TObjEneDD_ST_update_target_direction(e);
            e->heading.x = njSin(e->angle_y);
            e->heading.z = njCos(e->angle_y);
            recon_floor(e, enemy_turn_and_move_slide_update_floor(e, e->variant_params->turn, mv->speed));
            e->fly_y = approach_height(e->fly_y, e->target_pos.y);
            recon_keep_above(e);
            if (recon_lance_ready(e)) {
                e->motion_index = R_FLY;
                e->sub = 1;
            }
        } else if (e->sub == 1) {                         // menace
            e->count++;
            if (e->count >= mv->lance_wait) {
                e->count = 0;
                e->sub = 2;
                e->motion_index = R_LANCE;
                reco_play(SE_READY, &e->pos);
            }
            recon_land(e);
        } else if (e->sub == 2) {                         // coup
            if (TObjMotion_frame_reached(e, 3.0f) || TObjMotion_frame_reached(e, 4.0f))
                recon_spark(e);
            if (TObjMotion_frame_reached(e, 7.0f)) {
                e->striking = 1;
                e->lance_hits = 0;
                reco_play(SE_LANCE, &e->pos);
            } else if (TObjMotion_frame_reached(e, 31.0f))
                e->striking = 0;
            if (e->striking)
                recon_lance_hit(e);
            if (e->motion_ctrl & 0x10)
                e->sub = 3;
            recon_land(e);
        }
        vcall(e, 95);
        recon_hum(e, SE_ATTACK_LOOP);
        break;
    }
}

static void recon_drop_bomb(Recon *e);

static void recon_state_bomb(Recon *e, long ev) {
    switch (ev) {
    case 4:
        recon_enter(e, R_FLY, 102);
        e->entity_flags |= 0x1000000;
        e->attacking = 1;
        e->count = 0;
        e->sub = 0;
        break;
    case 5:
        e->attacking = 0;
        break;
    case 3:
        if (e->target_distance > 450.0f || (e->sub == 0 && e->target_entity == 0))
            TObjEnemy_set_phase(e, 1);
        else if (e->sub == 2)
            TObjEnemy_set_phase(e, 4);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (!TObjEneDD_ST_check_target_visible_or_any(e))
            TObjEneDD_ST_clear_target(e);
        if (e->sub == 0) {
            if (e->target_entity)
                TObjEneDD_ST_target_point_from_target(e);
            TObjEneDD_ST_update_target_direction(e);
            e->angle_y = angle_approach(e->angle_y, (long)(atan2f(e->target_dir.x, e->target_dir.z) * BAMS), 0x400);
            e->count++;
            if (e->count >= 16) {
                e->sub = 1;
                e->motion_index = R_BOMB;
                reco_play(SE_READY, &e->pos);
            }
        } else if (e->sub == 1) {
            if (TObjMotion_frame_reached(e, 10.0f)) {
                reco_play(SE_DROP, &e->pos);
                recon_drop_bomb(e);
            } else if (e->motion_ctrl & 0x10)
                e->sub = 2;
        }
        break;
    }
}

static void recon_state_orbit(Recon *e, long ev) {
    if (ev == 4) {
        recon_enter(e, R_FLY, 102);
        e->entity_flags |= 0x1000000;
        if (e->phase == 4)
            e->sub = 2;                                   // pas de place pour attaquer : il continue son tour
        else {
            e->sub = 0;
            e->orbit_angle = e->angle_y + 0x8000;
            e->orbit_speed = 0;
            e->bob = 0;
        }
    } else if (ev == 3) {
        long a = e->lance_swing, b = e->bomb_swing;
        if (e->target_entity == 0)
            TObjEnemy_set_phase(e, 5);
        else if (a > 0x8000 || a < -0x8000)
            recon_try_attack(e, 2);
        else if (b > 0x5000 || b < -0x5000)
            recon_try_attack(e, 3);
    } else if (ev == 0) {
        TObjMotion_advance_motion(e);
        if (!recon_see_or_find(e) || e->target_entity == 0)
            return;
        float v = e->variant_params->speed, r = e->orbit_radius, h = 0.0f;
        long step = e->sub == 0 ? 0 : e->sub == 1 ? e->orbit_speed >> 1 : e->orbit_speed;
        e->orbit_angle += step;
        e->lance_swing += step;
        e->bomb_swing += step;
        TObjEneDD_ST_target_point_from_target(e);
        e->target_pos.x += njSin(e->orbit_angle) * r;
        e->target_pos.y = e->cruise_height;
        e->target_pos.z += njCos(e->orbit_angle) * r;
        TObjEneDD_ST_update_target_direction(e);
        if (e->sub == 0) {
            float k = r * 0.2f;
            if (e->target_distance < k * k) {             // le GC compare bien la distance à un carré
                float w = v * 65536.0f / (r * 6.283184f);
                e->orbit_speed = (long)(entity_rand_float(e) > 0.5f ? -w : w);
                e->sub = 1;
            }
        } else if (e->sub == 1) {
            if (e->target_distance < v)
                e->sub = 2;
        } else {
            h = njSin(e->bob) * 10.0f;
            e->bob += 0x380;
        }
        e->heading = e->target_dir;
        recon_floor(e, enemy_move_slide_update_floor(e, e->heading.x, e->heading.z, v));
        e->fly_y = approach_height(e->fly_y, e->target_pos.y + h);
        recon_keep_above(e);
        e->angle_y = (long)(atan2f(e->target_entity->pos.x - e->pos.x, e->target_entity->pos.z - e->pos.z) * BAMS);
        vcall(e, 95);
        recon_hum(e, SE_FLY_LOOP);
    }
}

// rentrée : il s'efface sur place, la boîte récupère la place et l'identifiant
static void recon_state_return(Recon *e, long ev) {
    if (ev == 4) {
        recon_enter(e, R_FLY, 102);
        e->entity_flags |= 0x1000000;
        ((Fn184b)FADE(e->fade, 2))(&e->fade);             // show
        TParticleCtrl_spawn_counted(&e->pos, 0x79, 0, 15);
    } else if (ev == 3) {
        Recobox *box = recon_box(e);
        if (box == 0)
            e->flags |= 1;
        else if (box->phase == 6)
            TObjEnemy_set_phase(e, 7);
        else if (((RecTest)FADE(e->fade, 4))(&e->fade)) { // fade_out fini
            e->fly_flags |= HIDDEN;
            box_remove_child(box, e, 1);
            e->flags |= 1;
        }
    } else if (ev == 0) {
        TObjMotion_advance_motion(e);
        TObjEneDD_ST_update_target_direction(e);
        vcall(e, 94);
        recon_keep_above(e);
        entity_update_collision_spheres_matrix(e);
        recon_hum(e, SE_FLY_LOOP);
    }
}

static void recon_state_flinch(Recon *e, long ev) {
    switch (ev) {
    case 4:
        recon_enter(e, R_DAMAGE, 102);
        enemy_set_ai_state(e, e->phase);                  // phase où revenir
        reco_play(SE_DAMAGE, &e->pos);
        e->sub = 0;
        break;
    case 3:
        if (!(e->motion_ctrl & 0x10))
            break;
        if (((RecTest)e->vt[2 + 105])(e))
            ((RecFind)e->vt[2 + 109])(e, 200.0f);
        if (e->flinch_return_phase == 2)
            recon_try_attack(e, 2);
        else
            TObjEnemy_set_phase(e, e->flinch_return_phase);
        break;
    case 0: {
        TObjMotion_advance_motion(e);
        e->heading.x = e->velocity.x;
        e->heading.y = 0.0f;
        e->heading.z = e->velocity.z;
        float d = vec3_normalize_xz(&e->heading);
        recon_floor(e, enemy_move_slide_update_floor(e, e->heading.x, e->heading.z, d));
        recon_keep_above(e);
        e->velocity.x *= 0.5f;
        e->velocity.z *= 0.5f;
        vcall(e, 95);
        break;
    }
    case 5:
        TObjEnemy_clear_damage_state(e);
        break;
    }
}

static void recon_state_fall(Recon *e, long ev) {
    if (ev == 4) {
        recon_enter(e, R_DEAD, 102);
        e->fly_flags &= ~ON_FLOOR;
        e->set_entry = 0;
        enemy_award_exp_and_request_drop(e);
        e->sub = 0;
        e->fall = 0.0f;
        e->heading.x = e->velocity.x;
        e->heading.y = 0.0f;
        e->heading.z = e->velocity.z;
        e->slide = vec3_normalize_xz(&e->heading);
        reco_play(SE_FALL, &e->pos);
    } else if (ev == 3) {
        if (e->sub == 3)
            TObjEnemy_set_phase(e, 8);
    } else if (ev == 0) {
        TObjMotion_advance_motion(e);
        if (e->sub < 2) {
            recon_floor(e, enemy_move_slide_update_floor(e, e->heading.x, e->heading.z, e->slide));
            Vec3f p = e->pos;
            p.y = e->fly_y;
            if (entity_find_floor(e, &p, &e->floor_normal))
                e->pos.y = p.y;
            e->fall -= 0.1f;
            e->fly_y += e->fall;
            if (e->fly_y < e->pos.y + 5.0f) {
                e->fly_y = e->pos.y + 5.0f;
                if (e->sub == 0) {                        // un rebond
                    e->sub = 1;
                    e->fall = 1.0f;
                    if (e->heading.x * e->heading.x + e->heading.z * e->heading.z <= 0.3f) {
                        e->heading.x = njSin(e->angle_y) * 0.5f;
                        e->heading.z = njCos(e->angle_y) * 0.5f;
                    }
                } else
                    e->sub = 2;
            }
            e->slide *= 0.98f;
            recon_keep_above(e);
        } else if (e->sub == 2) {                         // éclate
            e->fly_flags |= HIDDEN;
            e->sub = 3;
            reco_explosion(&e->pos);
            reco_play(SE_BURST, &e->pos);
            if (recon_nodes)
                TBreakUpMdl_create(recon_nodes, &recon_break, e->texlist, &e->center, e->angle_y);
        }
    }
}

static void recon_run_phase(Recon *e, long phase, long ev) {
    switch (phase) {
    case 0: recon_state_leave(e, ev); break;
    case 1: recon_state_watch(e, ev); break;
    case 2: recon_state_lance(e, ev); break;
    case 3: recon_state_bomb(e, ev); break;
    case 4: recon_state_orbit(e, ev); break;
    case 5: recon_state_return(e, ev); break;
    case 6: recon_state_flinch(e, ev); break;
    case 7: recon_state_fall(e, ev); break;
    case 8:
        if (ev == 4) {
            Recobox *box = recon_box(e);
            e->fly_flags = HIDDEN;
            if (box)
                box_remove_child(box, e, 0);              // abattu : son identifiant ne resservira pas
        } else if (ev == 3)
            e->flags |= 1;
        break;
    }
}

// ---- bombe ---------------------------------------------------------------------------------------------------
static void recon_drop_bomb(Recon *e) {
    RecMove *mv = (RecMove *)reco_bp[EXT184B_BP_RECON].move;
    RecBomb *b = (RecBomb *)THeap_heap_alloc(obj_heap, sizeof(RecBomb));
    if (b == 0)
        return;
    TObject_ctor(b, e);                                   // enfant du Recon : détruite avec lui, comme sur GC
    b->vt = bomb_vt;
    b->name = bomb_class_name;
    b->size = sizeof(RecBomb);
    b->owner_id = e->entity_id;
    b->state = 0;
    b->angle_y = e->angle_y;
    b->pos = e->pos;
    b->pos.y = e->fly_y;
    b->vel.x = njSin(e->angle_y) * mv->bomb_speed;
    b->vel.y = 0.0f;
    b->vel.z = njCos(e->angle_y) * mv->bomb_speed;
    b->normal.x = 0.0f;
    b->normal.y = 1.0f;
    b->normal.z = 0.0f;
    b->floor_y = e->pos.y;
    b->radius = mv->bomb_radius;
    b->power = mv->bomb_power;
    b->frames = 0;
    b->life = mv->bomb_seconds * 30;
    b->armed = 0;
}

static void *bomb_dtor(RecBomb *b, short del) {
    if (b) {
        b->vt = bomb_vt;
        TObject_dtor(b, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, b);
    }
    return b;
}

static void bomb_fly(RecBomb *b) {
    b->vel.x *= 0.95f;
    b->vel.y -= 0.1f;
    b->vel.z *= 0.95f;
    Vec3f p = b->pos;
    p.x += b->vel.x;
    p.y += b->vel.y;
    p.z += b->vel.z;
    Vec3f f = p;
    RecFloor *g;
    f.y += 10.0f;                                         // comme entity_find_floor, sans tampon
    g = (RecFloor *)csnVecterUnder(&f, 0x15);
    if (g == 0) {
        b->state = 3;
        b->pos = p;
        return;
    }
    b->floor_y = g->poly->point.y;
    b->normal = g->poly->normal;
    if (p.y > b->floor_y) {
        if (csnVector(&b->pos, &p, 0x100)) {              // décor
            b->state = 3;
            return;
        }
    } else {
        p.y = b->floor_y;
        if (b->state == 0) {
            b->vel.y *= -0.5f;
            b->state = 1;
        } else
            b->state = 2;
    }
    b->pos = p;
}

static void bomb_run_task(RecBomb *b) {
    Recon *owner = (Recon *)get_entity_by_id(b->owner_id);
    long i;
    if (owner == 0 || owner->name != recon_class_name) {
        b->flags |= 1;
        return;
    }
    b->frames++;
    if (b->frames > b->life || owner->phase == 7 || owner->phase == 8)
        b->state = 3;
    if (b->state < 2)
        bomb_fly(b);
    else if (b->state == 2) {                             // posée : attend un joueur au contact
        b->armed = 1;
        for (i = 0; i < num_players; i++) {
            RecObj *t = reco_player(i);
            if (t && t->spheres) {
                float r = t->spheres->r0 + 1.0f;
                if (vec3_dist_sq_xz(&t->center, &b->pos) <= r * r)
                    b->state = 3;
            }
        }
    } else {
        reco_play(SE_BOMB, &b->pos);
        reco_explosion(&b->pos);
        if (b->armed)                                     // explosée en vol, la bombe du GC ne blesse pas
            for (i = 0; i < num_players; i++) {
                RecObj *t = reco_player(i);
                if (t && vec3_dist_sq_xz(&t->center, &b->pos) <= b->radius * b->radius)
                    reco_strike(t, owner, b->power, 7.0f);
            }
        b->flags |= 1;
    }
}

static void bomb_render(RecBomb *b) {
    BmlEntry *m;
    if (reco_model == 0)
        return;
    m = &reco_model->entry[MDL_BOMB];
    if (m->object == 0)
        return;
    Vec3f p = b->pos;
    p.y += 2.0f;
    njSetTexture(m->texlist);
    njPushMatrixEx();
    njTranslateEx(&p);
    njRotateY(0, b->angle_y);
    njCnkSimpleDrawObject(m->object);
    njPopMatrixEx();
    float h = b->pos.y - b->floor_y;
    h = h < 0.0f ? 0.0f : h > 40.0f ? 40.0f : h;
    Vec3f s;
    s.x = (1.0f - h * 0.025f) * 0.65f + 0.1f;             // l'ombre rétrécit avec la hauteur
    s.y = 1.0f;
    s.z = s.x;
    p.y = b->floor_y;
    draw_ground_shadow_at(&p, &b->normal, 0, &s);
}

}
