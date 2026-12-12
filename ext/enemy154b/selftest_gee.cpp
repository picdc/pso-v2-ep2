// Phase 154, lot B (docs/dc/256b-merillia-gee-berill.md) : essai de gee.cpp sous qemu-sh4, sans le jeu.
// tools/dc/enemy154b.py --selftest compile ce fichier avec gee.cpp et bp154b.cpp (mwshc), les lie à
// 0x10001000 et lance le tout sous qemu-sh4 (mode utilisateur). Les fonctions du jeu sont remplacées par des
// bouchons : ceux de ce fichier imitent le jeu ou enregistrent leurs arguments ; les autres ne font rien.
// Ce qui est essayé : chargement (descripteur, BattleParam, vtable, lueur, table du corps), création des
// variantes (champs, slots), apparitions basse et haute, repos, allumage, montée, choix de l'attaque, tir
// d'aiguilles (visée, point de tir, aiguille), aiguille (vol, décor, joueur touché), mêlée (dard, lenteur),
// ronde, recul, ordre de disparition, mort, rendu, mode édition, libération.
// Pas dans le manifeste : ce n'est pas une source de l'extension.
// @cases 30
// @flags -O4
#include "include/enemy154b.h"
#include "include/gee.h"

extern "C" {

void *ext154b_gee_create(void *rec);
void ext154b_gee_load_assets(void);
void ext154b_gee_release_assets(void);

// ---- globales du jeu ---------------------------------------------------------------------------
struct THeap { long f; };
static THeap heap0;
THeap *obj_heap = &heap0;
void *tl_04;
float _nj_unit_matrix_[16];
unsigned long _nj_control_3d_flag_ = 0x401;
unsigned long saved_nj_control_3d_flag;
static char matrices[0x40 * 16];
char *node_matrix_buffer = matrices;
float online_view_far = 300.0f, online_view_near = 150.0f;
void *TObjEneMe1Canadin_vtable[2 + 123];
void *TObjColli_vtable[2 + 15];
unsigned long difficulty = 2;
extern const unsigned long *const ext154b_bp_table = 0;   // repli DC de bp154b.cpp

void stub_generic(void) {}

// ---- état des bouchons -------------------------------------------------------------------------
static char pool[0x10000];
static unsigned long pool_used;
static const BmlDesc154b *bml_desc;
static long bml_fail, bml_released;
static NjObject objs[2];
static CnkModel node4_model;
static short node4_plist[8] = { 17, 0, 0, 0, 0, 0, 0, 0 };   // matière chunk « diffuse » (type 17)
static NjObject node4 = { 0, &node4_model };
static BmlEntry entries[2];
static MotionEntry motions[4];
static long bp_idx[8], bp_n;
static float move0[12];
static char stats0[0x40], attack0[0x40], resist0[0x40];
static long table_dtor_calls;
static void *table_vt[2 + 1];
static long fade_frames, fade_shown, fade_started, fade_in = 1, fade_out = 1, fade_draws;
static void *fade_vt[2 + 8];
static long emerge_calls, warp_calls, invincible_on, invincible_off;
static long last_se, se_count;
static long breakup_calls, defeated_calls, cleared_calls;
static void *breakup_table;
static long frame_hit, g_retarget = 1, g_wall, g_hit, airborne, grounded;
static float g_rand = 0.5f;
static long draws, shadow_calls, prints;
static GeeSphere spheres_store[4];
static long sphere_n;
static Vec3f wall_point;
static GeeCsnHit wall_hit = { 1, &wall_point };

// joueur visé : vtable de 2 + 30 mots (slots 22, 24, 25, 27 enregistrés)
struct Player { GeeObj o; };
static Player player;
static void *player_vt[2 + 30];
static long find_calls, damage_calls, knock_calls, recv_calls, recv_kind;
static float recv_power;
static void *recv_attacker;
static GeeSphere player_sphere;

static void *bump(unsigned long n) {
    void *p = pool + pool_used;
    pool_used += (n + 31) & ~31;
    for (unsigned long i = 0; i < n; i++)
        ((char *)p)[i] = 0;
    return p;
}
static float sq(float x) {               // racine carrée (Newton)
    if (x <= 0.0f)
        return 0.0f;
    float r = x > 1.0f ? x : 1.0f;
    for (long i = 0; i < 30; i++)
        r = 0.5f * (r + x / r);
    return r;
}

void *THeap_heap_alloc(THeap *h, unsigned long n) { return bump(n); }
void THeap_heap_free(THeap *h, void *p) {}
void *syMalloc_wrap(unsigned long n) { return bump(n); }
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c) {
    BinModel *bm = (BinModel *)m;
    bml_desc = (const BmlDesc154b *)desc;
    if (bml_fail)
        return;
    for (long i = 0; i < 2; i++) {
        entries[i].object = &objs[i];
        entries[i].texlist = &entries[i];
    }
    for (long i = 0; i < 4; i++)
        motions[i].motion = &motions[i];
    bm->entry = entries;
    bm->motion = motions;
}
void TBinModel_release(void *m, long a) { bml_released++; }
static void *table_dtor(void *t, short del) { table_dtor_calls++; return t; }
void node_point_table_init(void *t, NjObject *o) { ((void ***)t)[2] = table_vt; }
NjObject *object_tree_get_node(NjObject *root, long n) {
    node4_model.plist = node4_plist;
    return n == 4 ? &node4 : 0;
}
void *battle_param_get_stats(long k) { bp_idx[bp_n++ & 7] = k; return stats0; }
void *battle_param_get_attack_data(long k) { bp_idx[bp_n++ & 7] = k; return attack0; }
void *battle_param_get_resist_data(long k) { bp_idx[bp_n++ & 7] = k; return resist0; }
void *battle_param_get_movement_data(long k) { bp_idx[bp_n++ & 7] = k; return move0; }

