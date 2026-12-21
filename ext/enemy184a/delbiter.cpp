// Phase 184, lot A (docs/dc/298-tour.md) : Delbiter (type 0xDC) de PSO Ep1&2 GameCube sur le DC.
//
// Réécriture DC de TObjEneDellBiter (GC 803026C4..80305C30), de son rayon TObjEneDellBiter_Eff_TpAbsorb1
// (80302198..803024AC) et de sa poussée TObjEneDellBiter_Eff_Rush (803024B0..803026C4), d'après le comportement
// lu dans PsoV3.dol. Aucun code GC recopié. Le Delbiter est un cousin du Chaos Bringer, prouvé octet pour octet
// sur le DC (decomp/tests/mwshc/units/TObjEneDf2Bringer.cpp, même parent TObjEneDD_ST) : il a servi de modèle pour
// les appels du jeu. Sa poussée est celle du Bringer DC (8C104134), appelée telle quelle.
//
// Objet : TObjEneDD_ST (0x3DC) + champs propres (include/delbiter.h), 0x494 octets.
// Vtable : copie de celle de TObjEneDD_ST (8C26DB1C, 2 + 110 mots) faite au chargement ; slots propres :
// 0..2, 37, 69..71, 93 phases, 94, 109 recherche de cible, 110 et 111 mode édition.
// Phases : 0 début, 1 caché, 2 arrivée au pas, 3 arrivée en courant, 4 cible perdue, 5 approche, 6 charge,
// 7 coup de griffes, 8 hurlement (confusion), 9 rayon, 10 recul, 11 mort, 12 électrisation.
// Placement : param1 + 0,3 chance de hurler ; param2 + 0,3 chance de confondre chaque joueur ; param3 + 30 portée
// du hurlement ; param4 + 0,3 chance de rayon ; param5 + 0,05 chance de s'électriser ; param6 > 0 arrive en courant.
// @flags -O4
// @bml184a gsl_seabed01_multi.gsl bm_ene_biter_body_low.bml zone184a_delb.bml
// @se184a 0x40039E24 0x40039E25 0x40039E26 0x40039B27 0x40039E28 0x40039E29 0x40039F2A 0x4003A358 0x4003A830
// @ptcl184a 210 211 215 216 219 21B 21C 21D 21E 21F
#include "include/enemy184a.h"
#include "include/delbiter.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04;                                       // 8C45C994
extern unsigned long difficulty;                          // 8C480EC0
extern long num_players;                                  // 8C478374
extern BiterObj *entity_list[];                           // 8C477D40
extern BiterObj *collision_hit_list[16];                  // 8C478380
extern unsigned long *particle_entries;                   // 8C47FC00 (0x98 octets par entrée)
extern unsigned long _nj_control_3d_flag_;                // 8C58C910
extern unsigned long saved_nj_control_3d_flag;            // 8C480060
extern float online_view_far;                             // 8C2900F4
extern float online_view_near;                            // 8C2900F8
extern void *TObjEneDD_ST_vtable[];                       // 8C26DB1C (2 + 110 mots)
extern void *TObjEneDD_Damage_vtable[];                   // 8C273CF4 (2 + 18 mots)
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C994 tl_04
// @sym 8C480EC0 difficulty
// @sym 8C478374 num_players
// @sym 8C477D40 entity_list
// @sym 8C478380 collision_hit_list
// @sym 8C47FC00 particle_entries
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C480060 saved_nj_control_3d_flag
// @sym 8C2900F4 online_view_far
// @sym 8C2900F8 online_view_near
// @sym 8C26DB1C TObjEneDD_ST_vtable
// @sym 8C273CF4 TObjEneDD_Damage_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);                    // 8C122AC8
// @sym 8C122AC8 THeap_heap_alloc
void THeap_heap_free(THeap *h, void *p);                              // 8C122B3C
// @sym 8C122B3C THeap_heap_free
void *syMalloc_wrap(unsigned long n);                                 // 8C011ECC
// @sym 8C011ECC syMalloc_wrap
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
void *TMaterialFadeAlpha_ctor(BiterFade *f);                           // 8C1783F4
// @sym 8C1783F4 TMaterialFadeAlpha_ctor
void *TMaterialFadeAlpha_dtor(BiterFade *f, short del);                // 8C178424
// @sym 8C178424 TMaterialFadeAlpha_dtor
void camera_fade_update(BiterFade *f);                                 // 8C178490
// @sym 8C178490 camera_fade_update
long camera_fade_check(BiterFade *f, Vec3f *p);                        // 8C1784E0
// @sym 8C1784E0 camera_fade_check
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);// 8C03D954
// @sym 8C03D954 TBinModel_load_bml
void TBinModel_release(void *m, long a);                              // 8C03DF84
// @sym 8C03DF84 TBinModel_release
void *TParticleCtrl_ctor4(void *c, Vec3f *p, const long *ang, const void *entry, long mode, long delay, long limit, long own, unsigned short flags);// 8C0A74D4
// @sym 8C0A74D4 TParticleCtrl_ctor4
void *TParticleCtrl_spawn_once(Vec3f *p, long id);                    // 8C0A7AE0
// @sym 8C0A7AE0 TParticleCtrl_spawn_once
void TParticleCtrl_set_position(void *c, Vec3f *p);                   // 8C0A796C
// @sym 8C0A796C TParticleCtrl_set_position
void TObjEnemy_call_init_from_enemy_entry(void *e, void *rec);        // 8C05A388
// @sym 8C05A388 TObjEnemy_call_init_from_enemy_entry
void TObjEnemy_init_position(void *e);                                // 8C059FD0
// @sym 8C059FD0 TObjEnemy_init_position
void TObjEnemy_setup_collision_spheres(void *e, BiterSphere *s, long n);// 8C05B2BC
// @sym 8C05B2BC TObjEnemy_setup_collision_spheres
void TObjEnemy_init_battle_params(void *e, void *s, void *a, void *r);// 8C05BCAC
// @sym 8C05BCAC TObjEnemy_init_battle_params
void TObjEnemy_set_drop_rt_index(void *e, long i);                    // 8C05BC88
// @sym 8C05BC88 TObjEnemy_set_drop_rt_index
void TObjEnemy_set_phase(void *e, long phase);                        // 8C05A200
// @sym 8C05A200 TObjEnemy_set_phase
void TObjEnemy_clear_damage_state(void *e);                           // 8C05A480
// @sym 8C05A480 TObjEnemy_clear_damage_state
void *entity_alloc_collision_spheres(void *e, BiterSphere *s, long n); // 8C0523F4
// @sym 8C0523F4 entity_alloc_collision_spheres
void entity_free_collision_spheres(void *e);                          // 8C052480
// @sym 8C052480 entity_free_collision_spheres
void entity_collide_with_players(void *e);                            // 8C0524FC
// @sym 8C0524FC entity_collide_with_players
void entity_collide_with_objects(void *e);                            // 8C0526D8
// @sym 8C0526D8 entity_collide_with_objects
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
BiterFloor *csnVectorUnder(Vec3f *p, void *cells, long mask);          // 8C011308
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
long angle_approach(long a, long target, long step);                  // 8C0C52F4
// @sym 8C0C52F4 angle_approach
float vec3_dist_sq_xz(Vec3f *a, Vec3f *b);                            // 8C0C57C4
// @sym 8C0C57C4 vec3_dist_sq_xz
float njSin(long a);                                                  // 8C38BA4C
// @sym 8C38BA4C njSin
float njCos(long a);                                                  // 8C399094
// @sym 8C399094 njCos
void TObjEneDD_draw_ground_shadow(void *e, Vec3f *size);              // 8C05BDF8
// @sym 8C05BDF8 TObjEneDD_draw_ground_shadow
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
void *damage_ctor_spheres(void *o, void *parent, void *owner, BiterSphere *s, long n);// 8C0F3820
// @sym 8C0F3820 damage_ctor_spheres
void *bringer_rush_ctor(void *o, void *parent, void *src, void *target, float force);// 8C104134 (0x38 octets)
// @sym 8C104134 bringer_rush_ctor
void *color_fade_ctor(BiterFade *f);                                  // 8C0FC344
// @sym 8C0FC344 color_fade_ctor
void *color_fade_dtor(BiterFade *f, short del);                       // 8C0FC36C
// @sym 8C0FC36C color_fade_dtor
void enemy_fade_start_out(BiterFade *f);                              // 8C0FC3E8
// @sym 8C0FC3E8 enemy_fade_start_out
BiterUv *strip_uv_table_build(BiterUv *t, NjObject *o, long tex);     // 8C0CD8EC
// @sym 8C0CD8EC strip_uv_table_build
void *strip_uv_table_destroy(BiterUv *t, short del);                  // 8C0CD960
// @sym 8C0CD960 strip_uv_table_destroy
void strip_uv_scroll_from_base(BiterUv *t, short du, short dv);       // 8C0CD9A0
// @sym 8C0CD9A0 strip_uv_scroll_from_base
BiterList *int_list_init_capacity(BiterList *l, long n);              // 8C0F3734
// @sym 8C0F3734 int_list_init_capacity
void *int_list_dtor_wrap(BiterList *l, short del);                    // 8C0F374C
// @sym 8C0F374C int_list_dtor_wrap
void int_list_clear(BiterList *l);                                    // 8C073534
// @sym 8C073534 int_list_clear
long int_list_add_unique(BiterList *l, long v);                       // 8C0F3780
// @sym 8C0F3780 int_list_add_unique
long attack_probe_hit_targets(void *probe, BiterPush *p, BiterHit *h, BiterList *l);// 8C0F38DC
// @sym 8C0F38DC attack_probe_hit_targets
long attack_probe_hit_targets2(void *probe, BiterPush *p, BiterList *l);// 8C0F3A04
// @sym 8C0F3A04 attack_probe_hit_targets2
void entity_update_collision_spheres(void *e);                        // 8C053FCC
// @sym 8C053FCC entity_update_collision_spheres
void entity_set_attribute_dark(void *e);                              // 8C05B9FC
// @sym 8C05B9FC entity_set_attribute_dark
long TObjEneDD_ST_find_nearest_target(void *e, float range);          // 8C05C334
// @sym 8C05C334 TObjEneDD_ST_find_nearest_target
long TObjEneDD_ST_find_nearest_player_target(void *e, float range);   // 8C05C3D8
// @sym 8C05C3D8 TObjEneDD_ST_find_nearest_player_target
void TObjEneDD_ST_set_target_player(void *e, void *p);                // 8C05C234
// @sym 8C05C234 TObjEneDD_ST_set_target_player
BiterObj *get_player_by_id(long id);                                  // 8C021EF8
// @sym 8C021EF8 get_player_by_id
void *enemy_move_slide_snap_floor(void *e, float x, float z, float k);// 8C05AF34
// @sym 8C05AF34 enemy_move_slide_snap_floor
float vec3_normalize_xz(Vec3f *v);                                    // 8C0420DC
// @sym 8C0420DC vec3_normalize_xz
void rotate_point_2d(float *x, float *z, long angle);                 // 8C042340
// @sym 8C042340 rotate_point_2d
long turn_rate_approach_target(long a, long rate, long target, long step, long max);// 8C042470
// @sym 8C042470 turn_rate_approach_target
void *csnLookAt(Vec3f *a, Vec3f *b);                                  // 8C0113BC
// @sym 8C0113BC csnLookAt
void enemy_death_effect_e8_ec(Vec3f *p);                              // 8C1087C0
// @sym 8C1087C0 enemy_death_effect_e8_ec
void TDeadSpot_Dark_create_8C108664(Vec3f *p, long a);                         // 8C108664
// @sym 8C108664 TDeadSpot_Dark_create_8C108664
void enemy_camera_calc_point(Vec3f *in, Vec3f *out);                  // 8C05BCA0
// @sym 8C05BCA0 enemy_camera_calc_point
void set_object_node_callback(void (*cb)(void *));                    // 8C0C4AB8
// @sym 8C0C4AB8 set_object_node_callback
void njRotateX(void *m, long a);                                      // 8C38AC68
// @sym 8C38AC68 njRotateX
void njScale(void *m, float x, float y, float z);                     // 8C38B224
// @sym 8C38B224 njScale

