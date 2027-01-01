// Phase 167, lot B (docs/dc/278-mericarol.md) : Mericarol / Merikle / Mericus (type 0xD6) de PSO Ep1&2
// GameCube sur le DC.
//
// Réécriture DC de TObjEneBm9Mericarol (GC 802CDC80..802D0AE0), de sa bombe (802D0AE0..802D124C), de sa
// malédiction (802D124C..802D1418) et de son gaz (TTecKafun, 802A8E1C), d'après le comportement lu dans
// PsoV3.dol. Aucun code GC recopié : les phases sont écrites avec les fonctions DC de TObjEneDD_ST et les
// formes de la fleur DC (decomp/tests/mwshc/units/TObjEneRe2Flower.cpp : même parent, même bombe, même
// malédiction).
//
// Objet : TObjEneDD_ST (0x3DC) + champs propres (include/mericarol.h), 0x460 octets.
// Vtable : copie de celle de TObjEneDD_ST (8C26DB1C, 2 + 110 mots) faite au chargement ; slots propres :
// 0..2, 13 nom, 37, 69..71, 93 phases, 94 hauteur des sphères, 110 et 111 mode édition.
// Phases : 0 début, 1 apparition, 2 repos, 3 poursuite du regard, 4 crachat de bombe, 5 griffes, 6 charge,
// 7 malédiction (PT à 0), 8 rire (bombe au but, gaz retenu), 9 gaz (mort subite), 10 recul, 11 mort, 12 fin.
// Placement : param1 + 0,5 chance de charger après un coup ; param2 + 3 vitesse de charge ; param3 + 0,1
// chance de gaz au contact ; param6 0 Mericarol, 1 Merikle, 2 Mericus, autre : tirage 80 / 10 / 10 %.
// @flags -O4
// @bml167b bm_ene_bm9_s_mericarol.bml bm_ene_bm9_s_mericarol_low.bml zone167b_meri.bml
// @se167b 0x0003B211 0x0003A80A 0x0003A809 0x0003AD0F 0x0003AA0B 0x0003AA0C 0x0003A808 0x0003AD0E 0x0003A40D 0x0003A307 0x0003A810
#include "include/enemy167b.h"
#include "include/mericarol.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04;                                       // 8C45C994
extern unsigned long difficulty;                          // 8C480EC0
extern long num_players;                                  // 8C478374
extern MeriObj *entity_list[];                            // 8C477D40
extern MeriObj *collision_hit_list[16];                   // 8C478380
extern MeriCamera *camera_ctrl;                           // 8C47F980
extern unsigned long *particle_entries;                   // 8C47FC00 (0x98 octets par entrée)
extern unsigned long _nj_control_3d_flag_;                // 8C58C910
extern unsigned long saved_nj_control_3d_flag;            // 8C480060
extern float online_view_far;                             // 8C2900F4
extern float online_view_near;                            // 8C2900F8
extern void *TObjEneDD_ST_vtable[];                       // 8C26DB1C (2 + 110 mots)
extern void *TObjEneDD_Damage_vtable[];                   // 8C273CF4 (2 + 18 mots)
extern void *TTecTargetPointBase_vtable[];                // 8C271314 (2 + 7 mots)
extern void *TObject_vtable[];                            // 8C26CAA4 (2 + 5 mots)
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C994 tl_04
// @sym 8C480EC0 difficulty
// @sym 8C478374 num_players
// @sym 8C477D40 entity_list
// @sym 8C478380 collision_hit_list
// @sym 8C47F980 camera_ctrl
// @sym 8C47FC00 particle_entries
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C480060 saved_nj_control_3d_flag
// @sym 8C2900F4 online_view_far
// @sym 8C2900F8 online_view_near
// @sym 8C26DB1C TObjEneDD_ST_vtable
// @sym 8C273CF4 TObjEneDD_Damage_vtable
// @sym 8C271314 TTecTargetPointBase_vtable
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
void *TObjColli_ctor(void *o, void *parent);                          // 8C052214
// @sym 8C052214 TObjColli_ctor
void *TObjColli_dtor(void *o, short del);                             // 8C052284
// @sym 8C052284 TObjColli_dtor
void *TObjEneDD_ST_ctor(void *o, void *parent);                       // 8C05C01C
// @sym 8C05C01C TObjEneDD_ST_ctor
void *TObjEneDD_ST_dtor(void *o, short del);                          // 8C05C0E0
// @sym 8C05C0E0 TObjEneDD_ST_dtor
void *TObjEneDD_Damage_ctor(void *o, void *parent, void *owner);      // 8C0F37C4
// @sym 8C0F37C4 TObjEneDD_Damage_ctor
void *TObjEneDD_Damage_dtor(void *o, short del);                      // 8C0F3868
// @sym 8C0F3868 TObjEneDD_Damage_dtor
void *TTecTargetPointBase_ctor2(void *t, void *owner, Vec3f *p, long level);// 8C0AD9C4
// @sym 8C0AD9C4 TTecTargetPointBase_ctor2
void tech_area_apply_to_targets(void *t);                             // 8C0ADDB8
// @sym 8C0ADDB8 tech_area_apply_to_targets
void *TMaterialFadeAdditive_ctor(MeriFade *f);                        // 8C114B30
// @sym 8C114B30 TMaterialFadeAdditive_ctor
void *TMaterialFadeAdditive_dtor(MeriFade *f, short del);             // 8C114B58
// @sym 8C114B58 TMaterialFadeAdditive_dtor
void *TMaterialFadeAlpha_ctor(MeriFade *f);                           // 8C1783F4
// @sym 8C1783F4 TMaterialFadeAlpha_ctor
void *TMaterialFadeAlpha_dtor(MeriFade *f, short del);                // 8C178424
// @sym 8C178424 TMaterialFadeAlpha_dtor
void camera_fade_update(MeriFade *f);                                 // 8C178490
// @sym 8C178490 camera_fade_update
long camera_fade_check(MeriFade *f, Vec3f *p);                        // 8C1784E0
// @sym 8C1784E0 camera_fade_check
void enemy_fade_start_appear(MeriFade *f);                            // 8C114B94
// @sym 8C114B94 enemy_fade_start_appear
void enemy_play_emerge_effect(Vec3f *p);                              // 8C1088C4
// @sym 8C1088C4 enemy_play_emerge_effect
void enemy_tint_proxy_init(void);                                     // 8C0C798C
// @sym 8C0C798C enemy_tint_proxy_init
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);// 8C03D954
// @sym 8C03D954 TBinModel_load_bml
void TBinModel_release(void *m, long a);                              // 8C03DF84
// @sym 8C03DF84 TBinModel_release
MeriPointTable *motion_point_table_init(MeriPointTable *t, long channels, float a, float b, float step);// 8C11926C
// @sym 8C11926C motion_point_table_init
void *motion_point_table_dtor(MeriPointTable *t, short del);          // 8C119324
// @sym 8C119324 motion_point_table_dtor
void motion_point_table_fill_nodes(MeriPointTable *t, NjObject *o, void *motion, long n0, long n1);// 8C119410
// @sym 8C119410 motion_point_table_fill_nodes
Vec3f *motion_point_table_get_frame(MeriPointTable *t, float f);      // 8C119558
// @sym 8C119558 motion_point_table_get_frame
MeriObj *TAttackTrace_Polygon_create(unsigned long c0, unsigned long c1);// 8C108A60
// @sym 8C108A60 TAttackTrace_Polygon_create
void *TParticleCtrl_ctor4(void *c, Vec3f *p, const long *ang, const void *entry, long mode, long delay, long limit, long own, unsigned short flags);// 8C0A74D4
// @sym 8C0A74D4 TParticleCtrl_ctor4
void *TParticleCtrl_spawn_once(Vec3f *p, long id);                    // 8C0A7AE0
// @sym 8C0A7AE0 TParticleCtrl_spawn_once
void TParticleCtrl_suppress_emission(void *c);                        // 8C0A75E0
// @sym 8C0A75E0 TParticleCtrl_suppress_emission
void TParticleCtrl_set_position(void *c, Vec3f *p);                   // 8C0A796C
// @sym 8C0A796C TParticleCtrl_set_position

