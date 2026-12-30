// Phase 193, lot 193b (docs/dc/313b-olga-forme2.md) : seconde forme d'Olga Flow (TBoss6Type2) de PSO Ep1&2 GameCube
// sur le DC.
//
// Réécriture DC du comportement de la classe GC (802B9090..802BF388, création 802BDC98) : parent DC TObjEneDD_ST, aucune
// ligne GC recopiée. La forme naît dans la salle 2 (centre -10000, 0, 0), créée par le contrôleur (ext/enemy193).
// Pas de synchronisation réseau : chaque console joue sa forme ; les décisions des paquets 6xA5 et 6xAD sont prises et
// appliquées sur place (send = choix + set_phase).
//
// Phases gardées : toutes celles de la table GC (0 à 0x23). Omis : le tir SwordShot (0x2B, forme 1 seulement), la
// transparence des rochers près des joueurs, l'aperçu des ombres de rochers, l'échange de modèle du joueur possédé.
//
// Vtable : copie de celle de TObjEneDD_ST (8C26DB1C) au chargement ; slots propres : 0 à 3, 13 nom, 25 coup reçu
// (renvoi au possédé en furie), 53..59, 69..71, 93, 94, 110, 111.
// @flags -O4
// Sons GC gardés, dans l'ordre des ids DC EXT193B_SE.. (énumération SE_* de olga193b.h, jusqu'à SE_KEPT) ; lue par
// tools/dc/enemy193b.py. Puis les sons omis (RAM son), dans l'ordre SE_KEPT..SE_N, du plus utile au moins utile.
// @se193b 0x4006A300 0x4006A602 0x4006A601 0x00068521 0x00068522 0x00068523 0x40069C05 0x40069C07 0x40069E08 0x40069410 0x40069411 0x4006AB1D 0x4006AB1F 0x4006B51E 0x00068A24 0x40069E13 0x00069126 0x4006A10A 0x4006C919 0x0006B015 0x00069E17 0x0006A816 0x4006B014 0x4000AD13 0x4003BA1E
// @se193b_omis 0x40069E03 0x00069C0F 0x4006970E 0x4006B00C 0x4006A30B 0x00068A25 0x4006A612 0x00068528 0x00068529 0x0006852A 0x0006852B 0x0006852C 0x0006852D 0x0006852E 0x0006852F
#include "include/olga193.h"
#include "include/olga193b.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------------------------------
struct THeap;
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_04;                                       // 8C45C994
extern void *TObjEneDD_ST_vtable[];                       // 8C26DB1C (2 + 110 mots)
extern unsigned long local_slot;                          // 8C428D48
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C994 tl_04
// @sym 8C26DB1C TObjEneDD_ST_vtable
// @sym 8C428D48 local_slot

void *THeap_heap_alloc(THeap *h, unsigned long n);                    // 8C122AC8
// @sym 8C122AC8 THeap_heap_alloc
void THeap_heap_free(THeap *h, void *p);                              // 8C122B3C
// @sym 8C122B3C THeap_heap_free
void *TObject_ctor(void *o, void *parent);                            // 8C0330E4
// @sym 8C0330E4 TObject_ctor
void *TObject_dtor(void *o, short del);                               // 8C03311C
// @sym 8C03311C TObject_dtor
void TObject_run_tasks(void *o);                                      // 8C0331E4
// @sym 8C0331E4 TObject_run_tasks
void TObject_render_nodes(void *o);                                   // 8C0332A4
// @sym 8C0332A4 TObject_render_nodes
void *TObjEneDD_ST_ctor(void *o, void *parent);                       // 8C05C01C
// @sym 8C05C01C TObjEneDD_ST_ctor
void *TObjEneDD_ST_dtor(void *o, short del);                          // 8C05C0E0
// @sym 8C05C0E0 TObjEneDD_ST_dtor
void TObjEnemy_call_init_from_enemy_entry(void *e, void *rec);        // 8C05A388
// @sym 8C05A388 TObjEnemy_call_init_from_enemy_entry
void enemy_reset_map_state_entry(void *e);                            // 8C05A2F0
// @sym 8C05A2F0 enemy_reset_map_state_entry
void TObjEnemy_init_position(void *e);                                // 8C059FD0
// @sym 8C059FD0 TObjEnemy_init_position
void TObjEnemy_setup_collision_spheres(void *e, ObSphere *s, long n); // 8C05B2BC
// @sym 8C05B2BC TObjEnemy_setup_collision_spheres
void TObjEnemy_init_battle_params(void *e, void *s, void *a, void *r);// 8C05BCAC
// @sym 8C05BCAC TObjEnemy_init_battle_params
void TObjEnemy_reload_battle_params_keep_hp(void *e, void *s, void *a, void *r);// 8C05BCD8
// @sym 8C05BCD8 TObjEnemy_reload_battle_params_keep_hp
void TObjEnemy_set_drop_rt_index(void *e, long i);                    // 8C05BC88
// @sym 8C05BC88 TObjEnemy_set_drop_rt_index
void TObjEnemy_save_prev_phase(void *e);                              // 8C05A240
// @sym 8C05A240 TObjEnemy_save_prev_phase
void TObjEnemy_clear_damage_state(void *e);                           // 8C05A480
// @sym 8C05A480 TObjEnemy_clear_damage_state
void entity_set_attribute_native(void *e);                            // 8C05B9C0
// @sym 8C05B9C0 entity_set_attribute_native
void entity_set_attribute_abeast(void *e);                            // 8C05B9D4
// @sym 8C05B9D4 entity_set_attribute_abeast
void entity_set_attribute_machine(void *e);                           // 8C05B9E8
// @sym 8C05B9E8 entity_set_attribute_machine
void entity_set_attribute_dark(void *e);                              // 8C05B9FC
// @sym 8C05B9FC entity_set_attribute_dark
void entity_free_collision_spheres(void *e);                          // 8C052480
// @sym 8C052480 entity_free_collision_spheres
void entity_spheres_place_from_offsets(void *e, Vec3f *offs);         // 8C05B33C
// @sym 8C05B33C entity_spheres_place_from_offsets
void *get_player_by_id(long id);                                      // 8C021EF8
// @sym 8C021EF8 get_player_by_id
long boss_any_player_in_photon_chain(void);                           // 8C05BE80
// @sym 8C05BE80 boss_any_player_in_photon_chain
void entity_collide_with_players_and_enemies(void *e);                // 8C0524DC
// @sym 8C0524DC entity_collide_with_players_and_enemies
void LockOn_offer_object_as_target_wrap(void *e);                     // 8C05A464
// @sym 8C05A464 LockOn_offer_object_as_target_wrap
long radar_add_marker_scaled(Vec3f *p, long color, short kind, short flags, float scale);// 8C103200
// @sym 8C103200 radar_add_marker_scaled
void TObjMotion_set_motion(void *e, short m);                         // 8C01C838
// @sym 8C01C838 TObjMotion_set_motion
void TObjMotion_advance_motion(void *e);                              // 8C01C5F0
// @sym 8C01C5F0 TObjMotion_advance_motion
long is_edit_mode(void);                                              // 8C03D67C
// @sym 8C03D67C is_edit_mode
void camera_quake(long k);                                            // 8C0A2234
// @sym 8C0A2234 camera_quake
void camera_restore_player_mode(void);                                // 8C0A2508
// @sym 8C0A2508 camera_restore_player_mode
void camera_set_player_relative_view(Vec3f *at, Vec3f *eye);          // 8C0A7034
// @sym 8C0A7034 camera_set_player_relative_view
float atan2f(float y, float x);                                       // 8C130718
// @sym 8C130718 atan2f
float njSin(long a);                                                  // 8C38BA4C
// @sym 8C38BA4C njSin
float njCos(long a);                                                  // 8C399094
// @sym 8C399094 njCos
float njSqrt(float x);                                                // 8C38C600
// @sym 8C38C600 njSqrt
long angle_diff_s16(long a, long b);                                  // 8C0C5648
// @sym 8C0C5648 angle_diff_s16
long angle_approach(long a, long target, long step);                  // 8C0C52F4
// @sym 8C0C52F4 angle_approach
void set_object_node_callback(void (*cb)(void));                      // 8C0C4AB8
// @sym 8C0C4AB8 set_object_node_callback
void enemy_camera_calc_point(const Vec3f *p, Vec3f *out);             // 8C05BCA0
// @sym 8C05BCA0 enemy_camera_calc_point
void FUN_8c39ec04(void);                                              // 8C39EC04
// @sym 8C39EC04 FUN_8c39ec04
void nj_control_3d_clear_0x400(void);                                 // 8C05BE04
// @sym 8C05BE04 nj_control_3d_clear_0x400
void enemy_draw_select_render_state(void);                            // 8C108AC4
// @sym 8C108AC4 enemy_draw_select_render_state
void entity_draw_simple_motion(void *e);                              // 8C01CC90
// @sym 8C01CC90 entity_draw_simple_motion
void njSetTexture(void *texlist);                                     // 8C38F718
// @sym 8C38F718 njSetTexture
void njPushMatrixEx(void);                                            // 8C397DA8
// @sym 8C397DA8 njPushMatrixEx
void njPopMatrixEx(void);                                             // 8C397C50
// @sym 8C397C50 njPopMatrixEx
void njTranslateEx(Vec3f *v);                                         // 8C38F980
// @sym 8C38F980 njTranslateEx
void njRotateY(void *m, long a);                                      // 8C38AED0
// @sym 8C38AED0 njRotateY

