// Phase 154, lot B (docs/dc/256b-merillia-gee-berill.md) : Merillia et Meriltas (type 0xD5) de PSO Ep1&2 GameCube
// sur le DC.
//
// Réécriture DC de TObjEneMerillLia (GC 800D4D38..800D72D8, vtable 80494A38, objet 0x3DC) d'après le
// comportement lu dans PsoV3.dol, avec les noms et les champs DC de l'appariement (analysis/gc-dc-fields.tsv).
// Aucun code GC n'est recopié : les phases de la base appellent les fonctions DC de TObjEnePackBase (8C0E3A94,
// prouvée) ; les phases propres sont écrites avec les fonctions DC du jeu.
//
// Parent : TObjEnePackBase, comme sur GC (vtable GC 80493760) et comme le Dolmolm (phase 145).
// Objet : TObjEnePackBase (0x3C4) + fondu additif (+0x3C4) + champs propres ; 0x400 octets.
// Vtable : copie de celle de TObjEnePackBase (8C272D20, 2 + 99 mots) au premier chargement ; slots propres :
// 0 destructeur, 1 tâche, 2 rendu, 13 nom, 66..68 IA, 89 sortie de terre, 92 effet de mort, 94..97 sons.
// Slots GC -> DC : 56..58 -> 66..68 ; 81..90 (une phase chacun) -> phase 0 = slot 89, 9 = slot 90, les autres par
// les fonctions DC non virtuelles pb_update_* ; 92..97 -> 92..97 ; 99 (édition) -> 98. Les slots 91 (traces)
// et 93 (son de pas) restent ceux, vides, de TObjEnePackBase (la GC ne les redéfinit pas).
// Phases : 0 sortie de terre, 1..9 base (1 et 7 adaptées), 4 fuite propre, 10 tir de spores, 11 s'enfouit,
// 12 enfouie (guette un joueur), 13 apparition initiale en fondu.
// Spores : objet propre dérivé de TTecTargetPointBase (comme TTecKafun GC) : zone de rayon 20 au point de la
// bouche, coup {0, puissance} puis poison {15, puissance} sur chaque joueur touché (receive_attack, slot 25).
//
// Ressources : BML converti depuis le disque GC (tools/dc/enemy154b.py), fichier libre « zone154b_meril.bml ».
// @bml154b bm_ene_re8_merill_lia.bml zone154b_meril.bml
// Sons (ids DC EXT154B_SE_MERIL + 0..4, jeu GC 12) : attaque, coup reçu / sortie, mort, s'enfouir, spores.
// Le son GC 0x3B205 (début de fuite, slot 97) n'a pas de place : le slot 97 rejoue +1 (0x3B201).
// @se154b 0x0003AB02 0x0003B201 0x0003AD00 0x0003B206 0x0003AD04
// @flags -O4
#include "include/enemy154b.h"
#include "include/merillia.h"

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
extern char *node_matrix_buffer;                          // 8C42D664 (matrices 4 x 4 des nœuds)
extern void *TObjEnePackBase_vtable[];                    // 8C272D20
extern void *TTecTargetPointBase_vtable[];                // 8C271314
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C58C944 _nj_constant_attr_and_
// @sym 8C58C948 _nj_constant_attr_or_
// @sym 8C272D20 TObjEnePackBase_vtable
// @sym 8C271314 TTecTargetPointBase_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);       // 8C122AC8
void THeap_heap_free(THeap *h, void *p);                  // 8C122B3C
void *syMalloc_wrap(unsigned long n);                     // 8C011ECC (malloc9)
void *TObjControl_ctor(void *c, void *parent);            // 8C0130AC
void *TObjEnePackBase_ctor(void *o, void *parent);        // 8C0E3A94
void *TObjEnePackBase_dtor(void *o, short del);           // 8C0E3B78
void *TMaterialFadeAdditive_ctor(MerilFade *f);           // 8C114B30
void *TMaterialFadeAdditive_dtor(MerilFade *f, short del);   // 8C114B58
void enemy_fade_start_appear(MerilFade *f);               // 8C114B94
void enemy_play_emerge_effect(Vec3f *p);                  // 8C1088C4
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
void TBinModel_release(void *m, long a);                  // 8C03DF84
void TObjMotion_set_motion(void *e, short m);             // 8C01C838
void TObjMotion_advance_motion(void *e);                  // 8C01C5F0
long TObjMotion_frame_reached(void *e, float frame);      // 8C01CF68
long entity_capture_node_matrices_shared(void *e, float frame);   // 8C01CFC0
void entity_alloc_collision_spheres(void *e, MerilSphere *s, long n);   // 8C0523F4
void entity_free_collision_spheres(void *e);              // 8C052480
void TObjEnemy_set_battle_params(void *e, void *s, void *a, void *r);   // 8C0121A0
void entity_register(void *e);                            // 8C054290
void enemy_pack_tree_unlink(void *e);                     // 8C012630
float entity_rand_float(void *e);                         // 8C04ADF8
void entity_set_collision_flags(void *e, long i, unsigned long f);      // 8C0545C8
void entity_clear_collision_flags(void *e, long i, unsigned long f);    // 8C0545E8
float entity_get_collision_radius(void *e, long i);       // 8C054584
void entity_apply_gravity_and_land(void *e, float h, Vec3f *land);      // 8C04A798
void entity_collide_with_players_and_enemies(void *e);    // 8C0524DC
void entity_collide_with_objects(void *e);               // 8C0526D8
void radar_add_marker(Vec3f *pos, long kind, long a, long b);   // 8C103098
long entity_turn_toward_direction(void *e, long speed, Vec3f *v);   // 8C044310
void entity_move_with_floor(void *e);                     // 8C0447E4
long entity_is_view_blocked(void *e, Vec3f *p);           // 8C044438
float entity_flee_from_point(void *e, Vec3f p, float step);   // 8C044CC0
unsigned short entity_find_nearest_player_in_view(void *e, void *a, float r);   // 8C04A888
void *csnVector(Vec3f *a, Vec3f *b, long mask);           // 8C011214
float vec3_dist_sq_xz(Vec3f *a, Vec3f *b);               // 8C0C57C4
MerilObj *get_player_by_id(unsigned long id);             // 8C021EF8
void *get_entity_by_id(unsigned short id);                // 8C0540E0
void LockOn_offer_object_as_target(void *e);              // 8C027090
long is_edit_mode(void);                                  // 8C03D67C
void snd_play_se_at_pos(long se, Vec3f *pos, long a, long b);   // 8C05FF54
void enemy_death_effect_e5_on_floor(Vec3f *p, long a);    // 8C10875C
void TDeadSpot_create_type1_medium(Vec3f *p, long a);     // 8C10859C
void TParticleCtrl_spawn_once(Vec3f *pos, long type);     // 8C0A7AE0
void *TTecTargetPointBase_ctor2(void *t, void *owner, Vec3f *p, long level);   // 8C0AD9C4
void tech_area_apply_to_targets(void *t);                 // 8C0ADDB8
void pb_update_idle(void *e);                             // 8C0E404C
void pb_update_move(void *e);                             // 8C0E4708
void pb_update_chase(void *e);                            // 8C0E4930
void pb_update_attack(void *e);                           // 8C0E4DD8
void pb_update_state6(void *e);                           // 8C0E4FA0
void pb_update_death(void *e);                            // 8C0E5224
// @sym 8C0E404C pb_update_idle
// @sym 8C0E4708 pb_update_move
// @sym 8C0E4930 pb_update_chase
// @sym 8C0E4DD8 pb_update_attack
// @sym 8C0E4FA0 pb_update_state6
// @sym 8C0E5224 pb_update_death
void njPushMatrix(void *m);                               // 8C397D24
void njPushMatrixEx(void);                                // 8C397DA8
void njPopMatrixEx(void);                                 // 8C397C50
void njTranslate(void *m, float x, float y, float z);     // 8C38F8FC
void njTranslateEx(Vec3f *v);                             // 8C38F980
void njRotateY(void *m, long a);                          // 8C38AED0
void njCalcVector(void *m, Vec3f *v, Vec3f *out);         // 8C3CB2CC
void njCalcPoint(void *m, Vec3f *v, Vec3f *out);          // 8C3CB1C0
float njUnitVector(Vec3f *v);                             // 8C388570
void njAddVector(Vec3f *a, Vec3f *b);                     // 8C3CAEA0
void njSetTexture(void *texlist);                         // 8C38F718
void njCnkSimpleDrawObject(NjObject *o);                  // 8C3B7656
// @sym 8C397D24 njPushMatrix
// @sym 8C397DA8 njPushMatrixEx
// @sym 8C397C50 njPopMatrixEx
// @sym 8C38F8FC njTranslate
// @sym 8C38F980 njTranslateEx
// @sym 8C38AED0 njRotateY
// @sym 8C3CB2CC njCalcVector
// @sym 8C3CB1C0 njCalcPoint
// @sym 8C388570 njUnitVector
// @sym 8C3CAEA0 njAddVector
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

