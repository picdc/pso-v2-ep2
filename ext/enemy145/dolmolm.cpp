// Phase 145 (docs/250-ennemi-ep2-1.md) : Dolmolm et Dolmdarl (type 0xDD) de PSO Ep1&2 GameCube sur le DC.
//
// Réécriture DC de TObjEneDolmOlm (GC 803000BC..80302194), d'après le comportement lu dans PsoV3.dol avec
// les noms et les champs DC de l'appariement (pso-v2-ep2/analysis/gc-dc-fields.tsv). Aucun code GC n'est
// recopié : les phases sont écrites avec les fonctions DC de TObjEnePackBase (8C0E3A94, prouvée) et les
// formes de TObjEneBeast / TObjEneDimedian (preuves tests/mwshc/units/TObjEneBeast.cpp, TObjEneDimedian.cpp).
//
// Objet : TObjEnePackBase (0x3C4) + fondu additif (+0x3C4) + traces (+0x3E4) + champs propres ; 0x400 octets.
// Vtable : copie de celle de TObjEneBeast (8C272EB4, 2 + 99 mots) faite au premier chargement, slots
// propres : 0 destructeur, 1 tâche, 2 rendu, 66..68 IA, 89 apparition, 91 traces, 92 effet de mort.
// Les slots 93..98 restent ceux de TObjEneBeast (sons du Booma, mode édition vide) : les sons GC
// (MusyX 0x4003xxxx) n'existent pas sur le DC.
// Phases : 0..9 celles du DC (fonctions de TObjEnePackBase), 10 recul après l'attaque, 11 danse (retient le
// joueur sur place quelques secondes).
// Ressources : BML converti depuis le disque GC (tools/enemy145.py), fichier libre « zone145_dolm.bml » ;
// mouvement (vitesses, rayon et angle de la danse, durée de la retenue) : table ext145_move_table, générée
// au build depuis BattleParamEntry_lab.dat GC (rien dans le dépôt) ; sans elle, valeurs du Gobooma DC et pas
// de danse (move_dc.cpp).
// @flags -O4
#include "include/enemy145.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04;                                       // 8C45C994
extern unsigned long current_floor;                       // 8C45C904
extern unsigned long difficulty;                          // 8C480EC0
extern float _nj_unit_matrix_[16];                        // 8C411000
extern unsigned long _nj_control_3d_flag_;                // 8C58C910
extern unsigned long _nj_constant_attr_and_;              // 8C58C944
extern unsigned long _nj_constant_attr_or_;               // 8C58C948
extern unsigned long saved_nj_control_3d_flag;            // 8C480060
extern unsigned long saved_nj_constant_attr_and;          // 8C480074
extern unsigned long saved_nj_constant_attr_or;           // 8C480078
extern void *TObjEneBeast_vtable[];                       // 8C272EB4
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C58C944 _nj_constant_attr_and_
// @sym 8C58C948 _nj_constant_attr_or_
// @sym 8C272EB4 TObjEneBeast_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);       // 8C122AC8
void THeap_heap_free(THeap *h, void *p);                  // 8C122B3C
void *syMalloc_wrap(unsigned long n);                     // 8C011ECC (malloc9)
void *TObjControl_ctor(void *c, void *parent);            // 8C0130AC
void *TObjEnePackBase_ctor(void *o, void *parent);        // 8C0E3A94
void *TObjEnePackBase_dtor(void *o, short del);           // 8C0E3B78
void *TMaterialFadeAdditive_ctor(Fade *f);                // 8C114B30
void *TMaterialFadeAdditive_dtor(Fade *f, short del);     // 8C114B58
void enemy_fade_start_appear(Fade *f);                    // 8C114B94
void enemy_play_emerge_effect(Vec3f *p);                  // 8C1088C4
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
void TBinModel_release(void *m, long a);                  // 8C03DF84
void *mpt_init(void *t, float a, float b, float step, long channels);   // 8C11926C
void mpt_fill_nodes(void *t, NjObject *o, void *motion, long first, long last);   // 8C119410
Vec3f *mpt_get_frame(void *t, float f);                   // 8C119558
void mpt_dtor(void *t, short del);                        // 8C119324
// @sym 8C11926C mpt_init
// @sym 8C119410 mpt_fill_nodes
// @sym 8C119558 mpt_get_frame
// @sym 8C119324 mpt_dtor
void *battle_param_get_stats(long k);                     // 8C179860
void *battle_param_get_attack_data(long k);               // 8C179874
void *battle_param_get_resist_data(long k);               // 8C179888
Move *battle_param_get_movement_data(long k);             // 8C17989C
// @sym 8C179860 battle_param_get_stats
// @sym 8C179874 battle_param_get_attack_data
// @sym 8C179888 battle_param_get_resist_data
// @sym 8C17989C battle_param_get_movement_data
void TObjMotion_set_motion(void *e, short m);             // 8C01C838
void TObjMotion_advance_motion(void *e);                  // 8C01C5F0
void entity_alloc_collision_spheres(void *e, Sphere *s, long n);   // 8C0523F4
void entity_free_collision_spheres(void *e);              // 8C052480
void TObjEnemy_set_battle_params(void *e, void *s, void *a, void *r);   // 8C0121A0
void entity_register(void *e);                            // 8C054290
void enemy_pack_tree_unlink(void *e);                     // 8C012630
float entity_rand_float(void *e);                         // 8C04ADF8
Obj *TAttackTrace_Polygon_create(unsigned long c1, unsigned long c2);   // 8C108A60
void entity_set_collision_flags(void *e, long i, unsigned long f);      // 8C0545C8
void entity_clear_collision_flags(void *e, long i, unsigned long f);    // 8C0545E8
long entity_test_collision_flags(void *e, long i, unsigned long f);     // 8C0545A4
void entity_apply_gravity_and_land(void *e, float h, Vec3f *land);      // 8C04A798
void entity_collide_with_players_and_enemies(void *e);    // 8C0524DC
void radar_add_marker(Vec3f *pos, long kind, long a, long b);   // 8C103098
long entity_turn_toward_direction(void *e, long speed, Vec3f *v);   // 8C044310
void entity_turn_toward_destination(void *e, long speed); // 8C044284
void entity_set_velocity_from_angle(void *e, float speed, long angle);   // 8C04476C
void entity_move_with_floor(void *e);                     // 8C0447E4
long entity_is_view_blocked(void *e, Vec3f *p);           // 8C044438
long entity_try_set_destination(void *e, Vec3f p);        // 8C044534
long entity_save_position_if_on_floor(void *e, Vec3f p);  // 8C0443FC
float vec3_dist_sq_xz(Vec3f *a, Vec3f *b);               // 8C0C57C4
long angle_diff_abs(long a, long b);                      // 8C0C5658
float atan2f(float y, float x);                           // 8C130718
float fabsf(float x);                                     // 8C12CAF8
Obj *get_player_by_id(unsigned long id);                  // 8C021EF8
Obj *get_enemy_by_id(unsigned long id);                   // 8C012A14
long player_send_impose_hold(Obj *p, Vec3f *pos, long frames, float r);   // 8C02671C
void LockOn_offer_object_as_target(void *e);              // 8C027090
long is_edit_mode(void);                                  // 8C03D67C
void snd_play_se_at_pos(long se, Vec3f *pos, long a, long b);   // 8C05FF54
void enemy_death_effect_e5_on_floor(Vec3f *p, long a);    // 8C10875C
void TDeadSpot_create_type1_medium(Vec3f *p, long a);     // 8C10859C
void pack_enemy_update_near_target_flag(void *e);         // 8C0E5360
void pack_enemy_select_speed_by_distance(void *e);        // 8C0E5444
void pb_update_idle(void *e);                             // 8C0E404C
void pb_update_move(void *e);                             // 8C0E4708
void pb_update_chase(void *e);                            // 8C0E4930
void pb_update_flee(void *e);                             // 8C0E4B30
void pb_update_attack(void *e);                           // 8C0E4DD8
void pb_update_state6(void *e);                           // 8C0E4FA0
void pb_update_hit(void *e);                              // 8C0E4FD4
void pb_update_death(void *e);                            // 8C0E5224
// @sym 8C0E404C pb_update_idle
// @sym 8C0E4708 pb_update_move
// @sym 8C0E4930 pb_update_chase
// @sym 8C0E4B30 pb_update_flee
// @sym 8C0E4DD8 pb_update_attack
// @sym 8C0E4FA0 pb_update_state6
// @sym 8C0E4FD4 pb_update_hit
// @sym 8C0E5224 pb_update_death
void njPushMatrix(void *m);                               // 8C397D24
void njPushMatrixEx(void);                                // 8C397DA8
void njPopMatrixEx(void);                                 // 8C397C50
void njUnitMatrix(void *m);                               // 8C388504
void njTranslate(void *m, float x, float y, float z);     // 8C38F8FC
void njTranslateEx(Vec3f *v);                             // 8C38F980
void njRotateY(void *m, long a);                          // 8C38AED0
void njCalcVector(void *m, Vec3f *v, Vec3f *out);         // 8C3CB2CC
void njCalcPoints(void *m, Vec3f *v, Vec3f *out, long n); // 8C3CB21C
void njAddVector(Vec3f *a, Vec3f *b);                     // 8C3CAEA0
void njSubVector(Vec3f *a, Vec3f *b);                     // 8C38C630
void njSetTexture(void *texlist);                         // 8C38F718
void njCnkSimpleDrawObject(NjObject *o);                  // 8C3B7656
// @sym 8C397D24 njPushMatrix
// @sym 8C397DA8 njPushMatrixEx
// @sym 8C397C50 njPopMatrixEx
// @sym 8C388504 njUnitMatrix
// @sym 8C38F8FC njTranslate
// @sym 8C38F980 njTranslateEx
// @sym 8C38AED0 njRotateY
// @sym 8C3CB2CC njCalcVector
// @sym 8C3CB21C njCalcPoints
// @sym 8C3CAEA0 njAddVector
// @sym 8C38C630 njSubVector
// @sym 8C38F718 njSetTexture
// @sym 8C3B7656 njCnkSimpleDrawObject
void set_entity_cnk_simple_light(void *e);                // 8C013C58
void set_area_cnk_light(void);                            // 8C013E74
void enemy_draw_select_render_state(void);                // 8C108AC4
void entity_draw_simple_motion(void *e);                  // 8C01CC90
void entity_draw_easy_motion(void *e);                    // 8C01CD20
void entity_draw_ground_shadow(void *e, Vec3f *s);        // 8C04AD3C
void FUN_8c39ec04(void);                                  // 8C39EC04
// @sym 8C39EC04 FUN_8c39ec04
// @sym 8C130718 atan2f
// @sym 8C12CAF8 fabsf