void TObjEnemy_call_init_from_enemy_entry(void *e, void *rec);        // 8C05A388
// @sym 8C05A388 TObjEnemy_call_init_from_enemy_entry
void TObjEnemy_init_position(void *e);                                // 8C059FD0
// @sym 8C059FD0 TObjEnemy_init_position
void TObjEnemy_setup_collision_spheres(void *e, MeriSphere *s, long n);// 8C05B2BC
// @sym 8C05B2BC TObjEnemy_setup_collision_spheres
void TObjEnemy_init_battle_params(void *e, void *s, void *a, void *r);// 8C05BCAC
// @sym 8C05BCAC TObjEnemy_init_battle_params
void TObjEnemy_set_drop_rt_index(void *e, long i);                    // 8C05BC88
// @sym 8C05BC88 TObjEnemy_set_drop_rt_index
void TObjEnemy_set_phase(void *e, long phase);                        // 8C05A200
// @sym 8C05A200 TObjEnemy_set_phase
void TObjEnemy_clear_damage_state(void *e);                           // 8C05A480
// @sym 8C05A480 TObjEnemy_clear_damage_state
void entity_set_attribute_abeast(void *e);                            // 8C05B9D4
// @sym 8C05B9D4 entity_set_attribute_abeast
void *entity_alloc_collision_spheres(void *e, MeriSphere *s, long n); // 8C0523F4
// @sym 8C0523F4 entity_alloc_collision_spheres
void entity_free_collision_spheres(void *e);                          // 8C052480
// @sym 8C052480 entity_free_collision_spheres
void entity_update_collision_spheres_matrix(void *e);                 // 8C05B448
// @sym 8C05B448 entity_update_collision_spheres_matrix
void entity_collide_with_players(void *e);                            // 8C0524FC
// @sym 8C0524FC entity_collide_with_players
void entity_collide_with_objects(void *e);                            // 8C0526D8
// @sym 8C0526D8 entity_collide_with_objects
void entity_flag_overlap_with_players(void *e);                       // 8C0528A4
// @sym 8C0528A4 entity_flag_overlap_with_players
void collision_hit_list_clear(void);                                  // 8C0540C0
// @sym 8C0540C0 collision_hit_list_clear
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
void TObjEneDD_ST_set_target_id(void *e, unsigned short id);          // 8C05C1F4
// @sym 8C05C1F4 TObjEneDD_ST_set_target_id
void TObjEneDD_ST_clear_target(void *e);                              // 8C05C284
// @sym 8C05C284 TObjEneDD_ST_clear_target
unsigned short find_nearest_visible_living_player(void *e, float r);  // 8C05A5A8
// @sym 8C05A5A8 find_nearest_visible_living_player
unsigned short find_nearest_visible_enemy_in_radius(void *e, float r);// 8C05A834
// @sym 8C05A834 find_nearest_visible_enemy_in_radius
long entity_is_alive(void *e);                                        // 8C05B638
// @sym 8C05B638 entity_is_alive
long entity_is_active_target(void *e);                                // 8C05B5B4
// @sym 8C05B5B4 entity_is_active_target
MeriObj *get_entity_by_id(unsigned short id);                         // 8C0540E0
// @sym 8C0540E0 get_entity_by_id
void enemy_set_ai_state(void *e, long s);                             // 8C05A254
// @sym 8C05A254 enemy_set_ai_state
void enemy_on_defeated(void *e);                                      // 8C05A4F0
// @sym 8C05A4F0 enemy_on_defeated
void enemy_enable_obstacle_probe(void *e);                            // 8C05B2A4
// @sym 8C05B2A4 enemy_enable_obstacle_probe
void enemy_disable_obstacle_probe(void *e);                           // 8C05B2B0
// @sym 8C05B2B0 enemy_disable_obstacle_probe
void *enemy_probe_obstacle_ahead(void *e, float dx, float dz, float d);// 8C05A840
// @sym 8C05A840 enemy_probe_obstacle_ahead
void *enemy_move_probe_to_wall_snap_floor(void *e, float x, float z, float k);// 8C05AFCC
// @sym 8C05AFCC enemy_move_probe_to_wall_snap_floor
long enemy_is_blocked_for(void *e, long n);                           // 8C05B284
// @sym 8C05B284 enemy_is_blocked_for
void enemy_death_effect_e5_on_floor(Vec3f *p, long a);                // 8C10875C
// @sym 8C10875C enemy_death_effect_e5_on_floor
void TDeadSpot_create_type1_medium(Vec3f *p, long a);                 // 8C10859C
// @sym 8C10859C TDeadSpot_create_type1_medium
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
MeriFloor *csnVecterUnder(Vec3f *p, long mask);                       // 8C011290
// @sym 8C011290 csnVecterUnder
MeriFloor *csnVectorUnder(Vec3f *p, void *cells, long mask);          // 8C011308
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
void vec3_normalize_safe(Vec3f *v);                                   // 8C04209C
// @sym 8C04209C vec3_normalize_safe
float njScalor(Vec3f *v);                                             // 8C38B3C0
// @sym 8C38B3C0 njScalor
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
void njUnitMatrix(void *m);                                           // 8C388504
// @sym 8C388504 njUnitMatrix
void njTranslateEx(Vec3f *v);                                         // 8C38F980
// @sym 8C38F980 njTranslateEx
void njRotateY(void *m, long a);                                      // 8C38AED0
// @sym 8C38AED0 njRotateY
void njCalcPoint(void *m, Vec3f *v, Vec3f *out);                      // 8C3CB1C0
// @sym 8C3CB1C0 njCalcPoint
void njSetTexture(void *texlist);                                     // 8C38F718
// @sym 8C38F718 njSetTexture
void njCnkSimpleDrawObject(NjObject *o);                              // 8C3B7656
// @sym 8C3B7656 njCnkSimpleDrawObject

// ---- données propres ---------------------------------------------------------------------------
static const char meri_class_name[] = "TObjEneBm9Mericarol";
static const char meri_bomb_name[] = "TObjEneBm9Mericarol_Bomb";
static const char meri_curse_name[] = "TObjEneBm9Mericarol_EffCurse3";
static const char meri_gas_name[] = "TTecKafun";
static const char *const meri_names[3] = { "Mericarol", "Merikle", "Mericus" };
// ordre du BML GC (descripteurs 804E2538 et 804E2574 : 1 modèle, 8 motions) ; l'outil donne au modèle allégé
// (lo_bm9_s_meri_body.nj) le nom du modèle plein
static const char *const meri_model_names[1] = { "bm9_s_meri_body.nj" };
static const char *const meri_motion_names[8] = {
    "atack_bm9_s_meri_body.njm", "damage_bm9_s_meri_body.njm", "dead_bm9_s_meri_body.njm",
    "fire_bm9_s_meri_body.njm", "laugh_bm9_s_meri_body.njm", "wait_bm9_s_meri_body.njm",
    "wait2_bm9_s_meri_body.njm", "wake_bm9_s_meri_body.njm" };
static const BmlDesc167b meri_bml = { "zone167b_meri.bml", meri_model_names, meri_motion_names, 1, 8 };

