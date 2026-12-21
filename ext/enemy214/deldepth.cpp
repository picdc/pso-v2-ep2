// Phase 214 (docs/dc/332-deldepth.md) : Deldepth (type 0xDB) de PSO Ep1&2 GameCube sur le DC, et sa mine.
//
// Réécriture DC de TObjEneDelDepth et TObjEneDelDepthBomb (GC 803125CC..803159EC), d'après l'étude de comportement
// de la phase (faits lus dans PsoV3.dol). Aucun code GC recopié. Deldepth est un clone du Pofuilly Slime : la
// classe DC prouvée octet pour octet (decomp/tests/mwshc/units/TObjEneSlimeOne.cpp, slime_anim.cpp, même parent
// TObjEnemy) a servi de modèle pour les appels du jeu, et pour chaque point incertain.
//
// Objet : TObjEnemy (0x390) + champs propres (include/deldepth.h), 0x3F8 octets ; parent TObjControl (0x24).
// Vtable : copie de celle de TObjEnemy DC (8C26C4FC, 2 + 89 mots) faite au chargement ; slots propres : 0..2,
// 13 (nom), 69..71 (raté, touché, mort). La mine : même copie, slots 0..2 et 13.
// États (numéros GC) : 0 caché, 1 émersion, 2 plongée, 3 nage, 4 disque -> corps, 5 corps -> disque, 6 rotation,
// 7 toupie (confusion), 8 visée, 9 Barta / Megid, 10 mine, 11 attaque ratée, 12 recul, 13 mort, 14 chute
// (jamais atteint, comme au GC : non porté).
// Placement : param1 + 0,6 (au moins 0) = vitesse horizontale de la mine. Les autres paramètres ne sont pas lus.
// @flags -O4
// @bml214 gsl_seabed01.gsl bm_ene_del_depth.bml zone214_deld.bml
// @se214 0x4003A820 0x4003A822 0x4003A321 0x4003A81D
#include "include/enemy214.h"
#include "include/deldepth.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04;                                       // 8C45C994
extern unsigned long difficulty;                          // 8C480EC0
extern unsigned long frame_counter;                       // 8C428D44
extern DdObj *collision_hit_list[16];                     // 8C478380
extern DdEnemyState *map_enemy_states;                    // 8C47F810
extern unsigned long _nj_control_3d_flag_;                // 8C58C910
extern unsigned long _nj_constant_attr_and_;              // 8C58C944
extern unsigned long _nj_constant_attr_or_;               // 8C58C948
extern unsigned long saved_nj_control_3d_flag;            // 8C480060
extern unsigned long saved_nj_constant_attr_and;          // 8C480074
extern unsigned long saved_nj_constant_attr_or;           // 8C480078
extern void *TObjEnemy_vtable[];                          // 8C26C4FC (2 + 89 mots)
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C994 tl_04
// @sym 8C480EC0 difficulty
// @sym 8C428D44 frame_counter
// @sym 8C478380 collision_hit_list
// @sym 8C47F810 map_enemy_states
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C58C944 _nj_constant_attr_and_
// @sym 8C58C948 _nj_constant_attr_or_
// @sym 8C480060 saved_nj_control_3d_flag
// @sym 8C480074 saved_nj_constant_attr_and
// @sym 8C480078 saved_nj_constant_attr_or
// @sym 8C26C4FC TObjEnemy_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);                    // 8C122AC8
// @sym 8C122AC8 THeap_heap_alloc
void THeap_heap_free(THeap *h, void *p);                              // 8C122B3C
// @sym 8C122B3C THeap_heap_free
void *syMalloc_wrap(unsigned long n);                                 // 8C011ECC
// @sym 8C011ECC syMalloc_wrap
void syFree_operator_delete(void *p);                                 // 8C011ED8
// @sym 8C011ED8 syFree_operator_delete
void *TObjControl_ctor(void *c, void *parent);                        // 8C0130AC
// @sym 8C0130AC TObjControl_ctor
void TObjEnemy_ctor(void *e, void *parent);                           // 8C012008
// @sym 8C012008 TObjEnemy_ctor
void TObjEnemy_dtor(void *e, short del);                              // 8C0120F4
// @sym 8C0120F4 TObjEnemy_dtor
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);// 8C03D954
// @sym 8C03D954 TBinModel_load_bml
void TBinModel_release(void *m, long a);                              // 8C03DF84
// @sym 8C03DF84 TBinModel_release
long is_edit_mode(void);                                              // 8C03D67C
// @sym 8C03D67C is_edit_mode
void entity_register(void *e);                                        // 8C054290
// @sym 8C054290 entity_register
void TObjEnemy_set_battle_params(void *e, void *s, void *a, void *r); // 8C0121A0
// @sym 8C0121A0 TObjEnemy_set_battle_params
void *entity_alloc_collision_spheres(void *e, DdSphere *s, long n);   // 8C0523F4
// @sym 8C0523F4 entity_alloc_collision_spheres
void entity_free_collision_spheres(void *e);                          // 8C052480
// @sym 8C052480 entity_free_collision_spheres
long entity_find_floor(void *e, Vec3f *p, Vec3f *n);                  // 8C052350
// @sym 8C052350 entity_find_floor
void entity_collide_with_players_and_enemies(void *e);                // 8C0524DC
// @sym 8C0524DC entity_collide_with_players_and_enemies
void entity_collide_with_players(void *e);                            // 8C0524FC
// @sym 8C0524FC entity_collide_with_players
void collision_hit_list_clear(void);                                  // 8C0540C0
// @sym 8C0540C0 collision_hit_list_clear
long entity_id_is_player(unsigned short id);                          // 8C05B584
// @sym 8C05B584 entity_id_is_player
void LockOn_offer_object_as_target(void *e);                          // 8C027090
// @sym 8C027090 LockOn_offer_object_as_target
void radar_add_marker(Vec3f *p, long color, long a, long b);          // 8C103098
// @sym 8C103098 radar_add_marker
void TObjMotion_set_motion(void *e, short m);                         // 8C01C838
// @sym 8C01C838 TObjMotion_set_motion
void TObjMotion_advance_motion(void *e);                              // 8C01C5F0
// @sym 8C01C5F0 TObjMotion_advance_motion
float entity_rand_float(void *e);                                     // 8C04ADF8
// @sym 8C04ADF8 entity_rand_float
unsigned short entity_find_nearest_player_in_view(void *e, Vec3f *d, float r);   // 8C04A888
// @sym 8C04A888 entity_find_nearest_player_in_view
unsigned short enemy_find_nearest_in_range(void *e, Vec3f *d, float r);          // 8C04A994
// @sym 8C04A994 enemy_find_nearest_in_range
void entity_distance_to_player_id(void *e, long id, Vec3f *d);        // 8C044198
// @sym 8C044198 entity_distance_to_player_id
DdHit *csnVector(Vec3f *a, Vec3f *b, unsigned long mask);             // 8C011214
// @sym 8C011214 csnVector
DdHit *csnVectorUnder(Vec3f *p, void *cells, unsigned long mask);     // 8C011308
// @sym 8C011308 csnVectorUnder
void *csnLookAt(Vec3f *a, Vec3f *b);                                  // 8C0113BC
// @sym 8C0113BC csnLookAt
float vec3_normalize_xz(Vec3f *v);                                    // 8C0420DC
// @sym 8C0420DC vec3_normalize_xz
float atan2f(float y, float x);                                       // 8C130718
// @sym 8C130718 atan2f
float fabsf(float x);                                                 // 8C12CAF8
// @sym 8C12CAF8 fabsf
long angle_approach(long a, long target, long step);                  // 8C0C52F4
// @sym 8C0C52F4 angle_approach
long angle_diff_abs(long a, long b);                                  // 8C0C5658
// @sym 8C0C5658 angle_diff_abs
float njSin(long a);                                                  // 8C38BA4C
// @sym 8C38BA4C njSin
float njCos(long a);                                                  // 8C399094
// @sym 8C399094 njCos
float njScalor(Vec3f *v);                                             // 8C38B3C0
// @sym 8C38B3C0 njScalor
void njUnitVector(Vec3f *v);                                          // 8C388570
// @sym 8C388570 njUnitVector
void njAddVector(Vec3f *a, Vec3f *b);                                 // 8C3CAEA0
// @sym 8C3CAEA0 njAddVector
long snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);         // 8C05FF54
// @sym 8C05FF54 snd_play_se_at_pos
void enemy_play_appear_effect(Vec3f *p);                              // 8C1089AC
// @sym 8C1089AC enemy_play_appear_effect
void enemy_award_exp_and_request_drop(void *e);                       // 8C0129F4
// @sym 8C0129F4 enemy_award_exp_and_request_drop
void enemy_send_state_6x0A(void *e, DdEnemyState *s);                 // 8C012E2C
// @sym 8C012E2C enemy_send_state_6x0A
long entity_send_set_entry_cleared(void *e);                          // 8C09EA34
// @sym 8C09EA34 entity_send_set_entry_cleared
void TDeadSpot_Dark_create(Vec3f *p, long a);                         // 8C1086C8
// @sym 8C1086C8 TDeadSpot_Dark_create
long clamp_technique_level(long l);                                   // 8C05BF74
// @sym 8C05BF74 clamp_technique_level
void TTecBarta_create(void *src, Vec3f *p, long angle, long level);   // 8C0AD60C
// @sym 8C0AD60C TTecBarta_create
void TTecMegid_create(void *src, Vec3f *p, long angle, long level);   // 8C0B5904
// @sym 8C0B5904 TTecMegid_create
void TTecRaBarta_create_cast(void *src, Vec3f *from, Vec3f *to, long level);   // 8C0B79E8
// @sym 8C0B79E8 TTecRaBarta_create_cast
void tint_draw_begin(float a, float r, float g, float b);             // 8C0F7EA4
// @sym 8C0F7EA4 tint_draw_begin
void enemy_draw_select_render_state(void);                            // 8C108AC4
// @sym 8C108AC4 enemy_draw_select_render_state
void njPushMatrixEx(void);                                            // 8C397DA8
// @sym 8C397DA8 njPushMatrixEx
void njPopMatrixEx(void);                                             // 8C397C50
// @sym 8C397C50 njPopMatrixEx
void njTranslateEx(Vec3f *v);                                         // 8C38F980
// @sym 8C38F980 njTranslateEx
void njTranslate(void *m, float x, float y, float z);                 // 8C38F8FC
// @sym 8C38F8FC njTranslate
void njRotateX(void *m, long a);                                      // 8C38AC68
// @sym 8C38AC68 njRotateX
void njRotateY(void *m, long a);                                      // 8C38AED0
// @sym 8C38AED0 njRotateY
void njRotateZ(void *m, long a);                                      // 8C38AF6C
// @sym 8C38AF6C njRotateZ
void njScaleV(void *m, Vec3f *v);                                     // 8C38B310
// @sym 8C38B310 njScaleV
void njScaleEx(Vec3f *v);                                             // 8C38B2D0
// @sym 8C38B2D0 njScaleEx
void njSetTexture(void *texlist);                                     // 8C38F718
// @sym 8C38F718 njSetTexture
void njCnkSimpleDrawObject(NjObject *o);                              // 8C3B7656
// @sym 8C3B7656 njCnkSimpleDrawObject
void njCnkSimpleDrawMotion(NjObject *o, NjMotion *m, float frame);    // 8C3BAD2A
// @sym 8C3BAD2A njCnkSimpleDrawMotion
void entity_draw_simple_motion(void *e);                              // 8C01CC90
// @sym 8C01CC90 entity_draw_simple_motion
void FUN_8c39ec04(void);                                              // 8C39EC04 (njFadeEnable)
// @sym 8C39EC04 FUN_8c39ec04
void entity_draw_ground_shadow(void *e, Vec3f *scale);                // 8C04AD3C
// @sym 8C04AD3C entity_draw_ground_shadow
void vec3_to_angles_bams(Vec3f *v, long *ax, long *az);               // 8C0C53F8
// @sym 8C0C53F8 vec3_to_angles_bams
void draw_shadow_sprite(void);                                        // 8C11ACE8
// @sym 8C11ACE8 draw_shadow_sprite