// GC : mouvement par difficulté puis variante (4 x 2 entrées de 12 mots) ; 0 sans table (move_dc.cpp)
extern const unsigned long *const ext145_move_table;

// ---- données propres ---------------------------------------------------------------------------
static const char dolm_name[] = "TObjEneDolmOlm";
static const char dolm_bml_name[] = "zone145_dolm.bml";
static const char *const dolm_model_names[2] = { "abgc01_wola_body.nj", "abgc01l_wola_body.nj" };
static const char *const dolm_motion_names[9] = {
    "atack_l", "atack_r", "damage", "dead", "odori", "wait", "wait2", "wake", "walk" };
struct BmlDesc { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
static const BmlDesc dolm_bml = { dolm_bml_name, dolm_model_names, dolm_motion_names, 2, 9 };

// motions du BML (ordre alphabétique) : 0 attaque g., 1 attaque d., 2 dégât, 3 mort, 4 danse, 5 attente,
// 6 attente 2, 7 réveil, 8 marche. Index DC de TObjEnePackBase : 0 repos, 1 attente 2, 2 marche, 3/4 attaques,
// 5 fuite, 6 dégât, 7 réveil, 8/9 mort, 10 chef, 11 apparition, 12 danse (GC).
// drapeaux : 1 boucle, 4 attaque, 8 dégât, 0x10 mort, 0x20 une fois.
static MotionDef dolm_motions[13] = {
    { 1, 5, 0.8f, 0x01 }, { 1, 6, 0.6f, 0x20 }, { 0x20001, 8, 0.8f, 0x01 }, { 2, 0, 0.8f, 0x04 },
    { 2, 1, 0.8f, 0x04 }, { 1, 8, 0.8f, 0x01 }, { 2, 2, 0.8f, 0x08 }, { 2, 7, 0.8f, 0x20 },
    { 3, 3, 0.7f, 0x10 }, { 3, 3, 0.7f, 0x10 }, { 2, 5, 0.8f, 0x20 }, { 1, 5, 0.8f, 0x20 },
    { 2, 4, 0.8f, 0x04 },
};
static Sphere dolm_spheres[2] = {
    { 0.0f, 12.5f, 0.0f, 8.0f, 0, 0, 0x10003, { 0, 0, 0, 0 } },
    { 0.0f, 12.5f, 0.0f, 8.0f, 0, 0, 0x10003, { 0, 0, 0, 0 } },
};
static PackParams dolm_params[2] = {
    { 225.0f, 0.75f, 0x400, 0, 0x1E, 0x10000, 0 },
    { 300.0f, 1.0f, 0x400, 0, 0x1E, 0x10000, 0 },
};
// BattleParam DC : famille du Booma (TObjEneBeast 8C0E58E8) ; Dolmolm = Gobooma, Dolmdarl = Gigobooma.
// Modifiables avant le chargement : la phase 230 (ext/zone230) y met les entrées GC de l'épisode II.
long ext145_bp_stats[2] = { 76, 77 };
long ext145_bp_attack[2] = { 79, 80 };
long ext145_bp_resist[2] = { 75, 76 };
long ext145_bp_move[2] = { 75, 76 };
static const long dolm_drop_rt[2] = { 0x40, 0x41 };                     // GC (phase 202 : tables Ep2)
static const unsigned long dolm_trace_color[2] = { 0xFFDE20BD, 0xFFCDDE62 };

static BinModel *dolm_model;
static void *dolm_points_l, *dolm_points_r;     // traces : attaque gauche (nœuds 0x1C-0x1D), droite (0x14-0x15)
static void *dolm_stats[2], *dolm_attack[2], *dolm_resist[2];
static Move *dolm_move[2];
static void *dolm_vt[2 + 99];

void *dolm_dtor(Dolm *e, short del);
void dolm_run_task(Dolm *e);
void dolm_render(Dolm *e);
void dolm_ai_idle(Dolm *e);
void dolm_ai_move(Dolm *e);
void dolm_ai_attack(Dolm *e);
void dolm_update_appear(Dolm *e);
void dolm_update_attack_trace(Dolm *e);
void dolm_spawn_death_effect(Dolm *e);

// ---- chargement --------------------------------------------------------------------------------
void ext145_dolm_load_assets(void) {
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m)
        TBinModel_load_bml(m, 1, &dolm_bml, 0, 0, 0);
    dolm_model = m;
    if (m && (m->entry == 0 || m->motion == 0 || m->entry[0].object == 0 || m->entry[1].object == 0)) {
        TBinModel_release(m, 1);                  // fichier absent ou illisible : pas de Dolmolm
        dolm_model = 0;
    }
    if (dolm_model == 0)
        return;
    dolm_points_l = syMalloc_wrap(0x18);
    if (dolm_points_l)
        mpt_init(dolm_points_l, 0.0f, 20.0f, 0.8f, 2);
    dolm_points_r = syMalloc_wrap(0x18);
    if (dolm_points_r)
        mpt_init(dolm_points_r, 0.0f, 20.0f, 0.8f, 2);
    for (long k = 0; k < 2; k++) {
        dolm_stats[k] = battle_param_get_stats(ext145_bp_stats[k]);
        dolm_attack[k] = battle_param_get_attack_data(ext145_bp_attack[k]);
        dolm_resist[k] = battle_param_get_resist_data(ext145_bp_resist[k]);
        if (ext145_move_table) {
            unsigned long d = difficulty;
            if (d > 3)
                d = 0;
            dolm_move[k] = (Move *)(ext145_move_table + (d * 2 + k) * 12);
        } else
            dolm_move[k] = battle_param_get_movement_data(ext145_bp_move[k]);
    }
    for (long i = 0; i < 2 + 99; i++)
        dolm_vt[i] = TObjEneBeast_vtable[i];
    dolm_vt[2 + 0] = (void *)dolm_dtor;
    dolm_vt[2 + 1] = (void *)dolm_run_task;
    dolm_vt[2 + 2] = (void *)dolm_render;
    dolm_vt[2 + 66] = (void *)dolm_ai_idle;
    dolm_vt[2 + 67] = (void *)dolm_ai_move;
    dolm_vt[2 + 68] = (void *)dolm_ai_attack;
    dolm_vt[2 + 89] = (void *)dolm_update_appear;
    dolm_vt[2 + 91] = (void *)dolm_update_attack_trace;
    dolm_vt[2 + 92] = (void *)dolm_spawn_death_effect;
}

