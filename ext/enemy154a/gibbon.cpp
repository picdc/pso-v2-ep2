// Phase 154, lot A (docs/dc/256a-gibbon.md) : Ul Gibbon et Zol Gibbon (type 0xD7) de PSO Ep1&2 GameCube sur le DC.
//
// Réécriture DC de TObjEneBm5GibonU (GC 800CC918..800D1C00), d'après le comportement lu dans PsoV3.dol. Aucun
// code GC n'est recopié : les phases sont écrites avec les fonctions DC de TObjEneDD_ST et les formes du loup
// DC (preuve tests/mwshc/units/TObjEneBm5Wolf.cpp de pso-v2-decomp), dont le Gibbon GC est un dérivé.
//
// Objet : TObjEneDD_ST (0x3DC) + champs GC (0x3DC..0x520) ; 0x520 octets (GC 0x568).
// Vtable : copie de celle du loup (8C26E120, 2 + 112 mots) faite au chargement ; slots propres : 0 destructeur,
// 1 tâche, 2 rendu, 13 nom, 70 coup reçu, 71 mort, 93 phases, 94 sphères, 110/111 mode édition (vides).
// Variantes (param6) : < 1 Ul Gibbon (membre), sinon Zol Gibbon (chef de groupe, modèle 2).
// Groupe : floor(param1) ; param2 < 1 : apparition sur place (fondu), sinon apparition en sautant.
// Chances : param3 + 0.4 (saut arrière), param4 + 0.3 (sort en courant), param5 + 0.3 (sort après le saut).
// Phases (GC) : 0 départ, 1 saut d'apparition, 2 apparition sur place, 3 repos, 4 vide, 5 attente, 6 cri du
// membre, 7 cri du chef, 8 errance, 9 course, 10 zigzag, 11 tour de la cible, 12 saut d'attaque, 13 course en
// arc, 14 bond d'esquive, 15 rage (mort du chef), 16 recul, 17 mort, 18 disparition, 19 saut arrière, 20 sort.
// Ressources : BML converti depuis le disque GC (tools/dc/enemy154a.py), fichier libre « zone154a_gibon.bml » ;
// BattleParam : table ext154a_bp_table générée au build (entrées GC 0x3B / 0x3C) ; sans elle, fiches DC du
// loup (bp_dc.cpp). Sons : ids 0x30050..0x30057 de la banque de zone faite par tools/dc/enemy154a.py.
// @flags -O4
#include "include/enemy154a.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04;                                       // 8C45C994
extern unsigned long difficulty;                          // 8C480EC0
extern unsigned long _nj_control_3d_flag_;                // 8C58C910
extern unsigned long _nj_constant_attr_and_;              // 8C58C944
extern unsigned long _nj_constant_attr_or_;               // 8C58C948
extern unsigned long saved_nj_control_3d_flag;            // 8C480060
extern unsigned long saved_nj_constant_attr_and;          // 8C480074
extern unsigned long saved_nj_constant_attr_or;           // 8C480078
extern float _nj_unit_matrix_[16];                        // 8C411000
extern void *ext154a_wolf_vtable[];                       // 8C26E120
extern Ent *collision_hit_list[16];                       // 8C478380
// @sym 8C26E120 ext154a_wolf_vtable
// @sym 8C478380 collision_hit_list
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C58C944 _nj_constant_attr_and_
// @sym 8C58C948 _nj_constant_attr_or_

void *THeap_heap_alloc(THeap *h, unsigned long n);       // 8C122AC8
void THeap_heap_free(THeap *h, void *p);                  // 8C122B3C
void *syMalloc_wrap(unsigned long n);                     // 8C011ECC
void ext154a_dd_ctor(void *o, void *parent);              // 8C05C01C
void ext154a_dd_dtor(void *o, short del);                 // 8C05C0E0
void ext154a_colli_ctor(void *o, void *parent);           // 8C052214
// @sym 8C05C01C ext154a_dd_ctor
// @sym 8C05C0E0 ext154a_dd_dtor
// @sym 8C052214 ext154a_colli_ctor
void *TMaterialFadeAdditive_ctor(Fade *f);                // 8C114B30
void *TMaterialFadeAdditive_dtor(Fade *f, short del);     // 8C114B58
void *TMaterialFadeAlpha_ctor(Fade *f);                   // 8C1783F4
void *TMaterialFadeAlpha_dtor(Fade *f, short del);        // 8C178424
void camera_fade_init(Fade *f);                           // 8C178484
void camera_fade_update(Fade *f);                         // 8C178490
long camera_fade_check(Fade *f, Vec3f *p);                // 8C1784E0
void enemy_fade_start_appear(Fade *f);                    // 8C114B94
void enemy_play_emerge_effect(Vec3f *p);                  // 8C1088C4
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
long is_ultimate_difficulty(void);                        // 8C05BF54
long is_edit_mode(void);                                  // 8C03D67C
long is_online_game(void);                                // 8C05BE44
float floorf(float x);                                    // 8C12B954
float atan2f(float y, float x);                           // 8C130718
float njSin(long a);                                      // 8C38BA4C
float njCos(long a);                                      // 8C399094
float njInvertSqrt(float x);                              // 8C38C618
// @sym 8C12B954 floorf
// @sym 8C130718 atan2f
// @sym 8C38BA4C njSin
// @sym 8C399094 njCos
// @sym 8C38C618 njInvertSqrt
Ent *get_entity_by_id(unsigned short id);                 // 8C0540E0
long TObject_all_parents_unqueued_for_destruction(void *o);   // 8C03347C
void LockOn_offer_object_as_target_wrap(void *e);         // 8C05A464
void dlist_remove(void *node, void *head, void *tail);    // 8C060B1C
void dlist_push_front(void *node, void *head, void *tail);   // 8C060B40
void TObjEnemy_call_init_from_enemy_entry(void *e, void *entry);   // 8C05A388
void TObjEnemy_init_position(void *e);                    // 8C059FD0
void TObjEnemy_setup_collision_spheres(void *e, Sphere *desc, long n);   // 8C05B2BC
void TObjMotion_set_motion(void *e, short m);             // 8C01C838
void TObjMotion_advance_motion(void *e);                  // 8C01C5F0
long TObjMotion_frame_reached(void *e, float f);          // 8C01CF68
void TObjEnemy_init_battle_params(void *e, void *s, void *a, void *r);   // 8C05BCAC
void entity_set_attribute_native(void *e);                // 8C05B9C0
void TObjEnemy_set_drop_rt_index(void *e, long i);        // 8C05BC88
void TObjEneDD_ST_init_retarget_interval(void *e, long n);   // 8C05C2A0
void TObjEneDD_ST_init_los_check_interval(void *e, long n);  // 8C05C518
void entity_alloc_collision_spheres(void *o, Sphere *desc, long n);   // 8C0523F4
void entity_free_collision_spheres(void *o);              // 8C052480
void entity_update_collision_spheres_matrix(void *e);     // 8C05B448
void TObjEnemy_set_phase(void *e, long p);                // 8C05A200
void enemy_set_ai_state(void *e, long s);                 // 8C05A254
long angle_diff_s16(long a, long b);                      // 8C0C5648
long angle_approach(long cur, long target, long step);    // 8C0C52F4
float vec3_normalize_xz(Vec3f *v);                        // 8C0420DC
long vec_cross_y_is_negative(Vec3f *a, Vec3f *b);         // 8C042324
float entity_rand_float(void *e);                         // 8C04ADF8
float entity_rand_range(void *e, float lo, float hi);     // 8C05BC44
void rotate_point_2d(float *x, float *z, long angle);     // 8C042340
CsnHit *csnVector(Vec3f *from, Vec3f *to, long mask);     // 8C011214
CsnHit *csnVectorUnder(Vec3f *p, Vec3f *out, long mask);  // 8C011308
long entity_is_alive(void *e);                            // 8C05B638
long TObjEneDD_ST_check_target_or_retarget(void *e, float range);   // 8C05C438
long TObjEneDD_ST_find_nearest_target(void *e, float range);        // 8C05C334
void TObjEneDD_ST_clear_target(void *e);                  // 8C05C284
void TObjEneDD_ST_update_target_direction(void *e);       // 8C05C130
void TObjEneDD_ST_target_point_from_target(void *e);      // 8C05C4E0
long TObjEneDD_ST_check_target_visible(void *e);          // 8C05C54C
long TObjEneDD_ST_check_target_visible_or_any(void *e);   // 8C05C638
long enemy_is_blocked_for(void *e, long n);               // 8C05B284
void enemy_turn_and_move_slide_snap_floor(void *e, long turn, float speed);   // 8C05C8DC
void enemy_move_slide_snap_floor(void *e, float x, float z, float speed);     // 8C05AF34
void enemy_move_probe_to_wall_snap_floor(void *e, float x, float z, float speed);   // 8C05AFCC
void *enemy_probe_obstacle_ahead(void *e, float x, float z, float k);   // 8C05A840
void enemy_enable_obstacle_probe(void *e);                // 8C05B2A4
void enemy_disable_obstacle_probe(void *e);               // 8C05B2B0
float chord_to_radius(long angle, float len);             // 8C0423DC
void entity_knock_back_target_kind16(void *e, void *t);   // 8C05B968
void entity_knock_back_target_kind17(void *e, void *t);   // 8C05B994
void entity_collide_with_players_and_enemies(void *c);    // 8C0524DC
void entity_collide_with_players(void *e);                // 8C0524FC
void entity_collide_with_objects(void *e);                // 8C0526D8
void collision_hit_list_clear(void);                      // 8C0540C0
void enemy_spawn_hit_effect_stub(void *e, long kind);     // 8C05A478
void TObjEnemy_clear_damage_state(void *e);               // 8C05A480
void enemy_on_defeated(void *e);                          // 8C05A4F0
void TDeadSpot_create(Vec3f *p, long a);                  // 8C10840C
void TDeadSpot_create_type2_medium(Vec3f *p, long a);     // 8C108470
void enemy_death_effect_e4_on_floor(Vec3f *p, long a);    // 8C10872C
void *TParticleCtrl_spawn_once(Vec3f *pos, long kind);    // 8C0A7AE0
void *TParticleCtrl_spawn_once_rot(Vec3f *pos, Vec3i *rot, long kind);   // 8C0A7E1C
void snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);   // 8C05FF54
long entity_try_set_destination(void *e, Vec3f p);        // 8C044534
long entity_save_position_if_on_floor(void *e, Vec3f p);  // 8C0443FC
long entity_turn_toward_direction(void *e, long step, Vec3f *dir);   // 8C044310
long entity_turn_toward_destination(void *e, long step);  // 8C044284
void entity_set_velocity_from_angle(void *e, float speed, long angle);   // 8C04476C
void TTecFoie_create(void *src, Vec3f *pos, long angle, long level);           // 8C0B1310
void TTecFoie_create_cast(void *src, Vec3f *pos, Vec3f *to, long level);       // 8C0B1360
void TTecGiBarta_create(void *src, Vec3f *pos, long angle, long level);        // 8C0B1E04
void TTecGiZonde_create(void *src, Vec3f *pos, TechTargets *list, long level); // 8C0B2D2C
void TTecMegid_create(void *src, Vec3f *pos, long angle, long level);          // 8C0B5904
void TTecMegid_create_cast(void *src, Vec3f *pos, Vec3f *to, long level);      // 8C0B5954
void *TTecZondeEff_ctor2(void *o, void *parent, Vec3f *pos, Vec3f *dir, long step, long delay, float len,
                         float width);                    // 8C0D0AEC
