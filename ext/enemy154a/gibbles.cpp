// Phase 154, lot A (docs/dc/256a-gibbon.md) : Gibbles (type 0xD8) de PSO Ep1&2 GameCube sur le DC.
//
// Réécriture DC de TObjEneGibbles (GC 802D7180..802DB428), d'après le comportement lu dans PsoV3.dol. Aucun code
// GC n'est recopié. Le Gibbles GC reprend la structure du Delsaber (mêmes phases d'apparition, de garde, de
// saut, mêmes drapeaux) : les formes DC viennent de la preuve tests/mwshc/units/TObjEneSaver.cpp de pso-v2-decomp.
//
// Objet : TObjEnemy (0x390) + champs GC (0x390..0x410) ; 0x410 octets (GC 0x44C) ; parent TObjControl (0x24).
// Vtable : copie de celle du Delsaber DC (8C271854, 2 + 89 mots) faite au chargement ; slots propres : 0, 1, 2,
// 10 (point d'effet = centre), 13 (nom), 37 recherche, 39 portée, 40 garde, 45/48 paralysie/gel, 66..71 IA.
// Phases (GC) : 0 caché, 1 attente, 2 apparition (chute), 3 poursuite, 4 trois coups, 5 coup fort, 6 saut,
// 7 garde, 8 recul, 9 mort, 10 disparition (saut), 11 errance.
// Paramètres : param1 + 100 = jauge de garde, param2 = classe préférée (0..8), param3 = chance de saut en
// poursuite, param4 = chance de saut après un recul.
// Mains : le GC calcule les nœuds 0x1F et 0x35 dans la matrice du modèle ; ici, tables de points de mouvement DC
// (motion_point_table, comme le Delsaber) sur les motions « attack » et « punch ».
// Ressources : BML converti (tools/dc/enemy154a.py), « zone154a_gibb.bml » ; BattleParam : table générée (GC 0x3D
// fiche, attaques 0x3D / 0x3F / 0x3E, résistance et mouvement 0x3D) ou, sans elle, fiches du Delsaber DC.
// Sons : 0x30058..0x3005F.
// @flags -O4
#include "include/enemy154a.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04;                                       // 8C45C994
extern unsigned long difficulty;                          // 8C480EC0
extern unsigned long frame_counter;                       // 8C428D44
extern unsigned long local_slot;                          // 8C428D48
extern unsigned long current_floor;                       // 8C45C904
extern Ent *entity_list[];                                // 8C477D40
extern long num_players;                                  // 8C478374
extern long num_enemies;                                  // 8C478378
extern Ent *collision_hit_list[16];                       // 8C478380
extern unsigned long _nj_control_3d_flag_;                // 8C58C910
extern unsigned long _nj_constant_attr_and_;              // 8C58C944
extern unsigned long _nj_constant_attr_or_;               // 8C58C948
extern unsigned long saved_nj_control_3d_flag;            // 8C480060
extern unsigned long saved_nj_constant_attr_and;          // 8C480074
extern unsigned long saved_nj_constant_attr_or;           // 8C480078
extern void *ext154a_saver_vtable[];                      // 8C271854
// @sym 8C271854 ext154a_saver_vtable
// @sym 8C478380 collision_hit_list
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C58C944 _nj_constant_attr_and_
// @sym 8C58C948 _nj_constant_attr_or_

void *THeap_heap_alloc(THeap *h, unsigned long n);       // 8C122AC8
void THeap_heap_free(THeap *h, void *p);                  // 8C122B3C
void *syMalloc_wrap(unsigned long n);                     // 8C011ECC
void *TObjControl_ctor(void *c, void *parent);            // 8C0130AC
void TObjEnemy_ctor(void *e, void *parent);               // 8C012008
void TObjEnemy_dtor(void *e, short del);                  // 8C0120F4
void ext154a_colli_ctor(void *o, void *parent);           // 8C052214
// @sym 8C052214 ext154a_colli_ctor
void *TMaterialFadeAdditive_ctor(Fade *f);                // 8C114B30
void *TMaterialFadeAdditive_dtor(Fade *f, short del);     // 8C114B58
void *TMaterialFadeAlpha_ctor(Fade *f);                   // 8C1783F4
void *TMaterialFadeAlpha_dtor(Fade *f, short del);        // 8C178424
void camera_fade_init(Fade *f);                           // 8C178484
void camera_fade_update(Fade *f);                         // 8C178490
long camera_fade_check(Fade *f, Vec3f *p);                // 8C1784E0
void enemy_fade_start_appear(Fade *f);                    // 8C114B94
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
void TBinModel_release(void *m, long a);                  // 8C03DF84
void *battle_param_get_stats(long k);                     // 8C179860
void *battle_param_get_attack_data(long k);               // 8C179874
void *battle_param_get_resist_data(long k);               // 8C179888
void *battle_param_get_movement_data(long k);             // 8C17989C
// @sym 8C179860 battle_param_get_stats
// @sym 8C179874 battle_param_get_attack_data
// @sym 8C179888 battle_param_get_resist_data
// @sym 8C17989C battle_param_get_movement_data
void *ext154a_mpt_init(void *t, long channels, float a, float b, float step);   // 8C11926C
void ext154a_mpt_fill_nodes(void *t, NjObject *o, void *motion, long n0, long n1);   // 8C119410
Vec3f *ext154a_mpt_get_frame(void *t, float f);           // 8C119558
void ext154a_mpt_dtor(void *t, long del);                 // 8C119324
// @sym 8C11926C ext154a_mpt_init
// @sym 8C119410 ext154a_mpt_fill_nodes
// @sym 8C119558 ext154a_mpt_get_frame
// @sym 8C119324 ext154a_mpt_dtor
long is_edit_mode(void);                                  // 8C03D67C
float atan2f(float y, float x);                           // 8C130718
float njSqrt(float x);                                    // 8C38C600
// @sym 8C130718 atan2f
// @sym 8C38C600 njSqrt
long angle_diff_abs(long a, long b);                      // 8C0C5658
long angle_diff_s16(long a, long b);                      // 8C0C5648
long angle_midpoint(long a, long b);                      // 8C0C532C
float vec3_dist_sq_xz(Vec3f *a, Vec3f *b);                // 8C0C57C4
float entity_rand_float(void *e);                         // 8C04ADF8
void rotate_point_2d(float *x, float *z, long angle);     // 8C042340
CsnHit *csnVectorUnder(Vec3f *p, void *cells, long mask); // 8C011308 : cells, tampon de 15 cellules + 0, réutilisé si non vide
Ent *get_player_by_id(unsigned long id);                  // 8C021EF8
Ent *get_enemy_by_id(unsigned short id);                  // 8C012A14
long entity_is_view_blocked(void *e, Vec3f *p);           // 8C044438
float entity_distance_to_entity(void *a, void *b, Vec3f *d);   // 8C04421C
float entity_distance_to_player_id(void *a, long id, Vec3f *d);   // 8C044198
long entity_try_set_destination(void *e, Vec3f p);        // 8C044534
long entity_save_position_if_on_floor(void *e, Vec3f p);  // 8C0443FC
void entity_follow_point(void *e, float step, Vec3f p, long turn);   // 8C045368
long entity_turn_toward_direction(void *e, long step, Vec3f *dir);   // 8C044310
void entity_set_velocity_from_angle(void *e, float speed, long angle);   // 8C04476C
void entity_set_xz_velocity_toward(void *e, Vec3f from, Vec3f to, float speed);   // 8C04467C
void entity_move_with_floor(void *e);                     // 8C0447E4
void entity_wander_around_home(void *e, float speed, float a, float b, long turn);   // 8C044A54
void entity_apply_gravity_and_land(void *e, float h, void *a);   // 8C04A798
void entity_update_collision_spheres(void *e);            // 8C053FCC
void entity_alloc_collision_spheres(void *o, Sphere *desc, long n);   // 8C0523F4
void entity_free_collision_spheres(void *o);              // 8C052480
void entity_register(void *e);                            // 8C054290
void TObjEnemy_set_battle_params(void *e, void *s, void *a, void *r);   // 8C0121A0
void entity_collide_with_players(void *e);                // 8C0524FC
void entity_collide_with_enemies(void *e);                // 8C0525E8
void entity_collide_with_objects(void *e);                // 8C0526D8
void collision_hit_list_clear(void);                      // 8C0540C0
long TObjAction_update_paralysis(void *e);                // 8C045A00
long TObjAction_update_freeze(void *e);                   // 8C045D34
void TObjMotion_set_motion(void *e, short m);             // 8C01C838
void TObjMotion_advance_motion(void *e);                  // 8C01C5F0
long TObjMotion_frame_reached(void *e, float f);          // 8C01CF68
void enemy_award_exp_and_request_drop(void *e);           // 8C0129F4
void entity_send_set_entry_cleared(void *e);              // 8C09EA34
void TDeadSpot_create(Vec3f *p, long a);                  // 8C10840C
void enemy_death_effect_e4_on_floor(Vec3f *p, long a);    // 8C10872C
void *TParticleCtrl_spawn_once(Vec3f *pos, long kind);    // 8C0A7AE0
void snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);   // 8C05FF54
void camera_quake(long n);                                // 8C0A2234
void radar_add_marker(Vec3f *pos, long color, long a, long b);   // 8C103098
void LockOn_offer_object_as_target(void *e);              // 8C027090
void set_entity_cnk_simple_light(void *e);                // 8C013C58
void set_area_cnk_light(void);                            // 8C013E74
void njSetTexture(void *texlist);                         // 8C38F718
void njPushMatrixEx(void);                                // 8C397DA8
void njPopMatrixEx(void);                                 // 8C397C50
void njUnitMatrix(void *m);                               // 8C388504
void njTranslate(void *m, float x, float y, float z);     // 8C38F8FC
void njTranslateEx(Vec3f *v);                             // 8C38F980
void njRotateX(void *m, long a);                          // 8C38AC68
void njRotateY(void *m, long a);                          // 8C38AED0
void njScale(void *m, float x, float y, float z);         // 8C38B224
void njCalcPoints(void *m, Vec3f *src, Vec3f *dst, long n);   // 8C3CB21C
void njSubVector(Vec3f *a, Vec3f *b);                     // 8C38C630
void njAddVector(Vec3f *a, Vec3f *b);                     // 8C3CAEA0
// @sym 8C397DA8 njPushMatrixEx
// @sym 8C397C50 njPopMatrixEx
// @sym 8C388504 njUnitMatrix
// @sym 8C38F8FC njTranslate
// @sym 8C38F980 njTranslateEx
// @sym 8C38AC68 njRotateX
// @sym 8C38AED0 njRotateY
// @sym 8C38B224 njScale
// @sym 8C3CB21C njCalcPoints
// @sym 8C38C630 njSubVector
// @sym 8C3CAEA0 njAddVector
// @sym 8C38F718 njSetTexture
void set_object_node_callback(void (*cb)(void *));        // 8C0C4AB8
void enemy_draw_select_render_state(void);                // 8C108AC4
void entity_draw_simple_motion(void *e);                  // 8C01CC90
void entity_draw_easy_motion(void *e);                    // 8C01CD20
void entity_draw_ground_shadow(void *e, Vec3f *s);        // 8C04AD3C
void FUN_8c39ec04(void);                                  // 8C39EC04
// @sym 8C39EC04 FUN_8c39ec04