void ext145_dolm_release_assets(void) {
    if (dolm_points_r) {
        mpt_dtor(dolm_points_r, 1);
        dolm_points_r = 0;
    }
    if (dolm_points_l) {
        mpt_dtor(dolm_points_l, 1);
        dolm_points_l = 0;
    }
    if (dolm_model) {
        TBinModel_release(dolm_model, 1);
        dolm_model = 0;
    }
}

// ---- création ----------------------------------------------------------------------------------
static void dolm_clear_engage(Dolm *e) {
    e->game_flags &= ~0x04040000;
    entity_clear_collision_flags(e, 0, 0x14000000);
}

static void dolm_ctor(Dolm *e, void *ctrl, void *rec) {
    TObjEnePackBase_ctor(e, ctrl);
    e->vt = dolm_vt;
    TMaterialFadeAdditive_ctor(&e->fade);
    e->name = dolm_name;
    e->size = sizeof(Dolm);
    ((void (*)(void *, void *))VT(e, 88))(e, rec);           // init_from_record
    e->prev_pos = e->pos;
    e->move_origin = e->pos;
    e->dest = e->pos;
    // variante : param6 < 1 Dolmolm, sinon Dolmdarl (GC 80300520)
    long k;
    if (e->entry_param6 < 1) {
        e->variant = 0;
        k = 0;
    } else {
        e->variant = 2;
        k = 1;
    }
    e->entry_param6 = k;
    e->drop_rt_index = dolm_drop_rt[k];
    e->model = dolm_model->entry[k].object;
    e->texlist = dolm_model->entry[k].texlist;
    void *atk_l = dolm_model->motion[dolm_motions[3].bml].motion;
    void *atk_r = dolm_model->motion[dolm_motions[4].bml].motion;
    if (dolm_points_l && atk_l)
        mpt_fill_nodes(dolm_points_l, e->model, atk_l, 0x1C, 0x1D);
    if (dolm_points_r && atk_r)
        mpt_fill_nodes(dolm_points_r, e->model, atk_r, 0x14, 0x15);
    e->back_chance = e->entry_param3 + 0.3f;
    e->grab_chance = e->entry_param4 + 0.3f;
    e->motion_table = dolm_motions;
    e->motion_list = dolm_model->motion;
    e->motion_index = 0;
    TObjMotion_set_motion(e, e->motion_index);
    entity_alloc_collision_spheres(e, &dolm_spheres[k], 1);
    TObjEnemy_set_battle_params(e, dolm_stats[k], dolm_attack[k], dolm_resist[k]);
    e->params = &dolm_params[k];
    e->prev_hp = e->current_hp;
    e->center = e->pos;
    e->center.y += 20.0f;
    e->effect_pos = e->center;
    entity_register(e);
    e->dest_move_frames = (long)(entity_rand_float(e) * 360.0f * 65536.0f / 360.0f);
    e->idle_wait_frames = 15;
    e->phase_timer = e->idle_wait_frames;
    e->phase_step = 0;
    e->provoked_frames = 0;
    e->f_0392 = 0;
    e->has_group_parent = 0;
    e->group_child_count = 0;
    e->back_dist = 0.0f;
    e->attribute_flags |= 2;                                  // A.Beast
    e->game_flags |= 0x40000;
    ((Fn)e->fade.vt[2 + 3])(&e->fade);                        // caché jusqu'à l'apparition
    e->appear_pending = 1;
    e->traces[0] = TAttackTrace_Polygon_create(0xA0303030, dolm_trace_color[k]);
    e->traces[1] = TAttackTrace_Polygon_create(0xA0303030, dolm_trace_color[k]);
    e->move = dolm_move[k];
    e->move_step = e->move->step;
    e->motion_speed_normal = e->move->motion_speed;
    e->move_step_alt = e->move->step_alt;
    e->motion_speed_alt = e->move->motion_speed_alt;
    e->motion_index = 1;
}