// fondu : 1 durée, 2 visible, 4 éteint, 5 allumé, 6/7 dessin
static void fade_set_frames(GeeFade *f, long n) { fade_frames = n; }
static void fade_show(GeeFade *f) { fade_shown++; }
static long fade_is_out(GeeFade *f) { return fade_out; }
static long fade_is_in(GeeFade *f) { return fade_in; }
static void fade_draw(GeeFade *f) { fade_draws++; }
void *TMaterialFadeAdditive_ctor(GeeFade *f) { f->vt = fade_vt; return f; }
void enemy_fade_start_appear(GeeFade *f) { fade_started++; }
void enemy_play_emerge_effect(Vec3f *p) { emerge_calls++; }
void enemy_play_warp_in_effect(Vec3f *p) { warp_calls++; }

// machinerie d'état DC (TObjEnemy_set_phase 8C05A200, TObjEneDD_update_phase 8C05A188)
typedef void (*PhaseFn)(void *, long, long);
void TObjEnemy_set_phase(void *o, long p) {
    Gee *e = (Gee *)o;
    ((PhaseFn)e->vt[2 + 93])(e, e->phase, 5);
    ((PhaseFn)e->vt[2 + 93])(e, p, 4);
    e->phase = (short)p;
}
static void update_phase(Gee *e) {
    ((PhaseFn)e->vt[2 + 93])(e, e->phase, 3);
    ((PhaseFn)e->vt[2 + 93])(e, e->phase, 0);
}
static long dd_update(Gee *e) { return 0; }
static void set_inv(Gee *e) { invincible_on++; }
static void clear_inv(Gee *e) { invincible_off++; }
static void set_air(Gee *e) { airborne++; }
static void set_ground(Gee *e) { grounded++; }
static long in_view(Gee *e, float a, float b) { return 1; }
void enemy_set_ai_state(void *o, long s) { ((Gee *)o)->flinch_return_phase = s; }
void TObjEnemy_call_init_from_enemy_entry(void *o, void *rec) {
    Gee *e = (Gee *)o;
    float *r = (float *)rec;
    e->pos.x = r[0];
    e->pos.y = r[1];
    e->pos.z = r[2];
    e->entry_param1 = r[3];
    e->entry_param2 = r[4];
    e->entry_param3 = r[5];
    e->entry_param4 = r[6];
    e->entity_id = 0x1010;
}
void TObjEnemy_init_position(void *o) { Gee *e = (Gee *)o; e->spawn_pos = e->pos; }
void TObjEnemy_setup_collision_spheres(void *o, GeeSphere *s, long n) {
    Gee *e = (Gee *)o;
    e->spheres = &spheres_store[sphere_n++ & 3];
    *e->spheres = *s;
    e->sphere_count = n;
}
GeeSphere *entity_alloc_collision_spheres(void *o, GeeSphere *s, long n) {
    GeeNeedle *e = (GeeNeedle *)o;
    e->spheres = &spheres_store[sphere_n++ & 3];
    *e->spheres = *s;
    e->sphere_count = n;
    return e->spheres;
}
static float bp_level;
void TObjEnemy_init_battle_params(void *o, void *s, void *a, void *r) { bp_level = (s == stats0) ? 1.0f : 0.0f; }
long TObjEneDD_update_floor(void *e, Vec3f *p) { return 1; }
void TObjEneDD_update_collisions(void *o) { ((Fn154b)VT154B(o, 94))(o); }   // 8C05B4C8 : slot 94 puis collisions