extern const unsigned long *const ext154a_bp_table;

// ---- données propres ---------------------------------------------------------------------------
struct GblPlayer {                  // champs DC d'un joueur lus par la garde (preuve TObjEneSaver)
    char _pad_0000[0x1AA];
    short atp_min;                  // +0x1AA
    short atp_max;                  // +0x1AC
    char _pad_01AE[0x310 - 0x1AE];
    unsigned long action_flags;     // +0x310 (0xE0 : attaque en cours)
    char _pad_0314[0x37C - 0x314];
    unsigned long floor;            // +0x37C
    char _pad_0380[0x818 - 0x380];
    unsigned long char_flags;       // +0x818 (bit de la classe)
};

static const char gbl_class_name[] = "TObjEneGibbles";
static const char gbl_name[] = "Gibbles";
static const char gbl_bml_name[] = "zone154a_gibb.bml";
static const char *const gbl_model_names[1] = { "gibb_body.nj" };
static const char *const gbl_motion_names[10] = {
    "attack_gibb_body.njm", "damage_gibb_body.njm", "dead_gibb_body.njm", "guard_gibb_body.njm",
    "jump_gibb_body.njm", "kamae_gibb_body.njm", "landing_gibb_body.njm", "punch_gibb_body.njm",
    "wait_gibb_body.njm", "walk_gibb_body.njm" };
