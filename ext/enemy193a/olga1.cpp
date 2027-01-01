// Phase 193, lot 193a (docs/dc/313a-olga-forme1.md) : première forme d'Olga Flow (TBoss6Type1) de PSO Ep1&2 GameCube
// sur le DC.
//
// Réécriture DC de la classe GC (802B1854..802B8E70, création 802B8E70) d'après son comportement : parent DC
// TObjEneDD_ST, comme le Gol Dragon (ext/enemy174). Aucune ligne GC recopiée.
// Le contrôleur (ext/enemy193, TBoss6PlotFalz) la crée par ext193a_create et la détruit quand ext193a_finished rend 1.
//
// Pas de réseau : le GC envoie chaque changement de phase en 6xA4 depuis la console maîtresse ; ici chaque console
// joue sa forme et applique le paquet sur place (send). Phases 0 à 0x28 toutes gardées ; en Normal, 0x1D à 0x20 et
// 0x25 ne sont pas atteintes, comme sur GC.
//
// Vtable : copie de celle de TObjEneDD_ST (8C26DB1C) au chargement ; slots propres : 0 à 3, 13 nom, 53..59, 69 à 71
// (70 touché, 71 mort : GC 60 et 61), 93, 94, 110, 111.
// Indices du BML commun (ext193_bml, ordre GC du descripteur 804DF150) : M0 rayon, M3 jambes, M6 corps (M2 et N0 : mines,
// olga1_fx.cpp) ; motions N13..N23, N29, N30, N37, N38, N40..N48, N51..N53, N56 (table des motions ci-dessous).
// @flags -O4
// @se193a 0x4003A811 0x39403 0x40039C19 0x40032614 0x40039C13 0x4003B012 0x40038F0F 0x4003B50C 0x4003AD0D 0x4003A608 0x38702 0x40039C21 0x4003BF07 0x40039706 0x68A24 0x4003B515 0x39E01 0x40038A0E 0x4003B210 0x40039209 0x4003B00A 0x4003B51B 0x4003A10B 0x4003C418 0x4003C417 0x4003B51A 0x4003B516 0x4003BA1E 0x4003B51D 0x4003B21C
#include "include/olga1.h"

extern "C" {

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
struct CsnCtrl193a { char _pad_0000[0x20]; void *entries[0x200]; };
struct CsnRec193a { char head[0x24]; float scale[3]; long params[3]; };   // placement + 4, comme le jeu le passe aux fabriques
extern THeap *obj_heap;                                   // 8C4EA2E0
// @sym 8C4EA2E0 obj_heap
extern void *tl_04;                                       // 8C45C994
// @sym 8C45C994 tl_04
extern unsigned long local_slot;                          // 8C428D48
// @sym 8C428D48 local_slot
extern CsnCtrl193a *map_csn_ctrl;                         // 8C4ED0E0
// @sym 8C4ED0E0 map_csn_ctrl
extern void *TObjEneDD_ST_vtable[];                       // 8C26DB1C (2 + 110 mots)
// @sym 8C26DB1C TObjEneDD_ST_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);                    // 8C122AC8
// @sym 8C122AC8 THeap_heap_alloc
void THeap_heap_free(THeap *h, void *p);                              // 8C122B3C
// @sym 8C122B3C THeap_heap_free
void *syMalloc_wrap(unsigned long n);                                 // 8C011ECC
// @sym 8C011ECC syMalloc_wrap
void syFree_wrap(void *p);                                            // 8C011EC0
// @sym 8C011EC0 syFree_wrap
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
void TObjEnemy_setup_collision_spheres(void *e, OlSphere *s, long n); // 8C05B2BC
// @sym 8C05B2BC TObjEnemy_setup_collision_spheres
void TObjEnemy_init_battle_params(void *e, void *s, void *a, void *r);// 8C05BCAC
// @sym 8C05BCAC TObjEnemy_init_battle_params
void entity_set_attribute_dark(void *e);                                // 8C05B9FC
// @sym 8C05B9FC entity_set_attribute_dark
void int_list_clear(void *l);                                         // 8C073534
// @sym 8C073534 int_list_clear
void entity_free_collision_spheres(void *e);                          // 8C052480
// @sym 8C052480 entity_free_collision_spheres
void entity_spheres_place_from_offsets(void *e, Vec3f *p);            // 8C05B33C
// @sym 8C05B33C entity_spheres_place_from_offsets
void entity_collide_with_players_and_enemies(void *e);                // 8C0524DC
// @sym 8C0524DC entity_collide_with_players_and_enemies
void LockOn_offer_object_as_target_wrap(void *e);                     // 8C05A464
// @sym 8C05A464 LockOn_offer_object_as_target_wrap
long radar_add_marker_scaled(Vec3f *p, long color, short kind, short flags, float scale);// 8C103200
// @sym 8C103200 radar_add_marker_scaled
long boss_any_player_in_photon_chain(void);                           // 8C05BE80
// @sym 8C05BE80 boss_any_player_in_photon_chain
OlEnemy *get_player_by_id(long id);                                   // 8C021EF8
// @sym 8C021EF8 get_player_by_id
long is_edit_mode(void);                                              // 8C03D67C
// @sym 8C03D67C is_edit_mode
void *TObjMapCsn_create(void *rec);                                   // 8C1A1968
// @sym 8C1A1968 TObjMapCsn_create
void camera_set_player_relative_view(Vec3f *at, Vec3f *eye);          // 8C0A7034
// @sym 8C0A7034 camera_set_player_relative_view
long snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);         // 8C05FF54
// @sym 8C05FF54 snd_play_se_at_pos
long snd_play_se_for_owner(long id, void *owner, Vec3f *pos, long a, long b);// 8C0600D8
// @sym 8C0600D8 snd_play_se_for_owner
void TParticleCtrl_set_position(void *c, Vec3f *p);                   // 8C0A796C
// @sym 8C0A796C TParticleCtrl_set_position
void TParticleCtrl_set_rotation(void *c, const long *ang);            // 8C0A79B0
// @sym 8C0A79B0 TParticleCtrl_set_rotation
long rand(void);                                                      // 8C12BD28
// @sym 8C12BD28 rand
long angle_diff_s16(long a, long b);                                  // 8C0C5648
// @sym 8C0C5648 angle_diff_s16
long angle_approach(long a, long target, long step);                  // 8C0C52F4
// @sym 8C0C52F4 angle_approach
float atan2f(float y, float x);                                       // 8C130718
// @sym 8C130718 atan2f
float njSin(long a);                                                  // 8C38BA4C
// @sym 8C38BA4C njSin
float njCos(long a);                                                  // 8C399094
// @sym 8C399094 njCos
float njSqrt(float x);                                                // 8C38C600
// @sym 8C38C600 njSqrt
void set_object_node_callback(void (*cb)(void));                      // 8C0C4AB8
// @sym 8C0C4AB8 set_object_node_callback
void enemy_camera_calc_point(const Vec3f *p, Vec3f *out);             // 8C05BCA0
// @sym 8C05BCA0 enemy_camera_calc_point
void enemy_draw_select_render_state(void);                            // 8C108AC4
// @sym 8C108AC4 enemy_draw_select_render_state
void entity_draw_simple_motion(void *e);                              // 8C01CC90
// @sym 8C01CC90 entity_draw_simple_motion
void njCnkSimpleDrawObject(NjObject *o);                              // 8C3B7656
// @sym 8C3B7656 njCnkSimpleDrawObject
void njSetTexture(void *texlist);                                     // 8C38F718
// @sym 8C38F718 njSetTexture
void njPushMatrixEx(void);                                            // 8C397DA8
// @sym 8C397DA8 njPushMatrixEx
void njPopMatrixEx(void);                                             // 8C397C50
// @sym 8C397C50 njPopMatrixEx
void njTranslateEx(Vec3f *v);                                         // 8C38F980
// @sym 8C38F980 njTranslateEx
void njRotateX(void *m, long a);                                      // 8C38AC68
// @sym 8C38AC68 njRotateX
void njRotateY(void *m, long a);                                      // 8C38AED0
// @sym 8C38AED0 njRotateY
void njRotateZ(void *m, long a);                                      // 8C38AF6C
// @sym 8C38AF6C njRotateZ
void njScale(void *m, float x, float y, float z);                     // 8C38B224
// @sym 8C38B224 njScale

// ---- données propres ---------------------------------------------------------------------------
static const char ol_class_name[] = "TBoss6Type1";
static const char ol_child_name[] = "TBoss6Type1Children";
Olga1 *ol_boss;
void *ol_vt[2 + 112];
static Bp193a ol_bp;

#define TO_ANGLE 10430.38f
#define PH_FINISHED 0x28
enum { M_RAY = 0, M_LEGS = 3, M_BODY = 6 };

// GC 804DFC68 : motion d'entrée (-1 : inchangée) et sphères actives de chaque phase
static const signed char ph_motion[PH_FINISHED + 1] = {
    2, 2, 2, 0xB, 0xB, 0xD, 0xD, 0xD, 0xD, 0xD, 0xD, 0xC, 0xC, 0xC, 0xC, 0xC, 0xC, 0xC, 0xC, 0xC, 0xC, 0xE, 0xF, 0x14,
    0, 0, 3, 0, 0, 5, 8, 8, 9, 2, 2, 2, 2, 2, 2, -1, -1 };
static const unsigned char ph_spheres[PH_FINISHED + 1] = {
    1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0,
    0, 0 };