// cible
static void target_point(Gee *e) { e->target_pos = e->target_entity->pos; }
static void target_dir(Gee *e) {
    float x = e->target_pos.x - e->pos.x, z = e->target_pos.z - e->pos.z;
    float d = sq(x * x + z * z);
    e->target_distance = d;
    e->target_dir.x = d > 0.0f ? x / d : 0.0f;
    e->target_dir.y = 0.0f;
    e->target_dir.z = d > 0.0f ? z / d : 1.0f;
}
long TObjEneDD_ST_check_target_or_retarget(void *o, float r) {
    Gee *e = (Gee *)o;
    e->target_entity = g_retarget ? &player.o : 0;
    return g_retarget;
}
long TObjEneDD_ST_check_target_visible_or_any(void *o) { return TObjEneDD_ST_check_target_or_retarget(o, 0.0f); }
void TObjEneDD_ST_target_point_from_target(void *o) { target_point((Gee *)o); }
void TObjEneDD_ST_update_target_direction(void *o) { target_dir((Gee *)o); }
void TObjEneDD_ST_set_target_point(void *o, Vec3f *p) { ((Gee *)o)->target_pos = *p; }
long entity_is_alive(void *p) { return p != 0; }
long angle_approach(long a, long t, long s) { return t; }
float atan2f(float y, float x) { return 0.0f; }
float fabsf(float x) { return x < 0.0f ? -x : x; }
float floorf(float x) { long i = (long)x; return (float)(x < (float)i ? i - 1 : i); }
float vec3_normalize_xz(Vec3f *v) {
    float d = sq(v->x * v->x + v->z * v->z);
    if (d > 0.0f) {
        v->x /= d;
        v->z /= d;
    }
    return d;
}
float njScalor(Vec3f *v) { return sq(v->x * v->x + v->y * v->y + v->z * v->z); }
void njSubVector(Vec3f *a, Vec3f *b) { a->x -= b->x; a->y -= b->y; a->z -= b->z; }
float njSin(long a) { return 0.0f; }
float njCos(long a) { return 1.0f; }
int rand(void) { return 16384; }
float entity_rand_float(void *e) { return g_rand; }
float entity_rand_symmetric(void *e) { return 0.5f; }
long TObjMotion_frame_reached(void *e, float f) { return frame_hit; }
void njCalcPoint(void *m, Vec3f *v, Vec3f *out) { out->x = 1.0f; out->y = 2.0f; out->z = 3.0f; }
void snd_play_se_at_pos(long id, Vec3f *p, long a, long b) { last_se = id; se_count++; }
void TBreakUpMdl_create(void *t, void *params, void *texlist, Vec3f *pos, long angle) { breakup_calls++; breakup_table = t; }
void enemy_on_defeated(void *e) { defeated_calls++; }
void entity_send_set_entry_cleared(void *e) { cleared_calls++; }
static Gee *owner_obj;
GeeObj *get_entity_by_id(unsigned short id) { return (GeeObj *)owner_obj; }
GeeObj *get_player_by_id(long id) { return id == 0 ? &player.o : 0; }
GeeSphere *entity_spheres_collide(void *a, void *b, float d2) { return g_hit ? &player_sphere : 0; }
GeeCsnHit *csnVector(Vec3f *a, Vec3f *b, long m) { return g_wall ? &wall_hit : 0; }
long is_edit_mode(void) { return 0; }
long is_online_game(void) { return 0; }
long enemy_is_editor_selected(void *e) { return 1; }
void njPrintC(long loc, const char *s) { prints++; }
void entity_draw_simple_motion(void *e) { draws++; }
void TObjEneDD_draw_ground_shadow(void *e, Vec3f *s) { shadow_calls++; }

