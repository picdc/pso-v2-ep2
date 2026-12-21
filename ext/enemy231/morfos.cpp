// Phase 231 (scratch/p231/doc.md) : Morfos (type GC 0xDE) de PSO Ep1&2 GameCube sur le DC.
//
// Réécriture DC de TObjEneMorfos (GC 803317E4..80334430, vtable 804EF0A8), de son bras TObjEneMorfosArm (80334624..
// 80334838, vtable 804EF298) et de son tir (80336944..80336D54, vtable 804F0008), d'après le comportement lu dans
// PsoV3.dol. Aucun code GC recopié : les phases sont écrites avec les fonctions DC de TObjEneDD_ST, sur la forme du
// Recobox (ext/enemy184b) et du Gibbon (ext/enemy154a), qui ont le même parent.
//
// Objets : Morfos 0x4A0 (TObjEneDD_ST + champs propres, include/enemy231.h), bras 0x13C (TObjMotion), tir 0x44
// (TObject). Vtables : copies de celles de TObjEneDD_ST (8C26DB1C), TObjMotion (8C26C7B8) et TObject (8C26CAA4),
// faites au chargement.
// Phases : 0 départ, 1 apparition, 2 caché, 3 charge (les textures défilent de plus en plus vite), 4 marche et visée,
//   5 coup de bras, 6 tirs, 7 disparition, 8 tour sur place (jamais demandée, comme sur GC), 9 toupie, 10 recul,
//   11 mort.
// Le côté « angle_y » porte le mur : les coups de face ne font pas reculer ; mur dressé, ils sont arrêtés. Le tir
// part du dos : le Morfos se retourne pour tirer.
// Placement : param1 + 0.28 = pas de marche (au moins 0.1) ; param2 + 20 = longueur d'un pas (au moins 5) ;
//   param3 + 0.1 = chance de dresser le mur, param4 + 0.1 = chance de toupie (sous la moitié des PV) ;
//   param6 >= 1 : ne marche pas. param5 et param7 : sans effet, comme sur GC.
// Enfants : aucun identifiant réservé. Le bras est un enfant de tâche (TObject) du Morfos ; le tir vit seul (tl_06).
// @flags -O4
// @bml231 gsl_seabed02.gsl bm_ene_morfos.bml zone231_morf.bml
// @se231 0x4003A823 0x4003A725 0x4003A528 0x4003AD24 0x4003A626 0x4003A830
// @ptcl231 212 213 214 21A
#include "include/enemy231.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04;                                       // 8C45C994
extern void *tl_06;                                       // 8C45C99C
extern long num_players;                                  // 8C478374
extern MorfObj *entity_list[];                            // 8C477D40
extern unsigned long *particle_entries;                   // 8C47FC00 (0x98 octets par entrée)
extern unsigned long difficulty;                          // 8C480EC0
extern unsigned long frame_counter;                       // 8C428D44
extern unsigned long _nj_control_3d_flag_;                // 8C58C910
extern void *TObjEneDD_ST_vtable[];                       // 8C26DB1C (2 + 110 mots)
extern void *TObjMotion_vtable[];                         // 8C26C7B8 (2 + 15 mots)
extern void *TObject_vtable[];                            // 8C26CAA4 (2 + 5 mots)
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C994 tl_04
// @sym 8C45C99C tl_06
// @sym 8C478374 num_players
// @sym 8C477D40 entity_list
// @sym 8C47FC00 particle_entries
// @sym 8C480EC0 difficulty
// @sym 8C428D44 frame_counter
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C26DB1C TObjEneDD_ST_vtable
// @sym 8C26C7B8 TObjMotion_vtable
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
void *TObjMotion_ctor(void *o, void *parent);                         // 8C01C488
// @sym 8C01C488 TObjMotion_ctor
void *TObjMotion_dtor(void *o, short del);                            // 8C01C500
// @sym 8C01C500 TObjMotion_dtor
void *TObjEneDD_ST_ctor(void *o, void *parent);                       // 8C05C01C
// @sym 8C05C01C TObjEneDD_ST_ctor
void *TObjEneDD_ST_dtor(void *o, short del);                          // 8C05C0E0
// @sym 8C05C0E0 TObjEneDD_ST_dtor
void *TMaterialFadeColorAlpha_ctor(MorfFade *f);                      // 8C0FC344
// @sym 8C0FC344 TMaterialFadeColorAlpha_ctor
void *TMaterialFadeColorAlpha_dtor(MorfFade *f, short del);           // 8C0FC36C
// @sym 8C0FC36C TMaterialFadeColorAlpha_dtor
void *TMaterialFadeAdditive_ctor(MorfFade *f);                        // 8C114B30
// @sym 8C114B30 TMaterialFadeAdditive_ctor
void *TMaterialFadeAdditive_dtor(MorfFade *f, short del);             // 8C114B58
// @sym 8C114B58 TMaterialFadeAdditive_dtor
void *TMaterialFadeAlpha_ctor(MorfFade *f);                           // 8C1783F4
// @sym 8C1783F4 TMaterialFadeAlpha_ctor
void *TMaterialFadeAlpha_dtor(MorfFade *f, short del);                // 8C178424
// @sym 8C178424 TMaterialFadeAlpha_dtor
void camera_fade_init(MorfFade *f);                                   // 8C178484
// @sym 8C178484 camera_fade_init
void camera_fade_update(MorfFade *f);                                 // 8C178490
// @sym 8C178490 camera_fade_update
long camera_fade_check(MorfFade *f, Vec3f *p);                        // 8C1784E0
// @sym 8C1784E0 camera_fade_check
void enemy_fade_start_appear(MorfFade *f);                            // 8C114B94
// @sym 8C114B94 enemy_fade_start_appear
void enemy_fade_start_in(MorfFade *f);                                // 8C0FC3A8
// @sym 8C0FC3A8 enemy_fade_start_in
void enemy_fade_start_out(MorfFade *f);                               // 8C0FC3E8
// @sym 8C0FC3E8 enemy_fade_start_out
void enemy_play_appear_effect(Vec3f *p);                              // 8C1089AC
// @sym 8C1089AC enemy_play_appear_effect
void enemy_death_effect_e8_ec(Vec3f *p);                              // 8C1087C0
// @sym 8C1087C0 enemy_death_effect_e8_ec
void TDeadSpot_Dark_create_8C108664(Vec3f *p, long a);                // 8C108664
// @sym 8C108664 TDeadSpot_Dark_create_8C108664
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);// 8C03D954
// @sym 8C03D954 TBinModel_load_bml
void TBinModel_release(void *m, long a);                              // 8C03DF84
// @sym 8C03DF84 TBinModel_release
void *battle_param_get_stats(long k);                                 // 8C179860
// @sym 8C179860 battle_param_get_stats
void *battle_param_get_attack_data(long k);                           // 8C179874
// @sym 8C179874 battle_param_get_attack_data
void *battle_param_get_resist_data(long k);                           // 8C179888
// @sym 8C179888 battle_param_get_resist_data
void *battle_param_get_movement_data(long k);                         // 8C17989C
// @sym 8C17989C battle_param_get_movement_data
void *TParticleCtrl_ctor4(void *c, Vec3f *p, const long *ang, const void *entry, long mode, long delay, long limit, long own, unsigned short flags);// 8C0A74D4
// @sym 8C0A74D4 TParticleCtrl_ctor4
void *TParticleCtrl_create(Vec3f *p, long id);                        // 8C0A7A00
// @sym 8C0A7A00 TParticleCtrl_create
void TParticleCtrl_set_position(void *c, Vec3f *p);                   // 8C0A796C
// @sym 8C0A796C TParticleCtrl_set_position
void TObjEnemy_call_init_from_enemy_entry(void *e, void *rec);        // 8C05A388
// @sym 8C05A388 TObjEnemy_call_init_from_enemy_entry
void TObjEnemy_init_position(void *e);                                // 8C059FD0
// @sym 8C059FD0 TObjEnemy_init_position
void TObjEnemy_setup_collision_spheres(void *e, MorfSphere *s, long n);// 8C05B2BC
// @sym 8C05B2BC TObjEnemy_setup_collision_spheres
void TObjEnemy_init_battle_params(void *e, void *s, void *a, void *r);// 8C05BCAC
// @sym 8C05BCAC TObjEnemy_init_battle_params
void TObjEnemy_set_drop_rt_index(void *e, long i);                    // 8C05BC88
// @sym 8C05BC88 TObjEnemy_set_drop_rt_index
void TObjEnemy_set_phase(void *e, long phase);                        // 8C05A200
// @sym 8C05A200 TObjEnemy_set_phase
void TObjEnemy_clear_damage_state(void *e);                           // 8C05A480
// @sym 8C05A480 TObjEnemy_clear_damage_state
void TObjAction_take_physical_damage(void *e, void *src, float k);    // 8C0477B8
// @sym 8C0477B8 TObjAction_take_physical_damage
void entity_set_attribute_dark(void *e);                              // 8C05B9FC
// @sym 8C05B9FC entity_set_attribute_dark
void entity_free_collision_spheres(void *e);                          // 8C052480
// @sym 8C052480 entity_free_collision_spheres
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
void TObjEneDD_draw_ground_shadow(void *e, Vec3f *size);              // 8C05BDF8
// @sym 8C05BDF8 TObjEneDD_draw_ground_shadow
void TObjEneDD_set_simple_light(void *e);                             // 8C05BD38
// @sym 8C05BD38 TObjEneDD_set_simple_light
void TObjEneDD_restore_area_light(void *e);                           // 8C05BD44
// @sym 8C05BD44 TObjEneDD_restore_area_light
long entity_is_alive(void *e);                                        // 8C05B638
// @sym 8C05B638 entity_is_alive
long entity_is_active_target(void *e);                                // 8C05B5B4
// @sym 8C05B5B4 entity_is_active_target
long entity_is_action_object(void *e);                                // 8C0B65F0
// @sym 8C0B65F0 entity_is_action_object
short get_entity_room_id(void *e);                                    // 8C01D728
// @sym 8C01D728 get_entity_room_id
MorfObj *get_entity_by_id(unsigned short id);                         // 8C0540E0
// @sym 8C0540E0 get_entity_by_id
MorfObj *get_player_by_id(unsigned short id);                         // 8C021EF8
// @sym 8C021EF8 get_player_by_id
void enemy_set_ai_state(void *e, long s);                             // 8C05A254
// @sym 8C05A254 enemy_set_ai_state
void enemy_enable_obstacle_probe(void *e);                            // 8C05B2A4
// @sym 8C05B2A4 enemy_enable_obstacle_probe
void enemy_disable_obstacle_probe(void *e);                           // 8C05B2B0
// @sym 8C05B2B0 enemy_disable_obstacle_probe
long enemy_move_probe_to_wall_snap_floor(void *e, float x, float z, float speed);// 8C05AFCC
// @sym 8C05AFCC enemy_move_probe_to_wall_snap_floor
void enemy_on_defeated(void *e);                                      // 8C05A4F0
// @sym 8C05A4F0 enemy_on_defeated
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
MorfFloor *csnVectorUnder(Vec3f *p, void *cells, long mask);          // 8C011308
// @sym 8C011308 csnVectorUnder
void *csnLookAt(Vec3f *a, Vec3f *b);                                  // 8C0113BC
// @sym 8C0113BC csnLookAt
long is_edit_mode(void);                                              // 8C03D67C
// @sym 8C03D67C is_edit_mode
long is_online_game(void);                                            // 8C05BE44
// @sym 8C05BE44 is_online_game
long is_ultimate_difficulty(void);                                    // 8C05BF54
// @sym 8C05BF54 is_ultimate_difficulty
long snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);         // 8C05FF54
// @sym 8C05FF54 snd_play_se_at_pos
void snd_pitch_last_se_ultimate(short d);                             // 8C060ACC
// @sym 8C060ACC snd_pitch_last_se_ultimate
float entity_rand_float(void *e);                                     // 8C04ADF8
// @sym 8C04ADF8 entity_rand_float
float atan2f(float y, float x);                                       // 8C130718
// @sym 8C130718 atan2f
float fabsf(float x);                                                 // 8C12CAF8
// @sym 8C12CAF8 fabsf
float floorf(float x);                                                // 8C12B954
// @sym 8C12B954 floorf
long angle_diff_s16(long a, long b);                                  // 8C0C5648
// @sym 8C0C5648 angle_diff_s16
long angle_diff_abs(long a, long b);                                  // 8C0C5658
// @sym 8C0C5658 angle_diff_abs
float vec3_dist_sq_xz(Vec3f *a, Vec3f *b);                            // 8C0C57C4
// @sym 8C0C57C4 vec3_dist_sq_xz
float vec3_normalize_xz(Vec3f *v);                                    // 8C0420DC
// @sym 8C0420DC vec3_normalize_xz
float njSin(long a);                                                  // 8C38BA4C
// @sym 8C38BA4C njSin
float njCos(long a);                                                  // 8C399094
// @sym 8C399094 njCos
void set_object_node_callback(void (*cb)(void *));                    // 8C0C4AB8
// @sym 8C0C4AB8 set_object_node_callback
void camera_view_calc_point(Vec3f *p, Vec3f *out);                    // 8C0A303C
// @sym 8C0A303C camera_view_calc_point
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
void njCnkSimpleDrawModel(NjModel *m);                                // 8C3B7642
// @sym 8C3B7642 njCnkSimpleDrawModel