typedef float (*RecvFn)(void *e, void *src, void *sphere, ObHit h);

// ---- données propres -------------------------------------------------------------------------------------------------
static const char ob_class_name[] = "TBoss6Type2";
static const char ob_child_name[] = "TBoss6Type2Children";
// Indices du BML commun (ext193_bml, indices GC) : modèles M4 (pf02_body) et M5 (pf02l_body, furie)
enum { M_BODY = 4, M_BODY_BSK = 5 };
// motions GC 804E0924 : mode (1 boucle, 2 suite), suivante, motion N du BML, vitesse
static const ObMotionDef ob_motions0[15] = {
    { 1, 0, 55, 0.6f, 0 }, { 2, 0, 39, 0.2f, 0 }, { 1, 0, 58, 0.28f, 0 }, { 1, 0, 59, 0.25f, 0 }, { 2, 5, 24, 0.48f, 0 },
    { 1, 0, 25, 0.6f, 0 }, { 2, 0, 16, 0.35f, 0 }, { 2, 0, 6, 0.3f, 0 }, { 2, 0, 27, 0.42f, 0 }, { 2, 0, 26, 0.42f, 0 },
    { 2, 0, 28, 0.45f, 0 }, { 2, 13, 2, 0.5f, 0 }, { 2, 0, 1, 0.6f, 0 }, { 1, 0, 57, 0.6f, 0 }, { 1, 0, 60, 0.32f, 0 } };
// motion de chaque phase (GC 804E1030), et drapeau 1 « vulnérable »
static const signed char ph_anim[0x24] = { 0, 4, 1, 0, 2, 3, 2, 2, 2, 3, 3, 3, 4, 6, 7, 9, 8, 10, 9, 8, 10, 9, 8, 10,
                                           11, 11, 12, 13, 13, 14, 14, 14, 14, 14, -1, -1 };
#define PH_HIT_OFF(p) ((p) == 0xE || ((p) >= 0x18 && (p) <= 0x1A) || (p) >= 0x22)
enum { PH_WAIT = 0, PH_INFO = 1, PH_SEARCH = 2, PH_NIRAMU = 3, PH_WALK_CMN = 4, PH_WALK_DEF = 5, PH_WALK1 = 6, PH_KAMAE = 0xC,
       PH_BKJUMP = 0xD, PH_DPB = 0xE, PH_IAI = 0xF, PH_CHG_BSK = 0x18, PH_BSK_AGAIN = 0x19, PH_CHG_CMN = 0x1A,
       PH_B_WAIT = 0x1B, PH_B_BJ_WAIT = 0x1C, PH_B_WALK = 0x1D, PH_WAITNEXT = 0x22, PH_DEAD = 0x23 };

// nœuds du modèle -> nodes[] (GC 802BC4C0 et la table de 80470F04) ; décalages en y (pieds) et z (pointe)
static const unsigned char ob_node_ids[OB_NODES] = { 0x01, 0x13, 0x14, 0x16, 0x17, 0x18, 0x1B, 0x1C, 0x1E, 0x1F, 0x20,
                                                      0x24, 0x30, 0x3A, 0x48, 0x4B, 0x50, 0x51, 0x51 };
static const Vec3f ob_node_off[OB_NODES] = { { 0, 0, 0 }, { 0, 0, 0 }, { 0, 0, 0 }, { 0, 0, 0 }, { 0, -5.0f, 0 },
                                             { 0, 0, 0 }, { 0, 0, 0 }, { 0, 0, 0 }, { 0, 0, 0 }, { 0, -5.0f, 0 },
                                             { 0, 0, 0 }, { 0, 0, 0 }, { 0, 0, 0 }, { 0, 0, 0 }, { 0, 0, 0 },
                                             { 0, 0, 0 }, { 0, 0, 0 }, { 0, 0, 0 }, { 0, 0, 1.0f } };
enum { N_HEAD = 0, N_FOOT_B = 3, N_STEP_A = 5, N_FOOT_A = 8, N_STEP_B = 10, N_SOUL = 11, N_EYE = 12, N_SHOULDER = 14 };
static const unsigned char sphere_nodes[3] = { 4, 9, 11 };
static const unsigned char stomp_nodes[6] = { 3, 4, 5, 8, 9, 10 };
// émetteurs (GC 80470E04) : genre, nœud (-1 : position)
static const short emit_genre[OB_EMITTERS] = { 0x22D, 0x22D, 0x22D, 0x22D, 0x22D, 0x22D, 0x228, 0x22A, 0x137, 0x138, 0x139,
                                               0x13A, 0x13B, 0x22C };
static const signed char emit_node[OB_EMITTERS] = { 8, 9, 10, 3, 4, 5, -1, -1, 16, 16, 16, 16, 16, 13 };
// pattes allumées entre une hauteur et 20 de plus (GC 80471098) : nœud, émetteur, hauteur
static const unsigned char leg_node[6] = { 3, 4, 5, 8, 9, 10 }, leg_emit[6] = { 3, 4, 5, 0, 1, 2 };
static const float leg_h[6] = { 11.0f, 9.0f, 5.0f, 11.0f, 9.0f, 5.0f };
static const unsigned char weak_masks[4] = { 0x41, 0x42, 0x44, 0x48 };      // GC 80470DF4
// drapeaux GC 0x801B : au-dessus des bits 0 et 1, le DC est décalé d'un rang (docs/dc/332)
#define SPHERE(r) { { 0.0f, 0.0f, 0.0f }, r, 0.0f, 0, 0x10033, { 0.0f, 0.0f, 0.0f }, 0.0f }
static ObSphere ob_spheres[3] = { SPHERE(15.0f), SPHERE(15.0f), SPHERE(15.0f) };
static const Vec3f ob_centre = { OLGA193_ROOM2_X, 0.0f, 0.0f };
static const Vec3f ob_zero = { 0.0f, 0.0f, 0.0f };
#define TO_ANGLE 10430.378f

ObBp ext193b_bp;
void *ext193b_vt[2 + 112];
long ext193b_rec[0x40 / 4];
static Olga2 *cb_olga;
static long cb_node, cb_next;
static RecvFn parent_receive;

static void *olga_dtor(Olga2 *o, short del);
static void olga_run_task(Olga2 *o);
static void olga_render(Olga2 *o);
static float olga_receive(Olga2 *o, void *src, void *sphere, ObHit h);
static void olga_on_hit(Olga2 *o);
static void olga_on_death(Olga2 *o);
static void set_phase(Olga2 *o, long p);
static void nothing(void *o) {}
static const char *olga_get_name(Olga2 *o) { return "Olga Flow"; }

// ---- chargement -------------------------------------------------------------------------------------------------------
void ext193b_load_assets(void) {
    long i;
    ext193b_bp_get(&ext193b_bp);
    for (i = 0; i < 2 + 110; i++)
        ext193b_vt[i] = TObjEneDD_ST_vtable[i];
    ext193b_vt[2 + 0] = (void *)olga_dtor;
    ext193b_vt[2 + 1] = (void *)olga_run_task;
    ext193b_vt[2 + 2] = (void *)olga_render;
    ext193b_vt[2 + 3] = (void *)nothing;
    ext193b_vt[2 + 13] = (void *)olga_get_name;
    parent_receive = (RecvFn)TObjEneDD_ST_vtable[2 + 25];
    ext193b_vt[2 + 25] = (void *)olga_receive;
    for (i = 53; i < 60; i++)
        ext193b_vt[2 + i] = (void *)nothing;       // statuts : la forme n'en prend aucun
    ext193b_vt[2 + 69] = (void *)nothing;
    ext193b_vt[2 + 70] = (void *)olga_on_hit;      // GC vt60
    ext193b_vt[2 + 71] = (void *)olga_on_death;    // GC vt61
    ext193b_vt[2 + 93] = (void *)nothing;
    ext193b_vt[2 + 94] = (void *)nothing;
    ext193b_vt[2 + 110] = (void *)nothing;
    ext193b_vt[2 + 111] = (void *)nothing;
    ext193b_fx_load();
}
void ext193b_release_assets(void) { ext193b_fx_release(); }