// table de motions GC 804E2584 (kind : moitié basse = mode, 1 boucle, 2 suite, 3 arrêt ; haute = suite)
enum { M_SPIT = 0, M_WALK = 1, M_IDLE = 2, M_READY = 3, M_WAKE = 4, M_DAMAGE = 5, M_DEAD = 6, M_LAUGH = 7, M_CLAW = 8 };
static MeriMotionDef meri_motions[9] = {
    { 3, 3, 0.6f, 0 }, { 1, 5, 1.0f, 0 }, { 1, 6, 0.5f, 0 }, { 1, 5, 0.5f, 0 }, { 0x00030002, 7, 0.7f, 0 },
    { 3, 1, 0.8f, 0 }, { 3, 2, 0.5f, 0 }, { 1, 4, 0.6f, 0 }, { 1, 0, 0.7f, 0 },
};
// sphères GC 804E24B4 (corps, rayon 25, 0x8003) et 804E24E0 (griffes, rayon 50, 0x9D03) ; DC : bits >= 0x100
// décalés d'un rang (0x8003 -> 0x10003, 0x9D03 -> 0x13A03)
static MeriSphere meri_body_sphere = { { 0.0f, 0.0f, 0.0f }, 25.0f, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f };
static MeriSphere meri_claw_sphere = { { 0.0f, 0.0f, 0.0f }, 50.0f, 0.0f, 0, 0x13A03, { 0.0f, 0.0f, 0.0f }, 0.0f };
// paramètres de variante GC 804E2498 (rayon de recherche 225, rotation 0x200)
struct MeriVariant { float search_radius; float f_04; long turn; long f_0C[4]; };
static MeriVariant meri_variant = { 225.0f, 0.0f, 0x200, { 0, 0, 0, 0 } };
static const unsigned long meri_trace_color[3] = { 0xFFFD42E3, 0xFF39374B, 0xFFDEFB46 };    // GC 80472050
// table de rareté DC des trois Evil Shark (GC 0x38, 0x39, 0x3A : hors de la table DC 8C2EE5A0)
static const long meri_drop_rt[3] = { 0x38, 0x39, 0x3A };          // GC (phase 202 : tables Ep2)
// entrées de particules DC de remplacement (sans la table GC) : bombe et malédiction de la fleur, spores
static const long meri_dc_ptcl[EXT167B_PTCL_N] = { 0xD0, 0xD0, 0xD0, 0xD0, 0xD3, 0xD3, 0xDE };
enum { P_BOMB = 0x207, P_TRAIL_RED = 0x208, P_TRAIL_YELLOW = 0x209, P_TRAIL_BLUE = 0x20A, P_GAS1 = 0x20B,
       P_GAS2 = 0x20C, P_CURSE = 0x20D };

#define SE_STEP (EXT167B_SE + 0)                    // GC 0x3B211 : pas de la charge
#define SE_GAS (EXT167B_SE + 1)                     // GC 0x3A80A : gaz lâché
#define SE_GAS_CHARGE (EXT167B_SE + 2)              // GC 0x3A809 : gaz en charge
#define SE_LAUGH (EXT167B_SE + 3)                   // GC 0x3AD0F
#define SE_DEATH (EXT167B_SE + 4)                   // GC 0x3AA0B
#define SE_DAMAGE (EXT167B_SE + 5)                  // GC 0x3AA0C
#define SE_CURSE (EXT167B_SE + 6)                   // GC 0x3A808
#define SE_WAKE (EXT167B_SE + 7)                    // GC 0x3AD0E : réveil, départ de charge
#define SE_CLAW (EXT167B_SE + 8)                    // GC 0x3A40D
#define SE_SPIT (EXT167B_SE + 9)                    // GC 0x3A307
#define SE_BREATH (EXT167B_SE + 10)                 // GC 0x3A810 : entretenu à chaque image

#define F_LAUGH 2
#define F_FADING 8
#define F_TARGET 0x10
#define F_FIRM 0x20
#define MERI_VT 112
#define PLAYER_HIT 0x100000                         // bits de contact DC des sphères : joueur, objet
#define OBJECT_HIT 0x400000
#define KIND_CONFUSE 0x12                           // receive_attack (8C047E80) : confusion
#define KIND_DEATH 5                                // mort subite

static BinModel *meri_model;
static MeriPointTable *meri_claw_points[2];         // pointes des griffes (nœuds 0x20/0x21 et 0x2A/0x2B)
static MeriPointTable *meri_mouth_point;            // nœud 0x43 à l'image 10 du crachat
static Bp167b meri_bp[3];
static void *meri_vt[2 + MERI_VT];
static void *meri_bomb_vt[2 + 18];
static void *meri_curse_vt[2 + 5];
static void *meri_gas_vt[2 + 7];

typedef long (*MeriTest)(void *);
typedef long (*MeriView2)(void *, float, float);
typedef long (*MeriView3)(void *, float, float, float);
typedef long (*MeriAct)(void *, void *, float);
typedef float (*MeriRecv)(void *, void *, MeriSphere *, MeriHit);
typedef void (*MeriTrace)(void *, Vec3f *, Vec3f *);
typedef void (*MeriBombHit)(void *, MeriObj *, MeriPush *, MeriHit *);
#define FADE(f, n) ((f).vt[2 + (n)])

static void *meri_dtor(Meri *e, short del);
static void meri_run_task(Meri *e);
static void meri_render(Meri *e);
static const char *meri_get_name(Meri *e) { return meri_names[e->variant]; }
static void meri_nothing(void *e) {}
static void meri_on_hit(Meri *e);
static void meri_on_death(Meri *e);
static void meri_run_phase(Meri *e, long phase, long ev);
static void meri_update_spheres(Meri *e) { e->spheres->local.y = e->center.y - e->pos.y; }
static void meri_render_edit_mode(Meri *e);
static void *meri_bomb_dtor(MeriBomb *b, short del);
static void meri_bomb_run_task(MeriBomb *b);
static void meri_bomb_render(MeriBomb *b);
static void *meri_curse_dtor(MeriCurse *c, short del);
static void meri_curse_run_task(MeriCurse *c);
static void meri_gas_run_task(MeriGas *t);
static void meri_gas_on_hit_target(MeriGas *t, MeriObj *target);

// ---- chargement --------------------------------------------------------------------------------
static MeriPointTable *meri_points(float a, float b, float step, long motion, long n0, long n1) {
    MeriPointTable *t = (MeriPointTable *)syMalloc_wrap(sizeof(MeriPointTable));
    if (t) {
        motion_point_table_init(t, 2, a, b, step);
        motion_point_table_fill_nodes(t, meri_model->entry[0].object, meri_model->motion[motion].motion, n0, n1);
    }
    return t;
}

static void meri_free_points(MeriPointTable **t) {
    if (*t) {
        motion_point_table_dtor(*t, 1);
        *t = 0;
    }
}

void ext167b_mericarol_load_assets(void) {
    long i;
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m)
        TBinModel_load_bml(m, 1, &meri_bml, 0, 0, 0);
    meri_model = m;
    if (m && (m->entry == 0 || m->motion == 0 || m->entry[0].object == 0)) {
        TBinModel_release(m, 1);                  // fichier absent ou illisible : pas de Mericarol
        meri_model = 0;
    }
    if (meri_model == 0)
        return;
    for (i = 0; i < 3; i++)
        ext167b_bp_get(i, &meri_bp[i]);
    enemy_tint_proxy_init();
    meri_claw_points[0] = meri_points(0.0f, 20.0f, 0.7f, 0, 0x20, 0x21);
    meri_claw_points[1] = meri_points(0.0f, 20.0f, 0.7f, 0, 0x2A, 0x2B);
    // Le GC lit la matrice du nœud 0x43 dans son tampon partagé ; celui du DC (8C42D664) n'a que 100 matrices
    // et le modèle a 102 nœuds : il déborderait. Le point est calculé ici une fois pour toutes.
    meri_mouth_point = meri_points(10.0f, 10.0f, 1.0f, 3, 0x43, 0x43);
    for (i = 0; i < 2 + 110; i++)
        meri_vt[i] = TObjEneDD_ST_vtable[i];
    meri_vt[2 + 0] = (void *)meri_dtor;
    meri_vt[2 + 1] = (void *)meri_run_task;
    meri_vt[2 + 2] = (void *)meri_render;
    meri_vt[2 + 13] = (void *)meri_get_name;              // GC 10
    meri_vt[2 + 37] = (void *)meri_nothing;               // search_target (GC 26)
    meri_vt[2 + 56] = (void *)meri_nothing;               // insensible à la confusion, comme la GC (bit 0x10 de l'attribut, testé par inflict_confusion ; phase 498)
    meri_vt[2 + 69] = (void *)meri_nothing;               // on_miss (GC 59)
    meri_vt[2 + 70] = (void *)meri_on_hit;                // GC 60
    meri_vt[2 + 71] = (void *)meri_on_death;              // GC 61
    meri_vt[2 + 93] = (void *)meri_run_phase;             // GC 85 (nul dans la vtable DC du parent)
    meri_vt[2 + 94] = (void *)meri_update_spheres;        // GC 86
    meri_vt[2 + 110] = (void *)meri_nothing;              // GC 103 (vide)
    meri_vt[2 + 111] = (void *)meri_render_edit_mode;     // GC 104
    for (i = 0; i < 2 + 18; i++)
        meri_bomb_vt[i] = TObjEneDD_Damage_vtable[i];
    meri_bomb_vt[2 + 0] = (void *)meri_bomb_dtor;
    meri_bomb_vt[2 + 1] = (void *)meri_bomb_run_task;
    meri_bomb_vt[2 + 2] = (void *)meri_bomb_render;
    for (i = 0; i < 2 + 5; i++)
        meri_curse_vt[i] = TObject_vtable[i];
    meri_curse_vt[2 + 0] = (void *)meri_curse_dtor;
    meri_curse_vt[2 + 1] = (void *)meri_curse_run_task;
    for (i = 0; i < 2 + 7; i++)
        meri_gas_vt[i] = TTecTargetPointBase_vtable[i];
    meri_gas_vt[2 + 1] = (void *)meri_gas_run_task;
    meri_gas_vt[2 + 2] = (void *)meri_nothing;
    meri_gas_vt[2 + 5] = (void *)meri_gas_on_hit_target;
}