// ---- données propres ---------------------------------------------------------------------------
static const char dd_class_name[] = "TObjEneDelDepth";
static const char dd_mine_name[] = "TObjEneDelDepthBomb";
// ordre du BML GC (descripteurs 804E8FDC et 804E9030 : 3 modèles, 12 motions) ; modèle complet
static const char *const dd_model_names[3] = { "swim_body.nj", "swim_disc.nj", "swim_kirai.nj" };
static const char *const dd_motion_names[12] = {
    "changea_swim_disc.njm", "changeb_swim_disc.njm", "damage_swim_disc.njm", "dead_swim_disc.njm",
    "move_swim_disc.njm", "attack_swim_body.njm", "attack2_swim_body.njm", "changea_swim_body.njm",
    "changeb_swim_body.njm", "damage_swim_body.njm", "dead_swim_body.njm", "wait_swim_body.njm" };
static const BmlDesc214 dd_bml = { "zone214_deld.bml", dd_model_names, dd_motion_names, 3, 12 };
enum { MD_BODY = 0, MD_DISC = 1, MD_MINE = 2 };
enum { MO_WAIT = 11 };

// motions du corps (table GC 804E906C ; mode GC 0x10000 boucle -> DC 1, 0x20000 -> 2, 0x30000 arrêt -> 3)
static DdMotionDef dd_motions[6] = {
    { 1, 11, 0.5f, 0 }, { 2, 5, 0.8f, 0 }, { 3, 6, 0.8f, 0 }, { 3, 11, 0.5f, 0 }, { 3, 9, 0.8f, 0 }, { 3, 10, 0.7f, 0 },
};
// animations 6..9 : disque seul (table GC 804E9638) ; 10 et 11 : disque et corps (804E9658, 804E966C)
struct DdDiscDef { long motion; float speed; };
static const DdDiscDef dd_disc[4] = { { 4, 0.3f }, { 4, 0.3f }, { 2, 0.6f }, { 3, 0.4f } };
struct DdDoubleDef { long model1, motion1, model2, motion2; float speed; };
static const DdDoubleDef dd_double[2] = { { MD_DISC, 1, MD_BODY, 8, 0.6f }, { MD_DISC, 0, MD_BODY, 7, 0.6f } };
// sphère GC 804E9040 (rayon 10, 15 au-dessus des pieds, drapeaux 0x8003 -> DC 0x10003 comme le Slime)
static DdSphere dd_sphere = { { 0.0f, 15.0f, 0.0f }, 10.0f, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f };