extern void *tl_07;                                       // 8C45C9A0
// @sym 8C45C9A0 tl_07
void vec3_to_angles_bams(Vec3f *v, long *ax, long *az);   // 8C0C53F8
void njPushMatrix(void *m);                               // 8C397D24
void njPushMatrixEx(void);                                // 8C397DA8
void njPopMatrixEx(void);                                 // 8C397C50
void njTranslate(void *m, float x, float y, float z);     // 8C38F8FC
void njTranslateEx(Vec3f *v);                             // 8C38F980
void njRotateX(void *m, long a);                          // 8C38AC68
void njRotateY(void *m, long a);                          // 8C38AED0
void njRotateZ(void *m, long a);                          // 8C38AF6C
void njScale(void *m, float x, float y, float z);         // 8C38B224
void njCalcVector(void *m, Vec3f *v, Vec3f *out);         // 8C3CB2CC
void njAddVector(Vec3f *a, Vec3f *b);                     // 8C3CAEA0
void njSubVector(Vec3f *a, Vec3f *b);                     // 8C38C630
float njSqrt(float x);                                    // 8C38C600
void njSetTexture(void *texlist);                         // 8C38F718
// @sym 8C397D24 njPushMatrix
// @sym 8C397DA8 njPushMatrixEx
// @sym 8C397C50 njPopMatrixEx
// @sym 8C38F8FC njTranslate
// @sym 8C38F980 njTranslateEx
// @sym 8C38AC68 njRotateX
// @sym 8C38AED0 njRotateY
// @sym 8C38AF6C njRotateZ
// @sym 8C38B224 njScale
// @sym 8C3CB2CC njCalcVector
// @sym 8C3CAEA0 njAddVector
// @sym 8C38C630 njSubVector
// @sym 8C38C600 njSqrt
// @sym 8C38F718 njSetTexture
void draw_shadow_sprite(void);                            // 8C11ACE8
void TObjEneDD_set_simple_light(void *e);                 // 8C05BD38
void TObjEneDD_restore_area_light(void *e);               // 8C05BD44
void set_object_node_callback(void (*cb)(void *));        // 8C0C4AB8
void nj_control_3d_clear_0x400(void);                     // 8C05BE04
void enemy_draw_select_render_state(void);                // 8C108AC4
void entity_draw_simple_motion(void *e);                  // 8C01CC90
void entity_draw_easy_motion(void *e);                    // 8C01CD20
void FUN_8c39ec04(void);                                  // 8C39EC04
// @sym 8C39EC04 FUN_8c39ec04

extern const unsigned long *const ext154a_bp_table;

// ---- données propres ---------------------------------------------------------------------------
static const char gib_class_name[] = "TObjEneBm5GibonU";
static const char gib_name_ul[] = "Ul Gibbon";
static const char gib_name_zol[] = "Zol Gibbon";
static const char gib_bml_name[] = "zone154a_gibon.bml";
static const char *const gib_model_names[2] = { "gibon.nj", "gibonb_gibon.nj" };
static const char *const gib_motion_names[9] = {
    "attack_gibon.njm", "back_gibon.njm", "damage_gibon.njm", "dead_gibon.njm", "fire_gibon.njm",
    "hoe_gibon.njm", "run_gibon.njm", "wait_gibon.njm", "walk_gibon.njm" };
struct BmlDesc { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
static const BmlDesc gib_bml = { gib_bml_name, gib_model_names, gib_motion_names, 2, 9 };

// table des motions GC (80494104) : genre (moitiés échangées), motion du BML, vitesse, drapeaux
// BML : 0 attaque, 1 arrière, 2 dégât, 3 mort, 4 sort, 5 cri, 6 course, 7 attente, 8 marche
static MotionDef gib_motions[17] = {
    { 1, 7, 1.0f, 0 }, { 1, 8, 1.0f, 0 }, { 1, 6, 1.0f, 0 }, { 1, 6, 1.0f, 0 },
    { 3, 7, 1.0f, 0 }, { 3, 5, 1.0f, 0 }, { 3, 2, 1.0f, 0 }, { 0x80002, 2, 1.0f, 0 },
    { 3, 5, 1.0f, 0 }, { 0x90003, 5, 1.0f, 0 }, { 3, 0, 1.2f, 0 }, { 3, 3, 1.3f, 0 },
    { 3, 1, 1.0f, 0 }, { 3, 4, 1.0f, 0 }, { 0x90002, 7, 0.5f, 0 }, { 3, 0, 1.0f, 0 },
    { 3, 6, 1.0f, 0 },
};
// sphères GC (80493FCC membre, 80493FF8 chef, 80494024 attaque) ; drapeaux DC = octet bas | (GC & 0xFF00) << 1
static Sphere gib_spheres[3] = {
    { 0.0f, 10.0f, 0.0f, 8.0f, 0, 0, 0x10003, { 0, 0, 0, 0 } },
    { 0.0f, 16.0f, 0.0f, 12.0f, 0, 0, 0x10003, { 0, 0, 0, 0 } },
    { 0.0f, 0.0f, 0.0f, 6.0f, 0, 0, 0x13A03, { 0, 0, 0, 0 } },
};
static VariantParams gib_params = { 225.0f, 0.0f, 0x600, 0, 0, 0, 0 };   // GC 80493FB0
static const long gib_bp_gc[2] = { 0, 1 };              // rangs de la table générée (0x3B, 0x3C)
static const long gib_bp_dc[2] = { 2, 3 };               // fiches DC du loup (8C290158..)
static const long gib_drop_rt[2] = { 0x3B, 0x3C };       // indices GC (phase 202 : tables Ep2 ; avant : 7, 8, loups)

struct GibList { GibNode *head; GibNode *tail; };
static GibList gib_all, gib_leaders;
static BinModel *gib_model;
static void *gib_stats[2], *gib_attack[2], *gib_resist[2];
static void *gib_vt[2 + 112];
static long gib_head_node, gib_head_turn;

static void *gib_dtor(Gib *e, short del);
static void gib_run_task(Gib *e);
static void gib_render(Gib *e);
static const char *gib_get_name(Gib *e);
static void gib_on_hit(Gib *e);
static void gib_on_death(Gib *e);
static void gib_run_phase(Gib *e, long phase, long step);
static void gib_update_spheres(Gib *e);
static void gib_nop(Gib *e);

#define SE(e, k) snd_play_se_at_pos(SE154A_BASE + (k), &(e)->pos, 0, 0)
#define GSE_STEP 0
#define GSE_RAGE 1
#define GSE_ROAR 2
#define GSE_HIT 3
#define GSE_DEATH 4
#define GSE_JUMP 5
#define GSE_LAND 6
#define GSE_BACK 7
#define BAMS(r) ((long)((r) * 65536.0f / 6.283184f))

static void *bp_word(long rank, long off) {
    unsigned long d = difficulty;
    if (d > 3)
        d = 0;
    return (void *)(ext154a_bp_table + (d * 5 + rank) * BP_WORDS + off);
}

// ---- chargement --------------------------------------------------------------------------------
void ext154a_gibbon_load_assets(void) {
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m)
        TBinModel_load_bml(m, 1, &gib_bml, 0, 0, 0);
    gib_model = m;
    if (m && (m->entry == 0 || m->motion == 0 || m->entry[0].object == 0 || m->entry[1].object == 0)) {
        TBinModel_release(m, 1);                  // fichier absent ou illisible : pas de Gibbon
        gib_model = 0;
    }
    gib_all.head = gib_all.tail = 0;
    gib_leaders.head = gib_leaders.tail = 0;
    gib_head_node = 0;
    gib_head_turn = 0;
    if (gib_model == 0)
        return;
    for (long k = 0; k < 2; k++) {
        if (ext154a_bp_table) {
            gib_stats[k] = bp_word(gib_bp_gc[k], BP_STATS);
            gib_attack[k] = bp_word(gib_bp_gc[k], BP_ATTACK);
            gib_resist[k] = bp_word(gib_bp_gc[k], BP_RESIST);
        } else {
            gib_stats[k] = battle_param_get_stats(gib_bp_dc[k]);
            gib_attack[k] = battle_param_get_attack_data(gib_bp_dc[k]);
            gib_resist[k] = battle_param_get_resist_data(gib_bp_dc[k]);
        }
    }
    for (long i = 0; i < 2 + 112; i++)
        gib_vt[i] = ext154a_wolf_vtable[i];
    gib_vt[2 + 0] = (void *)gib_dtor;
    gib_vt[2 + 1] = (void *)gib_run_task;
    gib_vt[2 + 2] = (void *)gib_render;
    gib_vt[2 + 13] = (void *)gib_get_name;
    gib_vt[2 + 70] = (void *)gib_on_hit;
    gib_vt[2 + 71] = (void *)gib_on_death;
    gib_vt[2 + 93] = (void *)gib_run_phase;
    gib_vt[2 + 94] = (void *)gib_update_spheres;
    gib_vt[2 + 110] = (void *)gib_nop;
    gib_vt[2 + 111] = (void *)gib_nop;
}