void ext167b_mericarol_release_assets(void) {
    meri_free_points(&meri_claw_points[0]);
    meri_free_points(&meri_claw_points[1]);
    meri_free_points(&meri_mouth_point);
    if (meri_model) {
        TBinModel_release(meri_model, 1);
        meri_model = 0;
    }
}

// ---- fonctions d'appui -------------------------------------------------------------------------
static void meri_select_variant(Meri *e) {
    e->variant = e->entry_param6;
    if (e->variant < 0 || e->variant > 2) {
        float r = entity_rand_float(e);
        e->variant = r <= 0.8f ? 0 : r <= 0.9f ? 1 : 2;
    }
    e->charge_chance = e->entry_param1 + 0.5f;
    e->dash_speed = e->entry_param2 + 3.0f;
    if (e->dash_speed < 1.0f)
        e->dash_speed = 1.0f;
    e->gas_chance = e->entry_param3 + 0.1f;
}

static MeriMove *meri_move(Meri *e) { return (MeriMove *)meri_bp[e->variant].move; }

static void meri_update_center(Meri *e) {
    e->center = e->pos;
    e->center.y += 20.0f;
    e->effect_pos = e->center;
}

static void meri_vt_call(Meri *e, long n) { ((Fn167b)e->vt[2 + n])(e); }
static void meri_targetable(Meri *e) { meri_vt_call(e, 102); }
static void meri_untargetable(Meri *e) { meri_vt_call(e, 101); }
static void meri_collisions(Meri *e) { meri_vt_call(e, 95); }
static void meri_land(Meri *e) {                          // GC 100 puis 86
    meri_vt_call(e, 108);
    meri_vt_call(e, 94);
}

static void meri_play(Meri *e, long id) { snd_play_se_at_pos(id, &e->pos, 0, 0); }
static void meri_breathe(Meri *e) { snd_play_se_for_owner(SE_BREATH, e, &e->pos, 0, 0); }
static long meri_motion_done(Meri *e) { return (e->motion_ctrl & 0x10) != 0; }

static void meri_aim(Meri *e) {
    if (e->target_entity)
        TObjEneDD_ST_target_point_from_target(e);
    TObjEneDD_ST_update_target_direction(e);
}

static void meri_turn(Meri *e) {
    e->wanted_angle = (long)(atan2f(e->target_dir.x, e->target_dir.z) * 65536.0f / 6.283184f);
    e->angle_y = (short)angle_approach(e->angle_y, e->wanted_angle, ((MeriVariant *)e->variant_params)->turn);
}

static void meri_face_target(Meri *e) {
    meri_aim(e);
    meri_turn(e);
}

// point d'une table (repère du modèle) posé sur l'ennemi
static void meri_place(Meri *e, Vec3f *in, Vec3f *out, long n) {
    njPushMatrixEx();
    njUnitMatrix(0);
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    for (long i = 0; i < n; i++)
        njCalcPoint(0, &in[i], &out[i]);
    njPopMatrixEx();
}

static long meri_laugh_requested(Meri *e) {
    if (e->meri_flags & F_LAUGH) {
        TObjEnemy_set_phase(e, 8);
        return 1;
    }
    return 0;
}

static long meri_level(Meri *e) {
    if (e->stats == 0)
        return 0;
    long lv = *(long *)(e->stats + 0x18);
    long max = difficulty == 3 ? 29 : 14;
    return lv < 0 ? 0 : lv > max ? max : lv;
}

// particule GC 0x207..0x20D : entrée de la table générée, sinon entrée DC voisine (le DC n'a que 512 entrées)
static void *meri_particle(Vec3f *p, const long *ang, long id, long mode, long flags) {
    static const long none[3] = { 0, 0, 0 };
    long k = id - EXT167B_PTCL_FIRST;
    const unsigned long *t = ext167b_ptcl_table;
    if (t)
        t += k * EXT167B_PTCL_WORDS;
    else
        t = particle_entries + meri_dc_ptcl[k] * EXT167B_PTCL_WORDS;
    void *c = THeap_heap_alloc(obj_heap, 0x68);
    if (c)
        TParticleCtrl_ctor4(c, p, ang ? ang : none, t, mode, 0, 0, 0, (unsigned short)flags);
    return c;
}

static void meri_drop(void **o) {                         // fin demandée d'un objet possédé
    if (*o) {
        ((MeriObj *)*o)->flags |= 1;
        *o = 0;
    }
}

// ---- création ----------------------------------------------------------------------------------
void *ext167b_mericarol_create(void *rec) {
    if (meri_model == 0)
        return 0;
    Meri *e = (Meri *)THeap_heap_alloc(obj_heap, sizeof(Meri));
    if (e == 0)
        return 0;
    TObjEneDD_ST_ctor(e, tl_04);
    e->vt = meri_vt;
    TMaterialFadeAlpha_ctor(&e->camera_fade);
    TMaterialFadeAdditive_ctor(&e->fade);
    e->name = meri_class_name;
    e->size = sizeof(Meri);
    TObjEnemy_call_init_from_enemy_entry(e, rec);
    meri_select_variant(e);
    e->meri_flags = 0;
    TObjEnemy_init_position(e);
    e->model = meri_model->entry[0].object;
    e->texlist = meri_model->entry[0].texlist;
    TObjEnemy_setup_collision_spheres(e, &meri_body_sphere, 1);
    e->motion_table = meri_motions;
    e->motion_list = meri_model->motion;
    e->motion_index = M_IDLE;
    TObjMotion_set_motion(e, e->motion_index);
    Bp167b *bp = &meri_bp[e->variant];
    TObjEnemy_init_battle_params(e, bp->stats, bp->attack, bp->resist);
    e->traces[0] = TAttackTrace_Polygon_create(0xA0303030, meri_trace_color[e->variant]);
    e->traces[1] = TAttackTrace_Polygon_create(0xA0303030, meri_trace_color[e->variant]);
    entity_set_attribute_abeast(e);                       // GC 0x12 : 0x10 n'existe pas sur DC
    e->variant_params = &meri_variant;
    TObjEnemy_set_drop_rt_index(e, meri_drop_rt[e->variant]);
    e->wall_margin = 5.0f;
    TObjEneDD_ST_init_retarget_interval(e, 30);
    TObjEneDD_ST_init_los_check_interval(e, 30);
    e->retarget_count = 0;
    e->mouth = e->pos;
    ((Fn167b)FADE(e->fade, 3))(&e->fade);                 // hide
    e->probe = (MeriObj *)THeap_heap_alloc(obj_heap, 0xE4);
    if (e->probe) {
        TObjColli_ctor(e->probe, 0);
        entity_alloc_collision_spheres(e->probe, &meri_claw_sphere, 1);
    }
    e->step = 0;
    e->timer = 0;
    e->timer2 = 0;
    e->wanted_angle = 0;
    e->fa = 0.0f;
    e->travelled = 0.0f;
    e->hit_players = 0;
    meri_update_center(e);
    meri_update_spheres(e);
    entity_update_collision_spheres_matrix(e);
    e->phase = 0;
    meri_run_phase(e, e->phase, 4);
    e->motion_ctrl &= ~1;
    return e;
}