#define DD_VT 89
#define DROP_RT 0x47                                // indice GC (tables Ep2 de la phase 202)
#define RADAR_COLOR ((long)0xFFFFA24C)
#define HIDDEN 0x40000                              // caché (comme le Slime DC)
#define FIRM 0x4000000                              // invincible : caché ou en transformation
#define CONFUSED 0x10
#define SPHERE_CLEAR 0x14001AD0                     // GC 0x0A000D68, bits décalés d'un rang comme ceux du Slime DC
#define SPHERE_HIDDEN 0x14000A50                    // GC 0x0A000528
#define SPHERE_SHAPE 0x14000050                     // GC 0x0A000028
#define SPHERE_SWIM 0xA00                           // GC 0x500
#define WALL_MASK 0x400008E0                        // GC 0x88E0 (0x8000 -> 0x40000000, tools/convert/maps.py)
#define FLOOR_MASK 0x16EF
#define FLOOR_BAD 0xE0
#define FLOOR_PROBE 0x4000
#define TO_BAMS(r) ((long)((r) * 65536.0f / 6.283184f))

static BinModel *dd_model;
static Bp214 dd_bp;
static void *dd_vt[2 + DD_VT];
static void *dd_mine_vt[2 + DD_VT];
#define MOVE (dd_bp.move)

static void *dd_dtor(Dd *e, short del);
static void dd_run_task(Dd *e);
static void dd_render(Dd *e);
static void dd_on_miss(Dd *e);
static void dd_on_hit(Dd *e);
static void dd_on_death(Dd *e);
static void *dd_mine_dtor(DdMine *b, short del);
static void dd_mine_run_task(DdMine *b);
static void dd_mine_render(DdMine *b);
static const char *dd_get_name(void *) { return "Deldepth"; }
static const char *dd_mine_get_name(void *) { return dd_mine_name; }

// ---- chargement --------------------------------------------------------------------------------
void ext214_deldepth_load_assets(void) {
    long i;
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m) {
        TBinModel_load_bml(m, 1, &dd_bml, 0, 0, 0);
        if (m->entry == 0 || m->motion == 0 || m->entry[MD_BODY].object == 0 || m->entry[MD_DISC].object == 0
            || m->entry[MD_MINE].object == 0) {
            TBinModel_release(m, 1);                  // fichier absent ou illisible : pas de Deldepth
            m = 0;
        }
    }
    dd_model = m;
    if (m == 0)
        return;
    ext214_bp_get(&dd_bp);
    for (i = 0; i < 2 + DD_VT; i++)
        dd_vt[i] = dd_mine_vt[i] = TObjEnemy_vtable[i];
    dd_vt[2 + 0] = (void *)dd_dtor;
    dd_vt[2 + 1] = (void *)dd_run_task;
    dd_vt[2 + 2] = (void *)dd_render;
    dd_vt[2 + 13] = (void *)dd_get_name;              // nom affiché (sinon celui du parent)
    dd_vt[2 + 69] = (void *)dd_on_miss;               // GC 59
    dd_vt[2 + 70] = (void *)dd_on_hit;                // GC 60
    dd_vt[2 + 71] = (void *)dd_on_death;              // GC 61
    dd_mine_vt[2 + 0] = (void *)dd_mine_dtor;
    dd_mine_vt[2 + 1] = (void *)dd_mine_run_task;
    dd_mine_vt[2 + 2] = (void *)dd_mine_render;
    dd_mine_vt[2 + 13] = (void *)dd_mine_get_name;
}

void ext214_deldepth_release_assets(void) {
    if (dd_model) {
        TBinModel_release(dd_model, 1);
        dd_model = 0;
    }
}

// ---- animateur (GC 803157E4, 803156C0, 8031577C, 80315604 ; DC slime_anim) -----------------------
static void dd_anim_set(DdAnim *a, long anim) {
    unsigned long old = (unsigned long)a->anim;       // bit 0x1000 lu sur l'ancienne demande : jamais posé
    a->anim = anim & ~0x1000;                         // (défaut d'origine, le même que slime_anim_set DC)
    anim = a->anim;
    if (anim == -1)
        return;
    if (anim < 6) {
        (void)old;
        a->obj->motion_index = (short)anim;
    } else if (anim < 10) {
        const DdDiscDef *d = &dd_disc[anim - 6];
        a->object1 = dd_model->entry[MD_DISC].object;
        a->texlist1 = dd_model->entry[MD_DISC].texlist;
        a->motion1 = dd_model->motion[d->motion].motion;
        a->duration = (float)a->motion1->nb_frame;
        a->speed = d->speed;
        a->frame = 0.0f;
    } else {
        const DdDoubleDef *d = &dd_double[anim - 10];
        a->object1 = dd_model->entry[d->model1].object;
        a->texlist1 = dd_model->entry[d->model1].texlist;
        a->motion1 = dd_model->motion[d->motion1].motion;
        a->object2 = dd_model->entry[d->model2].object;
        a->texlist2 = dd_model->entry[d->model2].texlist;
        a->motion2 = dd_model->motion[d->motion2].motion;
        a->duration = (float)a->motion2->nb_frame;
        a->speed = d->speed;
        a->frame = 0.0f;
    }
}

