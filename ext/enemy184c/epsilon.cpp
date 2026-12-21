// Phase 184, lot C : Epsilon et ses quatre gardes (type 0xE0 de la zone 35, la Tour) de PSO Ep1&2 GameCube sur
// le DC. À ne pas confondre avec le Sinow Zoa, 0xE0 dans les autres zones.
//
// Réécriture DC de TObjEneEpsilonBody et TObjEneEpsilonGuard (GC 8035CE68..80362454), d'après le comportement
// lu dans PsoV3.dol. Aucun code GC recopié : les phases sont écrites avec les fonctions DC de TObjEneDD_ST ; les
// enfants suivent la Canadine DC (decomp/tests/mwshc/units/TObjEneMe1Canadin.cpp).
//
// Objets : TObjEneDD_ST (0x3DC) + champs propres (include/epsilon.h), 0x498 et 0x444 octets.
// Vtables : copies de celle de TObjEneDD_ST (8C26DB1C, 2 + 110 mots) faites au chargement, slots remplacés.
// Corps : 0 attente, 1 apparition, 2 rayon (fermé), 3 ouverture, 4 ouvert (gardes en orbite, boucliers),
// 5 fermeture, 6 anneau et changement de couleur, 7 disparition, 8 recul, 9 mort.
// Garde : 0 rangé, 1 écartement, 2 orbite, 3 retour, 4 mort, 5 fin.
// Placement : param1 + 0,5 vitesse ; param2 + 512 rotation ; param3 + 20 secondes de rayon ; param4 + 20
// secondes d'ouverture (5 au moins). Tous nuls dans les quêtes de la Tour.
// Identifiants : les gardes prennent ceux du corps + 1 à + 4 : la table de création doit en réserver 4.
// @flags -O4
// @bml184c bm_ene_epsilon.bml zone184c_epsilon.bml
// @se184c 0x0003AD43 0x0003AD4C 0x0003A846 0x0003A349 0x00039F4A 0x0003A344 0x0003A345 0x0003A64B 0x0003BC47 0x0003A348
#include "include/enemy184c.h"
#include "include/epsilon.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04, *tl_07;                               // 8C45C994, 8C45C9A0
extern long num_players, num_enemies;                     // 8C478374, 8C478378
extern EpBase *entity_list[];                             // 8C477D40
extern EpBase *collision_hit_list[16];                    // 8C478380
extern unsigned long *particle_entries;                   // 8C47FC00 (0x98 octets par entrée)
extern unsigned long _nj_control_3d_flag_;                // 8C58C910
extern unsigned long saved_nj_control_3d_flag;            // 8C480060
extern void *TObjEneDD_ST_vtable[];                       // 8C26DB1C (2 + 110 mots)
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C994 tl_04
// @sym 8C45C9A0 tl_07
// @sym 8C478374 num_players
// @sym 8C478378 num_enemies
// @sym 8C477D40 entity_list
// @sym 8C478380 collision_hit_list
// @sym 8C47FC00 particle_entries
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C480060 saved_nj_control_3d_flag
// @sym 8C26DB1C TObjEneDD_ST_vtable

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
void *TMaterialFadeAdditive_ctor(EpFade *f);                        // 8C114B30
// @sym 8C114B30 TMaterialFadeAdditive_ctor
void *TMaterialFadeAdditive_dtor(EpFade *f, short del);             // 8C114B58
// @sym 8C114B58 TMaterialFadeAdditive_dtor
void *TMaterialFadeAlpha_ctor(EpFade *f);                           // 8C1783F4
// @sym 8C1783F4 TMaterialFadeAlpha_ctor
void *TMaterialFadeAlpha_dtor(EpFade *f, short del);                // 8C178424
// @sym 8C178424 TMaterialFadeAlpha_dtor
void camera_fade_update(EpFade *f);                                 // 8C178490
// @sym 8C178490 camera_fade_update
long camera_fade_check(EpFade *f, Vec3f *p);                        // 8C1784E0
// @sym 8C1784E0 camera_fade_check
void enemy_fade_start_appear(EpFade *f);                            // 8C114B94
// @sym 8C114B94 enemy_fade_start_appear
void enemy_tint_proxy_init(void);                                     // 8C0C798C
// @sym 8C0C798C enemy_tint_proxy_init
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);// 8C03D954
// @sym 8C03D954 TBinModel_load_bml
void TBinModel_release(void *m, long a);                              // 8C03DF84
// @sym 8C03DF84 TBinModel_release
EpPointTable *motion_point_table_init(EpPointTable *t, long channels, float a, float b, float step);// 8C11926C
// @sym 8C11926C motion_point_table_init
void *motion_point_table_dtor(EpPointTable *t, short del);          // 8C119324
// @sym 8C119324 motion_point_table_dtor
void motion_point_table_fill_nodes(EpPointTable *t, NjObject *o, void *motion, long n0, long n1);// 8C119410
// @sym 8C119410 motion_point_table_fill_nodes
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
void TObjEnemy_setup_collision_spheres(void *e, EpSphere *s, long n);// 8C05B2BC
// @sym 8C05B2BC TObjEnemy_setup_collision_spheres
void TObjEnemy_init_battle_params(void *e, void *s, void *a, void *r);// 8C05BCAC
// @sym 8C05BCAC TObjEnemy_init_battle_params
void TObjEnemy_set_drop_rt_index(void *e, long i);                    // 8C05BC88
// @sym 8C05BC88 TObjEnemy_set_drop_rt_index
void TObjEnemy_set_phase(void *e, long phase);                        // 8C05A200
// @sym 8C05A200 TObjEnemy_set_phase
void TObjEnemy_clear_damage_state(void *e);                           // 8C05A480
// @sym 8C05A480 TObjEnemy_clear_damage_state
void *entity_alloc_collision_spheres(void *e, EpSphere *s, long n); // 8C0523F4
// @sym 8C0523F4 entity_alloc_collision_spheres
void entity_free_collision_spheres(void *e);                          // 8C052480
// @sym 8C052480 entity_free_collision_spheres
void entity_collide_with_players(void *e);                            // 8C0524FC
// @sym 8C0524FC entity_collide_with_players
void collision_hit_list_clear(void);                                  // 8C0540C0
// @sym 8C0540C0 collision_hit_list_clear
void TObjEneDD_ST_init_retarget_interval(void *e, long n);            // 8C05C2A0
// @sym 8C05C2A0 TObjEneDD_ST_init_retarget_interval
void TObjEneDD_ST_init_los_check_interval(void *e, long n);           // 8C05C518
// @sym 8C05C518 TObjEneDD_ST_init_los_check_interval
long TObjEneDD_ST_check_target_or_retarget(void *e, float range);     // 8C05C438
// @sym 8C05C438 TObjEneDD_ST_check_target_or_retarget
void TObjEneDD_ST_target_point_from_target(void *e);                  // 8C05C4E0
// @sym 8C05C4E0 TObjEneDD_ST_target_point_from_target
void TObjEneDD_ST_update_target_direction(void *e);                   // 8C05C130
// @sym 8C05C130 TObjEneDD_ST_update_target_direction
EpBase *get_entity_by_id(unsigned short id);                         // 8C0540E0
// @sym 8C0540E0 get_entity_by_id
void enemy_set_ai_state(void *e, long s);                             // 8C05A254
// @sym 8C05A254 enemy_set_ai_state
void enemy_on_defeated(void *e);                                      // 8C05A4F0
// @sym 8C05A4F0 enemy_on_defeated
void LockOn_offer_object_as_target_wrap(void *e);                     // 8C05A464
// @sym 8C05A464 LockOn_offer_object_as_target_wrap
void TObjMotion_set_motion(void *e, short m);                         // 8C01C838
// @sym 8C01C838 TObjMotion_set_motion
void TObjMotion_advance_motion(void *e);                              // 8C01C5F0
// @sym 8C01C5F0 TObjMotion_advance_motion
void *csnVector(Vec3f *a, Vec3f *b, long mask);                       // 8C011214
// @sym 8C011214 csnVector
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
void node_point_table_init(void *t, NjObject *o);                     // 8C0C72F0
// @sym 8C0C72F0 node_point_table_init
void node_point_table_dtor(void *t, short del);                       // 8C0C7400
// @sym 8C0C7400 node_point_table_dtor
NjObject *object_tree_get_node(NjObject *root, long n);               // 8C03F2CC
// @sym 8C03F2CC object_tree_get_node
void TBreakUpMdl_create(void *table, EpBreak *p, void *texlist, Vec3f *pos, long angle);// 8C108A0C
// @sym 8C108A0C TBreakUpMdl_create
void spawn_explosion_particles(Vec3f *p);                             // 8C10878C
// @sym 8C10878C spawn_explosion_particles
void particle_spawn_f8_at(Vec3f *p, long n);                          // 8C108850
// @sym 8C108850 particle_spawn_f8_at
void *TTecRaFoieExplosion_ctor(void *o, Vec3f *p, unsigned long tier, void *parent, float size);// 8C0B8330
// @sym 8C0B8330 TTecRaFoieExplosion_ctor
void TObjEnemy_init_as_child(void *e, void *parent);                  // 8C05A410
// @sym 8C05A410 TObjEnemy_init_as_child
long entity_send_set_entry_cleared(void *e);                          // 8C09EA34
// @sym 8C09EA34 entity_send_set_entry_cleared
void entity_set_attribute_machine(void *e);                           // 8C05B9E8
// @sym 8C05B9E8 entity_set_attribute_machine
void entity_set_collision_flags(void *e, long i, unsigned long f);    // 8C0545C8
// @sym 8C0545C8 entity_set_collision_flags
void entity_clear_collision_flags(void *e, long i, unsigned long f);  // 8C0545E8
// @sym 8C0545E8 entity_clear_collision_flags
void entity_set_collision_sphere_world_pos(void *e, Vec3f *p, long n);// 8C05B2DC
// @sym 8C05B2DC entity_set_collision_sphere_world_pos
void *enemy_move_slide_update_floor(void *e, float x, float z, float k);// 8C05B194
// @sym 8C05B194 enemy_move_slide_update_floor
void *TObjEneDD_ST_turn_and_move_slide_snap_floor(void *e, long step, float speed);// 8C05C8DC
// @sym 8C05C8DC TObjEneDD_ST_turn_and_move_slide_snap_floor
void TObjEneDD_ST_turn_toward_target_dir(void *e, long step);         // 8C05C760
// @sym 8C05C760 TObjEneDD_ST_turn_toward_target_dir
long entity_is_action_object(void *e);                                // 8C0B65F0
// @sym 8C0B65F0 entity_is_action_object
long entity_is_view_blocked(void *e, Vec3f *p);                       // 8C044438
// @sym 8C044438 entity_is_view_blocked
long entity_find_floor(void *e, Vec3f *p, Vec3f *normal);             // 8C052350
// @sym 8C052350 entity_find_floor
EpBase *get_player_by_id(long i);                                     // 8C021EF8
// @sym 8C021EF8 get_player_by_id
float vec3_normalize_xz(Vec3f *v);                                    // 8C0420DC
// @sym 8C0420DC vec3_normalize_xz
float TObjAction_take_physical_damage(void *e, void *src, float k);   // 8C0477B8
// @sym 8C0477B8 TObjAction_take_physical_damage
float TObjAction_receive_attack(void *e, void *src, EpSphere *s, EpHit h);// 8C047E80
// @sym 8C047E80 TObjAction_receive_attack
float TObjAction_receive_player_attack(void *e, void *src, EpSphere *s);// 8C048F80
// @sym 8C048F80 TObjAction_receive_player_attack
void TObjEneDD_update_collisions(void *e);                          // 8C05B4C8
// @sym 8C05B4C8 TObjEneDD_update_collisions
void enemy_draw_tinted(void *e, unsigned long color);                 // 8C0C7A34
// @sym 8C0C7A34 enemy_draw_tinted
void blend_mode_set_additive(void);                                   // 8C0C5674
// @sym 8C0C5674 blend_mode_set_additive
void blend_mode_set_alpha(void);                                      // 8C0C5690
// @sym 8C0C5690 blend_mode_set_alpha
void njDrawLine3D(EpLine *l, long n, unsigned long attr);             // 8C39B294
// @sym 8C39B294 njDrawLine3D
void njTranslate(void *m, float x, float y, float z);                 // 8C38F8FC
// @sym 8C38F8FC njTranslate
void njScale(void *m, float x, float y, float z);                     // 8C38B224
// @sym 8C38B224 njScale
void njCnkSimpleDrawMotion(NjObject *o, NjMotion *m, float frame);    // 8C3BAD2A
// @sym 8C3BAD2A njCnkSimpleDrawMotion