void *ext145_dolm_create(void *rec) {
    if (dolm_model == 0)
        return 0;
    void *ctrl = THeap_heap_alloc(obj_heap, 0x24);
    if (ctrl)
        TObjControl_ctor(ctrl, tl_04);
    Dolm *e = (Dolm *)THeap_heap_alloc(obj_heap, sizeof(Dolm));
    if (e)
        dolm_ctor(e, ctrl, rec);
    return e;
}

void *dolm_dtor(Dolm *e, short del) {
    if (e) {
        e->vt = dolm_vt;
        for (long i = 0; i < 2; i++) {
            if (e->traces[i]) {
                e->traces[i]->flags |= 1;
                e->traces[i] = 0;
            }
        }
        enemy_pack_tree_unlink(e);
        entity_free_collision_spheres(e);
        TMaterialFadeAdditive_dtor(&e->fade, -1);
        TObjEnePackBase_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

// ---- cible -------------------------------------------------------------------------------------
static Obj *dolm_player_on_floor(Dolm *e) {
    if (e->target_id >= 0x1000)
        return 0;
    Obj *p = get_player_by_id(e->target_id);
    if (p && p->floor == current_floor)
        return p;
    return 0;
}

static long dolm_angle_to(Dolm *e, Vec3f *p) {
    Vec3f d = *p;
    njSubVector(&d, &e->center);
    return angle_diff_abs(e->angle_y, (long)(atan2f(d.x, d.z) * 65536.0f / 6.283184f));
}

// ---- IA (slots 66..68) -------------------------------------------------------------------------
static void dolm_wake(Dolm *e) {
    e->phase_step = 0;
    if (e->group_child == 0) {
        e->phase = 3;
        e->motion_index = 7;
    } else {
        e->phase = 2;
        e->motion_index = 10;
    }
    dolm_clear_engage(e);
}

void dolm_ai_idle(Dolm *e) {
    switch (e->phase) {
    case 1:
        if (e->appear_pending) {
            e->phase = 0;
            e->phase_step = 0;
        }
        break;
    case 0:
        if (e->phase_step == 2 && e->appear_pending)
            e->phase_step = 0;
        break;
    case 10:
        break;
    default:
        e->phase = e->appear_pending ? 0 : 1;
        e->phase_step = 0;
        e->motion_index = 1;
        e->game_flags |= 0x04040000;
        entity_set_collision_flags(e, 0, 0x14000000);
        break;
    }
}

void dolm_ai_move(Dolm *e) {
    if (e->game_flags & 0x1000)
        e->phase = 4;
    switch (e->phase) {
    case 4:
        e->motion_index = 5;
        break;
    case 1:
        dolm_wake(e);
        break;
    case 2:
    case 3:
    case 10:
        break;
    default:
        e->phase = 3;
        e->phase_step = 1;
        e->motion_index = 2;
        dolm_clear_engage(e);
        break;
    }
}

void dolm_ai_attack(Dolm *e) {
    switch (e->phase) {
    case 0:
    case 2:
    case 10:
    case 11:
        return;
    case 1:
        dolm_wake(e);
        return;
    }
    long grab = 0;
    float dy = 20.0f;
    if (e->target_id < 0x1000) {
        Obj *p = get_player_by_id(e->target_id);
        if (p) {
            float d = vec3_dist_sq_xz(&p->pos, &e->pos);
            float r = e->move->grab_radius;
            dy = fabsf(p->pos.y - e->pos.y);
            if (p->floor == current_floor && d < r * r && entity_rand_float(e) < e->grab_chance)
                grab = 1;
        }
    } else if (e->target_id < 0x4000) {
        Obj *t = get_enemy_by_id(e->target_id);
        if (t)
            dy = fabsf(t->pos.y - e->pos.y);
    }
    if (grab) {
        e->phase = 11;
        e->phase_step = 0;
        e->game_flags |= 0x200000;
        dolm_clear_engage(e);
    } else if (dy < 20.0f) {
        e->phase = 5;
        e->phase_step = 1;
        e->motion_index = entity_rand_float(e) <= 0.5f ? 4 : 3;
        e->game_flags |= 0x200000;
        dolm_clear_engage(e);
    }
}

// ---- phase 10 : recul après l'attaque (GC 80301014) --------------------------------------------
static void dolm_update_back(Dolm *e) {
    switch (e->phase_step) {
    case 0:
        entity_apply_gravity_and_land(e, 0.0f, 0);
        TObjMotion_advance_motion(e);
        e->phase_step = 1;
        e->motion_index = 2;
        e->back_dist = 0.0f;
        e->motion_speed *= 2.0f;
        ((Fn)VT(e, 93))(e);                                     // son de pas
        break;
    case 2:
        e->phase = 3;
        e->motion_index = 2;
        dolm_clear_engage(e);
        pack_enemy_update_near_target_flag(e);
        pack_enemy_select_speed_by_distance(e);
        break;
    default: {
        Obj *t = e->target;
        if (t == 0) {
            e->phase_step = 2;
            break;
        }
        Vec3f p;
        if (entity_test_collision_flags(e, 0, 0x600000)) {
            if ((float)e->blocked_frames++ < 60.0f)
                p = e->spawn_pos;
            else
                p = t->center;
        } else {
            e->blocked_frames = 0;
            p = t->center;
        }
        TObjMotion_advance_motion(e);
        if (vec3_dist_sq_xz(&e->dest, &e->pos) < 0.00001f || ((long (*)(void *, long))VT(e, 20))(e, 30)) {   // is_my_update_frame
            if (entity_try_set_destination(e, p))
                entity_save_position_if_on_floor(e, e->center);
        }
        float speed = e->return_step * 4.0f;
        long back = e->angle_y + 0x8000;
        Vec3f probe;
        probe.x = 0.0f;
        probe.y = 0.0f;
        probe.z = speed * 2.0f + e->spheres->radius;
        njPushMatrix(_nj_unit_matrix_);
        njRotateY(0, back);
        njCalcVector(0, &probe, &probe);
        njPopMatrixEx();
        njAddVector(&probe, &e->center);
        if (entity_is_view_blocked(e, &probe)) {
            e->phase_step = 2;
            break;
        }
        entity_turn_toward_destination(e, e->params->turn_speed);
        entity_set_velocity_from_angle(e, speed, e->angle_y + 0x8000);
        entity_move_with_floor(e);
        e->back_dist += speed;
        if (e->back_dist >= 50.0f)
            e->phase_step = 2;
        float d = vec3_dist_sq_xz(&t->center, &e->pos);
        float reach = e->bp_attack->distance_x;
        for (long i = 0; i < t->sphere_count; i++) {
            float r = t->spheres[i].radius + reach;
            if (r * r < d) {
                e->phase_step = 2;
                break;
            }
        }
        break;
    }
    }
    entity_collide_with_players_and_enemies(e);
    radar_add_marker(&e->pos, -0x5DB4, 1, 0);
    e->game_flags &= ~0x200000;
}

// ---- phase 11 : danse, retient le joueur (GC 80300B54) -----------------------------------------
static void dolm_update_grab(Dolm *e) {
    Obj *p = 0;
    if (e->target_id < 0x1000) {
        p = get_player_by_id(e->target_id);
        if (p) {
            float r = e->move->grab_radius;
            if (!(p->floor == current_floor && vec3_dist_sq_xz(&p->pos, &e->pos) < r * r))
                p = 0;
        }
    } else
        e->target_id = 0xFFFF;
    e->target = p;
    e->game_flags &= ~0x04040000;
    TObjMotion_advance_motion(e);
    switch (e->phase_step) {
    case 0:
        if (p == 0 || p->entity_id >= 0x1000) {
            e->game_flags &= ~0x200000;
            e->phase_step = 2;
            e->motion_index = 2;
        } else if (p->player_flags & 1) {                     // déjà retenu : attaque ordinaire
            if (fabsf(p->pos.y - e->pos.y) >= 20.0f) {
                e->phase = 3;
                e->phase_step = 1;
                e->motion_index = 2;
                e->game_flags &= ~0x200000;
                dolm_clear_engage(e);
            } else {
                e->phase = 5;
                e->phase_step = 1;
                e->motion_index = entity_rand_float(e) <= 0.5f ? 4 : 3;
            }
        } else
            e->phase_step = 1;
        entity_apply_gravity_and_land(e, 0.0f, 0);
        break;
    case 1:
        if (p == 0) {
            e->phase_step = 2;
            e->motion_index = 2;
        } else {
            Vec3f d = p->center;
            njSubVector(&d, &e->center);
            if (entity_turn_toward_direction(e, e->params->turn_speed, &d) < e->move->grab_angle) {
                e->phase_step = 3;
                e->motion_index = 12;
                ((Fn)VT(e, 94))(e);                             // son d'attaque
            }
        }
        entity_apply_gravity_and_land(e, 0.0f, 0);
        break;
    case 2:
        entity_apply_gravity_and_land(e, 0.0f, 0);
        e->game_flags &= ~0x200000;
        e->phase = 3;
        e->phase_step = 1;
        e->motion_index = 2;
        dolm_clear_engage(e);
        break;
    default:
        entity_apply_gravity_and_land(e, 0.0f, 0);
        if (p) {
            float r = e->move->grab_radius;
            if (dolm_angle_to(e, &p->center) < e->move->grab_angle
                && vec3_dist_sq_xz(&p->pos, &e->pos) < r * r
                && !(p->game_flags & 0x4000000) && !(p->game_flags & 0x800) && !(p->flags & 1)
                && !(p->player_flags & 1))
                player_send_impose_hold(p, &p->pos, e->move->hold_seconds * 30, 0.0f);
        }
        if (e->motion_flags != 4) {
            e->phase_step = 2;
            e->motion_index = 2;
        }
        break;
    }
    entity_collide_with_players_and_enemies(e);
    radar_add_marker(&e->pos, -0x5DB4, 1, 0);
}

// ---- tâche (slot 1) ----------------------------------------------------------------------------
void dolm_run_task(Dolm *e) {
    if (is_edit_mode() == 1) {
        ((Fn)VT(e, 98))(e);
        return;
    }
    // GC : l'attaque, une fois son délai écoulé, tire le recul à chaque image (slot 98 GC)
    long roll = e->phase == 5 && e->phase_step == 2 && e->phase_timer == 0;
    switch (e->phase) {
    case 0: ((Fn)VT(e, 89))(e); break;
    case 1: pb_update_idle(e); break;
    case 2: pb_update_move(e); break;
    case 3: pb_update_chase(e); break;
    case 4: pb_update_flee(e); break;
    case 5: pb_update_attack(e); break;
    case 6: pb_update_state6(e); break;
    case 7: pb_update_hit(e); break;
    case 8: pb_update_death(e); break;
    case 9: ((Fn)VT(e, 90))(e); break;
    case 10: dolm_update_back(e); break;
    case 11: dolm_update_grab(e); break;
    }
    if (roll && e->phase == 5 && entity_rand_float(e) < e->back_chance) {
        e->phase = 10;
        e->phase_step = 0;
    }
    e->center = e->pos;
    e->center.y += 20.0f;
    e->effect_pos = e->center;
    LockOn_offer_object_as_target(e);
    e->action_frames += 1.0f;
}

// ---- apparition (slot 89), traces (91), mort (92) ----------------------------------------------
void dolm_update_appear(Dolm *e) {
    TObjMotion_advance_motion(e);
    switch (e->phase_step) {
    case 1:
        if (((FnL)e->fade.vt[2 + 5])(&e->fade) == 1) {       // fade_in
            e->phase_step = 2;
            e->appear_pending = 0;
        }
        break;
    case 2:
        e->phase = 1;
        e->phase_step = 0;
        break;
    default:
        if (e->appear_pending == 0)
            e->phase_step = 2;
        else {
            enemy_fade_start_appear(&e->fade);
            enemy_play_emerge_effect(&e->pos);
            e->phase_step = 1;
        }
        break;
    }
}

void dolm_update_attack_trace(Dolm *e) {
    if (!(e->motion_frame < 12.0f))
        return;
    Vec3f *pts;
    long k;
    switch (e->motion_index) {
    case 3:
        pts = dolm_points_l ? mpt_get_frame(dolm_points_l, e->motion_frame) : 0;
        k = 0;
        break;
    case 4:
        pts = dolm_points_r ? mpt_get_frame(dolm_points_r, e->motion_frame) : 0;
        k = 1;
        break;
    default:
        pts = 0;
        k = 0;
        break;
    }
    if (pts) {
        Vec3f out[2];
        njPushMatrixEx();
        njUnitMatrix(0);
        njTranslateEx(&e->pos);
        njRotateY(0, e->angle_y);
        njCalcPoints(0, pts, out, 2);
        njPopMatrixEx();
        if (e->traces[k])
            ((void (*)(void *, Vec3f *, Vec3f *))VT(e->traces[k], 5))(e->traces[k], &out[0], &out[1]);
    }
}

void dolm_spawn_death_effect(Dolm *e) {
    Vec3f v;
    v.x = 0.0f;
    v.y = 10.0f;
    v.z = e->stats ? e->stats->height * 0.5f : 10.0f;
    njPushMatrix(_nj_unit_matrix_);
    njRotateY(0, e->angle_y);
    njCalcVector(0, &v, &v);
    njPopMatrixEx();
    njAddVector(&v, &e->pos);
    enemy_death_effect_e5_on_floor(&v, 0x23);
    TDeadSpot_create_type1_medium(&v, 15);
}

// ---- rendu (slot 2) ----------------------------------------------------------------------------
static short *dolm_glow_word(Dolm *e) {
    // GC : un mot de la liste de polygones d'un nœud masqué à 0xFF au repos et à la mort (comme Dimenian)
    NjObject *o = e->model;
    if (o == 0 || o->child == 0 || o->child->sibling == 0 || o->child->sibling->model == 0
        || o->child->sibling->model->plist == 0)
        return 0;
    return &o->child->sibling->model->plist[3];
}

void dolm_render(Dolm *e) {
    long vis = ((long (*)(void *, float, float, float))VT(e, 12))(e, 200.0f, 400.0f, 30.0f);
    if (vis == 0)
        return;
    set_entity_cnk_simple_light(e);
    njSetTexture(e->texlist);
    njPushMatrixEx();
    njTranslate(0, 0.0f, e->sink_offset, 0.0f);
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    if (is_edit_mode() == 1)
        njCnkSimpleDrawObject(e->model);
    else {
        long rest = e->phase == 0 || e->phase == 1 || e->phase == 8 || e->phase == 9;
        short *w = rest ? dolm_glow_word(e) : 0;
        short saved = 0;
        if (w) {
            saved = *w;
            *w = saved & 0xFF;
        }
        enemy_draw_select_render_state();
        if (e->appear_pending == 1) {
            if (((FnL)e->fade.vt[2 + 8])(&e->fade)) {        // is_visible
                saved_nj_control_3d_flag = _nj_control_3d_flag_;
                saved_nj_constant_attr_and = _nj_constant_attr_and_;
                saved_nj_constant_attr_or = _nj_constant_attr_or_;
                ((Fn)e->fade.vt[2 + 6])(&e->fade);             // begin_material
                entity_draw_simple_motion(e);
                ((Fn)e->fade.vt[2 + 7])(&e->fade);             // end_material
                _nj_constant_attr_and_ = saved_nj_constant_attr_and;
                _nj_constant_attr_or_ = saved_nj_constant_attr_or;
                _nj_control_3d_flag_ = saved_nj_control_3d_flag;
            }
        } else if (vis == 1)
            entity_draw_simple_motion(e);
        else
            entity_draw_easy_motion(e);
        FUN_8c39ec04();
        if (w)
            *w = saved;
    }
    njPopMatrixEx();
    set_area_cnk_light();
    if (!(e->phase == 0 || e->phase == 1 || e->phase == 8 || e->phase == 9)) {
        Vec3f sz;
        sz.x = 1.5f;
        sz.y = 1.0f;
        sz.z = 2.0f;
        entity_draw_ground_shadow(e, &sz);
    }
}

// ---- tables de la zone 16 (Spaceship, étages 0x10 de la quête) -----------------------------------
// Contenu d'origine (8C2FA228, 8C2FA854) suivi du Dolmolm ; le manifeste remplace les pointeurs de
// enemy_create_tables[16] (8C2FA348) et de la table des ressources (8C2FA934).
struct CreateEntry { unsigned long type; void *(*create)(void *); float distance; unsigned long children; };
struct AssetEntry { void (*load)(void); void (*release)(void); };
void *TObjEneMoja_create(void *rec);                      // 8C038A7C
void *TObjEneShark_create(void *rec);                     // 8C03794C
void *TObjGrass_create(void *rec);                        // 8C04D054
void *TObjEneMe3ShinowaReal_create(void *rec);            // 8C0D4B24
void *TObjEneSaver_create(void *rec);                     // 8C0BCFC0
void *TObjEneDf2Bringer_create(void *rec);                // 8C0F4BE8
void enemy_common_load_assets(void);                      // 8C1083A0
void enemy_common_release_assets(void);                   // 8C1083EC
void attack_probe_create(void);                           // 8C059EB8
void attack_probe_release(void);                          // 8C059EF8
void TObjEneMoja_load_assets(void);                       // 8C0387FC
void TObjEneMoja_release_assets(void);                    // 8C0389FC
void TObjGrass_load_assets(void);                         // 8C04CE34
void TObjGrass_release_assets(void);                      // 8C04CFF8
void TObjCGrass_load_assets(void);                        // 8C0548A8
void TObjCGrass_release_assets(void);                     // 8C054910
void TObjEneShark_load_assets(void);                      // 8C03769C
void TObjEneShark_release_assets(void);                   // 8C0378B8
void TObjEneMe3Shinowa_load_assets(void);                 // 8C0D46F4
void TObjEneMe3Shinowa_release_assets(void);              // 8C0D4B30
void TObjEneSaver_load_assets(void);                      // 8C0BCD04
void TObjEneSaver_release_assets(void);                   // 8C0BCF50
void TObjEneDf2Bringer_load_assets(void);                 // 8C0F491C
void TObjEneDf2Bringer_release_assets(void);              // 8C0F4C2C

CreateEntry ext145_create_ship[8] = {
    { 0x40, TObjEneMoja_create, 250000.0f, 0 },
    { 0x63, TObjEneShark_create, 250000.0f, 0 },
    { 0x60, TObjGrass_create, 250000.0f, 0 },
    { 0x82, TObjEneMe3ShinowaReal_create, 250000.0f, 4 },
    { 0xA0, TObjEneSaver_create, 250000.0f, 0 },
    { 0xA4, TObjEneDf2Bringer_create, 250000.0f, 0 },
    { 0xDD, ext145_dolm_create, 250000.0f, 0 },
    { 0xFFFF, 0, 250000.0f, 0 },
};
AssetEntry ext145_assets_ship[11] = {
    { enemy_common_load_assets, enemy_common_release_assets },
    { attack_probe_create, attack_probe_release },
    { TObjEneMoja_load_assets, TObjEneMoja_release_assets },
    { TObjGrass_load_assets, TObjGrass_release_assets },
    { TObjCGrass_load_assets, TObjCGrass_release_assets },
    { TObjEneShark_load_assets, TObjEneShark_release_assets },
    { TObjEneMe3Shinowa_load_assets, TObjEneMe3Shinowa_release_assets },
    { TObjEneSaver_load_assets, TObjEneSaver_release_assets },
    { TObjEneDf2Bringer_load_assets, TObjEneDf2Bringer_release_assets },
    { ext145_dolm_load_assets, ext145_dolm_release_assets },
    { 0, 0 },
};

}