// ---- données propres ---------------------------------------------------------------------------
static const char biter_class_name[] = "TObjEneDellBiter";
static const char biter_beam_name[] = "TObjEneDellBiter_Eff_TpAbsorb1";
// ordre du BML GC (descripteurs 804E7B78 et 804E7BBC : 1 modèle, 10 motions) ; l'outil donne au modèle allégé
// (lo_biter_body.nj) le nom du modèle plein
static const char *const biter_model_names[1] = { "biter_body.nj" };
static const char *const biter_motion_names[10] = {
    "attack_biter_body.njm", "beam_biter_body.njm", "damage_biter_body.njm", "dead_biter_body.njm",
    "kamae_biter_body.njm", "run_biter_body.njm", "stop_biter_body.njm", "tpkyu_biter_body.njm",
    "wait_biter_body.njm", "walk_biter_body.njm" };
static const BmlDesc184a biter_bml = { "zone184a_delb.bml", biter_model_names, biter_motion_names, 1, 10 };

// table de motions GC 804E7BCC (kind GC 0x10000 boucle -> DC 1, 0x30000 arrêt -> DC 3) ; les vitesses du coup et
// du rayon viennent de la table de combat
enum { M_WAIT = 0, M_WALK = 1, M_RUN = 2, M_STOP = 3, M_SLASH = 4, M_BEAM = 5, M_DAMAGE = 6, M_READY = 7, M_HOWL = 8,
       M_DEAD = 9 };
static BiterMotionDef biter_motions[10] = {
    { 1, 8, 0.5f, 0 }, { 1, 9, 0.7f, 0 }, { 1, 5, 0.8f, 0 }, { 3, 6, 0.9f, 0 }, { 3, 0, 0.6f, 0 },
    { 3, 1, 0.6f, 0 }, { 3, 2, 1.0f, 0 }, { 3, 4, 0.7f, 0 }, { 3, 7, 1.0f, 0 }, { 3, 3, 0.7f, 0 },
};
// sphères GC 804E7A94 (corps), 804E7AC0 (griffes ; 804E7AEC est la même) et 804E7B18 (charge) ; DC : bits >= 0x100
// décalés d'un rang (0x8003 -> 0x10003, 0x9D03 -> 0x13A03)
static BiterSphere biter_body_sphere = { { 0.0f, 12.0f, 0.0f }, 10.0f, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f };
static BiterSphere biter_claw_sphere = { { 0.0f, 0.0f, 0.0f }, 15.0f, 0.0f, 0, 0x13A03, { 0.0f, 0.0f, 0.0f }, 0.0f };
static BiterSphere biter_ram_sphere = { { 0.0f, 12.0f, 0.0f }, 15.0f, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f };
// paramètres de variante GC 804E7A78 (rayon de recherche 225, rotation 0x600) : ceux du Bringer
struct BiterVariant { float search_radius; float f_04; long turn; long f_0C[4]; };
static BiterVariant biter_variant = { 225.0f, 0.0f, 0x600, { 0, 0, 0, 0 } };
// particules : rang dans la table générée, et genre DC de remplacement (effets du Bringer)
enum { P_BEAM = 0, P_HOWL = 1, P_SHOCK = 2, P_SHOCK_ULT = 3, P_SPARK = 4, P_BURST = 5, P_BURST_2 = 6, P_BURST_ULT = 7,
       P_BURST_ULT_2 = 8, P_MOUTH = 9 };