// ---- données propres ---------------------------------------------------------------------------
static const char ep_body_name[] = "TObjEneEpsilonBody";
static const char ep_guard_name[] = "TObjEneEpsilonGuard";
// ordre du BML GC (7 modèles, 4 motions)
enum { MD_CLOSED, MD_OPEN, MD_GUARD, MD_SHIELD, MD_RING, MD_BREAK_BODY, MD_BREAK_GUARD, MD_N };
static const char *const ep_models[MD_N] = {
    "re6_b_bcbody.nj", "re6_b_bal_body.nj", "re6_b_claw_body.nj", "bc1_bc_body.nj", "bc2_body.nj",
    "re6_hahen1.nj", "re6_b1_hahen2.nj" };
static const char *const ep_motions[4] = {
    "body_wait_re6_b_bcbody.njm", "bal_wait_re6_b_bal_body.njm", "claw_wait_re6_b_claw_body.njm",
    "bc_rot_bc1_bc_body.njm" };
static const BmlDesc184c ep_bml = { "zone184c_epsilon.bml", ep_models, ep_motions, MD_N, 4 };
// tables de motions (kind : moitié basse = mode, 1 boucle ; haute = suite)
static EpMotionDef ep_body_motions[2] = { { 1, 0, 0.3f, 0 }, { 0x00010001, 1, 0.6f, 0 } };
static EpMotionDef ep_guard_motions[1] = { { 1, 2, 1.0f, 0 } };
// sphères (DC : bits >= 0x100 décalés d'un rang, 0x8003 -> 0x10003)
static EpSphere ep_body_spheres[2] = {
    { { 0.0f, 12.0f, 0.0f }, 12.0f, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f },     // ouvert
    { { 0.0f, 12.0f, 0.0f }, 20.0f, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f } };   // fermé
static EpSphere ep_guard_sphere = { { 0.0f, 12.0f, 0.0f }, 2.0f, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f };
static EpSphere ep_shield_sphere = { { 0.0f, 12.0f, 0.0f }, 36.0f, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f };
struct EpVariant { float search_radius; float f_04; long turn; long f_0C[4]; };
static EpVariant ep_variant = { 150.0f, 0.5555555f, 0x400, { 0, 0, 0, 0 } };
static EpBreak ep_break = { 20, 0.05f, 1.2f, 0.9f, 0.12f, 0.55f, 0.5f };
// mouvement de repli, sans la table GC
static const EpBodyMove ep_body_move0 = { 0.0f, 1.5f, 500.0f, 0.0f, 0.0f, 0.0f, 210, 50, 30, 30, 0, 0 };
static const EpGuardMove ep_guard_move0 = { 50.0f, 2.0f, 1.5f, 300.0f, 0.0f, 0.0f, 30, 0, 0, 0, 0, 0 };

static const Vec3f ep_colors[4] = {                       // rouge, bleu, jaune, violet
    { 255.0f, 0.0f, 0.0f }, { 0.0f, 0.0f, 255.0f }, { 255.0f, 255.0f, 0.0f }, { 255.0f, 0.0f, 255.0f } };
static const unsigned char ep_tech_kind[4] = { 1, 2, 3, 5 };         // attaque sans effet sur la couleur ; celle des boucliers
static const unsigned char ep_special_type[4] = { 9, 7, 10, 11 };    // spécial d'arme sans effet
// tirage des boucliers : un bit par garde (5 chances sur 20 de n'en lever aucun)
static const unsigned char ep_shield_sets[20] = { 0, 0, 0, 0, 0, 1, 2, 4, 8, 3, 5, 9, 6, 10, 12, 7, 11, 13, 14, 15 };
static const unsigned char ep_aim_order[4] = { 2, 0, 1, 3 };         // rang de distance visé, tour à tour
static const unsigned char ep_claw_nodes[4] = { 0x1C, 0x26, 0x30, 0x3A };
#define EP_TINTS 9
static const unsigned char ep_tint_nodes[EP_TINTS][2] = {            // modèle, nœud dont la matière prend la couleur
    { MD_CLOSED, 1 }, { MD_CLOSED, 0x1D }, { MD_CLOSED, 0x27 }, { MD_CLOSED, 0x31 }, { MD_CLOSED, 0x3B },
    { MD_OPEN, 1 }, { MD_GUARD, 1 }, { MD_SHIELD, 0 }, { MD_RING, 0 } };
// entrées de particules DC voisines, sans la table GC : anneau, bouclier, fermeture
static const long ep_dc_ptcl[EXT184C_PTCL_N] = { 0xD3, 0xD0, 0xD3 };

#define SE_HUM (SE_BASE + 0)                        // GC 0x4003AD43 : bourdonnement, entretenu
#define SE_BURST (SE_BASE + 1)                      // GC 0x4003AD4C : explosion d'un corps ou d'un garde
#define SE_SHIELD (SE_BASE + 2)                     // GC 0x4003A846 : bouclier, entretenu
#define SE_RING (SE_BASE + 3)                       // GC 0x4003A349 : anneau, entretenu
#define SE_RING_END (SE_BASE + 4)                   // GC 0x40039F4A
#define SE_CLOSE (SE_BASE + 5)                      // GC 0x4003A344
#define SE_LAUNCH (SE_BASE + 6)                     // GC 0x4003A345 : sortie des gardes
#define SE_CUE (SE_BASE + 7)                        // GC 0x4003A64B : annonce d'ouverture ou de fermeture
#define SE_AIM (SE_BASE + 8)                        // GC 0x4003BC47 : visée, entretenu
#define SE_BEAM (SE_BASE + 9)                       // GC 0x4003A348
#define SE_HIT_PLAYER 0x20028                       // GC 0x4002A828 : celui de Foie, banque commune du DC