// ---- données propres ---------------------------------------------------------------------------
static const char meril_class_name[] = "TObjEneMerillLia";
static const char meril_spore_name[] = "TTecKafun";
static const char meril_bml_name[] = "zone154b_meril.bml";
static const char *const meril_names[2] = { "Merillia", "Meriltas" };
// ordre du BML GC (descripteur 80494820, vérifié par la liste du BML converti)
static const char *const meril_model_names[2] = { "re8_b_beast_wola_body.nj", "re8_b_srbeast_wola_body.nj" };
static const char *const meril_motion_names[12] = {
    "appear_re8_b_beast_wola_body.njm", "atk_a_re8_b_beast_wola_body.njm", "atk_b_re8_b_beast_wola_body.njm",
    "damage_re8_b_beast_wola_body.njm", "dead_re8_b_beast_wola_body.njm", "stand_re8_b_beast_wola_body.njm",
    "wait_re8_b_beast_wola_body.njm", "wakeup_re8_b_beast_wola_body.njm", "walk_re8_b_beast_wola_body.njm",
    "run_bm1_s_wala_body.njm", "kahun_re8_b_beast_wola_body.njm", "umari_re8_b_beast_wola_body.njm" };
static const BmlDesc154b meril_bml = { meril_bml_name, meril_model_names, meril_motion_names, 2, 12 };