// GC 804E056C : mode (0 boucle, 2 une fois puis la suivante), suivante, motion des jambes, motion du corps
struct OlMotDef { unsigned char mode, next, legs, body; };
static const OlMotDef ol_motions[21] = {
    { 0, 0, 44, 45 }, { 0, 1, 42, 45 }, { 0, 2, 44, 56 }, { 2, 0, 40, 41 }, { 2, 2, 44, 53 }, { 2, 0, 37, 38 },
    { 2, 2, 37, 38 }, { 2, 8, 29, 30 }, { 0, 8, 13, 14 }, { 2, 1, 47, 48 }, { 2, 2, 44, 22 }, { 2, 2, 44, 23 },
    { 2, 2, 44, 43 }, { 2, 2, 44, 46 }, { 2, 2, 51, 52 }, { 2, 16, 44, 17 }, { 0, 16, 44, 18 }, { 2, 18, 44, 19 },
    { 0, 18, 44, 20 }, { 2, 2, 44, 21 }, { 2, 2, 44, 15 } };
#define N_SWING 46                  // le corps frappe (GC 804E0648)
#define N_LASER 51                  // les jambes tirent (GC 804E0654)

// GC 804E0430 : sept sphères ; GC 80470C60 : leurs points (corps 1, 1, jambes 0..4)
#define SPHERE(r) { { 0.0f, 0.0f, 0.0f }, r, 0.0f, 0, 0x10002, { 0.0f, 0.0f, 0.0f }, 0.0f }
static OlSphere ol_spheres[7] = { SPHERE(35.0f), SPHERE(50.0f), SPHERE(10.0f), SPHERE(10.0f), SPHERE(10.0f),
                                  SPHERE(10.0f), SPHERE(10.0f) };
// GC 80470A80 et 80470B40 : nœuds lus pendant le dessin (rang du nœud, décalage)
struct OlNode { unsigned char node; signed char x, y, z; };
static const OlNode body_nodes[OL_BODY + 1] = { { 6, 0, 0, 0 }, { 9, 20, 20, 0 }, { 16, 0, 0, 0 }, { 35, 0, 0, 0 },
    { 36, 0, 0, 0 }, { 39, 0, 0, 0 }, { 40, 0, 0, 0 }, { 42, 0, 0, 0 }, { 55, 0, 0, 0 }, { 56, 0, 0, 0 }, { 56, 0, 1, 0 },
    { 0xFF, 0, 0, 0 } };
static const OlNode leg_nodes[OL_LEGS + 1] = { { 15, 25, 0, 0 }, { 28, 25, 0, 0 }, { 41, 25, 0, 0 }, { 54, 25, 0, 0 },
    { 60, 25, 0, 0 }, { 77, 0, 0, 0 }, { 83, 0, 0, 0 }, { 0xFF, 0, 0, 0 } };
enum { B_CORE = 0, B_TOP = 1, B_RAY_A = 4, B_MOUTH = 7, B_BLADE = 8, B_BLADE_MID = 9, B_BLADE_TIP = 10 };
enum { L_LASER = 5, L_LASER_TIP = 6 };

// GC 80470A60 : émetteurs { genre, point du corps ou -1 : position }
static const short emit_kind[OL_EMIT] = { 0x210, 0x211, 0x215, 0x21E };
static const signed char emit_node[OL_EMIT] = { -1, -1, B_MOUTH, -1 };
static const long emit_rot[3] = { 0x8000, 0, 0 };
// GC 80470BC0, 80470BD8 : textures qui défilent (modèle, nœud, texture)
static const UvDesc193 uv_parts[3] = { { M_LEGS, 1, 0 }, { M_BODY, 1, 0 }, { M_RAY, 0, 0 } };
// GC 80470CC8, 80470CE4 : couleurs des traînées (RGBA)
static const unsigned long sword_colors[7] = { 0xFFFF4000, 0xFFFFFF60, 0xFFFFFF60, 0xFFFF4000, 0xFFFFFF60, 0xFFFFFF60,
                                               0xFFFF4000 };
static const unsigned long laser_colors[2] = { 0xFFFF4000, 0xFFFFFFC0 };
static const unsigned char kakusan_nodes[5] = { 4, 3, 7, 5, 6 };          // GC 80470CA8
static const float shot_radius[4] = { 15.0f, 20.0f, 25.0f, 50.0f };       // GC 80470C98
static const signed char choice_low[5] = { 4, 0x16, 5, 8, 2 };            // GC 80470BF0
static const signed char heights_top[2] = { 0x12, -2 };                   // GC 805DA50C
static const signed char heights_low[2] = { 0x12, 10 };
extern unsigned long difficulty;                          // 8C480EC0
// @sym 8C480EC0 difficulty

static long cb_node, cb_next;                       // capture des nœuds pendant le dessin
static Vec3f *cb_out;
static const OlNode *cb_list;

static void *ol_dtor(Olga1 *b, short del);
static void ol_run_task(Olga1 *b);
static void ol_render(Olga1 *b);
static void ol_set_phase(Olga1 *b, long p);
static void nothing(void *b) {}
static const char *ol_get_name(Olga1 *b) { return "Olga Flow"; }

// ---- appui -------------------------------------------------------------------------------------
static BinModel *bml(void) { return ext193_bml(); }
static NjMotion *mot(long n) { return bml()->motion[n].motion; }
static float frames(NjMotion *m) { return (float)(long)m->nb_frame; }
static float r01(void) { return (float)(rand() & 0x7FFF) / 32768.0f; }
static void se(long k, Vec3f *p) { snd_play_se_at_pos(EXT193A_SE + k, p, 0, 0); }
static void hold(void *o, long k, Vec3f *p) { snd_play_se_for_owner(EXT193A_SE + k, o, p, 0, 0); }
static void slot(void *o, long n) { ((Fn193a)VT193A(o, n))(o); }
static void set3(Vec3f *v, float x, float y, float z) { v->x = x; v->y = y; v->z = z; }
static float flat_len(const Vec3f *v) { return njSqrt(v->x * v->x + v->z * v->z); }
static float len3(const Vec3f *v) { return njSqrt(v->x * v->x + v->y * v->y + v->z * v->z); }
static void sub(Vec3f *o, const Vec3f *a, const Vec3f *b) { o->x = a->x - b->x; o->y = a->y - b->y; o->z = a->z - b->z; }
static long to_angle(float x, float z) { return (long)(atan2f(x, z) * TO_ANGLE); }
static long damage(Olga1 *b) { return b->marked_hp - b->e.current_hp; }       // GC 802B7600
static void mark(Olga1 *b) { b->marked_hp = b->e.current_hp; }                 // GC 802B7610
static long seen(Olga1 *b, long p, long n) {                                    // GC 802B4A30
    long k = 0;
    if (n > OL_HIST)
        n = OL_HIST;
    for (long i = 0; i < n; i++)
        k += b->hist[i] == p;
    return k;
}
static long pick(long a, long b) {                                              // GC 802B4B0C
    return a < b ? (long)(((float)(b - a) + 0.99f) * r01() + (float)a) : a;
}
static long alternate(Olga1 *b, long a, long c) {                              // GC 802B4BC8
    for (long i = 0; i < OL_HIST; i++) {
        if (b->hist[i] == a)
            return c;
        if (b->hist[i] == c)
            return a;
    }
    return r01() < 0.5f ? a : c;
}
static OlEnemy *player(long i) {
    OlEnemy *p = get_player_by_id(i);
    return p && ext193_player_targetable(p) ? p : 0;
}
static OlEnemy *local_player(void) { return get_player_by_id(local_slot); }

// ---- émetteurs ---------------------------------------------------------------------------------
static void emit_on(Olga1 *b, long i) {                                         // GC 802B433C
    if (b->emit[i] == 0)
        b->emit[i] = ol_particle(&b->e.pos, 0, emit_kind[i], 0);
}
static void emit_off(Olga1 *b, long i) { ol_drop(&b->emit[i]); }               // GC 802B42F8
static void emitters(Olga1 *b, long on0, long on1) {
    if (on0)
        emit_on(b, 0);
    else
        emit_off(b, 0);
    if (on1)
        emit_on(b, 1);
    else
        emit_off(b, 1);
}
static void emit_place(Olga1 *b) {                                              // GC 802B43BC
    for (long i = 0; i < OL_EMIT; i++)
        if (b->emit[i]) {
            TParticleCtrl_set_position(b->emit[i], emit_node[i] < 0 ? &b->e.pos : &b->body[emit_node[i]]);
            if (i < 2)
                TParticleCtrl_set_rotation(b->emit[i], emit_rot);
        }
}

// ---- motions -----------------------------------------------------------------------------------
static void motion(Olga1 *b, long m) {                                          // GC 802B7A4C
    if (m < 0 || m == b->motion_set)
        return;
    b->motion_set = m;
    b->motion_mode = ol_motions[m].mode;
    for (long c = 0; c < 2; c++) {
        OlChan *ch = &b->chan[c];
        ch->fade = ch->fade_speed;
        ch->prev = ch->motion;
        ch->prev_frame = ch->frame;
        ch->motion = mot(c ? ol_motions[m].body : ol_motions[m].legs);
        ch->frame = 0.0f;
    }
}
static void fade_step(OlChan *ch) {
    if (ch->fade != 0.0f) {
        ch->fade += ch->fade_speed;
        if (ch->fade >= 1.0f)
            ch->fade = 0.0f;
    }
}
static void animate(Olga1 *b) {                                                 // GC 802B7B18
    OlChan *legs = &b->chan[0], *body = &b->chan[1];
    float n = frames(legs->motion);
    legs->frame += legs->speed;
    if (legs->frame >= n)
        legs->frame -= n;
    fade_step(legs);
    n = frames(body->motion);
    body->frame += body->speed;
    if (b->motion_mode == 0) {
        if (body->frame >= n)
            body->frame -= n;
    } else if (b->motion_mode == 2 && body->frame >= n - 1.0f) {
        body->frame = n - 1.0f;
        motion(b, ol_motions[b->motion_set].next);
    }
    fade_step(body);
}
static long window(OlChan *ch, long n, float from, float to) {
    return ch->motion == mot(n) && from <= ch->frame && ch->frame <= to;
}
static long window_start(OlChan *ch, float from) { return ch->frame < ch->speed + from; }