// ---- appui ------------------------------------------------------------------------------------------------------------
static ObMove *mv(long k) { return ext193b_bp.move[k]; }
static void se(Olga2 *o, long n) { ext193b_se(n, &o->e.pos); }
static void se_hold(Olga2 *o, long n) { ext193b_se_hold(n, o, &o->e.pos); }
static void once(const Vec3f *p, long g) { ext193b_particle(p, g, 1); }
static long frand(float k) { return (long)(ext193b_rand() * k); }
static long muted(Olga2 *o) { return o->berserk && o->possessed == 0xFFFF; }    // GC 802BBAF8, hors ligne
static void *player(unsigned short id) { return id == 0xFFFF ? 0 : get_player_by_id(id); }
static Vec3f *ppos(void *p) { return &((ObEnemy *)p)->pos; }
static long targetable(unsigned short id) { return ext193_player_targetable(player(id)); }
static float flat_dist(const Vec3f *a, const Vec3f *b, Vec3f *dir) {
    float dx = a->x - b->x, dz = a->z - b->z, d = njSqrt(dx * dx + dz * dz);
    if (dir) {
        dir->x = d > 0.00001f ? dx / d : 1.0f;
        dir->y = 0.0f;
        dir->z = d > 0.00001f ? dz / d : 0.0f;
    }
    return d;
}
static long iclamp(long v) { return v < 1 ? 1 : v; }
long ext193b_possessed_alive(Olga2 *o) { return o && o->possessed != 0xFFFF; }

// émetteurs de la forme (GC 802B9350, 802B9394, 802B9414)
static void emit_on(Olga2 *o, long k) { ext193b_emit_on(&o->emitter[k], &o->e.pos, emit_genre[k]); }
static void emit_off(Olga2 *o, long k) { ext193b_emit_off(&o->emitter[k]); }
static void emit_follow(Olga2 *o) {
    for (long k = 0; k < OB_EMITTERS; k++)
        if (o->emitter[k])
            ext193b_emit_on(&o->emitter[k], emit_node[k] >= 0 ? &o->nodes[emit_node[k]] : &o->e.pos, emit_genre[k]);
}

// ---- éléments (GC 802BCE64, 802BB738, 802BCF00, 802BCF80) -------------------------------------------------------------
static void apply_resist(Olga2 *o) {
    const unsigned long *src = (const unsigned long *)ext193b_bp.resist[BP_OLGA];
    short *r = (short *)o->resist, lo = 0x7FFF, hi = -0x8000;
    long i;
    for (i = 0; i < 8; i++)
        o->resist[i] = src[i];
    for (i = 1; i <= 5; i++) {
        if (r[i] < lo)
            lo = r[i];
        if (r[i] > hi)
            hi = r[i];
    }
    for (i = 1; i <= 5; i++)                       // toutes au plus haut, sauf la faible au plus bas
        r[i] = i == o->resist_kind ? lo : hi;
    TObjEnemy_reload_battle_params_keep_hp(o, 0, 0, o->resist);
}
static void apply_weak(void *e, long w) {
    switch (w) {
    case 1: entity_set_attribute_abeast(e); break;
    case 2: entity_set_attribute_machine(e); break;
    case 3: entity_set_attribute_dark(e); break;
    default: entity_set_attribute_native(e); break;
    }
}
static void elem_flash(Olga2 *o, long loud) {      // GC 802BBDC0 / 802BBDF0
    o->elem_timer = 52;
    o->elem_loud = loud;
    if (!muted(o))
        se(o, SE_WEAK0 + (o->weak & 3));
}
static void set_elements(Olga2 *o, long weak, long kind) {
    long changed = weak != o->weak || kind != o->resist_kind;
    o->weak = weak & 3;
    o->resist_kind = kind;
    apply_weak(o, o->weak);
    apply_resist(o);
    if (changed)
        elem_flash(o, 1);
    for (long i = 0; i < 2; i++)
        if (o->mag[i])
            apply_weak(o->mag[i], o->weak);      // le mag luit avec la forme (mag_emitters)
}
static long next_kind(Olga2 *o) {
    long k = o->resist_kind + frand(2.99f) + 1;
    return k > 4 ? k - 4 : k;
}
static long next_weak(Olga2 *o) {
    long k = o->weak + frand(2.99f) + 1;
    return k > 3 ? k - 4 : k;
}
static void elem_run(Olga2 *o) {                    // GC 802BBCBC
    if ((o->elem_loud && o->elem_timer >= 0) || o->phase == PH_INFO) {
        if (o->elem_timer % 24 == 0)
            once(&o->e.pos, 0x224);
    }
    if (o->elem_timer < 0) {
        o->elem_loud = 0;
        if (--o->elem_timer < -300)
            o->elem_timer = -300;
        return;
    }
    if (o->elem_timer == 0 && !muted(o))
        se(o, o->resist_kind >= 1 && o->resist_kind <= 4 ? SE_RES1 + o->resist_kind - 1 : SE_WEAK3);
    o->elem_timer--;
}

// ---- dégâts ------------------------------------------------------------------------------------------------------------
void ext193b_add_damage(Olga2 *o, long n) {         // GC 802BBE3C
    if (n <= 0 || o->berserk)
        return;
    if (o->phase == PH_WALK_DEF || (o->phase >= 9 && o->phase <= 0xB))
        n <<= 1;                                    // garde : coups comptés double
    o->dmg += n;
}
static void possessed_hit(Olga2 *o) {               // GC 802B980C : le coup va au joueur possédé
    void *p = player(o->possessed);
    if (p == 0 || !ext193_player_targetable(p))
        return;
    ext193_hit_player(o->possessed, ext193_jitter(0.1f, o->p_possess));
    ((ObEnemy *)p)->entity_flags |= 0x200;
    once(ppos(p), 0x212);
    Vec3f q = *ppos(p);
    q.y += 10.0f;
    once(&q, 0x223);
    if (!muted(o))
        ext193b_se(SE_POSSESS_HIT, 0);
}
static void spark(Olga2 *o) {                       // GC 802B92B4
    long hit = 0;
    for (long i = 0; o->e.spheres && i < 3; i++)
        if (o->e.spheres[i].flags & 0x4000000) {
            once(&o->nodes[sphere_nodes[i]], 0x223);
            hit = 1;
        }
    if (!hit)
        once(&o->e.center, 0x223);
}
// GC vt21 : en furie, seuls les coups de genre 0x14 ou de l'élément faible touchent ; les autres frappent le possédé.
// Les coups physiques (GC vt20 : attribut de l'arme) ne sont pas filtrés sur le DC.
static float olga_receive(Olga2 *o, void *src, void *sphere, ObHit h) {
    if (!o->berserk || h.kind == 0 || h.kind == 0x14 || h.kind == o->resist_kind)
        return parent_receive(o, src, sphere, h);
    possessed_hit(o);
    spark(o);
    return 0.0f;
}
static void olga_on_hit(Olga2 *o) {                 // GC vt60
    o->e.entity_flags &= ~0x200;
    o->tint = 1.0f;
    ext193b_add_damage(o, o->hp_prev - o->e.current_hp);
    if (ext193_online())
        o->hp_prev = o->e.current_hp;               // le reste (coups des autres) est compté à la fin de l'image
    if (o->berserk)
        se(o, SE_BSK_HIT);
}
static void olga_on_death(Olga2 *o) {               // GC vt61
    if (o->phase != PH_DEAD)
        set_phase(o, PH_DEAD);
}
static void note_hitter(Olga2 *o) {                 // GC 80010A28 : quatre joueurs au plus, sans doublon
    unsigned short id = o->e.last_attacker_id;
    if (id >= 4)
        return;
    for (long i = 0; i < 4; i++) {
        if (o->hitters[i] == id)
            return;
        if (o->hitters[i] == 0xFFFF) {
            o->hitters[i] = id;
            return;
        }
    }
}

// ---- possession (GC 802B99B4, 802B9AB0, 802B9914, 802B9B48) ------------------------------------------------------------
static long possess(Olga2 *o) {
    void *p;
    if (o->candidate == 0xFFFF)
        return 0;
    o->possessed = 0xFFFF;
    p = player(o->candidate);
    if (p == 0 || (((ObEnemy *)p)->entity_flags & 0x800)) {
        o->candidate = 0xFFFF;
        return 0;
    }
    o->possessed = o->candidate;                    // le GC change aussi le modèle du joueur : pas sur le DC
    return 1;
}
static void release_check(Olga2 *o) {
    void *p;
    long lost = 0;
    if (o->possessed == 0xFFFF)
        return;
    p = player(o->possessed);
    if (p == 0)
        lost = 1;
    else if (!ext193_player_targetable(p)) {
        Vec3f q = *ppos(p);
        q.y += 10.0f;
        ext193b_soul(o, &q, 0xFFFF, 30, 1);
        ext193b_hyoui(o, o->possessed, 1, 30);
        if (!muted(o))
            se(o, SE_SOUL);
        once(ppos(p), 0x36);
        lost = 1;
    }
    if (lost) {
        o->possessed = o->candidate = 0xFFFF;
        if (ext193_leads())
            set_elements(o, next_weak(o), next_kind(o));
    }
    if (o->phase == PH_CHG_CMN)
        o->possessed = o->candidate = 0xFFFF;
}