// ---- données propres ---------------------------------------------------------------------------
static const char morf_class_name[] = "TObjEneMorfos";
static const char arm_class_name[] = "TObjEneMorfosArm";
static const char shot_class_name[] = "TObjEneMorfosShot";      // le GC n'en a pas (classe sans nom)
// ordre du BML GC (desc 804EF00C : 3 modèles, 6 motions)
static const char *const morf_model_names[3] = { "kabe_arm.nj", "kabe_body.nj", "kabe_wall.nj" };
static const char *const morf_motion_names[6] = {
    "attack_kabe_arm.njm", "attack_kabe_body.njm", "beam_kabe_body.njm", "damage_kabe_body.njm",
    "dead_kabe_body.njm", "wait_kabe_body.njm" };
static const BmlDesc231 morf_bml = { "zone231_morf.bml", morf_model_names, morf_motion_names, 3, 6 };
enum { MDL_ARM = 0, MDL_BODY = 1, MDL_WALL = 2 };

// tables de motions GC 804EF058 (corps) et 804EF288 (bras) ; genre : moitiés échangées (1 boucle, 3 arrêt)
enum { M_WAIT = 0, M_ATTACK = 1, M_BEAM = 2, M_DAMAGE = 3, M_DEAD = 4 };
static MorfMotionDef morf_motions[5] = {
    { 1, 5, 0.5f, 0 }, { 3, 1, 0.7f, 0 }, { 3, 2, 0.7f, 0 }, { 3, 3, 0.7f, 0 }, { 3, 4, 0.7f, 0 },
};
static MorfMotionDef arm_motions[1] = { { 3, 0, 0.7f, 4 } };
// sphère GC 804EEFB4 (rayon 8, drapeaux 0x8003) ; DC : bits >= 0x100 décalés d'un rang
static MorfSphere morf_sphere = { { 0.0f, 0.0f, 0.0f }, 8.0f, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f };
static MorfVariant morf_variant = { 225.0f, 0.0f, 0x600, { 0, 0, 0, 0 } };   // GC 804EEF98
#define DROP_MORFOS 0x42                            // indice GC (phase 202 : tables Ep2)
// fiches de BattleParamEntry_lab.dat (GC 803344B8, table 804771D8 pour l'attaque)
#define BP_STATS 0x40
#define BP_RESIST 0x40
#define BP_MOVE 0x40
static const long morf_bp_attack[2] = { 0x40, 0x50 };