// ---- déplacements ------------------------------------------------------------------------------
static void move(Olga1 *b, long left, long dur) {                               // GC 802B4640
    Vec3f v;
    if (dur <= 0)
        return;
    if (left < 1) {
        b->e.pos = b->target;
        return;
    }
    float r0 = flat_len(&b->e.pos), r1 = flat_len(&b->target);
    long a0 = to_angle(b->e.pos.x, b->e.pos.z), a1 = to_angle(b->target.x, b->target.z);
    float t = (float)left / (float)dur, k;
    if (dur < 11 || t <= 0.1f)
        k = 1.0f / (float)left;
    else
        k = njSin((long)(t * 32768.0f)) * 2.0f / (float)left;
    float r = k * (r1 - r0) + r0;
    long a = (long)(k * (float)angle_diff_s16(a0, a1) + (float)a0);
    b->e.pos.x = r * njSin(a);
    b->e.pos.z = r * njCos(a);
    b->e.pos.y += k * (b->target.y - b->e.pos.y);
    (void)v;
}
static void plunge(Olga1 *b, long left, long dur) {                             // GC 802B4894
    if (dur >= 1 && left > dur / 2)
        b->e.pos.y += (b->target.y - 300.0f - b->e.pos.y) * 0.25f;
}
static void spiral(Olga1 *b, long left, long dur) {                             // GC 802B44F0
    if (dur <= 0 || left <= 0)
        return;
    float r = flat_len(&b->e.pos);
    long a = to_angle(b->e.pos.x, b->e.pos.z);
    long d = (long)(njSin((long)((float)left / (float)dur * 32768.0f)) * 40960.0f / (float)left);
    if (b->rnd & 1)
        d = -d;
    a += d;
    b->e.pos.x = r * njSin(a);
    b->e.pos.z = r * njCos(a);
}
static void arrive(Olga1 *b, long left, long dur) {                             // GC 802B48D4
    static const Vec3f from = { 0.0f, 300.0f, 280.0f }, to = { 0.0f, 100.0f, 280.0f };
    float t = 1.0f - (float)left / (float)dur;
    if (t < 0.0f)
        t = 0.0f;
    else if (t > 1.0f)
        t = 1.0f;
    long a = (long)(t * 24576.0f);
    float k = njSin(a) / njSin(0x6000);
    if (a > 0x4000)
        k = (1.0f - k) * ext193_ease((t - 0.6666667f) / 0.3333333f) + k;
    b->e.pos.x = from.x + (to.x - from.x) * k;
    b->e.pos.y = from.y + (to.y - from.y) * k;
    b->e.pos.z = from.z + (to.z - from.z) * k;
}

// ---- cibles ------------------------------------------------------------------------------------
static void aim_ring(Olga1 *b) {                                                // GC 802B4C84
    float d = flat_len(&b->e.pos);
    if (d > 1e-5f)
        set3(&b->target, b->e.pos.x * (180.0f / d), 100.0f, b->e.pos.z * (180.0f / d));
    else
        b->target = b->e.pos;
}
static void aim_side(Olga1 *b) {                                                // GC 802B4D2C
    unsigned long u = (unsigned long)((long)(signed char)b->rnd * b->phase) * 0x12D687UL;
    long a = (long)(u & 3) * 0x1800 + 0x2000;
    if (u >> 2 & 1)
        a = -a;
    float r = u >> 3 & 1 ? 280.0f : 180.0f;
    a += b->e.angle_y;
    set3(&b->target, r * njSin(a), 100.0f, r * njCos(a));
}
static void aim_grid(Olga1 *b) {                                                // GC 802B4DDC
    unsigned long s = (unsigned long)b->phase >> 1 & 3;
    long x = (long)(signed char)b->rnd >> s & 0xF, z = (long)(signed char)b->rnd >> (s + 2 & 3) & 0xF;
    if (b->phase & 1) {
        x = ~x & 0xF;
        z = ~z & 0xF;
    }
    set3(&b->target, (float)x * 7.9787235f - 63.82979f, b->e.pos.y, (float)z * 7.9787235f - 63.82979f);
}
static void aim_at(Olga1 *b, float x, float y, float z) { set3(&b->target, x, y, z); }

// ---- choix (GC : maître seulement, puis envoi 6xA4 ; ici sur place) ------------------------------
#define NET_AGAIN 79                                                            // place du dernier bit du paquet
// octets du paquet : angle (<< 8), distance et hauteur (x 10)
static void aim_packet(Olga1 *b, long angle, long dist, long y) {
    float d = (float)(dist * 10);
    angle = angle << 8;
    set3(&b->target, d * njSin(angle), (float)(y * 10), d * njCos(angle));
}
static struct { long p, has; signed char pk[3]; } said;                         // dernière action envoyée
static long heard;                                                              // une action a été reçue
static void transmit(Olga1 *b, long p, const signed char *pk, long again) {     // docs/dc/566 : l'autre console joue la même action
    NetBits c;
    net_clear(&c);
    net_put(&c, p, 6);
    net_put(&c, b->rnd, 7);
    net_put(&c, pk != 0, 1);
    if (pk) {
        net_put(&c, pk[0], 8);
        net_put(&c, pk[1], 8);
        net_put(&c, pk[2], 8);
    } else
        net_put(&c, ext193_child_at(b->plot, 0), 24);       // mines (0x25) : premier identifiant
    if (!again) {                                           // les deux consoles partent du même angle et de la même place
        b->e.angle_y &= 0xFF00;
        set3(&b->e.pos, net_round(b->e.pos.x), net_round(b->e.pos.y), net_round(b->e.pos.z));
    }
    net_put(&c, b->e.angle_y >> 8 & 0xFF, 8);
    net_put(&c, b->mode, 1);
    net_put(&c, b->flipped, 1);
    net_put(&c, b->weak, 1);
    net_put(&c, net_clamp(b->e.pos.x, 511), 10);
    net_put(&c, net_clamp(b->e.pos.y, 511), 10);
    net_put(&c, net_clamp(b->e.pos.z, 511), 10);
    net_put(&c, again, 1);
    ext193_net_send(NET_FORM1, again ? 0 : b, &c);
}
void ext193a_repeat(void *form) {                           // sauf les mines : leurs identifiants sont déjà pris
    if (said.p >= 0 && said.p != 0x25)
        transmit((Olga1 *)form, said.p, said.has ? said.pk : 0, 1);
}
void ext193a_net(void *form, NetBits *c) {
    Olga1 *b = (Olga1 *)form;
    long p = net_get(c, 6), rnd = net_get(c, 7), has = net_get(c, 1), k[3];
    if (b->phase == PH_FINISHED || p > PH_FINISHED)
        return;
    NetBits e = *c;
    e.at = NET_AGAIN;
    if (net_get(&e, 1) && heard)
        return;
    heard = 1;
    said.p = -1;                                            // s'il prend la suite, il redira sa propre action
    if (has) {
        k[0] = net_signed(c, 8);
        k[1] = net_signed(c, 8);
        k[2] = net_signed(c, 8);
        aim_packet(b, k[0], k[1], k[2]);
    } else
        ext193_child_at(b->plot, net_get(c, 24));
    b->rnd = rnd;
    b->e.angle_y = net_get(c, 8) << 8;
    b->mode = net_get(c, 1);
    b->flipped = net_get(c, 1);
    b->weak = net_get(c, 1);
    b->e.pos.x = (float)net_signed(c, 10);
    b->e.pos.y = (float)net_signed(c, 10);
    b->e.pos.z = (float)net_signed(c, 10);
    ol_set_phase(b, p);
}
void ext193a_joined(void *form) { mark((Olga1 *)form); }
static void send(Olga1 *b, long p, const signed char *pk) {                     // GC 802B890C, 802B8998, 802B8190
    if (pk)
        aim_packet(b, pk[0], pk[1], pk[2]);
    b->rnd = (long)(r01() * 127.0f);
    if (ext193_online()) {
        transmit(b, p, pk, 0);
        said.p = p;
        said.has = pk != 0;
        for (long i = 0; pk && i < 3; i++)
            said.pk[i] = pk[i];
    }
    if (p >= 0 && p <= PH_FINISHED)
        ol_set_phase(b, p);
}
static long near_center(Olga1 *b) { return flat_len(&b->e.pos) < 230.0f; }    // GC 802B57A0
static long low(Olga1 *b) { return b->e.pos.y < 40.0f; }                        // GC 802B5770
static long high(Olga1 *b) { return b->e.pos.y > 140.0f; }                      // GC 802B5788
static void around(Olga1 *b, signed char *pk) {                                // GC 802B8830
    pk[0] = (signed char)(long)((r01() - 0.5f) * 160.0f + (float)(signed char)(b->e.angle_y >> 8));
    pk[1] = r01() < 0.5f ? 0x1C : 0x12;
    pk[2] = 10;
}
static void around_low(Olga1 *b, signed char *pk) {                            // GC 802B8674
    around(b, pk);
    signed char k = (signed char)(long)(r01() * 80.0f + 32.0f);
    if (r01() < 0.5f)
        k = -k;
    pk[0] = (signed char)((signed char)(b->e.angle_y >> 8) + k);
    if (pk[1] != 0x12 || near_center(b)) {
        pk[1] = 0x1C;
        if (high(b)) {
            float r = r01();
            pk[2] = r < 0.1f ? -2 : r < 0.3f ? 10 : 0x12;
        } else {
            const signed char *t = low(b) ? heights_low : heights_top;
            pk[2] = r01() < 0.5f ? t[1] : t[0];
        }
    }
}
static void attack(Olga1 *b) {                                                  // GC 802B8348
    signed char pk[3];
    long p;
    if (b->mode == 0) {
        if (near_center(b))
            send(b, pick(5, 6), 0);
        else if (alternate(b, 3, 5) == 3)
            send(b, 3, 0);
        else
            send(b, pick(5, 6), 0);
        return;
    }
    if (b->mode != 1)
        return;
    around_low(b, pk);
    if (low(b)) {
        long n = seen(b, 0x15, 8);
        p = 0x15;
        if (n != 0 && 0.4f / (float)n <= r01())
            p = 2;
        else
            pk[2] = -2;
        send(b, p, pk);
        return;
    }
    if (high(b)) {
        send(b, 4, pk);
        return;
    }
    p = choice_low[(long)((5.0f - 0.01f) * r01())];
    if (p == 8) {
        pk[2] = 10;
        p = pick(8, 10);
    } else if (p == 5) {
        pk[2] = 10;
        p = pick(6, 7);
    } else if (p == 4) {
        if (pk[2] == -2)
            p = 2;
        else
            pk[1] = 0x1C;
    } else if (p == 0x16)
        pk[2] = 10;
    send(b, p, pk);
}
static void relocate(Olga1 *b) {                                                // GC 802B8614
    signed char pk[3];
    if (b->mode == 0)
        around(b, pk);
    else
        around_low(b, pk);
    b->flipped = 1;
    send(b, 2, pk);
}
static void charge(Olga1 *b) {                                                  // GC 802B8204
    signed char pk[3];
    float p = 0.5f;
    pk[0] = (signed char)(long)((r01() - 0.5f) * 128.0f + (float)(signed char)(b->e.angle_y >> 8));
    pk[1] = 0x1C;
    if (b->n_top_d + b->n_btm_d > 0)
        p = (float)b->n_top_d / (float)(b->n_top_d + b->n_btm_d);
    pk[2] = r01() < p ? -5 : 0x14;
    b->flipped = 1;
    send(b, 0x18, pk);
}
static void go_back(Olga1 *b) {                                                 // GC 802B85B0
    signed char pk[3];
    around(b, pk);
    pk[1] = 0x1C;
    b->flipped = 1;
    send(b, b->e.pos.y < -20.0f ? 0x26 : 0x21, pk);
}