// « durée - 1 » des animations doubles gardée au premier passage (statiques 805D2CF8 / 805D2D00 au GC, même
// défaut au DC dans slime_anim) : sans effet ici, changea et changeb ont la même durée (20 images, mesuré)
static long dd_last_done_init, dd_last_step_init;
static float dd_last_done, dd_last_step;

static long dd_anim_finished(DdAnim *a) {
    if (a->anim == -1)
        return 1;
    if (a->anim < 6)
        return 0;
    if (!dd_last_done_init) {
        dd_last_done_init = 1;
        dd_last_done = a->duration - 1.0f;
    }
    return a->frame == dd_last_done;
}

static void dd_anim_update(DdAnim *a) {
    long anim = a->anim;
    if (anim == -1)
        return;
    if (anim < 6)
        TObjMotion_advance_motion(a->obj);
    else if (anim < 10) {
        a->frame += a->speed;
        if (!(a->duration > a->frame))
            a->frame -= a->duration;
    } else {
        if (!dd_last_step_init) {
            dd_last_step_init = 1;
            dd_last_step = a->duration - 1.0f;
        }
        a->frame += a->speed;
        if (!(dd_last_step > a->frame))
            a->frame = dd_last_step;
    }
}

static void dd_anim_draw(DdAnim *a) {
    long anim = a->anim;
    if (anim == -1)
        return;
    if (anim < 6) {
        njSetTexture(dd_model->entry[MD_BODY].texlist);
        entity_draw_simple_motion(a->obj);
    } else {
        njSetTexture(a->texlist1);
        njCnkSimpleDrawMotion(a->object1, a->motion1, a->frame);
        if (anim >= 10) {
            njSetTexture(a->texlist2);
            njCnkSimpleDrawMotion(a->object2, a->motion2, a->frame);
        }
    }
}

// ---- fonctions d'appui -------------------------------------------------------------------------
static void dd_enter(Dd *e, long s);
static void dd_play(Dd *e, long id) {
    if (id)
        snd_play_se_at_pos(id, &e->pos, 0, 0);
}
static long dd_confused(Dd *e) { return (e->entity_flags & CONFUSED) != 0; }
static long dd_rand_int(Dd *e, long base, long n) { return (long)(entity_rand_float(e) * (float)n) + base; }
// une image sur cinq (compteur global, GC 805D15E4 -> DC frame_counter) ; test de divisibilité par 5 sans
// division : n x 0xCCCCCCCD (inverse de 5 modulo 2^32) est au plus 0x33333333 si et seulement si 5 divise n
static long dd_fifth(void) { return frame_counter * 0xCCCCCCCDu <= 0x33333333u; }

// mode de collision (GC 80314630) : 0 caché, 1 transformation, 2 corps, 3 nage
static void dd_collision(Dd *e, long n) {
    DdSphere *s = e->sphere;
    s->flags &= ~(unsigned long)SPHERE_CLEAR;
    if (n == 0)
        s->flags |= SPHERE_HIDDEN;
    else if (n == 1)
        s->flags |= SPHERE_SHAPE;
    else if (n == 3)
        s->flags |= SPHERE_SWIM;
    e->targetable = n >= 2;
}

// pose au sol (GC 803146DC). Le GC sonde en (x + 15 cos + 15 sin, y + 5, z) : les deux termes sur x, défaut
// d'origine absent du DC. On sonde à la verticale, comme le Slime DC.
static long dd_glue(Dd *e) {
    Vec3f t = e->pos;
    t.y += 5.0f;
    if (!entity_find_floor(e, &t, 0))
        return 0;
    e->pos.y += (t.y - e->pos.y) * 0.5f;
    return 1;
}

// émersion et plongée : forme du Slime DC (échelle de (2,5 ; 0 ; 2,5) à (1 ; 1 ; 1))
static void dd_grow(Dd *e, long shift, float wave) {
    float p = e->progress;
    float k = 1.0f;
    e->y_offset = (1.0f - p) * -2.5f;
    e->body_scale.x = 2.5f - 1.5f * p;
    e->body_scale.y = p;
    e->body_scale.z = 2.5f - 1.5f * p;
    if (p > 0.8f)
        k = (1.0f - p) / 0.19999999f;
    k *= njSin(e->timer << shift) * wave;
    e->body_scale.x *= k + 1.0f;
    e->body_scale.z *= 1.0f - k;
    e->timer++;
    e->alpha = p >= 0.5f ? 1.0f : p * 2.0f;
}

// fin de nage et fin du recul du disque : un joueur proche mais pas collé -> corps, sinon nouvelle nage
static void dd_after_swim(Dd *e) {
    Vec3f d;
    if (entity_find_nearest_player_in_view(e, &d, 50.0f) != 0xFFFF && njScalor(&d) > 15.0f)
        dd_enter(e, 4);
    else {
        dd_enter(e, 3);
        dd_play(e, SE_SWIM);
    }
}

static void dd_after_attack(Dd *e) { dd_enter(e, dd_confused(e) ? 7 : 5); }

// contact de nage (GC 80313AB4, une image sur cinq) : chaque joueur de cette console touché
static void dd_contact(Dd *e) {
    collision_hit_list_clear();
    entity_collide_with_players(e);
    for (long i = 0; i < 16; i++) {
        DdObj *t = collision_hit_list[i];
        if (t == 0)
            break;
        if (t->player_type != 1 || !entity_id_is_player(t->entity_id))
            continue;
        ((long (*)(void *, void *, float))VT214(t, 22))(t, e, 1.0f);      // find_hit_sphere (GC 18)
        ((float (*)(void *, void *, float))VT214(t, 24))(t, e, 1.0f);     // take_physical_damage (GC 20)
        ((void (*)(void *, void *, float))VT214(t, 27))(t, e, 5.0f);      // apply_knockback (GC 23)
    }
}