// ---- choix (GC 802BA0D8, 802BA178, 802B9FF4, 802BA060, 802BAE28, 802BB92C, 802BB9D0) -----------------------------------
static long hist_in(Olga2 *o, long p, long n) {     // GC 802BCE20 : p parmi les n dernières phases, celle-ci comprise
    for (long i = 0; i < n && i < OB_HIST; i++)
        if (o->hist[i] == p)
            return 1;
    return 0;
}
static long want_dpb(Olga2 *o) {
    static const unsigned char recent[4] = { 1, 0xD, 0x18, 0x1A };
    if (hist_in(o, PH_DPB, 3))
        return 0;
    for (long i = 0; i < 4; i++)
        if (hist_in(o, recent[i], 2))
            return 0;
    return o->dmg >= o->p_dpb_at;
}
static long want_jump(Olga2 *o) { return o->iai_count >= 3 || ext193_room2_distance(&o->e.pos) >= 350.0f; }
static long want_berserk(Olga2 *o) {
    return !o->berserk && !ext193_normal() && o->hp_snap - o->e.current_hp >= o->p_bsk_at;
}
static long want_calm(Olga2 *o) {
    if (!o->berserk)
        return 0;
    return o->hp_snap - o->e.current_hp >= o->p_bsk_end || (!ext193_story_mode() && o->bwait > 7);
}
static unsigned short pick_target(Olga2 *o) {       // premier visé (PV décroissants) qu'aucun rocher n'abrite
    long n = ext193_sort_players(), i;
    unsigned short id;
    if (n <= 0)
        return 0xFFFF;
    if (!o->berserk) {
        for (i = 0; i < n; i++) {
            id = ext193_sorted_player(i);
            void *p = player(id);
            if (p == 0 || !ext193b_rock_sheltered(o, ppos(p)))
                return id;
        }
        return 0xFFFF;
    }
    for (i = n - 1; i >= 0; i--) {                  // en furie : le plus faible d'abord
        id = ext193_sorted_player(i);
        void *p = player(id);
        if (p == 0 || !ext193b_rock_sheltered(o, ppos(p)))
            return id;
    }
    return 0xFFFF;
}
static long iai_choice(Olga2 *o) {
    long k = (o->rnd & 1) ? 0x10 : 0xF;
    void *p = player(o->target);
    if (p) {
        long a = (long)(atan2f(ppos(p)->x - o->e.pos.x, ppos(p)->z - o->e.pos.z) * TO_ANGLE);
        k = angle_diff_s16(o->e.angle_y, a) < 0 ? 0x10 : 0xF;
    }
    float r = ext193b_rand();
    if (!o->berserk) {
        if (r < 0.2f)
            k = 0x11;
        return k;
    }
    if (r < 0.6f)
        k = 0x11;
    r = ext193b_rand();
    float six = (float)o->p_pct6 / 100.0f;
    if (r <= six)
        k += 6;
    else if (r <= (float)o->p_pct3 / 100.0f + six)
        k += 3;
    return k;
}
static void mag_targets(Olga2 *o) {                 // GC 802BAD48
    long n = ext193_sort_players();
    unsigned short a = 0xFFFF, b = 0xFFFF;
    if (n > 0) {
        if (!o->berserk) {
            unsigned short s0 = ext193_sorted_player(0), s1 = ext193_sorted_player(1);
            a = (o->rnd & 1) ? s0 : s1;
            b = (o->rnd & 1) ? s1 : s0;
            if (!ext193_story_mode() && (o->rnd & 2)) {
                if (o->rnd & 4)
                    a = 0xFFFF;
                else
                    b = 0xFFFF;
            }
        } else
            a = b = ext193_sorted_player(n - 1);
    }
    if (o->mag[0])
        o->mag[0]->target = a;
    if (o->mag[1])
        o->mag[1]->target = b;
}
// point de marche (GC 802BD0CC) : le joueur visé, sinon 150 devant à ±3072, sinon autour du centre
static void walk_point(Olga2 *o) {
    void *p = player(o->target);
    Vec3f t, d;
    if (p == 0) {
        long a = o->e.angle_y + (long)((0.5f - ext193b_rand()) * 6144.0f);
        o->target = 0xFFFF;
        t.x = o->e.pos.x + njSin(a) * 150.0f;
        t.z = o->e.pos.z + njCos(a) * 150.0f;
        if (ext193_room2_distance(&o->e.pos) > 390.0f) {
            a = (long)(ext193b_rand() * 65535.0f);
            t.x = OLGA193_ROOM2_X + njSin(a) * 150.0f;
            t.z = njCos(a) * 150.0f;
        }
    } else
        t = *ppos(p);
    t.y = 0.0f;
    if (flat_dist(&t, &o->e.pos, &d) < 7.874f) {
        t.x = o->e.pos.x + d.x * 7.874f;
        t.z = o->e.pos.z + d.z * 7.874f;
    }
    o->walk_to = t;
}
// décision envoyée (GC 802BD58C, 802BD500, 802BD6E4) et reçue (GC 802BD5E8) : ici, appliquée sur place
static long who(unsigned short id) { return id < 4 ? id : 7; }
static unsigned short who_id(long k) { return (unsigned short)(k < 4 ? k : 0xFFFF); }
static void move_to(Olga2 *o, float x, float z) {   // les pieds suivent, sinon root_motion compterait le saut
    float dx = x - o->e.pos.x, dz = z - o->e.pos.z;
    o->nodes[N_FOOT_A].x += dx;
    o->nodes[N_FOOT_A].z += dz;
    o->nodes[N_FOOT_B].x += dx;
    o->nodes[N_FOOT_B].z += dz;
    o->e.pos.x = x;
    o->e.pos.z = z;
}
static void transmit(Olga2 *o, long phase) {        // docs/dc/566 : 85 bits sur 88
    NetBits c;
    net_clear(&c);
    net_put(&c, phase, 6);
    net_put(&c, o->rnd, 3);                         // seuls ses trois premiers bits servent
    net_put(&c, o->iai, 5);
    net_put(&c, o->weak, 2);
    net_put(&c, o->resist_kind, 3);
    net_put(&c, who(o->target), 3);
    net_put(&c, who(o->candidate), 3);
    net_put(&c, who(o->possessed), 3);
    for (long i = 0; i < 2; i++)
        net_put(&c, who(o->mag[i] ? o->mag[i]->target : 0xFFFF), 3);
    net_put(&c, o->berserk, 1);
    net_put(&c, o->third, 1);
    net_put(&c, o->defend, 1);
    o->walk_to.x = OLGA193_ROOM2_X + net_round(o->walk_to.x - OLGA193_ROOM2_X);
    o->walk_to.z = net_round(o->walk_to.z);
    move_to(o, OLGA193_ROOM2_X + net_round(o->e.pos.x - OLGA193_ROOM2_X), net_round(o->e.pos.z));
    net_put(&c, net_clamp(o->walk_to.x - OLGA193_ROOM2_X, 511), 10);
    net_put(&c, net_clamp(o->walk_to.z, 511), 10);
    net_put(&c, net_clamp(o->e.pos.x - OLGA193_ROOM2_X, 511), 10);
    net_put(&c, net_clamp(o->e.pos.z, 511), 10);
    o->e.angle_y &= 0xFF00;                         // les deux consoles partent du même angle
    net_put(&c, o->e.angle_y >> 8 & 0xFF, 8);
    ext193_net_send(NET_FORM2, o, &c);
}
static void set_third(Olga2 *o);
void ext193b_net(void *form, long kind, NetBits *c) {
    Olga2 *o = (Olga2 *)form;
    if (o->phase == PH_DEAD)
        return;
    if (kind == NET_ROCKS) {
        ext193b_net_rocks(o, c);
        return;
    }
    if (kind == NET_MINES) {
        ext193b_net_mines(o, c);
        return;
    }
    long p = net_get(c, 6);
    o->rnd = net_get(c, 3);
    o->iai = net_get(c, 5);
    o->weak_next = net_get(c, 2);
    o->kind_next = net_get(c, 3);
    set_elements(o, o->weak_next, o->kind_next);
    o->target = who_id(net_get(c, 3));
    o->candidate = who_id(net_get(c, 3));
    o->possessed = who_id(net_get(c, 3));
    for (long i = 0; i < 2; i++) {
        long k = net_get(c, 3);
        if (o->mag[i])
            o->mag[i]->target = who_id(k);
    }
    long furious = net_get(c, 1);
    if (furious != o->berserk) {                    // il vient d'arriver
        o->berserk = furious;
        o->blend = furious ? 1.0f : 0.0f;
    }
    if (net_get(c, 1) && !o->third)
        set_third(o);
    o->defend = net_get(c, 1);
    o->walk_to.x = OLGA193_ROOM2_X + (float)net_signed(c, 10);
    o->walk_to.y = 0.0f;
    o->walk_to.z = (float)net_signed(c, 10);
    float x = OLGA193_ROOM2_X + (float)net_signed(c, 10), z = (float)net_signed(c, 10);
    move_to(o, x, z);
    o->e.angle_y = net_get(c, 8) << 8;
    if (p <= 0x22)
        set_phase(o, p);
}
void ext193b_joined(void *form) {
    Olga2 *o = (Olga2 *)form;
    o->hp_prev = o->hp_snap = o->e.current_hp;
}
static void send(Olga2 *o, long phase, long walk) {
    o->rnd = frand(127.0f);
    o->iai = iai_choice(o);
    set_elements(o, o->weak_next, o->kind_next);
    mag_targets(o);
    if (walk)
        walk_point(o);
    if (ext193_online())
        transmit(o, phase);
    set_phase(o, phase);
}
static void walk_cmn(Olga2 *o) { send(o, o->defend ? PH_WALK_CMN : PH_WALK_DEF, 1); }    // GC 802BD4B0
static void walk_next(Olga2 *o) {                   // GC 802BD3F0
    long n = o->third ? (o->defend ? 7 : 10) : (o->defend ? 8 : 0xB);
    long p = o->phase;
    if (p == 6 || p == 9)
        return;
    if (p >= 7 && p <= 0xB) {
        o->target = pick_target(o);
        n = p - 1;
    }
    send(o, n, 1);
}
static void bwalk_next(Olga2 *o) {                  // GC 802BD310
    long n = o->third ? 0x1F : 0x21, p = o->phase;
    if (p == PH_B_WALK)
        return;
    if (p > PH_B_WALK && p < 0x22) {
        unsigned short old = o->target, t = pick_target(o);
        if (t == 0xFFFF && targetable(old))
            t = old;
        o->target = t;
        if (!ext193_story_mode() && (p & 1))
            o->target = 0xFFFF;
        n = p - 1;
    }
    send(o, n, 1);
}
static void bsk_decide(Olga2 *o) {                  // GC 802BDF1C
    if (o->timer != 0)
        return;
    if (o->hist[1] == PH_BKJUMP) {
        if (want_calm(o)) {
            send(o, PH_CHG_CMN, 0);
            return;
        }
        if (o->possessed == 0xFFFF) {
            unsigned short c = ext193_random_player();
            if (c != 0xFFFF) {
                o->candidate = c;
                send(o, PH_BSK_AGAIN, 0);
                return;
            }
        }
    }
    if (want_jump(o))
        send(o, PH_BKJUMP, 0);
    else if (want_dpb(o))
        send(o, PH_DPB, 0);
    else
        bwalk_next(o);
}