static const short biter_dc_ptcl[EXT184A_PTCL_N] = { 0xEE, 0xEB, 0x100, 0x100, 0x100, 0xEC, 0xE8, 0xEC, 0xE8, 0xED };

#define SE_WALK (SE_BASE + 0)                       // GC 0x40039E24 : pas
#define SE_RUN (SE_BASE + 1)                        // GC 0x40039E25 : départ de course, arrivée
#define SE_GALLOP (SE_BASE + 2)                     // GC 0x40039E26 : galop
#define SE_SKID (SE_BASE + 3)                       // GC 0x40039B27 : glissade
#define SE_HOWL (SE_BASE + 4)                       // GC 0x40039E28
#define SE_SLASH (SE_BASE + 5)                      // GC 0x40039E29
#define SE_BEAM (SE_BASE + 6)                       // GC 0x40039F2A
#define SE_DEATH (SE_BASE + 7)                      // GC 0x4003A358
#define SE_VANISH (SE_BASE + 8)                     // GC 0x4003A830

#define B_HIDDEN 1
#define B_FADING 2
#define B_FIRM 4                                    // coup reçu sans recul
#define B_REVENGE 8                                 // garde l'attaquant pour cible tant qu'il le voit
#define B_SHOCK 0x10                                // électrisé
#define TARGET_RANGE 300.0f
#define ARRIVAL 100.0f                              // l'arrivée en courant part de 100 derrière sa place
#define BODY_SCALE 0.6f
#define BITER_VT 112
#define CHARA_HIT 0x300000                          // bits de contact DC des sphères : joueur ou ennemi, objet
#define OBJECT_HIT 0x400000
#define RAM_FLAGS 0xE00                             // GC 0x700
#define KIND_THUNDER 3
#define KIND_DEATH 5                                // mort subite
#define KIND_CONFUSE 0x12
#define BEAM_STEP 5.0f
#define BEAM_LIFE 300                               // GC : sans limite
#define DROP_RT 0x48                                // indice GC (phase 202 : tables Ep2 ; avant : 0x24, Chaos Bringer)

static BinModel *biter_model;
static BiterUv *biter_uv;
static Bp184a biter_bp;
static void *biter_vt[2 + BITER_VT];
static void *biter_beam_vt[2 + 18];
static long biter_node;                             // rang du nœud dessiné, torsion du cou, points relevés
static long biter_node_angle;
static Vec3f *biter_node_out;

typedef long (*BiterTest)(void *);
typedef long (*BiterView2)(void *, float, float);
typedef long (*BiterView3)(void *, float, float, float);
typedef float (*BiterRecv)(void *, void *, BiterSphere *, BiterHit);
#define FADE(f, n) ((f).vt[2 + (n)])
#define MOVE ((BiterMove *)biter_bp.move)

static void *biter_dtor(Biter *e, short del);
static void biter_run_task(Biter *e);
static void biter_render(Biter *e);
static void biter_nothing(void *e) {}
static void biter_on_hit(Biter *e);
static void biter_on_death(Biter *e);
static void biter_run_phase(Biter *e, long phase, long ev);
static long biter_find_target(Biter *e, float range);
static void biter_render_edit_mode(Biter *e);
static void *biter_beam_dtor(BiterBeam *b, short del);
static void biter_beam_run_task(BiterBeam *b);

// ---- chargement --------------------------------------------------------------------------------
static void biter_motion_rate(long i, float speed) { biter_motions[i].speed = speed < 0.1f ? 0.1f : speed; }

static const char *biter_get_name(void *) { return "Delbiter"; }

void ext184a_delbiter_load_assets(void) {
    long i;
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m) {
        TBinModel_load_bml(m, 1, &biter_bml, 0, 0, 0);
        if (m->entry == 0 || m->motion == 0 || m->entry[0].object == 0) {
            TBinModel_release(m, 1);                  // fichier absent ou illisible : pas de Delbiter
            m = 0;
        }
    }
    biter_model = m;
    biter_uv = 0;
    if (m == 0)
        return;
    ext184a_bp_get(&biter_bp);
    biter_motion_rate(M_SLASH, MOVE->slash_motion);
    biter_motion_rate(M_BEAM, MOVE->beam_motion);
    BiterUv *uv = (BiterUv *)syMalloc_wrap(sizeof(BiterUv));
    if (uv)
        biter_uv = strip_uv_table_build(uv, m->entry[0].object, 0);
    for (i = 0; i < 2 + 110; i++)
        biter_vt[i] = TObjEneDD_ST_vtable[i];
    biter_vt[2 + 0] = (void *)biter_dtor;
    biter_vt[2 + 1] = (void *)biter_run_task;
    biter_vt[2 + 2] = (void *)biter_render;
    biter_vt[2 + 13] = (void *)biter_get_name;            // sans elle, le nom serait celui de la classe parente
    biter_vt[2 + 37] = (void *)biter_nothing;             // search_target (GC 26)
    biter_vt[2 + 69] = (void *)biter_nothing;             // on_miss (GC 59)
    biter_vt[2 + 70] = (void *)biter_on_hit;              // GC 60
    biter_vt[2 + 71] = (void *)biter_on_death;            // GC 61
    biter_vt[2 + 93] = (void *)biter_run_phase;           // GC 85 (nul dans la vtable DC du parent)
    biter_vt[2 + 94] = (void *)biter_nothing;             // GC 86
    biter_vt[2 + 109] = (void *)biter_find_target;        // GC 102
    biter_vt[2 + 110] = (void *)biter_nothing;            // GC 103 : réglages en direct, non portés
    biter_vt[2 + 111] = (void *)biter_render_edit_mode;   // GC 104
    for (i = 0; i < 2 + 18; i++)
        biter_beam_vt[i] = TObjEneDD_Damage_vtable[i];
    biter_beam_vt[2 + 0] = (void *)biter_beam_dtor;
    biter_beam_vt[2 + 1] = (void *)biter_beam_run_task;
    biter_beam_vt[2 + 2] = (void *)biter_nothing;
}

void ext184a_delbiter_release_assets(void) {
    if (biter_uv) {
        strip_uv_table_destroy(biter_uv, 1);
        biter_uv = 0;
    }
    if (biter_model) {
        TBinModel_release(biter_model, 1);
        biter_model = 0;
    }
}

// ---- fonctions d'appui -------------------------------------------------------------------------
static void biter_vt_call(Biter *e, long n) { ((Fn184a)e->vt[2 + n])(e); }
static void biter_untargetable(Biter *e) { biter_vt_call(e, 101); }
static void biter_targetable(Biter *e) { biter_vt_call(e, 102); }
static void biter_collisions(Biter *e) { biter_vt_call(e, 95); }
static void biter_land(Biter *e) {                        // pose au sol puis collisions (GC 100, 87)
    biter_vt_call(e, 108);
    biter_collisions(e);
}
static void biter_flags(Biter *e, long off, long on) { e->biter_flags = (e->biter_flags & ~off) | on; }
static long biter_motion_done(Biter *e) { return (e->motion_ctrl & 0x10) != 0; }
static void biter_play(Biter *e, long id) { snd_play_se_at_pos(id, &e->pos, 0, 0); }
static void biter_phase(Biter *e, long p) { TObjEnemy_set_phase(e, p); }