// mine (GC 80312858, 80312910) : enfant de Deldepth, point de départ du Slime DC (voir la doc)
static void dd_spawn_mine(Dd *e) {
    DdMine *b = (DdMine *)THeap_heap_alloc(obj_heap, sizeof(DdMine));
    if (b == 0)
        return;
    TObjEnemy_ctor(b, e);
    b->vt = dd_mine_vt;
    b->name = dd_mine_name;
    b->size = sizeof(DdMine);
    b->owner = e;
    b->angle_y = e->angle_y;
    float sn = njSin(b->angle_y);
    float cs = njCos(b->angle_y);
    b->pos = e->pos;
    b->pos.x += sn * 15.0f;
    b->pos.y += 20.0f;
    b->pos.z += cs * 15.0f;
    b->speed = e->mine_speed;
    b->vel.x = sn * b->speed;
    b->vel.y = 0.0f;
    b->vel.z = cs * b->speed;
    b->level = clamp_technique_level(MOVE->tech_level);
    b->travel = 0.0f;
    b->age = 0;
    b->floor_y = b->pos.y;
    b->floor_normal.x = 0.0f;
    b->floor_normal.y = 1.0f;
    b->floor_normal.z = 0.0f;
}

// ---- états ---------------------------------------------------------------------------------------
static void dd_enter(Dd *e, long s) {
    e->state = s;
    switch (s) {
    case 0:                                         // caché
        dd_glue(e);
        e->y_offset = -2.5f;
        e->body_scale.x = e->body_scale.y = e->body_scale.z = 0.0f;
        e->alpha = 0.0f;
        e->failed_search = 0;
        dd_anim_set(e->anim, 6);
        dd_collision(e, 0);
        e->entity_flags |= HIDDEN | FIRM;
        e->timer = dd_rand_int(e, 15, 15);
        break;
    case 1:                                         // émersion
        dd_collision(e, 0);
        e->entity_flags &= ~(HIDDEN | FIRM);
        e->progress = 0.0f;
        e->y_offset = -2.5f;
        break;
    case 2:                                         // plongée
        e->progress = 1.0f;
        e->y_offset = 0.0f;
        dd_collision(e, 0);
        dd_anim_set(e->anim, 6);
        break;
    case 3: {                                       // nage vers le joueur
        e->swim_speed = 0.0f;
        if (entity_find_nearest_player_in_view(e, &e->swim_dir, 200.0f) == 0xFFFF) {
            dd_enter(e, 2);
            return;
        }
        long a = (long)(entity_rand_float(e) * 1048575.0f);
        e->swim_dir.x += njSin(a) * 15.0f;
        e->swim_dir.z += njCos(a) * 15.0f;
        if (njScalor(&e->swim_dir) <= 0.01f) {
            dd_enter(e, 2);
            return;
        }
        njUnitVector(&e->swim_dir);
        e->progress = entity_rand_float(e) * 30.0f + 70.0f;
        e->alpha = 1.0f;
        dd_anim_set(e->anim, 7);
        dd_collision(e, 3);
        break;
    }
    case 4:                                         // disque -> corps
        e->entity_flags |= FIRM;
        e->action_timer = 8;                        // jamais relu (comme au GC)
        dd_anim_set(e->anim, 10);
        dd_play(e, SE_TURN);
        dd_collision(e, 1);
        break;
    case 5:                                         // corps -> disque
        e->entity_flags |= FIRM;
        e->action_timer = 20;                       // jamais relu (comme au GC)
        dd_play(e, SE_TURN);
        dd_anim_set(e->anim, 11);
        dd_collision(e, 1);
        break;
    case 6:                                         // rotation et recherche
        e->target_id = 0xFFFF;
        e->phase = dd_rand_int(e, 4, 4) * 0x10000;
        e->timer = 0x7FFFFFFF;
        e->turn_speed = MOVE->turn;
        if (entity_rand_float(e) > 0.5f)
            e->turn_speed = -e->turn_speed;
        dd_anim_set(e->anim, 0);
        dd_collision(e, 2);
        break;
    case 7:                                         // toupie sous confusion
        e->timer = dd_rand_int(e, 30, 30);
        e->turn_speed = 0x888;
        if (entity_rand_float(e) > 0.5f)
            e->turn_speed = -e->turn_speed;
        dd_anim_set(e->anim, 0);
        dd_collision(e, 2);
        break;
    case 8:                                         // visée
        e->timer = dd_rand_int(e, 30, 30);
        dd_anim_set(e->anim, 0);
        dd_collision(e, 2);
        break;
    case 9:                                         // Barta / Megid
        e->timer = 30;
        e->action_timer = 12;
        dd_anim_set(e->anim, 1);
        dd_collision(e, 2);
        break;
    case 10:                                        // mine
        e->timer = 30;
        e->action_timer = 8;
        dd_anim_set(e->anim, 2);
        dd_collision(e, 2);
        break;
    case 11:                                        // attaque ratée
        e->entity_flags &= ~(HIDDEN | FIRM);
        e->body_scale.x = e->body_scale.y = e->body_scale.z = 1.0f;
        e->action_timer = 0;
        dd_anim_set(e->anim, 3);
        dd_collision(e, 2);
        break;
    case 12:                                        // recul
        e->entity_flags &= ~(HIDDEN | FIRM);
        e->body_scale.x = e->body_scale.y = e->body_scale.z = 1.0f;
        dd_play(e, SE_FLINCH);
        if (e->anim->anim < 6)
            dd_anim_set(e->anim, 4);
        else {
            e->timer = 16;
            dd_anim_set(e->anim, 8);
        }
        dd_collision(e, 0);
        break;
    case 13:                                        // mort
        e->body_scale.x = e->body_scale.y = e->body_scale.z = 1.0f;
        enemy_award_exp_and_request_drop(e);
        e->step = 0;
        if (e->anim->anim < 6) {
            e->timer = 34;
            dd_anim_set(e->anim, 5);
        } else {
            e->timer = 32;
            dd_anim_set(e->anim, 9);
        }
        dd_collision(e, 0);
        break;
    }
}

