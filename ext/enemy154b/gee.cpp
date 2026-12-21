// Phase 154, lot B (docs/dc/256b-merillia-gee-berill.md) : Gee (type 0xD9) de PSO Ep1&2 GameCube sur le DC.
//
// Réécriture DC de TObjEneMe1Gee (GC 800C8C44..800CC918) et de son aiguille TObjEneMe1Gee_NEEDLE (GC
// TNeedleShoot 802A3CD4..802A44E0), d'après le comportement lu dans PsoV3.dol. Aucun code GC recopié : les
// phases sont écrites avec les fonctions DC de TObjEneDD_ST et les formes de la Canadine DC, frère prouvé
// du Gee (decomp/tests/mwshc/units/TObjEneMe1Canadin.cpp : même parent, mêmes hauteurs, même lueur).
//
// Objet : TObjEneDD_ST (0x3DC) + champs du Gee GC décalés de 0x1C (include/gee.h) ; 0x4AC octets.
// Vtable : copie de celle de la Canadine DC (8C270A44, 2 + 123 mots) faite au chargement ; slots propres :
// 0..2, 13 nom, 37, 69..71, 93..95, 107, 109..122 (GC 0..2, 26, 59..61, 85..87, 99, 102..115 : +8 pour les
// slots de TObjEneDD, +11 pour 26, +10 pour 59..61 ; voir le rapport de phase).
// Le Gee vole : pos reste au sol (update_floor), l'altitude du corps est center_height, qui rejoint
// pos.y + 15 (croisière), pos.y + 45 (tir, ronde) ou pos.y + 15..20 au pas de 0,5 par image ; le corps est
// dessiné à pos.y + hover_height. Apparition haute : part de pos.y + 150 et descend au pas param3 + 1.
// Variantes (param1..4 du placement) : param1 0 IN FIGHTER (mêlée) / sinon OUT FIGHTER (aiguilles puis mêlée
// toutes les trois attaques) ; param2 0 apparition basse / sinon haute ; param3 + 1 vitesse de descente ;
// param4 + 6 vitesse des aiguilles. Le meneur de groupe GC (vtable 80493B8C) n'a pas de fabrique : les
// branches « membre » (in_group 1 et 2) sont du code mort sur GC et ne sont pas portées.
// @flags -O4
// @bml154b bm_ene_me1_gee.bml zone154b_gee.bml
// @se154b 0x0003A843 0x0003AD17 0x0003AD13 0x0003AD15 0x0003A847
#include "include/enemy154b.h"
#include "include/gee.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04;                                       // 8C45C994
extern float _nj_unit_matrix_[16];                        // 8C411000
extern unsigned long _nj_control_3d_flag_;                // 8C58C910
extern unsigned long saved_nj_control_3d_flag;            // 8C480060
extern char *node_matrix_buffer;                          // 8C42D664 (0x40 octets par nœud)
extern float online_view_far;                             // 8C2900F4
extern float online_view_near;                            // 8C2900F8
extern void *TObjEneMe1Canadin_vtable[];                  // 8C270A44 (2 + 123 mots)
extern void *TObjColli_vtable[];                          // 8C26D6EC (2 + 15 mots)
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C994 tl_04
// @sym 8C411000 _nj_unit_matrix_
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C480060 saved_nj_control_3d_flag
// @sym 8C42D664 node_matrix_buffer
// @sym 8C2900F4 online_view_far
// @sym 8C2900F8 online_view_near
// @sym 8C270A44 TObjEneMe1Canadin_vtable
// @sym 8C26D6EC TObjColli_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);       // 8C122AC8
void THeap_heap_free(THeap *h, void *p);                  // 8C122B3C
void *syMalloc_wrap(unsigned long n);                     // 8C011ECC
void *TObjEneDD_ST_ctor(void *o, void *parent);           // 8C05C01C
void *TObjEneDD_ST_dtor(void *o, short del);              // 8C05C0E0
void *TObjColli_ctor(void *o, void *parent);              // 8C052214
void *TObjColli_dtor(void *o, short del);                 // 8C052284
void *TMaterialFadeAdditive_ctor(GeeFade *f);             // 8C114B30
void *TMaterialFadeAdditive_dtor(GeeFade *f, short del);  // 8C114B58
void enemy_fade_start_appear(GeeFade *f);                 // 8C114B94
void enemy_play_emerge_effect(Vec3f *p);                  // 8C1088C4
void enemy_play_warp_in_effect(Vec3f *p);                 // 8C108938
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
void TBinModel_release(void *m, long a);                  // 8C03DF84
void node_point_table_init(void *t, NjObject *o);         // 8C0C72F0
NjObject *object_tree_get_node(NjObject *root, long n);   // 8C03F2CC
void enemy_tint_proxy_init(void);                         // 8C0C798C
// @sym 8C122AC8 THeap_heap_alloc
// @sym 8C122B3C THeap_heap_free
// @sym 8C011ECC syMalloc_wrap
// @sym 8C05C01C TObjEneDD_ST_ctor
// @sym 8C05C0E0 TObjEneDD_ST_dtor
// @sym 8C052214 TObjColli_ctor
// @sym 8C052284 TObjColli_dtor
// @sym 8C114B30 TMaterialFadeAdditive_ctor
// @sym 8C114B58 TMaterialFadeAdditive_dtor
// @sym 8C114B94 enemy_fade_start_appear
// @sym 8C1088C4 enemy_play_emerge_effect
// @sym 8C108938 enemy_play_warp_in_effect
// @sym 8C03D954 TBinModel_load_bml
// @sym 8C03DF84 TBinModel_release
// @sym 8C0C72F0 node_point_table_init
// @sym 8C03F2CC object_tree_get_node
// @sym 8C0C798C enemy_tint_proxy_init