struct BmlDesc { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
static const BmlDesc gbl_bml = { gbl_bml_name, gbl_model_names, gbl_motion_names, 1, 10 };

// table GC 804E3800 (genre aux moitiés échangées) ; BML : 0 attack, 1 damage, 2 dead, 3 guard, 4 jump,
// 5 kamae, 6 landing, 7 punch, 8 wait, 9 walk
static MotionDef gbl_motions[10] = {
    { 1, 8, 0.3f, 1 }, { 1, 9, 0.5f, 1 }, { 2, 0, 0.7f, 4 }, { 2, 7, 0.6f, 4 }, { 1, 5, 0.3f, 4 },
    { 0x60002, 4, 0.7f, 4 }, { 1, 6, 0.7f, 4 }, { 1, 3, 0.8f, 0x20 }, { 2, 1, 0.8f, 8 }, { 3, 2, 0.7f, 0x10 },
};
static Sphere gbl_spheres[2] = {
    { 0.0f, 15.0f, 0.0f, 15.0f, 0, 0, 0x10003, { 0, 0, 0, 0 } },   // corps (GC 804E38BC)
    { 0.0f, 0.0f, 0.0f, 15.0f, 0, 0, 0x10003, { 0, 0, 0, 0 } },    // main (GC 804E38E8)
};
static VariantParams gbl_params = { 250.0f, 1.25f, 0x400, 0, 100, 0, 0 };   // GC 804E38A0

static BinModel *gbl_model;
static void *gbl_stats, *gbl_resist;
static BpAttack *gbl_attack[3];             // 0 trois coups (GC 0x3D), 1 saut (0x3F), 2 coup fort (0x3E)
static float *gbl_move;                     // mouvement GC 0x3D : [1] attente, [2] pas, [3] vitesse du saut
static void *gbl_mpt_attack, *gbl_mpt_punch;   // nœuds 0x1F et 0x35 des motions attack et punch
static void *gbl_vt[2 + 89];
static long gbl_node, gbl_head_draw;

#define GSE_PUNCH 8
#define GSE_GUARD 9
#define GSE_LAND 10
#define GSE_JUMP 11
#define GSE_P2 12
#define GSE_P2HIT 13
#define GSE_DEATH 14
#define GSE_STEP 15
#define SE(e, k) snd_play_se_at_pos(SE154A_BASE + (k), &(e)->pos, 0, 0)
#define BAMS(r) ((long)((r) * 65536.0f / 6.283184f))
#define RADAR(e) radar_add_marker(&(e)->pos, 0xFFFFA24C, 1, 0)

static void *gbl_dtor(Gbl *e, short del);
static void gbl_run_task(Gbl *e);
static void gbl_render(Gbl *e);
static Vec3f *gbl_effect_pos(Gbl *e);
static const char *gbl_get_name(Gbl *e);
static void gbl_search(Gbl *e);
static long gbl_in_range(Gbl *e);
static long gbl_was_missed(Gbl *e);
static long gbl_paralysis(Gbl *e);
static long gbl_freeze(Gbl *e);
static void gbl_no_confusion(void *e) {}
static void gbl_ai_idle(Gbl *e);
static void gbl_ai_move(Gbl *e);
static void gbl_ai_attack(Gbl *e);
static void gbl_on_miss(Gbl *e);
static void gbl_on_hit(Gbl *e);
static void gbl_on_death(Gbl *e);

static const unsigned long *gbl_bp(long rank, long off) {
    unsigned long d = difficulty;
    if (d > 3)
        d = 0;
    return ext154a_bp_table + (d * 5 + rank) * BP_WORDS + off;
}

// ---- chargement --------------------------------------------------------------------------------
static void *gbl_make_mpt(long bml) {
    MotionEntry *me = &gbl_model->motion[bml];
    if (me->motion == 0)
        return 0;
    void *t = syMalloc_wrap(0x18);
    if (t) {
        ext154a_mpt_init(t, 2, 0.0f, (float)(me->motion->nb_frame - 1), 1.0f);
        ext154a_mpt_fill_nodes(t, gbl_model->entry[0].object, me->motion, 0x1F, 0x35);
    }
    return t;
}

void ext154a_gibbles_load_assets(void) {
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m)
        TBinModel_load_bml(m, 1, &gbl_bml, 0, 0, 0);
    gbl_model = m;
    if (m && (m->entry == 0 || m->motion == 0 || m->entry[0].object == 0)) {
        TBinModel_release(m, 1);
        gbl_model = 0;
    }
    gbl_mpt_attack = gbl_mpt_punch = 0;
    gbl_node = gbl_head_draw = 0;
    if (gbl_model == 0)
        return;
    if (ext154a_bp_table) {
        gbl_stats = (void *)gbl_bp(2, BP_STATS);
        gbl_attack[0] = (BpAttack *)gbl_bp(2, BP_ATTACK);
        gbl_attack[1] = (BpAttack *)gbl_bp(4, BP_ATTACK);
        gbl_attack[2] = (BpAttack *)gbl_bp(3, BP_ATTACK);
        gbl_resist = (void *)gbl_bp(2, BP_RESIST);
        gbl_move = (float *)gbl_bp(2, BP_MOVE);
    } else {                                    // fiches du Delsaber DC (8C0BCD04)
        gbl_stats = battle_param_get_stats(82);
        gbl_attack[0] = (BpAttack *)battle_param_get_attack_data(87);
        gbl_attack[1] = (BpAttack *)battle_param_get_attack_data(89);
        gbl_attack[2] = (BpAttack *)battle_param_get_attack_data(88);
        gbl_resist = battle_param_get_resist_data(81);
        gbl_move = (float *)battle_param_get_movement_data(81);
    }
    gbl_mpt_attack = gbl_make_mpt(gbl_motions[2].bml);
    gbl_mpt_punch = gbl_make_mpt(gbl_motions[3].bml);
    for (long i = 0; i < 2 + 89; i++)
        gbl_vt[i] = ext154a_saver_vtable[i];
    gbl_vt[2 + 0] = (void *)gbl_dtor;
    gbl_vt[2 + 1] = (void *)gbl_run_task;
    gbl_vt[2 + 2] = (void *)gbl_render;
    gbl_vt[2 + 10] = (void *)gbl_effect_pos;
    gbl_vt[2 + 13] = (void *)gbl_get_name;
    gbl_vt[2 + 37] = (void *)gbl_search;
    gbl_vt[2 + 39] = (void *)gbl_in_range;
    gbl_vt[2 + 40] = (void *)gbl_was_missed;
    gbl_vt[2 + 45] = (void *)gbl_paralysis;
    gbl_vt[2 + 48] = (void *)gbl_freeze;
    gbl_vt[2 + 56] = (void *)gbl_no_confusion;          // insensible à la confusion, comme la GC (bit 0x10 de l'attribut, testé par inflict_confusion ; phase 498)
    gbl_vt[2 + 66] = (void *)gbl_ai_idle;
    gbl_vt[2 + 67] = (void *)gbl_ai_move;
    gbl_vt[2 + 68] = (void *)gbl_ai_attack;
    gbl_vt[2 + 69] = (void *)gbl_on_miss;
    gbl_vt[2 + 70] = (void *)gbl_on_hit;
    gbl_vt[2 + 71] = (void *)gbl_on_death;
}

void ext154a_gibbles_release_assets(void) {
    if (gbl_mpt_attack)
        ext154a_mpt_dtor(gbl_mpt_attack, 1);
    if (gbl_mpt_punch)
        ext154a_mpt_dtor(gbl_mpt_punch, 1);
    gbl_mpt_attack = gbl_mpt_punch = 0;
    if (gbl_model) {
        TBinModel_release(gbl_model, 1);
        gbl_model = 0;
    }
}

// ---- aides -------------------------------------------------------------------------------------
static void gbl_update_center(Gbl *e) {                     // GC 802D75EC
    e->center = e->pos;
    e->center.y += 15.0f;
    if (e->phase == 2 || e->phase == 6 || e->phase == 10)
        e->center.y += e->yoff;
}

static void gbl_stun_level(Gbl *e) {                        // GC 802D7840 (aura de la jauge)
    long max = e->gauge_max;
    long g = e->gauge;
    if (g == max)
        e->stun_state = 0x101;
    else if (g <= max * 0.5f)
        e->stun_state = g < 1 ? 0 : 0x103;
    else
        e->stun_state = 0x102;
}

static void gbl_stun_update(Gbl *e) {                       // GC 802D77CC
    long s = e->stun_state;
    if (s == 0)
        return;
    if (s != 0x107 && s != 0x10E)
        gbl_stun_level(e);
    if ((e->gflags & 4) && e->stun_shown != e->stun_state)
        e->stun_shown = e->stun_state;
}

static void gbl_head(Gbl *e, long a) {                      // GC 802DA904
    if (a < -0x238E)
        a = -0x238E;
    else if (a > 0x238E)
        a = 0x238E;
    e->head_angle = angle_midpoint(e->head_angle, a);
}

static void gbl_head_target(Gbl *e) {                       // GC 802DA888
    Vec3f v = e->target->center;
    njSubVector(&v, &e->center);
    gbl_head(e, angle_diff_s16(e->angle_y, BAMS(atan2f(v.x, v.z))));
}

static void gbl_refresh_target(Gbl *e) {
    if (e->target_id < 0x1000) {
        GblPlayer *p = (GblPlayer *)get_player_by_id(e->target_id);
        e->target = p && p->floor == current_floor ? (Ent *)p : 0;
    } else if (e->target_id < 0x4000)
        e->target = get_enemy_by_id(e->target_id);
    else {
        e->target_id = 0xFFFF;
        e->target = 0;
    }
}

static void gbl_gravity(Gbl *e) {
    if (!(e->entity_flags & 0x800000))
        entity_apply_gravity_and_land(e, 0.0f, 0);
}

static void gbl_collide(Gbl *e) {
    entity_collide_with_players(e);
    entity_collide_with_enemies(e);
    entity_collide_with_objects(e);
}

static void gbl_steps_walk(Gbl *e) {                        // GC 802D7540 (pas, sans l'eau)
    if (TObjMotion_frame_reached(e, 7.0f) || TObjMotion_frame_reached(e, 20.0f))
        SE(e, GSE_STEP);
}

static void gbl_steps_attack(Gbl *e) {                      // GC 802D740C (trois pas GC confondus)
    if (TObjMotion_frame_reached(e, 8.0f) || TObjMotion_frame_reached(e, 23.0f)
        || TObjMotion_frame_reached(e, 40.0f))
        SE(e, GSE_STEP);
}

static long gbl_motion_end(Gbl *e) {
    return TObjMotion_frame_reached(e, e->motion_frame_count - 1.0f - e->motion_speed);
}