// nage : un pas, jusqu'à 14 essais (GC 80313AB4)
static void dd_swim_step(Dd *e) {
    e->prev_pos = e->pos;
    for (long k = 1; k < 15; k++) {
        e->pos.x += e->swim_speed * e->swim_dir.x;
        e->pos.z += e->swim_speed * e->swim_dir.z;
        Vec3f probe = e->pos;
        Vec3f u = e->swim_dir;
        njUnitVector(&u);
        probe.x += 13.0f * u.x;                     // 1,3 x rayon de la sphère
        probe.z += 13.0f * u.z;
        if (dd_glue(e)) {
            long free = 0;
            DdHit *w = csnVector(&e->prev_pos, &probe, WALL_MASK);
            if (w == 0)
                free = 1;
            else {                                  // glissement le long du mur
                Vec3f n;
                probe = e->pos;
                n.x = w->out->normal.z;
                n.y = 0.0f;
                n.z = -w->out->normal.x;
                vec3_normalize_xz(&n);
                if (u.x * n.x + u.z * n.z < 0.0f) {
                    u.x = -n.x;
                    u.z = -n.z;
                } else {
                    u.x = n.x;
                    u.z = n.z;
                }
                probe.x += 12.0f * u.x;
                probe.z += 12.0f * u.z;
                // le GC écrit ici l'angle de la tangente dans la phase de l'onde (+0x394), défaut d'origine
                // absent du DC (le Slime DC n'a pas de glissement) : non repris
                if (csnVector(&e->prev_pos, &probe, WALL_MASK) == 0)
                    free = 1;
            }
            if (free) {
                probe.y += 10.0f;
                DdHit *f = csnVectorUnder(&probe, e->floor_cells, FLOOR_MASK);
                if (f && !(f->out->mask & FLOOR_BAD))
                    return;
            }
        }
        long a = k * 0x1000;
        if (k & 1)
            a = -a;
        float sn = njSin(a);
        float cs = njCos(a);
        e->swim_dir.x = cs * e->swim_dir.x - sn * e->swim_dir.z;
        e->swim_dir.y = 0.0f;
        e->swim_dir.z = sn * e->swim_dir.x + cs * e->swim_dir.z;     // x déjà tourné, comme le GC et le Slime DC
        njUnitVector(&e->swim_dir);
        e->angle_y = TO_BAMS(atan2f(e->swim_dir.x, e->swim_dir.z));
        e->pos = e->prev_pos;
    }
}

static void dd_update(Dd *e) {
    Vec3f d;
    switch (e->state) {
    case 0:
        if (--e->timer <= 0) {
            if (entity_find_nearest_player_in_view(e, 0, 200.0f) != 0xFFFF) {
                enemy_play_appear_effect(&e->pos);
                dd_enter(e, 1);
            } else {
                if (++e->failed_search >= 5) {
                    e->pos.x = e->spawn_pos.x;
                    e->pos.z = e->spawn_pos.z;
                    e->failed_search = 5;
                }
                e->timer = dd_rand_int(e, 15, 15);
            }
        }
        break;
    case 1:
        dd_grow(e, 12, 0.1f);
        if ((e->progress += 0.033333335f) > 1.0f) {
            if (entity_find_nearest_player_in_view(e, 0, 200.0f) != 0xFFFF) {
                dd_enter(e, 3);
                dd_play(e, SE_SWIM);
            } else
                dd_enter(e, 2);
        }
        break;
    case 2:
        dd_grow(e, 10, 0.15f);
        if ((e->progress += -0.011111111f) < 0.0f)
            dd_enter(e, 0);
        break;
    case 3:
        if (dd_fifth())
            dd_contact(e);
        if (e->progress > 0.0f) {
            e->phase += 0xC00;
            e->swim_speed += MOVE->swim_accel * (njSin(e->phase) + 0.5f) * 0.5f;
            if (e->swim_speed > MOVE->swim_max)
                e->swim_speed = MOVE->swim_max;
        } else if ((e->swim_speed -= MOVE->swim_accel) < 0.0f)
            e->swim_speed = 0.0f;
        e->progress -= fabsf(e->swim_speed);
        dd_swim_step(e);
        if (e->progress <= 0.0f && e->swim_speed == 0.0f)
            dd_after_swim(e);
        break;
    case 4:
        if (dd_anim_finished(e->anim) == 1) {
            e->entity_flags &= ~FIRM;
            dd_enter(e, dd_confused(e) ? 7 : 6);
        }
        break;
    case 5:
        if (dd_anim_finished(e->anim) == 1) {
            e->entity_flags |= FIRM;                // reposé : il nage invincible (comme au GC)
            dd_play(e, SE_SWIM);
            dd_enter(e, 3);
        }
        break;
    case 6: {
        float s = njSin(e->phase);
        if (s < 0.0f)
            s = 0.0f;
        e->angle_y = (long)(s * (float)e->turn_speed + (float)e->angle_y);
        if (e->target_id == 0xFFFF) {
            unsigned short id = entity_find_nearest_player_in_view(e, &d, 162.5f);
            if (id != 0xFFFF && angle_diff_abs(e->angle_y, TO_BAMS(atan2f(d.x, d.z))) < 0x1C71) {
                e->phase = 0;
                e->target_id = id;
            }
        }
        e->phase += -0x600;
        if (e->phase <= 0) {
            long n = (long)((float)dd_model->motion[MO_WAIT].motion->nb_frame / 0.5f);
            e->phase = 0;
            if (e->target_id != 0xFFFF) {
                entity_distance_to_player_id(e, e->target_id, &d);
                e->angle_y = angle_approach(e->angle_y, TO_BAMS(atan2f(d.x, d.z)), 0x280);
            }
            if (n < e->timer) {
                dd_anim_set(e->anim, 0);
                e->timer = n;
            } else if (--e->timer <= 0)
                dd_enter(e, e->target_id == 0xFFFF ? 5 : 8);
        }
        break;
    }
    case 7: {
        long found = 0;
        e->angle_y += e->turn_speed;
        e->entity_flags |= 0x2000000;
        long id = enemy_find_nearest_in_range(e, &d, 500.0f);
        e->entity_flags &= ~0x2000000;
        if (id != 0xFFFF) {
            long a = TO_BAMS(atan2f(d.x, d.z));
            if (angle_diff_abs(e->angle_y, a) < 0x444) {
                e->angle_y = a;
                found = 1;
            }
        }
        e->timer--;
        if (found || e->timer < 0)
            dd_enter(e, 9);
        break;
    }
    case 8: {
        if (e->target_id != 0xFFFF)
            entity_distance_to_player_id(e, e->target_id, &d);
        else {
            d.x = 1.0f;
            d.y = 0.0f;
            d.z = 0.0f;
        }
        long a = TO_BAMS(atan2f(d.x, d.z));
        e->angle_y = angle_approach(e->angle_y, a, 0x200);
        if (angle_diff_abs(e->angle_y, a) < 0x200)
            e->timer = 0;
        e->prev_pos = e->pos;
        if (njScalor(&d) <= 0.01f) {
            d.x = 1.0f;
            d.y = 0.0f;
            d.z = 0.0f;
        } else
            njUnitVector(&d);
        d.x *= 0.2f;
        d.y *= 0.2f;
        d.z *= 0.2f;
        njAddVector(&e->pos, &d);
        if (!entity_find_floor(e, &e->pos, 0) || csnLookAt(&e->prev_pos, &e->pos))
            e->pos = e->prev_pos;
        if (--e->timer <= 0) {
            // |d| vaut ici 0,2 : le test « > 50 » ne joue jamais (défaut d'origine, le même au Slime DC)
            if (njScalor(&d) > 50.0f || entity_rand_float(e) < 0.45f)
                dd_enter(e, 9);
            else
                dd_enter(e, 10);
        }
        break;
    }
    case 9:
        if (--e->action_timer == 0) {
            long l = clamp_technique_level(MOVE->tech_level);
            if (difficulty == 3)
                TTecMegid_create(e, &e->pos, e->angle_y, l);
            else
                TTecBarta_create(e, &e->pos, e->angle_y, l);
        }
        if (--e->timer <= 0)
            dd_after_attack(e);
        break;
    case 10:
        if (--e->action_timer == 0) {
            dd_play(e, SE_MINE);
            dd_spawn_mine(e);
        }
        if (--e->timer <= 0)
            dd_after_attack(e);
        break;
    case 11:
        if (e->motion_ctrl & 0x10)
            dd_enter(e, dd_confused(e) ? 7 : 6);
        break;
    case 12:
        if (e->anim->anim < 6) {
            if (e->motion_ctrl & 0x10)
                dd_enter(e, 5);
        } else if (--e->timer < 1)
            dd_after_swim(e);
        break;
    case 13:
        if (e->step == 0) {
            if (--e->timer < 1) {
                e->step = 1;
                dd_play(e, SE_DEATH);
                e->timer = 5;
            }
        } else if (e->step == 1) {
            if ((e->alpha += -0.2f) < 0.0f)
                e->alpha = 0.0f;
            if (--e->timer < 1)
                e->step = 2;
        } else {
            DdEnemyState st;
            st.flags = 0x800;
            st.f_04 = st.f_06 = 0;
            st.f_08 = 0;
            enemy_send_state_6x0A(e, &st);
            if (e->set_index >= 0 && e->set_index <= 0xB4F)
                map_enemy_states[e->set_index] = st;
            ((void (*)(void *, DdEnemyState *))VT214(e, 86))(e, &st);
            entity_send_set_entry_cleared(e);
            TDeadSpot_Dark_create(&e->pos, 0);
            e->flags |= 1;
        }
        break;
    }
}