#define B_HIDDEN 1
#define B_CLOSED 2
#define B_OPEN_DONE 4
#define B_BEAM_DONE 8
#define B_HIT 0x10
#define B_HELD 0x20                                 // un garde est bloqué par un joueur : l'orbite attend
#define B_FIRM 0x40
#define B_ALONE 0x80                                // personne à 400
#define B_BEAM 0x100
#define B_RING 0x200
#define B_SHIELDS 0x400
#define B_DEAD 0x800

#define G_LAUNCH 1
#define G_ORBIT 2
#define G_FREE 4
#define G_RETURN 8
#define G_DOCKED 0x10
#define G_SHIELD 0x20
#define G_DYING 0x40
#define G_HELD 0x80
#define G_REVERSE 0x100
#define G_SPREAD 0x200

#define EP_VT 112
#define EP_RANGE 400.0f
#define EP_HEIGHT 24.0f
#define NO_ID 0xFFFF
#define PLAYER_HIT 0x100000                         // bits de contact DC des sphères
#define PLAYER_PUSH 0x800000
#define KIND_STUN 20

static BinModel *ep_model;
static EpPointTable *ep_claws[2];                   // points des pinces, deux nœuds par table
static void *ep_break_body, *ep_break_guard;        // tables de points des débris
static unsigned char *ep_tints[EP_TINTS];
static Bp184c ep_bp[EXT184C_BP_N];
static void *ep_body_vt[2 + EP_VT];
static void *ep_guard_vt[2 + EP_VT];

typedef void (*EpFn)(void *);
typedef long (*EpTest)(void *);
typedef void (*EpSet)(void *, long);
typedef void (*EpMiss)(void *, Vec3f *);
typedef long (*EpView2)(void *, float, float);
typedef long (*EpView3)(void *, float, float, float);
typedef float (*EpRecv)(void *, void *, EpSphere *, EpHit);
typedef void (*EpKnock)(void *, void *);
#define FADE(f, n) ((f).vt[2 + (n)])

static void *ep_body_dtor(Epsilon *e, short del);
static void ep_body_run_task(Epsilon *e);
static void ep_body_render(Epsilon *e);
static void ep_body_run_phase(Epsilon *e, long phase, long ev);
static void *ep_guard_dtor(EpGuard *g, short del);
static void ep_guard_run_task(EpGuard *g);
static void ep_guard_render(EpGuard *g);
static void ep_guard_run_phase(EpGuard *g, long phase, long ev);
static EpGuard *ep_guard_create(Epsilon *body, long i);
static void ep_init_vtables(void);

// ---- fonctions d'appui -------------------------------------------------------------------------
static void ep_nothing(void *e) {}
static long ep_zero(void *e) { return 0; }
static const char *ep_body_get_name(void *e) { return "Epsilon"; }
static const char *ep_guard_get_name(void *e) { return "Epsigard"; }

static void ep_call(EpBase *e, long n) { ((EpFn)e->vt[2 + n])(e); }
static void ep_targetable(EpBase *e) { ep_call(e, 102); }
static void ep_untargetable(EpBase *e) { ep_call(e, 101); }
static void ep_collisions(EpBase *e) { ep_call(e, 95); }
static void ep_miss(EpBase *e) { ((EpMiss)e->vt[2 + 31])(e, &e->center); }
static void ep_play(EpBase *e, long id) { snd_play_se_at_pos(id, &e->pos, 0, 0); }
static void ep_keep(EpBase *e, long id) { snd_play_se_for_owner(id, e, &e->pos, 0, 0); }

static const EpBodyMove *ep_move(void) {
    return ep_bp[EXT184C_BP_BODY].move ? (const EpBodyMove *)ep_bp[EXT184C_BP_BODY].move : &ep_body_move0;
}
static const EpGuardMove *ep_gmove(void) {
    return ep_bp[EXT184C_BP_GUARD].move ? (const EpGuardMove *)ep_bp[EXT184C_BP_GUARD].move : &ep_guard_move0;
}

static void ep_update_center(EpBase *e) {
    e->center = e->pos;
    e->center.y += EP_HEIGHT;
    e->effect_pos = e->center;
}

static void *ep_particle(Vec3f *p, long k) {
    static const long none[3] = { 0, 0, 0 };
    const unsigned long *t = ext184c_ptcl_table ? ext184c_ptcl_table + k * EXT184C_PTCL_WORDS
                                                : particle_entries + ep_dc_ptcl[k] * EXT184C_PTCL_WORDS;
    void *c = THeap_heap_alloc(obj_heap, 0x68);
    if (c)
        TParticleCtrl_ctor4(c, p, none, t, 0, 0, 0, 0, 0);
    return c;
}

static void ep_drop(void **o) {                           // fin demandée d'un objet possédé
    if (*o) {
        ((EpBase *)*o)->flags |= 1;
        *o = 0;
    }
}

static void ep_set_tint(const Vec3f *c) {                 // matières colorées : octets bleu, vert, rouge
    for (long i = 0; i < EP_TINTS; i++) {
        unsigned char *p = ep_tints[i];
        if (p) {
            p[0] = (unsigned char)(long)c->z;
            p[1] = (unsigned char)(long)c->y;
            p[2] = (unsigned char)(long)c->x;
        }
    }
}

static long ep_bams(float x, float z) { return (long)(atan2f(x, z) * 65536.0f / 6.283184f); }

// ---- chargement --------------------------------------------------------------------------------
static void *ep_break_table(long model) {
    void *t = syMalloc_wrap(12);
    if (t)
        node_point_table_init(t, ep_model->entry[model].object);
    return t;
}

static long ep_model_complete(BinModel *m) {
    long i;
    if (m->entry == 0 || m->motion == 0)
        return 0;
    for (i = 0; i < MD_N; i++)
        if (m->entry[i].object == 0)
            return 0;
    for (i = 0; i < 4; i++)
        if (m->motion[i].motion == 0)
            return 0;
    return 1;
}

void ext184c_epsilon_load_assets(void) {
    long i;
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m)
        TBinModel_load_bml(m, 1, &ep_bml, 0, 0, 0);
    if (m && !ep_model_complete(m)) {                     // fichier absent ou illisible : pas d'Epsilon
        TBinModel_release(m, 1);
        m = 0;
    }
    ep_model = m;
    if (m == 0)
        return;
    for (i = 0; i < EXT184C_BP_N; i++)
        ext184c_bp_get(i, &ep_bp[i]);
    enemy_tint_proxy_init();
    // Le GC capture ces points au dessin ; la motion ne fait que monter et descendre : une image suffit.
    for (i = 0; i < 2; i++) {
        EpPointTable *t = (EpPointTable *)syMalloc_wrap(sizeof(EpPointTable));
        ep_claws[i] = t;
        if (t) {
            motion_point_table_init(t, 2, 0.0f, 0.0f, 1.0f);
            motion_point_table_fill_nodes(t, m->entry[MD_CLOSED].object, m->motion[0].motion, ep_claw_nodes[2 * i],
                                          ep_claw_nodes[2 * i + 1]);
        }
    }
    ep_break_body = ep_break_table(MD_BREAK_BODY);
    ep_break_guard = ep_break_table(MD_BREAK_GUARD);
    for (i = 0; i < EP_TINTS; i++) {
        NjObject *o = object_tree_get_node(m->entry[ep_tint_nodes[i][0]].object, ep_tint_nodes[i][1]);
        ep_tints[i] = o && o->model && o->model->plist ? o->model->plist + 4 : 0;
    }
    ep_init_vtables();
}

void ext184c_epsilon_release_assets(void) {
    long i;
    for (i = 0; i < 2; i++)
        if (ep_claws[i]) {
            motion_point_table_dtor(ep_claws[i], 1);
            ep_claws[i] = 0;
        }
    if (ep_break_body) {
        node_point_table_dtor(ep_break_body, 1);
        ep_break_body = 0;
    }
    if (ep_break_guard) {
        node_point_table_dtor(ep_break_guard, 1);
        ep_break_guard = 0;
    }
    for (i = 0; i < EP_TINTS; i++)
        ep_tints[i] = 0;
    if (ep_model) {
        TBinModel_release(ep_model, 1);
        ep_model = 0;
    }
}

// ---- gardes vus du corps -----------------------------------------------------------------------
static EpGuard *ep_get_guard(Epsilon *e, long i) {
    EpBase *g = e->guards[i] == NO_ID ? 0 : get_entity_by_id(e->guards[i]);
    return g && g->name == ep_guard_name ? (EpGuard *)g : 0;
}

static long ep_guard_stopped(EpGuard *g) { return (g->entity_flags & 0xA00) != 0; }
static long ep_guard_free(EpGuard *g) {
    return !ep_guard_stopped(g) && (g->bits & (G_DOCKED | G_SHIELD | G_FREE)) == G_FREE;
}

static void ep_guard_order(EpGuard *g, unsigned long bit) {
    g->bits |= bit;
    ep_call(g, 64);                                       // reset_all_status
}