static void gbl_floor_dust(Gbl *e, Vec3f *p) {              // GC 802D7374 (particule GC 0x20E : DC 0xF3)
    Vec3f q = *p;
    q.y += 15.0f;
    if (csnVectorUnder(&q, &e->floor_hit, 21))
        TParticleCtrl_spawn_once(p, 0xF3);
}

static void gbl_quake(Gbl *e) {                             // GC 802D71E8 (même salle : ici à moins de 300)
    for (long i = 0; i < num_players; i++) {
        Ent *p = entity_list[i];
        if (p && p->entity_id == local_slot && vec3_dist_sq_xz(&p->center, &e->center) <= 90000.0f) {
            camera_quake(0);
            return;
        }
    }
}

// point d'un nœud de la main (canal 0 : nœud 0x1F, canal 1 : nœud 0x35) à l'image courante
static long gbl_hand_point(Gbl *e, void *t, long ch, Vec3f *out) {
    Vec3f pts[2];
    Vec3f *src = t ? ext154a_mpt_get_frame(t, e->motion_frame) : 0;
    if (src == 0) {
        *out = e->center;
        return 0;
    }
    njPushMatrixEx();
    njUnitMatrix(0);
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    njScale(0, e->scale.x, e->scale.y, e->scale.z);
    njCalcPoints(0, src, pts, 2);
    njPopMatrixEx();
    *out = pts[ch];
    return 1;
}

static float gbl_hit(Ent *t, Gbl *e, float power) {
    float k;
    if (power > 0.0f) {
        DamageArg d;
        d.kind = 0;
        d.amount = power;
        k = ((float (*)(void *, void *, long, DamageArg))VT(t, 25))(t, e, 0, d);
    } else
        k = ((float (*)(void *, void *, float))VT(t, 24))(t, e, 1.0f);
    ((void (*)(void *, void *, float))VT(t, 27))(t, e, k);
    return k;
}

// GC 802D8DD8 / 802D8FB8 : coup de la main, une image sur cinq
static long gbl_hand_hit(Gbl *e, float power, long mode, void *t, long ch) {
    Colli *c = e->colli_hand;
    if (frame_counter % 5 != 0 || c == 0)
        return 0;
    gbl_hand_point(e, t, ch, &c->pos);
    collision_hit_list_clear();
    entity_collide_with_players(c);
    long r = 0;
    if (c->spheres->flags & 0x100000) {
        for (long i = 0; i < 16; i++) {
            Ent *x = collision_hit_list[i];
            if (!x)
                break;
            if (((long (*)(void *, void *, float))VT(x, 22))(x, e, 1.0f)) {
                float k = gbl_hit(x, e, power);
                if (mode == 1 && k > 0.0f) {
                    x->entity_flags |= 0x600;
                    e->gauge = (short)(long)(e->gauge + k);
                    e->stun_state = 0x10E;
                }
                r = 1;
            }
        }
    }
    return r;
}

// GC 802D9314 : onde au sol sous la main (portée et force de l'attaque 0)
static void gbl_ground_wave(Gbl *e, void *t, long ch) {
    Vec3f p;
    gbl_hand_point(e, t, ch, &p);
    p.y += 20.0f;
    void *cells[16];                                      // phase 230 : un Vec3f de 12 octets, non initialisé, avant
    cells[0] = 0;
    if (!csnVectorUnder(&p, cells, 21))
        return;
    Vec3f q = p;
    q.y += 5.0f;
    TParticleCtrl_spawn_once(&q, 0xF3);
    BpAttack *a = gbl_attack[0];
    float r = a->range;
    for (long i = 0; i < num_players; i++) {
        Ent *x = entity_list[i];
        if (x && x->entity_id < 0x1000 && vec3_dist_sq_xz(&x->center, &p) <= r * r)
            gbl_hit(x, e, (float)a->power);
    }
}

// GC 802D9198 : onde de l'atterrissage (attaque 1)
static void gbl_land_wave(Gbl *e) {
    BpAttack *a = gbl_attack[1];
    float r = a->range;
    for (long i = 0; i < num_players; i++) {
        Ent *x = entity_list[i];
        if (x && x->entity_id < 0x1000 && vec3_dist_sq_xz(&x->center, &e->pos) <= r * r) {
            if (gbl_hit(x, e, (float)a->power) > 0.0f)
                x->entity_flags |= 0x600;
        }
    }
    gbl_floor_dust(e, &e->pos);
}

// ---- création ----------------------------------------------------------------------------------
static void gbl_ctor(Gbl *e, void *ctrl, void *rec) {
    TObjEnemy_ctor(e, ctrl);
    e->vt = gbl_vt;
    TMaterialFadeAdditive_ctor(&e->fade);
    TMaterialFadeAlpha_ctor(&e->cam_fade);
    e->name = gbl_class_name;
    e->size = sizeof(Gbl);
    ((void (*)(void *, void *))VT(e, 88))(e, rec);
    e->prev_pos = e->move_origin = e->dest = e->pos;
    e->scale.x = e->scale.y = e->scale.z = 1.0f;
    e->gauge_max = e->gauge = (short)(long)(e->entry_param1 + 100.0f);   // GC 802DAE04
    long b = (long)e->entry_param2;
    if (b < 0)
        b = 0;
    else if (b > 8)
        b = 8;
    e->mask_bit = b;
    e->target_mask = 1UL << b;
    e->jump_chance = e->entry_param3;
    e->flinch_jump_chance = e->entry_param4;
    e->phase = 0;
    e->phase_step = 0;
    e->entry_param6 = 0;
    e->drop_rt_index = 0x3D;                // indice GC (phase 202 : tables Ep2 ; avant : 30, Delsaber)
    e->variant = 0;
    e->model = gbl_model->entry[0].object;
    e->texlist = gbl_model->entry[0].texlist;
    e->motion_table = gbl_motions;
    e->motion_list = gbl_model->motion;
    e->motion_index = 0;
    TObjMotion_set_motion(e, e->motion_index);
    entity_alloc_collision_spheres(e, &gbl_spheres[0], 1);
    e->attack_index = 0;
    e->punch_count = 0;
    e->variant_params = &gbl_params;
    TObjEnemy_set_battle_params(e, gbl_stats, gbl_attack[0], gbl_resist);
    e->prev_hp = e->current_hp;
    gbl_update_center(e);
    e->spheres->y = e->center.y - e->pos.y;
    e->effect_pos = e->center;
    entity_register(e);
    e->gflags = 1;
    e->guard_attacker = 0;
    e->head_angle = 0;
    e->yoff = e->yspeed = 0.0f;
    e->accum = 0.0f;
    e->wait_count = e->wait_frames = 0;
    e->attribute_flags |= 1;                // GC : 0x11 (natif + 0x10, sans équivalent DC connu)
    e->entity_flags |= 0x6040000;
    e->stun_state = 0x101;
    e->stun_shown = 0x101;
    e->colli_hand = (Colli *)THeap_heap_alloc(obj_heap, 0xE4);
    if (e->colli_hand) {
        ext154a_colli_ctor(e->colli_hand, 0);
        entity_alloc_collision_spheres(e->colli_hand, &gbl_spheres[1], 1);
    }
    e->colli_big = 0;                       // GC : seconde sphère (rayon 30) jamais testée
    ((Fn)e->fade.vt[2 + FADE_HIDE])(&e->fade);
    camera_fade_init(&e->cam_fade);
}

void *ext154a_gibbles_create(void *rec) {
    if (gbl_model == 0)
        return 0;
    void *ctrl = THeap_heap_alloc(obj_heap, 0x24);
    if (ctrl)
        TObjControl_ctor(ctrl, tl_04);
    Gbl *e = (Gbl *)THeap_heap_alloc(obj_heap, sizeof(Gbl));
    if (e)
        gbl_ctor(e, ctrl, rec);
    return e;
}