// ---- coups -------------------------------------------------------------------------------------
static void kakusan(Olga1 *b) {                                                 // GC 802B60D8
    long id = b->rnd & 3;
    float off = -92.5f, y = (float)id * 5.0f;
    for (long i = 0; i < 5; i++, off += 46.25f, id = id + 1 & 3) {
        Vec3f at = b->body[kakusan_nodes[i]], v;
        set3(&v, off * njCos(-b->e.angle_y), y, off * njSin(-b->e.angle_y));
        sub(&v, &v, &at);
        float d = len3(&v);
        if (d <= 1e-5f) {
            d = 1.0f;
            v.x = 1.0f;
        }
        v.x *= 7.5f / d;
        v.y *= 7.5f / d;
        v.z *= 7.5f / d;
        ol_kakusan_create(b, &at, &v, ext193_normal() ? 0xFFFF : (unsigned short)id);
    }
    se(SE_KAKUSAN, &b->body[B_MOUTH]);
}
static void blade_zanzo(Olga1 *b) {                                             // GC 802B587C
    Vec3f p[7], d;
    Vec3f *a = &b->body[B_BLADE];
    sub(&d, &b->body[B_BLADE_TIP], &b->body[B_BLADE_MID]);
    float n = len3(&d);
    if (n <= 1e-5f)
        n = 1.0f;
    d.x *= 15.0f / n;
    d.y *= 15.0f / n;
    d.z *= 15.0f / n;
    p[0] = p[4] = p[6] = *a;
    sub(&p[1], a, &d);
    sub(&p[2], &p[1], &d);
    p[3] = b->body[B_BLADE_MID];
    p[5].x = a->x + d.x;
    p[5].y = a->y + d.y;
    p[5].z = a->z + d.z;
    ext193_zanzo_set(b->zanzo[0], p, sword_colors);
}
static float line_dist(const Vec3f *p, const Vec3f *o, const Vec3f *d, Vec3f *q) {   // GC 803E03B0
    float dd = d->x * d->x + d->y * d->y + d->z * d->z, t = 0.0f;
    if (dd > 1e-10f)
        t = ((p->x - o->x) * d->x + (p->y - o->y) * d->y + (p->z - o->z) * d->z) / dd;
    q->x = o->x + d->x * t;
    q->y = o->y + d->y * t;
    q->z = o->z + d->z * t;
    Vec3f v;
    sub(&v, p, q);
    return len3(&v);
}
static void swing(Olga1 *b) {                                                   // GC 802B6CC4
    OlChan *ch = &b->chan[1];
    if (!window(ch, N_SWING, 12.5f, 22.0f))
        return;
    if (window_start(ch, 12.5f))
        se(SE_SWING, &b->body[B_BLADE_MID]);
    b->body[B_BLADE].y = b->body[B_BLADE_MID].y = b->body[B_BLADE_TIP].y = 10.0f;    // GC 802B59B0 : au sol
    blade_zanzo(b);
    Vec3f s, d, q, p, u, w;
    set3(&s, b->body[B_BLADE].x, 0.0f, b->body[B_BLADE].z);
    set3(&d, b->body[B_BLADE_MID].x - s.x, 0.0f, b->body[B_BLADE_MID].z - s.z);
    for (long i = 0; i < 4; i++) {
        OlEnemy *pl = player(i);
        if (pl == 0)
            continue;
        set3(&p, pl->pos.x, 0.0f, pl->pos.z);
        if (line_dist(&p, &s, &d, &q) > 15.0f)
            continue;
        sub(&u, &s, &q);
        set3(&w, s.x + d.x - q.x, 0.0f, s.z + d.z - q.z);
        if (u.x * w.x + u.z * w.z <= 0.0f)
            ol_hurt(b, pl, 0, ext193_jitter(0.1f, b->mv[MV_STRIKE]), b->hit_list);
    }
    if ((b->frame & 1) == 0) {
        Vec3f at, step;
        set3(&at, b->body[B_BLADE_MID].x, 0.0f, b->body[B_BLADE_MID].z);
        sub(&step, &b->strike_at, &at);
        float n = len3(&step);
        if (n >= 50.0f) {
            long k = (long)(n / 50.0f + 1.0f);
            if (k > 4)
                k = 4;
            Vec3f q2 = at;
            float f = 1.0f / (float)k;
            step.x *= f;
            step.y *= f;
            step.z *= f;
            for (long i = 0; i < k; i++) {
                ol_once(&q2, 0x212);
                ol_once(&q2, 0x213);
                q2.x += step.x;
                q2.y += step.y;
                q2.z += step.z;
            }
            b->strike_at = at;
        }
        se(SE_STRIKE, &at);
        ext193_vibrate(100.0f, &at, 0xC0, 0xF);
    }
}
static float side(const Vec3f *from, const Vec3f *to, const Vec3f *p) {        // signe du produit vectoriel (y)
    float ex = to->x - from->x, ez = to->z - from->z, px = p->x - from->x, pz = p->z - from->z;
    return ez * px - ex * pz;
}
static long inside(const Vec3f *v, long n, const Vec3f *p) {                   // polygone fermé, côtés de même signe
    float last = 0.0f;
    for (long i = 0; i < n; i++) {
        float s = side(&v[i], &v[i + 1], p);
        if (i > 0 && ((last < 0.0f && s >= 0.0f) || (last > 0.0f && s <= 0.0f)))
            return 0;
        last = s;
    }
    return 1;
}
static void laser(Olga1 *b) {                                                   // GC 802B68F0
    OlChan *ch = &b->chan[0];
    if (window(ch, N_LASER, 10.5f, 15.0f)) {
        Vec3f v[4], z[2];
        if (window_start(ch, 10.5f))
            se(SE_LASER, &b->legs[L_LASER]);
        z[0] = b->legs[L_LASER];
        z[1] = b->legs[L_LASER_TIP];
        z[1].y = 10.0f;
        ext193_zanzo_set(b->zanzo[1], z, laser_colors);
        v[0] = v[3] = b->e.pos;
        v[1] = b->laser_prev;
        v[2] = b->legs[L_LASER_TIP];
        for (long i = 0; i < 4; i++) {
            OlEnemy *pl = player(i);
            if (pl && inside(v, 3, &pl->pos))
                ol_hurt(b, pl, 0, ext193_jitter(0.1f, b->mv[MV_LASER]), b->hit_list);
        }
    }
    b->laser_prev = b->legs[L_LASER_TIP];
}
static void ray(Olga1 *b) {                                                     // GC 802B63C4
    Vec3f *a = &b->body[B_RAY_A], *c = &b->body[B_RAY_A + 2], m, p0, p1, back, v[5];
    if (b->ray == 0.0f)
        return;
    sub(&m, a, c);
    if (len3(&m) < 10.0f)
        return;
    set3(&m, (a->x + c->x) * 0.5f, (a->y + c->y) * 0.5f, (a->z + c->z) * 0.5f);
    set3(&p0, b->ray * (a->x - m.x) + m.x, b->ray * (a->y - m.y) + m.y, b->ray * (a->z - m.z) + m.z);
    set3(&p1, b->ray * (c->x - m.x) + m.x, b->ray * (c->y - m.y) + m.y, b->ray * (c->z - m.z) + m.z);
    set3(&back, njSin(b->e.angle_y) * -500.0f, 0.0f, njCos(b->e.angle_y) * -500.0f);
    v[0] = v[4] = p0;
    v[1] = p1;
    set3(&v[2], p1.x + back.x, p1.y, p1.z + back.z);
    set3(&v[3], p0.x + back.x, p0.y, p0.z + back.z);
    for (long i = 0; i < 4; i++) {
        OlEnemy *pl = player(i);
        if (pl == 0 || !inside(v, 4, &pl->pos))
            continue;
        ol_hurt(b, pl, 0, ext193_jitter(0.1f, b->mv[MV_RAY]), 0);                 // rayon : chaque image (le joueur a son temps d'invulnérabilité)
        Vec3f mid, axis, q, w, pp;
        set3(&mid, (p0.x + p1.x) * 0.5f, 0.0f, (p0.z + p1.z) * 0.5f);
        set3(&axis, -njSin(b->e.angle_y), 0.0f, -njCos(b->e.angle_y));
        set3(&pp, pl->pos.x, 0.0f, pl->pos.z);
        set3(&w, p0.x - p1.x, 0.0f, p0.z - p1.z);
        float f = flat_len(&w) * 0.5f - line_dist(&pp, &mid, &axis, &q);
        float n = flat_len(&w);
        if (f <= 0.0f || n <= 1e-5f)
            continue;
        w.x *= f / n;
        w.z *= f / n;
        Vec3f d0, d1;
        set3(&d0, p0.x - pl->pos.x, 0.0f, p0.z - pl->pos.z);
        set3(&d1, p1.x - pl->pos.x, 0.0f, p1.z - pl->pos.z);
        if (flat_len(&d1) < flat_len(&d0)) {
            w.x = -w.x;
            w.z = -w.z;
        }
        set3(&q, pl->pos.x + w.x, pl->pos.y, pl->pos.z + w.z);
        ext193_place_player(pl, &q);                // GC : bord du sol cherché ; DC : arène supposée assez grande
    }
}
static void shot(Olga1 *b) {                                                    // GC 802B6B40
    Vec3f *a = &b->body[B_BLADE], *c = &b->body[B_BLADE_MID];
    blade_zanzo(b);
    long cross = (c->y < a->y && c->y < 0.0f) || (a->y < c->y && c->y > 0.0f);
    if (!cross || a->y > 150.0f || a->y < -150.0f || c->y > 150.0f || c->y < -150.0f)
        return;
    Vec3f d, p;
    sub(&d, c, a);
    float t = d.y > 1e-5f ? -a->y / d.y : 1.0f;
    set3(&p, t * d.x + a->x, 0.0f, t * d.z + a->z);
    long show = (b->frame & 3) == 0;
    ol_shot_create(b, &p, shot_radius[difficulty > 3 ? 0 : difficulty], show);
    if (show) {
        se(SE_SHOT, &p);
        ext193_vibrate(100.0f, &p, 0xC0, 0xF);
    }
}
static void takeoff(Olga1 *b) {                                                 // GC 802B62C8
    for (long i = 0; i < 4; i++) {
        OlEnemy *pl = player(i);
        if (pl && flat_len(&pl->pos) <= 10.0f)
            ol_hurt(b, pl, 1, ext193_jitter(0.1f, b->mv[MV_TKOF]), b->hit_list);
    }
}
static void grav(Olga1 *b) {                                                    // GC 802B5FD0
    Vec3f p = b->e.pos;
    OlEnemy *pl = get_player_by_id(b->rnd & 3);
    long ok = pl && ext193_player_targetable(pl);
    if (ok)
        set3(&p, pl->pos.x, b->e.pos.y, pl->pos.z);
    if ((b->rnd & 0x40) || !ok) {
        long a = (b->rnd & 0xF) << 12;
        float r = (float)(b->rnd >> 3 & 0xF) / 15.0f * 80.0f + 10.0f;
        p = b->e.pos;
        p.x += r * njSin(a);
        p.z += r * njCos(a);
    }
    ol_grav_create(b, &p);
}
static long seed_next(long s) {                                                 // GC 802AB580
    long v = (long)((unsigned long)s * 0x41C64E6DUL + 0x3039UL), q = v >> 16;
    if (v < 0 && (v & 0xFFFF))
        q++;
    return q & 0x7FFF;
}
static void put_mines(Olga1 *b) {                                               // GC 802B5C98
    long want = ext193_story_mode() ? 36 : 18, rings = 0, n = 1, k = 3, i, s = (signed char)b->rnd;
    b->mines = b->mines_dead = 0;
    while (n < want) {
        rings++;
        n += k;
        k += 3;
    }
    Vec3f *pt = (Vec3f *)syMalloc_wrap(n * sizeof(Vec3f));
    if (pt == 0)
        return;
    set3(&pt[0], 0.0f, 0.0f, 0.0f);
    if (n > 1 && rings > 0) {
        float r0 = 95.0f / (float)rings, r = r0;
        long a = 0, step = 0x5555, odd = 1;
        k = 3;
        for (i = 1;;) {
            set3(&pt[i], r * njSin(a), 0.0f, r * njCos(a));
            if (++i >= n)
                break;
            a += step;
            if (a > 0x10000 - step / 2) {
                k += 3;
                step = 0x10000 / k;
                odd ^= 1;
                r += r0;
                a = odd ? step / 2 : 0;
            }
        }
    }
    for (i = 0; i < n / 2 && n / 2 > 1; i++) {
        long s1 = seed_next(s), s2 = seed_next(s1), i1, i2;
        s = s2;
        i1 = s1 % n;
        i2 = s2 % n;
        if (i1 == i2)
            i2 = (i + i2 + 1) % n;
        Vec3f t = pt[i1];
        pt[i1] = pt[i2];
        pt[i2] = t;
    }
    for (i = 0; i < want && i < n; i++) {
        s = seed_next(s);
        if (!ol_mine_create(b, &b->body[B_CORE], &pt[i], i * 0x10000 / want, (unsigned long)s))
            break;
        b->mines++;
    }
    syFree_wrap(pt);
    if (b->mines > 0)
        se(SE_MINES, &b->e.pos);
}
static long mines_over(Olga1 *b) {                                              // GC 802B5530
    return b->mines > 0 && b->mines_dead >= 0 ? b->mines_dead >= b->mines : 1;
}
void ol_mine_dead(void) {                                                       // GC 802B5568
    if (ol_boss && ol_boss->mines > 0 && ol_boss->mines_dead >= 0)
        ol_boss->mines_dead++;
}
long ol_boss_phase(void) { return ol_boss ? ol_boss->phase : -1; }