void TObjEnemy_call_init_from_enemy_entry(void *e, void *rec);   // 8C05A388
void TObjEnemy_init_position(void *e);                    // 8C059FD0
void TObjEnemy_setup_collision_spheres(void *e, GeeSphere *s, long n);   // 8C05B2BC
void TObjEnemy_init_battle_params(void *e, void *s, void *a, void *r);  // 8C05BCAC
void TObjEnemy_set_drop_rt_index(void *e, long i);        // 8C05BC88
void TObjEnemy_set_phase(void *e, long phase);            // 8C05A200
void TObjEnemy_clear_damage_state(void *e);               // 8C05A480
void entity_set_attribute_native(void *e);                // 8C05B9C0
void entity_set_collision_sphere_local_pos(void *e, GeeSphere *s, long i);   // 8C05B3E8
void entity_free_collision_spheres(void *e);              // 8C052480
GeeSphere *entity_alloc_collision_spheres(void *e, GeeSphere *s, long n);   // 8C0523F4
void TObjEneDD_ST_init_retarget_interval(void *e, long n);    // 8C05C2A0
void TObjEneDD_ST_init_los_check_interval(void *e, long n);   // 8C05C518
void enemy_enable_obstacle_probe(void *e);                // 8C05B2A4
void enemy_set_ai_state(void *e, long s);                 // 8C05A254
long TObjEneDD_update_floor(void *e, Vec3f *p);           // 8C05AD44
void TObjEneDD_update_collisions(void *e);                // 8C05B4C8
void TObjEneDD_ST_find_nearest_target(void *e);           // 8C05C334
long TObjEneDD_ST_check_target_or_retarget(void *e, float range);   // 8C05C438
long TObjEneDD_ST_check_target_visible_or_any(void *e);   // 8C05C638
void TObjEneDD_ST_target_point_from_target(void *e);      // 8C05C4E0
void TObjEneDD_ST_set_target_point(void *e, Vec3f *p);    // 8C05C500
void TObjEneDD_ST_update_target_direction(void *e);       // 8C05C130
long entity_is_alive(void *e);                            // 8C05B638
void entity_send_set_entry_cleared(void *e);              // 8C09EA34
void enemy_on_defeated(void *e);                          // 8C05A4F0
void TBreakUpMdl_create(void *t, void *params, void *texlist, Vec3f *pos, long angle);   // 8C108A0C
void enemy_move_slide_update_floor(void *e, float x, float z, float k);   // 8C05B194
void enemy_move_slide_snap_floor(void *e, float x, float z, float k);     // 8C05AF34
void enemy_move_probe_to_wall_update_floor(void *e, float x, float z, float k);   // 8C05B1C0
void enemy_turn_and_move_to_wall_update_floor(void *e, long turn, float speed);   // 8C05CAAC
void enemy_turn_and_move_slide_update_floor(void *e, long turn, float speed);     // 8C05C9F8
void LockOn_offer_object_as_target_wrap(void *e);         // 8C05A464
void TObjMotion_set_motion(void *e, short m);             // 8C01C838
void TObjMotion_advance_motion(void *e);                  // 8C01C5F0
long TObjMotion_frame_reached(void *e, float frame);      // 8C01CF68
void entity_capture_node_matrices_shared(void *e, float frame);   // 8C01CFC0
GeeObj *get_entity_by_id(unsigned short id);              // 8C0540E0
GeeObj *get_player_by_id(long id);                        // 8C021EF8
GeeSphere *entity_spheres_collide(void *a, void *b, float d2);   // 8C0529A4
void collision_hit_list_clear(void);                      // 8C0540C0
GeeCsnHit *csnVector(Vec3f *a, Vec3f *b, long mask);      // 8C011214
long is_edit_mode(void);                                  // 8C03D67C
long is_online_game(void);                                // 8C05BE44
long enemy_is_editor_selected(void *e);                   // 8C05A404
long print_location_offset(long a, long b);               // 8C05A3F8
void njPrintC(long loc, const char *s);                   // 8C39967A
void snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);   // 8C05FF54
float entity_rand_float(void *e);                         // 8C04ADF8
float entity_rand_symmetric(void *e);                     // 8C05BC1C
int rand(void);                                           // 8C12BD28
float floorf(float x);                                    // 8C12B954
float fabsf(float x);                                     // 8C12CAF8
float atan2f(float y, float x);                           // 8C130718
long angle_approach(long a, long target, long step);      // 8C0C52F4
float vec3_normalize_xz(Vec3f *v);                        // 8C0420DC
void rotate_point_2d(float *x, float *z, long a);         // 8C042340
float njScalor(Vec3f *v);                                 // 8C38B3C0
float njSin(long a);                                      // 8C38BA4C
float njCos(long a);                                      // 8C399094
void njSubVector(Vec3f *a, Vec3f *b);                     // 8C38C630
// @sym 8C05A388 TObjEnemy_call_init_from_enemy_entry
// @sym 8C059FD0 TObjEnemy_init_position
// @sym 8C05B2BC TObjEnemy_setup_collision_spheres
// @sym 8C05BCAC TObjEnemy_init_battle_params
// @sym 8C05BC88 TObjEnemy_set_drop_rt_index
// @sym 8C05A200 TObjEnemy_set_phase
// @sym 8C05A480 TObjEnemy_clear_damage_state
// @sym 8C05B9C0 entity_set_attribute_native
// @sym 8C05B3E8 entity_set_collision_sphere_local_pos
// @sym 8C052480 entity_free_collision_spheres
// @sym 8C0523F4 entity_alloc_collision_spheres
// @sym 8C05C2A0 TObjEneDD_ST_init_retarget_interval
// @sym 8C05C518 TObjEneDD_ST_init_los_check_interval
// @sym 8C05B2A4 enemy_enable_obstacle_probe
// @sym 8C05A254 enemy_set_ai_state
// @sym 8C05AD44 TObjEneDD_update_floor
// @sym 8C05B4C8 TObjEneDD_update_collisions
// @sym 8C05C334 TObjEneDD_ST_find_nearest_target
// @sym 8C05C438 TObjEneDD_ST_check_target_or_retarget
// @sym 8C05C638 TObjEneDD_ST_check_target_visible_or_any
// @sym 8C05C4E0 TObjEneDD_ST_target_point_from_target
// @sym 8C05C500 TObjEneDD_ST_set_target_point
// @sym 8C05C130 TObjEneDD_ST_update_target_direction
// @sym 8C05B638 entity_is_alive
// @sym 8C09EA34 entity_send_set_entry_cleared
// @sym 8C05A4F0 enemy_on_defeated
// @sym 8C108A0C TBreakUpMdl_create
// @sym 8C05B194 enemy_move_slide_update_floor
// @sym 8C05AF34 enemy_move_slide_snap_floor
// @sym 8C05B1C0 enemy_move_probe_to_wall_update_floor
// @sym 8C05CAAC enemy_turn_and_move_to_wall_update_floor
// @sym 8C05C9F8 enemy_turn_and_move_slide_update_floor
// @sym 8C05A464 LockOn_offer_object_as_target_wrap
// @sym 8C01C838 TObjMotion_set_motion
// @sym 8C01C5F0 TObjMotion_advance_motion
// @sym 8C01CF68 TObjMotion_frame_reached
// @sym 8C01CFC0 entity_capture_node_matrices_shared
// @sym 8C0540E0 get_entity_by_id
// @sym 8C021EF8 get_player_by_id
// @sym 8C0529A4 entity_spheres_collide
// @sym 8C0540C0 collision_hit_list_clear
// @sym 8C011214 csnVector
// @sym 8C03D67C is_edit_mode
// @sym 8C05BE44 is_online_game
// @sym 8C05A404 enemy_is_editor_selected
// @sym 8C05A3F8 print_location_offset
// @sym 8C39967A njPrintC
// @sym 8C05FF54 snd_play_se_at_pos
// @sym 8C04ADF8 entity_rand_float
// @sym 8C05BC1C entity_rand_symmetric
// @sym 8C12BD28 rand
// @sym 8C12B954 floorf
// @sym 8C12CAF8 fabsf
// @sym 8C130718 atan2f
// @sym 8C0C52F4 angle_approach
// @sym 8C0420DC vec3_normalize_xz
// @sym 8C042340 rotate_point_2d
// @sym 8C38B3C0 njScalor
// @sym 8C38BA4C njSin
// @sym 8C399094 njCos
// @sym 8C38C630 njSubVector

void TObjEneDD_draw_ground_shadow(void *e, Vec3f *size);  // 8C05BDF8
void TObjEneDD_set_simple_light(void *e);                 // 8C05BD38
void TObjEneDD_restore_area_light(void *e);               // 8C05BD44
void nj_control_3d_clear_0x400(void);                     // 8C05BE04
void enemy_draw_select_render_state(void);                // 8C108AC4
void entity_draw_simple_motion(void *e);                  // 8C01CC90
void entity_draw_easy_motion(void *e);                    // 8C01CD20
void FUN_8c39ec04(void);                                  // 8C39EC04
void njPushMatrix(void *m);                               // 8C397D24
void njPushMatrixEx(void);                                // 8C397DA8
void njPopMatrixEx(void);                                 // 8C397C50
void njTranslate(void *m, float x, float y, float z);     // 8C38F8FC
void njTranslateEx(Vec3f *v);                             // 8C38F980
void njRotateX(void *m, long a);                          // 8C38AC68
void njRotateY(void *m, long a);                          // 8C38AED0
void njCalcPoint(void *m, Vec3f *v, Vec3f *out);          // 8C3CB1C0
void njSetTexture(void *texlist);                         // 8C38F718
void njCnkSimpleDrawObject(NjObject *o);                  // 8C3B7656
// @sym 8C05BDF8 TObjEneDD_draw_ground_shadow
// @sym 8C05BD38 TObjEneDD_set_simple_light
// @sym 8C05BD44 TObjEneDD_restore_area_light
// @sym 8C05BE04 nj_control_3d_clear_0x400
// @sym 8C108AC4 enemy_draw_select_render_state
// @sym 8C01CC90 entity_draw_simple_motion
// @sym 8C01CD20 entity_draw_easy_motion
// @sym 8C39EC04 FUN_8c39ec04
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

// ---- données propres ---------------------------------------------------------------------------
static const char gee_class_name[] = "TObjEneMe1Gee";
static const char gee_needle_class_name[] = "TObjEneMe1Gee_NEEDLE";
static const char gee_display_name[] = "Gee";
static const char gee_bml_name[] = "zone154b_gee.bml";
// ordre du BML GC (descripteur 80493AF8 : 2 modèles, 4 motions ; « needle_body.gj » renommé .nj par l'outil)
static const char *const gee_model_names[2] = { "me1_y_mb.nj", "needle_body.nj" };
static const char *const gee_motion_names[4] = {
    "attack_me1_y_mb.njm", "damage_me1_y_mb.njm", "tuki_me1_y_mb.njm", "wait_me1_y_mb.njm" };
static const BmlDesc154b gee_bml = { gee_bml_name, gee_model_names, gee_motion_names, 2, 4 };

// table de motions GC 80493B38 (moitiés du mot « kind » échangées : GC gros-boutiste, DC petit-boutiste).
// Index : 0 attente (wait, boucle), 1 coup (tuki, puis 0), 2 attack (puis 0), 3 recul (damage, puis 0).
static GeeMotionDef gee_motions[4] = {
    { 1, 3, 0.9f, 0 }, { 2, 2, 1.0f, 0 }, { 2, 0, 1.0f, 0 }, { 2, 1, 0.8f, 0 },
};
// sphère GC 80493AAC : rayon 8, drapeaux GC 0x8003 -> DC 0x10003 (comme la Canadine) ; hauteur (+4) = hover
static GeeSphere gee_sphere_def = { { 0.0f, 0.0f, 0.0f }, 8.0f, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f };
// aiguille GC (TNeedleShoot) : boîte r0 5 (demi-longueur), r1 1 ; drapeaux DC de la roquette du Garanz
// (0x10001 | 2, prouvée contre les joueurs) au lieu du GC 0x40007
static GeeSphere gee_needle_box = { { 0.0f, 0.0f, 0.0f }, 5.0f, 1.0f, 1, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f };
// paramètres de variante GC 80493A90 (rayon de recherche 225, rotation 0x600)
struct GeeVariant { float search_radius; float f_04; long turn; long f_0C[4]; };
static GeeVariant gee_variant = { 225.0f, 0.0f, 0x600, { 0, 0, 0, 0 } };
// couleurs de la lueur GC 8043B0D0 (bleue), 8043B0E0 (rouge), 8043B0F0 (verte) ; a = intensité
static const GeeColor gee_blue = { 1.0f, 0.0f, 0.2f, 1.0f };
static const GeeColor gee_red = { 1.0f, 1.0f, 0.0f, 0.2f };
static const GeeColor gee_green = { 1.0f, 0.2f, 1.0f, 0.0f };
// motifs de clignotement GC 80493B78 (a allumé, b éteint, c fin)
static const char *const gee_blink[5] = {
    "ababaababaabbababbabbbbc", "abbabbababc", "ababaaabbaaabbbabbabababbbbc", "abaaabababbac",
    "ababababaabbaabbababaabaabaaabbbbc" };