// table de motions GC 80494880 (moitiés du mot « kind » échangées : GC gros-boutiste, DC petit-boutiste).
// BML : 0 appear, 1 atk_a, 2 atk_b, 3 damage, 4 dead, 5 stand, 6 wait, 7 wakeup, 8 walk, 9 run, 10 kahun, 11 umari.
// Index : 0 repos, 1 attente (enfouie), 2 marche, 3/4 attaques, 5 fuite, 6 dégât, 7 réveil, 8/9 mort, 10 chef,
// 11 sortie de terre, 12 spores, 13 s'enfouir. Drapeaux : 1 boucle, 4 attaque, 8 dégât, 0x10 mort, 0x20 une fois.
static MerilMotionDef meril_motions[14] = {
    { 1, 5, 0.6f, 0x01 }, { 0x10001, 6, 0.8f, 0x01 }, { 0x20001, 8, 0.6f, 0x01 }, { 2, 1, 0.8f, 0x04 },
    { 2, 2, 1.0f, 0x04 }, { 1, 9, 1.0f, 0x01 }, { 2, 3, 0.8f, 0x08 }, { 2, 7, 0.8f, 0x20 },
    { 3, 4, 0.6f, 0x10 }, { 3, 4, 0.6f, 0x10 }, { 2, 5, 0.6f, 0x20 }, { 2, 0, 0.5f, 0x20 },
    { 2, 10, 0.7f, 0x04 }, { 0x10002, 11, 0.6f, 0x20 },
};
// sphères GC 804949B4 (rayons 7 posés au chargement GC ; drapeaux GC 0x8003 -> DC 0x10003, comme le Dolmolm)
static MerilSphere meril_spheres[2] = {
    { 0.0f, 7.5f, 0.0f, 7.0f, 0, 0, 0x10003, { 0, 0, 0, 0 } },
    { 0.0f, 7.5f, 0.0f, 7.0f, 0, 0, 0x10003, { 0, 0, 0, 0 } },
};
// paramètres de meute GC 80494960 (7 mots par variante)
static MerilParams meril_params[2] = {
    { 225.0f, 0.4f, 0x400, 0, 0x1E, 0x10000, 0 },
    { 250.0f, 0.55f, 0x400, 0, 0x1E, 0x10000, 0 },
};
// butin : index DC voisins (GC 0x34 Merillia, 0x35 Meriltas, hors de la table DC 8C2EE5A0)
static const long meril_drop_rt[2] = { 0x34, 0x35 };     // GC (phase 202 : tables Ep2 ; avant : Poison Lily, Nar Lily)

#define MERIL_SE_ATTACK (EXT154B_SE_MERIL + 0)      // GC 0x3AB02 (slot 94)
#define MERIL_SE_HIT (EXT154B_SE_MERIL + 1)         // GC 0x3B201 (slot 95, aussi au début de la sortie)
#define MERIL_SE_DEATH (EXT154B_SE_MERIL + 2)       // GC 0x3AD00 (slot 96)
#define MERIL_SE_BURROW (EXT154B_SE_MERIL + 3)      // GC 0x3B206 (s'enfouir, sortie de terre)
#define MERIL_SE_SPORE (EXT154B_SE_MERIL + 4)       // GC 0x3AD04 (tir de spores)
#define MERIL_SPORE_PARTICLE 0xD3                   // GC 0xD3 (même numéro supposé dans la table DC)
#define MERIL_SPORE_RADIUS 20.0f
#define MERIL_SPORE_KIND 15                         // poison (receive_attack type 15)
#define MERIL_MOUTH_NODE 23                         // GC : matrice +0x450 (3 x 4) -> nœud 23

static BinModel *meril_model;
static void *meril_stats[2], *meril_attack[2], *meril_resist[2];
static MerilMove *meril_move[2];
static void *meril_vt[2 + 99];
static void *meril_spore_vt[2 + 7];

static void *meril_dtor(Meril *e, short del);
static void meril_run_task(Meril *e);
static void meril_render(Meril *e);
static const char *meril_get_name(Meril *e);
static void meril_ai_idle(Meril *e);
static void meril_ai_move(Meril *e);
static void meril_ai_attack(Meril *e);
static void meril_update_emerge(Meril *e);
static void meril_spawn_death_effect(Meril *e);
static void meril_play_attack_se(Meril *e);
static void meril_play_hit_se(Meril *e);
static void meril_play_death_se(Meril *e);
static void meril_play_flee_se(Meril *e);
static void meril_spore_run_task(MerilSpore *t);
static void meril_spore_on_hit_target(MerilSpore *t, MerilObj *target);
static void meril_nothing(void *o);