// ---- mouvement ---------------------------------------------------------------------------------------------------------
static long turn(Olga2 *o) {                        // GC 802BA208 : 0 une fois à moins de 10 du point
    Vec3f d;
    float dist = flat_dist(&o->walk_to, &o->e.pos, &d);
    if (dist < 10.0f)
        return 0;
    if (dist > 25.0f) {
        long rate = o->berserk ? 0x369 : 0x1B4, old = o->e.angle_y;
        o->e.angle_y = angle_approach(old, (long)(atan2f(d.x, d.z) * TO_ANGLE), rate);
        long diff = angle_diff_s16(old, o->e.angle_y);
        if (diff == rate || diff == -rate) {
            if (!o->turn_se) {
                se(o, SE_TURN);
                o->turn_se = 1;
            }
        } else
            o->turn_se = 0;
    }
    return 1;
}
static void snap(Olga2 *o) {                        // GC 802BA314 : sur le sol, dans la salle (rayon 398)
    Vec3f d;
    float r = flat_dist(&o->e.pos, &ob_centre, &d);
    if (r > 398.0f) {
        o->e.pos.x = OLGA193_ROOM2_X + d.x * 398.0f;
        o->e.pos.z = d.z * 398.0f;
    }
    o->e.pos.y = 0.0f;
}
static void root_motion(Olga2 *o) {                 // GC 802B9E70 : le pied posé (le plus bas) reste en place
    Vec3f a, b, f;
    long side;
    a.x = o->nodes[N_FOOT_A].x - o->e.pos.x;
    a.y = o->nodes[N_FOOT_A].y - o->e.pos.y;
    a.z = o->nodes[N_FOOT_A].z - o->e.pos.z;
    b.x = o->nodes[N_FOOT_B].x - o->e.pos.x;
    b.y = o->nodes[N_FOOT_B].y - o->e.pos.y;
    b.z = o->nodes[N_FOOT_B].z - o->e.pos.z;
    side = a.y < b.y;
    f = side ? b : a;
    o->walk_delta = ob_zero;
    if (o->foot_side == side) {
        o->walk_delta.x = o->foot_prev.x - f.x;
        o->walk_delta.z = o->foot_prev.z - f.z;
    }
    o->foot_side = side;
    o->foot_prev = f;
}
static void walk_step(Olga2 *o) {                   // GC 802B9E34
    o->e.pos.x += o->walk_delta.x;
    o->e.pos.z += o->walk_delta.z;
    snap(o);
}
static void walk_frame(Olga2 *o) {
    if (!o->turn_done && !turn(o))
        o->turn_done = 1;
    walk_step(o);
}
static void hp_third(Olga2 *o) {                    // GC 802BA1C4 et 802BBE98
    if (!o->third && o->e.max_hp > 0 && (float)o->e.current_hp / (float)o->e.max_hp < 0.33333334f)
        set_third(o);
}
static void set_third(Olga2 *o) {
    o->third = 1;
    o->motions[2].speed = o->motions[3].speed = o->p_walk3[0] * 0.28f;
    o->motions[14].speed = o->p_walk3[1] * 0.28f;
}

// ---- phases : entrée ---------------------------------------------------------------------------------------------------
static void set_timer(Olga2 *o, long t) { o->timer = o->timer0 = t; }
static void enter(Olga2 *o, long p) {
    switch (p) {
    case PH_WAIT: set_timer(o, 90); break;
    case PH_INFO:
        set_timer(o, o->p_info);
        ext193b_mag_attach(o, 1);
        break;
    case PH_SEARCH:
        set_timer(o, 150);
        se(o, SE_SEARCH);
        break;
    case PH_NIRAMU: set_timer(o, 45); break;
    case PH_WALK_CMN:
    case PH_WALK_DEF:
        set_timer(o, 75);
        o->turn_done = 0;
        o->defend = p == PH_WALK_DEF;
        ext193b_mag_attach(o, 0);
        if (p == PH_WALK_DEF)
            emit_on(o, 0xD);
        break;
    case 6: case 7: case 8: case 9: case 0xA: case 0xB:
        set_timer(o, 75);
        o->turn_done = 0;
        ext193b_mag_attach(o, 0);
        if (p >= 9)
            emit_on(o, 0xD);
        break;
    case PH_KAMAE:
        set_timer(o, o->p_kamae);
        if (o->iai == 0x10)
            se(o, SE_KAMAE_F);
        else if (o->iai == 0xF)
            se(o, SE_KAMAE_L);
        else if (o->iai == 0x11)
            se(o, SE_KAMAE_R);
        emit_off(o, 0xD);
        break;
    case PH_BKJUMP:
        set_timer(o, 100);
        o->jump_from = o->e.pos;
        o->iai_count = 0;
        if (!o->berserk)
            ext193b_mag_attach(o, 1);
        break;
    case PH_DPB:
        set_timer(o, 180);
        se(o, SE_DPB);
        ext193b_mag_attach(o, o->berserk);
        break;
    case PH_CHG_BSK:
    case PH_BSK_AGAIN:
        set_timer(o, 120);
        if (p == PH_CHG_BSK) {
            o->bwait = 0;
            emit_on(o, 6);
        }
        se(o, SE_BSK_START);
        ext193b_mag_attach(o, 1);
        if (o->candidate != 0xFFFF) {
            ext193b_soul(o, &o->nodes[N_SOUL], o->candidate, 120, 0);
            ext193b_hyoui(o, o->candidate, 0, 120);
        }
        break;
    case PH_CHG_CMN:
        set_timer(o, 99);
        se(o, SE_BSK_START);
        emit_on(o, 7);
        ext193b_mag_attach(o, 1);
        if (o->possessed != 0xFFFF) {
            void *pl = player(o->possessed);
            if (pl) {
                Vec3f q = *ppos(pl);
                q.y += 10.0f;
                ext193b_soul(o, &q, 0xFFFF, 99, 1);
                once(ppos(pl), 0x36);
            }
            ext193b_hyoui(o, o->possessed, 1, 99);
            if (!muted(o))
                se(o, SE_SOUL);
        }
        break;
    case PH_B_WAIT:
        set_timer(o, 49);
        o->bwait++;
        break;
    case PH_B_BJ_WAIT:
        set_timer(o, o->p_bj_wait);
        o->bwait++;
        break;
    case 0x1D: case 0x1E: case 0x1F: case 0x20: case 0x21:
        set_timer(o, 75);
        o->turn_done = 0;
        ext193b_mag_attach(o, 1);
        break;
    case PH_WAITNEXT: set_timer(o, 0); break;
    case PH_DEAD:
        o->dead = 1;
        o->e.entity_flags |= 0x800;
        ((ObFn)VTB(o, 101))(o);                     // plus une cible
        ext193b_mag_kill_all(o);
        for (long k = 0; k < OB_EMITTERS; k++)
            emit_off(o, k);
        break;
    default:                                        // 0xF..0x17 : iai
        if (p >= PH_IAI && p <= 0x17) {
            set_timer(o, 71);
            o->iai_count++;
        }
        break;
    }
}