#define GEE_DROP_RT 0x36                            // indice GC (phase 202 : tables Ep2 ; avant : 0x1C, Canadine)
#define GEE_SE_DEATH (EXT154B_SE_GEE + 0)           // GC 0x3A843 (zone 0x22 : 0x4003B20D)
#define GEE_SE_SHOT (EXT154B_SE_GEE + 1)            // GC 0x3AD17 : tir
#define GEE_SE_DASH (EXT154B_SE_GEE + 2)            // GC 0x3AD13 : élan
#define GEE_SE_STAB (EXT154B_SE_GEE + 3)            // GC 0x3AD15 : coup de dard
#define GEE_SE_WALL (EXT154B_SE_GEE + 4)            // GC 0x3A847 : aiguille contre le décor (zone 0x22 : 0x4003B20E)
// GC écartés (quota 5) : 0x3A914 (charge du tir, en boucle) et 0x3BC16 (descente de l'apparition haute)
#define GEE_SLOW 0x11                               // receive_attack type 0x11 = lenteur (slot 55), comme le GC
#define GEE_NEEDLE_NODE 7                           // GC : matrice +0x150 (3 x 4) -> nœud 7

static BinModel *gee_model;
static void *gee_breakup;                           // table de points du corps (TBreakUpMdl)
static unsigned long *gee_glow_ptr;                 // couleur diffuse de la matière du nœud 4
static void *gee_stats, *gee_attack, *gee_resist;
static GeeMove *gee_move;
static void *gee_vt[2 + 123];
static void *gee_needle_vt[2 + 15];

typedef long (*GeeTest)(void *);
typedef long (*GeeView2)(void *, float, float);
typedef long (*GeeView3)(void *, float, float, float);
typedef long (*GeeAct)(void *, void *, float);
typedef float (*GeeRecv)(void *, void *, GeeHit, GeeSphere *);
#define GEE_FADE(e, n) ((e)->fade.vt[2 + (n)])

static void *gee_dtor(Gee *e, short del);
static void gee_run_task(Gee *e);
static void gee_render(Gee *e);
static const char *gee_get_name(Gee *e);
static void gee_nothing(Gee *e);
static long gee_one(Gee *e);
static void gee_on_hit(Gee *e);
static void gee_on_death(Gee *e);
static void gee_run_phase(Gee *e, long phase, long ev);
static void gee_update_collision_spheres(Gee *e);
static long gee_update_floor(Gee *e, Vec3f *p);
static void gee_choose_attack(Gee *e);
static void gee_set_model(Gee *e);
static long gee_handle_orders(Gee *e);
static void gee_state_charge(Gee *e, long ev);
static void gee_state_rise(Gee *e, long ev);
static void gee_state_dead(Gee *e, long ev);
static void gee_set_glow_material(Gee *e);
static void gee_update_edit_mode(Gee *e);
static void gee_render_edit_mode(Gee *e);
static void gee_remove_member(Gee *e, void *m);
static void *gee_needle_dtor(GeeNeedle *n, short del);
static void gee_needle_run_task(GeeNeedle *n);
static void gee_needle_render(GeeNeedle *n);

// ---- chargement --------------------------------------------------------------------------------
void ext154b_gee_load_assets(void) {
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m)
        TBinModel_load_bml(m, 1, &gee_bml, 0, 0, 0);
    gee_model = m;
    if (m && (m->entry == 0 || m->motion == 0 || m->entry[0].object == 0 || m->entry[1].object == 0)) {
        TBinModel_release(m, 1);                  // fichier absent ou illisible : pas de Gee
        gee_model = 0;
    }
    if (gee_model == 0)
        return;
    Bp154b bp;
    ext154b_bp_get(EXT154B_BP_GEE, &bp);
    gee_stats = bp.stats;
    gee_attack = bp.attack;
    gee_resist = bp.resist;
    gee_move = (GeeMove *)bp.move;
    void *t = syMalloc_wrap(12);
    if (t)
        node_point_table_init(t, gee_model->entry[0].object);
    gee_breakup = t;
    // lueur : couleur diffuse du premier bloc de matière du nœud 4 (GC : plist + 4) ; seulement si ce bloc
    // est bien une matière chunk avec diffuse (types 17, 19, 21, 23) : le modèle est converti du GC
    gee_glow_ptr = 0;
    NjObject *o = object_tree_get_node(gee_model->entry[0].object, 4);
    if (o && o->model && o->model->plist) {
        long type = *(unsigned char *)o->model->plist;
        if (type == 17 || type == 19 || type == 21 || type == 23)
            gee_glow_ptr = (unsigned long *)((char *)o->model->plist + 4);
    }
    enemy_tint_proxy_init();
    for (long i = 0; i < 2 + 123; i++)
        gee_vt[i] = TObjEneMe1Canadin_vtable[i];
    gee_vt[2 + 0] = (void *)gee_dtor;
    gee_vt[2 + 1] = (void *)gee_run_task;
    gee_vt[2 + 2] = (void *)gee_render;
    gee_vt[2 + 13] = (void *)gee_get_name;
    gee_vt[2 + 37] = (void *)gee_nothing;                 // search_target (GC 26)
    gee_vt[2 + 69] = (void *)gee_nothing;                 // on_miss (GC 59)
    gee_vt[2 + 70] = (void *)gee_on_hit;                  // GC 60
    gee_vt[2 + 71] = (void *)gee_on_death;                // GC 61
    gee_vt[2 + 93] = (void *)gee_run_phase;               // GC 85
    gee_vt[2 + 94] = (void *)gee_update_collision_spheres;   // GC 86
    gee_vt[2 + 95] = (void *)TObjEneDD_update_collisions;    // GC 87
    gee_vt[2 + 107] = (void *)gee_update_floor;           // GC 99
    gee_vt[2 + 109] = (void *)TObjEneDD_ST_find_nearest_target;   // GC 102
    gee_vt[2 + 110] = (void *)gee_choose_attack;          // GC 103
    gee_vt[2 + 111] = (void *)gee_set_model;              // GC 104
    gee_vt[2 + 112] = (void *)gee_nothing;                // spawn_members (GC 105)
    gee_vt[2 + 113] = (void *)gee_handle_orders;          // GC 106
    gee_vt[2 + 114] = (void *)gee_one;                    // has_no_members (GC 107)
    gee_vt[2 + 115] = (void *)gee_state_charge;           // phase 4 (GC 108)
    gee_vt[2 + 116] = (void *)gee_state_rise;             // phase 5 (GC 109)
    gee_vt[2 + 117] = (void *)gee_state_dead;             // phase 14 (GC 110)
    gee_vt[2 + 118] = (void *)gee_set_glow_material;      // GC 111
    gee_vt[2 + 119] = (void *)gee_update_edit_mode;       // GC 112
    gee_vt[2 + 120] = (void *)gee_render_edit_mode;       // GC 113
    gee_vt[2 + 121] = (void *)gee_one;                    // can_attack_target (GC 114)
    gee_vt[2 + 122] = (void *)gee_remove_member;          // GC 115
    for (long i = 0; i < 2 + 15; i++)
        gee_needle_vt[i] = TObjColli_vtable[i];
    gee_needle_vt[2 + 0] = (void *)gee_needle_dtor;
    gee_needle_vt[2 + 1] = (void *)gee_needle_run_task;
    gee_needle_vt[2 + 2] = (void *)gee_needle_render;
}

void ext154b_gee_release_assets(void) {
    if (gee_breakup) {
        void **vt = *(void ***)((char *)gee_breakup + 8);   // vptr en +8 (12 octets sur DC)
        ((void *(*)(void *, short))vt[2])(gee_breakup, 1);
        gee_breakup = 0;
    }
    gee_glow_ptr = 0;
    if (gee_model) {
        TBinModel_release(gee_model, 1);
        gee_model = 0;
    }
}