// particules GC (ligne @ptcl231) ; sans table GC : entrées DC voisines (bm6_tame, df3_beam, guard_a, guard_b)
enum { P_CHARGE = 0, P_BEAM = 1, P_GUARD = 2, P_GUARD2 = 3 };
static const short morf_dc_ptcl[EXT231_PTCL_N] = { 0xF7, 0xEE, 0x00, 0x01 };
#define P_SPIN 0x10A                                // bm7_brtame : même entrée sur GC et DC

// ---- sons : tous les numéros DC dérivent de SE_BASE ; ids GC : ligne « @se231 », dans l'ordre (jeu de sons 16)
#define SE_BASE 0x30066
#define SE_HUM (SE_BASE + 0)                        // GC 0x4003A823 : marche (images 4 et 20)
#define SE_ARM (SE_BASE + 1)                        // GC 0x4003A725 : coup de bras
#define SE_AIM (SE_BASE + 2)                        // GC 0x4003A528 : se retourne pour tirer
#define SE_SHOT (SE_BASE + 3)                       // GC 0x4003AD24 : tir
#define SE_DEATH (SE_BASE + 4)                      // GC 0x4003A626 : mort
#define SE_BURST (SE_BASE + 5)                      // GC 0x4003A830 : éclatement

#define BAMS 10430.378f
#define WATER 4                                     // attribut DC du sol « eau » (GC 0x4000)
#define FADE(f, n) ((f).vt[2 + (n)])
enum { F_FRAMES = 1, F_SHOW = 2, F_OUT = 4, F_IN = 5, F_BEGIN = 6, F_END = 7, F_VISIBLE = 8 };

static BinModel *morf_model;
static void *morf_stats, *morf_attack[2], *morf_resist;
static MorfMove *morf_move;
static float shot_speed, shot_power;                // GC 805D2F60 / 64 : posés à chaque création
static short *body_plist, *wall_plist;              // listes de polygones qui défilent (GC 805D2F50 / 54)
static unsigned long body_frame, wall_frame;        // dernière image où elles ont défilé (GC 805D2F58 / 5C)
static void *morf_vt[2 + 112];
static void *arm_vt[2 + 15];
static void *shot_vt[2 + 5];

typedef long (*MorfTest)(void *);
typedef long (*MorfView2)(void *, float, float);
typedef long (*MorfView3)(void *, float, float, float);
typedef long (*MorfCanHit)(void *, void *, float);
typedef void (*MorfHitK)(void *, void *, float);
typedef float (*MorfRecv)(void *, void *, MorfSphere *, MorfHit);
typedef void (*MorfFrames)(MorfFade *, long);

static void vcall(void *e, long n) { ((Fn231)VT231(e, n))(e); }
static long vtest(void *e, long n) { return ((MorfTest)VT231(e, n))(e); }
static long fcall(MorfFade *f, long n) { return ((long (*)(MorfFade *))FADE(*f, n))(f); }
static void play(long id, Vec3f *p) { snd_play_se_at_pos(id, p, 0, 0); }
static long to_bams(float x, float z) { return (long)(atan2f(x, z) * BAMS); }
static long dir_angle(Morfos *e) { return to_bams(e->target_dir.x, e->target_dir.z); }
static void drop_obj(void *o) { ((MorfObjBase *)o)->flags |= 1; }
static void nothing(void *e) {}
static const char *morf_get_name(void *e) { return "Morfos"; }

static void *morf_dtor(Morfos *e, short del);
static void morf_run_task(Morfos *e);
static void morf_render(Morfos *e);
static void morf_run_phase(Morfos *e, long phase, long ev);
static void morf_update_spheres(Morfos *e);
static void morf_update_edit(Morfos *e);
static void morf_on_hit(Morfos *e);
static void morf_on_death(Morfos *e);
static void morf_take_physical(Morfos *e, MorfObj *src, float k);
static void *arm_dtor(MorfArm *a, short del);
static void arm_run_task(MorfArm *a);
static void arm_render(MorfArm *a);
static void *shot_dtor(MorfShot *s, short del);
static void shot_run_task(MorfShot *s);

// ---- chargement --------------------------------------------------------------------------------
static void copy_vtable(void **to, void **from, long n) {
    for (long i = 0; i < n; i++)
        to[i] = from[i];
}

void ext231_morfos_load_assets(void) {
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    morf_model = 0;
    if (m == 0)
        return;
    m->entry = 0;
    m->motion = 0;
    TBinModel_load_bml(m, 1, &morf_bml, 0, 0, 0);
    if (m->entry == 0 || m->motion == 0 || m->entry[MDL_ARM].object == 0 || m->entry[MDL_BODY].object == 0
        || m->entry[MDL_WALL].object == 0) {
        TBinModel_release(m, 1);                  // fichier absent ou illisible : pas de Morfos
        return;
    }
    morf_model = m;
    morf_stats = battle_param_get_stats(BP_STATS);
    for (long i = 0; i < 2; i++)
        morf_attack[i] = battle_param_get_attack_data(morf_bp_attack[i]);
    morf_resist = battle_param_get_resist_data(BP_RESIST);
    morf_move = (MorfMove *)battle_param_get_movement_data(BP_MOVE);
    // défilement : texture 2 du premier fils du corps, texture 0 du mur (GC 803344B8)
    NjObject *child = m->entry[MDL_BODY].object->child;
    body_plist = child && child->model ? child->model->plist : 0;
    NjModel *wall = m->entry[MDL_WALL].object->model;
    wall_plist = wall ? wall->plist : 0;
    body_frame = wall_frame = 0;

    copy_vtable(morf_vt, TObjEneDD_ST_vtable, 2 + 110);
    copy_vtable(arm_vt, TObjMotion_vtable, 2 + 15);
    copy_vtable(shot_vt, TObject_vtable, 2 + 5);
    morf_vt[2 + 0] = (void *)morf_dtor;
    morf_vt[2 + 1] = (void *)morf_run_task;
    morf_vt[2 + 2] = (void *)morf_render;
    morf_vt[2 + 13] = (void *)morf_get_name;
    morf_vt[2 + 24] = (void *)morf_take_physical;      // GC 20
    morf_vt[2 + 37] = (void *)nothing;                 // search_target (GC 26)
    morf_vt[2 + 69] = (void *)nothing;                 // on_miss (GC 59)
    morf_vt[2 + 70] = (void *)morf_on_hit;             // GC 60
    morf_vt[2 + 71] = (void *)morf_on_death;           // GC 61
    morf_vt[2 + 93] = (void *)morf_run_phase;          // GC 85
    morf_vt[2 + 94] = (void *)morf_update_spheres;     // GC 86
    morf_vt[2 + 110] = (void *)morf_update_edit;       // GC 103
    morf_vt[2 + 111] = (void *)nothing;                // GC 104 : rendu du mode édition, non repris
    arm_vt[2 + 0] = (void *)arm_dtor;
    arm_vt[2 + 1] = (void *)arm_run_task;
    arm_vt[2 + 2] = (void *)arm_render;
    shot_vt[2 + 0] = (void *)shot_dtor;
    shot_vt[2 + 1] = (void *)shot_run_task;
}