static void biter_enter(Biter *e, long motion, long off, long on) {
    e->motion_index = (short)motion;
    enemy_set_ai_state(e, 5);                             // un recul ramène à l'approche
    biter_flags(e, off, on);
    e->step = 0;
    e->timer = 0;
}

static void biter_update_center(Biter *e) {
    e->center = e->pos;
    e->center.y += 12.0f;
    e->effect_pos = e->center;
}

static void biter_face(Biter *e) {
    TObjEneDD_ST_target_point_from_target(e);
    TObjEneDD_ST_update_target_direction(e);
}
static long biter_dir_angle(Biter *e) {
    return (long)(atan2f(e->target_dir.x, e->target_dir.z) * 65536.0f / 6.283184f);
}
static void biter_twist(Biter *e, long to) {
    e->turn_rate = turn_rate_approach_target(e->angle_y, e->turn_rate, to, 0x200, 0x2000);
}

static long biter_track(Biter *e) {
    if (!(e->biter_flags & B_REVENGE))
        return TObjEneDD_ST_check_target_or_retarget(e, TARGET_RANGE);
    long seen = TObjEneDD_ST_check_target_visible(e);
    if (!seen)
        e->biter_flags &= ~B_REVENGE;
    return seen;
}

static long biter_find_target(Biter *e, float range) {
    if (((FnL184a)e->vt[2 + 105])(e))                     // en confusion : les ennemis aussi
        return TObjEneDD_ST_find_nearest_target(e, range);
    return TObjEneDD_ST_find_nearest_player_target(e, range);
}

// tirage des attaques spéciales ; 1 si la phase a changé
static long biter_try(Biter *e, float chance, long phase) {
    if (entity_rand_float(e) > chance)
        return 0;
    biter_phase(e, phase);
    return 1;
}
static long biter_try_howl(Biter *e) { return biter_try(e, e->howl_chance, 8); }
static long biter_try_beam(Biter *e) { return biter_try(e, e->beam_chance, 9); }
static long biter_try_shock(Biter *e) {                   // à la moitié des PV ou moins
    if ((e->biter_flags & B_SHOCK) || e->current_hp * 2 > e->max_hp)
        return 0;
    return biter_try(e, e->shock_chance, 12);
}

static void biter_drop(BiterObj **o) {                    // fin demandée d'un émetteur
    if (*o) {
        (*o)->flags |= 1;
        *o = 0;
    }
}

static BiterObj *biter_particle(Vec3f *p, const long *ang, long k, long mode, long own, long flags) {
    static const long none[3] = { 0, 0, 0 };
    const unsigned long *t = ext184a_ptcl_table;
    if (t)
        t += k * EXT184A_PTCL_WORDS;
    else
        t = particle_entries + biter_dc_ptcl[k] * EXT184A_PTCL_WORDS;
    void *c = THeap_heap_alloc(obj_heap, 0x68);
    if (c)
        TParticleCtrl_ctor4(c, p, ang ? ang : none, t, mode, 0, 0, own, (unsigned short)flags);
    return (BiterObj *)c;
}
static void biter_spawn(Vec3f *p, long k) { biter_particle(p, 0, k, 1, 0, 0); }
static void biter_emit(BiterObj **c, Vec3f *p, long k) {
    if (*c)
        TParticleCtrl_set_position(*c, p);
    else
        *c = biter_particle(p, 0, k, 0, 0, 0);
}

// ---- sol : pas, poussière, éclaboussures ---------------------------------------------------------
static long biter_splash(Biter *e, Vec3f *at) {           // 1 si l'ennemi marche dans l'eau
    Vec3f p = *at;
    p.y += 15.0f;
    BiterFloor *f = csnVectorUnder(&p, e->floor_cells, 0x15);
    if (f == 0 || !(f->poly->mask & 4))                   // attribut du sol touché (phase 230 : lisait le mot 0)
        return 0;
    p.y = f->poly->point.y;
    for (long i = 0; i < 2; i++) {
        float *c = (float *)TParticleCtrl_spawn_once(&p, i ? 0xA4 : 0x49);
        if (c) {
            c[0x44 / 4] = 3.0f;
            c[0x48 / 4] = 3.0f;
        }
    }
    return 1;
}

static void biter_dust(Biter *e) {                        // en retrait du pied
    Vec3f p;
    p.x = -5.0f;
    p.y = 0.0f;
    p.z = 7.0f;
    rotate_point_2d(&p.x, &p.z, e->angle_y);
    p.x += e->pos.x;
    p.y += e->pos.y;
    p.z += e->pos.z;
    if (!biter_splash(e, &p))
        TParticleCtrl_spawn_once(&p, 0xF3);
}

static void biter_gallop(Biter *e) {
    if ((TObjMotion_frame_reached(e, 0.0f) || TObjMotion_frame_reached(e, 8.0f)) && !biter_splash(e, &e->pos)) {
        snd_play_se_for_owner(SE_GALLOP, e, &e->pos, 0, 0);
        TParticleCtrl_spawn_once(&e->pos, 0xF0);
    }
}

// ---- création ----------------------------------------------------------------------------------
void *ext184a_delbiter_create(void *rec) {
    if (biter_model == 0)
        return 0;
    Biter *e = (Biter *)THeap_heap_alloc(obj_heap, sizeof(Biter));
    if (e == 0)
        return 0;
    TObjEneDD_ST_ctor(e, tl_04);
    e->vt = biter_vt;
    color_fade_ctor(&e->fade);
    TMaterialFadeAlpha_ctor(&e->camera_fade);
    e->name = biter_class_name;
    e->size = sizeof(Biter);
    TObjEnemy_call_init_from_enemy_entry(e, rec);
    e->howl_chance = e->entry_param1 + 0.3f;
    e->confuse_chance = e->entry_param2 + 0.3f;
    e->confuse_range = e->entry_param3 + 30.0f;
    if (e->confuse_range < 10.0f)
        e->confuse_range = 10.0f;
    e->beam_chance = e->entry_param4 + 0.3f;
    e->shock_chance = e->entry_param5 + 0.05f;
    e->runner = e->entry_param6 > 0;
    TObjEnemy_init_position(e);
    e->model = biter_model->entry[0].object;
    e->texlist = biter_model->entry[0].texlist;
    TObjEnemy_setup_collision_spheres(e, &biter_body_sphere, 1);
    if (e->spheres)
        e->spheres->flags |= 0x800000;                    // GC 0x400000
    e->motion_table = biter_motions;
    e->motion_list = biter_model->motion;
    e->motion_index = M_WAIT;
    TObjMotion_set_motion(e, e->motion_index);
    TObjEnemy_init_battle_params(e, biter_bp.stats, biter_bp.attack, biter_bp.resist);
    entity_set_attribute_dark(e);
    e->variant_params = &biter_variant;
    TObjEnemy_set_drop_rt_index(e, DROP_RT);
    e->wall_margin = 20.0f;
    TObjEneDD_ST_init_retarget_interval(e, 30);
    TObjEneDD_ST_init_los_check_interval(e, 30);
    e->biter_flags = B_HIDDEN;
    ((Fn184a)FADE(e->fade, 3))(&e->fade);                 // hide
    for (long i = 0; i < 3; i++)
        e->points[i] = e->pos;
    e->turn_rate = 0;
    e->slash_count = 0;
    e->rush_count = 0;
    e->shock_frames = 0;
    e->howl_ptcl = 0;
    e->shock_ptcl[0] = 0;
    e->shock_ptcl[1] = 0;
    e->step = 0;
    e->timer = 0;
    e->aim = 0;
    e->speed = 0.0f;
    e->travelled = 0.0f;
    e->uv = 0;
    e->claw = (BiterObj *)THeap_heap_alloc(obj_heap, 0xE8);
    if (e->claw)
        damage_ctor_spheres(e->claw, e, e, &biter_claw_sphere, 1);
    e->ram = (BiterObj *)THeap_heap_alloc(obj_heap, 0xE4);
    if (e->ram) {
        TObjColli_ctor(e->ram, 0);
        entity_alloc_collision_spheres(e->ram, &biter_ram_sphere, 1);
    }
    e->hits = (BiterList *)syMalloc_wrap(sizeof(BiterList));
    if (e->hits)
        int_list_init_capacity(e->hits, 8);
    biter_update_center(e);
    e->phase = 1;
    biter_run_phase(e, e->phase, 4);
    return e;
}