// boîte de collision pendant BOMB_CENTOP (GC 802B4138, 802B40F8)
static void csn_make(Olga1 *b) {
    CsnRec193a r;
    char *h = r.head;
    for (long i = 0; i < (long)sizeof r; i++)
        ((char *)&r)[i] = 0;
    float s = njSin(b->e.angle_y), c = njCos(b->e.angle_y);
    *(short *)(h + 0x08) = b->e.room;
    *(float *)(h + 0x0C) = b->e.pos.x + 62.5f * c - 35.0f * s;
    *(float *)(h + 0x14) = b->e.pos.z - 62.5f * s - 35.0f * c;
    *(long *)(h + 0x1C) = b->e.angle_y;
    r.scale[0] = 30.0f;
    r.scale[1] = 25.0f;
    r.scale[2] = 30.0f;
    r.params[0] = 2;
    b->csn = (OlObj *)TObjMapCsn_create(&r);
}
// La boîte est un objet à part : à la sortie de la zone elle peut disparaître avant la forme. Elle est encore là si son
// entrée (+0x30C) est dans la liste de map_csn_ctrl, comme pour les rochers de la phase 165.
static void csn_drop(Olga1 *b) {
    char *want = (char *)b->csn + 0x30C;
    if (b->csn && map_csn_ctrl)
        for (long i = 0; i < 0x200 && map_csn_ctrl->entries[i]; i++)
            if (map_csn_ctrl->entries[i] == want) {
                b->csn->flags |= 1;
                break;
            }
    b->csn = 0;
}