static void *meri_dtor(Meri *e, short del) {
    if (e) {
        e->vt = meri_vt;
        meri_drop((void **)&e->traces[0]);
        meri_drop((void **)&e->traces[1]);
        if (e->probe) {
            entity_free_collision_spheres(e->probe);
            TObjColli_dtor(e->probe, 1);
            e->probe = 0;
        }
        entity_free_collision_spheres(e);
        TMaterialFadeAdditive_dtor(&e->fade, -1);
        TMaterialFadeAlpha_dtor(&e->camera_fade, -1);
        TObjEneDD_ST_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

// ---- slots simples -----------------------------------------------------------------------------
static void meri_on_hit(Meri *e) {
    if (e->phase != 10) {
        if (e->meri_flags & F_FIRM)
            TObjEnemy_clear_damage_state(e);
        else
            TObjEnemy_set_phase(e, 10);
    }
}

static void meri_on_death(Meri *e) {
    if (e->phase != 11 && e->phase != 12)
        TObjEnemy_set_phase(e, 11);
}

static void meri_run_task(Meri *e) {
    if (is_edit_mode()) {
        meri_vt_call(e, 110);
        return;
    }
    if (e->target_entity)
        e->meri_flags |= F_TARGET;
    else
        e->meri_flags &= ~F_TARGET;
    if (((FnL167b)e->vt[2 + 89])(e) == 4) {               // immobilisé
        if (e->phase == 0 || e->phase == 1) {
            ((Fn167b)FADE(e->fade, 2))(&e->fade);         // show
            TObjEnemy_set_phase(e, 2);
        }
    } else
        meri_vt_call(e, 91);                              // update_phase
    meri_update_center(e);
    LockOn_offer_object_as_target_wrap(e);
    meri_vt_call(e, 106);                                 // repère radar
}

// ---- bombe (GC 802D1014) -------------------------------------------------------------------------
static void meri_spawn_bomb(Meri *e) {
    MeriMove *mv = meri_move(e);
    if (meri_mouth_point)
        meri_place(e, meri_mouth_point->points, &e->mouth, 1);
    else
        e->mouth = e->center;
    float r = entity_rand_float(e);
    MeriBomb *b = (MeriBomb *)THeap_heap_alloc(obj_heap, sizeof(MeriBomb));
    if (b == 0)
        return;
    TObjEneDD_Damage_ctor(b, e, e);
    b->vt = meri_bomb_vt;
    b->name = meri_bomb_name;
    b->size = sizeof(MeriBomb);
    b->confuse = 0;
    if (difficulty == 3)
        b->hit.kind = KIND_DEATH;                         // Ultime : mort subite
    else if (e->variant == 1)
        b->hit.kind = 2;                                  // Merikle : glace
    else if (e->variant == 2)
        b->hit.kind = 3;                                  // Mericus : foudre
    else {
        b->hit.kind = 0;
        b->confuse = r <= (float)mv->confuse_percent / 100.0f;
    }
    b->hit.power = mv->bomb_power;
    b->trail_id = e->variant == 1 ? P_TRAIL_BLUE : e->variant == 2 ? P_TRAIL_YELLOW : P_TRAIL_RED;
    b->spheres->r0 = 2.0f;
    b->owner_id = e->entity_id;
    b->at = e->mouth;
    b->pos = e->mouth;
    b->normal.x = 0.0f;
    b->normal.y = 0.0f;
    b->normal.z = 0.0f;
    Vec3f d = e->target_entity ? e->target_entity->pos : e->target_pos;
    d.x -= b->at.x;
    d.y = d.y - b->at.y + 12.0f;
    d.z -= b->at.z;
    float len = njScalor(&d);
    if (len != 0.0f) {
        d.x /= len;
        d.y /= len;
        d.z /= len;
    }
    float s = mv->bomb_speed, k = s + 3.0f;
    b->vel.x = d.x * s;
    b->vel.y = d.y * s;
    b->vel.z = d.z * s;
    b->look.x = d.x * k;
    b->look.y = d.y * k;
    b->look.z = d.z * k;
    b->push.push = 0.0f;
    b->push.flags = 1;
    b->fall = 0.0f;
    b->frames = 0;
    b->head = 0;
    b->trail = 0;
    b->has_floor = 1;
}

static void *meri_bomb_dtor(MeriBomb *b, short del) {
    if (b) {
        b->vt = meri_bomb_vt;
        meri_drop(&b->head);
        meri_drop(&b->trail);
        TObjEneDD_Damage_dtor(b, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, b);
    }
    return b;
}

// joueurs au contact, à moins de 30 de hauteur (GC : slot 13 de la bombe) ; 1 si un coup a porté
static long meri_bomb_hit_players(MeriBomb *b) {
    long hit = 0;
    if (b->owner == 0)
        return 0;
    collision_hit_list_clear();
    entity_flag_overlap_with_players(b);
    if (!(b->spheres->flags & PLAYER_HIT))
        return 0;
    for (long i = 0; i < 16; i++) {
        MeriObj *t = collision_hit_list[i];
        if (t == 0)
            break;
        if (t->entity_id >= 0x1000 || (t->entity_flags & 0x4000000) || fabsf(b->at.y - t->center.y) > 30.0f)
            continue;
        ((MeriBombHit)b->vt[2 + 16])(b, t, &b->push, &b->hit);   // hit_target_spheres
        hit = 1;
    }
    return hit;
}

static void meri_bomb_emit(MeriBomb *b, void **c, long id) {
    if (*c)
        TParticleCtrl_set_position(*c, &b->at);
    else {
        long a[3];
        a[0] = 0;
        a[1] = 0x4000;
        a[2] = 0;
        *c = meri_particle(&b->at, a, id, 0, 0x40);
        if (*c)
            TParticleCtrl_suppress_emission(*c);
    }
}

static void meri_bomb_run_task(MeriBomb *b) {
    b->frames++;
    if (b->frames >= 150) {
        b->flags |= 1;
        return;
    }
    b->fall -= 0.15f;
    Vec3f t = b->at;
    t.x += b->look.x;
    t.y += b->look.y + (b->fall - 3.0f);
    t.z += b->look.z;
    if (csnVector(&b->at, &t, 0x1EFF)) {                  // décor (masque GC, le même pour la bombe de la fleur DC)
        b->flags |= 1;
        return;
    }
    b->at.x += b->vel.x;
    b->at.y += b->vel.y;
    b->at.z += b->vel.z;
    MeriFloor *f = csnVecterUnder(&b->at, 0x16EF);
    if (f) {
        b->pos.y = f->poly->point.y;
        b->normal = f->poly->normal;
        b->has_floor = 1;
    } else
        b->has_floor = 0;
    b->pos.x = b->at.x;
    b->pos.z = b->at.z;
    float h = b->at.y - b->pos.y;
    if (h <= 20.0f)
        b->spheres->flags = (b->spheres->flags & ~4) | 2;
    else
        b->spheres->flags = (b->spheres->flags | 4) & ~2;
    b->spheres->local.y = h;
    if (meri_bomb_hit_players(b)) {
        Meri *e = (Meri *)get_entity_by_id(b->owner_id);
        if (e && e->name == meri_class_name)
            e->meri_flags |= F_LAUGH;
        if (b->hit.kind == 0 && b->confuse) {
            b->hit.kind = KIND_CONFUSE;
            meri_bomb_hit_players(b);
        }
        b->flags |= 1;
        return;
    }
    meri_bomb_emit(b, &b->head, P_BOMB);
    meri_bomb_emit(b, &b->trail, b->trail_id);
}

static void meri_bomb_render(MeriBomb *b) {
    if (b->has_floor)
        draw_ground_shadow_at(&b->pos, &b->normal, 0, 0);
}

// ---- malédiction (GC 802D139C) ---------------------------------------------------------------------
static void meri_spawn_curse(Meri *e, MeriObj *target) {
    MeriCurse *c = (MeriCurse *)THeap_heap_alloc(obj_heap, sizeof(MeriCurse));
    if (c == 0)
        return;
    TObject_ctor(c, e);
    c->vt = meri_curse_vt;
    c->name = meri_curse_name;
    c->size = sizeof(MeriCurse);
    c->frames = 0;
    c->target = target;
    c->ptcl = entity_is_alive(target) ? meri_particle(&target->pos, 0, P_CURSE, 0, 0x40) : 0;
}

static void *meri_curse_dtor(MeriCurse *c, short del) {
    if (c) {
        c->vt = meri_curse_vt;
        meri_drop(&c->ptcl);
        TObject_dtor(c, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, c);
    }
    return c;
}

static void meri_curse_run_task(MeriCurse *c) {
    c->frames++;
    if (c->frames > 10) {
        c->flags |= 1;
        return;
    }
    if (c->ptcl && entity_is_alive(c->target)) {          // devant le joueur, vers la caméra
        Vec3f p = c->target->pos;
        p.y += 14.0f;
        if (camera_ctrl) {
            Vec3f d = camera_ctrl->eye;
            d.x -= p.x;
            d.y -= p.y;
            d.z -= p.z;
            vec3_normalize_safe(&d);
            p.x += d.x * 20.0f;
            p.y += d.y * 20.0f;
            p.z += d.z * 20.0f;
        }
        TParticleCtrl_set_position(c->ptcl, &p);
    }
}

static MeriObj *meri_find_curse_target(Meri *e) {
    long n = num_players;
    for (long i = 0; i < n; i++) {
        MeriObj *p = entity_list[i];
        if (entity_is_active_target(p) && p->player_type != 2)
            return vec3_dist_sq_xz(&e->pos, &p->pos) < 10000.0f ? p : 0;
    }
    return 0;
}

// ---- gaz (GC 802A8E1C -> TTecKafun) ----------------------------------------------------------------
static void meri_spawn_gas(Meri *e) {
    MeriMove *mv = meri_move(e);
    Vec3f p = e->pos;
    p.y += 20.0f;
    MeriGas *t = (MeriGas *)THeap_heap_alloc(obj_heap, sizeof(MeriGas));
    if (t == 0)
        return;
    TTecTargetPointBase_ctor2(t, e, &p, meri_level(e));
    t->vt = meri_gas_vt;
    t->name = meri_gas_name;
    t->size = sizeof(MeriGas);
    t->power = mv->gas_power;
    t->kind = KIND_DEATH;
    if (t->colli && t->colli->spheres)
        t->colli->spheres->r0 = mv->gas_radius;
    t->owner_id = e->entity_id;
}

static void meri_gas_run_task(MeriGas *t) {
    if (t->colli) {
        t->owner = get_entity_by_id(t->owner_id);
        if (t->owner) {
            meri_particle(&t->pos, 0, P_GAS1, 1, 0);
            meri_particle(&t->pos, 0, P_GAS2, 1, 0);
            tech_area_apply_to_targets(t);
        }
    }
    t->flags |= 1;
}

static void meri_gas_on_hit_target(MeriGas *t, MeriObj *target) {
    MeriHit h;
    h.kind = t->kind;
    h.power = t->power;
    ((MeriRecv)VT167B(target, 25))(target, t->owner, t->hit_sphere, h);
}

// ---- phases -------------------------------------------------------------------------------------
// ev : 4 entrée, 0 image, 3 transition, 5 sortie (TObjEnemy_set_phase, TObjEneDD_update_phase)
static void meri_state_start(Meri *e, long ev) {
    if (ev == 4)
        meri_untargetable(e);
    else if (ev == 3)
        TObjEnemy_set_phase(e, 1);
}

static void meri_state_appear(Meri *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = M_IDLE;
        meri_untargetable(e);
        e->meri_flags |= F_FADING | F_FIRM;
        e->meri_flags &= ~F_TARGET;
        enemy_set_ai_state(e, 2);
        TObjEneDD_ST_clear_target(e);
        enemy_fade_start_appear(&e->fade);
        enemy_play_emerge_effect(&e->pos);
        break;
    case 3:
        if (((MeriTest)FADE(e->fade, 5))(&e->fade))       // fondu fini
            TObjEnemy_set_phase(e, 2);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        meri_land(e);
        break;
    case 5:
        e->meri_flags &= ~(F_FADING | F_FIRM);
        break;
    }
}

static void meri_state_idle(Meri *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = M_IDLE;
        meri_targetable(e);
        e->meri_flags &= ~(F_FADING | F_FIRM);
        enemy_set_ai_state(e, 2);
        TObjEneDD_ST_clear_target(e);
        break;
    case 3:
        if (!meri_laugh_requested(e) && TObjEneDD_ST_check_target_or_retarget(e, 250.0f))
            TObjEnemy_set_phase(e, 3);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        meri_land(e);
        break;
    }
}