// ---- fonctions d'appui -------------------------------------------------------------------------
static void gee_select_variant(Gee *e) {
    if ((long)floorf(e->entry_param1) == 0)
        e->type_flags = (e->type_flags | 0x100) & ~0x200;         // IN FIGHTER
    else
        e->type_flags = (e->type_flags | 0x200) & ~0x100;         // OUT FIGHTER
    if ((long)floorf(e->entry_param2) == 0)
        e->type_flags = (e->type_flags | 0x2000000) & ~0x4000000; // LOW APPEAR
    else
        e->type_flags = (e->type_flags | 0x4000000) & ~0x2000000; // HIGH APPEAR
    e->needle_speed = e->entry_param4 + 6.0f;
    if (e->needle_speed < 0.01f)
        e->needle_speed = 0.01f;
    e->appear_speed = e->entry_param3 + 1.0f;
    if (e->appear_speed < 1.0f)
        e->appear_speed = 1.0f;
}

static void gee_pack_glow(Gee *e) {
    // GC : octet bas = a, puis r, g, b x 0,8 (mot gros-boutiste des données petit-boutistes) -> DC ARGB
    e->glow_material = ((unsigned long)(e->glow.a * 255.0f) & 0xFF) << 24 |
                       ((unsigned long)(e->glow.r * 255.0f) & 0xFF) << 16 |
                       ((unsigned long)(e->glow.g * 255.0f) & 0xFF) << 8 |
                       ((unsigned long)(e->glow.b * 255.0f * 0.8f) & 0xFF);
}

static void gee_set_glow(Gee *e, const GeeColor *c) {
    e->glow = *c;
    gee_pack_glow(e);
}

static void gee_start_blink(Gee *e, long pattern) {
    gee_set_glow(e, &gee_green);
    e->glow_mode = 3;
    e->blink_pattern = pattern;
    e->blink_timer = 2;
    e->blink_index = 0;
}

static void gee_update_glow(Gee *e) {
    switch (e->glow_mode) {
    case 1:
        if (e->glow.a <= 0.0f) {
            e->glow.a = 0.0f;
            e->glow_mode = 0;
        } else
            e->glow.a -= 0.06f;
        gee_pack_glow(e);
        break;
    case 2:
        if (e->glow.a >= 1.0f) {
            e->glow.a = 1.0f;
            e->glow_mode = 0;
        } else
            e->glow.a += 0.06f;
        gee_pack_glow(e);
        break;
    case 3:
        e->blink_timer++;
        if ((float)e->blink_timer >= 2.0f) {
            e->blink_timer = 0;
            char c = gee_blink[e->blink_pattern][e->blink_index++];
            if (c == 'a')
                e->glow.a = 1.0f;
            else if (c == 'b')
                e->glow.a = 0.0f;
            else if (c == 'c') {
                e->glow_mode = 0;
                e->glow = gee_blue;
            }
            gee_pack_glow(e);
        }
        break;
    }
}

static void gee_update_center(Gee *e) {
    e->center.x = e->pos.x;
    e->center.y = e->center_height;
    e->center.z = e->pos.z;
    e->effect_pos = e->center;
}

// altitude visée au pas de 0,5 (bit 0x80000 à l'arrivée)
static void gee_approach(Gee *e, float h) {
    float d = h - e->center_height;
    e->type_flags &= ~0x80000;
    if (d >= 0.5f)
        e->center_height += 0.5f;
    else if (d <= -0.5f)
        e->center_height -= 0.5f;
    else {
        e->center_height = h;
        e->type_flags |= 0x80000;
    }
}

// même chose au pas de l'apparition (param3 + 1)
static void gee_approach_fast(Gee *e, float h) {
    float d = h - e->center_height;
    float s = e->appear_speed;
    e->type_flags &= ~0x80000;
    if (d >= s)
        e->center_height += s;
    else if (d <= -s)
        e->center_height -= s;
    else {
        e->center_height = h;
        e->type_flags |= 0x80000;
    }
}

static void gee_floor_under(Gee *e) {
    Vec3f p = e->pos;
    p.y = e->center_height;
    gee_update_floor(e, &p);
}

static void gee_hover_to(Gee *e, float h) {
    gee_approach(e, h);
    gee_floor_under(e);
}

static void gee_face_dir(Gee *e) {
    long a = (long)(atan2f(e->target_dir.x, e->target_dir.z) * 65536.0f / 6.283184f);
    e->angle_y = (short)angle_approach(e->angle_y, a, 0x400);
}

static void gee_face_target(Gee *e) {
    if (entity_is_alive(e->target_entity)) {
        TObjEneDD_ST_target_point_from_target(e);
        TObjEneDD_ST_update_target_direction(e);
        gee_face_dir(e);
    }
}

static long gee_retarget(Gee *e) {
    return TObjEneDD_ST_check_target_or_retarget(e, 200.0f);
}

static long gee_target_lost(Gee *e) {
    if (e->target_entity == 0) {
        TObjEnemy_set_phase(e, 15);
        return 1;
    }
    return 0;
}

static void gee_untargetable(Gee *e) { ((Fn154b)VT154B(e, 101))(e); }
static void gee_targetable(Gee *e) { ((Fn154b)VT154B(e, 102))(e); }
static void gee_collisions(Gee *e) { ((Fn154b)VT154B(e, 95))(e); }

static void gee_play(long id, Vec3f *p) { snd_play_se_at_pos(id, p, 0, 0); }

// ---- création ----------------------------------------------------------------------------------
static void gee_init(Gee *e) {
    TObjEnemy_init_position(e);
    gee_set_model(e);
    TObjEnemy_setup_collision_spheres(e, &gee_sphere_def, 1);
    e->motion_table = gee_motions;
    e->motion_list = gee_model->motion;
    e->motion_index = 0;
    TObjMotion_set_motion(e, e->motion_index);
    TObjEnemy_init_battle_params(e, gee_stats, gee_attack, gee_resist);
    entity_set_attribute_native(e);
    e->variant_params = &gee_variant;
    TObjEnemy_set_drop_rt_index(e, GEE_DROP_RT);
    e->wall_margin = 10.0f;
    TObjEneDD_ST_init_retarget_interval(e, 45);
    TObjEneDD_ST_init_los_check_interval(e, 45);
    enemy_enable_obstacle_probe(e);
    e->entity_flags |= 0x1000000;
    e->move = gee_move;
    ((Fn154b)GEE_FADE(e, 2))(&e->fade);                   // show
    e->raised_height = 45.0f;
    e->cruise_height = 15.0f;
    e->random_height = (float)rand() / 32768.0f * 5.0f + 15.0f;
    e->hover_height = e->cruise_height;
    e->center_height = e->pos.y + e->hover_height;
    e->start_timer = 0;
    e->attack_count = 0;
    e->f_0428 = 0;
    e->tint_color = 0;
    e->node_pos[0] = e->pos;
    e->node_pos[1] = e->pos;
    e->choose_counter = 0;
    e->step = 0;
    e->timer = 0;
    e->side = 0;
    e->f_045C = 0;
    e->angle_step = 0;
    e->fa = 0.0f;
    e->fb = 0.0f;
    e->fc = 0.0f;
    e->aim.x = 0.0f;
    e->aim.y = 0.0f;
    e->aim.z = 0.0f;
    e->effect0 = 0;
    e->effect1 = 0;
    e->glow = gee_red;
    e->glow.a = 0.0f;
    e->glow_mode = 0;
    e->glow_material = 0;
    e->blink_pattern = 0;
    e->blink_timer = 0;
    e->blink_index = 0;
    gee_update_center(e);
    entity_set_collision_sphere_local_pos(e, e->spheres, 0);
    e->phase = 0;
    gee_run_phase(e, e->phase, 4);
    e->leader_id = e->entity_id;
}

void *ext154b_gee_create(void *rec) {
    if (gee_model == 0)
        return 0;
    Gee *e = (Gee *)THeap_heap_alloc(obj_heap, sizeof(Gee));
    if (e == 0)
        return 0;
    TObjEneDD_ST_ctor(e, tl_04);
    e->vt = gee_vt;
    TMaterialFadeAdditive_ctor(&e->fade);
    e->name = gee_class_name;
    e->size = sizeof(Gee);
    TObjEnemy_call_init_from_enemy_entry(e, rec);
    e->type_flags = 0;
    gee_select_variant(e);
    e->group_leader = e;
    e->in_group = 0;
    gee_init(e);
    return e;
}