static void *biter_dtor(Biter *e, short del) {
    if (e) {
        e->vt = biter_vt;
        biter_drop(&e->howl_ptcl);
        biter_drop(&e->shock_ptcl[0]);
        biter_drop(&e->shock_ptcl[1]);
        if (e->hits) {
            int_list_dtor_wrap(e->hits, 1);
            e->hits = 0;
        }
        if (e->claw) {
            TObjEneDD_Damage_dtor(e->claw, 1);
            e->claw = 0;
        }
        if (e->ram) {
            entity_free_collision_spheres(e->ram);
            TObjColli_dtor(e->ram, 1);
            e->ram = 0;
        }
        entity_free_collision_spheres(e);
        TMaterialFadeAlpha_dtor(&e->camera_fade, -1);
        color_fade_dtor(&e->fade, -1);
        TObjEneDD_ST_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

// ---- slots simples -----------------------------------------------------------------------------
static void biter_on_hit(Biter *e) {
    if (e->phase == 10)
        return;
    if (e->attacker_id < 0x1000) {
        BiterObj *p = get_player_by_id(e->attacker_id);
        if (p)
            TObjEneDD_ST_set_target_player(e, p);
        e->biter_flags |= B_REVENGE;
    }
    if (e->biter_flags & (B_FIRM | B_SHOCK))
        TObjEnemy_clear_damage_state(e);
    else
        biter_phase(e, 10);
}

static void biter_on_death(Biter *e) {
    if (e->phase != 11)
        biter_phase(e, 11);
}

// électrisation : halo suivi à chaque image, puis fin du compte
static void biter_update_shock(Biter *e) {
    if (!(e->biter_flags & B_SHOCK)) {
        biter_drop(&e->shock_ptcl[0]);
        biter_drop(&e->shock_ptcl[1]);
        return;
    }
    if (e->shock_frames < 1)
        e->biter_flags &= ~B_SHOCK;
    else {
        Vec3f p = e->pos;
        p.y += 10.0f;
        if (difficulty == 3)
            biter_emit(&e->shock_ptcl[0], &p, P_SHOCK_ULT);
        else {
            biter_emit(&e->shock_ptcl[0], &p, P_SHOCK);
            biter_emit(&e->shock_ptcl[1], &p, P_SPARK);
        }
    }
    e->shock_frames--;
}

static void biter_run_task(Biter *e) {
    if (is_edit_mode()) {
        biter_vt_call(e, 110);
        return;
    }
    if (((FnL184a)e->vt[2 + 89])(e) != 4) {               // 4 : immobilisé
        biter_vt_call(e, 91);                             // update_phase
        e->uv = (e->uv + 12) & 0xFF;
    }
    biter_update_shock(e);
    biter_update_center(e);
    LockOn_offer_object_as_target_wrap(e);
    biter_vt_call(e, 106);                                // repère radar
}

// ---- rayon (GC 803023B0) -----------------------------------------------------------------------
static void biter_spawn_beam(Biter *e) {
    BiterBeam *b = (BiterBeam *)THeap_heap_alloc(obj_heap, sizeof(BiterBeam));
    if (b == 0)
        return;
    TObjEneDD_Damage_ctor(b, e, e);
    b->vt = biter_beam_vt;
    b->name = biter_beam_name;
    b->size = sizeof(BiterBeam);
    b->pos = e->points[0];
    b->dir.x = njSin(e->aim);
    b->dir.y = 0.0f;
    b->dir.z = njCos(e->aim);
    b->hits = e->hits;                                    // comme le GC : liste non vidée
    b->length = 0.0f;
    b->cursor = 0.0f;
    b->power = (float)MOVE->beam_power;
    b->frames = 0;
    if (b->spheres)
        b->spheres->shape = 1;
    long a[3];
    a[0] = 0;
    a[1] = e->aim - 0x4000;
    a[2] = 0x4000;
    b->ptcl = biter_particle(&b->pos, a, P_BEAM, 0, 0x32, 2);          // 0x32 : valeur GC
}

static void *biter_beam_dtor(BiterBeam *b, short del) {
    if (b) {
        b->vt = biter_beam_vt;
        biter_drop(&b->ptcl);
        TObjEneDD_Damage_dtor(b, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, b);
    }
    return b;
}

static void biter_beam_run_task(BiterBeam *b) {
    b->frames++;
    if (b->ptcl == 0 || b->spheres == 0 || b->frames > BEAM_LIFE) {
        b->flags |= 1;
        return;
    }
    Vec3f end = b->pos;
    end.x += b->dir.x * BEAM_STEP;
    end.z += b->dir.z * BEAM_STEP;
    b->length += BEAM_STEP;
    while (b->length > b->cursor) {
        Vec3f p = b->pos;
        p.x += b->cursor * b->dir.x;
        p.z += b->cursor * b->dir.z;
        TParticleCtrl_set_position(b->ptcl, &p);
        b->cursor += 16.0f;
    }
    b->cursor -= BEAM_STEP;
    b->length -= BEAM_STEP;
    if (csnVector(&b->pos, &end, 0x16EF)) {               // décor (masque du rayon du Bringer DC ; GC 0x1EFF)
        b->flags |= 1;
        return;
    }
    b->pos = end;
    b->spheres->r0 = 2.5f;
    b->spheres->r1 = 2.5f;
    entity_collide_with_objects(b);
    if (b->spheres->flags & OBJECT_HIT) {
        b->flags |= 1;
        return;
    }
    BiterPush push;
    push.push = 3.0f;
    push.flags = 3;                                       // joueurs et ennemis
    BiterHit h;
    h.kind = 0;
    h.power = b->power;
    attack_probe_hit_targets(b, &push, &h, b->hits);
}

// ---- attaques ----------------------------------------------------------------------------------
// joueurs de cette console percutés, une fois chacun (GC 800195E8 : player_type 1) ; 1 au contact
static long biter_ram_hit(Biter *e) {
    BiterObj *r = e->ram;
    if (r == 0 || r->spheres == 0 || e->hits == 0)
        return 0;
    r->pos = e->pos;
    collision_hit_list_clear();
    entity_collide_with_players(r);
    if (!(r->spheres->flags & CHARA_HIT))
        return 0;
    for (long i = 0; i < 16; i++) {
        BiterObj *t = collision_hit_list[i];
        if (t == 0)
            break;
        if (t->player_type != 1 || !int_list_add_unique(e->hits, (long)t))
            continue;
        BiterHit h;
        if (e->biter_flags & B_SHOCK) {
            h.kind = difficulty == 3 ? KIND_DEATH : KIND_THUNDER;
            h.power = (float)MOVE->shock_power;
        } else {
            h.kind = 0;
            h.power = (float)MOVE->rush_power;
        }
        ((BiterRecv)VT184A(t, 25))(t, e, 0, h);
        if (!(t->entity_flags & 0x4000000))               // pas invincible
            t->entity_flags |= 0x600;                     // touché et renversé
        void *push = THeap_heap_alloc(obj_heap, 0x38);
        if (push)
            bringer_rush_ctor(push, e, e, t, 12.0f);
    }
    return 1;
}

static void biter_slash_hit(Biter *e) {
    BiterObj *c = e->claw;
    if (e->motion_frame < 10.8f || e->motion_frame > 13.0f || c == 0 || c->spheres == 0)
        return;
    c->angle_y = e->angle_y;
    c->pos = e->points[1];
    entity_update_collision_spheres(c);
    BiterPush push;
    push.push = (float)*(short *)biter_bp.attack;
    push.flags = ((FnL184a)e->vt[2 + 105])(e) ? 3 : 1;    // en confusion : les ennemis aussi
    attack_probe_hit_targets2(c, &push, e->hits);
}

static void biter_confuse(Biter *e) {
    long n = num_players;
    for (long i = 0; i < n; i++) {
        BiterObj *p = entity_list[i];
        if (!entity_is_alive(p) || vec3_dist_sq_xz(&e->center, &p->pos) > e->confuse_range * e->confuse_range
            || csnLookAt(&e->center, &p->center) || entity_rand_float(e) > e->confuse_chance)
            continue;
        BiterHit h;
        h.kind = KIND_CONFUSE;
        h.power = 1.0f;
        ((BiterRecv)VT184A(p, 25))(p, e, 0, h);
    }
}

// vise le joueur visible le plus loin, à moins de 300
static long biter_aim_farthest(Biter *e) {
    long n = num_players;
    float best = 0.0f;
    long id = 0xFFFF;
    for (long i = 0; i < n; i++) {
        BiterObj *p = entity_list[i];
        if (!entity_is_alive(p))
            continue;
        float d = vec3_dist_sq_xz(&e->center, &p->pos);
        if (d < TARGET_RANGE * TARGET_RANGE && d > best && !csnLookAt(&e->center, &p->center)) {
            id = p->entity_id;
            best = d;
        }
    }
    if (id == 0xFFFF) {
        TObjEneDD_ST_clear_target(e);
        return 0;
    }
    TObjEneDD_ST_set_target_id(e, (unsigned short)id);
    biter_face(e);
    e->aim = biter_dir_angle(e) & 0xFFFF;
    return 1;
}

// ---- phases -------------------------------------------------------------------------------------
// ev : 4 entrée, 0 image, 3 transition, 5 sortie (TObjEnemy_set_phase, TObjEneDD_update_phase)
static void biter_state_hidden(Biter *e, long ev) {
    if (ev == 4) {
        enemy_set_ai_state(e, 1);
        e->biter_flags |= B_HIDDEN;
        biter_untargetable(e);
        e->pos = e->spawn_pos;
    } else if (ev == 3 && TObjEneDD_ST_check_target_or_retarget(e, TARGET_RANGE)) {
        biter_face(e);
        e->angle_y = biter_dir_angle(e);
        biter_phase(e, e->runner ? 3 : 2);
    }
}

static void biter_at_spawn(Biter *e) {
    ((Fn184a)FADE(e->fade, 3))(&e->fade);                 // hide
    e->pos = e->spawn_pos;
    e->prev_pos = e->pos;
    e->center = e->pos;
    e->slash_count = 0;
    e->rush_count = 0;
    biter_play(e, SE_RUN);
}

static void biter_state_walk_in(Biter *e, long ev) {
    switch (ev) {
    case 4:
        biter_enter(e, M_WALK, B_HIDDEN, B_FADING);
        biter_untargetable(e);
        biter_at_spawn(e);
        break;
    case 3:
        if (e->step == 2)
            biter_phase(e, 5);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        TObjEneDD_ST_check_target_or_retarget(e, TARGET_RANGE);
        e->timer++;
        if (e->step == 0) {
            if (e->timer > 20) {
                e->step = 1;
                e->motion_index = M_STOP;
                biter_play(e, SE_SKID);
            }
            biter_gallop(e);
            enemy_move_slide_snap_floor(e, e->target_dir.x, e->target_dir.z, 1.2f);
        } else if (e->step == 1) {
            if (TObjMotion_frame_reached(e, 21.0f))
                biter_dust(e);
            if (biter_motion_done(e))
                e->step = 2;
        }
        if (((BiterTest)FADE(e->fade, 5))(&e->fade)) {    // fondu entrant fini
            e->biter_flags &= ~B_FADING;
            biter_targetable(e);
            biter_collisions(e);
        }
        break;
    case 5:
        biter_targetable(e);
        break;
    }
}

// glissade de fin de course, commune à l'arrivée et à la charge ; 1 quand la motion d'arrêt est finie
static long biter_skid(Biter *e) {
    long done = 0;
    e->timer++;
    if (e->timer > 9) {
        e->motion_index = M_STOP;
        if (TObjMotion_frame_reached(e, 21.0f))
            biter_dust(e);
        done = biter_motion_done(e);
        e->speed *= 0.9f;
    }
    biter_ram_hit(e);
    enemy_move_probe_to_wall_snap_floor(e, e->target_dir.x, e->target_dir.z, e->speed);
    return done;
}

static void biter_ram_on(Biter *e, long on) {
    if (e->spheres == 0)
        return;
    if (on)
        e->spheres->flags |= RAM_FLAGS;
    else
        e->spheres->flags &= ~RAM_FLAGS;
}

static void biter_state_run_in(Biter *e, long ev) {
    switch (ev) {
    case 4:
        biter_enter(e, M_RUN, B_HIDDEN, B_FADING | B_FIRM);
        biter_ram_on(e, 1);
        biter_targetable(e);
        biter_at_spawn(e);
        if (e->hits)
            int_list_clear(e->hits);
        e->speed = MOVE->rush_speed;
        e->pos.x -= njSin(e->angle_y) * ARRIVAL;
        e->pos.z -= njCos(e->angle_y) * ARRIVAL;
        e->timer = (long)(ARRIVAL / e->speed);
        enemy_enable_obstacle_probe(e);
        break;
    case 3:
        if (e->step == 2)
            biter_phase(e, 5);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->step == 0) {
            biter_gallop(e);
            e->pos.x += njSin(e->angle_y) * e->speed;     // sans décor : il vient de derrière sa place
            e->pos.z += njCos(e->angle_y) * e->speed;
            biter_ram_hit(e);
            e->timer--;
            if (e->timer < 1) {
                e->step = 1;
                e->timer = 0;
                e->biter_flags &= ~B_FIRM;
                enemy_set_ai_state(e, 5);
                biter_play(e, SE_SKID);
            }
            biter_vt_call(e, 108);
        } else if (e->step == 1 && biter_skid(e))
            e->step = 2;
        if (((BiterTest)FADE(e->fade, 5))(&e->fade)) {
            e->biter_flags &= ~B_FADING;
            biter_collisions(e);
        }
        break;
    case 5:
        e->biter_flags &= ~B_FIRM;
        biter_ram_on(e, 0);
        enemy_disable_obstacle_probe(e);
        break;
    }
}

static void biter_state_lost(Biter *e, long ev) {
    switch (ev) {
    case 4:
        biter_enter(e, M_WAIT, B_HIDDEN | B_FADING | B_FIRM, 0);
        enemy_set_ai_state(e, 4);
        biter_untargetable(e);
        break;
    case 3:
        if (e->step == 2)
            biter_phase(e, 5);
        else if (e->step == 3)
            biter_phase(e, 1);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->step == 0) {
            if (TObjEneDD_ST_check_target_or_retarget(e, TARGET_RANGE))
                e->step = 2;
            else {
                e->timer++;
                if (e->timer >= 60) {
                    e->step = 1;
                    ((Fn184a)FADE(e->fade, 2))(&e->fade); // show
                    e->biter_flags |= B_FADING;
                }
            }
        } else if (e->step == 1 && ((BiterTest)FADE(e->fade, 4))(&e->fade))
            e->step = 3;
        biter_land(e);
        break;
    }
}