// toutes les 20 images : un autre ennemi (en confusion) ou un joueur plus proche d'au moins 30
static void meri_look_closer(Meri *e) {
    if (e->target_distance > 30.0f) {
        unsigned short id = 0xFFFF;
        float r = e->target_distance - 30.0f;
        if (((FnL167b)e->vt[2 + 105])(e))                 // is_confused
            id = find_nearest_visible_enemy_in_radius(e, r);
        if (id == 0xFFFF)
            id = find_nearest_visible_living_player(e, r);
        if (id != 0xFFFF)
            TObjEneDD_ST_set_target_id(e, id);
    }
}

static void meri_state_engage(Meri *e, long ev) {
    switch (ev) {
    case 4:
        if (e->phase == 2) {
            e->motion_index = M_WAKE;
            meri_play(e, SE_WAKE);
        } else
            e->motion_index = M_READY;
        meri_targetable(e);
        e->meri_flags &= ~(F_FADING | F_FIRM);
        enemy_set_ai_state(e, 3);
        e->timer = 0;
        e->wanted_angle = 0;
        break;
    case 3:
        if (meri_laugh_requested(e))
            break;
        if (e->target_distance > 300.0f || e->target_entity == 0)
            TObjEnemy_set_phase(e, 2);
        else if (e->target_distance >= 50.0f) {
            if (e->timer > meri_move(e)->spit_delay)
                TObjEnemy_set_phase(e, 4);
        } else if (angle_diff_abs(e->angle_y, e->wanted_angle) < 0x4000)
            TObjEnemy_set_phase(e, entity_rand_float(e) > e->gas_chance ? 5 : 9);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->retarget_count >= 20) {
            e->retarget_count = 0;
            meri_look_closer(e);
        } else {
            e->retarget_count++;
            if (!TObjEneDD_ST_check_target_visible_or_any(e))
                break;
        }
        meri_aim(e);
        e->timer++;
        meri_turn(e);
        meri_land(e);
        meri_breathe(e);
        break;
    }
}

static void meri_state_spit(Meri *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = M_SPIT;
        meri_targetable(e);
        e->meri_flags = (e->meri_flags & ~F_FADING) | F_FIRM;
        enemy_set_ai_state(e, 3);
        break;
    case 3:
        if (!meri_laugh_requested(e) && meri_motion_done(e))
            TObjEnemy_set_phase(e, 3);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (TObjMotion_frame_reached(e, 10.0f)) {
            meri_spawn_bomb(e);
            snd_play_se_at_pos(SE_SPIT, &e->mouth, 0, 0);
        }
        meri_face_target(e);
        meri_land(e);
        meri_breathe(e);
        break;
    }
}

static void meri_claw_hit(Meri *e) {
    if (e->probe == 0)
        return;
    e->probe->pos = e->pos;
    collision_hit_list_clear();
    entity_collide_with_players(e->probe);
    if (!(e->probe->spheres->flags & PLAYER_HIT))
        return;
    for (long i = 0; i < 16; i++) {
        MeriObj *t = collision_hit_list[i];
        if (t == 0)
            break;
        if (t->entity_id < 0x1000 && ((MeriAct)VT167B(t, 22))(t, e, 1.0f)) {   // find_hit_sphere
            ((MeriAct)VT167B(t, 27))(t, e, 1.0f);         // recul
            ((MeriAct)VT167B(t, 24))(t, e, 1.0f);         // dégâts
        }
    }
}