static void *gee_dtor(Gee *e, short del) {
    if (e) {
        e->vt = gee_vt;
        if (e->effect1) {
            ((GeeObj *)e->effect1)->flags |= 1;
            e->effect1 = 0;
        }
        entity_free_collision_spheres(e);
        TMaterialFadeAdditive_dtor(&e->fade, -1);
        TObjEneDD_ST_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

// ---- slots simples ---------------------------------------------------------------------------
static const char *gee_get_name(Gee *e) { return gee_display_name; }
static void gee_nothing(Gee *e) {}
static long gee_one(Gee *e) { return 1; }
static void gee_remove_member(Gee *e, void *m) {}

static void gee_on_hit(Gee *e) {
    if (e->phase != 13)
        TObjEnemy_set_phase(e, 13);
}

static void gee_on_death(Gee *e) {
    if (e->phase != 14 && e->phase != 12)
        TObjEnemy_set_phase(e, 14);
}

static void gee_update_collision_spheres(Gee *e) {
    e->hover_height = e->center_height - e->pos.y;
    if (e->hover_height >= 30.0f)
        ((Fn154b)VT154B(e, 103))(e);                      // sphères « en l'air »
    else
        ((Fn154b)VT154B(e, 104))(e);                      // sphères « au sol »
    e->spheres->local.y = e->hover_height;
}

static long gee_update_floor(Gee *e, Vec3f *p) {
    long r = TObjEneDD_update_floor(e, p);
    if (r == 0)
        e->type_flags &= ~0x1000000;
    else
        e->type_flags |= 0x1000000;
    return r;
}

static void gee_choose_attack(Gee *e) {
    if (e->type_flags & 0x100)
        TObjEnemy_set_phase(e, 8);                        // IN FIGHTER : mêlée
    else if (e->in_group == 0) {
        if (e->choose_counter < 2) {                      // OUT FIGHTER : deux salves, puis mêlée
            TObjEnemy_set_phase(e, 7);
            e->choose_counter++;
        } else {
            TObjEnemy_set_phase(e, 8);
            e->choose_counter = 0;
        }
    } else
        TObjEnemy_set_phase(e, 7);
}

static void gee_set_model(Gee *e) {
    e->model = gee_model->entry[0].object;
    e->texlist = gee_model->entry[0].texlist;
}

static long gee_handle_orders(Gee *e) {
    if (e->type_flags & 0x40) {
        e->type_flags &= ~0x40;
        TObjEnemy_set_phase(e, 12);
        return 1;
    }
    return 0;
}

static void gee_set_glow_material(Gee *e) {
    if (gee_glow_ptr)
        *gee_glow_ptr = e->glow_material;
}

// ---- tâche ---------------------------------------------------------------------------------------
static void gee_run_task(Gee *e) {
    if (is_edit_mode()) {
        gee_update_edit_mode(e);
        return;
    }
    if (((FnL154b)VT154B(e, 89))(e) != 4) {               // TObjEneDD_ST_update
        ((Fn154b)VT154B(e, 91))(e);                       // TObjEneDD_update_phase
        gee_update_glow(e);
    }
    gee_update_center(e);
    LockOn_offer_object_as_target_wrap(e);
    ((Fn154b)VT154B(e, 106))(e);
}

// ---- phases -------------------------------------------------------------------------------------
// 0 : début (caché quelques images)
static void gee_state_start(Gee *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 0;
        enemy_set_ai_state(e, 3);
        gee_untargetable(e);
        e->type_flags |= 0x400000;
        e->glow_mode = 1;
        e->step = 0;
        break;
    case 3:
        if (e->step > 3) {
            if (e->in_group == 0)
                e->type_flags |= 0x100000;
            TObjEnemy_set_phase(e, (e->type_flags & 0x2000000) ? 1 : 2);
        }
        break;
    case 0:
        e->step++;
        e->type_flags &= ~0x1000000;
        break;
    }
}

// 1 : apparition basse (fondu et effet de sortie au sol)
static void gee_state_appear_low(Gee *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 0;
        enemy_set_ai_state(e, 3);
        e->type_flags &= ~0x400000;
        gee_untargetable(e);
        e->entity_flags &= ~0x1000000;
        e->glow_mode = 1;
        enemy_fade_start_appear(&e->fade);
        enemy_play_emerge_effect(&e->pos);
        break;
    case 3:
        if (((GeeTest)GEE_FADE(e, 5))(&e->fade))
            TObjEnemy_set_phase(e, 3);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        gee_hover_to(e, e->pos.y + e->cruise_height);
        gee_update_collision_spheres(e);
        break;
    }
}

// 2 : apparition haute (part de pos.y + 150, invincible pendant la descente)
static void gee_state_appear_high(Gee *e, long ev) {
    switch (ev) {
    case 4: {
        e->motion_index = 0;
        enemy_set_ai_state(e, 3);
        e->type_flags &= ~0x400000;
        e->type_flags &= ~0x80000;
        e->entity_flags |= 0x1000000;
        gee_untargetable(e);
        e->glow_mode = 1;
        enemy_fade_start_appear(&e->fade);
        Vec3f p = e->pos;
        p.y += 150.0f;
        e->center_height = p.y;
        enemy_play_warp_in_effect(&p);
        ((Fn154b)VT154B(e, 97))(e);                       // set_invincible
        e->step = 0;
        break;
    }
    case 3:
        if (e->type_flags & 0x80000) {
            TObjEnemy_set_phase(e, 3);
            ((Fn154b)VT154B(e, 98))(e);                   // clear_invincible
        }
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->step == 1) {
            gee_approach_fast(e, e->cruise_height + e->pos.y);
            gee_floor_under(e);
        } else if (e->step == 0 && ((GeeTest)GEE_FADE(e, 5))(&e->fade))
            e->step = 1;
        gee_update_collision_spheres(e);
        break;
    case 5:
        ((Fn154b)VT154B(e, 98))(e);
        e->entity_flags &= ~0x1000000;
        break;
    }
}

// 3 : repos en croisière, attend une cible
static void gee_state_idle(Gee *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 0;
        enemy_set_ai_state(e, 3);
        e->type_flags &= ~0x400000;
        gee_targetable(e);
        e->entity_flags &= ~0x1000000;
        e->glow_mode = 1;
        break;
    case 3:
        if (!gee_handle_orders(e)) {
            if (e->type_flags & 1) {
                e->type_flags &= ~1;
                TObjEnemy_set_phase(e, 4);
            } else if (entity_is_alive(e->target_entity))
                TObjEnemy_set_phase(e, 4);
        }
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->in_group != 1)
            gee_retarget(e);
        gee_hover_to(e, e->pos.y + (e->in_group == 2 ? 25.0f : e->cruise_height));
        gee_collisions(e);
        break;
    case 5:
        e->entity_flags &= ~0x1000000;
        break;
    }
}

// 4 (slot 115) : la lueur bleue s'allume, puis montée
static void gee_state_charge(Gee *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 0;
        enemy_set_ai_state(e, 4);
        e->type_flags &= ~0x400000;
        gee_targetable(e);
        e->entity_flags &= ~0x1000000;
        e->glow.r = gee_blue.r;
        e->glow.g = gee_blue.g;
        e->glow.b = gee_blue.b;
        gee_pack_glow(e);
        e->step = 0;
        break;
    case 3:
        if (!gee_handle_orders(e) && (e->type_flags & 2)) {
            e->type_flags &= ~2;
            TObjEnemy_set_phase(e, e->in_group == 1 ? 6 : 5);
        }
        break;
    case 0:
        TObjMotion_advance_motion(e);
        gee_retarget(e);
        switch (e->step) {
        case 0:
            e->start_timer--;
            if (e->start_timer < 1) {
                e->glow_mode = 2;
                e->step = 1;
            }
            break;
        case 1:
            if (e->glow_mode == 0) {
                e->type_flags |= 0x8000;
                if (e->in_group == 0)
                    e->type_flags |= 2;
                if (e->in_group == 0 || e->in_group == 1)
                    e->step = 3;
            }
            gee_face_target(e);
            break;
        case 3:
            gee_face_target(e);
            break;
        }
        gee_hover_to(e, e->pos.y + e->cruise_height);
        gee_collisions(e);
        break;
    case 5:
        ((Fn154b)VT154B(e, 98))(e);
        break;
    }
}

// 5 (slot 116) : montée à la hauteur de tir, puis choix de l'attaque
static void gee_state_rise(Gee *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 0;
        enemy_set_ai_state(e, 5);
        e->type_flags &= ~0x400000;
        gee_targetable(e);
        e->entity_flags |= 0x1000000;
        break;
    case 3:
        if (e->type_flags & 0x80000) {
            e->attack_count = 0;
            gee_choose_attack(e);
        }
        break;
    case 0:
        TObjMotion_advance_motion(e);
        gee_retarget(e);
        gee_face_target(e);
        gee_hover_to(e, e->pos.y + e->raised_height);
        gee_collisions(e);
        break;
    }
}

// 6 : attente d'un ordre du meneur (membre de groupe GC ; atteinte aussi au retour au point de départ)
static void gee_state_follow(Gee *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 0;
        enemy_set_ai_state(e, 6);
        e->type_flags &= ~0x400000;
        gee_targetable(e);
        e->entity_flags |= 0x1000000;
        e->step = 0;
        break;
    case 3:
        if (!gee_handle_orders(e) && e->step == 3) {
            e->attack_count = 0;
            gee_choose_attack(e);
        }
        break;
    case 0:
        TObjMotion_advance_motion(e);
        gee_retarget(e);
        switch (e->step) {
        case 0:
            if (e->type_flags & 4) {
                e->type_flags &= ~4;
                if (e->type_flags & 0x200) {
                    e->step = 1;
                    gee_start_blink(e, 1);
                } else {
                    e->step = 2;
                    gee_start_blink(e, 3);
                }
            }
            gee_face_target(e);
            gee_hover_to(e, e->pos.y + e->raised_height);
            break;
        case 1:
            if (e->glow_mode == 0)
                e->step = 3;
            gee_face_target(e);
            gee_hover_to(e, e->pos.y + e->raised_height);
            break;
        case 2:
            gee_face_target(e);
            if (e->glow_mode == 0) {
                gee_hover_to(e, e->pos.y + e->random_height);
                if (e->type_flags & 0x80000)
                    e->step = 3;
            } else
                gee_hover_to(e, e->pos.y + e->raised_height);
            break;
        }
        gee_collisions(e);
        break;
    }
}