// ---- phases : entrée (GC « enter ») ----------------------------------------------------------------
static void timer(Olga1 *b, long n) { b->duration = b->left = n; }
static void enter(Olga1 *b, long p) {
    switch (p) {
    case 0:
        aim_at(b, 0.0f, 100.0f, 280.0f);
        timer(b, 90);
        emit_on(b, 1);
        break;
    case 1:
        timer(b, b->mode == 0 ? 90 : b->weak ? b->mv[MV_MOVE1_WEAK] : b->mv[MV_MOVE1]);
        emitters(b, 1, 0);
        break;
    case 2:
        timer(b, 30);
        se(SE_TURN, &b->e.pos);
        emitters(b, 0, 1);
        if (seen(b, 0x19, 4) > 0) {
            mark(b);
            se(SE_VOICE, &b->e.pos);
        }
        break;
    case 3:
        timer(b, 90);
        emitters(b, 1, 0);
        break;
    case 4:
        timer(b, 90);
        emitters(b, 0, 1);
        break;
    case 5: case 6: case 7:
        timer(b, 62);                                   // GC : 92 pour la 5, aussitôt remplacé par 62
        se(SE_SWORD_READY, &b->body[B_BLADE_MID]);
        emitters(b, 1, 0);
        break;
    case 8: case 9: case 0xA:
        timer(b, p == 8 ? 92 : 62);
        aim_side(b);
        se(SE_SWORD_READY, &b->body[B_BLADE_MID]);
        emitters(b, 0, 1);
        break;
    case 0xB: case 0xC: case 0xD: case 0xE: case 0xF: case 0x10: case 0x11: case 0x12: case 0x13: case 0x14:
        timer(b, p == 0xB || p == 0x10 ? 92 : 62);
        aim_grid(b);
        se(SE_SHOT_READY, &b->body[B_BLADE_MID]);
        emitters(b, 0, 0);
        break;
    case 0x15:
        timer(b, 62);
        emitters(b, 0, 1);
        break;
    case 0x16:
        timer(b, b->mv[MV_SCREAM_A] + b->mv[MV_SCREAM_B] + 30);
        se(SE_SCREAM, &b->body[B_MOUTH]);
        emitters(b, 0, 1);
        emit_on(b, 2);
        break;
    case 0x17:
        timer(b, 0x7B);
        aim_ring(b);
        se(SE_CHARGE, 0);
        emitters(b, 1, 0);
        break;
    case 0x18:
        timer(b, 90);
        mark(b);
        emitters(b, 1, 0);
        break;
    case 0x19:
        timer(b, 300);
        emitters(b, 1, 0);
        break;
    case 0x1A:
        timer(b, 60);
        aim_at(b, 0.0f, 275.0f, 0.0f);
        se(SE_THUD, &b->body[B_TOP]);
        se(SE_GLIDE, &b->e.pos);
        emitters(b, 0, 1);
        break;
    case 0x1B:
        timer(b, 30);
        aim_at(b, 0.0f, 225.0f, 0.0f);
        emitters(b, 1, 0);
        break;
    case 0x1C:
        timer(b, 30);
        aim_at(b, 0.0f, 275.0f, 0.0f);
        emitters(b, 1, 0);
        break;
    case 0x1D:
        grav(b);
        timer(b, 300);
        aim_at(b, 0.0f, 144.0f, 0.0f);
        emitters(b, 1, 0);
        break;
    case 0x1E:
        timer(b, 300);
        ext193_tube_stop(b->plot);
        ext193_quake_on(b->plot);
        csn_make(b);
        se(SE_BOMB, &b->e.pos);
        emitters(b, 0, 0);
        mark(b);
        break;
    case 0x1F:
        timer(b, 30);
        takeoff(b);
        se(SE_TAKEOFF, &b->e.pos);
        break;
    case 0x20:
        timer(b, 90);
        csn_drop(b);
        se(SE_RISE, &b->e.pos);
        emitters(b, 1, 0);
        ext193_tube_start(b->plot);
        ext193_quake_off(b->plot);
        if (seen(b, 0x1F, 4) == 0)
            se(SE_VOICE, &b->e.pos);
        break;
    case 0x21:
        timer(b, 60);
        se(SE_GLIDE, &b->e.pos);
        emitters(b, 0, 1);
        break;
    case 0x22:
        timer(b, 60);
        aim_at(b, 0.0f, -145.0f, 0.0f);
        se(SE_THUD, &b->body[B_TOP]);
        se(SE_GLIDE, &b->e.pos);
        emitters(b, 0, 1);
        break;
    case 0x23:
        timer(b, 30);
        aim_at(b, 0.0f, -180.0f, 0.0f);
        emitters(b, 0, 0);
        break;
    case 0x24:
        timer(b, 30);
        aim_at(b, 0.0f, -145.0f, 0.0f);
        emitters(b, 0, 0);
        break;
    case 0x25:
        timer(b, 0x22B);
        put_mines(b);
        emitters(b, 0, 0);
        emit_on(b, 3);
        break;
    case 0x26:
        timer(b, 60);
        se(SE_GLIDE, &b->e.pos);
        emitters(b, 0, 0);
        break;
    }
}

static void ol_set_phase(Olga1 *b, long p) {                                    // GC 802B7DF0
    b->phase = p;
    b->e.phase = (short)p;
    for (long i = OL_HIST - 1; i > 0; i--)
        b->hist[i] = b->hist[i - 1];
    b->hist[0] = p;
    if (p == 0x1A) {
        b->n_top++;
        b->n_top_d++;
    } else if (p == 0x18)
        b->n_float++;
    else if (p == 0x22) {
        b->n_top++;
        b->n_btm_d++;
    }
    if (b->hit_list)
        int_list_clear(b->hit_list);                // un joueur touché une fois par attaque
    motion(b, ph_motion[p]);
    b->spheres_on = ph_spheres[p];
    enter(b, p);
}

// ---- phases : chaque image (GC « update ») ---------------------------------------------------------
static long tick(Olga1 *b) { return --b->left < 0; }
static void back_to_top(Olga1 *b, long mode) {
    mark(b);
    b->mode = mode;
    ol_set_phase(b, 1);
}
static void update(Olga1 *b) {
    long p = b->phase, l = b->left, d = b->duration;
    switch (p) {
    case 0:
        if (l < 30)
            arrive(b, l, 30);
        if (tick(b))
            ol_set_phase(b, 1);
        break;
    case 1:
        if (tick(b))
            ol_set_phase(b, 0x27);
        break;
    case 2:
        move(b, l, d);
        if (tick(b))
            ol_set_phase(b, 1);
        break;
    case 3:
        if (l == 0x3E)
            kakusan(b);
        if (tick(b))
            ol_set_phase(b, 1);
        break;
    case 4:
        move(b, l, d);
        if (l == 0x52 || l == 0x48 || l == 0x3E)
            kakusan(b);
        if (tick(b))
            ol_set_phase(b, 1);
        break;
    case 5: case 6: case 7:
        swing(b);
        if (tick(b))
            ol_set_phase(b, p == 5 ? 1 : p - 1);
        break;
    case 8: case 9: case 0xA:
        swing(b);
        move(b, l, d);
        if (tick(b))
            ol_set_phase(b, p == 8 ? 1 : p - 1);
        break;
    case 0xB: case 0xC: case 0xD: case 0xE: case 0xF: case 0x10: case 0x11: case 0x12: case 0x13: case 0x14:
        shot(b);
        move(b, l, d);
        if (tick(b))
            ol_set_phase(b, p == 0x10 ? 0x24 : p == 0xB ? 0x1C : p - 1);
        break;
    case 0x15:
        laser(b);
        move(b, l, d);
        if (tick(b))
            ol_set_phase(b, 1);
        break;
    case 0x16: {
        long a = b->mv[MV_SCREAM_B];
        if (l == a + 30)
            motion(b, 0x11);
        else if (l == 30) {
            emit_off(b, 2);
            motion(b, 0x13);
        }
        spiral(b, l, d);
        if (a < l || l < 30) {
            b->ray -= 0.13333334f;
            if (b->ray < 0.0f)
                b->ray = 0.0f;
        } else {
            b->ray += 0.033333335f;
            if (b->ray > 1.0f)
                b->ray = 1.0f;
            ray(b);
        }
        if (l > 29)
            hold(b, b->ray > 0.0f ? SE_RAY_LOOP : SE_SCREAM_LOOP, &b->body[B_MOUTH]);
        if (tick(b)) {
            b->ray = 0.0f;
            ol_set_phase(b, 1);
        }
        break;
    }
    case 0x17:
        if (l >= d - 15)
            move(b, l - (d - 15), 15);
        if (b->weak == 0 && b->hp_ratio < 0.33333334f)             // GC 802B5748
            b->weak = 1;
        if (tick(b))
            back_to_top(b, 1);
        break;
    case 0x18:
        move(b, l, d);
        hold(b, SE_FLOAT_LOOP, &b->e.pos);
        if (tick(b))
            ol_set_phase(b, 0x27);
        break;
    case 0x19:
        hold(b, SE_FLOAT_LOOP, &b->e.pos);
        if (tick(b))
            ol_set_phase(b, 0x27);
        break;
    case 0x1A:
        move(b, l, d);
        if (tick(b))
            ol_set_phase(b, 0x1B);
        break;
    case 0x1B:
        move(b, l, d);
        if (tick(b))
            ol_set_phase(b, 0xF - (b->rnd & 1));
        break;
    case 0x1C:
        move(b, l, d);
        if (tick(b) && !ext193_normal())
            ol_set_phase(b, 0x1D);
        break;
    case 0x1D:
        move(b, l, d);
        if (l == d - 10)
            b->flipped = 0;
        if (b->e.pos.y > 228.0f && b->e.pos.y <= 230.0f)
            motion(b, 1);
        else if (l == 0x46)
            motion(b, 7);
        else if (l == 0xF)
            aim_at(b, 0.0f, 64.0f, 0.0f);
        hold(b, SE_LAND_LOOP, &b->e.pos);
        if (tick(b))
            ol_set_phase(b, 0x1E);
        break;
    case 0x1E:
        hold(b, SE_BOMB_LOOP, &b->e.pos);
        if (l == 60)
            se(SE_THUD, &b->e.pos);
        b->left = l < 1 ? 0 : l - 1;
        break;
    case 0x1F:
        if (tick(b))
            ol_set_phase(b, 0x20);
        break;
    case 0x20:
        if (l == 0x4A)
            aim_at(b, 0.0f, 114.0f, 0.0f);
        else if (l == 0x3B)
            aim_at(b, 0.0f, 264.0f, 0.0f);
        if (l < 0x4B) {
            if (l < 0x3C)
                move(b, l, d);
            else
                move(b, l - 0x3B, 0xF);
        }
        if (tick(b))
            ol_set_phase(b, 0x27);
        break;
    case 0x21:
        move(b, l, d);
        if (l == 0x23)
            motion(b, 6);
        else if (l == 0x19)
            b->flipped = 1;
        if (tick(b))
            back_to_top(b, 0);
        break;
    case 0x22:
    case 0x26:
        move(b, l, d);
        plunge(b, l, d);
        if (l == d - 2)
            motion(b, 6);
        else if (l == d - 12)
            b->flipped = p == 0x26;
        if (tick(b)) {
            if (p == 0x22)
                ol_set_phase(b, 0x23);
            else
                back_to_top(b, 0);
        }
        break;
    case 0x23:
        move(b, l, d);
        if (tick(b))
            ol_set_phase(b, 0x14 - (b->rnd & 1));
        break;
    case 0x24:
        move(b, l, d);
        if (tick(b))
            ol_set_phase(b, 0x27);
        break;
    case 0x25:
        if (l == d - 30)
            emit_off(b, 3);
        if (tick(b))
            ol_set_phase(b, 0x27);
        break;
    }
}