// 1 si les quatre gardes sont dans l'état voulu ; un garde absent ne bloque pas (GC : pointeur nul lu)
enum { W_DOCKED, W_SPREAD, W_FREE };
static long ep_guards_are(Epsilon *e, long what) {
    for (long i = 0; i < 4; i++) {
        EpGuard *g = ep_get_guard(e, i);
        long ok;
        if (g == 0)
            continue;
        if (what == W_FREE)
            ok = ep_guard_free(g);
        else if (what == W_DOCKED)
            ok = !ep_guard_stopped(g) && (g->bits & G_DOCKED);
        else
            ok = !ep_guard_stopped(g) && g->phase == 1 && (g->bits & G_SPREAD);
        if (!ok)
            return 0;
    }
    return 1;
}

static void ep_order_all(Epsilon *e, unsigned long bit) {
    for (long i = 0; i < 4; i++) {
        EpGuard *g = ep_get_guard(e, i);
        if (g)
            ep_guard_order(g, bit);
    }
}

// position d'une pince dans le monde ; au sol du corps
static void ep_claw_pos(Epsilon *e, long i, Vec3f *out) {
    EpPointTable *t = ep_claws[i >> 1];
    *out = e->pos;
    if (t && t->points) {
        Vec3f p;
        njPushMatrixEx();
        njUnitMatrix(0);
        njTranslateEx(&e->pos);
        njRotateY(0, e->angle_y);
        njCalcPoint(0, &t->points[i & 1], &p);
        njPopMatrixEx();
        out->x = p.x;
        out->z = p.z;
    }
}

static long ep_launch_guards(Epsilon *e) {
    if (!ep_guards_are(e, W_DOCKED))
        return 0;
    long reverse = entity_rand_float(e) < 0.5f;
    for (long i = 0; i < 4; i++) {
        EpGuard *g = ep_get_guard(e, i);
        if (g == 0)
            continue;
        ep_claw_pos(e, i, &g->pos);
        g->angle_y = ep_bams(g->pos.x - e->pos.x, g->pos.z - e->pos.z);
        if (reverse)
            g->bits |= G_REVERSE;
        else
            g->bits &= ~G_REVERSE;
        ep_guard_order(g, G_LAUNCH);
    }
    return 1;
}

// ---- création du corps ---------------------------------------------------------------------------
static void ep_stance(Epsilon *e) {                       // modèle, motion et sphère du corps ouvert ou fermé
    long closed = (e->bits & B_CLOSED) != 0;
    e->model = ep_model->entry[closed ? MD_CLOSED : MD_OPEN].object;
    e->motion_index = (short)(closed ? 0 : 1);
    entity_set_collision_flags(e, closed, 1);
    entity_clear_collision_flags(e, 1 - closed, 1);
    TObjMotion_advance_motion(e);
}

static long ep_seconds(float p) {
    long n = (long)(p + 20.0f);
    return (n < 5 ? 5 : n) * 30;
}

void *ext184c_epsilon_create(void *rec) {
    long i;
    if (ep_model == 0)
        return 0;
    Epsilon *e = (Epsilon *)THeap_heap_alloc(obj_heap, sizeof(Epsilon));
    if (e == 0)
        return 0;
    TObjEneDD_ST_ctor(e, tl_04);
    for (i = sizeof(EpBase) / 4; i < (long)(sizeof(Epsilon) / 4); i++)
        ((long *)e)[i] = 0;
    e->vt = ep_body_vt;
    TMaterialFadeAlpha_ctor(&e->camera_fade);
    TMaterialFadeAdditive_ctor(&e->fade);
    e->name = ep_body_name;
    e->size = sizeof(Epsilon);
    TObjEnemy_call_init_from_enemy_entry(e, rec);
    e->speed = e->entry_param1 + 0.5f;
    if (e->speed < 0.0f)
        e->speed = 0.0f;
    e->turn = (long)(e->entry_param2 + 512.0f);
    e->beam_frames = ep_seconds(e->entry_param3);
    e->open_frames = ep_seconds(e->entry_param4);
    TObjEnemy_set_drop_rt_index(e, 0x54);                 // indice GC (phase 202 : tables Ep2 ; avant : 0x1C, Canadine)
    TObjEnemy_init_position(e);
    TObjEnemy_setup_collision_spheres(e, ep_body_spheres, 2);
    e->texlist = ep_model->entry[0].texlist;
    e->motion_table = ep_body_motions;
    e->motion_list = ep_model->motion;
    TObjMotion_set_motion(e, 0);
    e->bits = B_CLOSED;
    ep_stance(e);
    Bp184c *bp = &ep_bp[EXT184C_BP_BODY];
    TObjEnemy_init_battle_params(e, bp->stats, bp->attack, bp->resist);
    entity_set_attribute_machine(e);
    e->variant_params = &ep_variant;
    e->wall_margin = 10.0f;
    TObjEneDD_ST_init_retarget_interval(e, 30);
    TObjEneDD_ST_init_los_check_interval(e, 30);
    e->color = (long)(entity_rand_float(e) * 4.0f) & 3;
    e->rgb = ep_colors[e->color];
    e->beam_timer = e->beam_frames;
    e->open_timer = e->open_frames;
    e->shield_timer = ep_move()->shield_wait;
    e->aim_id = NO_ID;
    ep_update_center(e);
    for (i = 0; i < 4; i++) {
        EpGuard *g = ep_guard_create(e, i);
        e->guards[i] = g ? g->entity_id : NO_ID;
    }
    e->phase = 0;
    ep_body_run_phase(e, 0, 4);
    return e;
}