static long p_find(void *t, void *src, float k) { find_calls++; return 1; }
static void p_damage(void *t, void *src, float k) { damage_calls++; }
static void p_knock(void *t, void *src, float k) { knock_calls++; }
static float p_recv(void *t, void *src, GeeHit h, GeeSphere *s) {
    recv_calls++;
    recv_kind = h.kind;
    recv_power = h.power;
    recv_attacker = src;
    return 0.0f;
}

static unsigned long *res;
static long nres;
static void check(long id, long ok) { res[nres++] = (unsigned long)(id << 1 | (ok ? 1 : 0)); }
static int same(const char *a, const char *b) {
    while (*a && *a == *b) {
        a++;
        b++;
    }
    return *a == *b;
}
typedef void (*Fn)(void *);
static void frame(Gee *e) { ((Fn)e->vt[2 + 1])(e); }
static void frames(Gee *e, long n) { for (long i = 0; i < n; i++) frame(e); }

long selftest_main(unsigned long *out) {
    res = out;
    for (long i = 0; i < 2 + 123; i++)
        TObjEneMe1Canadin_vtable[i] = (void *)stub_generic;
    TObjEneMe1Canadin_vtable[2 + 11] = (void *)in_view;
    TObjEneMe1Canadin_vtable[2 + 89] = (void *)dd_update;
    TObjEneMe1Canadin_vtable[2 + 91] = (void *)update_phase;
    TObjEneMe1Canadin_vtable[2 + 97] = (void *)set_inv;
    TObjEneMe1Canadin_vtable[2 + 98] = (void *)clear_inv;
    TObjEneMe1Canadin_vtable[2 + 103] = (void *)set_air;
    TObjEneMe1Canadin_vtable[2 + 104] = (void *)set_ground;
    for (long i = 0; i < 2 + 15; i++)
        TObjColli_vtable[i] = (void *)stub_generic;
    table_vt[2] = (void *)table_dtor;
    for (long i = 0; i < 2 + 8; i++)
        fade_vt[i] = (void *)stub_generic;
    fade_vt[2 + 1] = (void *)fade_set_frames;
    fade_vt[2 + 2] = (void *)fade_show;
    fade_vt[2 + 4] = (void *)fade_is_out;
    fade_vt[2 + 5] = (void *)fade_is_in;
    fade_vt[2 + 6] = (void *)fade_draw;
    fade_vt[2 + 7] = (void *)fade_draw;
    for (long i = 0; i < 2 + 30; i++)
        player_vt[i] = (void *)stub_generic;
    player_vt[2 + 22] = (void *)p_find;
    player_vt[2 + 24] = (void *)p_damage;
    player_vt[2 + 25] = (void *)p_recv;
    player_vt[2 + 27] = (void *)p_knock;
    player.o.vt = player_vt;
    player.o.entity_id = 0;
    move0[0] = 1.5f;                                   // vitesse d'approche
    move0[1] = 30.0f;                                  // puissance de l'aiguille
    ((long *)move0)[6] = 5;                            // visée
    ((long *)move0)[8] = 3;                            // attente après un tir
    ((long *)move0)[9] = 2;                            // tirs
    ((long *)move0)[10] = 4;                           // attente du recul

    // 1. modèle absent : pas de Gee
    bml_fail = 1;
    ext154b_gee_load_assets();
    float rec_in_low[7] = { 0.0f, 10.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f };
    check(1, bml_released == 1 && ext154b_gee_create(rec_in_low) == 0);
    bml_fail = 0;

    // 2. chargement : descripteur, BattleParam (indice GC 7, repli DC), lueur, table du corps
    bp_n = 0;
    ext154b_gee_load_assets();
    check(2, bml_desc && same(bml_desc->file, "zone154b_gee.bml") && bml_desc->model_count == 2
             && bml_desc->motion_count == 4 && same(bml_desc->models[1], "needle_body.nj")
             && same(bml_desc->motions[2], "tuki_me1_y_mb.njm"));
    check(3, bp_n == 4 && bp_idx[0] == 7 && bp_idx[1] == 7 && bp_idx[2] == 7 && bp_idx[3] == 7);

    // 3. création IN FIGHTER / apparition basse
    Gee *e = (Gee *)ext154b_gee_create(rec_in_low);
    owner_obj = e;
    check(4, e && e->size == 0x4AC && sizeof(Gee) == 0x4AC && sizeof(GeeNeedle) == 0x12C
             && (e->type_flags & 0x2000100) == 0x2000100 && !(e->type_flags & 0x4000200)
             && e->needle_speed == 6.0f && e->appear_speed == 1.0f && e->model == &objs[0]
             && e->texlist == &entries[0] && bp_level == 1.0f);
    check(5, e && e->phase == 0 && (e->type_flags & 0x400000) && e->center_height == 25.0f
             && e->random_height == 17.5f && e->spheres && e->spheres->r0 == 8.0f
             && e->spheres->flags == 0x10003 && e->leader_id == 0x1010 && e->move == (GeeMove *)move0);
    check(6, e && e->vt[2 + 50] == (void *)stub_generic && e->vt[2 + 93] != (void *)stub_generic
             && e->vt[2 + 115] != (void *)stub_generic && e->vt[2 + 122] != (void *)stub_generic
             && same(((const char *(*)(Gee *))e->vt[2 + 13])(e), "Gee"));

    // 4. début puis apparition basse, puis repos
    frames(e, 4);
    long p_start = e->phase;
    frame(e);
    check(7, p_start == 0 && e->phase == 1 && (e->type_flags & 0x100000) && fade_started == 1
             && emerge_calls == 1);
    frame(e);
    check(8, e->phase == 3 && e->center_height == 25.0f);

    // 5. cible vue : allumage (phase 4), montée (phase 5), mêlée (IN FIGHTER : phase 8)
    player.o.pos.x = 0.0f;
    player.o.pos.y = 10.0f;
    player.o.pos.z = 50.0f;
    frame(e);
    check(9, e->phase == 4 && e->glow_mode == 2 && e->glow.b == 1.0f && e->step == 1);
    frames(e, 2);
    long gm = e->glow_mode;
    frames(e, 20);
    check(10, gm == 2 && e->phase == 5 && e->glow.a == 1.0f && (e->glow_material >> 24) == 0xFF);
    frames(e, 70);
    check(11, e->phase == 8 && airborne > 0 && e->type_flags & 0x40000);

    // 6. mêlée : élan, approche, dard (lenteur tirée)
    e->step = 4;
    e->motion_index = 1;
    frame_hit = 1;
    e->center_height = e->pos.y + 15.0f;
    e->hover_height = 15.0f;
    g_rand = 0.1f;
    frame(e);
    check(12, find_calls == 1 && damage_calls == 1 && knock_calls == 1 && recv_calls == 1
             && recv_kind == 0x11 && e->attack_count == 1);
    frame_hit = 0;
    e->motion_index = 0;
    e->attack_count = 3;
    frame(e);
    long p_m = e->phase;
    frame(e);
    check(13, p_m == 8 && e->phase == 9 && e->step == 1 && (e->spheres->flags & 0x28) == 0x28);

    // 7. ronde : quatre passes puis nouvelle attaque
    se_count = 0;
    frames(e, 4 * 31);
    check(14, e->phase == 8 && se_count == 4 && (e->spheres->flags & 0x28) == 0);

    // 8. coup reçu : recul puis retour à la phase d'avant
    e->center_height = e->pos.y + 50.0f;
    ((Fn)e->vt[2 + 70])(e);
    check(15, e->phase == 13 && e->timer == 0 && e->motion_index == 3);
    frames(e, 80);
    check(16, e->phase == 8 && e->center_height == e->pos.y + 15.0f);

    // 9. création OUT FIGHTER / apparition haute (param3 = 2, param4 = 3)
    float rec_out_high[7] = { 100.0f, 0.0f, 0.0f, 1.0f, 1.0f, 2.0f, 3.0f };
    Gee *f = (Gee *)ext154b_gee_create(rec_out_high);
    owner_obj = f;
    check(17, f && (f->type_flags & 0x4000200) == 0x4000200 && f->needle_speed == 9.0f
             && f->appear_speed == 3.0f);
    frames(f, 5);
    check(18, f->phase == 2 && f->center_height == 150.0f && invincible_on == 1 && warp_calls == 1);
    frames(f, 50);
    check(19, f->phase == 4 && f->center_height == 15.0f && invincible_off >= 1);

    // 10. tir d'aiguilles : approche, visée (lueur rouge), coup, aiguille au nœud 7
    player.o.pos.x = 100.0f;
    player.o.pos.y = 0.0f;
    player.o.pos.z = 60.0f;
    f->start_timer = 0;
    frames(f, 22);
    frames(f, 70);
    check(20, f->phase == 7 && f->step >= 2);
    for (long i = 0; i < 200 && f->step != 3; i++)
        frame(f);
    for (long i = 0; i < 200 && f->step != 4; i++)
        frame(f);
    check(21, f->motion_index == 1 && last_se == EXT154B_SE_GEE + 1 && f->glow.g == 0.0f && f->glow.r == 1.0f);
    unsigned long before = pool_used;
    frames(f, 15);
    GeeNeedle *n = (GeeNeedle *)(pool + before);
    check(22, f->step == 5 && f->attack_count >= 1 && pool_used > before && n->vt && n->active == 1
             && n->tip.x == 1.0f && n->tip.y == 47.0f && n->tip.z == 3.0f && n->speed == 9.0f
             && n->power == 30.0f && n->life == 150 && n->spheres && n->spheres->shape == 1
             && n->owner_id == 0x1010);
    for (long i = 0; i < 400 && f->phase == 7 && f->step != 6; i++)
        frame(f);
    long shots = f->attack_count;
    frame(f);
    check(23, shots == 2 && f->phase == 9 && f->attack_count == 0);

    // 11. aiguille : vol, joueur touché (puissance de l'entrée de mouvement)
    float z0 = n->tip.z;
    ((Fn)n->vt[2 + 1])(n);
    check(24, n->travelled == 9.0f && n->tip.z > z0 && !(n->flags & 1));
    g_hit = 1;
    recv_calls = 0;
    ((Fn)n->vt[2 + 1])(n);
    check(25, recv_calls == 1 && recv_kind == 0 && recv_power == 30.0f && recv_attacker == f && (n->flags & 1));
    g_hit = 0;
    // aiguille contre le décor : arrêt, son, puis 150 images
    n->flags = 0;
    n->active = 1;
    g_wall = 1;
    ((Fn)n->vt[2 + 1])(n);
    g_wall = 0;
    long stopped = !n->active && last_se == EXT154B_SE_GEE + 4;
    for (long i = 0; i < 149; i++)
        ((Fn)n->vt[2 + 1])(n);
    long alive = !(n->flags & 1);
    ((Fn)n->vt[2 + 1])(n);
    check(26, stopped && alive && (n->flags & 1));

    // 12. ordre de disparition (drapeau 0x40) : phase 12, fondu de 25 images, fin
    f->type_flags |= 0x40;
    f->phase = 3;
    frame(f);
    frame(f);
    check(27, fade_frames == 25 && cleared_calls == 1 && (f->flags & 1));

    // 13. mort : éclatement, son, butin, fin
    ((Fn)e->vt[2 + 71])(e);
    long p_dead = e->phase;
    frame(e);
    check(28, p_dead == 14 && breakup_calls == 1 && breakup_table != 0 && last_se == EXT154B_SE_GEE + 0
             && defeated_calls == 1 && (e->flags & 1));

    // 14. rendu (visible : ombre, dessin) et mode édition (textes)
    e->type_flags = 0x1000000;
    e->phase = 3;
    e->glow_material = 0x12345678;
    ((Fn)e->vt[2 + 2])(e);
    long d1 = draws, s1 = shadow_calls;
    e->type_flags |= 0x400000;
    ((Fn)e->vt[2 + 2])(e);
    ((Fn)e->vt[2 + 120])(e);
    check(29, node4_plist[2] == 0x5678 && node4_plist[3] == 0x1234 && d1 == 1 && s1 == 1 && draws == 1 && e->node_pos[0].y == e->center.y && prints == 4
             && shadow_calls == 2);

    // 15. libération
    ext154b_gee_release_assets();
    check(30, table_dtor_calls == 1 && bml_released == 2 && ext154b_gee_create(rec_in_low) == 0);
    return nres;
}

}