static void biter_state_approach(Biter *e, long ev) {
    switch (ev) {
    case 4:
        biter_enter(e, M_WALK, B_HIDDEN | B_FADING | B_FIRM, 0);
        biter_targetable(e);
        break;
    case 3:
        if (e->target_entity == 0)
            biter_phase(e, 4);
        else if (e->target_distance >= MOVE->rush_range && e->rush_count < 2)
            biter_phase(e, 6);
        else if (e->step == 1)
            biter_phase(e, 7);
        break;
    case 0: {
        TObjMotion_advance_motion(e);
        if (biter_track(e))
            biter_face(e);
        long to = biter_dir_angle(e);
        e->angle_y = angle_approach(e->angle_y, to, 0x300);
        biter_twist(e, to);
        float s = njSin(e->angle_y), c = njCos(e->angle_y);
        if (e->target_distance > (float)MOVE->slash_range)
            enemy_move_probe_to_wall_snap_floor(e, s, c, MOVE->walk_speed);
        else if (e->target_dir.x * s + e->target_dir.z * c >= njCos(0x1800))
            e->step = 1;                                  // à portée et de face
        biter_collisions(e);
        if ((TObjMotion_frame_reached(e, 7.0f) || TObjMotion_frame_reached(e, 21.0f)) && !biter_splash(e, &e->pos))
            biter_play(e, SE_WALK);
        break;
    }
    }
}