static void gee_spawn_needle(Gee *e);

// 7 : tir d'aiguilles (OUT FIGHTER) : approche à 70, visée (lueur rouge), coup « tuki », aiguille au nœud 7
static void gee_state_needle(Gee *e, long ev) {
    switch (ev) {
    case 4:
        enemy_set_ai_state(e, 7);
        e->type_flags |= 0x10000;
        e->type_flags &= ~0x400000;
        gee_targetable(e);
        e->entity_flags |= 0x1000000;
        gee_set_glow(e, &gee_blue);
        e->step = 1;
        e->timer = 0;
        e->effect0 = 0;
        e->effect1 = 0;
        break;
    case 3:
        if (!gee_handle_orders(e) && !gee_target_lost(e) && e->step == 6)
            TObjEnemy_set_phase(e, (e->type_flags & 0x100000) ? 9 : 10);
        break;
    case 0: {
        TObjMotion_advance_motion(e);
        long ok;
        if (e->step == 1)
            ok = gee_retarget(e);
        else
            ok = TObjEneDD_ST_check_target_visible_or_any(e);
        if (!ok)
            break;
        TObjEneDD_ST_target_point_from_target(e);
        switch (e->step) {
        case 1:
            TObjEneDD_ST_update_target_direction(e);
            // GC : à moins de 70 (le meneur accepte toujours la cible : pas d'autre joueur cherché)
            if (e->target_distance < 70.0f) {
                e->step = 2;
                e->type_flags |= 0x40000;
            }
            enemy_turn_and_move_slide_update_floor(e, 0x200, 0.5f);
            break;
        case 2:
            TObjEneDD_ST_update_target_direction(e);
            gee_face_dir(e);
            e->step = 3;
            gee_set_glow(e, &gee_red);
            e->aim = e->target_pos;
            break;
        case 3: {
            TObjEneDD_ST_update_target_direction(e);
            gee_face_dir(e);
            Vec3f v = e->target_pos;
            njSubVector(&v, &e->aim);
            if (vec3_normalize_xz(&v) < 0.6f)
                e->aim = e->target_pos;
            else {
                e->aim.x += v.x * 0.6f;
                e->aim.y += v.y * 0.6f;
                e->aim.z += v.z * 0.6f;
            }
            e->timer++;
            if (e->timer > e->move->aim_frames) {
                e->motion_index = 1;                      // tuki
                e->step = 4;
                e->timer = 0;
                gee_play(GEE_SE_SHOT, &e->center);
            }
            break;
        }
        case 4:
            e->timer++;
            if (e->timer > 14) {
                e->step = 5;
                e->type_flags &= ~0x40000;
                gee_set_glow(e, &gee_blue);
                e->attack_count++;
                gee_spawn_needle(e);
                e->timer = 0;
            }
            break;
        case 5:
            e->timer++;
            if (e->timer > e->move->reload_frames) {
                e->timer = 0;
                e->step = (e->attack_count < e->move->shot_count) ? 1 : 6;
            }
            break;
        }
        gee_approach(e, e->pos.y + e->raised_height);
        gee_collisions(e);
        break;
    }
    case 5:
        e->type_flags &= ~0x40000;
        gee_set_glow(e, &gee_blue);
        break;
    }
}

// 8 : mêlée (IN FIGHTER, ou OUT FIGHTER toutes les trois attaques) : élans de côté, approche, dard
static void gee_state_melee(Gee *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 0;
        enemy_set_ai_state(e, 8);
        e->type_flags &= ~0x400000;
        gee_targetable(e);
        e->entity_flags &= ~0x1000000;
        e->type_flags &= ~0x80000;
        e->step = 0;
        e->timer = 40;
        e->side = 0;
        e->fa = 0.0f;
        e->fb = 0.0f;
        break;
    case 3:
        if (!gee_handle_orders(e) && !gee_target_lost(e) && e->step == 5)
            TObjEnemy_set_phase(e, 9);
        break;
    case 0: {
        TObjMotion_advance_motion(e);
        long ok;
        if (e->step == 0)
            ok = gee_retarget(e);
        else
            ok = TObjEneDD_ST_check_target_visible_or_any(e);
        if (!ok)
            break;
        long stab = 0;
        switch (e->step) {
        case 0:
            TObjEneDD_ST_target_point_from_target(e);
            TObjEneDD_ST_update_target_direction(e);
            gee_face_dir(e);
            e->timer++;
            if (e->timer > 40) {
                e->timer = 0;
                e->step = 1;
                if (e->type_flags & 0x40000) {
                    if (e->target_distance < 40.0f) {
                        e->step = 2;
                        gee_set_glow(e, &gee_red);
                    }
                } else if (e->target_distance < 100.0f)
                    e->type_flags |= 0x40000;             // le meneur (soi-même) accepte la cible
            }
            gee_hover_to(e, e->pos.y + e->hover_height);
            break;
        case 1:                                           // élan de côté (4 images), alterné
            if (e->timer == 0) {
                TObjEneDD_ST_target_point_from_target(e);
                TObjEneDD_ST_update_target_direction(e);
                gee_play(GEE_SE_DASH, &e->center);
                float k = 0.023570226f;                   // 1 / racine(1800)
                float s = k * 7.5f;
                if (e->side == 1) {
                    e->side = 0;
                    s = -s;
                } else
                    e->side = 1;
                float x = e->target_dir.x;
                e->target_dir.x = x * k * 30.0f + e->target_dir.z * s;
                e->target_dir.z = e->target_dir.z * k * 30.0f - x * s;
                e->fa = k * 956.25f * 0.25f;
                e->fb = (e->cruise_height - e->hover_height) * 0.25f;
            }
            e->spheres->flags |= 0x28;
            e->timer++;
            if (e->timer > 3) {
                e->timer = 0;
                e->step = 0;
                e->spheres->flags &= ~0x28;
            }
            e->center_height += e->fb;
            enemy_move_probe_to_wall_update_floor(e, e->target_dir.x, e->target_dir.z, e->fa);
            break;
        case 2:                                           // approche à portée du dard, en descendant
            TObjEneDD_ST_target_point_from_target(e);
            TObjEneDD_ST_update_target_direction(e);
            gee_face_dir(e);
            gee_approach(e, e->pos.y + e->cruise_height);
            if (e->target_distance >= 18.0f) {
                if (e->target_distance > 40.0f)
                    e->step = 1;
                enemy_turn_and_move_to_wall_update_floor(e, 0x200, e->move->chase_speed);
            } else if (e->hover_height < 20.0f) {
                e->timer = 0;
                e->step = 3;
            }
            break;
        case 3:
            e->motion_index = 1;                          // tuki
            e->step = 4;
            gee_play(GEE_SE_STAB, &e->center);
            stab = 1;
            break;
        case 4:
            stab = 1;
            break;
        }
        if (stab) {
            TObjEneDD_ST_target_point_from_target(e);
            TObjEneDD_ST_update_target_direction(e);
            gee_face_dir(e);
            e->timer++;
            if (e->motion_index == 0) {                   // coup fini (tuki enchaîne sur l'attente)
                if (e->attack_count < 3) {
                    e->timer = 0;
                    if (e->target_distance < 13.0f)
                        e->step = 3;
                    else if (e->target_distance < 40.0f)
                        e->step = 2;
                    else {
                        e->step = 1;
                        gee_set_glow(e, &gee_blue);
                        if (e->target_distance > 100.0f)
                            e->type_flags &= ~0x40000;
                    }
                } else
                    e->step = 5;
            } else if (TObjMotion_frame_reached(e, 10.0f)) {
                e->attack_count++;
                GeeObj *t = e->target_entity;
                if (e->hover_height < 20.0f && ((GeeAct)VT154B(t, 22))(t, e, 1.0f)) {
                    ((GeeAct)VT154B(t, 24))(t, e, 1.0f);  // dégâts
                    ((GeeAct)VT154B(t, 27))(t, e, 3.0f);  // recul
                    if (entity_rand_float(e) <= 0.25f) {
                        GeeHit h;
                        h.kind = GEE_SLOW;
                        h.power = 0.0f;
                        ((GeeRecv)VT154B(t, 25))(t, e, h, 0);
                    }
                }
            }
            gee_hover_to(e, e->pos.y + e->cruise_height);
        }
        gee_collisions(e);
        break;
    }
    case 5:
        e->type_flags &= ~0x40000;
        gee_set_glow(e, &gee_blue);
        e->spheres->flags &= ~0x28;
        break;
    }
}