// ---- chargement --------------------------------------------------------------------------------
void ext154b_merillia_load_assets(void) {
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m)
        TBinModel_load_bml(m, 1, &meril_bml, 0, 0, 0);
    meril_model = m;
    if (m && (m->entry == 0 || m->motion == 0 || m->entry[0].object == 0 || m->entry[1].object == 0)) {
        TBinModel_release(m, 1);                  // fichier absent ou illisible : pas de Merillia
        meril_model = 0;
    }
    if (meril_model == 0)
        return;
    for (long k = 0; k < 2; k++) {
        Bp154b bp;
        ext154b_bp_get(k == 0 ? EXT154B_BP_MERILLIA : EXT154B_BP_MERILTAS, &bp);
        meril_stats[k] = bp.stats;
        meril_attack[k] = bp.attack;
        meril_resist[k] = bp.resist;
        meril_move[k] = (MerilMove *)bp.move;
    }
    for (long i = 0; i < 2 + 99; i++)
        meril_vt[i] = TObjEnePackBase_vtable[i];
    meril_vt[2 + 0] = (void *)meril_dtor;
    meril_vt[2 + 1] = (void *)meril_run_task;
    meril_vt[2 + 2] = (void *)meril_render;
    meril_vt[2 + 13] = (void *)meril_get_name;
    meril_vt[2 + 66] = (void *)meril_ai_idle;
    meril_vt[2 + 67] = (void *)meril_ai_move;
    meril_vt[2 + 68] = (void *)meril_ai_attack;
    meril_vt[2 + 89] = (void *)meril_update_emerge;
    meril_vt[2 + 92] = (void *)meril_spawn_death_effect;
    meril_vt[2 + 94] = (void *)meril_play_attack_se;
    meril_vt[2 + 95] = (void *)meril_play_hit_se;
    meril_vt[2 + 96] = (void *)meril_play_death_se;
    meril_vt[2 + 97] = (void *)meril_play_flee_se;
    for (long i = 0; i < 2 + 7; i++)
        meril_spore_vt[i] = TTecTargetPointBase_vtable[i];
    meril_spore_vt[2 + 1] = (void *)meril_spore_run_task;
    meril_spore_vt[2 + 2] = (void *)meril_nothing;            // GC TTecKafun : rendu vide
    meril_spore_vt[2 + 5] = (void *)meril_spore_on_hit_target;
}

void ext154b_merillia_release_assets(void) {
    if (meril_model) {
        TBinModel_release(meril_model, 1);
        meril_model = 0;
    }
}

// ---- création (GC 800D6F9C) ----------------------------------------------------------------------
static void meril_ctor(Meril *e, void *ctrl, void *rec) {
    TObjEnePackBase_ctor(e, ctrl);
    e->vt = meril_vt;
    TMaterialFadeAdditive_ctor(&e->fade);
    e->name = meril_class_name;
    e->size = sizeof(Meril);
    ((void (*)(void *, void *))VT154B(e, 88))(e, rec);       // init_from_record
    // paramètres du placement (GC 800D697C)
    e->flee_frames = (short)((long)e->entry_param4 + 300);
    e->flee_chance = e->entry_param1 - 0.2f;
    if (e->flee_chance < 0.0f)
        e->flee_chance = 0.0f;
    e->shoot_chance = e->entry_param3 - 0.2f;
    if (e->shoot_chance < 0.0f)
        e->shoot_chance = 0.0f;
    e->detect_radius = e->entry_param5 + 100.0f;
    if (e->detect_radius < 15.0f)
        e->detect_radius = 15.0f;
    e->prev_pos = e->pos;
    e->move_origin = e->pos;
    e->dest = e->pos;
    // variante : param6 borné à 0..1 (0 Merillia, 1 Meriltas ; GC 800D5118)
    long k = e->entry_param6;
    if (k < 0)
        k = 0;
    else if (k > 1)
        k = 1;
    e->variant = k;
    e->entry_param6 = k;
    e->drop_rt_index = meril_drop_rt[k];
    e->model = meril_model->entry[k].object;
    e->texlist = meril_model->entry[k].texlist;
    e->motion_table = meril_motions;
    e->motion_list = meril_model->motion;
    e->motion_index = 0;
    TObjMotion_set_motion(e, e->motion_index);
    entity_alloc_collision_spheres(e, &meril_spheres[k], 1);
    TObjEnemy_set_battle_params(e, meril_stats[k], meril_attack[k], meril_resist[k]);
    e->params = &meril_params[k];
    e->prev_hp = e->current_hp;
    e->center = e->pos;
    if (e->stats)
        e->center.y += e->stats->height * 0.5f;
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
    e->attribute_flags |= 2;                                  // comme la GC (800195A0, 2)
    e->game_flags |= 0x40000;
    e->sink_offset = 0.0f;
    MerilMove *m = meril_move[k];
    e->move = m;
    e->move_step = m->step;
    e->motion_speed_normal = m->motion_speed;
    e->move_step_alt = m->step_alt;
    e->motion_speed_alt = m->motion_speed_alt;
    e->flee_step = m->flee_step;
    e->hp_ratio = (float)m->hp_percent / 100.0f;
    e->blink = 0;
    e->appear_pending = 1;                                    // enfouie
    e->phase = 13;                                            // apparition initiale
    e->motion_index = 1;
}