static void meri_claw_traces(Meri *e) {
    for (long i = 0; i < 2; i++) {
        Vec3f *p = meri_claw_points[i] ? motion_point_table_get_frame(meri_claw_points[i], e->motion_frame) : 0;
        if (p && e->traces[i]) {
            Vec3f out[2];
            meri_place(e, p, out, 2);
            ((MeriTrace)e->traces[i]->vt[2 + 5])(e->traces[i], &out[0], &out[1]);   // add_segment
        }
    }
}

static void meri_state_claw(Meri *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = M_CLAW;
        meri_targetable(e);
        e->meri_flags = (e->meri_flags & ~F_FADING) | F_FIRM;
        enemy_set_ai_state(e, 3);
        e->step = 0;
        e->timer = 0;
        break;
    case 3:
        if (e->step == 2)
            TObjEnemy_set_phase(e, 3);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        TObjEneDD_ST_check_target_visible(e);
        if (e->step == 0) {
            if (TObjMotion_frame_reached(e, e->motion_frames - 1.0f - e->motion_speed)) {
                e->step = 1;
                e->meri_flags &= ~F_FIRM;
                e->motion_index = M_READY;
                e->timer = 0;
                e->motion_speed = 0.0f;
            } else {
                if (TObjMotion_frame_reached(e, 8.0f))
                    meri_claw_hit(e);
                else if (TObjMotion_frame_reached(e, 7.0f))
                    meri_play(e, SE_CLAW);
                meri_claw_traces(e);
            }
        } else if (e->step == 1) {
            e->timer++;
            if (e->timer >= meri_move(e)->claw_rest)
                e->step = 2;
        }
        meri_face_target(e);
        meri_land(e);
        meri_breathe(e);
        break;
    case 5:
        e->meri_flags &= ~F_LAUGH;
        break;
    }
}

// pas de la charge (GC 802CDCA4) : bruit, poussière ou éclaboussures aux images 5, 15 et 25 de la marche
static void meri_footstep(Meri *e) {
    Vec3f p = e->pos;
    p.y += 15.0f;
    MeriFloor *f = csnVectorUnder(&p, e->floor_cells, 0x15);
    if (f == 0)
        return;
    long water = f->attr & 4;
    Vec3f at = f->poly->point;
    if (!water)
        snd_play_se_for_owner(SE_STEP, e, &e->pos, 0, 0);
    if (TObjMotion_frame_reached(e, 5.0f) || TObjMotion_frame_reached(e, 15.0f)
        || TObjMotion_frame_reached(e, 25.0f)) {
        float *c;
        if (water) {
            at.x = e->pos.x;
            at.z = e->pos.z;
            c = (float *)TParticleCtrl_spawn_once(&at, 0x49);
            if (c) {
                c[0x44 / 4] = 5.0f;
                c[0x48 / 4] = 1.0f;
            }
            c = (float *)TParticleCtrl_spawn_once(&at, 0xA4);
            if (c) {
                c[0x44 / 4] = 5.0f;
                c[0x48 / 4] = 1.5f;
            }
        } else {
            c = (float *)TParticleCtrl_spawn_once(&e->pos, 0xF3);
            if (c) {
                c[0x44 / 4] = 5.0f;
                c[0x48 / 4] = 2.0f;
            }
        }
    }
}

static void meri_dash_hit(Meri *e) {
    collision_hit_list_clear();
    entity_collide_with_players(e);
    if (!(e->spheres->flags & PLAYER_HIT))
        return;
    for (long i = 0; i < 16; i++) {
        MeriObj *t = collision_hit_list[i];
        if (t == 0)
            break;
        unsigned long bit = 1u << (t->entity_id & 31);
        if (t->entity_id >= 0x1000 || (e->hit_players & bit))
            continue;
        e->hit_players |= bit;
        MeriHit h;
        h.kind = 0;
        h.power = meri_move(e)->dash_power;
        if (((MeriRecv)VT167B(t, 25))(t, e, 0, h) > 0.0f)
            t->entity_flags |= 0x600;                     // touché et renversé
    }
}

static void *meri_obstacle(Meri *e, float d) {
    return enemy_probe_obstacle_ahead(e, e->target_dir.x, e->target_dir.z, d);
}

static void meri_state_dash(Meri *e, long ev) {
    switch (ev) {
    case 4:
        meri_update_center(e);
        if (meri_obstacle(e, 100.0f)) {
            e->motion_index = M_READY;
            e->step = 3;
        } else {
            e->motion_index = M_IDLE;
            enemy_set_ai_state(e, 3);
            e->meri_flags &= ~(F_FADING | F_FIRM);
            e->step = 0;
            e->timer = 0;
            e->timer2 = 10;
            e->fa = e->dash_speed;
            e->travelled = 0.0f;
            e->hit_players = 0;
            enemy_enable_obstacle_probe(e);
        }
        break;
    case 3:
        if (e->step == 3)
            TObjEnemy_set_phase(e, 3);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        switch (e->step) {
        case 0:
            meri_update_center(e);
            if (meri_obstacle(e, 100.0f)) {
                e->motion_index = M_READY;
                e->step = 3;
                meri_play(e, SE_WAKE);
                break;
            }
            e->timer2--;
            if (e->timer2 < 1) {
                e->motion_index = M_WALK;
                e->step = 1;
                e->meri_flags |= F_FIRM;
                e->spheres->flags |= 0xE00;               // GC 0x700
                meri_play(e, SE_WAKE);
            }
            if (TObjEneDD_ST_check_target_visible(e))
                meri_aim(e);
            meri_turn(e);
            meri_collisions(e);
            break;
        case 1: {
            meri_footstep(e);
            meri_update_center(e);
            void *wall = meri_obstacle(e, e->dash_speed * 30.0f);
            enemy_move_probe_to_wall_snap_floor(e, e->target_dir.x, e->target_dir.z, e->dash_speed);
            long blocked = enemy_is_blocked_for(e, 1);
            entity_collide_with_objects(e);
            unsigned long f = e->spheres->flags;
            meri_dash_hit(e);
            e->travelled += e->dash_speed;
            if (e->travelled >= 200.0f || (f & OBJECT_HIT) || blocked || wall) {
                e->step = 2;
                e->timer = 0;
                e->meri_flags &= ~F_FIRM;
                enemy_set_ai_state(e, 3);
            }
            break;
        }
        case 2:
            e->timer++;
            e->fa *= 0.9f;
            if (e->timer > 9) {
                e->motion_index = M_READY;
                e->step = 3;
            }
            meri_collisions(e);
            enemy_move_probe_to_wall_snap_floor(e, e->target_dir.x, e->target_dir.z, e->fa);
            break;
        }
        break;
    case 5:
        e->meri_flags &= ~F_FIRM;
        e->spheres->flags &= ~0xE00;
        enemy_disable_obstacle_probe(e);
        break;
    }
}

static void meri_state_curse(Meri *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = M_IDLE;
        meri_targetable(e);
        meri_vt_call(e, 97);                              // set_invincible
        e->meri_flags = (e->meri_flags & ~F_FADING) | F_FIRM;
        e->step = 0;
        e->timer = 0;
        break;
    case 3:
        if (e->step >= 30)
            TObjEnemy_set_phase(e, 3);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->step == 6) {
            MeriObj *t = meri_find_curse_target(e);
            if (t) {
                meri_spawn_curse(e, t);
                TObjEneDD_ST_set_target_id(e, t->entity_id);   // GC : pointeur seul
                e->timer = 1;
                meri_play(e, SE_CURSE);
            }
        } else if (e->step == 25 && e->timer && entity_is_alive(e->target_entity)
                   && e->target_entity->entity_id < 0x1000)
            e->target_entity->current_tp = 0;
        e->step++;
        meri_land(e);
        meri_breathe(e);
        break;
    case 5:
        e->entity_flags &= ~0x04000000;                   // invincibilité
        e->meri_flags &= ~F_LAUGH;
        break;
    }
}