static void biter_state_rush(Biter *e, long ev) {
    switch (ev) {
    case 4:
        biter_enter(e, M_READY, B_HIDDEN | B_FADING, B_FIRM);
        e->speed = MOVE->rush_speed;
        e->travelled = 0.0f;
        if (e->hits)
            int_list_clear(e->hits);
        enemy_enable_obstacle_probe(e);
        break;
    case 3:
        if (e->step == 3) {
            e->slash_count = 0;
            e->rush_count++;
            e->biter_flags &= ~B_REVENGE;
            if (!biter_try_howl(e) && !biter_try_beam(e))
                biter_phase(e, 5);
        }
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->step == 0) {                               // il gratte le sol et se tourne
            if (TObjMotion_frame_reached(e, 16.0f) || TObjMotion_frame_reached(e, 26.0f)) {
                biter_play(e, SE_RUN);
                biter_dust(e);
            }
            if (biter_motion_done(e)) {
                e->motion_index = M_RUN;
                e->step = 1;
                biter_ram_on(e, 1);
            }
            if (TObjEneDD_ST_check_target_visible(e))
                biter_face(e);
            e->angle_y = angle_approach(e->angle_y, biter_dir_angle(e), 0x280);
            biter_twist(e, e->angle_y);
            biter_collisions(e);
        } else if (e->step == 1) {
            float k = MOVE->rush_speed;
            biter_gallop(e);
            if (biter_track(e))
                biter_face(e);
            long stop = enemy_probe_obstacle_ahead(e, e->target_dir.x, e->target_dir.z, k * 30.0f) != 0;
            enemy_move_probe_to_wall_snap_floor(e, e->target_dir.x, e->target_dir.z, k);
            e->travelled += k;
            if (enemy_is_blocked_for(e, 1))
                stop = 1;
            entity_collide_with_objects(e);
            if (e->spheres && (e->spheres->flags & OBJECT_HIT))
                stop = 1;
            if (biter_ram_hit(e))
                stop = 1;
            if (TObjEneDD_ST_check_target_visible(e) && e->target_entity) {
                Vec3f d = e->target_entity->pos;          // cible dépassée
                d.x -= e->pos.x;
                d.y -= e->pos.y;
                d.z -= e->pos.z;
                if (vec3_normalize_xz(&d) >= 30.0f && d.x * njSin(e->angle_y) + d.z * njCos(e->angle_y) < 0.0f)
                    stop = 1;
            }
            if (stop || e->travelled >= MOVE->rush_length) {
                e->step = 2;
                e->timer = 0;
                enemy_set_ai_state(e, 5);
                biter_play(e, SE_SKID);
            }
        } else if (e->step == 2 && biter_skid(e)) {
            e->biter_flags &= ~B_FIRM;
            e->step = 3;
        }
        break;
    case 5:
        e->biter_flags &= ~B_FIRM;
        biter_ram_on(e, 0);
        enemy_disable_obstacle_probe(e);
        break;
    }
}

static void biter_state_slash(Biter *e, long ev) {
    switch (ev) {
    case 4:
        biter_enter(e, M_SLASH, B_HIDDEN | B_FADING, B_FIRM);
        if (e->hits)
            int_list_clear(e->hits);
        e->rush_count = 0;
        break;
    case 3:
        if (e->step == 2) {
            e->slash_count++;
            if (e->slash_count >= 2) {
                e->slash_count = 0;
                e->biter_flags &= ~B_REVENGE;
            }
            if (!biter_try_beam(e))
                biter_phase(e, 5);
        }
        break;
    case 0:
        TObjMotion_advance_motion(e);
        biter_twist(e, e->angle_y);
        if (e->step == 0) {
            if (TObjMotion_frame_reached(e, 11.0f))
                biter_dust(e);
            biter_slash_hit(e);
            if (TObjMotion_frame_reached(e, 10.8f))
                biter_play(e, SE_SLASH);
            if (biter_motion_done(e)) {
                e->motion_index = M_WAIT;
                e->step = 1;
                e->timer = 0;
            }
        } else if (e->step == 1) {
            e->timer++;
            if (e->timer >= MOVE->slash_rest)
                e->step = 2;
        }
        biter_land(e);
        break;
    }
}

static void biter_state_howl(Biter *e, long ev) {
    switch (ev) {
    case 4:
        biter_enter(e, M_HOWL, B_HIDDEN | B_FADING, B_FIRM);
        break;
    case 3:
        if (e->step == 1)
            biter_phase(e, 5);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (biter_motion_done(e))
            e->step = 1;
        else {
            if (e->howl_ptcl == 0) {
                if (TObjMotion_frame_reached(e, 1.0f))
                    biter_emit(&e->howl_ptcl, &e->pos, P_HOWL);
            } else if (TObjMotion_frame_reached(e, 45.0f))
                biter_drop(&e->howl_ptcl);
            else if (e->motion_frame >= 1.0f && e->motion_frame <= 45.0f) {
                Vec3f p = e->pos;
                p.y += 10.0f;
                TParticleCtrl_set_position(e->howl_ptcl, &p);
            }
            if (TObjMotion_frame_reached(e, 11.0f)) {
                biter_confuse(e);
                biter_play(e, SE_HOWL);
            }
        }
        biter_land(e);
        break;
    case 5:
        biter_drop(&e->howl_ptcl);
        break;
    }
}