// ---- phases : décision (GC : console maîtresse) ------------------------------------------------------
static void decide(Olga1 *b) {
    long l = b->left;
    if (!ext193_leads())                                                        // en ligne : l'action vient de celui qui mène
        return;
    switch (b->phase) {
    case 1:                                                                     // GC 802B3188
        if (l != 0)
            break;
        if (b->mode == 0) {
            if (damage(b) >= b->mv[MV_HURT0])
                send(b, 0x17, 0);
            else if (seen(b, 2, 16) == 0)
                relocate(b);
            else if (seen(b, 5, 10) + seen(b, 3, 10) != 0 && r01() >= 0.4f)
                relocate(b);
            else
                attack(b);
        } else if (damage(b) >= b->mv[MV_HURT1])
            charge(b);
        else
            attack(b);
        break;
    case 0x18:
        if (l == 0)
            send(b, 0x19, 0);
        break;
    case 0x19:                                                                  // GC 802B2694
        if ((float)l / (float)b->duration < 0.5f
            && damage(b) >= (long)(b->centop_k * (float)b->mv[MV_HURT_TOP])) {
            b->centop_k *= 1.5f;
            relocate(b);
        } else if (l == 0)
            send(b, b->e.pos.y > 100.0f ? 0x1A : 0x22, 0);
        break;
    case 0x1C:
        if (l <= 0 && ext193_normal())                                          // < 0 : celui qui menait est parti
            go_back(b);
        break;
    case 0x1E:
        if (l == 0)
            send(b, damage(b) >= b->mv[MV_HURT_BOMB] ? 0x20 : 0x1F, 0);
        break;
    case 0x20:
        if (l == 0)
            go_back(b);
        break;
    case 0x24:
        if (l == 0) {
            if (!ext193_normal() && ext193_child_ids_left(b->plot) >= 0x20)
                send(b, 0x25, 0);
            else
                go_back(b);
        }
        break;
    case 0x25:
        if (l == 0 || mines_over(b))
            go_back(b);
        break;
    case 0x27:                                                                  // GC 802B1854
        send(b, (b->e.entity_flags & 0x800) || b->e.current_hp <= 0 ? PH_FINISHED : 1, 0);
        break;
    }
}

// ---- tâche -------------------------------------------------------------------------------------
static void rotate(Olga1 *b) {                                                  // GC 802B7508
    long want = b->flipped ? 0x8000 : 0;
    long d = angle_diff_s16(b->e.angle_x, want);
    if (d < 0)
        d = -d;
    b->e.angle_x = d < 0x666 ? want : b->e.angle_x + 0x666 & 0xFFFF;
    if (flat_len(&b->e.pos) > 1e-5f) {
        long a = to_angle(-b->e.pos.x, -b->e.pos.z);
        if (b->flipped)
            a += 0x8000;
        b->e.angle_y = angle_approach(b->e.angle_y, a & 0xFFFF, b->mode == 0 ? 0x1B4 : 0x1555);
    }
}
static void spheres(Olga1 *b) {                                                 // GC 802B7170, 802B711C
    Vec3f p[7];
    OlSphere *s = b->e.spheres;
    if (s == 0)
        return;
    p[0] = b->body[2];
    p[1] = b->body[1];
    for (long i = 0; i < 5; i++)
        p[2 + i] = b->legs[i];
    entity_spheres_place_from_offsets(b, p);
    for (long i = 0; i < 7; i++) {
        s[i].flags &= ~1UL;
        if (b->spheres_on & (i < 2 ? 1 : 2))
            s[i].flags |= 1;
    }
}
static void floating(Olga1 *b) {                                                // GC 802B72D8
    float want = 0.0f, d;
    if (--b->bob_t < 0) {
        b->bob_v = (long)(r01() * 64.0f + 256.0f);
        b->bob_t = (long)(r01() * 20.0f + 20.0f);
    }
    long p = b->phase;
    if (p == 0x17) {
        float s = njSin(b->bob_a);
        want = -((s < 0.0f ? -s : s) * 2.5f - b->bob);
    } else if (!((p > 0x1C && p < 0x21) || p == 0x25)) {
        b->bob_a += b->bob < 0.0f ? b->bob_v * 5 : b->bob_v;
        want = njSin(b->bob_a) * 15.0f;
    }
    d = (want - b->bob) * 0.75f;
    if (d < -5.0f)
        d = -5.0f;
    else if (d > 5.0f)
        d = 5.0f;
    b->bob += d;
}
static void cam(const Vec3f *at, const Vec3f *eye) {                            // GC 802B4F68 : la visée tremble
    Vec3f a = *at, e = *eye, v;
    sub(&v, at, eye);
    float k = len3(&v) * 0.1f;
    if (k < 4.0f)
        k = 4.0f;
    a.x += k * (r01() - 0.5f);
    a.y += k * (r01() - 0.5f);
    a.z += k * (r01() - 0.5f);
    camera_set_player_relative_view(&a, &e);
}
static void cam_set(float ay, float az, float ey, float ez) {
    Vec3f a, e;
    set3(&a, 0.0f, ay, az);
    set3(&e, 0.0f, ey, ez);
    cam(&a, &e);
}
static void cam_look_up(Olga1 *b, float lift) {                                // GC 802B5268 (joueur local seulement)
    OlEnemy *pl = local_player();
    Vec3f a, e, v;
    if (pl == 0)
        return;
    set3(&a, 0.0f, 19.8f, -5.0f);
    sub(&v, &b->e.pos, &pl->pos);
    v.y += b->flipped ? -lift : lift;
    v.y -= a.y;
    float dy = v.y, f = flat_len(&v) + a.z;
    if (f <= 1.0f)
        f = 1.0f;
    set3(&e, 0.0f, 25.43f - dy * 45.42f / f, 45.42f);
    if (e.y < 5.0f) {
        e.y = 5.0f;
        if (dy > 1e-5f) {
            e.z = f * 14.799999f / dy;
            if (e.z < 35.42f) {
                e.z = 35.42f;
                float g = f + 35.42f;
                if (g < 0.0f)
                    g = -g;
                if (g > 1e-5f) {
                    g = (dy * 35.42f - f * 14.799999f) / (f + 35.42f);
                    a.y += g > 10.0f ? 10.0f : g;
                }
            }
        }
    }
    cam(&a, &e);
}
static void camera(Olga1 *b) {                                                  // GC 802B5448
    switch (b->phase) {
    case 1: case 2: case 4: case 0x18: case 0x19: case 0x1A:
        cam_look_up(b, 80.0f);
        break;
    case 0xB: case 0xC: case 0xD: case 0xE: case 0xF: case 0x1B: case 0x1E: case 0x1F: case 0x20:
        cam_set(24.8f, -5.0f, 15.43f, 70.42f);
        break;
    case 0x10: case 0x11: case 0x12: case 0x13: case 0x14: case 0x22: case 0x23: case 0x24:
        cam_set(19.8f, -5.0f, 50.43f, 45.42f);
        break;
    case 0x15:
        cam_look_up(b, 0.0f);
        break;
    case 0x16: {
        float k = b->ray > 0.0f ? b->ray : 0.0f;
        cam_set(19.8f - 5.0f * k, -5.0f + 5.0f * k, 25.43f + 40.0f * k, 45.42f + 40.0f * k);
        break;
    }
    case 0x25:
        if ((long)((float)b->duration - 30.0f) < b->left)
            cam_set(19.8f, -5.0f, 50.43f, 45.42f);
        break;
    default:
        cam_set(19.8f, -5.0f, 25.43f, 45.42f);
    }
}

static void ol_run_task(Olga1 *b) {                                             // GC 802B7F10
    if (is_edit_mode())
        return;
    long chain = boss_any_player_in_photon_chain();
    slot(b, 50);
    slot(b, 51);
    if (!chain) {
        if (b->e.current_hp <= 0 && b->phase != PH_FINISHED)
            ol_set_phase(b, PH_FINISHED);                                       // GC 61 : mort
        if (b->phase == PH_FINISHED)
            b->e.entity_flags |= 0x800;
        update(b);
        decide(b);
        animate(b);
        rotate(b);
        b->e.center = b->e.pos;
        b->e.center.y -= b->flipped ? 75.0f : 50.0f;
        b->e.effect_pos = b->body[B_TOP];
        spheres(b);
        entity_collide_with_players_and_enemies(b);
    }
    LockOn_offer_object_as_target_wrap(b);
    radar_add_marker_scaled(&b->body[B_TOP], 0xFFFFA24C, 1, 1, 5.0f);
    if (chain)
        return;
    camera(b);
    b->flash -= 0.06666667f;
    if (b->flash < 0.0f)
        b->flash = 0.0f;
    b->hp_ratio = b->e.max_hp > 0 ? (float)b->e.current_hp / (float)b->e.max_hp : 0.0f;
    ext193_uv_scroll(&b->uv[0], 8, 0);
    ext193_uv_scroll(&b->uv[1], 0, 0x22);
    floating(b);
    emit_place(b);
    b->frame++;
    TObject_run_tasks(&b->child_root);
}

// GC 60 : touché ; GC 61 : mort
static void ol_on_hit(Olga1 *b) {
    b->e.entity_flags &= ~0x200UL;
    b->flash = 1.0f;
    se(SE_HIT, &b->body[B_TOP]);
}
static void ol_on_death(Olga1 *b) {
    if (b->phase != PH_FINISHED)
        ol_set_phase(b, PH_FINISHED);
}