static void set_phase(Olga2 *o, long p) {           // GC 802BC7A8
    long i, a;
    if (o->phase == PH_DEAD)
        return;
    for (i = OB_HIST - 1; i > 0; i--)
        o->hist[i] = o->hist[i - 1];
    o->hist[0] = p;
    o->phase = p;
    o->e.phase = (short)p;
    a = ph_anim[p];
    if (a >= 0 && a != o->e.motion_index) {
        o->e.motion_index = (short)a;
        o->e.motion_speed = o->motions[a].speed;
    }
    o->pflags = PH_HIT_OFF(p) ? 0 : 1;
    if (o->e.spheres)
        ((ObFn)VTB(o, o->pflags ? 99 : 100))(o);    // sphères allumées ou éteintes
    enter(o, p);
}

// ---- phases : chaque image (frame), puis décision (master) --------------------------------------------------------------
static long tick(Olga2 *o) { return --o->timer < 0; }
static void jump_ease(Olga2 *o) {                   // GC 802B9D2C : vers le centre, t de 0,1 à 0,7
    float f = 1.0f - (float)o->timer / (float)o->timer0, k = 1.0f;
    if (f <= 0.1f)
        k = 0.0f;
    else if (f < 0.7f)
        k = (f - 0.1f) / 0.59999996f;
    k = ext193_ease(k);
    o->e.pos.x = o->jump_from.x + (ob_centre.x - o->jump_from.x) * k;
    o->e.pos.y = o->jump_from.y + (ob_centre.y - o->jump_from.y) * k;
    o->e.pos.z = o->jump_from.z + (ob_centre.z - o->jump_from.z) * k;
}
static void back_to_wait(Olga2 *o, long bsk_phase) { set_phase(o, o->berserk ? bsk_phase : PH_WAIT); }

static void frame_fn(Olga2 *o) {
    long p = o->phase, t0 = o->timer0;
    switch (p) {
    case PH_WAIT:
    case PH_SEARCH:
    case PH_B_WAIT:
    case PH_B_BJ_WAIT:
        if (tick(o))
            set_phase(o, PH_WAITNEXT);
        break;
    case PH_INFO:
        se_hold(o, SE_INFO);
        if (tick(o)) {
            se(o, SE_SOUL);
            set_phase(o, PH_SEARCH);
        }
        break;
    case PH_NIRAMU:
        if (o->timer == t0 - 30 && o->target != 0xFFFF) {
            se(o, SE_GLARE);
            once(&o->nodes[N_EYE], 0x223);
        }
        if (tick(o))
            set_phase(o, PH_WAITNEXT);
        break;
    case PH_WALK_CMN:
    case PH_WALK_DEF:
        walk_frame(o);
        if (tick(o))
            set_phase(o, PH_KAMAE);
        break;
    case 6: case 7: case 8: case 9: case 0xA: case 0xB:
    case 0x1D: case 0x1E: case 0x1F: case 0x20: case 0x21:
        walk_frame(o);
        if (tick(o))
            set_phase(o, PH_WAITNEXT);
        break;
    case PH_KAMAE:
        if (o->timer == t0 - 7)
            se(o, SE_JUMP);                         // GC a604 : son du saut (fusionné, docs/dc/313b)
        if (tick(o))
            set_phase(o, PH_WAITNEXT);
        break;
    case PH_BKJUMP:
        jump_ease(o);
        if (o->timer == t0 - 7)
            se(o, SE_JUMP);
        if (o->timer == t0 - 22)
            se(o, SE_JUMP2);
        hp_third(o);
        if (o->timer == 55 || o->timer == 45 || o->timer == 65) {
            once(&o->e.pos, 0x221);
            once(&o->e.pos, 0x22F);
        }
        if (o->timer == 65)
            camera_quake(1);
        if (tick(o))
            back_to_wait(o, PH_B_BJ_WAIT);
        break;
    case PH_DPB:
        if (o->timer == t0 - 60)
            se(o, SE_DPB_CALL);
        if (o->timer == t0 - 120) {                 // GC 802BA498 : coups sur la forme et sur chaque mag vivant
            ext193b_dpb(o, &o->e.pos, 150.0f);
            for (long i = 0; i < 2; i++)
                if (o->mag[i] && ext193b_mag_alive(o->mag[i]))
                    ext193b_dpb(o, &o->mag[i]->e.pos, 100.0f);
        }
        if (o->timer == 160)
            emit_on(o, 8), emit_on(o, 9), emit_on(o, 10);
        else if (o->timer == 130)
            emit_on(o, 11), emit_on(o, 12);
        else if (o->timer == 80)
            emit_off(o, 8), emit_off(o, 9), emit_off(o, 10);
        else if (o->timer == 73)
            emit_off(o, 11), emit_off(o, 12);
        if (o->timer == 54)
            camera_quake(1);
        if (tick(o)) {
            o->dmg = 0;
            back_to_wait(o, PH_B_WAIT);
        }
        break;
    case PH_CHG_BSK:
    case PH_BSK_AGAIN:
        if (p == PH_CHG_BSK) {
            o->blend = 1.0f - (float)o->timer / (float)t0;
            if (o->blend < 0.0f)
                o->blend = 0.0f;
            if (o->blend > 1.0f)
                o->blend = 1.0f;
        }
        se_hold(o, SE_BSK_CHG);
        if (tick(o)) {
            if (p == PH_CHG_BSK) {
                o->berserk = 1;
                o->blend = 1.0f;
            }
            if (possess(o)) {
                void *pl = player(o->possessed);
                if (!muted(o))
                    se(o, SE_SOUL);
                if (pl)
                    once(ppos(pl), 0x36);
            }
            if (p == PH_CHG_BSK) {
                o->hp_snap = o->e.current_hp;
                emit_off(o, 6);
            }
            set_phase(o, PH_B_WAIT);
        }
        break;
    case PH_CHG_CMN:
        o->blend = (float)o->timer / (float)t0;
        if (o->blend < 0.0f)
            o->blend = 0.0f;
        if (o->blend > 1.0f)
            o->blend = 1.0f;
        se_hold(o, SE_BSK_CHG);
        if (tick(o)) {
            o->berserk = 0;
            o->blend = 0.0f;
            o->hp_snap = o->e.current_hp;
            emit_off(o, 7);
            set_phase(o, PH_WAIT);
        }
        break;
    default:
        if (p >= PH_IAI && p <= 0x17) {             // iai (GC 802BE5CC)
            long full = p == 0x11 || p == 0x14 || p == 0x17;
            if (o->timer == t0 - 13)
                se(o, SE_IAI);
            if (o->timer == t0 - 23) {
                if (full)
                    se(o, SE_IAI_F);
                ext193b_wave(o, p);
            }
            if (o->timer == 24)
                camera_quake(1);
            if (tick(o)) {
                if (p <= 0x11)
                    back_to_wait(o, PH_B_WAIT);
                else {
                    long k = p - PH_IAI;
                    set_phase(o, (((o->rnd & 1) + k % 3 + 1) % 3) + (k / 3 - 1) * 3 + PH_IAI);
                }
            }
        }
        break;
    }
}