// étapes : 0 choix de la cible, 1 se tourne, 2 tire, 4 fin
static void biter_state_beam(Biter *e, long ev) {
    switch (ev) {
    case 4:
        biter_enter(e, M_WALK, B_HIDDEN | B_FADING, B_FIRM);
        e->aim = 0;
        break;
    case 3:
        if (e->step == 4)
            biter_phase(e, 5);
        break;
    case 0: {
        TObjMotion_advance_motion(e);
        long step = e->step;
        if (step == 0)
            e->step = biter_aim_farthest(e) ? 1 : 4;
        else if (step == 1) {
            e->angle_y = angle_approach(e->angle_y, e->aim, 0x300);
            if ((e->angle_y & 0xFFFF) == e->aim) {
                e->step = 2;
                e->motion_index = M_BEAM;
            }
        } else if (step == 2) {
            if (biter_motion_done(e)) {
                e->step = 4;
                if (difficulty == 3) {                    // Ultime : jusqu'à trois tirs
                    e->timer++;
                    if (e->timer < 3 && biter_aim_farthest(e)) {
                        e->step = 0;
                        e->motion_index = M_WALK;
                    }
                }
            }
            if (TObjMotion_frame_reached(e, 14.0f)) {
                biter_spawn_beam(e);
                biter_play(e, SE_BEAM);
            }
            if (TObjMotion_frame_reached(e, 1.0f))
                biter_spawn(&e->points[0], P_MOUTH);
        }
        biter_land(e);
        break;
    }
    case 5:
        e->biter_flags &= ~B_REVENGE;
        break;
    }
}

static void biter_state_shock(Biter *e, long ev) {
    switch (ev) {
    case 4:
        biter_enter(e, M_HOWL, B_HIDDEN | B_FADING, B_FIRM);
        break;
    case 3:
        if (e->step == 1)
            biter_phase(e, 5);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (TObjMotion_frame_reached(e, 23.0f)) {
            Vec3f p = e->pos;
            long k = difficulty == 3 ? P_BURST_ULT : P_BURST;
            p.y += 10.0f;
            biter_spawn(&p, k);
            biter_spawn(&p, k + 1);
        }
        if (TObjMotion_frame_reached(e, 11.0f))
            biter_play(e, SE_HOWL);
        if (biter_motion_done(e)) {
            e->step = 1;
            e->biter_flags |= B_SHOCK;
            e->shock_frames = MOVE->shock_seconds * 30;
        }
        biter_land(e);
        break;
    }
}

static void biter_state_flinch(Biter *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = M_DAMAGE;
        TObjMotion_advance_motion(e);
        enemy_enable_obstacle_probe(e);
        break;
    case 3:
        if (biter_motion_done(e) && !biter_try_shock(e) && !biter_try_howl(e) && !biter_try_beam(e))
            biter_phase(e, e->flinch_return_phase);
        break;
    case 0: {
        TObjMotion_advance_motion(e);
        Vec3f v = e->velocity;
        float d = vec3_normalize_xz(&v);
        enemy_move_probe_to_wall_snap_floor(e, v.x, v.z, d);
        e->velocity.x *= 0.8f;
        e->velocity.z *= 0.8f;
        biter_collisions(e);
        break;
    }
    case 5:
        TObjEnemy_clear_damage_state(e);
        enemy_disable_obstacle_probe(e);
        break;
    }
}

static void biter_state_dying(Biter *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = M_DEAD;
        biter_flags(e, B_HIDDEN, B_FADING);
        biter_vt_call(e, 100);                            // plus de sphères
        enemy_on_defeated(e);                             // expérience, objet lâché
        enemy_fade_start_out(&e->fade);
        biter_play(e, SE_DEATH);
        e->step = 0;
        break;
    case 3:
        if (e->step == 2)
            e->flags |= 1;
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->step == 0) {
            if (biter_motion_done(e)) {
                enemy_death_effect_e8_ec(&e->center);
                snd_play_se_at_pos(SE_VANISH, &e->center, 0, 0);
                e->step = 1;
            }
        } else if (e->step == 1 && ((BiterTest)FADE(e->fade, 4))(&e->fade)) {   // fondu sortant fini
            TDeadSpot_Dark_create_8C108664(&e->pos, 0);
            e->step = 2;
        }
        break;
    case 5:
        e->flags |= 1;
        break;
    }
}

static void biter_run_phase(Biter *e, long phase, long ev) {
    switch (phase) {
    case 0:
        if (ev == 4)
            enemy_set_ai_state(e, 0);
        else if (ev == 3)
            biter_phase(e, 1);
        break;
    case 1: biter_state_hidden(e, ev); break;
    case 2: biter_state_walk_in(e, ev); break;
    case 3: biter_state_run_in(e, ev); break;
    case 4: biter_state_lost(e, ev); break;
    case 5: biter_state_approach(e, ev); break;
    case 6: biter_state_rush(e, ev); break;
    case 7: biter_state_slash(e, ev); break;
    case 8: biter_state_howl(e, ev); break;
    case 9: biter_state_beam(e, ev); break;
    case 10: biter_state_flinch(e, ev); break;
    case 11: biter_state_dying(e, ev); break;
    case 12: biter_state_shock(e, ev); break;
    }
}

// ---- rendu ----------------------------------------------------------------------------------------
// appelée pour chaque nœud, matrice du nœud en place : torsion du cou et relevé des points
static void biter_node_callback(void *node) {
    static Vec3f origin;
    switch (biter_node) {
    case 8:
        njRotateX(0, biter_node_angle);
        break;
    case 12:
    case 22:
    case 32:
        enemy_camera_calc_point(&origin, biter_node_out++);
        break;
    }
    biter_node++;
}

static void biter_matrix(Biter *e) {
    njPushMatrixEx();
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    njScale(0, BODY_SCALE, BODY_SCALE, BODY_SCALE);
}

static void biter_render(Biter *e) {
    long vis = 0;
    if (is_edit_mode()) {
        biter_render_edit_mode(e);
        return;
    }
    if (!(e->biter_flags & B_HIDDEN)) {
        if (is_online_game())
            vis = ((BiterView3)e->vt[2 + 12])(e, online_view_near, online_view_far, 15.0f);
        else
            vis = ((BiterView2)e->vt[2 + 11])(e, 400.0f, 15.0f) != 0;
    }
    if (!vis) {
        for (long i = 0; i < 3; i++)
            e->points[i] = e->center;
        return;
    }
    Vec3f s;
    s.x = 2.0f;
    s.y = 1.0f;
    s.z = 5.0f;
    TObjEneDD_draw_ground_shadow(e, &s);
    TObjEneDD_set_simple_light(e);
    biter_node = 0;
    biter_node_angle = e->turn_rate;
    biter_node_out = e->points;
    saved_nj_control_3d_flag = _nj_control_3d_flag_;
    nj_control_3d_clear_0x400();
    enemy_draw_select_render_state();
    camera_fade_update(&e->camera_fade);
    long near_camera = camera_fade_check(&e->camera_fade, &e->center);
    BiterFade *f = e->biter_flags & B_FADING ? &e->fade : near_camera ? &e->camera_fade : 0;
    if (f)
        ((Fn184a)FADE(*f, 6))(f);                         // begin_material
    if (biter_uv)
        strip_uv_scroll_from_base(biter_uv, (short)e->uv, 0);
    njSetTexture(e->texlist);
    biter_matrix(e);
    set_object_node_callback(biter_node_callback);
    if (vis == 1)
        entity_draw_simple_motion(e);
    else
        entity_draw_easy_motion(e);
    set_object_node_callback(0);
    njPopMatrixEx();
    if (f)
        ((Fn184a)FADE(*f, 7))(f);                         // end_material
    FUN_8c39ec04();
    _nj_control_3d_flag_ = saved_nj_control_3d_flag;
    TObjEneDD_restore_area_light(e);
}

static void biter_render_edit_mode(Biter *e) {
    if (!((BiterView2)e->vt[2 + 11])(e, 400.0f, 15.0f))
        return;
    enemy_draw_select_render_state();
    njSetTexture(e->texlist);
    biter_matrix(e);
    njCnkSimpleDrawObject(e->model);
    njPopMatrixEx();
    FUN_8c39ec04();
}

}