void ext231_morfos_release_assets(void) {
    if (morf_model) {
        TBinModel_release(morf_model, 1);
        morf_model = 0;
    }
    body_plist = wall_plist = 0;
}

// ---- particules ----------------------------------------------------------------------------------
// entrée GC 0x212.. : table générée, sinon entrée DC voisine (le DC n'a que 512 entrées)
static MorfObjBase *morf_particle(Vec3f *p, const long *ang, long k, long mode, unsigned short flags) {
    static const long none[3] = { 0, 0, 0 };
    const unsigned long *t = ext231_ptcl_table;
    if (t)
        t += k * EXT231_PTCL_WORDS;
    else
        t = particle_entries + morf_dc_ptcl[k] * EXT231_PTCL_WORDS;
    void *c = THeap_heap_alloc(obj_heap, 0x68);
    if (c)
        TParticleCtrl_ctor4(c, p, ang ? ang : none, t, mode, 0, 0, 0, flags);
    return (MorfObjBase *)c;
}
static void morf_spark(Vec3f *p, long k) { morf_particle(p, 0, k, 1, 0); }

// ---- défilement des textures (GC 8023D778) ------------------------------------------------------
// Liste de polygones chunk : la texture « texid » perd ses bornes U/V, puis chaque sommet de la bande qui suit
// avance de du, dv (1/256 de texture). Une bande : index, u, v (3 mots), comme sur GC.
static void morf_scroll_uv(short *p, long du, long dv, long texid) {
    if (p == 0)
        return;
    for (long guard = 0; guard < 4096; guard++) {
        long t = p[0] & 0xFF;
        if (t == 0xFF)
            return;
        if (t == 8 && (p[1] & 0x1FFF) == texid) {
            p[0] &= ~0x3000;                      // NJD_CLAMP_U | NJD_CLAMP_V : la texture se répète
            p += 2;
            long strips = p[2] & 0x1FFF;
            p += 3;
            for (; strips > 0; strips--) {
                long n = p[0] < 0 ? -p[0] : p[0];
                p++;
                for (; n > 0; n--) {
                    p[1] = (short)(p[1] + du);
                    p[2] = (short)(p[2] + dv);
                    p += 3;
                }
            }
        } else if (t <= 5)
            p++;
        else if (t == 8)
            p += 2;
        else
            p += p[1] + 2;
    }
}

static void morf_scroll(Morfos *e) {
    if (body_frame != frame_counter) {            // une fois par image pour tous les Morfos, comme sur GC
        body_frame = frame_counter;
        morf_scroll_uv(body_plist, (short)e->scroll, 0, 2);
    }
    if (wall_frame != frame_counter) {
        wall_frame = frame_counter;
        morf_scroll_uv(wall_plist, 0, (long)((float)e->scroll * 0.5f), 0);
    }
}

// ---- création ----------------------------------------------------------------------------------
static void morf_init_params(Morfos *e) {        // GC 80333B28
    e->mobile = e->entry_param6 < 1 ? 1 : 0;
    e->step_speed = e->entry_param1 + 0.28f;
    if (e->step_speed < 0.1f)
        e->step_speed = 0.1f;
    e->step_length = e->entry_param2 + 20.0f;
    if (e->step_length < 5.0f)
        e->step_length = 5.0f;
    e->guard_chance = e->entry_param3 + 0.1f;
    e->spin_chance = e->entry_param4 + 0.1f;
}

void *ext231_morfos_create(void *rec) {
    if (morf_model == 0)
        return 0;
    Morfos *e = (Morfos *)THeap_heap_alloc(obj_heap, sizeof(Morfos));
    if (e == 0)
        return 0;
    TObjEneDD_ST_ctor(e, tl_04);
    e->vt = morf_vt;
    TMaterialFadeColorAlpha_ctor(&e->fade);
    TMaterialFadeAdditive_ctor(&e->glow);
    TMaterialFadeAlpha_ctor(&e->camera_fade);
    camera_fade_init(&e->camera_fade);
    e->charge_ptcl = 0;
    e->name = morf_class_name;
    e->size = sizeof(Morfos);
    TObjEnemy_call_init_from_enemy_entry(e, rec);
    morf_init_params(e);
    TObjEnemy_init_position(e);
    e->model = morf_model->entry[MDL_BODY].object;
    e->texlist = morf_model->entry[MDL_BODY].texlist;
    TObjEnemy_setup_collision_spheres(e, &morf_sphere, 1);
    e->motion_table = morf_motions;
    e->motion_list = morf_model->motion;
    e->motion_index = M_WAIT;
    TObjMotion_set_motion(e, e->motion_index);
    TObjEnemy_init_battle_params(e, morf_stats, morf_attack[0], morf_resist);
    shot_speed = morf_move->shot_speed;
    shot_power = morf_move->shot_power;
    entity_set_attribute_dark(e);
    e->variant_params = &morf_variant;
    TObjEnemy_set_drop_rt_index(e, DROP_MORFOS);
    e->wall_margin = 10.0f;
    TObjEneDD_ST_init_retarget_interval(e, 60);
    TObjEneDD_ST_init_los_check_interval(e, 60);
    e->mflags = 0;
    e->floor_attr = 0;
    e->floor_point = e->pos;
    e->scroll = 0;
    fcall(&e->fade, F_SHOW);
    fcall(&e->glow, F_SHOW);
    e->muzzle.x = e->muzzle.y = e->muzzle.z = 0.0f;
    e->arm_point.x = e->arm_point.y = e->arm_point.z = 0.0f;
    e->sub = e->count = e->count2 = 0;
    e->aim = e->prev_angle = 0;
    e->accum = 0.0f;
    e->f_0490 = 0;
    e->step_x = e->f_0498 = e->step_z = 0.0f;
    vcall(e, 101);                                // hors de portée de visée
    e->phase = 0;
    morf_run_phase(e, 0, 4);
    return e;
}