void ext154a_gibbon_release_assets(void) {
    if (gib_model) {
        TBinModel_release(gib_model, 1);
        gib_model = 0;
    }
}

// ---- création ----------------------------------------------------------------------------------
static void gib_update_center(Gib *e) {
    e->center.x = e->pos.x;
    e->center.y = e->pos.y + 10.0f;
    e->center.z = e->pos.z;
    e->effect_pos = e->center;
}

// GC 800D1068 : groupe, mode d'apparition, variante, chances
static void gib_init(Gib *e) {
    e->group = (long)floorf(e->entry_param1);
    e->spot_appear = e->entry_param2 < 1.0f ? 1 : 0;
    long k = e->entry_param6 < 1 ? 0 : 1;
    e->is_leader = k;
    e->model = gib_model->entry[k].object;
    e->texlist = gib_model->entry[k].texlist;
    e->backjump_chance = e->entry_param3 + 0.4f;
    e->runfoie_chance = e->entry_param4 + 0.3f;
    e->backfoie_chance = e->entry_param5 + 0.3f;
}

static void gib_ctor(Gib *e, void *rec) {
    ext154a_dd_ctor(e, tl_04);
    e->vt = gib_vt;
    e->node.prev = e->node.next = 0;
    e->node.id = 0xFFFF;
    e->leader_node.prev = e->leader_node.next = 0;
    e->leader_node.id = 0xFFFF;
    TMaterialFadeAdditive_ctor(&e->fade);
    TMaterialFadeAlpha_ctor(&e->cam_fade);
    e->zonde_targets.count = 0;
    e->name = gib_class_name;
    e->size = sizeof(Gib);
    TObjEnemy_call_init_from_enemy_entry(e, rec);
    gib_init(e);
    TObjEnemy_init_position(e);
    TObjEnemy_setup_collision_spheres(e, &gib_spheres[e->is_leader], 1);
    e->motion_table = gib_motions;
    e->motion_list = gib_model->motion;
    e->motion_index = 0;
    TObjMotion_set_motion(e, e->motion_index);
    long k = e->is_leader != 0;
    TObjEnemy_init_battle_params(e, gib_stats[k], gib_attack[k], gib_resist[k]);
    entity_set_attribute_native(e);
    e->variant_params = &gib_params;
    TObjEnemy_set_drop_rt_index(e, gib_drop_rt[k]);
    e->wall_margin = 15.0f;
    TObjEneDD_ST_init_retarget_interval(e, 20);
    TObjEneDD_ST_init_los_check_interval(e, 20);
    e->node.id = e->entity_id;
    dlist_push_front(&e->node, &gib_all.head, &gib_all.tail);
    if (e->is_leader) {
        e->leader_node.id = e->entity_id;
        dlist_push_front(&e->leader_node, &gib_leaders.head, &gib_leaders.tail);
    }
    e->leader_id = 0xFFFF;
    e->head_angle = 0;
    e->home = e->pos;
    e->group_home = e->pos;
    e->target_speed = 0.0f;
    e->current_speed = 0.0f;
    e->gflags = 0;
    e->attack_colli = (Colli *)THeap_heap_alloc(obj_heap, 0xE4);
    if (e->attack_colli) {
        ext154a_colli_ctor(e->attack_colli, 0);
        entity_alloc_collision_spheres(e->attack_colli, &gib_spheres[2], 1);
    }
    e->rage_timer = 0;
    e->rage_killer = 0xFFFF;
    ((Fn)VT(e, 104))(e);                                       // sphères au sol
    e->c0 = e->c1 = e->c2 = e->c3 = 0;
    e->a0 = e->a1 = 0;
    e->f0 = e->f1 = e->sink = e->f3 = 0.0f;
    e->v0.x = e->v0.y = e->v0.z = 0.0f;
    e->v1.x = e->v1.y = e->v1.z = 0.0f;
    e->near_target = 0;
    e->run_accum = 0.0f;
    gib_update_center(e);
    gib_update_spheres(e);
    entity_update_collision_spheres_matrix(e);
    e->phase = 0;
    gib_run_phase(e, e->phase, 4);
    camera_fade_init(&e->cam_fade);
}

void *ext154a_gibbon_create(void *rec) {
    if (gib_model == 0)
        return 0;
    Gib *e = (Gib *)THeap_heap_alloc(obj_heap, sizeof(Gib));
    if (e)
        gib_ctor(e, rec);
    return e;
}