void ext214_deldepth_enter(void *e, long state) { dd_enter((Dd *)e, state); }
void ext214_deldepth_anim(DdAnim *a, long anim) { dd_anim_set(a, anim); }

// ---- création ----------------------------------------------------------------------------------
static void dd_mine_speed(Dd *e) {
    e->mine_speed = e->entry_param1 + 0.6f;
    if (e->mine_speed < 0.0f)
        e->mine_speed = 0.0f;
}

void *ext214_deldepth_create(void *rec) {
    if (dd_model == 0)
        return 0;
    void *ctrl = THeap_heap_alloc(obj_heap, 0x24);
    if (ctrl)
        TObjControl_ctor(ctrl, tl_04);
    Dd *e = (Dd *)THeap_heap_alloc(obj_heap, sizeof(Dd));
    if (e == 0)
        return 0;
    TObjEnemy_ctor(e, ctrl);
    e->vt = dd_vt;
    e->name = dd_class_name;
    e->size = sizeof(Dd);
    e->attribute_flags |= 8;                        // Dark (GC 800195A0)
    ((void (*)(void *, void *))VT214(e, 88))(e, rec);   // init_from_enemy_entry
    if (e->set_index >= 0 && e->set_index <= 0xB4F) {   // état d'ennemi de la carte remis à zéro
        DdEnemyState *st = &map_enemy_states[e->set_index];
        st->flags = 0;
        st->f_06 = 0;
    }
    dd_mine_speed(e);
    e->texlist = dd_model->entry[MD_BODY].texlist;
    e->model = dd_model->entry[MD_BODY].object;
    e->prev_pos = e->spawn_pos = e->effect_pos = e->pos;
    e->sphere = (DdSphere *)entity_alloc_collision_spheres(e, &dd_sphere, 1);
    e->motion_table = dd_motions;
    e->motion_list = dd_model->motion;
    TObjMotion_set_motion(e, 0);
    e->motion_index = 0;
    e->center = e->pos;
    e->velocity.x = e->velocity.y = e->velocity.z = 0.0f;
    e->target = 0;
    TObjEnemy_set_battle_params(e, dd_bp.stats, dd_bp.attack, dd_bp.resist);
    e->prev_hp = e->current_hp;
    entity_register(e);
    e->variant_params = 0;
    e->drop_rt_index = DROP_RT;
    DdAnim *a = (DdAnim *)syMalloc_wrap(sizeof(DdAnim));
    if (a) {
        a->obj = e;
        a->anim = -1;
    }
    e->anim = a;
    e->target_id = 0xFFFF;
    e->floor_attr = 0;
    e->floor_point = e->pos;
    e->floor_normal.x = 0.0f;
    e->floor_normal.y = 1.0f;
    e->floor_normal.z = 0.0f;
    e->state = e->step = e->timer = e->action_timer = e->phase = e->turn_speed = e->failed_search = 0;
    e->progress = e->alpha = e->y_offset = e->swim_speed = 0.0f;
    e->body_scale.x = e->body_scale.y = e->body_scale.z = 0.0f;
    e->swim_dir = e->body_scale;
    e->targetable = 0;
    if (a == 0 || e->sphere == 0) {                 // mémoire pleine : objet inerte, détruit à la première image
        e->flags |= 1;
        return e;
    }
    entity_find_floor(e, &e->pos, 0);
    dd_enter(e, 0);
    return e;
}