static void *ep_body_dtor(Epsilon *e, short del) {
    if (e) {
        e->vt = ep_body_vt;
        entity_free_collision_spheres(e);
        ep_drop(&e->ring_ptcl);
        ep_drop(&e->close_ptcl);
        for (long i = 0; i < 4; i++) {
            EpGuard *g = ep_get_guard(e, i);
            if (g)
                g->flags |= 1;
        }
        TMaterialFadeAdditive_dtor(&e->fade, -1);
        TMaterialFadeAlpha_dtor(&e->camera_fade, -1);
        TObjEneDD_ST_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

// ---- corps : coups reçus --------------------------------------------------------------------------
static long ep_armoured(Epsilon *e) { return (e->bits & (B_CLOSED | B_FIRM)) != 0; }

static float ep_body_physical(Epsilon *e, void *src, float k) {
    if (!ep_armoured(e))
        return TObjAction_take_physical_damage(e, src, k);
    ep_miss(e);
    return 0.0f;
}

static float ep_body_attack(Epsilon *e, void *src, EpSphere *s, EpHit h) {
    if (h.kind == KIND_STUN || (!ep_armoured(e) && h.kind != ep_tech_kind[e->color]))
        return TObjAction_receive_attack(e, src, s, h);
    ep_miss(e);
    return 0.0f;
}

static float ep_body_player_attack(Epsilon *e, EpBase *src, EpSphere *s) {
    if (src && src->entity_id != NO_ID && !ep_armoured(e) && !(e->entity_flags & 0x4000000)
        && !(s && (s->flags & 0x4000000)) && src->special_type != ep_special_type[e->color])
        return TObjAction_receive_player_attack(e, src, s);
    ep_miss(e);
    return 0.0f;
}

static void ep_body_on_hit(Epsilon *e) {
    if (e->phase != 8 && !ep_armoured(e))
        TObjEnemy_set_phase(e, 8);
}

static void ep_body_on_death(Epsilon *e) {
    if (e->phase != 9)
        TObjEnemy_set_phase(e, 9);
}

// ---- corps : boucle ----------------------------------------------------------------------------------
static void ep_body_update_collisions(Epsilon *e) {
    TObjEneDD_update_collisions(e);
    ep_update_center(e);
}

static void ep_body_run_task(Epsilon *e) {
    if (is_edit_mode())
        return;
    if (((EpTest)e->vt[2 + 89])(e) == 4) {                // immobilisé
        if (e->phase == 1)
            TObjEnemy_set_phase(e, 0);
    } else {
        if (TObjEneDD_ST_check_target_or_retarget(e, EP_RANGE) == 1)
            e->bits &= ~B_ALONE;
        else
            e->bits |= B_ALONE;
        ep_call(e, 91);                                   // update_phase
    }
    if (e->phase != 9)
        ep_keep(e, SE_HUM);
    ep_update_center(e);
    LockOn_offer_object_as_target_wrap(e);
    ep_call(e, 106);                                      // repère radar
}

// ---- corps : rayon -------------------------------------------------------------------------------------
// joueur à viser : les quatre premiers à découvert à moins de 400, par distance, pris tour à tour
static unsigned short ep_pick_aim(Epsilon *e, unsigned long turn) {
    unsigned short id[4];
    float d[4];
    long n = 0, i, j;
    long count = num_players;
    if (((EpTest)e->vt[2 + 105])(e))                      // is_confused
        count += num_enemies;
    for (i = 0; i < count && n < 4; i++) {
        EpBase *t = entity_list[i];
        if (t == e || !entity_is_action_object(t) || (t->entity_flags & 0x2000800))
            continue;
        float q = vec3_dist_sq_xz(&t->center, &e->center);
        if (q >= EP_RANGE * EP_RANGE || entity_is_view_blocked(e, &t->center) == 1)
            continue;
        for (j = n; j > 0 && d[j - 1] > q; j--) {         // rangé par distance
            d[j] = d[j - 1];
            id[j] = id[j - 1];
        }
        d[j] = q;
        id[j] = t->entity_id;
        n++;
    }
    if (n == 0)
        return NO_ID;
    long k = ep_aim_order[turn & 3];
    while (k >= n)                                        // moins de quatre : on recommence au plus proche
        k -= n;
    return id[k];
}

static void ep_beam_fire(Epsilon *e) {
    void *x = THeap_heap_alloc(obj_heap, 0x64);
    if (x)
        TTecRaFoieExplosion_ctor(x, &e->aim, 0, tl_07, 40.0f);
    ep_play(e, SE_BEAM);
    for (long i = 0; i < 4; i++) {
        EpBase *p = get_player_by_id(i);
        if (p == 0 || vec3_dist_sq_xz(&p->pos, &e->aim) > 1600.0f)
            continue;
        EpHit h;
        h.kind = 1;
        h.power = ep_move()->beam_power;
        if (((EpRecv)VT184C(p, 25))(p, e, 0, h) > 0.0f)
            p->entity_flags |= 0x600;                     // touché et renversé
        snd_play_se_at_pos(SE_HIT_PLAYER, &p->pos, 0, 0);
    }
}

static void ep_aim_lost(Epsilon *e) {
    e->aim_step = 0;
    e->aim_id = NO_ID;
}

static void ep_beam_track(Epsilon *e) {                   // suit la cible et le joueur visé
    TObjEneDD_ST_target_point_from_target(e);
    TObjEneDD_ST_update_target_direction(e);
    float dot = e->target_dir.x * njSin(e->angle_y) + e->target_dir.z * njCos(e->angle_y);
    if (dot >= njCos(0x1000))
        TObjEneDD_ST_turn_and_move_slide_snap_floor(e, e->turn, e->speed);
    else {
        TObjEneDD_ST_turn_toward_target_dir(e, e->turn);
        ep_call(e, 108);                                  // au sol
    }
    EpBase *t = e->aim_id == NO_ID ? 0 : get_entity_by_id(e->aim_id);
    if (entity_is_action_object(t) && entity_is_view_blocked(e, &t->center) != 1)
        e->aim_at = t->pos;
    else
        ep_aim_lost(e);
}

static void ep_beam_update(Epsilon *e) {
    if (e->bits & B_ALONE)
        e->aim_step = 0;
    else
        ep_beam_track(e);
    switch (e->aim_step) {
    case 0:
        e->bits &= ~B_BEAM;
        if (e->bits & B_BEAM_DONE) {
            e->step = 1;                                  // s'ouvre
            break;
        }
        e->aim_count++;
        e->aim_id = ep_pick_aim(e, e->aim_count);
        if (e->aim_id != NO_ID) {
            e->aim = e->pos;
            e->aim.y += 10.0f;
            if (entity_find_floor(e, &e->aim, 0)) {
                e->aim_at = get_entity_by_id(e->aim_id)->pos;
                e->aim_step = 1;
                e->aim_timer = ep_move()->aim_frames;
            }
        }
        break;
    case 1: {                                             // le point visé rampe vers le joueur
        Vec3f d, p;
        e->bits |= B_BEAM;
        d.x = e->aim_at.x - e->aim.x;
        d.y = 0.0f;
        d.z = e->aim_at.z - e->aim.z;
        vec3_normalize_xz(&d);
        p.x = e->aim.x + d.x * ep_move()->aim_speed;
        p.y = e->aim.y + 10.0f;
        p.z = e->aim.z + d.z * ep_move()->aim_speed;
        if (entity_find_floor(e, &p, 0) && csnVector(&e->aim, &p, 0x88E0) == 0)
            e->aim = p;
        if (--e->aim_timer < 1) {
            e->aim_step = 2;
            e->aim_timer = ep_move()->beam_delay;
        }
        ep_keep(e, SE_AIM);
        break;
    }
    case 2:
        e->bits |= B_BEAM;
        if (--e->aim_timer < 1) {
            ep_beam_fire(e);
            e->aim_step = 3;
            e->aim_timer = 30;
        }
        break;
    default:
        e->bits &= ~B_BEAM;
        if (--e->aim_timer < 1)
            ep_aim_lost(e);
        break;
    }
}

// ---- corps : phases ------------------------------------------------------------------------------------
// ev : 4 entrée, 0 image, 3 transition, 5 sortie (TObjEnemy_set_phase, TObjEneDD_update_phase)
static void ep_enter(Epsilon *e, long ai, unsigned long set, unsigned long clear) {
    enemy_set_ai_state(e, ai);
    ep_targetable(e);
    e->bits = (e->bits | set) & ~clear;
    ep_stance(e);
    e->step = 0;
}

static void ep_state_wait(Epsilon *e, long ev) {
    if (ev == 4) {
        ep_enter(e, 0, B_HIDDEN | B_CLOSED | B_FIRM, B_RING);
        ep_untargetable(e);
        e->pos = e->spawn_pos;
        e->prev_pos = e->spawn_pos;
        e->center = e->spawn_pos;
        e->beam_timer = e->beam_frames;
        e->open_timer = e->open_frames;
    } else if (ev == 3 && !(e->bits & B_ALONE))
        TObjEnemy_set_phase(e, 1);
}

static void ep_state_appear(Epsilon *e, long ev) {
    if (ev == 4) {
        ep_enter(e, 0, B_CLOSED | B_FIRM, B_HIDDEN | B_RING);
        enemy_fade_start_appear(&e->fade);
    } else if (ev == 3) {
        if (((EpTest)FADE(e->fade, 5))(&e->fade))         // fondu fini
            TObjEnemy_set_phase(e, 2);
    } else if (ev == 0) {
        TObjMotion_advance_motion(e);
        ep_collisions(e);
    }
}

static void ep_state_beam(Epsilon *e, long ev) {
    if (ev == 4) {
        ep_enter(e, 2, B_CLOSED | B_FIRM, B_HIDDEN | B_BEAM_DONE | B_BEAM | B_RING);
        ep_aim_lost(e);
        e->aim_timer = 0;
        e->aim_count = 0;
    } else if (ev == 3) {
        if (e->bits & B_ALONE)
            TObjEnemy_set_phase(e, 7);
        else if (e->step == 1) {
            e->beam_timer = e->beam_frames;
            TObjEnemy_set_phase(e, 3);
        }
    } else if (ev == 0) {
        TObjMotion_advance_motion(e);
        if (--e->beam_timer < 1)
            e->bits |= B_BEAM_DONE;
        ep_beam_update(e);
        ep_collisions(e);
    }
}

static void ep_state_open(Epsilon *e, long ev) {
    if (ev == 4) {
        ep_enter(e, 3, B_CLOSED | B_FIRM, B_HIDDEN | B_RING);
        e->timer = 15;
        ep_play(e, SE_CUE);
    } else if (ev == 3) {
        if (e->step == 3) {
            ep_order_all(e, G_ORBIT);
            e->bits &= ~B_HIT;
            TObjEnemy_set_phase(e, 4);
        } else if (e->step == 2)
            TObjEnemy_set_phase(e, 2);
    } else if (ev == 0) {
        TObjMotion_advance_motion(e);
        e->timer--;
        if (e->step == 0) {
            if (ep_launch_guards(e)) {
                e->bits &= ~B_CLOSED;
                ep_stance(e);
                e->step = 1;
                e->timer = 60;
            } else if (e->timer < 1)
                e->step = 2;
        } else if (e->step == 1) {
            if (e->timer == 15)
                ep_play(e, SE_LAUNCH);
            if (ep_guards_are(e, W_SPREAD) || e->timer < 1)
                e->step = 3;
        }
        ep_collisions(e);
    }
}

static void ep_draw_shields(Epsilon *e) {                 // quels gardes lèvent leur bouclier
    if (!(e->bits & B_SHIELDS)) {
        if (ep_guards_are(e, W_FREE)) {
            e->bits |= B_SHIELDS;
            e->shield_timer = ep_move()->shield_wait;
        }
    } else if (--e->shield_timer < 1) {
        long k = (long)(entity_rand_float(e) * 20.0f);
        unsigned long set = ep_shield_sets[k < 0 || k > 19 ? 0 : k];
        for (long i = 0; i < 4; i++) {
            EpGuard *g = set & (1u << i) ? ep_get_guard(e, i) : 0;
            if (g && ep_guard_free(g)) {
                g->shield_step = 0;
                ep_guard_order(g, G_SHIELD);
            }
        }
        e->bits &= ~B_SHIELDS;
    }
}

static void ep_state_opened(Epsilon *e, long ev) {
    if (ev == 4)
        ep_enter(e, 4, B_SHIELDS, B_HIDDEN | B_CLOSED | B_OPEN_DONE | B_FIRM | B_RING);
    else if (ev == 3) {
        if (e->step == 2)
            TObjEnemy_set_phase(e, 5);
    } else if (ev == 0) {
        TObjMotion_advance_motion(e);
        if (--e->open_timer < 1)
            e->bits |= B_OPEN_DONE;
        if (e->step == 0) {
            if ((e->bits & (B_OPEN_DONE | B_ALONE)) && ep_guards_are(e, W_FREE)) {
                e->step = 2;
                e->open_timer = e->open_frames;
            } else {
                e->bits &= ~B_HELD;
                for (long i = 0; i < 4; i++) {
                    EpGuard *g = ep_get_guard(e, i);
                    if (g && (g->bits & G_HELD))
                        e->bits |= B_HELD;
                }
                ep_draw_shields(e);
                if (e->bits & B_HIT) {
                    e->step = 1;
                    e->timer = ep_move()->hit_rest;
                }
            }
        } else if (e->step == 1 && --e->timer < 1) {
            e->bits &= ~B_HIT;
            e->step = 0;
        }
        ep_collisions(e);
    }
}

static void ep_state_close(Epsilon *e, long ev) {
    if (ev == 4) {
        ep_enter(e, 4, 0, B_HIDDEN | B_CLOSED | B_HIT | B_FIRM | B_RING);
        e->timer = 15;
        e->close_ptcl = ep_particle(&e->pos, EXT184C_P_CLOSE);
        if (e->close_ptcl)
            TParticleCtrl_suppress_emission(e->close_ptcl);
        ep_play(e, SE_CUE);
    } else if (ev == 5)
        ep_drop(&e->close_ptcl);
    else if (ev == 3) {
        if (e->step == 5)
            TObjEnemy_set_phase(e, 6);
        else if (e->step == 4)
            TObjEnemy_set_phase(e, 4);
    } else if (ev == 0) {
        TObjMotion_advance_motion(e);
        e->timer--;
        if (e->step < 2) {
            if (e->step == 0) {
                if (ep_guards_are(e, W_FREE)) {
                    ep_order_all(e, G_RETURN);
                    enemy_set_ai_state(e, 5);
                    e->bits |= B_FIRM;
                    e->step = 1;
                    e->timer = 60;
                } else if (e->timer < 1)
                    e->step = 4;
            } else if (ep_guards_are(e, W_FREE) || e->timer < 1) {
                e->step = 2;
                e->timer = 8;
            }
            if (e->close_ptcl)
                TParticleCtrl_suppress_emission(e->close_ptcl);
        } else if (e->step < 4) {
            if (e->timer < 1) {
                if (e->step == 2) {
                    e->bits |= B_CLOSED;
                    ep_stance(e);
                    e->timer = 8;
                    ep_play(e, SE_CLOSE);
                }
                e->step = e->step == 2 ? 3 : 5;
            }
            if (e->close_ptcl)
                TParticleCtrl_set_position(e->close_ptcl, &e->pos);
        }
        ep_collisions(e);
    }
}

static void ep_state_ring(Epsilon *e, long ev) {
    if (ev == 4) {
        ep_enter(e, 4, B_CLOSED | B_FIRM | B_RING, B_HIDDEN);
        e->timer = 0;
        e->ring = 0.0f;
        e->ring_ptcl = ep_particle(&e->center, EXT184C_P_RING);
    } else if (ev == 5)
        ep_drop(&e->ring_ptcl);
    else if (ev == 3) {
        if (e->step == 3)
            TObjEnemy_set_phase(e, 2);
    } else if (ev == 0) {
        TObjMotion_advance_motion(e);
        if (e->ring_ptcl)
            TParticleCtrl_set_position(e->ring_ptcl, &e->center);
        if (e->step == 0) {
            e->ring += 1.0f / 30.0f;
            if (e->ring >= 1.0f) {
                e->ring = 1.0f;
                e->step = 1;
                e->timer = 30;
                const Vec3f *a = &ep_colors[e->color];
                e->rgb = *a;
                e->color = (e->color + 1) & 3;
                const Vec3f *b = &ep_colors[e->color];
                e->rgb_step.x = (b->x - a->x) / 30.0f;
                e->rgb_step.y = (b->y - a->y) / 30.0f;
                e->rgb_step.z = (b->z - a->z) / 30.0f;
            }
        } else if (e->step == 1) {
            e->rgb.x += e->rgb_step.x;
            e->rgb.y += e->rgb_step.y;
            e->rgb.z += e->rgb_step.z;
            if (--e->timer < 1) {
                e->rgb = ep_colors[e->color];
                e->step = 2;
            }
        } else if (e->step == 2) {
            e->ring -= 1.0f / 30.0f;
            if (e->ring <= 0.0f) {
                e->ring = 0.0f;
                e->step = 3;
                ep_play(e, SE_RING_END);
            }
        }
        if (e->step != 3)
            ep_keep(e, SE_RING);
        ep_collisions(e);
    }
}

static void ep_state_vanish(Epsilon *e, long ev) {
    if (ev == 4)
        ep_enter(e, 4, B_CLOSED | B_FIRM, B_HIDDEN | B_RING);
    else if (ev == 3) {
        if (e->step == 3) {
            TObjEnemy_set_phase(e, 0);
            ep_untargetable(e);
        } else if (e->step == 2)                          // cible revenue (GC : reste dans cette phase)
            TObjEnemy_set_phase(e, 2);
    } else if (ev == 0) {
        TObjMotion_advance_motion(e);
        if (e->step == 0) {
            if (e->bits & B_ALONE) {
                e->step = 1;
                ((EpFn)FADE(e->fade, 2))(&e->fade);       // plein, puis s'efface
            } else
                e->step = 2;
        } else if (e->step == 1 && ((EpTest)FADE(e->fade, 4))(&e->fade)) {
            e->pos = e->spawn_pos;
            e->bits |= B_HIDDEN;
            e->step = 3;
        }
        ep_collisions(e);
    }
}

static void ep_state_flinch(Epsilon *e, long ev) {
    if (ev == 4) {
        ep_enter(e, 2, B_HIT, B_HIDDEN | B_CLOSED | B_FIRM | B_RING);
        e->tint = 0;
    } else if (ev == 5)
        TObjEnemy_clear_damage_state(e);
    else if (ev == 3) {
        if (e->step == 2)
            TObjEnemy_set_phase(e, 4);
    } else if (ev == 0) {                                 // rougeoie puis s'éteint
        TObjMotion_advance_motion(e);
        if (e->step == 0) {
            e->tint += 0x22;
            if (e->tint >= 0xFF) {
                e->tint = 0xFF;
                e->step = 1;
            }
        } else if (e->tint > 0x44)
            e->tint -= 0x22;
        else {
            e->tint = 0;
            e->step = 2;
        }
        ep_collisions(e);
    }
}

static void ep_burst(EpBase *e, void *table, Vec3f *p) {  // débris, son, explosion
    if (table)
        TBreakUpMdl_create(table, &ep_break, e->texlist, p, e->angle_y);
    snd_play_se_at_pos(SE_BURST, &e->center, 0, 0);
    spawn_explosion_particles(&e->center);
}

static void ep_state_dead(Epsilon *e, long ev) {
    if (ev == 4) {
        ep_enter(e, 9, B_DEAD, B_HIDDEN | B_CLOSED | B_FIRM | B_RING);
        enemy_on_defeated(e);                             // expérience, objet lâché
        e->timer = 0;
    } else if (ev == 3) {
        if (e->step == 1) {                               // attend la fin des gardes
            for (long i = 0; i < 4; i++)
                if (ep_get_guard(e, i))
                    return;
            e->flags |= 1;
        }
    } else if (ev == 0 && e->step == 0) {
        TObjMotion_advance_motion(e);
        if (++e->timer > 19) {
            ep_untargetable(e);
            ep_burst(e, ep_break_body, &e->center);
            e->bits |= B_HIDDEN;
            e->step = 1;
        }
    }
}

static void ep_body_run_phase(Epsilon *e, long phase, long ev) {
    switch (phase) {
    case 0: ep_state_wait(e, ev); break;
    case 1: ep_state_appear(e, ev); break;
    case 2: ep_state_beam(e, ev); break;
    case 3: ep_state_open(e, ev); break;
    case 4: ep_state_opened(e, ev); break;
    case 5: ep_state_close(e, ev); break;
    case 6: ep_state_ring(e, ev); break;
    case 7: ep_state_vanish(e, ev); break;
    case 8: ep_state_flinch(e, ev); break;
    case 9: ep_state_dead(e, ev); break;
    }
}

// ---- garde ------------------------------------------------------------------------------------------------
static EpGuard *ep_guard_create(Epsilon *body, long i) {
    EpGuard *g = (EpGuard *)THeap_heap_alloc(obj_heap, sizeof(EpGuard));
    if (g == 0)
        return 0;
    TObjEneDD_ST_ctor(g, tl_04);
    for (long k = sizeof(EpBase) / 4; k < (long)(sizeof(EpGuard) / 4); k++)
        ((long *)g)[k] = 0;
    g->vt = ep_guard_vt;
    TMaterialFadeAlpha_ctor(&g->camera_fade);
    TMaterialFadeAdditive_ctor(&g->fade);
    g->name = ep_guard_name;
    g->size = sizeof(EpGuard);
    g->body_id = body->entity_id;
    g->entity_id = (unsigned short)(body->entity_id + 1 + i);   // avant l'inscription dans la liste des entités
    TObjEnemy_init_as_child(g, body);                     // salle et groupe du corps
    g->index = (short)(body->index + 1 + i);
    g->pos = body->pos;
    g->angle_y = body->angle_y;
    TObjEnemy_init_position(g);
    g->spawn_pos = body->spawn_pos;
    g->model = ep_model->entry[MD_GUARD].object;
    g->texlist = ep_model->entry[0].texlist;
    TObjEnemy_setup_collision_spheres(g, &ep_guard_sphere, 1);
    g->motion_table = ep_guard_motions;
    g->motion_list = ep_model->motion;
    g->motion_index = 0;
    TObjMotion_set_motion(g, 0);
    Bp184c *bp = &ep_bp[EXT184C_BP_GUARD];
    TObjEnemy_init_battle_params(g, bp->stats, bp->attack, bp->resist);
    entity_set_collision_flags(g, 0, 0x100020);
    entity_set_attribute_machine(g);
    g->variant_params = &ep_variant;
    TObjEnemy_set_drop_rt_index(g, 0x54);                 // sans effet : un garde ne lâche rien
    g->probe = (EpBase *)THeap_heap_alloc(obj_heap, 0xE4);
    if (g->probe) {
        TObjColli_ctor(g->probe, 0);
        entity_alloc_collision_spheres(g->probe, &ep_shield_sphere, 1);
    }
    ep_update_center(g);
    g->phase = 0;
    ep_guard_run_phase(g, 0, 4);
    return g;
}

static void *ep_guard_dtor(EpGuard *g, short del) {
    if (g) {
        g->vt = ep_guard_vt;
        ep_drop(&g->shield_ptcl);
        if (g->probe) {
            entity_free_collision_spheres(g->probe);
            TObjColli_dtor(g->probe, 1);
            g->probe = 0;
        }
        entity_free_collision_spheres(g);
        TMaterialFadeAdditive_dtor(&g->fade, -1);
        TMaterialFadeAlpha_dtor(&g->camera_fade, -1);
        TObjEneDD_ST_dtor(g, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, g);
    }
    return g;
}

// un garde est invulnérable ; seul l'étourdissement passe
static float ep_guard_physical(EpGuard *g, void *src, float k) {
    ep_miss(g);
    return 0.0f;
}
static float ep_guard_player_attack(EpGuard *g, void *src, EpSphere *s) {
    ep_miss(g);
    return 0.0f;
}
static float ep_guard_attack(EpGuard *g, void *src, EpSphere *s, EpHit h) {
    if (h.kind == KIND_STUN)
        return TObjAction_receive_attack(g, src, s, h);
    ep_miss(g);
    return 0.0f;
}

static Epsilon *ep_get_body(EpGuard *g) {
    EpBase *b = get_entity_by_id(g->body_id);
    return b && b->name == ep_body_name ? (Epsilon *)b : 0;
}

static void ep_shield_hit(EpGuard *g, Epsilon *body) {
    if (g->probe == 0)
        return;
    g->probe->pos = g->pos;
    collision_hit_list_clear();
    entity_collide_with_players(g->probe);
    if (!(g->probe->spheres->flags & PLAYER_HIT))
        return;
    EpHit h;
    h.kind = ep_tech_kind[body->color];
    h.power = ep_gmove()->shield_power;
    for (long i = 0; i < 16; i++) {
        EpBase *t = collision_hit_list[i];
        if (t == 0)
            break;
        if (entity_is_action_object(t) && !((EpTest)VT184C(t, 42))(t)) {   // is_dead
            ((EpRecv)VT184C(t, 25))(t, g, 0, h);
            ((EpKnock)VT184C(t, 27))(t, g);               // recul
        }
    }
}

static void ep_shield_end(EpGuard *g) {
    g->bits &= ~G_SHIELD;
    g->shield_scale = 0.0f;
    ep_drop(&g->shield_ptcl);
}

static void ep_guard_shield(EpGuard *g, Epsilon *body) {
    if (!(g->bits & G_SHIELD)) {
        ep_drop(&g->shield_ptcl);
        return;
    }
    if (g->shield_ptcl)
        TParticleCtrl_set_position(g->shield_ptcl, &g->center);
    switch (g->shield_step) {
    case 0:
        g->shield_scale = 0.0f;
        g->shield_timer = 0;
        g->shield_frame = 0.0f;
        g->shield_step = 1;
        g->shield_ptcl = ep_particle(&g->center, EXT184C_P_SHIELD);
        break;
    case 1:
        g->shield_scale += 0.1f;
        if (g->shield_scale >= 1.0f) {
            g->shield_scale = 1.0f;
            g->shield_step = 2;
        }
        break;
    case 2:
        if (++g->shield_timer >= ep_gmove()->shield_frames)
            g->shield_step = 3;
        break;
    default:
        g->shield_scale -= 0.1f;
        if (g->shield_scale <= 0.0f)
            ep_shield_end(g);
        break;
    }
    float last = (float)(long)ep_model->motion[3].motion->frames - 1.0f;
    g->shield_frame += 0.5f;
    if (g->shield_frame > last)
        g->shield_frame -= last;
    ep_shield_hit(g, body);
}

static void ep_guard_follow_body(EpGuard *g) {
    if (g->bits & G_DYING)
        return;
    Epsilon *body = ep_get_body(g);
    if (body == 0 || (body->bits & B_DEAD)) {
        TObjEnemy_set_phase(g, g->bits & G_DOCKED ? 5 : 4);
        return;
    }
    g->target_entity = body;
    g->target_id = body->entity_id;
    TObjEneDD_ST_target_point_from_target(g);
    ep_guard_shield(g, body);
    if (g->bits & G_SHIELD)
        ep_keep(g, SE_SHIELD);
    else if (!(g->bits & G_DOCKED))                       // GC : aussi quand il est rangé ; le corps suffit
        ep_keep(g, SE_HUM);
}

static void ep_guard_update_spheres(EpGuard *g) { entity_set_collision_sphere_world_pos(g, &g->center, 0); }

static void ep_guard_update_collisions(EpGuard *g) {
    TObjEneDD_update_collisions(g);
    if (g->spheres->flags & PLAYER_PUSH)
        g->bits |= G_HELD;
    else
        g->bits &= ~G_HELD;
    ep_update_center(g);
}

static void ep_guard_run_task(EpGuard *g) {
    if (is_edit_mode() || ((EpTest)g->vt[2 + 89])(g) == 4)
        return;
    ep_guard_follow_body(g);
    ep_call(g, 91);                                       // update_phase
    if (g->bits & G_DOCKED) {
        Epsilon *body = ep_get_body(g);
        if (body) {
            g->pos = body->pos;
            ep_update_center(g);
        }
    } else {
        ep_call(g, 94);
        ep_update_center(g);
        LockOn_offer_object_as_target_wrap(g);
        ep_call(g, 106);
    }
}

// ---- garde : phases ------------------------------------------------------------------------------------------
static void ep_guard_enter(EpGuard *g, long ai, unsigned long set, unsigned long clear) {
    g->motion_index = 0;
    enemy_set_ai_state(g, ai);
    g->bits = (g->bits | set) & ~clear;
    ep_targetable(g);
    g->step = 0;
}

static void ep_guard_face_out(EpGuard *g) {               // dos au corps
    TObjEneDD_ST_target_point_from_target(g);
    g->angle_y = ep_bams(g->pos.x - g->target_pos.x, g->pos.z - g->target_pos.z);
}

static void ep_gstate_docked(EpGuard *g, long ev) {
    if (ev == 4) {
        ep_guard_enter(g, 0, G_DOCKED, G_LAUNCH | G_FREE);
        ep_untargetable(g);
    } else if (ev == 3) {
        if (g->bits & G_LAUNCH)
            TObjEnemy_set_phase(g, 1);
    }
}

static void ep_gstate_spread(EpGuard *g, long ev) {
    if (ev == 4)
        ep_guard_enter(g, 1, 0, G_ORBIT | G_FREE | G_DOCKED | G_SPREAD);
    else if (ev == 3) {
        if (g->bits & G_ORBIT)
            TObjEnemy_set_phase(g, 2);
    } else if (ev == 0) {
        const EpGuardMove *mv = ep_gmove();
        TObjMotion_advance_motion(g);
        TObjEneDD_ST_target_point_from_target(g);
        TObjEneDD_ST_update_target_direction(g);
        if (!(g->bits & G_SPREAD)) {
            if (g->target_distance <= mv->radius + mv->spread_speed)
                enemy_move_slide_update_floor(g, -g->target_dir.x, -g->target_dir.z, mv->spread_speed);
            else
                g->bits |= G_SPREAD;
        }
        ep_guard_face_out(g);
        ep_collisions(g);
    }
}

static void ep_gstate_orbit(EpGuard *g, long ev) {
    if (ev == 4) {
        const EpGuardMove *mv = ep_gmove();
        ep_guard_enter(g, 2, G_FREE, G_RETURN | G_DOCKED);
        g->orbit = g->angle_y;
        g->orbit_step = (long)(mv->orbit_speed * 65536.0f / (mv->radius * 6.283184f));
        if (g->bits & G_REVERSE)
            g->orbit_step = -g->orbit_step;
    } else if (ev == 3) {
        if (g->bits & G_RETURN)
            TObjEnemy_set_phase(g, 3);
    } else if (ev == 0) {
        const EpGuardMove *mv = ep_gmove();
        Epsilon *body = ep_get_body(g);
        TObjMotion_advance_motion(g);
        if (body == 0 || !(body->bits & B_HELD)) {
            g->orbit += g->orbit_step;
            TObjEneDD_ST_target_point_from_target(g);
            g->target_pos.x += mv->radius * njSin(g->orbit);
            g->target_pos.z += mv->radius * njCos(g->orbit);
            TObjEneDD_ST_update_target_direction(g);
            enemy_move_slide_update_floor(g, g->target_dir.x, g->target_dir.z, mv->orbit_speed);
        }
        ep_guard_face_out(g);
        ep_collisions(g);
    }
}

static void ep_gstate_return(EpGuard *g, long ev) {
    if (ev == 4) {
        ep_guard_enter(g, 3, 0, G_DOCKED | G_FREE);
        ((EpSet)FADE(g->fade, 1))(&g->fade, 20);          // set_fade_frames
        ((EpFn)FADE(g->fade, 2))(&g->fade);
    } else if (ev == 3) {
        if (((EpTest)FADE(g->fade, 4))(&g->fade))         // effacé : rangé dans le corps
            TObjEnemy_set_phase(g, 0);
    } else if (ev == 0) {
        TObjMotion_advance_motion(g);
        ep_collisions(g);
    }
}

static void ep_gstate_dead(EpGuard *g, long ev) {
    if (ev == 4) {
        ep_guard_enter(g, 4, G_DYING, G_DOCKED | G_FREE);
        ep_shield_end(g);
        particle_spawn_f8_at(&g->center, 20);
        g->timer = 0;
    } else if (ev == 3) {
        if (g->step == 1)
            TObjEnemy_set_phase(g, 5);
    } else if (ev == 0) {
        TObjMotion_advance_motion(g);
        if (++g->timer > 19) {
            ep_burst(g, ep_break_guard, &g->pos);
            g->step = 1;
        }
        ep_collisions(g);
    }
}

static void ep_guard_run_phase(EpGuard *g, long phase, long ev) {
    switch (phase) {
    case 0: ep_gstate_docked(g, ev); break;
    case 1: ep_gstate_spread(g, ev); break;
    case 2: ep_gstate_orbit(g, ev); break;
    case 3: ep_gstate_return(g, ev); break;
    case 4: ep_gstate_dead(g, ev); break;
    case 5:
        if (ev == 4) {
            ep_untargetable(g);
            g->bits |= G_DOCKED | G_FREE;
            entity_send_set_entry_cleared(g);
        } else if (ev == 3)
            g->flags |= 1;
        break;
    }
}

// ---- rendu --------------------------------------------------------------------------------------------------
static long ep_visible(EpBase *e, float range, float online, float r) {
    if (e->entity_flags & 0x2000000)
        return 0;
    if (is_online_game())
        return ((EpView3)e->vt[2 + 12])(e, online, online, r);
    return ((EpView2)e->vt[2 + 11])(e, range, r) != 0;
}

static void ep_place(EpBase *e) {
    njPushMatrixEx();
    njTranslateEx(&e->pos);
    njTranslate(0, 0.0f, EP_HEIGHT, 0.0f);
}

// f : fondu propre, ou nul ; celui de la caméra passe devant
static void ep_draw(EpBase *e, EpFade *camera, EpFade *f, long vis, unsigned long tint) {
    camera_fade_update(camera);
    if (camera_fade_check(camera, &e->center))
        f = camera;
    saved_nj_control_3d_flag = _nj_control_3d_flag_;
    if (f)
        ((EpFn)FADE(*f, 6))(f);                           // begin_material
    TObjEneDD_set_simple_light(e);
    njSetTexture(e->texlist);
    ep_place(e);
    njRotateY(0, e->angle_y);
    nj_control_3d_clear_0x400();
    enemy_draw_select_render_state();
    if (tint)
        enemy_draw_tinted(e, tint);
    else if (vis == 1)
        entity_draw_simple_motion(e);
    else
        entity_draw_easy_motion(e);
    FUN_8c39ec04();
    njPopMatrixEx();
    TObjEneDD_restore_area_light(e);
    if (f)
        ((EpFn)FADE(*f, 7))(f);                           // end_material
    _nj_control_3d_flag_ = saved_nj_control_3d_flag;
}

static void ep_draw_ring(Epsilon *e) {
    ep_place(e);
    njRotateY(0, e->angle_y);
    njScale(0, e->ring, 1.0f, e->ring);
    njSetTexture(e->texlist);
    enemy_draw_select_render_state();
    njCnkSimpleDrawObject(ep_model->entry[MD_RING].object);
    FUN_8c39ec04();
    njPopMatrixEx();
}

static void ep_draw_beam(Epsilon *e) {
    static unsigned long cols[2] = { 0x80FF4040, 0x80FF4040 };
    Vec3f p[2];
    EpLine l;
    p[0] = e->center;
    p[1] = e->aim;
    l.p = p;
    l.col = cols;
    l.tex = 0;
    l.num = 2;
    blend_mode_set_additive();
    njDrawLine3D(&l, 1, 0x40);
    blend_mode_set_alpha();
}

static void ep_body_render(Epsilon *e) {
    if (is_edit_mode() || (e->entity_flags & 0x2000000))
        return;
    long vis = e->bits & B_HIDDEN ? 0 : ep_visible(e, 600.0f, 650.0f, 30.0f);
    // fondu fini : dessin ordinaire ; pas commencé ou effacé : rien
    if (vis && e->fade.level > 0.0f) {
        ep_set_tint(&e->rgb);
        TObjEneDD_draw_ground_shadow(e, 0);
        ep_draw(e, &e->camera_fade, e->fade.level < 2.0f ? &e->fade : 0, vis,
                e->phase == 8 ? 0xFF000000 | e->tint << 16 : 0);
        if (e->phase == 6 && (e->bits & B_RING))
            ep_draw_ring(e);
    }
    if (e->phase == 2 && (e->bits & B_BEAM))
        ep_draw_beam(e);
}

static void ep_draw_shield(EpGuard *g) {
    ep_place(g);
    njScale(0, g->shield_scale, g->shield_scale, g->shield_scale);
    njSetTexture(g->texlist);
    njCnkSimpleDrawMotion(ep_model->entry[MD_SHIELD].object, ep_model->motion[3].motion, g->shield_frame);
    njPopMatrixEx();
}

static void ep_guard_render(EpGuard *g) {
    if (is_edit_mode() || (g->bits & G_DOCKED) || (g->entity_flags & 0x2000000))
        return;
    long vis = ep_visible(g, 600.0f, 600.0f, 15.0f);
    if (!vis)
        return;
    Epsilon *body = ep_get_body(g);
    if (body)
        ep_set_tint(&body->rgb);
    TObjEneDD_draw_ground_shadow(g, 0);
    ep_draw(g, &g->camera_fade, g->phase == 3 ? &g->fade : 0, vis, 0);
    if (g->bits & G_SHIELD)
        ep_draw_shield(g);
}

// ---- vtables -------------------------------------------------------------------------------------------------
static void ep_init_vtables(void) {
    long i;
    void **b = ep_body_vt, **g = ep_guard_vt;
    for (i = 0; i < 2 + 110; i++)
        b[i] = g[i] = TObjEneDD_ST_vtable[i];
    b += 2;
    g += 2;
    for (i = 53; i <= 58; i++)                            // poison, paralysie, lenteur, confusion, gel, choc : immunisés
        b[i] = g[i] = (void *)ep_nothing;
    b[39] = g[39] = (void *)ep_zero;                      // is_target_in_attack_range (GC 28)
    b[48] = g[48] = (void *)ep_zero;                      // update_freeze (GC 37)
    b[37] = g[37] = (void *)ep_nothing;                   // search_target (GC 26)
    b[69] = g[69] = (void *)ep_nothing;                   // on_miss (GC 59)
    b[110] = g[110] = (void *)ep_nothing;                 // mode édition (GC 103, 104 : vides)
    b[111] = g[111] = (void *)ep_nothing;
    b[0] = (void *)ep_body_dtor;
    b[1] = (void *)ep_body_run_task;
    b[2] = (void *)ep_body_render;
    b[13] = (void *)ep_body_get_name;                     // GC 10
    b[24] = (void *)ep_body_physical;                     // GC 20
    b[25] = (void *)ep_body_attack;                       // GC 21
    b[26] = (void *)ep_body_player_attack;                // GC 22
    b[70] = (void *)ep_body_on_hit;                       // GC 60
    b[71] = (void *)ep_body_on_death;                     // GC 61
    b[93] = (void *)ep_body_run_phase;                    // GC 85 (nul dans la vtable DC du parent)
    b[95] = (void *)ep_body_update_collisions;            // GC 87 ; 94 est vide, comme sur GC
    g[0] = (void *)ep_guard_dtor;
    g[1] = (void *)ep_guard_run_task;
    g[2] = (void *)ep_guard_render;
    g[13] = (void *)ep_guard_get_name;
    g[24] = (void *)ep_guard_physical;
    g[25] = (void *)ep_guard_attack;
    g[26] = (void *)ep_guard_player_attack;
    g[70] = (void *)ep_nothing;
    g[71] = (void *)ep_nothing;
    g[93] = (void *)ep_guard_run_phase;
    g[94] = (void *)ep_guard_update_spheres;              // GC 86
    g[95] = (void *)ep_guard_update_collisions;           // GC 87
}

}