static void *gib_dtor(Gib *e, short del) {
    if (e) {
        e->vt = gib_vt;
        if (e->attack_colli) {
            entity_free_collision_spheres(e->attack_colli);
            ((void (*)(void *, short))VT(e->attack_colli, 0))(e->attack_colli, 1);
            e->attack_colli = 0;
        }
        dlist_remove(&e->node, &gib_all.head, &gib_all.tail);
        if (e->is_leader)
            dlist_remove(&e->leader_node, &gib_leaders.head, &gib_leaders.tail);
        entity_free_collision_spheres(e);
        TMaterialFadeAlpha_dtor(&e->cam_fade, -1);
        TMaterialFadeAdditive_dtor(&e->fade, -1);
        ext154a_dd_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

static const char *gib_get_name(Gib *e) { return e->is_leader ? gib_name_zol : gib_name_ul; }
static void gib_nop(Gib *e) { (void)e; }
static void gib_update_spheres(Gib *e) { e->spheres->y = 10.0f; }    // GC slot 86

// ---- aides -------------------------------------------------------------------------------------
static float gib_range(Gib *e) { return e->is_leader ? 350.0f : 250.0f; }
static long gib_retarget(Gib *e) { return TObjEneDD_ST_check_target_or_retarget(e, gib_range(e)); }
static long gib_find_target(Gib *e) { return TObjEneDD_ST_find_nearest_target(e, gib_range(e)); }

static Gib *gib_find_leader(long group) {
    for (GibNode *n = gib_leaders.head; n; n = n->next) {
        Gib *p = (Gib *)get_entity_by_id(n->id);
        if (p && p->group == group)
            return p;
    }
    return 0;
}

// GC 800D0FA4 : tête bornée à +-0x3000, pas de 0x400
static void gib_turn_head(Gib *e, long angle) {
    long d = angle_diff_s16(e->angle_y, angle);
    if (d > 0x3000)
        d = 0x3000;
    else if (d < -0x3000)
        d = -0x3000;
    long h = e->head_angle;
    if (h * d < 0) {
        long d2 = angle_diff_s16(h, d);
        if (h * d2 < 0)
            e->head_angle = angle_approach(h, d, 0x400);
        else if (h < 0)
            e->head_angle = h + 0x400;
        else
            e->head_angle = h - 0x400;
    } else
        e->head_angle = angle_approach(h, d, 0x400);
    e->head_angle = (short)e->head_angle;
}

static void gib_look_at_target(Gib *e) {
    float dx = e->target_ent->pos.x - e->pos.x;
    float dz = e->target_ent->pos.z - e->pos.z;
    gib_turn_head(e, BAMS(atan2f(dx, dz)));
}

static void gib_approach(Gib *e, float step) {
    float c = e->current_speed;
    float t = e->target_speed;
    if (c == t)
        return;
    if (c > t) {
        c -= step;
        if (c < t)
            c = t;
    } else {
        c += step;
        if (c > t)
            c = t;
    }
    e->current_speed = c;
}

// GC 800CCC34 : bruit de pas (sans l'éclaboussure GC : pas d'eau dans ce portage)
static void gib_step(Gib *e) { SE(e, GSE_STEP); }
static void gib_steps_7_28(Gib *e) {
    if (TObjMotion_frame_reached(e, 7.0f) || TObjMotion_frame_reached(e, 28.0f))
        gib_step(e);
}
static void gib_steps_12_28(Gib *e) {
    if (TObjMotion_frame_reached(e, 12.0f) || TObjMotion_frame_reached(e, 28.0f))
        gib_step(e);
}
static void gib_steps_10(Gib *e) {
    if (TObjMotion_frame_reached(e, 10.0f))
        gib_step(e);
}

static void gib_end_frame(Gib *e) {
    ((Fn)VT(e, 95))(e);                                       // update_motion_state
    entity_collide_with_objects(e);
}

static void gib_move(Gib *e, float x, float z, float speed) { enemy_move_slide_snap_floor(e, x, z, speed); }

// GC 800D0DDC : destination d'errance autour du centre du groupe
static void gib_pick_wander_destination(Gib *e) {
    Vec3f v;
    v.x = e->pos.x - e->group_home.x;
    v.y = 0.0f;
    v.z = e->pos.z - e->group_home.z;
    vec3_normalize_xz(&v);
    rotate_point_2d(&v.x, &v.z, (long)(entity_rand_float(e) * 32768.0f) + 0x4000);
    float r = entity_rand_range(e, 0.3f, 1.0f) * 120.0f;
    e->target_pt.x = v.x * r + e->group_home.x;
    e->target_pt.z = v.z * r + e->group_home.z;
    CsnHit *h = csnVector(&e->center, &e->target_pt, 0x400008E0);
    if (h) {
        v.x = h->point->x - e->pos.x;
        v.z = h->point->z - e->pos.z;
        float d = vec3_normalize_xz(&v) - 25.0f;
        e->target_pt.x = v.x * d + e->pos.x;
        e->target_pt.z = v.z * d + e->pos.z;
    }
}

// GC 800D0930 : visée du saut d'attaque, à 7 unités sur le côté (sens selon l'id)
static long gib_aim_jump(Gib *e) {
    if (entity_is_alive(e->target_ent)) {
        TObjEneDD_ST_target_point_from_target(e);
        TObjEneDD_ST_update_target_direction(e);
        float s = (e->entity_id & 1) ? 7.0f : -7.0f;
        float dx = e->target_dir.x;
        float dz = e->target_dir.z;
        e->target_pt.x += dz * s + dx * 2.0f;
        e->target_pt.z += dz * 2.0f - dx * s;
        TObjEneDD_ST_update_target_direction(e);
        return BAMS(atan2f(e->target_dir.x, e->target_dir.z));
    }
    e->target_dir.x = njSin(e->angle_y);
    e->target_dir.y = 0.0f;
    e->target_dir.z = njCos(e->angle_y);
    e->target_pt = e->pos;
    e->target_pt.x += e->target_dir.x * 30.0f;
    e->target_pt.z += e->target_dir.z * 30.0f;
    e->target_dist = 30.0f;
    return e->angle_y;
}

// GC 800D0CDC : direction de côté
static void gib_side_dir(Gib *e, long a, Vec3f *out, long *angle) {
    float s = njSin(a);
    float c = njCos(a);
    out->z = c * e->target_dir.z - s * e->target_dir.x;
    out->x = s * e->target_dir.z + c * e->target_dir.x;
    out->y = 0.0f;
    *angle = BAMS(atan2f(out->x, out->z));
}

static void gib_run_or_zigzag(Gib *e) {                     // GC 800D0C80
    e->run_accum = 0.0f;
    TObjEnemy_set_phase(e, entity_rand_float(e) < 0.5f ? 9 : 10);
}

static void gib_jump_or_back(Gib *e) {
    TObjEnemy_set_phase(e, entity_rand_float(e) < e->backjump_chance ? 19 : 12);
}

static long gib_tech_level(Gib *e) {                        // GC 800CCAEC
    if (e->stats == 0)
        return 0;
    long n = e->stats->tech_level;
    if (n < 0)
        return 0;
    if (difficulty == 3)
        return n > 29 ? 29 : n;
    return n > 14 ? 14 : n;
}

// GC 800CCB3C : sphère de sonde (diamètre d) dans la direction a ; rend 1 si un objet la touche
static long gib_probe_sphere(Gib *e, float d, long a) {
    Sphere *s = e->spheres;
    Sphere saved = *s;
    long saved_a = e->angle_y;
    s->x = 0.0f;
    s->z = d * 0.5f;
    s->radius = d * 0.5f;
    s->f_0010 = 0x41000000;
    s->f_0014 = 1;
    s->flags = 0x13A01;
    e->angle_y = a;
    entity_update_collision_spheres_matrix(e);
    entity_collide_with_objects(e);
    unsigned long hit = s->flags;
    *s = saved;
    e->angle_y = saved_a;
    entity_update_collision_spheres_matrix(e);
    return (hit & 0x700000) != 0;
}

// ---- tâche (slot 1) ----------------------------------------------------------------------------
static void gib_run_task(Gib *e) {
    if (is_edit_mode())
        return;
    Ent *p = get_entity_by_id(e->leader_id);
    if (p)
        TObject_all_parents_unqueued_for_destruction(p);
    if (((FnL)VT(e, 89))(e) != 4) {
        if (e->rage_timer != 0) {
            e->rage_timer--;
            if (e->rage_timer == 0 && e->phase != 17 && e->phase != 18)
                TObjEnemy_set_phase(e, 15);
        }
        ((Fn)VT(e, 91))(e);
    } else if (e->phase == 0) {
        ((Fn)VT(e, 91))(e);
    } else if (e->phase == 1) {
        e->pos = e->spawn_pos;
        TObjEnemy_set_phase(e, 8);
        ((Fn)VT(e, 91))(e);
    }
    gib_update_center(e);
    LockOn_offer_object_as_target_wrap(e);
    ((Fn)VT(e, 106))(e);
}

static void gib_on_hit(Gib *e) {                                   // GC vt60
    if (e->phase != 16)
        TObjEnemy_set_phase(e, 16);
}

static void gib_on_death(Gib *e) {                                 // GC vt61
    if (e->phase != 17 && e->phase != 18)
        TObjEnemy_set_phase(e, 17);
}

// ---- phases ------------------------------------------------------------------------------------
static void gib_ph_start(Gib *e, long step) {               // 0 (GC 800D05F4)
    switch (step) {
    case 4:
        e->c1 = 0;
        enemy_set_ai_state(e, 0);
        ((Fn)VT(e, 101))(e);
        e->gflags |= 2;
        break;
    case 3:
        if (e->c1 > 0)
            TObjEnemy_set_phase(e, e->spot_appear < 1 ? 1 : 2);
        break;
    case 0: {
        Gib *p = gib_find_leader(e->group);
        if (p)
            e->leader_id = p->entity_id;
        if (!e->is_leader && p)
            e->group_home = p->home;
        else
            e->group_home = e->home;
        e->c1++;
        break;
    }
    }
}

static void gib_ph_jump_appear(Gib *e, long step) {         // 1 (GC 800D03E8)
    switch (step) {
    case 4:
        e->motion_index = 15;
        enemy_set_ai_state(e, 8);
        ((Fn)VT(e, 101))(e);
        e->gflags &= ~3;
        TObjEneDD_ST_clear_target(e);
        e->head_angle = 0;
        e->v0 = e->pos;
        e->pos.x -= njSin(e->angle_y) * 100.0f;
        e->pos.z -= njCos(e->angle_y) * 100.0f;
        e->f0 = 3.5714285f;
        break;
    case 3:
        if (e->motion_ctrl & 0x10)
            TObjEnemy_set_phase(e, gib_find_target(e) ? 8 : 3);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (!(e->motion_ctrl & 4)) {
            gib_steps_7_28(e);
            if (TObjMotion_frame_reached(e, 8.0f))
                SE(e, GSE_JUMP);
            if (TObjMotion_frame_reached(e, 22.0f))
                SE(e, GSE_LAND);
            if (e->motion_frame > 28.0f)
                e->f0 *= 0.8f;
            e->pos.x += e->f0 * njSin(e->angle_y);
            e->pos.z += e->f0 * njCos(e->angle_y);
        }
        ((FnL)VT(e, 108))(e);
        gib_update_spheres(e);
        break;
    }
}

static void gib_ph_spot_appear(Gib *e, long step) {         // 2 (GC 800D02C0)
    switch (step) {
    case 4:
        e->motion_index = 0;
        enemy_set_ai_state(e, 8);
        ((Fn)VT(e, 101))(e);
        e->gflags &= ~3;
        TObjEneDD_ST_clear_target(e);
        e->head_angle = 0;
        e->v0 = e->pos;
        enemy_fade_start_appear(&e->fade);
        enemy_play_emerge_effect(&e->pos);
        break;
    case 3:
        if (((FnL)e->fade.vt[2 + FADE_IN])(&e->fade))
            TObjEnemy_set_phase(e, gib_find_target(e) ? 8 : 3);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        ((FnL)VT(e, 108))(e);
        gib_update_spheres(e);
        break;
    }
}

static void gib_ph_idle(Gib *e, long step) {                // 3 (GC 800D01A4)
    switch (step) {
    case 4:
        e->motion_index = 4;
        enemy_set_ai_state(e, 3);
        ((Fn)VT(e, 102))(e);
        TObjEneDD_ST_clear_target(e);
        e->head_angle = 0;
        e->gflags &= ~1;
        break;
    case 3:
        if (e->gflags & 1)
            TObjEnemy_set_phase(e, 5);
        else if (e->target_ent) {
            TObjEneDD_ST_target_point_from_target(e);
            TObjEnemy_set_phase(e, e->is_leader ? 7 : 6);
            Gib *p = (Gib *)get_entity_by_id(e->leader_id);
            if (p)
                p->gflags |= 1;
        }
        break;
    case 0:
        gib_retarget(e);
        TObjMotion_advance_motion(e);
        ((FnL)VT(e, 108))(e);
        gib_update_spheres(e);
        break;
    case 5:
        e->gflags &= ~1;
        break;
    }
}

static void gib_ph_wait(Gib *e, long step) {                // 5 (GC 800D00B8)
    switch (step) {
    case 4:
        e->motion_index = 4;
        enemy_set_ai_state(e, 5);
        ((Fn)VT(e, 101))(e);
        e->c0 = (long)(entity_rand_float(e) * 60.0f) + 10;
        break;
    case 3:
        if (e->c0 < 1)
            TObjEnemy_set_phase(e, e->is_leader ? 7 : 6);
        break;
    case 0:
        e->c0--;
        gib_retarget(e);
        TObjMotion_advance_motion(e);
        ((FnL)VT(e, 108))(e);
        gib_update_spheres(e);
        break;
    }
}

static void gib_ph_roar(Gib *e, long step) {                // 6 (GC 800CFF84)
    switch (step) {
    case 4:
        e->motion_index = 5;
        enemy_set_ai_state(e, 8);
        ((Fn)VT(e, 101))(e);
        e->c0 = 0;
        break;
    case 3:
        if (e->c0 > 60)
            TObjEnemy_set_phase(e, 8);
        break;
    case 0:
        e->c0++;
        TObjMotion_advance_motion(e);
        if (TObjMotion_frame_reached(e, 20.0f))
            SE(e, GSE_ROAR);
        if (TObjEneDD_ST_check_target_visible(e)) {
            TObjEneDD_ST_target_point_from_target(e);
            TObjEneDD_ST_update_target_direction(e);
            gib_look_at_target(e);
        } else
            gib_retarget(e);
        ((FnL)VT(e, 108))(e);
        gib_update_spheres(e);
        break;
    }
}

static void gib_ph_leader_roar(Gib *e, long step) {         // 7 (GC 800CFDFC)
    switch (step) {
    case 4:
        e->motion_index = 14;
        enemy_set_ai_state(e, 8);
        ((Fn)VT(e, 101))(e);
        e->c0 = 0;
        break;
    case 3:
        if (e->motion_ctrl & 0x10)
            TObjEnemy_set_phase(e, 8);
        break;
    case 0:
        e->c0++;
        TObjMotion_advance_motion(e);
        if (TObjMotion_frame_reached(e, 20.0f))
            SE(e, GSE_ROAR);
        if (e->c0 == 60) {
            for (GibNode *n = gib_leaders.head; n; n = n->next) {
                Gib *p = (Gib *)get_entity_by_id(n->id);
                if (p && p->group == e->group)
                    p->gflags |= 1;
            }
        }
        if (TObjEneDD_ST_check_target_visible(e)) {
            if (e->motion_index == 14)
                gib_look_at_target(e);
            else
                e->head_angle = 0;
        } else
            gib_retarget(e);
        ((FnL)VT(e, 108))(e);
        gib_update_spheres(e);
        break;
    }
}

static void gib_ph_wander(Gib *e, long step) {              // 8 (GC 800CFA10)
    switch (step) {
    case 4: {
        e->motion_index = 1;
        enemy_set_ai_state(e, 8);
        ((Fn)VT(e, 102))(e);
        e->c1 = 0;
        e->c0 = 0;
        e->c2 = (long)(entity_rand_float(e) * 20.0f);
        e->near_target = 0;
        long a = (long)(entity_rand_float(e) * 65536.0f);
        float r = entity_rand_float(e) * 120.0f;
        e->target_pt.x = r * njSin(a) + e->group_home.x;
        e->target_pt.z = r * njCos(a) + e->group_home.z;
        e->target_speed = entity_rand_float(e) * 0.7f + 0.3f;
        e->current_speed = 0.0f;
        e->f0 = chord_to_radius(0x200, e->target_speed) + 2.0f;
        TObjEneDD_ST_update_target_direction(e);
        break;
    }
    case 3:
        if (e->near_target)
            gib_run_or_zigzag(e);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (gib_retarget(e)) {
            float dx = e->target_ent->pos.x - e->pos.x;
            float dz = e->target_ent->pos.z - e->pos.z;
            if (dz * dz + dx * dx < 22500.0f)
                e->near_target = 1;
            gib_look_at_target(e);
        } else
            gib_turn_head(e, e->angle_y);
        switch (e->c0) {
        case 0:
            gib_steps_12_28(e);
            TObjEneDD_ST_update_target_direction(e);
            gib_approach(e, 0.05f);
            e->c1++;
            if (e->target_dist < e->f0 || e->c1 > 100) {
                e->c0 = 1;
                e->target_speed = 0.0f;
            } else if (enemy_is_blocked_for(e, 20)) {
                e->c1 = 0;
                gib_pick_wander_destination(e);
                e->target_speed = entity_rand_range(e, 0.3f, 1.0f);
                e->f0 = chord_to_radius(0x200, e->target_speed) + 2.0f;
            }
            e->motion_speed = e->current_speed * 1.05f;
            enemy_turn_and_move_slide_snap_floor(e, (long)(e->current_speed * 512.0f), e->current_speed);
            break;
        case 1:
            gib_steps_12_28(e);
            TObjEneDD_ST_update_target_direction(e);
            gib_approach(e, 0.02f);
            if (e->current_speed <= 0.1f) {
                e->c0 = 2;
                e->c1 = (long)entity_rand_range(e, 240.0f, 360.0f);
                e->motion_index = 0;
            }
            e->motion_speed = e->current_speed * 1.05f;
            enemy_turn_and_move_slide_snap_floor(e, (long)(e->current_speed * 512.0f), e->current_speed);
            break;
        default:
            e->motion_index = 0;
            e->c1--;
            if (e->c1 < 1) {
                gib_pick_wander_destination(e);
                e->target_speed = entity_rand_range(e, 0.3f, 1.0f);
                e->current_speed = 0.0f;
                e->f0 = chord_to_radius(0x200, e->target_speed) + 2.0f;
                e->c0 = 0;
                e->motion_index = 1;
            }
            ((FnL)VT(e, 108))(e);
            break;
        }
        gib_end_frame(e);
        break;
    }
}

// tirage du sort en courant (GC : tous les 50 unités parcourues)
static void gib_run_draw(Gib *e) {
    e->run_accum += e->current_speed;
    if (e->run_accum >= 50.0f) {
        e->run_accum -= 50.0f;
        if (entity_rand_float(e) < e->runfoie_chance)
            e->c0 = 1;
    }
}

static long gib_close_after_motion(Gib *e) {
    return TObjMotion_frame_reached(e, e->motion_frame_count - 1.0001f) && e->target_dist < 90.0f;
}

static void gib_ph_run(Gib *e, long step) {                 // 9 (GC 800CF794)
    switch (step) {
    case 4:
        e->motion_index = 2;
        enemy_set_ai_state(e, 9);
        ((Fn)VT(e, 102))(e);
        e->target_speed = 1.6f;
        e->c0 = 0;
        break;
    case 3:
        if (!e->target_ent)
            TObjEnemy_set_phase(e, 8);
        else if (enemy_is_blocked_for(e, 10))
            TObjEnemy_set_phase(e, 10);
        else if (e->c0 == 1)
            TObjEnemy_set_phase(e, 20);
        else if (gib_close_after_motion(e))
            TObjEnemy_set_phase(e, 11);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (TObjMotion_frame_reached(e, 13.0f))
            gib_step(e);
        if (e->motion_index == 2)
            gib_steps_10(e);
        if (TObjEneDD_ST_check_target_visible_or_any(e)) {
            TObjEneDD_ST_target_point_from_target(e);
            TObjEneDD_ST_update_target_direction(e);
            if (TObjMotion_frame_reached(e, 18.0f))
                e->current_speed = 4.0f;
            if (e->motion_frame < 10.0f || e->motion_frame > 18.0f) {
                e->current_speed *= 0.9f;
                enemy_turn_and_move_slide_snap_floor(e, (long)(e->current_speed * 768.0f), e->current_speed);
            } else
                enemy_turn_and_move_slide_snap_floor(e, (long)(e->current_speed * 768.0f), 1.0f);
            gib_run_draw(e);
            gib_look_at_target(e);
            gib_end_frame(e);
        }
        break;
    }
}

static void gib_ph_zigzag(Gib *e, long step) {              // 10 (GC 800CF484)
    switch (step) {
    case 4:
        e->motion_index = 3;
        enemy_set_ai_state(e, 10);
        ((Fn)VT(e, 102))(e);
        e->target_speed = 2.0f;
        e->c0 = 0;
        e->c1 = 0;
        gib_side_dir(e, 0x1C71, &e->v1, &e->a0);
        e->v0 = e->v1;
        e->a1 = e->a0;
        break;
    case 3:
        if (!e->target_ent)
            TObjEnemy_set_phase(e, 8);
        else if (e->c0 == 1)
            TObjEnemy_set_phase(e, 20);
        else if (gib_close_after_motion(e))
            TObjEnemy_set_phase(e, 11);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (TObjEneDD_ST_check_target_visible_or_any(e)) {
            if (TObjMotion_frame_reached(e, 13.0f))
                gib_step(e);
            gib_steps_10(e);
            if (TObjMotion_frame_reached(e, 10.0f)) {
                TObjEneDD_ST_target_point_from_target(e);
                TObjEneDD_ST_update_target_direction(e);
                if (e->c1 == 0) {
                    e->c1 = 1;
                    gib_side_dir(e, -0x1C71, &e->v1, &e->a0);
                } else {
                    e->c1 = 0;
                    gib_side_dir(e, 0x1C71, &e->v1, &e->a0);
                }
            }
            if (TObjMotion_frame_reached(e, e->motion_frame_count - 1.0001f)) {
                e->v0 = e->v1;
                e->a1 = e->a0;
            }
            e->angle_y = (short)angle_approach(e->angle_y, e->a1, 0x800);
            if (TObjMotion_frame_reached(e, 18.0f))
                e->current_speed = 6.0f;
            if (e->motion_frame < 10.0f || e->motion_frame > 18.0f) {
                e->current_speed *= 0.9f;
                gib_move(e, e->v0.x, e->v0.z, e->current_speed);
            } else
                gib_move(e, e->v0.x, e->v0.z, 1.0f);
            gib_run_draw(e);
            gib_look_at_target(e);
            gib_end_frame(e);
        }
        break;
    }
}

static void gib_ph_strafe(Gib *e, long step) {              // 11 (GC 800CEEB0)
    Vec3f *center = &e->v0;
    Vec3f *dir = &e->v1;
    switch (step) {
    case 4:
        e->motion_index = 1;
        enemy_set_ai_state(e, 11);
        ((Fn)VT(e, 102))(e);
        e->target_speed = 0.7f;
        e->c0 = e->c1 = e->c2 = e->c3 = 0;
        e->a0 = 0;
        e->f0 = e->f1 = 0.0f;
        center->x = center->y = center->z = 0.0f;
        dir->x = dir->y = dir->z = 0.0f;
        enemy_enable_obstacle_probe(e);
        break;
    case 3: {
        Ent *t = e->target_ent;
        if (!t) {
            TObjEnemy_set_phase(e, 8);
        } else if (e->c0 >= 451) {
            e->c0 = 0;
            if (entity_rand_float(e) < 0.5f)
                gib_jump_or_back(e);
        } else if (e->c0 > 45) {
            float dz = e->pos.z - t->pos.z;
            float dx = e->pos.x - t->pos.x;
            float d = dx * dx + dz * dz;
            if (!(d < 10000.0f))
                gib_run_or_zigzag(e);
            else if (d < 900.0f)
                gib_jump_or_back(e);
            else if (njSin(t->angle_y) * dir->x + njCos(t->angle_y) * dir->z < njCos(0x6AAA))
                gib_jump_or_back(e);
        }
        break;
    }
    case 0:
        TObjMotion_advance_motion(e);
        if (TObjEneDD_ST_check_target_visible_or_any(e)) {
            if (e->c2 == 0) {
                Vec3f fwd, d;
                e->c2 = 1;
                *center = e->target_ent->pos;
                float dx = e->pos.x - center->x;
                float dz = e->pos.z - center->z;
                float sq = dx * dx + dz * dz;
                float inv = njInvertSqrt(sq);
                dir->x = dx * inv;
                dir->y = 0.0f;
                dir->z = dz * inv;
                e->f0 = sq * inv;
                e->f1 = entity_rand_range(e, 50.0f, 80.0f);
                fwd.x = njSin(e->angle_y);
                fwd.y = 0.0f;
                fwd.z = njCos(e->angle_y);
                d.x = e->target_ent->pos.x - e->pos.x;
                d.y = 0.0f;
                d.z = e->target_ent->pos.z - e->pos.z;
                e->a0 = vec_cross_y_is_negative(&fwd, &d) ? -1 : 1;
            }
            e->c0++;
            gib_steps_12_28(e);
            if (e->c3 > 0) {
                e->c3--;
                if (e->a0 > 0)
                    e->f0 -= 0.5f;
                else
                    e->f0 += 0.5f;
            } else {
                float d = e->f0 - e->f1;
                if (d > 0.2f)
                    e->f0 -= 0.2f;
                else if (d < -0.2f)
                    e->f0 += 0.2f;
                else
                    e->f0 = e->f1;
            }
            if (e->c2 == 1) {
                float mx, mz;
                e->target_speed = 0.7f;
                gib_approach(e, 0.12f);
                float dx = e->pos.x - center->x;
                float dz = e->pos.z - center->z;
                float inv = njInvertSqrt(dx * dx + dz * dz);
                dir->x = dx * inv;
                dir->y = 0.0f;
                dir->z = dz * inv;
                if (e->a0 >= 0) {
                    mx = dir->z;
                    mz = -dir->x;
                } else {
                    mx = -dir->z;
                    mz = dir->x;
                }
                if (enemy_is_blocked_for(e, 1))
                    enemy_enable_obstacle_probe(e);
                else
                    enemy_disable_obstacle_probe(e);
                gib_move(e, mx, mz, e->current_speed);
                if (enemy_is_blocked_for(e, 10)) {
                    e->c1 = 0;
                    e->c2 = 2;
                }
            } else if (e->c2 == 2) {
                e->target_speed = 0.5f;
                gib_approach(e, 0.12f);
                e->c1++;
                long a = e->c1 < 40 ? e->angle_y + e->a0 * 0x800 : e->angle_y;
                float mx = njSin(a);
                float mz = njCos(a);
                if (enemy_is_blocked_for(e, 2)) {
                    e->c1 = 0;
                    enemy_enable_obstacle_probe(e);
                } else
                    enemy_disable_obstacle_probe(e);
                gib_move(e, mx, mz, e->current_speed);
                if (e->c1 >= 80)
                    e->c2 = 0;
            }
            e->angle_y = (short)angle_approach(e->angle_y,
                                               BAMS(atan2f(e->pos.x - e->prev_pos.x, e->pos.z - e->prev_pos.z)), 0x200);
            e->motion_speed = e->current_speed * 1.05f;
            gib_look_at_target(e);
            gib_end_frame(e);
            if (e->spheres->flags & 0x700000)
                e->c3 = 20;
        }
        break;
    case 5:
        enemy_disable_obstacle_probe(e);
        break;
    }
}

static void gib_ph_jump_attack(Gib *e, long step) {         // 12 (GC 800CEBA0)
    switch (step) {
    case 4:
        e->motion_index = 10;
        enemy_set_ai_state(e, 14);
        ((Fn)VT(e, 102))(e);
        e->gflags &= ~2;
        e->c0 = 0;
        e->c1 = 0;
        e->a0 = gib_aim_jump(e);
        e->a1 = 0;
        if (e->target_dist > 40.0f)
            e->target_dist = 40.0f;
        e->current_speed = e->target_speed = e->target_dist / 14.666667f;
        e->near_target = 0;
        break;
    case 3:
        if (e->c0 == 1)
            TObjEnemy_set_phase(e, 14);
        break;
    case 0:
        if (e->c0 == 0) {
            TObjMotion_advance_motion(e);
            if (e->motion_ctrl & 0x10)
                e->c0 = 1;
            gib_steps_7_28(e);
            if (TObjMotion_frame_reached(e, 8.0f))
                SE(e, GSE_JUMP);
            if (TObjMotion_frame_reached(e, 22.0f)) {
                SE(e, GSE_LAND);
                e->near_target = 0;
                Ent *t = e->target_ent;
                if (TObjEneDD_ST_check_target_visible(e)
                    && ((long (*)(void *, void *, float))VT(t, 22))(t, e, 1.0f)) {
                    ((float (*)(void *, void *, float))VT(t, 24))(t, e, 1.0f);
                    ((void (*)(void *, void *, float))VT(t, 27))(t, e, 7.0f);
                    e->near_target = 1;
                    if (is_ultimate_difficulty() && !(entity_rand_float(e) > 0.1f)) {
                        if (e->is_leader)
                            entity_knock_back_target_kind16(e, t);
                        else
                            entity_knock_back_target_kind17(e, t);
                    }
                }
            }
            gib_approach(e, 0.1f);
            e->angle_y = (short)angle_approach(e->angle_y, e->a0, 0x1000);
            gib_turn_head(e, e->angle_y);
            if (e->motion_frame > 28.0f) {
                if (!e->near_target) {
                    e->current_speed *= 0.8f;
                    gib_move(e, e->target_dir.x, e->target_dir.z, e->current_speed);
                }
            } else
                gib_move(e, e->target_dir.x, e->target_dir.z, e->current_speed);
        }
        gib_end_frame(e);
        break;
    }
}

static void gib_ph_arc_run(Gib *e, long step) {             // 13 (GC 800CE940)
    switch (step) {
    case 4:
        e->motion_index = 1;
        enemy_set_ai_state(e, 13);
        ((Fn)VT(e, 102))(e);
        e->target_speed = 1.6f;
        e->c0 = 0;
        e->v1 = e->pos;
        chord_to_radius(0x200, 1.6f);                        // GC : résultat non gardé (rayon f0 inchangé)
        e->a1 = e->angle_y;
        if (entity_is_alive(e->target_ent)) {
            Vec3f fwd, d;
            fwd.x = njSin(e->angle_y);
            fwd.y = 0.0f;
            fwd.z = njCos(e->angle_y);
            d.x = e->target_ent->pos.x - e->pos.x;
            d.y = 0.0f;
            d.z = e->target_ent->pos.z - e->pos.z;
            e->a0 = vec_cross_y_is_negative(&fwd, &d) ? 0x5000 : -0x5000;
        } else
            e->a0 = entity_rand_float(e) < 0.5f ? 0x5000 : -0x5000;
        e->a0 += e->a1;
        break;
    case 3:
        if (!e->target_ent || e->c0 > 150)
            TObjEnemy_set_phase(e, 8);
        else if (e->target_dist < e->f0)
            TObjEnemy_set_phase(e, 11);
        break;
    case 0:
        e->c0++;
        TObjMotion_advance_motion(e);
        if (TObjEneDD_ST_check_target_visible_or_any(e)) {
            gib_steps_12_28(e);
            e->a0 = angle_approach(e->a0, e->a1, 0x100);
            e->target_pt.x = e->v1.x + njSin(e->a0) * 90.0f;
            e->target_pt.z = e->v1.z + njCos(e->a0) * 90.0f;
            TObjEneDD_ST_update_target_direction(e);
            gib_approach(e, 0.2f);
            e->motion_speed = e->current_speed * 1.05f;
            enemy_turn_and_move_slide_snap_floor(e, 0x500, e->current_speed);
            gib_look_at_target(e);
            gib_end_frame(e);
        }
        break;
    }
}

static void gib_ph_escape(Gib *e, long step) {              // 14 (GC 800CE65C)
    switch (step) {
    case 4:
        e->motion_index = 0;
        enemy_set_ai_state(e, 14);
        ((Fn)VT(e, 102))(e);
        e->c0 = 0;
        e->a0 = 0;
        e->c1 = 0;
        break;
    case 3:
        if (e->c0 == 2)
            TObjEnemy_set_phase(e, e->target_ent ? 11 : 8);
        break;
    case 0:
        TObjMotion_advance_motion(e);
        if (e->c0 == 0) {
            e->a0 = (e->c1 >> 1) * 0x1000 + 0x1800;
            if (e->c1 & 1)
                e->a0 = -e->a0;
            if (!(e->entity_id & 1))
                e->a0 = -e->a0;
            e->a0 += e->angle_y;
            e->c1++;
            if (e->c1 > 8)
                e->c0 = 2;
            float dx = njSin(e->a0) * 16.0f;
            float dz = njCos(e->a0) * 16.0f;
            Colli *c = e->attack_colli;
            if (c == 0)
                break;
            c->pos.x = e->pos.x + dx;
            c->pos.y = e->pos.y;
            c->pos.z = e->pos.z + dz;
            entity_collide_with_players_and_enemies(c);
            if (c->spheres->flags & 0x700000)
                break;
            dx *= 2.0f;
            dz *= 2.0f;
            if (enemy_probe_obstacle_ahead(e, dx, dz, 1.0f))
                break;
            Vec3f p = e->center;
            p.x += dx;
            p.z += dz;
            if (csnVectorUnder(&p, &e->floor_hit, 21)) {
                e->c0 = 1;
                e->motion_index = 16;
                e->target_dir.x = njSin(e->a0);
                e->target_dir.y = 0.0f;
                e->target_dir.z = njCos(e->a0);
            }
        } else if (e->c0 == 1) {
            if (e->motion_ctrl & 0x10) {
                gib_find_target(e);
                e->c0 = 2;
            }
            gib_steps_10(e);
            gib_move(e, e->target_dir.x, e->target_dir.z, 1.8f);
            e->angle_y = angle_approach(e->angle_y, e->a0, 0xF00);
            gib_turn_head(e, e->a0);
            gib_end_frame(e);
        }
        break;
    }
}

static void gib_ph_rage(Gib *e, long step) {                // 15 (GC 800CE528)
    switch (step) {
    case 4:
        ((Fn)VT(e, 102))(e);
        enemy_set_ai_state(e, 8);
        e->motion_index = 9;
        e->c0 = 0;
        break;
    case 3:
        if (e->motion_ctrl & 0x10)
            TObjEnemy_set_phase(e, 8);
        break;
    case 0: {
        TObjMotion_advance_motion(e);
        gib_turn_head(e, e->angle_y);
        if (TObjMotion_frame_reached(e, 10.0f))
            SE(e, GSE_RAGE);
        e->c0++;
        long kind = e->c0 == 30 ? 10 : e->c0 == 40 ? 9 : 0;   // GC : 10 puis 9, quantité 1.5
        if (kind) {
            Ent *p = get_entity_by_id(e->leader_id);
            if (p) {
                DamageArg d;
                d.kind = kind;
                d.amount = 1.5f;
                ((void (*)(void *, void *, long, DamageArg))VT(e, 25))(e, p, 0, d);
            }
        }
        gib_end_frame(e);
        break;
    }
    }
}

static void gib_ph_flinch(Gib *e, long step) {              // 16 (GC 800CE338)
    Vec3f v;
    switch (step) {
    case 4:
        ((Fn)VT(e, 102))(e);
        enemy_spawn_hit_effect_stub(e, 0xF1);
        e->c1 = 0;
        e->a0 = 0;
        e->motion_index = 6;
        e->c0 = 0;
        if (e->prev_hp - e->current_hp < 20)
            SE(e, GSE_HIT);
        enemy_enable_obstacle_probe(e);
        break;
    case 3:
        if (e->motion_ctrl & 0x10) {
            switch (e->resume_phase) {
            case 12: TObjEnemy_set_phase(e, 14); break;
            case 3: TObjEnemy_set_phase(e, 8); break;
            default: TObjEnemy_set_phase(e, e->resume_phase); break;
            }
        }
        break;
    case 0: {
        TObjMotion_advance_motion(e);
        v = e->velocity;
        float sp = vec3_normalize_xz(&v);
        gib_move(e, v.x, v.z, sp);
        if (e->c0 == 0) {
            e->velocity.x *= 0.5f;
            e->velocity.z *= 0.5f;
        } else {
            e->velocity.x *= 0.9f;
            e->velocity.z *= 0.9f;
            e->angle_y = (short)angle_approach(e->angle_y, e->a0, 0x300);
            if (TObjMotion_frame_reached(e, 26.0f))
                gib_step(e);
        }
        gib_end_frame(e);
        break;
    }
    case 5:
        TObjEnemy_clear_damage_state(e);
        enemy_disable_obstacle_probe(e);
        break;
    }
}

static void gib_ph_dying(Gib *e, long step) {               // 17 (GC 800CE028)
    Vec3f v;
    switch (step) {
    case 4: {
        ((Fn)VT(e, 102))(e);
        enemy_on_defeated(e);
        SE(e, GSE_DEATH);
        e->motion_index = 11;
        enemy_spawn_hit_effect_stub(e, 0xF1);
        e->c0 = 0;
        e->a0 = e->angle_y;
        MotionDef *md = &e->motion_table[7];
        NjMotion *m = e->motion_list[md->bml].motion;
        e->f0 = m ? 28.0f / ((float)(m->nb_frame - 1) / md->speed) : 1.0f;
        e->sink = 0.0f;
        e->wall_margin = 0.0f;
        if (e->is_leader) {
            for (GibNode *n = gib_all.head; n; n = n->next) {
                Gib *w = (Gib *)get_entity_by_id(n->id);
                if (w && w != e && w->group == e->group) {
                    w->rage_timer = (long)(entity_rand_float(e) * 50.0f) + 20;
                    w->rage_killer = e->killer_id;
                }
            }
        }
        enemy_enable_obstacle_probe(e);
        break;
    }
    case 3:
        if (e->c0 == 2)
            TObjEnemy_set_phase(e, 18);
        break;
    case 0:
        if (e->c0 == 0) {
            TObjMotion_advance_motion(e);
            if (e->motion_ctrl & 0x10) {
                Vec3f d;
                e->c0 = 1;
                d.x = 0.0f;
                d.y = 0.0f;
                d.z = -10.0f;
                rotate_point_2d(&d.x, &d.z, e->angle_y);
                njAddVector(&d, &e->pos);
                if (e->is_leader)
                    TDeadSpot_create(&d, 50);
                else
                    TDeadSpot_create_type2_medium(&d, 50);
                enemy_death_effect_e4_on_floor(&d, 70);
            }
            e->angle_y = (short)angle_approach(e->angle_y, e->a0, 0x300);
            if (e->wall_margin < 28.0f)
                e->wall_margin += e->f0;
            v = e->velocity;
            float sp = vec3_normalize_xz(&v);
            enemy_move_probe_to_wall_snap_floor(e, v.x, v.z, sp);
            if (TObjMotion_frame_reached(e, 26.0f))
                gib_step(e);
            e->velocity.x *= 0.8f;
            e->velocity.z *= 0.8f;
            gib_turn_head(e, e->angle_y);
            gib_update_spheres(e);
        } else if (e->c0 == 1) {
            e->pos.y -= 0.1f;
            e->sink += 0.1f;
            if (e->sink > 20.0f)
                e->c0 = 2;
        }
        break;
    case 5:
        enemy_disable_obstacle_probe(e);
        break;
    }
}

static void gib_ph_despawn(Gib *e, long step) {             // 18 (GC 800CD580)
    if (step == 3)
        e->flags |= 1;
}

static void gib_ph_back_jump(Gib *e, long step) {           // 19 (GC 800CDB60)
    switch (step) {
    case 4: {
        e->motion_index = 12;
        enemy_set_ai_state(e, 14);
        ((Fn)VT(e, 102))(e);
        e->gflags &= ~2;
        e->c0 = 0;
        e->a1 = 0;
        long off[3];
        off[0] = (long)(entity_rand_float(e) * 3.0f) - 1;
        long b = (long)(entity_rand_float(e) * 2.0f);
        off[1] = b - 1;
        if (b - 1 <= off[0])
            off[1] = b;
        off[2] = -(off[0] + off[1]);
        e->target_dir.x = e->target_dir.y = e->target_dir.z = 0.0f;
        e->target_dist = 0.0f;
        if (gib_find_target(e)) {
            TObjEneDD_ST_target_point_from_target(e);
            TObjEneDD_ST_update_target_direction(e);
            e->a0 = BAMS(atan2f(e->target_dir.x, e->target_dir.z));
            for (long i = 0; i < 3; i++) {
                long o = off[i] * 0x1FFF;
                long a = e->a0 + o + 0x8000;
                if (gib_probe_sphere(e, 160.0f, a))
                    continue;
                float dx = njSin(a) * 60.0f * 2.0f;
                float dz = njCos(a) * 60.0f * 2.0f;
                if (enemy_probe_obstacle_ahead(e, dx, dz, 1.0f))
                    continue;
                Vec3f p = e->center;
                p.x += dx;
                p.z += dz;
                if (csnVectorUnder(&p, &e->floor_hit, 21)) {
                    e->target_dir.x = njSin(a);
                    e->target_dir.y = 0.0f;
                    e->target_dir.z = njCos(a);
                    e->target_dist = 60.0f;
                    e->a0 += o / 2;
                    break;
                }
            }
        }
        e->current_speed = e->target_speed = e->target_dist / 33.0f;
        e->c0 = 0;
        ((Fn)VT(e, 97))(e);                                   // invincible pendant le saut
        break;
    }
    case 3:
        if (e->c0 == 1)
            TObjEnemy_set_phase(e, entity_rand_float(e) < e->backfoie_chance ? 20 : 8);
        break;
    case 0:
        if (e->c0 == 0) {
            TObjMotion_advance_motion(e);
            if (e->motion_ctrl & 0x10)
                e->c0 = 1;
            gib_steps_7_28(e);
            if (TObjMotion_frame_reached(e, 8.0f))
                SE(e, GSE_BACK);
            if (TObjMotion_frame_reached(e, 33.0f)) {
                ((Fn)VT(e, 98))(e);
                collision_hit_list_clear();
                entity_collide_with_players(e);
                // GC : le test lit les drapeaux de la sphère d'attaque, qui n'a pas été testée ici
                if (e->attack_colli && (e->attack_colli->spheres->flags & 0x100000)) {
                    for (long i = 0; i < 16; i++) {
                        Ent *t = collision_hit_list[i];
                        if (!t)
                            break;
                        if (((long (*)(void *, void *, float))VT(t, 22))(t, e, 1.0f)) {
                            ((void (*)(void *, void *, float))VT(t, 27))(t, e, 1.0f);
                            ((float (*)(void *, void *, float))VT(t, 24))(t, e, 1.0f);
                        }
                    }
                }
            }
            gib_approach(e, 0.1f);
            e->angle_y = (short)angle_approach(e->angle_y, e->a0, 0x1000);
            gib_turn_head(e, e->angle_y);
            if (e->motion_frame <= 33.0f)
                gib_move(e, e->target_dir.x, e->target_dir.z, e->current_speed);
        }
        gib_end_frame(e);
        break;
    case 5:
        gib_retarget(e);
        ((Fn)VT(e, 98))(e);
        break;
    }
}

static void gib_cast(Gib *e) {
    Vec3f p, dir, to;
    long r;
    p.x = 0.0f;
    p.y = 15.0f;
    p.z = 12.0f;
    njPushMatrix(_nj_unit_matrix_);
    njRotateY(0, e->angle_y);
    njCalcVector(0, &p, &p);
    njPopMatrixEx();
    njAddVector(&p, &e->center);
    BpAttack *atk = e->bp_attack;
    long half = atk ? atk->half_angle : 0x2000;
    Ent *t = e->target_ent;
    if (t) {
        dir = e->target_pt;
        njSubVector(&dir, &e->center);
        r = entity_turn_toward_direction(e, e->variant_params->turn, &dir);
    } else
        r = half;
    long aimed = r < half / 2 && t;
    long lvl = gib_tech_level(e);
    if (difficulty == 3) {
        if (e->is_leader) {
            if (aimed)
                TTecMegid_create_cast(e, &p, &e->target_pt, lvl);
            else
                TTecMegid_create(e, &p, e->angle_y, lvl);
            snd_play_se_at_pos(0x2000B, &p, 0, 0);               // GC 0x4002A60B
        } else {
            if (aimed) {
                e->zonde_targets.count = 1;
                e->zonde_targets.slots[0].id = t->entity_id;
                e->zonde_targets.slots[0].active = 0;
                TTecGiZonde_create(e, &p, &e->zonde_targets, lvl);
            } else {
                TParticleCtrl_spawn_once(&p, 0xB9);
                TParticleCtrl_spawn_once(&p, 0xBA);
                dir.x = 0.0f;
                dir.y = 0.0f;
                dir.z = 1.0f;
                njPushMatrix(_nj_unit_matrix_);
                njRotateY(0, e->angle_y);
                njCalcVector(0, &dir, &dir);
                njPopMatrixEx();
                void *z = THeap_heap_alloc(obj_heap, 0x298);
                if (z)
                    TTecZondeEff_ctor2(z, tl_07, &p, &dir, 0x14000000, 20, atk ? atk->range : 100.0f, 1.8f);
            }
            snd_play_se_at_pos(0x20008, &p, 0, 0);               // GC 0x4002A408
        }
    } else {
        if (e->is_leader)
            TTecGiBarta_create(e, &p, e->angle_y, lvl);
        else if (aimed) {
            to = t->center;
            TTecFoie_create_cast(e, &p, &to, lvl);
        } else
            TTecFoie_create(e, &p, e->angle_y, lvl);
        if (!e->is_leader) {
            Vec3i rot;
            dir.x = 0.0f;
            dir.y = 0.0f;
            dir.z = 1.0f;
            njPushMatrix(_nj_unit_matrix_);
            njRotateY(0, e->angle_y);
            njCalcVector(0, &dir, &dir);
            njPopMatrixEx();
            rot.x = BAMS(atan2f(dir.z, njSqrt(dir.x * dir.x + dir.y * dir.y)));
            rot.y = 0;
            rot.z = -BAMS(atan2f(dir.x, dir.y));
            TParticleCtrl_spawn_once_rot(&p, &rot, 0xCC);
        }
    }
}

static void gib_ph_cast(Gib *e, long step) {                // 20 (GC 800CD5BC)
    switch (step) {
    case 4:
        e->motion_index = 0;
        enemy_set_ai_state(e, 14);
        ((Fn)VT(e, 102))(e);
        e->gflags &= ~2;
        TObjEneDD_ST_target_point_from_target(e);
        e->c0 = 0;
        break;
    case 3:
        if (e->c0 == 2)
            TObjEnemy_set_phase(e, 8);
        break;
    case 0:
        e->center.x = e->pos.x;
        e->center.y = e->pos.y + (e->stats ? e->stats->height * 0.5f : 10.0f);
        e->center.z = e->pos.z;
        if (e->c0 == 1) {
            TObjMotion_advance_motion(e);
            if (e->motion_ctrl & 0x10)
                e->c0 = 2;
            if (TObjMotion_frame_reached(e, 15.0f))
                gib_cast(e);
        } else if (!e->target_ent) {
            TObjEnemy_set_phase(e, 8);
        } else {
            long r;
            Vec3f d;
            if (entity_try_set_destination(e, e->target_pt)) {
                entity_save_position_if_on_floor(e, e->center);
                r = entity_turn_toward_destination(e, e->variant_params->turn);
                entity_set_velocity_from_angle(e, e->variant_params->speed, e->angle_y);
                ((FnL)VT(e, 108))(e);
            } else {
                d = e->target_pt;
                njSubVector(&d, &e->center);
                r = entity_turn_toward_direction(e, e->variant_params->turn, &d);
            }
            if (r < 0x100) {
                e->c0 = 1;
                e->motion_index = 13;
            } else
                e->motion_index = 1;
        }
        entity_collide_with_players_and_enemies(e);
        break;
    }
}

static void gib_run_phase(Gib *e, long phase, long step) {
    switch (phase) {
    case 0: gib_ph_start(e, step); break;
    case 1: gib_ph_jump_appear(e, step); break;
    case 2: gib_ph_spot_appear(e, step); break;
    case 3: gib_ph_idle(e, step); break;
    case 5: gib_ph_wait(e, step); break;
    case 6: gib_ph_roar(e, step); break;
    case 7: gib_ph_leader_roar(e, step); break;
    case 8: gib_ph_wander(e, step); break;
    case 9: gib_ph_run(e, step); break;
    case 10: gib_ph_zigzag(e, step); break;
    case 11: gib_ph_strafe(e, step); break;
    case 12: gib_ph_jump_attack(e, step); break;
    case 13: gib_ph_arc_run(e, step); break;
    case 14: gib_ph_escape(e, step); break;
    case 15: gib_ph_rage(e, step); break;
    case 16: gib_ph_flinch(e, step); break;
    case 17: gib_ph_dying(e, step); break;
    case 18: gib_ph_despawn(e, step); break;
    case 19: gib_ph_back_jump(e, step); break;
    case 20: gib_ph_cast(e, step); break;
    }
}

// ---- rendu (slot 2) ----------------------------------------------------------------------------
static void gib_head_cb(void *node) {                     // nœuds 48 et 49 : tête (GC 800CD538)
    (void)node;
    if (gib_head_node >= 48 && gib_head_node < 50)
        njRotateY(0, gib_head_turn);
    gib_head_node++;
}

static void gib_render(Gib *e) {
    if (is_edit_mode())
        return;
    if ((e->gflags & 2) || e->phase == 18)
        return;
    long cam = 0;
    if (e->is_leader) {
        camera_fade_update(&e->cam_fade);
        cam = camera_fade_check(&e->cam_fade, &e->center) == 1;
    }
    long vis;
    if (is_online_game())
        vis = ((long (*)(void *, float, float, float))VT(e, 12))(e, 155.0f, 310.0f, 20.0f);
    else
        vis = ((long (*)(void *, float, float))VT(e, 11))(e, 400.0f, 20.0f) ? 1 : 0;
    if (vis) {
        if (e->phase != 17) {
            long ax, az;
            vec3_to_angles_bams(&e->floor_normal, &ax, &az);
            njPushMatrixEx();
            njTranslateEx(&e->pos);
            njTranslate(0, 0.0f, 0.3f, 0.0f);
            njRotateZ(0, az);
            njRotateX(0, ax);
            njRotateY(0, e->angle_y);
            njTranslate(0, 0.0f, 0.0f, -3.0f);
            njScale(0, 2.0f, 1.0f, 3.0f);
            njRotateX(0, -0x4000);
            draw_shadow_sprite();
            njPopMatrixEx();
        }
        TObjEneDD_set_simple_light(e);
        njSetTexture(e->texlist);
        njPushMatrixEx();
        long appear = e->phase == 1 || e->phase == 2;
        if (appear || cam) {
            saved_nj_control_3d_flag = _nj_control_3d_flag_;
            saved_nj_constant_attr_and = _nj_constant_attr_and_;
            saved_nj_constant_attr_or = _nj_constant_attr_or_;
            if (appear)
                ((Fn)e->fade.vt[2 + FADE_BEGIN])(&e->fade);
            else
                ((Fn)e->cam_fade.vt[2 + FADE_BEGIN])(&e->cam_fade);
        }
        njTranslateEx(&e->pos);
        njRotateY(0, e->angle_y);
        njTranslate(0, 0.0f, 0.0f, -10.0f);
        if (e->is_leader)
            njScale(0, 1.5f, 1.5f, 1.5f);
        else
            njScale(0, 2.0f, 2.0f, 2.0f);
        gib_head_node = 0;
        gib_head_turn = -(e->head_angle / 2);
        set_object_node_callback(gib_head_cb);
        nj_control_3d_clear_0x400();
        enemy_draw_select_render_state();
        if (vis == 1)
            entity_draw_simple_motion(e);
        else
            entity_draw_easy_motion(e);
        set_object_node_callback(0);
        if (appear || cam) {
            if (appear)
                ((Fn)e->fade.vt[2 + FADE_END])(&e->fade);
            else
                ((Fn)e->cam_fade.vt[2 + FADE_END])(&e->cam_fade);
            _nj_constant_attr_and_ = saved_nj_constant_attr_and;
            _nj_constant_attr_or_ = saved_nj_constant_attr_or;
            _nj_control_3d_flag_ = saved_nj_control_3d_flag;
        }
        njPopMatrixEx();
        TObjEneDD_restore_area_light(e);
    }
    FUN_8c39ec04();
}

}