static void *dd_dtor(Dd *e, short del) {
    if (e) {
        e->vt = dd_vt;
        entity_free_collision_spheres(e);
        e->sphere = 0;
        if (e->anim) {
            syFree_operator_delete(e->anim);
            e->anim = 0;
        }
        TObjEnemy_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

// ---- slots simples (appelés par TObjControl : 0x800 -> 71, 0x200 -> 70, 0x100 -> 69) ---------------
static void dd_on_miss(Dd *e) {
    if (e->state != 11) {
        e->entity_flags &= ~0x100;
        dd_enter(e, 11);
    }
}
static void dd_on_hit(Dd *e) {
    if (e->state != 12) {
        e->entity_flags &= ~0x200;
        dd_enter(e, 12);
    }
}
static void dd_on_death(Dd *e) {
    if (e->state != 13)
        dd_enter(e, 13);
}

// sol sous l'ennemi, une image sur cinq (GC 803129F0) : attribut (0x4000 : pas d'ombre) et normale de l'ombre.
// Le GC pose aussi un global de reflets (805D282A) : sans équivalent DC.
static void dd_probe_floor(Dd *e) {
    if (!dd_fifth())
        return;
    Vec3f p = e->pos;
    p.y += 15.0f;
    DdHit *h = csnVectorUnder(&p, e->floor_cells, FLOOR_PROBE);
    if (h == 0)
        e->floor_point = e->pos;
    else {
        e->floor_attr = h->out->mask;
        e->floor_point = h->out->pos;
        e->floor_normal = h->out->normal;
    }
}

static void dd_run_task(Dd *e) {
    if (is_edit_mode()) {
        dd_mine_speed(e);
        return;
    }
    if (e->anim == 0 || e->sphere == 0)
        return;
    e->sphere->flags |= 1;
    dd_update(e);
    e->center = e->pos;
    if (e->stats)
        e->center.y += e->stats->height * 0.5f;
    entity_collide_with_players_and_enemies(e);
    if (e->targetable)
        LockOn_offer_object_as_target(e);
    dd_anim_update(e->anim);
    if (!e->targetable)
        e->sphere->flags &= ~1;
    if (e->state != 13)
        radar_add_marker(&e->center, RADAR_COLOR, 1, 0);
    dd_probe_floor(e);
}

// rendu (GC 80314930) ; la passe de reflet du GC (80314878) n'a pas d'équivalent DC
static void dd_render(Dd *e) {
    if (is_edit_mode() || e->anim == 0 || !(e->alpha > 0.0f))
        return;
    if (!((long (*)(void *, float, float))VT214(e, 11))(e, 500.0f, 20.0f))
        return;
    if (e->alpha < 1.0f)
        tint_draw_begin(e->alpha, 0.0f, 0.0f, 0.0f);
    enemy_draw_select_render_state();
    njPushMatrixEx();
    Vec3f t = e->pos;
    t.y += e->y_offset;
    njTranslateEx(&t);
    njRotateY(0, e->angle_y);
    njScaleV(0, &e->body_scale);
    dd_anim_draw(e->anim);
    njPopMatrixEx();
    FUN_8c39ec04();
    if (e->alpha < 1.0f) {
        _nj_constant_attr_and_ = saved_nj_constant_attr_and;
        _nj_constant_attr_or_ = saved_nj_constant_attr_or;
        _nj_control_3d_flag_ = saved_nj_control_3d_flag;
    }
    if (!(e->floor_attr & FLOOR_PROBE)) {
        Vec3f s;
        s.x = s.y = s.z = 2.0f;
        entity_draw_ground_shadow(e, &s);
    }
}

// ---- mine (TObjEneDelDepthBomb, GC 80312718 et 803125CC) -------------------------------------------
static void *dd_mine_dtor(DdMine *b, short del) {
    if (b) {
        b->vt = dd_mine_vt;
        TObjEnemy_dtor(b, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, b);
    }
    return b;
}

// explosion : Ra Barta du propriétaire au point de la mine, pas de dégâts propres
static void dd_mine_explode(DdMine *b) {
    Vec3f to = b->pos;
    to.y += 5.0f;
    TTecRaBarta_create_cast(b->owner, &b->pos, &to, b->level);
    b->flags |= 1;
}

static void dd_mine_run_task(DdMine *b) {
    if (b->flags & 1)
        return;
    long boom = 0;
    b->vel.y += -0.05f;
    njAddVector(&b->pos, &b->vel);
    b->age++;
    Vec3f t = b->pos;
    t.y += 5.0f;
    if (!entity_find_floor(b, &t, &b->floor_normal))
        boom = 1;
    else {
        b->floor_y = t.y;
        if (b->pos.y <= b->floor_y)
            boom = 1;
    }
    if ((b->travel += b->speed) >= 200.0f)        // le test de touche du GC (803125C4) rend toujours 0
        boom = 1;
    if (b->age > 0x14F)
        boom = 1;
    if (boom)
        dd_mine_explode(b);
}

static void dd_mine_render(DdMine *b) {
    Vec3f sc;
    long ax, az;
    if (dd_model == 0) {                            // modèle libéré : la mine s'en va
        b->flags |= 1;
        return;
    }
    njPushMatrixEx();
    njTranslateEx(&b->pos);
    njRotateY(0, b->angle_y);                       // GC : rotation X, Y, Z ; seule Y n'est pas nulle
    njSetTexture(dd_model->entry[MD_MINE].texlist);
    njCnkSimpleDrawObject(dd_model->entry[MD_MINE].object);
    njPopMatrixEx();
    njPushMatrixEx();                               // ombre : celle de la bombe d'eau du Slime DC
    njTranslate(0, b->pos.x, b->floor_y + 0.1f, b->pos.z);
    vec3_to_angles_bams(&b->floor_normal, &ax, &az);
    njRotateZ(0, az);
    njRotateX(0, ax + 0x4000);
    float h = b->pos.y - b->floor_y;
    if (h > 40.0f)
        h = 40.0f;
    else if (h < 0.0f)
        h = 0.0f;
    sc.x = sc.y = (1.0f - h / 40.0f) * 0.65f + 0.1f;
    sc.z = 1.0f;
    njScaleEx(&sc);
    draw_shadow_sprite();
    njPopMatrixEx();
}

}