static void meri_state_laugh(Meri *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = M_LAUGH;
        meri_targetable(e);
        e->meri_flags &= ~(F_FADING | F_FIRM);
        enemy_set_ai_state(e, 3);
        e->step = 0;
        meri_play(e, SE_LAUGH);
        break;
    case 3:
        if (TObjMotion_frame_reached(e, e->motion_frames - 1.0f))
            TObjEnemy_set_phase(e, 3);
        meri_land(e);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        e->step++;
        meri_breathe(e);
        break;
    case 5:
        e->meri_flags &= ~F_LAUGH;
        break;
    }
}

static void meri_state_gas(Meri *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = M_IDLE;
        enemy_set_ai_state(e, 3);
        e->meri_flags = (e->meri_flags & ~F_FADING) | F_FIRM;
        e->step = 0;
        e->timer = meri_move(e)->gas_frames;
        break;
    case 3:
        if (e->step == 3)
            TObjEnemy_set_phase(e, 3);
        else if (e->step == 2)
            TObjEnemy_set_phase(e, 8);                    // gaz retenu : il rit
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->step == 0) {
            e->timer--;
            if (e->timer < 1) {
                if (entity_rand_float(e) > meri_move(e)->gas_release) {
                    e->motion_index = M_SPIT;
                    e->step = 1;
                } else
                    e->step = 2;
            }
            if (TObjEneDD_ST_check_target_visible(e))
                meri_aim(e);
            meri_collisions(e);
            long t = e->timer;                            // toutes les 14 images
            while (t >= 14)
                t -= 14;
            if (t == 0)
                meri_play(e, SE_GAS_CHARGE);
        } else if (e->step == 1) {
            if (TObjMotion_frame_reached(e, 10.0f)) {
                meri_spawn_gas(e);
                meri_play(e, SE_GAS);
            }
            if (meri_motion_done(e))
                e->step = 3;
        }
        break;
    }
}

static void meri_state_flinch(Meri *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = M_DAMAGE;
        meri_targetable(e);
        e->meri_flags &= ~(F_FADING | F_FIRM);
        meri_play(e, SE_DAMAGE);
        break;
    case 3:
        if (meri_motion_done(e)) {                        // entre 1/5 et 1/2 des PV : charge
            long hp = e->current_hp, max = e->max_hp;
            if (hp * 2 <= max && hp * 5 + 4 >= max && entity_rand_float(e) <= e->charge_chance)
                TObjEnemy_set_phase(e, 6);
            else if (entity_rand_float(e) < 0.05f)
                TObjEnemy_set_phase(e, 7);
            else
                TObjEnemy_set_phase(e, e->flinch_return_phase);
        }
        break;
    case 0:
        TObjMotion_advance_motion(e);
        meri_land(e);
        meri_breathe(e);
        break;
    case 5:
        e->entity_flags &= ~0x200;
        e->meri_flags &= ~F_LAUGH;
        TObjEnemy_clear_damage_state(e);
        break;
    }
}

static void meri_state_dead(Meri *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = M_DEAD;
        meri_targetable(e);
        e->meri_flags &= ~(F_FADING | F_FIRM);
        enemy_on_defeated(e);                             // expérience, objet lâché
        e->step = 0;
        e->fa = 0.0f;
        meri_play(e, SE_DEATH);
        break;
    case 3:
        if (e->step == 2)
            TObjEnemy_set_phase(e, 12);
        break;
    case 0:
        if (e->step == 0) {
            TObjMotion_advance_motion(e);
            if (meri_motion_done(e)) {
                Vec3f p = e->pos;
                e->step = 1;
                p.x += njSin(e->angle_y) * 10.0f;
                p.z += njCos(e->angle_y) * 10.0f;
                TDeadSpot_create_type1_medium(&p, 0x32);
                enemy_death_effect_e5_on_floor(&p, 0x46);
            }
            meri_vt_call(e, 108);
        } else if (e->step == 1) {                        // le corps s'enfonce
            e->pos.y -= 0.1f;
            e->fa += 0.1f;
            if (e->fa > 30.0f)
                e->step = 2;
        }
        break;
    }
}

static void meri_run_phase(Meri *e, long phase, long ev) {
    switch (phase) {
    case 0: meri_state_start(e, ev); break;
    case 1: meri_state_appear(e, ev); break;
    case 2: meri_state_idle(e, ev); break;
    case 3: meri_state_engage(e, ev); break;
    case 4: meri_state_spit(e, ev); break;
    case 5: meri_state_claw(e, ev); break;
    case 6: meri_state_dash(e, ev); break;
    case 7: meri_state_curse(e, ev); break;
    case 8: meri_state_laugh(e, ev); break;
    case 9: meri_state_gas(e, ev); break;
    case 10: meri_state_flinch(e, ev); break;
    case 11: meri_state_dead(e, ev); break;
    case 12:
        if (ev == 3)
            e->flags |= 1;
        break;
    }
}

// ---- rendu ----------------------------------------------------------------------------------------
// textures des variantes : 0..2 remplacées par 3..5 (Merikle) ou 6..8 (Mericus) le temps du dessin
static void meri_swap_textures(Meri *e, unsigned long *save) {
    NjTexName *t = e->texlist->textures;
    for (long i = 0; i < 3; i++) {
        save[i] = t[i].texaddr;
        t[i].texaddr = t[i + e->variant * 3].texaddr;
    }
}

static void meri_restore_textures(Meri *e, unsigned long *save) {
    for (long i = 0; i < 3; i++)
        e->texlist->textures[i].texaddr = save[i];
}

static void meri_draw(Meri *e, long vis) {
    if (vis == 1)
        entity_draw_simple_motion(e);
    else
        entity_draw_easy_motion(e);
}

static void meri_shadow(Meri *e) {
    Vec3f s;
    s.x = 2.0f;
    s.y = 1.0f;
    s.z = 2.0f;
    TObjEneDD_draw_ground_shadow(e, &s);
}

static void meri_render(Meri *e) {
    long vis;
    unsigned long save[3];
    if (is_edit_mode()) {
        meri_render_edit_mode(e);
        return;
    }
    camera_fade_update(&e->camera_fade);
    long near_camera = camera_fade_check(&e->camera_fade, &e->center);
    if (e->phase == 12)
        return;
    if (is_online_game())
        vis = ((MeriView3)e->vt[2 + 12])(e, online_view_near, online_view_far, 20.0f);
    else
        vis = ((MeriView2)e->vt[2 + 11])(e, 400.0f, 20.0f) != 0;
    if (!vis)
        return;
    if (e->phase != 11)
        meri_shadow(e);
    TObjEneDD_set_simple_light(e);
    meri_swap_textures(e, save);
    saved_nj_control_3d_flag = _nj_control_3d_flag_;
    njSetTexture(e->texlist);
    njPushMatrixEx();
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    nj_control_3d_clear_0x400();
    enemy_draw_select_render_state();
    MeriFade *f = e->meri_flags & F_FADING ? &e->fade : near_camera ? &e->camera_fade : 0;
    if (f == 0)
        meri_draw(e, vis);
    else if (f == &e->camera_fade || ((MeriTest)FADE(e->fade, 8))(f)) {   // is_visible
        ((Fn167b)FADE(*f, 6))(f);                         // begin_material
        meri_draw(e, vis);
        ((Fn167b)FADE(*f, 7))(f);                         // end_material
    }
    FUN_8c39ec04();
    njPopMatrixEx();
    _nj_control_3d_flag_ = saved_nj_control_3d_flag;
    TObjEneDD_restore_area_light(e);
    meri_restore_textures(e, save);
}

static void meri_render_edit_mode(Meri *e) {
    unsigned long save[3];
    if (!((MeriView2)e->vt[2 + 11])(e, 400.0f, 20.0f))
        return;
    meri_shadow(e);
    meri_swap_textures(e, save);
    njSetTexture(e->texlist);
    njPushMatrixEx();
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    nj_control_3d_clear_0x400();
    enemy_draw_select_render_state();
    njCnkSimpleDrawObject(e->model);
    FUN_8c39ec04();
    njPopMatrixEx();
    meri_restore_textures(e, save);
}

}