// 9 : ronde autour de la cible (quatre passes en spirale), puis nouvelle attaque
static void gee_state_circle(Gee *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 0;
        enemy_set_ai_state(e, 9);
        e->type_flags &= ~0x400000;
        gee_targetable(e);
        e->attack_count = 0;
        e->step = 1;
        e->spheres->flags |= 0x28;
        e->timer = 0;
        e->side = 0;
        e->angle_step = 0;
        e->fa = 0.0f;
        e->fb = 0.0f;
        e->fc = 0.0f;
        e->aim.x = 0.0f;
        e->aim.y = 0.0f;
        e->aim.z = 0.0f;
        break;
    case 3:
        if (!gee_handle_orders(e) && !gee_target_lost(e) && e->side > 3)
            gee_choose_attack(e);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (gee_retarget(e)) {
            if (e->step == 1) {
                if (e->timer == 0) {
                    TObjEneDD_ST_target_point_from_target(e);
                    TObjEneDD_ST_update_target_direction(e);
                    float r = entity_rand_symmetric(e) * 8192.0f;
                    if (r < 0.0f)
                        r -= 12288.0f;
                    else
                        r += 12288.0f;
                    e->angle_step = (long)(r * 0.125f);
                    e->aim.x = -e->target_dir.x;
                    e->aim.z = -e->target_dir.z;
                    e->fa = (e->raised_height - e->hover_height) * 0.125f;
                    e->fc = (70.0f - e->target_distance) * 0.125f;
                    e->fb = e->target_distance;
                    gee_play(GEE_SE_DASH, &e->center);
                }
                e->timer++;
                if (e->timer > 7) {
                    e->side++;
                    e->step = 0;
                    e->spheres->flags &= ~0x28;
                }
                e->center_height += e->fa;
                rotate_point_2d(&e->aim.x, &e->aim.z, e->angle_step);
                e->fb += e->fc;
                Vec3f d;
                d.x = e->aim.x * e->fb + e->target_pos.x;
                d.y = e->pos.y;
                d.z = e->aim.z * e->fb + e->target_pos.z;
                njSubVector(&d, &e->pos);
                float sp = vec3_normalize_xz(&d);
                enemy_move_probe_to_wall_update_floor(e, d.x, d.z, sp);
                e->angle_y = (long)(atan2f(e->aim.x, e->aim.z) * 65536.0f / 6.283184f) + 0x8000;
            } else if (e->step == 0) {
                TObjEneDD_ST_target_point_from_target(e);
                TObjEneDD_ST_update_target_direction(e);
                gee_face_dir(e);
                gee_hover_to(e, e->pos.y + e->raised_height);
                e->timer++;
                if (e->timer > 30) {
                    e->timer = 0;
                    e->step = 1;
                }
            }
            gee_collisions(e);
        }
        break;
    case 5:
        e->spheres->flags &= ~0x28;
        break;
    }
}

// 10 : retour au point de départ (non ciblable)
static void gee_state_return(Gee *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 0;
        enemy_set_ai_state(e, 10);
        e->type_flags &= ~0x400000;
        gee_untargetable(e);
        e->attack_count = 0;
        break;
    case 3:
        if (!gee_handle_orders(e) && e->target_distance < 1.0f)
            TObjEnemy_set_phase(e, 6);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        TObjEneDD_ST_set_target_point(e, &e->spawn_pos);
        TObjEneDD_ST_update_target_direction(e);
        gee_face_dir(e);
        gee_approach(e, e->pos.y + e->raised_height);
        enemy_move_slide_update_floor(e, e->target_dir.x, e->target_dir.z, 0.8f);
        gee_update_collision_spheres(e);
        break;
    }
}

// 12 : disparition sur ordre (fondu de 25 images)
static void gee_state_vanish(Gee *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 0;
        enemy_set_ai_state(e, 12);
        gee_untargetable(e);
        e->type_flags &= ~0x400000;
        e->entity_flags |= 0x800;
        entity_send_set_entry_cleared(e);
        ((void (*)(GeeFade *, long))GEE_FADE(e, 1))(&e->fade, 25);
        ((Fn154b)GEE_FADE(e, 2))(&e->fade);
        break;
    case 3:
        if (((GeeTest)GEE_FADE(e, 4))(&e->fade) && gee_one(e))
            e->flags |= 1;
        break;
    }
}

// 13 : recul (chute amortie si haut, rebond, attente au sol)
static void gee_state_flinch(Gee *e, long ev) {
    switch (ev) {
    case 4:
        e->motion_index = 3;
        TObjMotion_advance_motion(e);
        e->type_flags &= ~0x400000;
        gee_targetable(e);
        e->entity_flags &= ~0x1000000;
        e->step = 0;
        if (e->center_height <= e->pos.y + e->cruise_height + 5.0f)
            e->timer = 2;
        else
            e->timer = 0;
        e->fa = 0.0f;
        e->fb = 0.0f;
        break;
    case 3:
        if (e->timer == 3)
            TObjEnemy_set_phase(e, e->flinch_return_phase);
        break;
    case 0: {
        TObjMotion_advance_motion(e);
        Vec3f v = e->velocity;
        float sp = vec3_normalize_xz(&v);
        enemy_move_slide_snap_floor(e, v.x, v.z, sp);
        e->velocity.x = v.x * (sp * 0.5f);
        e->velocity.z = v.z * (sp * 0.5f);
        switch (e->timer) {
        case 0:
            e->fa -= 0.13f;
            if (e->fa < -4.0f)
                e->fa = -4.0f;
            e->center_height += e->fa;
            if (e->center_height < e->pos.y + e->cruise_height + 12.0f) {
                e->timer = 1;
                if (e->fa > -2.0f)
                    e->fa = -2.0f;
                e->fb = e->fa * e->fa / 30.0f;
            }
            break;
        case 1:
            e->fa += e->fb;
            e->center_height += e->fa;
            if (e->fa >= 0.0f && e->center_height > e->pos.y + e->cruise_height) {
                e->center_height = e->pos.y + e->cruise_height;
                e->step = 0;
                e->timer = 2;
            }
            break;
        case 2:
            e->step++;
            if (e->step >= e->move->flinch_frames)
                e->timer = 3;
            break;
        }
        gee_collisions(e);
        break;
    }
    case 5:
        TObjEnemy_clear_damage_state(e);
        e->motion_index = 0;
        break;
    }
}

// 14 (slot 117) : mort (éclatement du modèle)
static void gee_state_dead(Gee *e, long ev) {
    switch (ev) {
    case 4:
        TBreakUpMdl_create(gee_breakup, 0, e->texlist, &e->center, e->angle_y);
        gee_play(GEE_SE_DEATH, &e->pos);
        e->type_flags |= 0x400000;
        e->entity_flags |= 0x1000000;
        enemy_on_defeated(e);
        break;
    case 0:
        e->flags |= 1;
        break;
    }
}

// 15 : cible perdue (attente d'une minute, puis retour au point de départ)
static void gee_state_lost(Gee *e, long ev) {
    switch (ev) {
    case 4:
        enemy_set_ai_state(e, 15);
        e->type_flags &= ~0x400000;
        gee_targetable(e);
        e->step = 0;
        break;
    case 3:
        if (e->step == 2)
            gee_choose_attack(e);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (gee_retarget(e))
            e->step = 2;
        if (e->step == 1) {
            TObjEneDD_ST_set_target_point(e, &e->spawn_pos);
            TObjEneDD_ST_update_target_direction(e);
            gee_face_dir(e);
            gee_approach(e, e->pos.y + e->raised_height);
            if (e->target_distance > 2.0f)
                enemy_move_slide_update_floor(e, e->target_dir.x, e->target_dir.z, 0.8f);
        } else if (e->step == 0) {
            e->timer++;
            if (e->timer > 59)
                e->step = 1;
            gee_hover_to(e, e->pos.y + e->hover_height);
        }
        gee_collisions(e);
        break;
    }
}

// 17 : essai des motions (mise au point GC) ; 18 : vol droit devant à hauteur de croisière
static void gee_state_debug(Gee *e, long ev) {
    if (ev == 4) {
        e->motion_index = 0;
        e->step = 0;
    } else if (ev == 0) {
        TObjMotion_advance_motion(e);
        e->step++;
        if (e->step > 90) {
            e->step = 0;
            e->motion_index++;
            if (e->motion_index > 3)
                e->motion_index = 0;
        }
    }
}

static void gee_state_glide(Gee *e, long ev) {
    if (ev == 4) {
        e->motion_index = 0;
        e->center_height = e->pos.y + e->cruise_height;
        e->fa = njSin(e->angle_y);
        e->fb = njCos(e->angle_y);
    } else if (ev == 0) {
        TObjMotion_advance_motion(e);
        e->center_height = e->pos.y + e->cruise_height;
        e->center.y = e->center_height;
        enemy_move_slide_update_floor(e, e->fa, e->fb, 0.2f);
    }
}