void *ext154b_merillia_create(void *rec) {
    if (meril_model == 0)
        return 0;
    void *ctrl = THeap_heap_alloc(obj_heap, 0x24);
    if (ctrl)
        TObjControl_ctor(ctrl, tl_04);
    Meril *e = (Meril *)THeap_heap_alloc(obj_heap, sizeof(Meril));
    if (e)
        meril_ctor(e, ctrl, rec);
    return e;
}

static void *meril_dtor(Meril *e, short del) {
    if (e) {
        e->vt = meril_vt;
        enemy_pack_tree_unlink(e);
        entity_free_collision_spheres(e);
        TMaterialFadeAdditive_dtor(&e->fade, -1);
        TObjEnePackBase_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

static const char *meril_get_name(Meril *e) {
    return meril_names[e->variant == 1 ? 1 : 0];
}

static void meril_nothing(void *o) {}

// ---- sons (slots 94..97 ; 93 reste vide comme sur GC) ---------------------------------------------
static void meril_play_attack_se(Meril *e) { snd_play_se_at_pos(MERIL_SE_ATTACK, &e->pos, 0, 0); }
static void meril_play_hit_se(Meril *e) { snd_play_se_at_pos(MERIL_SE_HIT, &e->pos, 0, 0); }
static void meril_play_death_se(Meril *e) { snd_play_se_at_pos(MERIL_SE_DEATH, &e->pos, 0, 0); }
static void meril_play_flee_se(Meril *e) { snd_play_se_at_pos(MERIL_SE_HIT, &e->pos, 0, 0); }   // GC 0x3B205

// ---- aides -------------------------------------------------------------------------------------
static void meril_clear_engage(Meril *e) {
    e->game_flags &= ~0x04040000;
    entity_clear_collision_flags(e, 0, 0x14000000);
}

static MerilObj *meril_player_on_floor(unsigned long id) {
    if (id >= 0x1000)
        return 0;
    MerilObj *p = get_player_by_id(id);
    if (p && p->floor == current_floor)
        return p;
    return 0;
}

static void meril_end_frame(Meril *e) {
    entity_collide_with_players_and_enemies(e);
    entity_collide_with_objects(e);
    radar_add_marker(&e->pos, -0x5DB4, 1, 0);
}

// s'enfouir (GC 800D5448)
static void meril_start_burrow(Meril *e) {
    e->phase = 11;
    e->phase_step = 0;
    e->target = 0;
    entity_clear_collision_flags(e, 0, 0x14000000);
}

// fuite (GC 800D5484)
static void meril_start_flee(Meril *e) {
    e->phase = 4;
    e->phase_step = 0;
    e->provoked_frames = e->flee_frames;
    e->game_flags &= ~0x04240000;
    entity_clear_collision_flags(e, 0, 0x14000000);
}

// tir de spores (GC 800D54DC)
static void meril_start_shoot(Meril *e) {
    e->phase = 10;
    e->phase_step = 0;
    e->game_flags |= 0x200000;
    meril_clear_engage(e);
}

// réaction à un coup sous le seuil de PV (GC 800D6A0C)
static void meril_roll_reaction(Meril *e) {
    if (entity_rand_float(e) > e->flee_chance) {
        if (entity_rand_float(e) <= e->shoot_chance)
            meril_start_shoot(e);
    } else
        meril_start_flee(e);
}

// ---- IA (slots 66..68 ; GC 56..58) -------------------------------------------------------------
static void meril_wake(Meril *e) {
    e->phase_step = 0;
    if (e->group_child == 0) {
        e->phase = 3;
        e->motion_index = 7;
    } else {
        e->phase = 2;
        e->motion_index = 10;
    }
    meril_clear_engage(e);
}

static void meril_ai_idle(Meril *e) {
    short p = e->phase;
    if (p == 4 || (p >= 0 && p <= 2) || (p >= 11 && p <= 13))
        return;
    e->phase = e->appear_pending == 0 ? 1 : 0;
    e->phase_step = 0;
    e->game_flags |= 0x04040000;
    entity_set_collision_flags(e, 0, 0x14000000);
}

static void meril_ai_move(Meril *e) {
    if (e->game_flags & 0x1000)
        e->phase = 4;
    short p = e->phase;
    if (p == 4) {
        e->motion_index = 5;
        return;
    }
    if (p == 1) {
        meril_wake(e);
        return;
    }
    if (p == 0 || p == 2 || p == 3 || (p >= 10 && p <= 13))
        return;
    e->phase = 3;
    e->phase_step = 1;
    e->motion_index = 2;
    meril_clear_engage(e);
}

static void meril_ai_attack(Meril *e) {
    switch (e->phase) {
    case 0:
    case 2:
    case 4:
    case 10:
    case 11:
    case 12:
    case 13:
        return;
    case 1:
        meril_wake(e);
        return;
    }
    e->phase = 5;
    e->phase_step = 1;
    e->motion_index = entity_rand_float(e) <= 0.5f ? 4 : 3;
    e->game_flags |= 0x200000;
    meril_clear_engage(e);
}

// ---- phase 1 : repos (GC vt82 = base, sauf « immobile » -> s'enfouir) -----------------------------
static void meril_update_idle(Meril *e) {
    float r = e->params->home_radius + e->spheres->radius + e->entry_param2;
    long near_home = vec3_dist_sq_xz(&e->pos, &e->spawn_pos) <= r * r;
    pb_update_idle(e);
    // la base pose la motion 0 quand l'ennemi reste sur place (meute ou sans rayon d'errance) : la GC
    // l'enfouit à la place (800D5448)
    if (near_home && e->phase == 1 && e->motion_index == 0)
        meril_start_burrow(e);
}

// ---- phase 4 : fuite (GC vt85) -----------------------------------------------------------------
static void meril_update_flee(Meril *e) {
    TObjMotion_advance_motion(e);
    short s = e->phase_step;
    if (s == 0) {
        e->phase_step = 1;
        ((Fn154b)VT154B(e, 97))(e);
    } else if (s == 1) {
        if (e->target == 0) {
            if (((long (*)(void *, long))VT154B(e, 20))(e, 30))          // is_my_update_frame
                e->target_id = entity_find_nearest_player_in_view(e, 0, e->params->search_radius);
            MerilObj *p = meril_player_on_floor(e->target_id);
            if (p)
                e->target = p;
            else
                meril_start_burrow(e);
        } else {
            Vec3f old = e->pos;
            float step = e->flee_step > 0.0f ? e->flee_step : e->move_step;
            float d = entity_flee_from_point(e, e->target->center, step);
            entity_turn_toward_direction(e, e->params->turn_speed, &e->velocity);
            e->provoked_frames--;
            float r = e->move_step + e->spheres->radius;
            if (d < r * r || e->provoked_frames < 0) {
                e->phase_step = 2;
                e->provoked_frames = 0;
            }
            entity_collide_with_players_and_enemies(e);
            entity_collide_with_objects(e);
            if ((e->spheres->flags & 0x700000) == 0) {           // GC 0x380000 : contact
                Vec3f dir = e->pos;
                dir.x -= old.x;
                dir.y -= old.y;
                dir.z -= old.z;
                njUnitVector(&dir);
                Vec3f probe;
                probe.x = dir.x * 30.0f + e->pos.x;
                probe.y = dir.y * 30.0f + e->pos.y;
                probe.z = dir.z * 30.0f + e->pos.z;
                if (csnVector(&old, &probe, 0x400008E0)) {       // GC 0x88E0 (mur devant)
                    e->phase_step = 2;
                    e->provoked_frames = 0;
                }
            } else {
                e->phase_step = 2;
                e->provoked_frames = 0;
            }
        }
    } else if (s == 2) {
        e->game_flags &= ~0x1000;
        if (((long (*)(void *, long))VT154B(e, 20))(e, 30))
            e->target_id = entity_find_nearest_player_in_view(e, 0, e->params->search_radius);
        MerilObj *p = meril_player_on_floor(e->target_id);
        if (p && vec3_dist_sq_xz(&p->pos, &e->pos) < 10000.0f) {
            e->phase = 1;
            e->phase_step = 0;
            e->motion_index = 10;
            meril_clear_engage(e);
        } else
            meril_start_burrow(e);
    }
    meril_end_frame(e);
}

// ---- phase 7 : coup reçu (GC vt88 : base + réaction sous le seuil de PV) ------------------------------
static void meril_update_hit(Meril *e) {
    TObjMotion_advance_motion(e);
    Vec3f p = e->center;
    Vec3f v;
    v.x = 0.0f;
    v.y = 0.0f;
    v.z = entity_get_collision_radius(e, 0);
    njPushMatrix(_nj_unit_matrix_);
    njRotateY(0, -e->angle_y);
    njCalcVector(0, &v, &v);
    njPopMatrixEx();
    njAddVector(&p, &v);
    p.x += e->velocity.x;
    p.z += e->velocity.z;
    if (!entity_is_view_blocked(e, &p)) {
        entity_move_with_floor(e);
        e->velocity.x *= 0.5f;
        e->velocity.z *= 0.5f;
    } else {
        e->velocity.x = 0.0f;
        e->velocity.z = 0.0f;
    }
    entity_collide_with_players_and_enemies(e);
    entity_collide_with_objects(e);
    if (TObjMotion_frame_reached(e, 0.0f))
        ((Fn154b)VT154B(e, 95))(e);
    if (e->motion_flags != 8) {
        e->game_flags &= ~0x600;
        entity_clear_collision_flags(e, 0, 0x8000000);
        if ((float)e->current_hp <= (float)e->max_hp * e->hp_ratio)
            meril_roll_reaction(e);
        e->prev_hp = e->current_hp;
    }
    radar_add_marker(&e->pos, -0x5DB4, 1, 0);
}

// ---- spores (GC FUN_802A8EA4 -> TTecKafun) ---------------------------------------------------------
static long meril_tech_level(Meril *e) {
    if (e->stats == 0)
        return 0;
    long lv = e->stats->level;
    if (lv < 0)
        return 0;
    long max = difficulty == 3 ? 29 : 14;
    return lv > max ? max : lv;
}

static MerilSpore *meril_spawn_spores(Meril *e, Vec3f *at) {
    MerilSpore *t = (MerilSpore *)THeap_heap_alloc(obj_heap, sizeof(MerilSpore));
    if (t == 0)
        return 0;
    TTecTargetPointBase_ctor2(t, e, at, meril_tech_level(e));
    t->vt = meril_spore_vt;
    t->name = meril_spore_name;
    t->size = sizeof(MerilSpore);
    t->power = e->move->spore_power;
    t->kind = MERIL_SPORE_KIND;
    if (t->colli && t->colli->spheres)
        t->colli->spheres->radius = MERIL_SPORE_RADIUS;
    t->owner_id = e->entity_id;
    return t;
}

// première image : particules, zone appliquée aux joueurs touchés, destruction (GC TTecKafun_vt1)
static void meril_spore_run_task(MerilSpore *t) {
    if (t->colli == 0) {
        t->flags |= 1;
        return;
    }
    t->owner = get_entity_by_id(t->owner_id);
    if (t->owner == 0) {
        t->flags |= 1;
        return;
    }
    TParticleCtrl_spawn_once(&t->pos, MERIL_SPORE_PARTICLE);
    tech_area_apply_to_targets(t);
    t->flags |= 1;
}

// cible touchée : coup brut puis état (types 15..18 : poison, paralysie, lenteur, confusion ; GC TTecKafun_vt4)
static void meril_spore_on_hit_target(MerilSpore *t, MerilObj *target) {
    typedef long (*Recv)(void *, void *, long, MerilAttack);
    Recv recv = (Recv)VT154B(target, 25);
    MerilAttack a;
    if (t->kind >= 15 && t->kind <= 18) {
        a.type = 0;
        a.power = t->power;
        recv(target, t->owner, t->hit_sphere, a);
    }
    a.type = t->kind;
    a.power = t->power;
    recv(target, t->owner, t->hit_sphere, a);
}

static void meril_mouth_point(Meril *e, Vec3f *out) {
    Vec3f zero;
    zero.x = 0.0f;
    zero.y = 0.0f;
    zero.z = 0.0f;
    *out = e->center;
    njPushMatrix(_nj_unit_matrix_);
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    long ok = entity_capture_node_matrices_shared(e, 13.0f);
    njPopMatrixEx();
    if (ok && node_matrix_buffer) {
        njPushMatrix(node_matrix_buffer + MERIL_MOUTH_NODE * 0x40);
        njCalcPoint(0, &zero, out);
        njPopMatrixEx();
    }
}

// ---- phase 10 : tir de spores (GC 800D5790) --------------------------------------------------------
static void meril_update_shoot(Meril *e) {
    TObjMotion_advance_motion(e);
    short s = e->phase_step;
    if (s == 1) {
        if (TObjMotion_frame_reached(e, 13.0f)) {
            TObjMotion_advance_motion(e);                     // la GC avance deux fois à cette image
            Vec3f at;
            meril_mouth_point(e, &at);
            meril_spawn_spores(e, &at);
            snd_play_se_at_pos(MERIL_SE_SPORE, &e->pos, 0, 0);
        }
        if (e->motion_flags != 4) {
            e->phase_step = 2;
            e->motion_index = 0;
            e->phase_timer = 15;
        }
    } else if (s == 2) {
        e->phase_timer--;
        if (e->phase_timer < 0) {
            e->game_flags &= ~0x200000;
            e->phase_timer = 0;
            if (entity_rand_float(e) > e->flee_chance) {
                e->phase = 1;
                e->phase_step = 0;
                e->game_flags |= 0x04040000;
                entity_set_collision_flags(e, 0, 0x14000000);
            } else
                meril_start_flee(e);
        }
    } else {
        e->phase_step = 1;
        e->motion_index = 12;
        e->game_flags |= 0x200000;
        meril_clear_engage(e);
    }
    meril_end_frame(e);
}

// ---- phase 11 : s'enfouit (GC 800D567C) ------------------------------------------------------------
static void meril_update_burrow(Meril *e) {
    TObjMotion_advance_motion(e);
    short s = e->phase_step;
    if (s == 1) {
        if (e->motion_flags != 0x20) {
            e->phase_step = 2;
            e->appear_pending = 1;
            entity_clear_collision_flags(e, 0, 0x14000000);
            e->game_flags &= ~0x04040000;
        }
    } else if (s == 2) {
        e->phase = 12;
        e->motion_index = 1;
    } else if (e->appear_pending == 1)
        e->phase_step = 2;
    else {
        e->phase_step = 1;
        e->motion_index = 13;
        entity_set_collision_flags(e, 0, 0x14000000);
        e->game_flags |= 0x4000000;
        snd_play_se_at_pos(MERIL_SE_BURROW, &e->pos, 0, 0);
    }
    meril_end_frame(e);
}

// ---- phase 12 : enfouie, guette un joueur (GC 800D55DC) --------------------------------------------
static void meril_update_hidden(Meril *e) {
    e->target_id = entity_find_nearest_player_in_view(e, 0, e->params->search_radius);
    MerilObj *p = meril_player_on_floor(e->target_id);
    if (p && vec3_dist_sq_xz(&p->pos, &e->pos) < e->detect_radius * e->detect_radius) {
        e->target = p;
        e->phase = 0;
        e->phase_step = 0;
    }
    TObjMotion_advance_motion(e);
}

// ---- phase 13 : apparition initiale en fondu (GC 800D5538) ----------------------------------------
static void meril_update_fade_in(Meril *e) {
    short s = e->phase_step;
    if (s == 1) {
        if (((FnL154b)e->fade.vt[2 + 5])(&e->fade))          // fade_in
            e->phase_step = 2;
    } else if (s == 2)
        e->phase = 12;
    else {
        e->phase_step = 1;
        e->motion_index = 1;
        enemy_fade_start_appear(&e->fade);
        enemy_play_emerge_effect(&e->pos);
    }
    TObjMotion_advance_motion(e);
}

// ---- phase 0 : sortie de terre (slot 89 ; GC vt81) -------------------------------------------------
static void meril_update_emerge(Meril *e) {
    short s = e->phase_step;
    if (s == 1) {
        if (TObjMotion_frame_reached(e, 10.0f))
            snd_play_se_at_pos(MERIL_SE_BURROW, &e->pos, 0, 0);
        if (e->motion_flags != 0x20) {
            e->phase_step = 2;
            e->appear_pending = 0;
            e->motion_index = 0;
            entity_clear_collision_flags(e, 0, 0x14000000);
            e->game_flags &= ~0x4000000;
        }
    } else if (s == 2) {
        e->target_id = entity_find_nearest_player_in_view(e, 0, e->params->search_radius);
        e->phase = 1;
    } else if (e->appear_pending == 1) {
        e->phase_step = 1;
        e->motion_index = 11;
        entity_set_collision_flags(e, 0, 0x14000000);
        e->game_flags |= 0x4000000;
        ((Fn154b)VT154B(e, 95))(e);
    } else
        e->phase_step = 2;
    TObjMotion_advance_motion(e);
}

// ---- tâche (slot 1 ; GC vt1) -------------------------------------------------------------------
static void meril_run_task(Meril *e) {
    if (is_edit_mode() == 1) {
        ((Fn154b)VT154B(e, 98))(e);
        return;
    }
    switch (e->phase) {
    case 0: ((Fn154b)VT154B(e, 89))(e); break;
    case 1: meril_update_idle(e); break;
    case 2: pb_update_move(e); break;
    case 3:
        pb_update_chase(e);
        entity_collide_with_objects(e);
        break;
    case 4: meril_update_flee(e); break;
    case 5: pb_update_attack(e); break;
    case 6: pb_update_state6(e); break;
    case 7: meril_update_hit(e); break;
    case 8: pb_update_death(e); break;
    case 9: ((Fn154b)VT154B(e, 90))(e); break;
    case 10: meril_update_shoot(e); break;
    case 11: meril_update_burrow(e); break;
    case 12: meril_update_hidden(e); break;
    case 13: meril_update_fade_in(e); break;
    }
    e->center = e->pos;
    if (e->stats)
        e->center.y += e->stats->height * 0.5f;
    e->effect_pos = e->center;
    LockOn_offer_object_as_target(e);
    e->action_frames += 1.0f;
}

// ---- effet de mort (slot 92 ; GC vt92) -----------------------------------------------------------
static void meril_spawn_death_effect(Meril *e) {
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

// ---- rendu (slot 2 ; GC vt2) -------------------------------------------------------------------
static void meril_render(Meril *e) {
    long vis = ((long (*)(void *, float, float, float))VT154B(e, 12))(e, 200.0f, 400.0f, 30.0f);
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
        enemy_draw_select_render_state();
        long fading = e->phase == 13;
        long draw = 1;
        if (fading) {
            draw = ((FnL154b)e->fade.vt[2 + 8])(&e->fade);           // is_visible
            saved_nj_control_3d_flag = _nj_control_3d_flag_;
            saved_nj_constant_attr_and = _nj_constant_attr_and_;
            saved_nj_constant_attr_or = _nj_constant_attr_or_;
            ((Fn154b)e->fade.vt[2 + 6])(&e->fade);                  // begin_material
            e->blink ^= 1;                                           // une image sur deux (GC 80229DFC)
            if (e->blink)
                draw = 0;
        }
        if (draw) {
            if (vis == 1)
                entity_draw_simple_motion(e);
            else
                entity_draw_easy_motion(e);
        }
        FUN_8c39ec04();
        if (fading) {
            ((Fn154b)e->fade.vt[2 + 7])(&e->fade);                  // end_material
            _nj_constant_attr_and_ = saved_nj_constant_attr_and;
            _nj_constant_attr_or_ = saved_nj_constant_attr_or;
            _nj_control_3d_flag_ = saved_nj_control_3d_flag;
        }
    }
    njPopMatrixEx();
    set_area_cnk_light();
    if (e->phase != 8 && e->phase != 9) {
        Vec3f sz;
        sz.x = 1.5f;
        sz.y = 1.0f;
        sz.z = 2.0f;
        entity_draw_ground_shadow(e, &sz);
    }
}

}