// ---- rendu -------------------------------------------------------------------------------------
static void node_callback(void) {                   // appelée avant chaque nœud dessiné
    long n = cb_node++;
    while (cb_list[cb_next].node == n) {
        Vec3f off;
        set3(&off, (float)cb_list[cb_next].x, (float)cb_list[cb_next].y, (float)cb_list[cb_next].z);
        enemy_camera_calc_point(&off, &cb_out[cb_next]);
        cb_next++;
    }
}
static void draw_chan(Olga1 *b, long c) {                                       // GC 802B7938
    BmlEntry *en = &bml()->entry[c ? M_BODY : M_LEGS];
    OlChan *ch = &b->chan[c];
    if (en->object == 0)
        return;
    njSetTexture(en->texlist);
    b->e.model = en->object;
    b->e.motion = ch->motion;
    if (ch->fade == 0.0f) {
        b->e.motion_ctrl &= ~4UL;
        b->e.motion_frame = ch->frame;
    } else {
        b->e.motion_ctrl |= 4;
        b->e.link_motion[0] = ch->prev;
        b->e.link_motion[1] = ch->motion;
        b->e.link_frame[0] = ch->prev_frame;
        b->e.link_frame[1] = ch->frame;
        b->e.motion_frame = ch->fade;
    }
    cb_list = c ? body_nodes : leg_nodes;
    cb_out = c ? b->body : b->legs;
    cb_node = cb_next = 0;
    set_object_node_callback(node_callback);
    entity_draw_simple_motion(b);
    set_object_node_callback(0);
    b->e.motion_ctrl &= ~4UL;
}
static void draw_ray(Olga1 *b) {                                                // GC 802B5A00
    BmlEntry *en = &bml()->entry[M_RAY];
    float sx = 0.15f, sz = 1.0f;
    long pitch = 0;
    if (b->ray == 0.0f || en->object == 0)
        return;
    if (b->ray >= 0.1f)
        sx = (b->ray - 0.1f) / 0.9f * (0.625f - 0.15f) + 0.15f;
    else
        sz = b->ray / 0.1f;
    OlEnemy *pl = local_player();
    if (pl) {
        Vec3f v;
        sub(&v, &pl->pos, &b->body[B_MOUTH]);
        v.y += 14.0f;
        pitch = (long)(atan2f(-v.y, flat_len(&v)) * TO_ANGLE);
        if (pitch > 0x1000)
            pitch = 0x1000;
    }
    njPushMatrixEx();
    njTranslateEx(&b->body[B_MOUTH]);
    njRotateY(0, b->e.angle_y + 0x8000);
    njRotateX(0, pitch);
    njRotateZ(0, 0);
    njScale(0, sx, 1.0f, sz);
    njSetTexture(en->texlist);
    njCnkSimpleDrawObject(en->object);
    njPopMatrixEx();
}
static void ol_render(Olga1 *b) {                                               // GC 802B40C4
    Vec3f p = b->e.pos;
    if (is_edit_mode())
        return;
    p.y += b->bob;
    enemy_draw_select_render_state();
    njPushMatrixEx();
    njTranslateEx(&p);
    njRotateY(0, b->e.angle_y);
    njRotateX(0, b->e.angle_x);
    ext193_tint_red(b->flash, b->hp_ratio);
    draw_chan(b, 0);
    draw_chan(b, 1);
    ext193_tint_off();
    njPopMatrixEx();
    b->e.model = bml()->entry[M_BODY].object;
    draw_ray(b);
    TObject_render_nodes(&b->child_root);
}

// ---- création ----------------------------------------------------------------------------------
void ext193a_load_assets(void) {
    long i;
    ol_boss = 0;
    for (i = 0; i < 2 + 110; i++)
        ol_vt[i] = TObjEneDD_ST_vtable[i];
    ol_vt[2 + 0] = (void *)ol_dtor;
    ol_vt[2 + 1] = (void *)ol_run_task;
    ol_vt[2 + 2] = (void *)ol_render;
    ol_vt[2 + 3] = (void *)nothing;                 // pas d'ombre (GC : sous y = -30 seulement ; voir docs/dc/313a)
    ol_vt[2 + 13] = (void *)ol_get_name;
    for (i = 53; i < 60; i++)
        ol_vt[2 + i] = (void *)nothing;             // statuts
    ol_vt[2 + 69] = (void *)nothing;
    ol_vt[2 + 70] = (void *)ol_on_hit;
    ol_vt[2 + 71] = (void *)ol_on_death;
    ol_vt[2 + 93] = (void *)nothing;
    ol_vt[2 + 94] = (void *)nothing;
    ol_vt[2 + 110] = (void *)nothing;
    ol_vt[2 + 111] = (void *)nothing;
    ol_fx_load();
}
void ext193a_release_assets(void) { ol_boss = 0; }

static long clamp_min(float v, long d) { return (long)v > 0 ? (long)v : d; }
static long clamp_imin(long v, long d) { return v < 1 ? d : v; }

void *ext193a_create(const OlgaSpawn193 *s) {                                   // GC 802B8E70, 802B8B58
    long i;
    BinModel *m = bml();
    if (s == 0 || m == 0 || m->entry == 0 || m->motion == 0 || ol_boss)
        return 0;
    Olga1 *b = (Olga1 *)THeap_heap_alloc(obj_heap, sizeof(Olga1));
    if (b == 0)
        return 0;
    TObjEneDD_ST_ctor(b, tl_04);
    for (char *c = (char *)&b->phase; c < (char *)(b + 1); c++)
        *c = 0;
    TObject_ctor(&b->child_root, 0);
    b->child_root.name = ol_child_name;
    OlEnemy *e = &b->e;
    e->o.vt = ol_vt;
    e->o.name = ol_class_name;
    e->o.size = sizeof(Olga1);
    b->plot = s->plot;
    said.p = -1;
    heard = 0;
    for (i = 0; i < 0x40 / 4; i++)
        b->rec[i] = ((long *)s->rec)[i];
    TObjEnemy_call_init_from_enemy_entry(b, s->rec);
    enemy_reset_map_state_entry(b);
    TObjEnemy_init_position(b);
    set3(&e->pos, 0.0f, 300.0f, 280.0f);
    e->prev_pos = e->center = e->effect_pos = e->pos;
    e->angle_x = 0x8000;
    e->angle_y = e->angle_z = 0;
    e->model = m->entry[M_BODY].object;
    e->texlist = m->entry[M_BODY].texlist;
    TObjEnemy_setup_collision_spheres(b, ol_spheres, 7);
    ext193a_bp_get(&ol_bp);
    TObjEnemy_init_battle_params(b, ol_bp.stats[BP_FORM], ol_bp.attack[BP_FORM], ol_bp.resist[BP_FORM]);
    entity_set_attribute_dark(b);                      // GC TBoss6Type1_ctor : 800195A0(8) (phase 498)
    // GC 802B7CE0 : motions de départ
    b->motion_set = 2;
    b->motion_mode = 0;
    for (i = 0; i < 2; i++) {
        OlChan *ch = &b->chan[i];
        ch->speed = 0.5f;
        ch->fade_speed = 0.06666667f;
        ch->motion = ch->prev = mot(i ? ol_motions[2].body : ol_motions[2].legs);
    }
    for (i = 0; i < OL_BODY; i++)
        b->body[i] = e->pos;
    for (i = 0; i < OL_LEGS; i++)
        b->legs[i] = e->pos;
    b->zanzo[0] = ext193_zanzo_create(&b->child_root, 7, 15);
    b->zanzo[1] = ext193_zanzo_create(&b->child_root, 2, 15);
    ext193_uv_build(&b->uv[0], uv_parts, 2);
    ext193_uv_build(&b->uv[1], uv_parts + 2, 1);
    b->target = e->pos;
    b->flipped = 1;
    // GC 802B761C : mouvement 0x2B (réels puis entiers) et 0x2F
    Move193a *mv = ol_bp.move[MOVE_FORM];
    b->mv[MV_STRIKE] = clamp_min(mv->f[0], 0x14);
    b->mv[MV_LASER] = clamp_min(mv->f[2], 0x14);
    b->mv[MV_RAY] = clamp_min(mv->f[3], 0x14);
    b->mv[MV_TKOF] = clamp_min(mv->f[4], 0x14);
    b->mv[MV_MOVE1] = clamp_min(mv->f[5], 7);
    b->mv[MV_HURT0] = clamp_imin(mv->i[0], 200);
    b->mv[MV_HURT1] = clamp_imin(mv->i[1], 200);
    b->mv[MV_HURT_TOP] = clamp_imin(mv->i[2], 200);
    b->mv[MV_HURT_BOMB] = clamp_imin(mv->i[3], 200);
    b->mv[MV_SCREAM_A] = clamp_imin(mv->i[4], 0x5A);
    b->mv[MV_SCREAM_B] = clamp_imin(mv->i[5], 0xB4);
    b->mv[MV_MOVE1_WEAK] = clamp_min(ol_bp.move[MOVE_EXTRA]->f[5], 7);
    b->bp_kakusan = clamp_min(mv->f[1], 0x14);
    b->bp_homing = ol_bp.move[MOVE_EXTRA]->f[4] > 0.0f ? ol_bp.move[MOVE_EXTRA]->f[4] : 0.0f;
    b->bp_mine = clamp_min(ol_bp.move[MOVE_MINE]->f[0], 0x14);
    b->centop_k = 1.0f;
    mark(b);
    b->hp_ratio = 1.0f;
    b->bob_v = 0x100;
    b->bob_t = 0x14;
    b->strike_at = b->laser_prev = e->pos;
    b->hit_list = ol_list_new();
    ol_boss = b;
    ol_set_phase(b, 0);                            // le constructeur du jeu ne pose pas la phase
    return b;
}

static void *ol_dtor(Olga1 *b, short del) {                                     // GC 802B8A9C
    if (b) {
        b->e.o.vt = ol_vt;
        csn_drop(b);
        for (long i = 0; i < OL_EMIT; i++)
            emit_off(b, i);
        ext193_uv_free(&b->uv[1]);
        ext193_uv_free(&b->uv[0]);
        ol_list_delete(&b->hit_list);
        entity_free_collision_spheres(b);
        if (ol_boss == b)
            ol_boss = 0;
        TObject_dtor(&b->child_root, -1);           // traînées, tirs, boule
        TObjEneDD_ST_dtor(b, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, b);
    }
    return b;
}

long ext193a_finished(void *o) { return o && ((Olga1 *)o)->phase == PH_FINISHED; }
void ext193a_position(void *o, Vec3f *out) {
    if (o)
        *out = ((Olga1 *)o)->e.pos;
}

}