static void *gbl_dtor(Gbl *e, short del) {
    if (e) {
        e->vt = gbl_vt;
        if (e->colli_hand) {
            entity_free_collision_spheres(e->colli_hand);
            ((void (*)(void *, short))VT(e->colli_hand, 0))(e->colli_hand, 1);
            e->colli_hand = 0;
        }
        entity_free_collision_spheres(e);
        TMaterialFadeAlpha_dtor(&e->cam_fade, -1);
        TMaterialFadeAdditive_dtor(&e->fade, -1);
        TObjEnemy_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

static Vec3f *gbl_effect_pos(Gbl *e) { return &e->center; }   // GC vt7
static const char *gbl_get_name(Gbl *e) { (void)e; return gbl_name; }

// ---- IA (slots 37..71) -------------------------------------------------------------------------
static void gbl_search(Gbl *e) {                            // GC vt26
    if (e->gflags & 0x40) {
        e->target_id = 0xFFFF;
        e->target = 0;
        return;
    }
    if (!((long (*)(void *, long))VT(e, 20))(e, 30))
        return;
    float range = e->variant_params->view_range * e->variant_params->view_range;
    if (e->entity_flags & 0x10) {           // confus : toute entité
        unsigned short best_id = 0xFFFF;
        float best = range;
        for (long i = 0; i < num_players + num_enemies; i++) {
            Ent *x = entity_list[i];
            unsigned short id;
            if (x && (void *)x != (void *)e && (id = x->entity_id) < 0x4000 && id != e->entity_id
                && !(x->entity_flags & 0x2000800)) {
                Vec3f d = x->center;
                njSubVector(&d, &e->center);
                float dd = d.x * d.x + d.z * d.z;
                if (dd < best && entity_is_view_blocked(e, &x->center) != 1) {
                    best_id = id;
                    best = dd;
                }
            }
        }
        e->target_id = best_id;
        gbl_refresh_target(e);
        return;
    }
    Ent *near = 0, *pref = 0;
    float near_best = range, pref_best = range;
    for (long i = 0; i < num_players; i++) {
        GblPlayer *p = (GblPlayer *)entity_list[i];
        Ent *x = (Ent *)p;
        if (x && x->entity_id < 0x1000 && p->floor == current_floor && !(x->entity_flags & 0x2000800)) {
            Vec3f d = x->center;
            njSubVector(&d, &e->center);
            float dd = d.x * d.x + d.z * d.z;
            if ((p->char_flags & e->target_mask) && dd < pref_best && entity_is_view_blocked(e, &x->center) != 1) {
                pref = x;
                pref_best = dd;
            }
            if (dd < near_best && entity_is_view_blocked(e, &x->center) != 1) {
                near = x;
                near_best = dd;
            }
        }
    }
    Ent *t = near_best < 900.0f && near ? near : pref ? pref : near;
    e->target = t;
    e->target_id = t ? t->entity_id : 0xFFFF;
}

static long gbl_in_range(Gbl *e) {                          // GC vt28
    Vec3f d;
    Ent *t = e->target;
    if (e->phase <= 2 || !t || !e->bp_attack || (t->entity_flags & 0x2000800))
        return 0;
    float dist = entity_distance_to_entity(e, t, &d);
    long ang = angle_diff_abs(e->angle_y, BAMS(atan2f(d.x, d.z)));
    float rad = t->spheres ? t->spheres->radius : 10.0f;
    if (e->gflags & 8) {
        e->attack_index = 2;
        float r = rad + gbl_attack[2]->range;
        return dist <= r * r && ang <= gbl_attack[2]->half_angle;
    }
    if (e->gflags & 0x10) {
        e->attack_index = 1;
        float r = rad + 150.0f;
        return dist <= r * r && ang < 0xAAB;
    }
    e->attack_index = 0;
    float r = rad + gbl_attack[0]->range;
    return dist <= r * r && ang <= gbl_attack[0]->half_angle;
}

static long gbl_was_missed(Gbl *e) {                        // GC vt29 : garde
    if (e->gflags & 0x20)
        return 1;
    if (!(e->gflags & 4) || e->phase == 6 || e->gauge <= 0)
        return 0;
    for (long i = 0; i < num_players; i++) {
        GblPlayer *p = (GblPlayer *)entity_list[i];
        Ent *x = (Ent *)p;
        Vec3f d;
        if (x && !(x->entity_flags & 0x800) && entity_distance_to_player_id(e, i, &d) < 900.0f
            && angle_diff_abs(e->angle_y, BAMS(atan2f(d.x, d.z))) < 0x2AAA && (p->action_flags & 0xE0)) {
            d = e->center;
            njSubVector(&d, &x->center);
            if (angle_diff_abs(x->angle_y, BAMS(atan2f(d.x, d.z))) < 0x2AAA) {
                e->guard_attacker = x;
                e->gflags |= 0x20;
                return 1;
            }
        }
    }
    return 0;
}

static long gbl_wake_from_status(Gbl *e) {                  // GC vt34 / vt37 (après paralysie ou gel)
    long p = e->phase;
    if ((p == 10 || (p >= 0 && p < 3)) && ((FnL)e->fade.vt[2 + FADE_IN])(&e->fade) == 1) {
        e->gflags = (e->gflags & 0xFFFFFEBC) | 4;
        e->phase = 3;
        e->phase_step = 0;
        e->motion_index = 1;
        e->entity_flags &= ~0x6240000;
    }
    return 1;
}

static long gbl_paralysis(Gbl *e) { return TObjAction_update_paralysis(e) ? gbl_wake_from_status(e) : 0; }
static long gbl_freeze(Gbl *e) { return TObjAction_update_freeze(e) ? gbl_wake_from_status(e) : 0; }

static void gbl_ai_idle(Gbl *e) {                           // GC vt56
    switch (e->phase) {
    case 6:
    case 11:
        return;
    case 0:
        if (((FnL)e->fade.vt[2 + FADE_VISIBLE])(&e->fade)) {
            e->phase = 10;
            e->phase_step = 0;
            e->motion_index = 0;
            e->entity_flags = (e->entity_flags & ~0x200000) | 0x6040000;
            e->gflags &= 0xFFFF0000;
            e->spheres->flags &= ~1;
        }
        return;
    case 10:
        if (!(e->gflags & 0x40))
            e->phase = 0;
        return;
    }
    e->phase_step = 0;
    e->phase = 11;
    e->motion_index = 1;
    e->entity_flags &= 0xF99BFFFF;
}

static void gbl_ai_move(Gbl *e) {                           // GC vt57
    switch (e->phase) {
    case 2:
        if (e->gflags & 4) {
            e->phase = 3;
            e->phase_step = 0;
            e->motion_index = 1;
            e->entity_flags &= 0xF9FBFFFF;
        }
        return;
    case 1:
        if (e->gflags & 2) {
            e->phase = 2;
            e->phase_step = 0;
            e->entity_flags |= 0x6040000;
        }
        return;
    case 3:
        if (e->gflags & 3) {
            e->phase = 1;
            e->phase_step = 0;
            e->entity_flags |= 0x6040000;
            e->gflags = (e->gflags & 0xFFFF0000) | 1;
            e->spheres->flags |= 1;
        }
        return;
    }
    if (e->gflags & 4) {
        e->phase = 3;
        e->phase_step = 0;
        e->motion_index = 1;
        e->entity_flags &= 0xF9FBFFFF;
    } else if (e->gflags & 1) {
        e->phase = 1;
        e->phase_step = 0;
        e->entity_flags |= 0x6040000;
    }
    e->spheres->flags |= 1;
}

static void gbl_ai_attack(Gbl *e) {                         // GC vt58
    switch (e->attack_index) {
    case 1:
        e->phase = 6;
        e->phase_step = 0;
        e->motion_index = 4;
        e->gflags &= ~0x80;
        break;
    case 2:
        e->phase = 5;
        e->phase_step = 0;
        e->motion_index = 3;
        break;
    default: {
        Vec3f v = e->target->center;
        njSubVector(&v, &e->center);
        long a = BAMS(atan2f(v.x, v.z));   // GC et Delsaber DC : angle brut, pas l'écart
        e->phase = 4;
        if (a < 0x10) {
            e->phase_step = 1;
            e->motion_index = 2;
        } else {
            e->phase_step = 0;
            e->motion_index = 1;
        }
        break;
    }
    }
    TObjEnemy_set_battle_params(e, 0, gbl_attack[e->attack_index], 0);
    e->spheres->flags |= 1;
    e->entity_flags = (e->entity_flags & 0xF9FBFFFF) | 0x200000;
}

static void gbl_on_miss(Gbl *e) {                           // GC vt59
    if (e->phase != 7 && e->phase != 6) {
        e->phase = 7;
        e->phase_step = 0;
        e->motion_index = 7;
    }
    e->spheres->flags |= 1;
    e->entity_flags &= 0xF99BFFFF;
}

static void gbl_on_hit(Gbl *e) {                            // GC vt60
    if (e->phase != 8) {
        if (!(e->gflags & 0x100)) {
            e->phase = 8;
            e->motion_index = 8;
            e->phase_step = 0;
            e->entity_flags &= 0xF9DBFFFF;
        } else {                            // pendant une attaque : pas de recul
            e->prev_hp = e->current_hp;
            e->entity_flags &= ~0x200;
            for (long i = 0; i < e->sphere_count; i++)
                e->spheres[i].flags &= ~0x8000000;
        }
    }
    e->spheres->flags |= 1;
}

static void gbl_on_death(Gbl *e) {                          // GC vt61
    if (e->phase == 9)
        return;
    e->phase = 9;
    e->phase_step = 0;
    e->motion_index = 9;
    e->spheres->flags &= ~1;
    enemy_award_exp_and_request_drop(e);
    entity_send_set_entry_cleared(e);
}

// ---- phases ------------------------------------------------------------------------------------
static void gbl_ph_hidden(Gbl *e) {                         // 0 (GC 802DA1FC)
    e->pos = e->spawn_pos;
    entity_update_collision_spheres(e);
    e->entity_flags = (e->entity_flags & ~0x200000) | 0x6040000;
    e->spheres->flags &= ~1;
}

static void gbl_ph_wait(Gbl *e) {                           // 1 (GC 802D9D0C)
    e->entity_flags = (e->entity_flags & ~0x200000) | 0x6040000;
    e->spheres->flags &= ~1;
    switch (e->phase_step) {
    case 0:
        e->phase_step = 1;
        entity_apply_gravity_and_land(e, 0.0f, 0);
        break;
    case 1:
        if (e->target && vec3_dist_sq_xz(&e->target->center, &e->center) < 40000.0f)
            e->phase_step = 3;
        break;
    case 3:
        e->gflags = (e->gflags & 0xFFFF0000) | 2;
        break;
    }
}

static void gbl_ph_appear(Gbl *e) {                         // 2 (GC 802D9B28)
    e->entity_flags = (e->entity_flags & ~0x200000) | 0x6040000;
    e->spheres->flags &= ~1;
    TObjMotion_advance_motion(e);
    switch (e->phase_step) {
    case 0:
        e->phase_step = 1;
        e->motion_index = 5;
        enemy_fade_start_appear(&e->fade);
        e->yoff = 100.0001f;
        e->yspeed = 1.0989012f;
        entity_apply_gravity_and_land(e, 0.0f, 0);
        break;
    case 1:
        if (!((FnL)e->fade.vt[2 + FADE_IN])(&e->fade))
            e->motion_frame = 22.0f;
        else {
            e->yoff -= e->yspeed;
            e->yspeed += 1.0989012f;
        }
        if (gbl_motion_end(e)) {
            e->yoff = e->yspeed = 0.0f;
            gbl_land_wave(e);
            SE(e, GSE_LAND);
            gbl_quake(e);
            e->phase_step = 3;
        }
        break;
    case 3:
        if (gbl_motion_end(e))
            e->gflags = (e->gflags & 0xFFFF0000) | 4;
        break;
    }
    RADAR(e);
}

static void gbl_ph_chase(Gbl *e) {                          // 3 (GC 802D9850)
    e->spheres->flags |= 1;
    e->entity_flags &= 0xF9DBFFFF;
    Ent *t = e->target;
    if (!t)
        return;
    switch (e->phase_step) {
    case 0:
        if (!entity_try_set_destination(e, t->center)) {
            e->phase_step = 0;
            e->phase = 11;
            e->motion_index = 1;
            e->entity_flags &= 0xF99BFFFF;
        } else {
            e->phase_step = 1;
            entity_save_position_if_on_floor(e, e->center);
            entity_apply_gravity_and_land(e, 0.0f, 0);
            e->accum = 0.0f;
        }
        break;
    case 1: {
        e->accum += gbl_move[2];
        entity_follow_point(e, gbl_move[2], t->center, e->variant_params->turn);
        float d = vec3_dist_sq_xz(&e->dest, &e->pos);
        long ok = entity_try_set_destination(e, e->target->center);
        if (d < 22500.0f || !ok) {
            if (e->accum < 50.0f)
                e->gflags &= ~0x10;
            else {
                e->accum = 0.0f;
                if (entity_rand_float(e) < e->jump_chance && ok)
                    e->gflags |= 0x10;
                else
                    e->gflags &= ~0x10;
            }
        } else
            e->gflags |= 0x10;
        float r = e->variant_params->speed + e->spheres->radius;
        if (d < r * r)
            e->phase_step = 3;
        break;
    }
    case 3:
        e->gflags &= ~0x10;
        e->phase_step = 0;
        break;
    }
    gbl_steps_walk(e);
    TObjMotion_advance_motion(e);
    if (e->target)
        gbl_head_target(e);
    gbl_collide(e);
    RADAR(e);
    LockOn_offer_object_as_target(e);
}

static void gbl_ph_combo(Gbl *e) {                          // 4 (GC 802D88A4)
    e->spheres->flags |= 1;
    e->entity_flags &= 0xF9FBFFFF;
    gbl_refresh_target(e);
    switch (e->phase_step) {
    case 0:
        if (!e->target) {
            e->phase_step = 0;
            e->entity_flags &= ~0x200000;
            e->idle_wait_frames = 0;
        } else {
            Vec3f v = e->target->center;
            njSubVector(&v, &e->center);
            long a = entity_turn_toward_direction(e, e->variant_params->turn, &v);
            gbl_gravity(e);
            if (a < 0x10) {
                e->gflags |= 0x100;
                e->phase_step = 1;
                e->motion_index = 2;
                if (entity_is_view_blocked(e, &e->target->center) == 1)
                    e->velocity.x = e->velocity.y = e->velocity.z = 0.0f;
                else
                    entity_set_xz_velocity_toward(e, e->center, e->target->center, e->variant_params->speed);
            }
        }
        break;
    case 1:
        e->motion_index = 2;
        if (TObjMotion_frame_reached(e, 5.0f)) {
            e->phase_step = 2;
            SE(e, GSE_PUNCH);
        }
        break;
    case 2:
        e->motion_index = 2;
        if (TObjMotion_frame_reached(e, 8.0f))
            gbl_ground_wave(e, gbl_mpt_attack, 0);
        else
            gbl_hand_hit(e, 0.0f, 0, gbl_mpt_attack, 0);
        if (TObjMotion_frame_reached(e, 15.0f))
            e->phase_step = 3;
        break;
    case 3:
        e->motion_index = 2;
        entity_move_with_floor(e);
        if (TObjMotion_frame_reached(e, 19.0f)) {
            e->phase_step = 4;
            SE(e, GSE_PUNCH);
        }
        break;
    case 4:
        e->motion_index = 2;
        if (TObjMotion_frame_reached(e, 23.0f))
            gbl_ground_wave(e, gbl_mpt_attack, 1);
        else
            gbl_hand_hit(e, 0.0f, 0, gbl_mpt_attack, 1);
        if (TObjMotion_frame_reached(e, 31.0f))
            e->phase_step = 5;
        break;
    case 5:
        e->motion_index = 2;
        entity_move_with_floor(e);
        if (TObjMotion_frame_reached(e, 38.0f)) {
            e->phase_step = 6;
            SE(e, GSE_PUNCH);
        }
        break;
    case 6:
        e->motion_index = 2;
        if (TObjMotion_frame_reached(e, 40.0f))
            gbl_ground_wave(e, gbl_mpt_attack, 0);
        else
            gbl_hand_hit(e, 0.0f, 0, gbl_mpt_attack, 0);
        if (gbl_motion_end(e)) {
            e->motion_index = 0;
            e->phase_step = 7;
            e->idle_wait_frames = (short)(long)gbl_move[1];
        }
        break;
    case 7:
        if (--e->idle_wait_frames < 0) {
            e->motion_index = 1;
            e->phase_step = 0;
            e->entity_flags &= ~0x200000;
            e->idle_wait_frames = 0;
            e->gflags &= ~0x100;
        }
        break;
    }
    gbl_steps_attack(e);
    TObjMotion_advance_motion(e);
    gbl_head(e, 0);
    gbl_collide(e);
    RADAR(e);
    LockOn_offer_object_as_target(e);
}

static void gbl_ph_punch(Gbl *e) {                          // 5 (GC 802D8620)
    gbl_refresh_target(e);
    e->spheres->flags |= 1;
    e->entity_flags &= 0xF9FBFFFF;
    gbl_steps_walk(e);
    TObjMotion_advance_motion(e);
    gbl_head(e, 0);
    switch (e->phase_step) {
    case 0:
        e->phase_step = 1;
        entity_apply_gravity_and_land(e, 0.0f, 0);
        e->gflags |= 0x100;
        SE(e, GSE_P2);
        break;
    case 1:
        gbl_gravity(e);
        if (TObjMotion_frame_reached(e, 10.0f))
            snd_play_se_at_pos(SE154A_BASE + GSE_P2HIT, &e->center, 0, 0);
        if (TObjMotion_frame_reached(e, 24.0f))
            e->phase_step = 2;
        if (e->phase_step == 1)
            gbl_hand_hit(e, (float)gbl_attack[2]->power, 1, gbl_mpt_punch, 0);
        if (e->motion_flags != 4) {
            e->phase_step = 3;
            e->punch_count++;
        }
        break;
    case 3:
        gbl_stun_level(e);
        if (e->punch_count > 1) {
            e->punch_count = 0;
            e->gflags &= ~0x108;
        }
        e->entity_flags &= ~0x200000;
        break;
    }
    gbl_collide(e);
    RADAR(e);
    LockOn_offer_object_as_target(e);
}

static void gbl_ph_jump(Gbl *e) {                           // 6 (GC 802D8118)
    gbl_refresh_target(e);
    TObjMotion_advance_motion(e);
    gbl_head(e, 0);
    switch (e->phase_step) {
    case 0: {
        e->yoff = 0.0f;
        gbl_gravity(e);
        e->wait_count = 0;
        e->wait_frames = (long)gbl_move[6];   // GC : mot recopié tel quel (0 dans les fiches GC)
        float s = gbl_move[3];
        gbl_motions[6].speed = s < 0.1f ? 0.1f : s;
        e->phase_step = 4;
        e->entity_flags &= 0xF9FFFFFF;
        e->gflags = (e->gflags & ~0x80) | 0x100;
        break;
    }
    case 4:
        if (++e->wait_count >= e->wait_frames) {
            Ent *t = e->target;
            if (t && entity_try_set_destination(e, t->center)) {
                e->phase_step = 1;
                entity_save_position_if_on_floor(e, e->center);
                Vec3f v = e->dest;
                njSubVector(&v, &e->center);
                float d = njSqrt(v.x * v.x + v.z * v.z);
                entity_set_xz_velocity_toward(e, e->move_origin, e->dest, (d - 15.0f) * 0.026923077f);
                SE(e, GSE_JUMP);
                e->yspeed = 12.5f;
                e->motion_index = 5;
                e->entity_flags |= 0x6000000;
                e->spheres->flags &= ~1;
            } else {
                entity_set_velocity_from_angle(e, 0.0f, e->angle_y);
                e->gflags &= ~0x100;
                e->phase = 3;
                e->phase_step = 0;
                e->motion_index = 1;
                e->entity_flags &= 0xF9FBFFFF;
            }
            gbl_floor_dust(e, &e->pos);
        }
        LockOn_offer_object_as_target(e);
        break;
    case 1:
        if (e->motion_frame >= 8.0f) {
            entity_move_with_floor(e);
            e->yoff += e->yspeed;
            e->yspeed -= e->motion_frame < 25.0f ? 0.5f : 1.0989012f;
        }
        if (gbl_motion_end(e)) {
            e->phase_step = 3;
            e->yoff = 0.0f;
            gbl_land_wave(e);
            SE(e, GSE_LAND);
            e->entity_flags &= 0xF9FFFFFF;
            e->spheres->flags |= 1;
            e->gflags &= ~0x10;
            e->motion_index = 6;
            gbl_quake(e);
        }
        break;
    case 3:
        gbl_gravity(e);
        if (gbl_motion_end(e)) {
            e->entity_flags &= ~0x200000;
            entity_set_velocity_from_angle(e, 0.0f, e->angle_y);
            e->gflags &= ~0x100;
            e->phase = 3;
            e->phase_step = 0;
            e->motion_index = 1;
            e->entity_flags &= 0xF9FBFFFF;
        }
        LockOn_offer_object_as_target(e);
        break;
    }
    RADAR(e);
}

static void gbl_ph_guard(Gbl *e) {                          // 7 (GC 802D7D14)
    TObjMotion_advance_motion(e);
    gbl_head(e, 0);
    gbl_gravity(e);
    switch (e->phase_step) {
    case 0:
        e->phase_step = 1;
        entity_apply_gravity_and_land(e, 0.0f, 0);
        if (e->guard_attacker) {
            GblPlayer *p = (GblPlayer *)e->guard_attacker;
            e->gauge = (short)(long)(e->gauge - (float)(p->atp_min + p->atp_max - e->cur_dfp) * 0.2f);
            if (e->gauge < 1) {
                e->gauge = 0;
                e->gflags |= 8;
            }
        }
        e->entity_flags |= 0x4000000;
        SE(e, GSE_GUARD);
        break;
    case 1:
        if (TObjMotion_frame_reached(e, 5.0f))
            e->stun_state = 0x107;
        if (TObjMotion_frame_reached(e, 12.0f)) {
            e->entity_flags &= 0xFBFFFEFF;
            e->gflags &= ~0x20;
            if (gbl_was_missed(e)) {
                e->phase_step = 0;
                e->motion_frame = 0.0f;
            } else
                e->phase_step = 3;
            gbl_stun_level(e);
        }
        break;
    default:
        e->entity_flags &= 0xFBFFFEFF;
        e->gflags &= ~0x20;
        break;
    }
    gbl_collide(e);
    RADAR(e);
    e->entity_flags &= ~0x200000;
}

static void gbl_ph_flinch(Gbl *e) {                         // 8 (GC 802D7A6C)
    TObjMotion_advance_motion(e);
    gbl_head(e, 0);
    switch (e->phase_step) {
    case 0:
        e->phase_step = 1;
        entity_apply_gravity_and_land(e, 0.0f, 0);
        SE(e, GSE_PUNCH);
        break;
    case 1:
        e->velocity.x = e->velocity.z = 0.0f;
        entity_apply_gravity_and_land(e, 0.0f, 0);
        if (e->motion_flags != 8)
            e->phase_step = 3;
        break;
    case 3:
        gbl_gravity(e);
        e->entity_flags &= ~0x600;
        e->spheres->flags &= ~0x8000000;
        e->prev_hp = e->current_hp;
        if (entity_rand_float(e) < e->flinch_jump_chance) {
            e->phase = 6;
            e->phase_step = 0;
            e->motion_index = 4;
            e->gflags |= 0x90;
        }
        break;
    }
    gbl_collide(e);
    RADAR(e);
    LockOn_offer_object_as_target(e);
    e->entity_flags &= ~0x200000;
}

static void gbl_ph_death(Gbl *e) {                          // 9 (GC 802D78D4)
    switch (e->phase_step) {
    case 0:
        e->phase_step = 1;
        e->accum = 0.0f;
        entity_apply_gravity_and_land(e, 0.0f, 0);
        SE(e, GSE_DEATH);
        break;
    case 1:
        TObjMotion_advance_motion(e);
        if (e->motion_ctrl & 0x10) {
            Vec3f p;
            e->phase_step = 4;
            p.x = 0.0f;
            p.y = 0.0f;
            p.z = -10.0f;
            rotate_point_2d(&p.x, &p.z, e->angle_y);
            njAddVector(&p, &e->pos);
            TDeadSpot_create(&p, 10);
            enemy_death_effect_e4_on_floor(&p, 70);
        }
        break;
    case 4:
        e->pos.y -= 0.1f;
        e->accum += 0.1f;
        if (e->accum > 25.0f)
            e->phase_step = 3;
        break;
    case 3:
        e->flags |= 1;
        break;
    }
}

static void gbl_ph_vanish(Gbl *e) {                         // 10 (GC 802D9F38)
    e->entity_flags = (e->entity_flags & ~0x200000) | 0x6040000;
    e->gflags &= 0xFFFFFEF8;
    e->spheres->flags &= ~1;
    TObjMotion_advance_motion(e);
    switch (e->phase_step) {
    case 1:
        if (TObjMotion_frame_reached(e, 8.0f)) {
            e->phase_step = 2;
            gbl_floor_dust(e, &e->pos);
            SE(e, GSE_JUMP);
            ((Fn)e->fade.vt[2 + FADE_SHOW])(&e->fade);
        }
        entity_apply_gravity_and_land(e, 0.0f, 0);
        break;
    case 2:
        if (((FnL)e->fade.vt[2 + FADE_OUT])(&e->fade) == 1)
            e->phase_step = 3;
        else {
            e->yoff += e->yspeed;
            e->yspeed -= 1.0989012f;
        }
        break;
    case 3:
        e->pos = e->spawn_pos;
        gbl_update_center(e);
        e->scale.x = e->scale.y = e->scale.z = 1.0f;
        e->gflags = (e->gflags & 0xFFFF0000) | 1;
        break;
    default:
        e->phase_step = 1;
        e->motion_index = 5;
        e->yoff = 0.0f;
        e->yspeed = 16.483517f;
        entity_apply_gravity_and_land(e, 0.0f, 0);
        break;
    }
    RADAR(e);
}

static void gbl_ph_wander(Gbl *e) {                         // 11 (GC 802DA100)
    TObjMotion_advance_motion(e);
    if (e->target) {
        e->phase = 3;
        e->phase_step = 0;
        e->entity_flags &= ~0x6240000;
        e->gflags = (e->gflags & 0xFFFF0000) | 4;
        e->spheres->flags |= 1;
    } else
        e->gflags &= ~4;
    entity_wander_around_home(e, e->variant_params->speed, 100.0f, 100.0f, e->variant_params->turn);
    entity_update_collision_spheres(e);
    gbl_collide(e);
    e->entity_flags &= ~0x200000;
    gbl_steps_walk(e);
    RADAR(e);
    LockOn_offer_object_as_target(e);
}

// ---- tâche (slot 1) ----------------------------------------------------------------------------
static void gbl_run_task(Gbl *e) {                          // GC 802DACA0
    if (is_edit_mode() == 1)
        return;
    switch (e->phase) {
    case 0: gbl_ph_hidden(e); break;
    case 1: gbl_ph_wait(e); break;
    case 2: gbl_ph_appear(e); break;
    case 3: gbl_ph_chase(e); break;
    case 4: gbl_ph_combo(e); break;
    case 5: gbl_ph_punch(e); break;
    case 6: gbl_ph_jump(e); break;
    case 7: gbl_ph_guard(e); break;
    case 8: gbl_ph_flinch(e); break;
    case 9: gbl_ph_death(e); break;
    case 10: gbl_ph_vanish(e); break;
    case 11: gbl_ph_wander(e); break;
    }
    if (e->target && (e->target->entity_flags & 0x2000800)) {
        e->punch_count = 0;
        e->entity_flags &= ~0x200000;
        e->gflags &= 0xFFFF0000;
        e->target = 0;
    }
    gbl_update_center(e);
    e->spheres->y = e->center.y - e->pos.y;
    e->effect_pos = e->center;
    gbl_stun_update(e);
    e->action_frames += 1.0f;
}

// ---- rendu (slot 2) ----------------------------------------------------------------------------
static void gbl_head_cb(void *node) {                       // nœud 24 : tête (GC 802DA954)
    (void)node;
    if (gbl_node == 24)
        njRotateX(0, gbl_head_draw);
    gbl_node++;
}

static void gbl_draw_faded(Gbl *e, Fade *f, long vis) {
    saved_nj_control_3d_flag = _nj_control_3d_flag_;
    saved_nj_constant_attr_and = _nj_constant_attr_and_;
    saved_nj_constant_attr_or = _nj_constant_attr_or_;
    ((Fn)f->vt[2 + FADE_BEGIN])(f);
    if (vis == 1)
        entity_draw_simple_motion(e);
    else
        entity_draw_easy_motion(e);
    ((Fn)f->vt[2 + FADE_END])(f);
    _nj_constant_attr_and_ = saved_nj_constant_attr_and;
    _nj_constant_attr_or_ = saved_nj_constant_attr_or;
    _nj_control_3d_flag_ = saved_nj_control_3d_flag;
}

static void gbl_render(Gbl *e) {                            // GC 802DA994
    long vis = ((long (*)(void *, float, float, float))VT(e, 12))(e, 300.0f, 600.0f, 30.0f);
    if (!vis) {
        gbl_update_center(e);
        return;
    }
    camera_fade_update(&e->cam_fade);
    long cam = camera_fade_check(&e->cam_fade, &e->center);
    set_entity_cnk_simple_light(e);
    njSetTexture(e->texlist);
    njPushMatrixEx();
    float y = e->pos.y;
    if (e->phase == 2 || e->phase == 6 || e->phase == 10)
        y += e->yoff;
    njTranslate(0, e->pos.x, y, e->pos.z);
    njRotateY(0, e->angle_y);
    njScale(0, e->scale.x, e->scale.y, e->scale.z);
    gbl_node = 0;
    gbl_head_draw = e->head_angle;
    set_object_node_callback(gbl_head_cb);
    enemy_draw_select_render_state();
    switch (e->phase) {
    case 0:
        break;
    case 1:
    case 2:
    case 10:
        if (((FnL)e->fade.vt[2 + FADE_VISIBLE])(&e->fade))
            gbl_draw_faded(e, &e->fade, 1);
        break;
    default:
        if (cam)
            gbl_draw_faded(e, &e->cam_fade, vis);
        else if (vis == 1)
            entity_draw_simple_motion(e);
        else
            entity_draw_easy_motion(e);
        break;
    }
    FUN_8c39ec04();
    set_object_node_callback(0);
    njPopMatrixEx();
    set_area_cnk_light();
    if (!(e->gflags & 1))
        entity_draw_ground_shadow(e, 0);
}

}