static void chase_fn(Olga2 *o) {                    // en ligne, chaque console les tire de la même graine
    long d = o->timer0 - o->timer;
    if (o->phase == PH_B_BJ_WAIT && o->timer > 29 && d % 30 == 0) {
        ext193b_seed(ext193_online() ? (o->rnd & 7) * 0x101 + d : -1);
        ext193b_rock_chase(o);
        ext193b_seed(-1);
        camera_quake(1);
    }
}
static void master_fn(Olga2 *o) {
    long p = o->phase;
    chase_fn(o);
    if (!ext193_leads())                            // en ligne : l'action vient de celui qui mène
        return;
    switch (p) {
    case PH_WAIT:                                   // GC 802BF288
        if (o->timer != 0)
            break;
        if (want_jump(o))
            send(o, PH_BKJUMP, 0);
        else if (o->hist[1] == PH_BKJUMP && want_berserk(o)) {
            o->candidate = ext193_random_player();
            send(o, PH_CHG_BSK, 0);
        } else if (want_dpb(o))
            send(o, PH_DPB, 0);
        else if (o->hist[1] == PH_BKJUMP) {
            o->weak_next = next_weak(o);
            o->kind_next = next_kind(o);
            send(o, PH_INFO, 0);
        } else
            send(o, PH_SEARCH, 0);
        break;
    case PH_SEARCH:
        if (o->timer == 0) {
            o->target = pick_target(o);
            if (o->target == 0xFFFF)
                walk_cmn(o);
            else
                send(o, PH_NIRAMU, 0);
        }
        break;
    case PH_NIRAMU:
        if (o->timer == 0)
            walk_next(o);
        break;
    case 6: case 7: case 8: case 9: case 0xA: case 0xB:
        if (o->timer == 0) {
            if (p == 9 || p == 6) {
                o->defend = p == 9;
                send(o, PH_KAMAE, 0);
            } else
                walk_next(o);
        }
        break;
    case PH_KAMAE:
        if (o->timer == 0)
            send(o, o->iai, 0);
        break;
    case PH_BKJUMP:
        if (o->timer == 45)
            ext193b_rocks_fall(o, 0);
        break;
    case PH_DPB:
        if (o->timer == 0x22)
            ext193b_rocks_fall(o, 0);
        break;
    case PH_B_WAIT:
        bsk_decide(o);
        break;
    case PH_B_BJ_WAIT:
        bsk_decide(o);
        break;
    case 0x1D: case 0x1E: case 0x1F: case 0x20: case 0x21:
        if (o->timer == 0) {
            if (p == PH_B_WALK)
                send(o, o->iai, 0);
            else
                bwalk_next(o);
        }
        break;
    case PH_WAITNEXT:                               // GC 802BDD1C
        if (o->e.entity_flags & 0x800)
            set_phase(o, PH_DEAD);
        else
            back_to_wait(o, PH_B_WAIT);
        break;
    default:
        if (p >= PH_IAI && p <= 0x17 && o->timer == 4)
            ext193b_rocks_fall(o, 0);
        break;
    }
}

// ---- pieds ---------------------------------------------------------------------------------------------------------------
static void steps(Olga2 *o) {                       // GC 802B9524
    static const unsigned char feet[2] = { N_STEP_B, N_STEP_A };
    for (long i = 0; i < 2; i++) {
        Vec3f *f = &o->nodes[feet[i]];
        if (!o->foot_down[i]) {
            if (f->y < 5.0f) {
                o->foot_down[i] = 1;
                ext193b_se(SE_STEP, f);
                once(f, 0x220);
                once(f, o->berserk ? 0x229 : 0x222);
                ext193_vibrate(100.0f, f, 0xC0, 0xF);
            }
        } else if (f->y > 7.5f)
            o->foot_down[i] = 0;
    }
}
static void stomp(Olga2 *o) {                       // GC 802BB244 et 802BB0B4
    for (long k = 0; k < 6; k++) {
        Vec3f *f = &o->nodes[stomp_nodes[k]], *was = &o->nodes_prev[stomp_nodes[k]];
        ext193b_rocks_break_near(f, 10.0f);
        if (f->y - o->e.pos.y > 10.0f)
            continue;
        float dx = f->x - was->x, dy = f->y - was->y, dz = f->z - was->z;
        if (dx * dx + dy * dy + dz * dz < 1.0f)
            continue;
        for (long i = 0; i < 4; i++) {
            ObEnemy *p = (ObEnemy *)get_player_by_id(i);
            Vec3f d;
            if (p == 0 || !ext193_player_here(p) || flat_dist(&p->pos, f, &d) >= 10.0f)
                continue;
            Vec3f q = *f;                           // poussé à 10 du pied
            q.x += d.x * 10.0f;
            q.z += d.z * 10.0f;
            q.y = p->pos.y;
            ext193_place_player(p, &q);
            if (!ext193_player_targetable(p))
                continue;
            long n = o->p_stomp;
            if (o->berserk)
                n = (long)((float)n * o->p_bsk_k);
            ext193b_strike(o, p, ext193_jitter(0.1f, n));
        }
    }
}
static void legs(Olga2 *o) {                        // GC 802B9F50
    for (long i = 0; i < 6; i++) {
        float y = o->nodes[leg_node[i]].y;
        if (y < leg_h[i] || y > leg_h[i] + 20.0f)
            emit_off(o, leg_emit[i]);
        else
            emit_on(o, leg_emit[i]);
    }
}

// ---- caméra (GC 802BAC2C, 802BA914, 802BA974) ----------------------------------------------------------------------------
static void player_camera(Olga2 *o) {
    long fixed = o->phase == PH_DPB || o->phase == PH_B_BJ_WAIT;
    Vec3f at, eye;
    at.x = eye.x = 0.0f;
    if (fixed) {
        at.y = 34.8f;
        at.z = -5.0f;
        eye.y = 10.43f;
        eye.z = 70.42f;
    } else {                                        // le joueur local regarde Olga (100 au-dessus de sa base)
        ObEnemy *p = (ObEnemy *)get_player_by_id(local_slot);
        Vec3f q;
        if (p == 0)
            return;
        at.y = 19.8f;
        at.z = -5.0f;
        q = o->e.pos;
        q.y += 100.0f;
        float dy = q.y - (p->pos.y + at.y), d = flat_dist(&q, &p->pos, 0) + at.z;
        if (d <= 15.0f)
            d = 15.0f;
        eye.z = 55.42f;
        eye.y = 25.43f - dy * 55.42f / d;
        if (eye.y < 10.0f) {
            eye.y = 10.0f;
            if (dy > 0.00001f) {
                eye.z = d * 9.799999f / dy;
                if (eye.z < 47.92f)
                    eye.z = 47.92f;
            }
        }
    }
    camera_set_player_relative_view(&at, &eye);
}

// ---- tâche ----------------------------------------------------------------------------------------------------------------
static void spheres(Olga2 *o) {
    Vec3f p[3];
    if (o->e.spheres == 0)
        return;
    for (long i = 0; i < 3; i++)
        p[i] = o->nodes[sphere_nodes[i]];
    entity_spheres_place_from_offsets(o, p);
}

static void olga_run_task(Olga2 *o) {               // GC vt1 (802BC85C)
    if (is_edit_mode())
        return;
    ((ObFn)VTB(o, 50))(o);                         // états d'attaque, comme le Gol Dragon
    ((ObFn)VTB(o, 51))(o);
    if (boss_any_player_in_photon_chain())
        return;
    if (o->phase != PH_DEAD && o->e.current_hp < 1)
        olga_on_death(o);                           // l'appel du jeu (slot 71) peut manquer : on regarde les PV
    if (((ObFnL)VTB(o, 41))(o)) {                   // coup reçu cette image
        note_hitter(o);
        TObjEnemy_clear_damage_state(o);
    }
    root_motion(o);
    frame_fn(o);
    if (o->phase != PH_DEAD)
        master_fn(o);
    TObjMotion_advance_motion(o);
    o->e.center = o->e.pos;
    o->e.center.y += 30.0f;
    spheres(o);
    if (o->phase != PH_DEAD) {
        entity_collide_with_players_and_enemies(o);
        LockOn_offer_object_as_target_wrap(o);
        radar_add_marker_scaled(&o->e.pos, (long)0xFFFFA24C, 1, 1, 4.0f);
        stomp(o);
        player_camera(o);
    }
    o->tint -= 0.06666667f;
    if (o->tint < 0.0f)
        o->tint = 0.0f;
    for (long i = 0; i < OB_NODES; i++)
        o->nodes_prev[i] = o->nodes[i];
    if (o->berserk && o->phase != PH_DEAD)
        se_hold(o, SE_BSK_LOOP);
    elem_run(o);
    release_check(o);
    if (o->phase != PH_DEAD) {
        steps(o);
        legs(o);
    }
    emit_follow(o);
    ext193b_rocks_run(o);
    TObject_run_tasks(&o->child_root);
    if (ext193_online())
        ext193b_add_damage(o, o->hp_prev - o->e.current_hp);
    o->hp_prev = o->e.current_hp;
    TObjEnemy_save_prev_phase(o);
}