static void gee_run_phase(Gee *e, long phase, long ev) {
    switch (phase) {
    case 0: gee_state_start(e, ev); break;
    case 1: gee_state_appear_low(e, ev); break;
    case 2: gee_state_appear_high(e, ev); break;
    case 3: gee_state_idle(e, ev); break;
    case 4: ((void (*)(Gee *, long))VT154B(e, 115))(e, ev); break;
    case 5: ((void (*)(Gee *, long))VT154B(e, 116))(e, ev); break;
    case 6: gee_state_follow(e, ev); break;
    case 7: gee_state_needle(e, ev); break;
    case 8: gee_state_melee(e, ev); break;
    case 9: gee_state_circle(e, ev); break;
    case 10: gee_state_return(e, ev); break;
    case 12: gee_state_vanish(e, ev); break;
    case 13: gee_state_flinch(e, ev); break;
    case 14: ((void (*)(Gee *, long))VT154B(e, 117))(e, ev); break;
    case 15: gee_state_lost(e, ev); break;
    case 17: gee_state_debug(e, ev); break;
    case 18: gee_state_glide(e, ev); break;
    }
}

// ---- rendu ----------------------------------------------------------------------------------------
static void gee_render(Gee *e) {
    long vis;
    if (is_edit_mode()) {
        gee_render_edit_mode(e);
        return;
    }
    if (e->type_flags & 0x400000)
        vis = 0;
    else if (is_online_game())
        vis = ((GeeView3)VT154B(e, 12))(e, online_view_near, online_view_far, 15.0f);
    else if (((GeeView2)VT154B(e, 11))(e, 400.0f, 15.0f))
        vis = 1;
    else
        vis = 0;
    if (!vis) {
        e->node_pos[0] = e->center;
        e->node_pos[1] = e->center;
        return;
    }
    if (e->type_flags & 0x1000000)
        TObjEneDD_draw_ground_shadow(e, 0);
    TObjEneDD_set_simple_light(e);
    njSetTexture(e->texlist);
    saved_nj_control_3d_flag = _nj_control_3d_flag_;
    nj_control_3d_clear_0x400();
    enemy_draw_select_render_state();
    gee_set_glow_material(e);
    njPushMatrixEx();
    njTranslateEx(&e->pos);
    njTranslate(0, 0.0f, e->hover_height, 0.0f);
    njRotateY(0, e->angle_y);
    long fading = (e->phase == 1 || e->phase == 12);
    if (fading)
        ((Fn154b)GEE_FADE(e, 6))(&e->fade);              // begin_draw
    if (vis == 1)
        entity_draw_simple_motion(e);
    else
        entity_draw_easy_motion(e);
    if (fading)
        ((Fn154b)GEE_FADE(e, 7))(&e->fade);              // end_draw
    njPopMatrixEx();
    FUN_8c39ec04();
    _nj_control_3d_flag_ = saved_nj_control_3d_flag;
    TObjEneDD_restore_area_light(e);
}

static void gee_update_edit_mode(Gee *e) {
    if (enemy_is_editor_selected(e))
        gee_select_variant(e);
}

static void gee_render_edit_mode(Gee *e) {
    if (enemy_is_editor_selected(e)) {
        if (e->in_group == 0) {
            unsigned long f = e->type_flags;
            njPrintC(print_location_offset(0, 2), (f & 0x100) ? "TYPE:IN FIGHTER"
                                                  : (f & 0x200) ? "TYPE:OUT FIGHTER" : "TYPE:UNKOWN");
            njPrintC(print_location_offset(0, 3), (f & 0x2000000) ? "TYPE:LOW APPEAR"
                                                  : (f & 0x4000000) ? "TYPE:HIGH APPEAR" : "TYPE:UNKOWN");
        }
        njPrintC(print_location_offset(0, 4), "APPEAR SPEED(+1.f Min:0.01f)");
        njPrintC(print_location_offset(0, 5), "NEEDLE SPEED(+6.f Min:1.f)");
    }
    if (((GeeView2)VT154B(e, 11))(e, 400.0f, 15.0f)) {
        TObjEneDD_draw_ground_shadow(e, 0);
        enemy_draw_select_render_state();
        njSetTexture(e->texlist);
        njPushMatrixEx();
        njTranslateEx(&e->pos);
        njRotateY(0, e->angle_y);
        nj_control_3d_clear_0x400();
        njCnkSimpleDrawObject(e->model);
        njPopMatrixEx();
        FUN_8c39ec04();
    }
}

// ---- aiguille --------------------------------------------------------------------------------------
static void gee_spawn_needle(Gee *e) {
    // point de tir : nœud 7 du modèle à l'image courante du coup, posé sur pos, relevé de raised_height
    Vec3f zero, spawn;
    njPushMatrix(_nj_unit_matrix_);
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    entity_capture_node_matrices_shared(e, (float)e->timer);
    njPopMatrixEx();
    zero.x = 0.0f;
    zero.y = 0.0f;
    zero.z = 0.0f;
    njPushMatrix(node_matrix_buffer + GEE_NEEDLE_NODE * 0x40);
    njCalcPoint(0, &zero, &spawn);
    njPopMatrixEx();
    spawn.y += e->raised_height;
    GeeNeedle *n = (GeeNeedle *)THeap_heap_alloc(obj_heap, sizeof(GeeNeedle));
    if (n == 0)
        return;
    TObjColli_ctor(n, tl_04);
    n->vt = gee_needle_vt;
    n->name = gee_needle_class_name;
    n->size = sizeof(GeeNeedle);
    n->entity_flags = 0;
    n->room = e->room;
    n->owner_id = e->entity_id;
    n->tip = spawn;
    n->prev_tip = spawn;
    n->pos = spawn;
    Vec3f d = e->aim;
    njSubVector(&d, &spawn);
    n->rot_x = (long)(atan2f(fabsf(d.y), fabsf(d.z)) * 65536.0f / 6.283184f);
    n->rot_y = (long)(atan2f(d.x, d.z) * 65536.0f / 6.283184f);
    n->angle_y = n->rot_y;
    float len = njScalor(&d);
    if (len != 0.0f) {
        d.x /= len;
        d.y /= len;
        d.z /= len;
    }
    n->dir = d;
    n->speed = e->needle_speed;
    n->range = 1000.0f;
    n->travelled = 0.0f;
    n->power = e->move->needle_power;
    n->life = 150;
    n->active = 1;
    entity_alloc_collision_spheres(n, &gee_needle_box, 1);
}

static void *gee_needle_dtor(GeeNeedle *n, short del) {
    if (n) {
        n->vt = gee_needle_vt;
        entity_free_collision_spheres(n);
        TObjColli_dtor(n, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, n);
    }
    return n;
}

static void gee_needle_run_task(GeeNeedle *n) {
    GeeObj *owner = get_entity_by_id(n->owner_id);
    if (owner == 0) {
        n->flags |= 1;
        return;
    }
    if (!n->active) {                                     // fichée dans le décor : reste 150 images
        n->life--;
        if (n->life < 1)
            n->flags |= 1;
        return;
    }
    n->prev_tip = n->tip;
    n->tip.x += n->dir.x * n->speed;
    n->tip.y += n->dir.y * n->speed;
    n->tip.z += n->dir.z * n->speed;
    GeeCsnHit *h = csnVector(&n->prev_tip, &n->tip, 0x100);
    if (h) {
        n->tip = *h->point;
        gee_play(GEE_SE_WALL, &n->tip);
        n->active = 0;
    }
    if (n->travelled <= n->range)
        n->travelled += n->speed;
    else {
        n->flags |= 1;
        return;
    }
    // boîte au milieu du dernier pas, orientée sur le cap (collisions DC en plan)
    n->pos.x = (n->prev_tip.x + n->tip.x) * 0.5f;
    n->pos.y = (n->prev_tip.y + n->tip.y) * 0.5f;
    n->pos.z = (n->prev_tip.z + n->tip.z) * 0.5f;
    collision_hit_list_clear();
    for (long i = 0; i < 4; i++) {
        GeeObj *p = get_player_by_id(i);
        if (p == 0)
            continue;
        GeeSphere *s = entity_spheres_collide(n, p, 10000.0f);
        if (s && entity_is_alive(p)) {
            GeeHit hit;
            hit.kind = 0;
            hit.power = n->power;
            ((GeeRecv)VT154B(p, 25))(p, owner, hit, s);
            n->flags |= 1;
            return;
        }
    }
}

static void gee_needle_render(GeeNeedle *n) {
    if (gee_model == 0) {
        n->flags |= 1;
        return;
    }
    njSetTexture(gee_model->entry[1].texlist);
    saved_nj_control_3d_flag = _nj_control_3d_flag_;
    njPushMatrixEx();
    njTranslateEx(&n->tip);
    njRotateY(0, n->rot_y);
    njRotateX(0, n->rot_x);
    nj_control_3d_clear_0x400();
    njCnkSimpleDrawObject(gee_model->entry[1].object);
    njPopMatrixEx();
    FUN_8c39ec04();
    _nj_control_3d_flag_ = saved_nj_control_3d_flag;
}

}