static void *morf_dtor(Morfos *e, short del) {
    if (e) {
        e->vt = morf_vt;
        if (e->charge_ptcl) {
            drop_obj(e->charge_ptcl);
            e->charge_ptcl = 0;
        }
        entity_free_collision_spheres(e);
        TMaterialFadeAlpha_dtor(&e->camera_fade, -1);
        TMaterialFadeAdditive_dtor(&e->glow, -1);
        TMaterialFadeColorAlpha_dtor(&e->fade, -1);
        TObjEneDD_ST_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

static void morf_update_spheres(Morfos *e) { e->spheres->local.y = e->center.y - e->pos.y; }   // GC 80333BB0
static void morf_update_edit(Morfos *e) { morf_init_params(e); }                               // GC 80331964

// ---- aides -------------------------------------------------------------------------------------
static long morf_confused(Morfos *e) { return vtest(e, 105) != 0; }

static long morf_has_target(Morfos *e) {           // GC 800B915C : cible vivante
    if (e->target_id == 0xFFFF)
        return 0;
    if (get_entity_by_id(e->target_id) == 0) {
        TObjEneDD_ST_clear_target(e);
        return 0;
    }
    return entity_is_alive(e->target_entity);
}

static long morf_seek(Morfos *e) { return TObjEneDD_ST_check_target_or_retarget(e, 400.0f); }
static void morf_aim_target(Morfos *e) {
    TObjEneDD_ST_target_point_from_target(e);
    TObjEneDD_ST_update_target_direction(e);
}

static long morf_turn_to(Morfos *e, long to, long step) {   // GC 80333C14 : 1 une fois l'angle atteint
    long d = angle_diff_s16(e->angle_y, to);
    if (d > step)
        e->angle_y += step;
    else if (d < -step)
        e->angle_y -= step;
    else {
        e->angle_y = to;
        return 1;
    }
    return 0;
}

static void morf_hum(Morfos *e) {                  // GC 80333930
    if (TObjMotion_frame_reached(e, 4.0f) || TObjMotion_frame_reached(e, 20.0f))
        play(SE_HUM, &e->pos);
}

// GC 80333994 : le joueur vivant le plus loin (moins de 400) dans un cône de 15 degrés devant, à vue
static long morf_find_front(Morfos *e) {
    float best = 0.0f;
    unsigned short id = 0xFFFF;
    float lim = njCos(0xAAA);
    float fx = njSin(e->angle_y), fz = njCos(e->angle_y);
    for (long i = 0; i < num_players; i++) {
        MorfObj *p = entity_list[i];
        if (p == 0 || !entity_is_alive(p))
            continue;
        Vec3f v;
        v.x = p->pos.x - e->center.x;
        v.y = 0.0f;
        v.z = p->pos.z - e->center.z;
        float d = vec3_normalize_xz(&v);
        if (d < 400.0f && d > best && fx * v.x + fz * v.z > lim && csnLookAt(&e->center, &p->center) == 0) {
            id = p->entity_id;
            best = d;
        }
    }
    if (id == 0xFFFF)
        return 0;
    TObjEneDD_ST_set_target_id(e, id);
    return 1;
}

static long morf_half_hp(Morfos *e) { return e->current_hp <= e->max_hp / 2; }

static long morf_try_spin(Morfos *e) {             // GC 80333C90
    if (morf_half_hp(e) && entity_rand_float(e) <= e->spin_chance) {
        TObjEnemy_set_phase(e, 9);
        return 1;
    }
    return 0;
}

static long morf_try_guard(Morfos *e) {            // GC 80333CFC
    if (!(e->mflags & MF_GUARD) && morf_half_hp(e) && entity_rand_float(e) <= e->guard_chance) {
        e->mflags |= MF_GUARD;
        return 1;
    }
    return 0;
}

// GC 80331A48 : x dans l'arc balayé de a à b (sens croissant, avec retour à 0)
static long morf_swept(long a, long b, long x) {
    a &= 0xFFFF;
    b &= 0xFFFF;
    x &= 0xFFFF;
    if (a <= b)
        return a <= x && x <= b;
    return x >= a || x <= b;
}

// angle vers l'attaquant, en écart absolu avec angle_y (GC vt20 et vt60)
static long morf_side(Morfos *e, MorfObj *src) {
    if (src == 0)
        return 0;
    return angle_diff_abs(e->angle_y, to_bams(src->center.x - e->center.x, src->center.z - e->center.z));
}

// ---- tir (GC 80336C68, 80336A88, 80336944) -------------------------------------------------------
static void morf_shoot(Morfos *e, long angle) {
    play(SE_SHOT, &e->pos);
    MorfShot *s = (MorfShot *)THeap_heap_alloc(obj_heap, sizeof(MorfShot));
    if (s == 0)
        return;
    TObject_ctor(s, tl_06);                       // seul : survit au Morfos, comme sur GC
    s->vt = shot_vt;
    s->name = shot_class_name;
    s->size = sizeof(MorfShot);
    s->owner_id = e->entity_id;
    s->pos = e->muzzle;
    s->traveled = 0.0f;
    angle &= 0xFFFF;
    s->vel.x = shot_speed * njSin(angle);
    s->vel.y = 0.0f;
    s->vel.z = shot_speed * njCos(angle);
    long rot[3];
    rot[0] = 0;
    rot[1] = angle - 0x4000;
    rot[2] = 0x4000;
    s->trail = morf_particle(&s->pos, rot, P_BEAM, 0, 2);
}

static void *shot_dtor(MorfShot *s, short del) {
    if (s) {
        s->vt = shot_vt;
        if (s->trail) {
            drop_obj(s->trail);
            s->trail = 0;
        }
        TObject_dtor(s, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, s);
    }
    return s;
}

static void shot_run_task(MorfShot *s) {
    Vec3f from = s->pos;
    s->pos.x += s->vel.x;
    s->pos.y += s->vel.y;
    s->pos.z += s->vel.z;
    if (s->trail)
        TParticleCtrl_set_position(s->trail, &s->pos);
    s->traveled += shot_speed;
    if (s->traveled >= 500.0f || csnVector(&from, &s->pos, -1)) {
        s->flags |= 1;
        return;
    }
    MorfObj *owner = get_entity_by_id(s->owner_id);
    if (owner == 0)
        return;
    float r = shot_speed * 1.5f;
    for (long i = 0; i < num_players; i++) {
        MorfObj *t = entity_list[i];
        if (t == 0 || !entity_is_action_object(t) || fabsf(s->pos.y - t->center.y) >= 20.0f)
            continue;
        if (t == owner || (t->entity_flags & 0x4000A00))
            continue;
        if (vec3_dist_sq_xz(&from, &t->center) <= r * r) {
            MorfHit h;                            // le rayon traverse : il touche à chaque image, comme sur GC
            h.kind = 0;
            h.power = shot_power;
            ((MorfRecv)VT231(t, 25))(t, owner, 0, h);
        }
    }
}

// ---- bras (GC 80334760, 80334694, 80334624) -------------------------------------------------------
static void morf_spawn_arm(Morfos *e) {
    MorfArm *a = (MorfArm *)THeap_heap_alloc(obj_heap, sizeof(MorfArm));
    if (a == 0)
        return;
    TObjMotion_ctor(a, e);                        // enfant du Morfos : détruit avec lui
    a->vt = arm_vt;
    a->name = arm_class_name;
    a->size = sizeof(MorfArm);
    a->owner = e;
    a->owner_id = e->entity_id;
    a->pos = e->arm_point;
    a->angle_y = e->angle_y;
    a->model = morf_model->entry[MDL_ARM].object;
    a->texlist = morf_model->entry[MDL_ARM].texlist;
    a->motion_table = arm_motions;
    a->motion_list = morf_model->motion;
    a->motion_index = 0;
    TObjMotion_set_motion(a, 0);
}

static void *arm_dtor(MorfArm *a, short del) {
    if (a) {
        a->vt = arm_vt;
        TObjMotion_dtor(a, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, a);
    }
    return a;
}

static void arm_run_task(MorfArm *a) {
    TObjMotion_advance_motion(a);
    if (a->owner == 0) {
        a->flags |= 1;
        return;
    }
    a->pos = a->owner->arm_point;
    a->angle_y = a->owner->angle_y;
    if (a->motion_ctrl & 0x10)
        a->flags |= 1;
}

static void arm_render(MorfArm *a) {
    if (morf_model == 0) {
        a->flags |= 1;
        return;
    }
    njPushMatrixEx();
    njTranslateEx(&a->pos);
    njRotateY(0, a->angle_y);
    njSetTexture(a->texlist);
    enemy_draw_select_render_state();
    entity_draw_simple_motion(a);
    FUN_8c39ec04();
    njPopMatrixEx();
}

// ---- slots de combat -------------------------------------------------------------------------------
static void morf_on_hit(Morfos *e) {               // GC 80333D78
    if (e->phase == 10)
        return;
    if (morf_side(e, get_player_by_id(e->killer_id)) < 0x4000) {   // de face : pas de recul
        TObjEnemy_clear_damage_state(e);
        if (!morf_try_guard(e))
            morf_try_spin(e);
    } else if (!(e->mflags & MF_SPIN))
        TObjEnemy_set_phase(e, 10);
    else
        TObjEnemy_clear_damage_state(e);
}

static void morf_on_death(Morfos *e) {             // GC 80333F70
    if (e->phase != 11)
        TObjEnemy_set_phase(e, 11);
}

static void morf_take_physical(Morfos *e, MorfObj *src, float k) {   // GC 80333E58
    long side = morf_side(e, src);
    if (!(e->mflags & MF_GUARD))
        TObjAction_take_physical_damage(e, src, k);
    else if (side < 0x4000) {                     // mur de face : coup arrêté
        morf_spark(&e->muzzle, P_GUARD);
        morf_spark(&e->muzzle, P_GUARD2);
    } else {                                      // dans le dos : le mur tombe
        e->mflags = (e->mflags & ~MF_GUARD) | MF_BROKEN;
        TObjAction_take_physical_damage(e, src, k);
    }
}

// ---- tâche (slot 1, GC 80333FA4) ------------------------------------------------------------------
static void morf_run_task(Morfos *e) {
    if (is_edit_mode()) {
        vcall(e, 110);
        return;
    }
    if (vtest(e, 89) != 4) {                      // pas immobilisé
        vcall(e, 91);
        morf_scroll(e);
    }
    e->center = e->pos;                           // GC 80333BC8
    e->center.y += 20.0f;
    e->effect_pos = e->center;
    LockOn_offer_object_as_target_wrap(e);
    vcall(e, 106);                                // repère radar
    if (frame_counter % 5 == 0) {                 // GC 803319A0 : sol d'eau sous le Morfos (pas d'ombre)
        Vec3f p = e->pos;
        p.y += 15.0f;
        MorfFloor *f = csnVectorUnder(&p, e->floor_cells, WATER);
        if (f == 0)
            e->floor_point = e->pos;
        else {
            e->floor_attr = f->out->mask;
            e->floor_point = f->out->point;
        }
    }
}

// ---- rendu (slot 2, GC 80331C5C, 80331DF0, 80331AD8) ---------------------------------------------
static Morfos *drawn;
static long drawn_node;

static void morf_node_cb(void *node) {              // GC 80331F88 : nœuds 6 (bouche) et 10 (bras)
    static Vec3f zero;
    if (drawn_node == 6)
        camera_view_calc_point(&zero, &drawn->muzzle);
    else if (drawn_node == 10)
        camera_view_calc_point(&zero, &drawn->arm_point);
    drawn_node++;
}

static void morf_draw_body(Morfos *e, long vis) {
    camera_fade_update(&e->camera_fade);
    long cam = camera_fade_check(&e->camera_fade, &e->center);
    njSetTexture(e->texlist);
    njPushMatrixEx();
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    drawn = e;
    drawn_node = 0;
    set_object_node_callback(morf_node_cb);
    nj_control_3d_clear_0x400();
    enemy_draw_select_render_state();
    if (!(e->mflags & MF_FADE)) {
        if (cam)
            fcall(&e->camera_fade, F_BEGIN);
        if (vis == 1)
            entity_draw_simple_motion(e);
        else
            entity_draw_easy_motion(e);
        if (cam)
            fcall(&e->camera_fade, F_END);
    } else if (fcall(&e->fade, F_VISIBLE)) {
        fcall(&e->fade, F_BEGIN);
        entity_draw_simple_motion(e);
        fcall(&e->fade, F_END);
    }
    set_object_node_callback(0);
    FUN_8c39ec04();
    njPopMatrixEx();
}

static void morf_draw_wall(Morfos *e) {
    BmlEntry *w = &morf_model->entry[MDL_WALL];
    unsigned long saved = _nj_control_3d_flag_;
    nj_control_3d_clear_0x400();
    _nj_control_3d_flag_ &= ~0x810;
    njSetTexture(w->texlist);
    njPushMatrixEx();
    njTranslateEx(&e->muzzle);
    njRotateY(0, e->angle_y);
    if (!(e->mflags & MF_FADE))
        njCnkSimpleDrawModel(w->object->model);
    else if (fcall(&e->glow, F_VISIBLE)) {
        fcall(&e->glow, F_BEGIN);
        njCnkSimpleDrawModel(w->object->model);
        fcall(&e->glow, F_END);
    }
    njPopMatrixEx();
    _nj_control_3d_flag_ = saved;
}

static void morf_render(Morfos *e) {
    if (is_edit_mode()) {
        vcall(e, 111);
        return;
    }
    if (e->mflags & MF_HIDDEN)
        return;
    long vis;
    if (is_online_game())
        vis = ((MorfView3)VT231(e, 12))(e, 155.0f, 310.0f, 15.0f);
    else
        vis = ((MorfView2)VT231(e, 11))(e, 400.0f, 15.0f) ? 1 : 0;
    if (!vis)
        return;
    TObjEneDD_set_simple_light(e);
    morf_draw_body(e, vis);
    if (e->mflags & MF_GUARD)
        morf_draw_wall(e);
    TObjEneDD_restore_area_light(e);
    if (e->phase != 11 && !(e->floor_attr & WATER)) {
        Vec3f s;
        s.x = 2.0f;
        s.y = 1.0f;
        s.z = 2.0f;
        TObjEneDD_draw_ground_shadow(e, &s);
    }
}

// ---- phases (slot 93, GC 80333834) --------------------------------------------------------------
static void morf_enter(Morfos *e, long motion, long targetable, long ai) {
    e->motion_index = (short)motion;
    vcall(e, targetable ? 102 : 101);
    e->mflags &= ~(MF_HIDDEN | MF_FADE | MF_SPIN);
    enemy_set_ai_state(e, ai);
}
static void morf_end_frame(Morfos *e) {
    vcall(e, 108);                                // sol
    vcall(e, 95);                                 // collisions
}

static void ph_start(Morfos *e, long ev) {          // 0 (GC 803337F4)
    if (ev == 3)
        TObjEnemy_set_phase(e, 1);
}

static void ph_appear(Morfos *e, long ev) {         // 1 (GC 803336C4)
    if (ev == 4) {
        morf_enter(e, M_WAIT, 0, 3);
        e->mflags |= MF_FADE;
        enemy_fade_start_in(&e->fade);
        enemy_fade_start_appear(&e->glow);
        enemy_play_appear_effect(&e->pos);
    } else if (ev == 5)
        e->mflags &= ~MF_FADE;
    else if (ev == 3) {
        long a = fcall(&e->glow, F_IN);
        long b = fcall(&e->fade, F_IN);
        if (a && b)
            TObjEnemy_set_phase(e, 3);
    } else if (ev == 0) {
        TObjMotion_advance_motion(e);
        vcall(e, 108);
        vcall(e, 94);
    }
}

static void ph_hidden(Morfos *e, long ev) {         // 2 (GC 8033343C)
    if (ev == 4) {
        morf_enter(e, M_WAIT, 0, 2);
        e->mflags |= MF_HIDDEN;
        e->pos = e->spawn_pos;
        e->prev_pos = e->pos;
        e->center = e->pos;
        fcall(&e->fade, F_SHOW);
        fcall(&e->glow, F_SHOW);
    } else if (ev == 3 && morf_seek(e))
        TObjEnemy_set_phase(e, 1);
}

static void ph_charge(Morfos *e, long ev) {         // 3 (GC 80333530)
    if (ev == 4) {
        morf_enter(e, M_WAIT, 0, 4);
        e->scroll = 0;
        e->sub = 0;
        e->accum = 0.0f;
    } else if (ev == 5) {
        e->scroll = 12;
        vcall(e, 102);
    } else if (ev == 3) {
        if (e->sub == 2 && !morf_confused(e))
            TObjEnemy_set_phase(e, 4);
    } else if (ev == 0) {
        if (e->sub == 1) {
            e->accum += 0.5f;
            e->scroll = (long)floorf(e->accum);
            if (e->scroll > 11) {
                e->scroll = 12;
                e->sub = 2;
            }
            snd_pitch_last_se_ultimate(-256);
        } else if (e->sub == 0 && morf_seek(e)) {
            e->sub = 1;
            morf_aim_target(e);
        }
        morf_end_frame(e);
    }
}

static void ph_walk(Morfos *e, long ev) {           // 4 (GC 80332EDC)
    if (ev == 4) {
        morf_enter(e, M_WAIT, 1, 4);
        e->sub = e->aim = e->count = 0;
        e->accum = 0.0f;
        e->step_x = e->f_0498 = e->step_z = 0.0f;
        return;
    }
    if (ev == 3) {
        if (morf_confused(e))
            return;
        if (e->target_entity == 0)
            TObjEnemy_set_phase(e, 7);
        else if (e->target_distance > 30.0f) {
            if (e->count == 3)
                TObjEnemy_set_phase(e, 6);
        } else
            TObjEnemy_set_phase(e, entity_rand_float(e) < 0.3f ? 6 : 5);
        return;
    }
    if (ev != 0)
        return;
    TObjMotion_advance_motion(e);
    morf_hum(e);
    if (morf_seek(e))
        morf_aim_target(e);
    if (e->count == 0) {                          // vers la cible, sinon tout droit
        e->aim = morf_has_target(e) ? dir_angle(e) & 0xFFFF : e->angle_y;
        e->count = 1;
    }
    if (e->count == 1) {
        if (morf_turn_to(e, e->aim, morf_move->turn_slow)) {
            e->count = 2;
            e->step_x = njSin(e->angle_y);
            e->step_z = njCos(e->angle_y);
        }
        vcall(e, 108);
    } else if (e->count == 2) {
        if (!is_ultimate_difficulty()) {          // pas à pas ; au deuxième pas, une cible devant : tir
            e->accum += e->step_speed;
            if (e->accum >= e->step_length) {
                e->accum = 0.0f;
                e->sub++;
                if (e->sub < 2 || !morf_find_front(e))
                    e->count = 0;
                else {
                    e->sub = 0;
                    morf_aim_target(e);
                    e->count = 3;
                }
            }
            if (e->mobile == 1)
                enemy_move_probe_to_wall_snap_floor(e, e->step_x, e->step_z, e->step_speed);
        } else {                                  // Ultimate : ne marche pas, suit la cible des yeux
            if (!morf_find_front(e))
                e->aim = morf_has_target(e) ? dir_angle(e) & 0xFFFF : e->angle_y;
            else {
                morf_aim_target(e);
                e->count = 3;
            }
            morf_turn_to(e, e->aim, morf_move->turn_slow);
        }
    }
    vcall(e, 95);
}

static void ph_arm(Morfos *e, long ev) {            // 5 (GC 803323E0)
    if (ev == 4) {
        morf_enter(e, M_WAIT, 1, 5);
        e->sub = e->count = 0;
    } else if (ev == 3) {
        if (e->sub == 3)
            TObjEnemy_set_phase(e, 4);
        else if (e->sub == 0 && !morf_confused(e) && e->target_entity == 0)
            TObjEnemy_set_phase(e, 7);
    } else if (ev == 0) {
        TObjMotion_advance_motion(e);
        if (e->sub == 0) {
            if (TObjEneDD_ST_check_target_visible(e)) {
                morf_aim_target(e);
                if (morf_turn_to(e, dir_angle(e), morf_move->turn_fast)) {
                    e->sub = 1;
                    e->motion_index = M_ATTACK;
                    play(SE_ARM, &e->pos);
                    morf_spawn_arm(e);
                } else if (e->target_distance >= 30.0f)
                    e->sub = 3;
                morf_hum(e);
            }
        } else if (e->sub == 1) {
            MorfObj *t = e->target_entity;
            if (TObjMotion_frame_reached(e, 8.0f) && entity_is_active_target(e) && t
                && ((MorfCanHit)VT231(t, 22))(t, e, 1.0f)) {
                ((MorfHitK)VT231(t, 24))(t, e, 1.0f);
                ((MorfHitK)VT231(t, 27))(t, e, 5.0f);
            }
            if (e->motion_ctrl & 0x10) {
                e->sub = 2;
                e->count = 0;
                e->motion_index = M_WAIT;
            }
        } else if (e->sub == 2) {
            if (++e->count > 49) {
                e->sub = 3;
                e->motion_index = M_WAIT;
            }
        }
        morf_end_frame(e);
    }
}

static void ph_shoot(Morfos *e, long ev) {          // 6 (GC 80332A9C)
    if (ev == 4) {
        vcall(e, 102);
        e->mflags &= ~(MF_HIDDEN | MF_FADE | MF_SPIN);
        enemy_set_ai_state(e, 6);
        if (!morf_has_target(e))
            e->sub = 6;
        else {                                    // dos à la cible
            e->aim = (dir_angle(e) + 0x8000) & 0xFFFF;
            e->sub = e->count = 0;
            e->motion_index = M_WAIT;
            play(SE_AIM, &e->pos);
        }
        return;
    }
    if (ev == 3) {
        if (e->sub == 6 && !morf_confused(e))
            TObjEnemy_set_phase(e, 4);
        return;
    }
    if (ev != 0)
        return;
    TObjMotion_advance_motion(e);
    switch (e->sub) {
    case 0:
        if (morf_turn_to(e, e->aim, morf_move->turn_fast)) {
            e->sub = 1;
            e->motion_index = M_BEAM;
            morf_spark(&e->muzzle, P_CHARGE);
        }
        break;
    case 1:
        if (TObjMotion_frame_reached(e, 1.0f))
            e->sub = 2;
        break;
    case 2:
        if (TObjMotion_frame_reached(e, 6.0f)) {
            morf_shoot(e, e->aim + 0x8000);
            e->sub = 3;
        }
        break;
    case 3:
        if (!(e->motion_ctrl & 0x10))
            break;
        e->motion_index = M_WAIT;
        e->count++;
        if (!morf_has_target(e)) {
            if (!morf_find_front(e)) {            // personne : se retourne
                e->aim = (e->aim + 0x8000) & 0xFFFF;
                e->sub = 5;
                break;
            }
            morf_aim_target(e);
            if (e->count < 2) {
                e->sub = 4;
                e->count2 = 0;
            } else {
                e->aim = dir_angle(e);
                e->sub = 5;
                play(SE_AIM, &e->pos);
            }
        } else if (e->count < 2) {                // deuxième salve après une pause
            e->sub = 4;
            e->count2 = 0;
        } else {
            e->aim = dir_angle(e);
            e->sub = 5;
        }
        break;
    case 4:
        if (++e->count2 >= morf_move->shot_wait) {
            if (!morf_has_target(e))
                e->sub = 6;
            else {
                morf_aim_target(e);
                e->aim = (dir_angle(e) + 0x8000) & 0xFFFF;
                e->sub = 0;
                play(SE_AIM, &e->pos);
            }
        }
        break;
    case 5:                                       // face à la cible : fini
        if (morf_turn_to(e, e->aim, morf_move->turn_fast))
            e->sub = 6;
        break;
    }
    morf_end_frame(e);
}

static void ph_vanish(Morfos *e, long ev) {         // 7 (GC 80333254)
    if (ev == 4) {
        morf_enter(e, M_WAIT, 0, 7);
        e->sub = e->count = 0;
    } else if (ev == 3) {
        if (!morf_confused(e)) {
            if (e->sub == 2)
                TObjEnemy_set_phase(e, 4);
            else if (e->sub == 3)
                TObjEnemy_set_phase(e, 2);
        }
    } else if (ev == 0) {
        TObjMotion_advance_motion(e);
        if (e->sub == 1) {
            long a = fcall(&e->glow, F_OUT);
            long b = fcall(&e->fade, F_OUT);
            if (a && b)
                e->sub = 3;
        } else if (e->sub == 0) {
            if (morf_seek(e)) {
                morf_aim_target(e);
                e->sub = 2;
            } else if (++e->count > 60) {         // seul une seconde : s'efface
                e->count = 0;
                e->sub = 1;
                fcall(&e->fade, F_SHOW);
                fcall(&e->glow, F_SHOW);
                e->mflags |= MF_FADE;
            }
        }
        morf_end_frame(e);
    }
}

static void ph_turn(Morfos *e, long ev) {           // 8 (GC 803322E0) : aucune phase n'y mène, comme sur GC
    if (ev == 4) {
        morf_enter(e, M_WAIT, 1, 8);
        e->sub = 0;
        e->aim = e->angle_y + 0x3800;
    } else if (ev == 3) {
        if (e->aim <= e->angle_y)
            TObjEnemy_set_phase(e, 6);
    } else if (ev == 0) {
        TObjMotion_advance_motion(e);
        if (!(e->motion_ctrl & 4))
            e->motion_speed = 1.6f;
        e->angle_y += 0x280;
        morf_end_frame(e);
    }
}

static void ph_spin(Morfos *e, long ev) {           // 9 (GC 8033269C)
    if (ev == 4) {
        vcall(e, 102);
        e->mflags = (e->mflags & ~(MF_HIDDEN | MF_FADE)) | MF_SPIN;
        enemy_set_ai_state(e, 4);
        e->aim = e->prev_angle = 0;
        e->sub = e->count2 = 0;
        e->motion_index = M_WAIT;
        e->charge_ptcl = TParticleCtrl_create(&e->muzzle, P_SPIN);
        return;
    }
    if (ev == 5) {
        if (e->charge_ptcl) {
            drop_obj(e->charge_ptcl);
            e->charge_ptcl = 0;
        }
        return;
    }
    if (ev == 3) {
        if (e->sub == 5 && !morf_confused(e))
            TObjEnemy_set_phase(e, 4);
        return;
    }
    if (ev != 0)
        return;
    TObjMotion_advance_motion(e);
    switch (e->sub) {
    case 0:                                       // charge en tournant
        if (e->charge_ptcl)
            TParticleCtrl_set_position(e->charge_ptcl, &e->muzzle);
        e->prev_angle = e->angle_y;
        e->angle_y += morf_move->spin_step;
        if (++e->count2 >= morf_move->spin_frames) {
            e->sub = 1;
            e->count = 0;
            if (e->charge_ptcl) {
                drop_obj(e->charge_ptcl);
                e->charge_ptcl = 0;
            }
        }
        break;
    case 1: {                                     // tourne jusqu'à passer dos à un joueur, ou un tour
        long from = e->angle_y;
        e->angle_y = from + morf_move->turn_fast;
        short room = get_entity_room_id(e);
        for (long i = 0; i < num_players; i++) {
            MorfObj *p = entity_list[i];
            if (p == 0 || !entity_is_alive(p) || get_entity_room_id(p) != room)
                continue;
            morf_aim_target(e);                   // la cible du Morfos, pas ce joueur : comme le GC
            e->aim = (dir_angle(e) + 0x8000) & 0xFFFF;
            if (morf_swept(from, e->angle_y, e->aim)) {
                e->angle_y = e->aim;
                e->sub = 2;
                e->motion_index = M_BEAM;
                break;
            }
        }
        if (e->sub == 1 && morf_swept(from, e->angle_y, e->prev_angle)) {
            e->sub = 2;
            e->motion_index = M_BEAM;
        }
        break;
    }
    case 2:
        morf_spark(&e->muzzle, P_CHARGE);
        if (TObjMotion_frame_reached(e, 1.0f))
            e->sub = 3;
        break;
    case 3:
        if (TObjMotion_frame_reached(e, 6.0f)) {
            morf_shoot(e, e->angle_y + 0x8000);
            e->sub = 4;
        }
        break;
    case 4:
        if (e->motion_ctrl & 0x10) {
            e->motion_index = M_WAIT;
            e->count++;
            long last = (difficulty == 2 || difficulty == 3) ? 4 : 3;   // 5 tirs en Very Hard et Ultimate, sinon 4
            if (e->count > last)
                e->sub = 5;
            else {
                e->prev_angle = e->angle_y;
                e->angle_y += morf_move->turn_fast;
                e->sub = 1;
            }
        }
        break;
    }
    morf_end_frame(e);
}

static void ph_flinch(Morfos *e, long ev) {         // 10 (GC 803321C8)
    if (ev == 4) {
        e->motion_index = M_DAMAGE;
        vcall(e, 102);
        e->mflags &= ~(MF_HIDDEN | MF_FADE | MF_SPIN);
        TObjMotion_advance_motion(e);
        enemy_enable_obstacle_probe(e);
    } else if (ev == 5) {
        TObjEnemy_clear_damage_state(e);
        enemy_disable_obstacle_probe(e);
    } else if (ev == 3) {
        if (!(e->motion_ctrl & 0x10))
            return;
        if (e->mflags & MF_BROKEN) {              // mur brisé : pas de nouveau mur tout de suite
            e->mflags &= ~MF_BROKEN;
            if (!morf_try_spin(e))
                TObjEnemy_set_phase(e, e->resume_phase);
        } else if (morf_try_guard(e) || !morf_try_spin(e))
            TObjEnemy_set_phase(e, e->resume_phase);
    } else if (ev == 0)
        TObjMotion_advance_motion(e);
}

static void ph_death(Morfos *e, long ev) {          // 11 (GC 80332004)
    if (ev == 4) {
        e->motion_index = M_DEAD;
        vcall(e, 102);
        e->mflags &= ~(MF_HIDDEN | MF_FADE | MF_SPIN);
        TObjMotion_advance_motion(e);
        enemy_on_defeated(e);
        e->accum = (float)e->scroll;
        e->count = 0;
        e->sub = 0;
        ((MorfFrames)FADE(e->glow, F_FRAMES))(&e->glow, 10);   // éclair (GC 800D74EC)
        e->glow.level = e->glow.speed * 10.0f + 2.0f;
        e->glow.color[0] = 1.0f;
        e->glow.color[1] = e->glow.color[2] = e->glow.color[3] = 0.0f;
        play(SE_DEATH, &e->pos);
    } else if (ev == 3) {
        if (e->count == 2)
            e->flags |= 1;
    } else if (ev == 0) {
        if (e->count == 0) {
            TObjMotion_advance_motion(e);
            long a = fcall(&e->glow, F_OUT);
            if ((e->motion_ctrl & 0x10) && a) {
                enemy_death_effect_e8_ec(&e->pos);
                play(SE_BURST, &e->pos);
                enemy_fade_start_out(&e->fade);
                e->mflags |= MF_FADE;
                e->count = 1;
            }
        } else if (e->count == 1) {
            if (fcall(&e->fade, F_OUT)) {
                e->count = 2;
                e->mflags |= MF_HIDDEN;
                TDeadSpot_Dark_create_8C108664(&e->pos, 0);
            }
        } else
            e->count = 2;
    }
}

static void morf_run_phase(Morfos *e, long phase, long ev) {
    switch (phase) {
    case 0: ph_start(e, ev); break;
    case 1: ph_appear(e, ev); break;
    case 2: ph_hidden(e, ev); break;
    case 3: ph_charge(e, ev); break;
    case 4: ph_walk(e, ev); break;
    case 5: ph_arm(e, ev); break;
    case 6: ph_shoot(e, ev); break;
    case 7: ph_vanish(e, ev); break;
    case 8: ph_turn(e, ev); break;
    case 9: ph_spin(e, ev); break;
    case 10: ph_flinch(e, ev); break;
    case 11: ph_death(e, ev); break;
    }
}

}