// ---- rendu ----------------------------------------------------------------------------------------------------------------
static void node_callback(void) {                   // avant chaque nœud dessiné
    Olga2 *o = cb_olga;
    long n = cb_node++;
    while (cb_next < OB_NODES && ob_node_ids[cb_next] == n) {
        enemy_camera_calc_point(&ob_node_off[cb_next], &o->nodes[cb_next]);
        cb_next++;
    }
}
static void shift_nodes(Olga2 *o) {                 // sans dessin, les points suivent la position
    float dx = o->e.pos.x - o->drawn_at.x, dy = o->e.pos.y - o->drawn_at.y, dz = o->e.pos.z - o->drawn_at.z;
    for (long i = 0; i < OB_NODES; i++) {
        o->nodes[i].x += dx;
        o->nodes[i].y += dy;
        o->nodes[i].z += dz;
    }
    o->drawn_at = o->e.pos;
}
static void olga_render(Olga2 *o) {
    BinModel *m = ext193_bml();
    if (is_edit_mode())
        return;
    if (m && !o->dead) {
        // GC : deux corps fondus par le poids +0x41C ; DC : le corps le plus présent
        long k = o->blend < 0.5f ? M_BODY : M_BODY_BSK;
        o->e.model = m->entry[k].object;
        njSetTexture(m->entry[k].texlist ? (void *)m->entry[k].texlist : (void *)o->e.texlist);
        nj_control_3d_clear_0x400();
        njPushMatrixEx();
        njTranslateEx(&o->e.pos);
        njRotateY(0, o->e.angle_y);
        cb_olga = o;
        cb_node = cb_next = 0;
        set_object_node_callback(node_callback);
        enemy_draw_select_render_state();
        entity_draw_simple_motion(o);
        FUN_8c39ec04();
        set_object_node_callback(0);
        njPopMatrixEx();
        o->drawn_at = o->e.pos;
    } else
        shift_nodes(o);
    ext193b_rocks_render();
    TObject_render_nodes(&o->child_root);
}

// ---- création, destruction ------------------------------------------------------------------------------------------------
static void read_params(Olga2 *o) {                 // GC 802BBEE8
    ObMove *a = mv(MV_OLGA), *s = mv(MV_SPEED), *g = mv(MV_MAG);
    o->p_stomp = (long)a->f[1];
    if (o->p_stomp <= 0)
        o->p_stomp = 20;
    o->p_possess = (long)a->f[4];
    if (o->p_possess <= 0)
        o->p_possess = 20;
    o->p_bj_wait = (long)a->f[5];
    if (o->p_bj_wait <= 0)
        o->p_bj_wait = 60;
    o->p_dpb_at = a->i[0] < 1 ? 200 : a->i[0];
    o->p_bsk_at = a->i[1] < 1 ? 200 : a->i[1];
    o->p_bsk_end = a->i[2] < 1 ? 200 : a->i[2];
    o->p_kamae = a->i[3] < 1 ? 60 : a->i[3];
    o->p_pct3 = a->i[4];
    o->p_pct6 = a->i[5];
    if (o->p_pct3 < 0 || o->p_pct3 > 100 || o->p_pct6 < 0 || o->p_pct6 > 100 || o->p_pct3 + o->p_pct6 > 100) {
        o->p_pct3 = 25;
        o->p_pct6 = 10;
    }
    o->p_walk[0] = s->f[0] > 0.0f ? s->f[0] : 1.0f;
    o->p_walk[1] = s->f[1] > 0.0f ? s->f[1] : 1.0f;
    o->p_bsk_k = s->f[2] > 0.0f ? s->f[2] : 1.0f;
    o->p_info = (long)s->f[3];
    if (o->p_info <= 0)
        o->p_info = 120;
    o->p_walk3[0] = g->f[2] > 0.0f ? g->f[2] : 1.0f;
    o->p_walk3[1] = g->f[3] > 0.0f ? g->f[3] : 1.0f;
}

void *ext193b_create(const OlgaSpawn193 *s) {       // GC 802BDC98
    long i;
    BinModel *m = ext193_bml();
    if (m == 0 || s == 0)
        return 0;
    Olga2 *o = (Olga2 *)THeap_heap_alloc(obj_heap, sizeof(Olga2));
    if (o == 0)
        return 0;
    TObjEneDD_ST_ctor(o, tl_04);
    for (char *c = (char *)&o->child_root; c < (char *)(o + 1); c++)
        *c = 0;
    TObject_ctor(&o->child_root, 0);
    o->child_root.name = ob_child_name;
    ObEnemy *e = &o->e;
    e->o.vt = ext193b_vt;
    e->o.name = ob_class_name;
    e->o.size = sizeof(Olga2);
    o->plot = s->plot;
    for (i = 0; i < 0x40 / 4; i++)
        ext193b_rec[i] = ((const long *)s->rec)[i];
    TObjEnemy_call_init_from_enemy_entry(o, s->rec);
    enemy_reset_map_state_entry(o);
    e->pos = ob_centre;
    e->angle_y = 0x8000;
    TObjEnemy_init_position(o);
    e->model = m->entry[M_BODY].object;
    e->texlist = m->entry[M_BODY].texlist;
    e->scale.x = e->scale.y = e->scale.z = 1.0f;
    TObjEnemy_setup_collision_spheres(o, ob_spheres, 3);
    for (i = 0; i < 15; i++)
        o->motions[i] = ob_motions0[i];
    read_params(o);
    o->motions[2].speed = o->motions[3].speed = o->p_walk[0] * 0.28f;
    o->motions[14].speed = o->p_walk[1] * 0.28f;
    e->motion_ctrl = 0;
    e->motion_table = o->motions;
    e->motion_list = m->motion;
    e->motion_index = 0;
    TObjMotion_set_motion(o, 0);
    TObjEnemy_init_battle_params(o, ext193b_bp.stats[BP_OLGA], ext193b_bp.attack[BP_OLGA], ext193b_bp.resist[BP_OLGA]);
    TObjEnemy_set_drop_rt_index(o, 0x4F);           // comme le contrôleur, qui demande le butin (ItemPTl : 0x4F taux 100, 0x4E : 0)
    e->wall_margin = 20.0f;
    o->possessed = o->candidate = o->target = 0xFFFF;
    for (i = 0; i < 4; i++)
        o->hitters[i] = 0xFFFF;
    for (i = 0; i < OB_HIST; i++)
        o->hist[i] = -1;
    for (i = 0; i < OB_NODES; i++)
        o->nodes[i] = o->nodes_prev[i] = e->pos;
    o->drawn_at = e->pos;
    o->foot_side = -1;
    o->hp_snap = o->hp_prev = e->current_hp;
    o->elem_timer = -1;
    o->weak = -1;                                   // forcé au premier réglage
    o->weak_next = s->variant & 3;                  // GC : variante reçue en 6xA3
    o->kind_next = ((s->variant >> 2) & 3) + 1;
    set_elements(o, o->weak_next, o->kind_next);
    ext193b_bind(o);
    ext193b_rocks_reset();
    o->mag[0] = ext193b_mag_create(o, 0);
    o->mag[1] = ext193b_mag_create(o, 1);
    o->phase = -1;
    set_phase(o, PH_WAIT);
    return o;
}

long ext193b_finished(void *v) { return v && ((Olga2 *)v)->phase == PH_DEAD; }
void ext193b_position(void *v, Vec3f *out) {
    if (v && out)
        *out = ((Olga2 *)v)->e.pos;
}
// GC FUN_802BCB60 : *a = dernier attaquant (GC +0x2D6, DC +0x306), *b = tueur (GC +0x2D4, DC +0x1B6), out = les joueurs qui
// l'ont touchée (GC : u16 de +0xFC ; DC : notés par la forme)
void ext193b_rewards(void *v, short *a, short *b, short out[4]) {
    Olga2 *o = (Olga2 *)v;
    if (o == 0)
        return;
    if (a)
        *a = (short)o->e.last_attacker_id;
    if (b)
        *b = (short)o->e.killer_id;
    if (out)
        for (long i = 0; i < 4; i++)
            out[i] = (short)o->hitters[i];
}

// Le contrôleur porte les mêmes fiches que la forme (GC 802AC180, entrée 0x2C) : l'expérience de la victoire y est lue.
void ext193b_stats(void *e) {
    TObjEnemy_init_battle_params(e, ext193b_bp.stats[BP_OLGA], ext193b_bp.attack[BP_OLGA], ext193b_bp.resist[BP_OLGA]);
}

static void *olga_dtor(Olga2 *o, short del) {      // GC 802BD7A8
    if (o) {
        o->e.o.vt = ext193b_vt;
        for (long k = 0; k < OB_EMITTERS; k++)
            emit_off(o, k);
        ext193b_mag_kill_all(o);
        ext193b_rocks_clear();
        ext193b_bind(0);
        camera_restore_player_mode();             // la vue relative est posée à chaque image
        entity_free_collision_spheres(o);
        TObject_dtor(&o->child_root, -1);
        TObjEneDD_ST_dtor(o, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, o);
    }
    return o;
}

}
