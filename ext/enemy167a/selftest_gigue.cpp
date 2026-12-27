// Phase 167, lot A (docs/dc/277-gi-gue.md) : essai de gigue.cpp et bp167a.cpp sous qemu-sh4, sans le jeu.
// tools/dc/enemy167a.py --selftest compile ce fichier avec eux (mwshc), les lie à 0x10001000 et lance le tout
// sous qemu-sh4 (mode utilisateur), deux fois : avec une fausse table GC (combat et particules), puis avec
// SELFTEST_DC (sans table : replis DC). Les fonctions du jeu sont des bouchons : ceux de ce fichier imitent le
// jeu (avance de motion et fondu de 5 images d'après TObjMotion DC prouvé) ou notent leurs arguments ; les autres
// ne font rien. Pas dans le manifeste.
// @cases 48
// @flags -O4
#include "include/enemy167a.h"
#include "include/gigue.h"

extern "C" {

// ---- globales du jeu ---------------------------------------------------------------------------
struct THeap { long f; };
static THeap heap0;
THeap *obj_heap = &heap0;
static long tl4, tl7;
void *tl_04 = &tl4, *tl_07 = &tl7;
float _nj_unit_matrix_[16];
unsigned long _nj_control_3d_flag_ = 0x401;
unsigned long saved_nj_control_3d_flag;
unsigned long local_slot = 0;
Gigue *entity_list[16];
long num_players, num_enemies;
void *TObjEnemyCustom_vtable[2 + 89];
void *TObjColli_vtable[2 + 15];
void *TObjMotion_vtable[2 + 15];
unsigned long difficulty = 0;

// valeurs d'essai (pas celles du disque) : [stats 9, attaque 12, résistances 8, mouvement 12] x 4
#define F(x) (x)
#define ROW(hp, range, f0, f1, f2, f3, f4, f5, i0, i1) \
    hp, 0, 0, 0, 0x41200000, 0, 0, 0, 0, \
    0, 0, range, 0x3000, 0, 0, 0, 0, 0, 0, 0, 0, \
    0, 0, 0, 0, 0, 0, 0, 0, \
    f0, f1, f2, f3, f4, f5, i0, i1, 4, 2, 0, 0
static unsigned long table[4 * 41] = {
    // portée 300, vol 5, missile 5, tir 7, accélération 3, pas -0,5, confusion 0,25
    ROW(100, 0x43960000, 0x40A00000, 0x40A00000, 0x40E00000, 0x40400000, 0xBF000000, 0x3E800000, 399, 180),
    ROW(200, 0x43960000, 0x40A00000, 0x40A00000, 0x40E00000, 0x40400000, 0xBF000000, 0x3E800000, 399, 180),
    ROW(300, 0x43960000, 0x40A00000, 0x40A00000, 0x40E00000, 0x40400000, 0xBF000000, 0x3E800000, 399, 180),
    ROW(400, 0x43960000, 0x41300000, 0x40A00000, 0x40E00000, 0x40400000, 0xBF000000, 0x3E800000, 3310, 1250),
};
#ifdef SELFTEST_DC
extern const unsigned long *const ext167a_bp_table = 0;
extern const unsigned long *const ext167a_particle_table = 0;
#else
static unsigned long particles[6 * 38];
extern const unsigned long *const ext167a_bp_table = table;
extern const unsigned long *const ext167a_particle_table = particles;
#endif

void stub_generic(void) {}

// ---- état des bouchons -------------------------------------------------------------------------
static char pool[0x18000];
static unsigned long pool_used;
static const BmlDesc167a *bml_desc;
static long bml_fail, bml_released;
static long objs[3];
static BmlEntry entries[3];
static MotionEntry motions[9];
// images des motions du BML converti (mesurées par l'outil de conversion)
static const short frames_of[9] = { 12, 16, 32, 24, 28, 20, 5, 5, 5 };
static long bp_idx[8], bp_n;
static long breakup_calls, breakup_dtor, exp_calls, cleared_calls;
static void *table_vt[3];
static long fade_in = 1, fade_active = 1, fade_draws, cam_begin, cam_end, cam_near;
static void *fade_vt[2 + 9], *cam_vt[2 + 9];
static long last_se, se_n[12], se_rocket;
static long emit_n, once_n, last_kind, set_entry_n, suppress_n, set_pos_n;
static const void *last_entry;
static Ang3 last_rot;
static long emitter_obj[8][16];
static long zarua, jelin, tech_level;
static long explosion_n;
static float explosion_size;
static Vec3f explosion_at;
static float g_rand = 0.5f;
static long g_wall, g_box, g_water, g_paralysis, edit;
static float g_near = 1.0e9f;                    // distance du joueur le plus proche, pour la détection
static long miss_n, base_hits, quake_n, lock_n, radar_n, draws, easy, shadows, motion_draws, obj_draws, freed;
static float shadow_size;
static long view = 1;
static GigueCsnOut wall_out, floor_out;
static GigueCsnHit wall_hit, floor_hit;
static Gigue player;
static void *player_vt[2 + 89];
static long recv_n, recv_kind[8];
static float recv_power[8];
static void *recv_from;
static GigueSphere player_sphere;
static Gigue *enemy;

static void *bump(unsigned long n) {
    void *p = pool + pool_used;
    pool_used += (n + 31) & ~31;
    for (unsigned long i = 0; i < n; i++)
        ((char *)p)[i] = 0;
    return p;
}
static float root(float x) {
    if (x <= 0.0f)
        return 0.0f;
    float r = x > 1.0f ? x : 1.0f;
    for (long i = 0; i < 30; i++)
        r = 0.5f * (r + x / r);
    return r;
}
float fabsf(float x) { return x < 0.0f ? -x : x; }
static float sine(float a) {                     // radians dans [-pi, pi]
    float s = 0.0f, t = a;
    for (long k = 1; k < 20; k += 2) {
        s += t;
        t *= -a * a / (float)((k + 1) * (k + 2));
    }
    return s;
}
float njSin(long a) { return sine((float)(short)a * 6.2831853f / 65536.0f); }
float njCos(long a) { return njSin(a + 0x4000); }
float atan2f(float y, float x) {                 // par dichotomie sur le cercle : assez pour les angles
    float n = root(x * x + y * y), lo = 0.0f, hi = 3.1415927f;
    if (n == 0.0f)
        return 0.0f;
    float c = x / n;
    for (long i = 0; i < 26; i++) {
        float m = (lo + hi) * 0.5f;
        if (sine(1.5707963f - m) > c)
            lo = m;
        else
            hi = m;
    }
    return y < 0.0f ? -lo : lo;
}

void *THeap_heap_alloc(THeap *h, unsigned long n) { return bump(n); }
void THeap_heap_free(THeap *h, void *p) { freed++; }
// le vrai constructeur laisse la phase telle que le tas l'a gardée : ici celle d'un Gi Gue mort (doc 583)
void *TObjEnemyCustom_ctor(void *o, void *parent, unsigned short a, long b) {
    ((Gigue *)o)->phase = 5;
    return o;
}
void *syMalloc_wrap(unsigned long n) { return bump(n); }
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c) {
    BinModel *bm = (BinModel *)m;
    bml_desc = (const BmlDesc167a *)desc;
    if (bml_fail)
        return;
    for (long i = 0; i < 3; i++) {
        entries[i].object = (NjObject *)&objs[i];
        entries[i].texlist = &entries[i];
    }
    for (long i = 0; i < 9; i++)
        motions[i].motion = &motions[i];
    bm->entry = entries;
    bm->motion = motions;
}
void TBinModel_release(void *m, long a) { bml_released++; }
static void *table_dtor(void *t, short del) { breakup_dtor++; return t; }
void node_point_table_init(void *t, NjObject *o) { ((void ***)t)[2] = table_vt; }
void *battle_param_get_stats(long k) { bp_idx[bp_n++ & 7] = k; return table; }
void *battle_param_get_attack_data(long k) { bp_idx[bp_n++ & 7] = k; return table + 9; }
void *battle_param_get_resist_data(long k) { bp_idx[bp_n++ & 7] = k; return table + 21; }
void *battle_param_get_movement_data(long k) { bp_idx[bp_n++ & 7] = k; return table + 29; }

static long f_in(GigueFade *f) { return fade_in; }
static long f_active(GigueFade *f) { return fade_active; }
static void f_draw(GigueFade *f) { fade_draws++; }
static void c_begin(GigueFade *f) { cam_begin++; }
static void c_end(GigueFade *f) { cam_end++; }
void *TMaterialFadeAdditive_ctor(GigueFade *f) { f->vt = fade_vt; return f; }
void *TMaterialFadeAlpha_ctor(GigueFade *f) { f->vt = cam_vt; return f; }
long camera_fade_check(GigueFade *f, Vec3f *p) { return cam_near; }

// motion : même suite que TObjMotion::advance_motion DC (decomp/tests/mwshc/units/TObjMotion.cpp)
struct Anim {                        // champs communs au Gi Gue et à la barrière
    char _pad_0000[0xE8];
    unsigned long ctrl; long flags; short index, loaded; long f_00F4; float frame, count, speed, def;
    char _pad_0108[8]; GigueMotionDef *table; MotionEntry *list; char _pad_0118[0x14]; short mode, pending;
};
void TObjMotion_set_motion(void *o, short i) {
    Anim *a = (Anim *)o;
    a->index = a->loaded = i;
    a->speed = a->table[i].speed;
    a->mode = a->table[i].mode;
    a->count = (float)frames_of[a->table[i].bml];
    a->frame = 0.0f;
    a->flags = a->table[i].flags;
    a->def = 0.2f;
}
static void change_motion(Anim *a, short i) {
    a->ctrl &= ~0x10;
    a->flags = a->table[i].flags;
    a->mode = 4;
    a->pending = a->table[i].mode;
    a->frame = 0.0f;
    a->count = (float)frames_of[a->table[i].bml];
    a->speed = a->def;
    a->loaded = i;
}
void TObjMotion_advance_motion(void *o) {
    Anim *a = (Anim *)o;
    a->frame += a->speed;
    float last = a->count - 1.0f;
    a->ctrl &= ~0x2A;
    if (a->index != a->loaded)
        change_motion(a, a->index);
    switch (a->mode) {
    case 1:
        if (a->frame >= a->count)
            a->frame -= a->count;
        break;
    case 2:
        if (a->frame >= last) {
            a->index = a->table[a->index].next;
            change_motion(a, a->index);
        }
        break;
    case 3:
        if (a->frame >= last) {
            a->mode = 5;
            a->frame -= a->speed;
            a->speed = 0.0f;
            a->ctrl |= 0x30;
        }
        break;
    case 4:
        if (a->frame >= 1.0f) {
            a->frame = 0.0f;
            a->speed = a->table[a->index].speed;
            a->mode = a->pending;
        }
        break;
    }
}
long TObjMotion_frame_reached(void *o, float f) {
    Anim *a = (Anim *)o;
    return a->frame >= f && a->frame < f + a->speed;
}

// matrices : une rotation Y et X
static long mat_y;
void njPushMatrix(void *m) { mat_y = 0; }
void njRotateY(void *m, long a) { mat_y += a; }
void njCalcPoint(void *m, Vec3f *v, Vec3f *out) {
    float s = njSin(mat_y), c = njCos(mat_y), x = v->x, z = v->z;
    out->x = x * c + z * s;
    out->y = v->y;
    out->z = z * c - x * s;
}
void njAddVector(Vec3f *a, Vec3f *b) { a->x += b->x; a->y += b->y; a->z += b->z; }
void njSubVector(Vec3f *a, Vec3f *b) { a->x -= b->x; a->y -= b->y; a->z -= b->z; }
float njScalor(Vec3f *v) { return root(v->x * v->x + v->y * v->y + v->z * v->z); }
float vec3_dist_sq(Vec3f *a, Vec3f *b) {
    float x = a->x - b->x, y = a->y - b->y, z = a->z - b->z;
    return x * x + y * y + z * z;
}
float vec3_dist_sq_xz_8C03F3E4(Vec3f *a, Vec3f *b) {
    float x = a->x - b->x, z = a->z - b->z;
    return x * x + z * z;
}
float vec3_dist_xz(Vec3f *a, Vec3f *b) { return root(vec3_dist_sq_xz_8C03F3E4(a, b)); }
void vec3_set_length(Vec3f *v, float len) {
    float n = njScalor(v);
    if (n > 0.0f) {
        v->x *= len / n;
        v->y *= len / n;
        v->z *= len / n;
    }
}
long angle_diff_abs(long a, long b) {
    long d = (short)(a - b);
    return d < 0 ? -d : d;
}

// ennemi
static void is_frame_stub(void) {}
static long on_frame(void *e, long n) { return 1; }
static long in_view3(void *e, float a, float b, float c) { return view; }
static void get_node(Gigue *e, long n, Vec3f *out) {
    *out = e->pos;
    out->y += e->hover + (n == 0x2A ? 30.0f : n == 0x16 ? 20.0f : 0.0f);
}
void TObjEnemy_call_init_from_enemy_entry(void *o, void *rec) {
    Gigue *e = (Gigue *)o;
    float *r = (float *)rec;
    e->pos.x = r[0];
    e->pos.y = r[1];
    e->pos.z = r[2];
    e->spawn = e->pos;
    e->param1 = r[3];
    e->param2 = r[4];
    e->param3 = r[5];
    e->param4 = r[6];
    e->param5 = r[7];
    e->param6 = 7;
    e->entity_id = 0x1010;
}
GigueSphere *entity_alloc_collision_spheres(void *o, GigueSphere *s, long n) {
    GigueColli *e = (GigueColli *)o;
    e->spheres = (GigueSphere *)bump(sizeof(GigueSphere) * n);
    for (long i = 0; i < n; i++)
        e->spheres[i] = s[i];
    return e->spheres;
}
void TObjEnemy_set_battle_params(void *o, void *s, void *a, void *r) {
    Gigue *e = (Gigue *)o;
    e->stats = (GigueStats *)s;
    e->hp_max = (short)*(unsigned long *)s;
    e->tp_max = 0;
}
long enemy_acquire_target_player(void *o, float r) {
    Gigue *e = (Gigue *)o;
    e->target_id = g_near <= r ? 0 : 0xFFFF;
    e->target = g_near <= r ? &player : 0;
    return g_near <= r;
}
unsigned short entity_find_nearest_player_in_view(void *e, void *out, float r) { return g_near <= r ? 0 : 0xFFFF; }
void *get_entity_by_id(unsigned short id) { return id == 0 ? &player : id == 0x1010 ? enemy : 0; }
void *get_player_by_id(long id) { return id == 0 ? &player : 0; }
void entity_set_xz_velocity_toward(void *o, Vec3f from, Vec3f to, float speed) {
    Gigue *e = (Gigue *)o;
    Vec3f d;
    d.x = to.x - from.x;
    d.y = 0.0f;
    d.z = to.z - from.z;
    vec3_set_length(&d, speed);
    e->vel = d;
}
float entity_rand_float(void *e) { return g_rand; }
long entity_is_alive(void *e) { return 1; }
GigueSphere *entity_spheres_collide(void *a, void *b, float d2) { return g_box ? &player_sphere : 0; }
GigueCsnHit *csnVector(Vec3f *a, Vec3f *b, long mask) {
    if (g_wall == 2 || (g_wall == 1 && mask == 0x100)) {   // 2 : décor partout ; 1 : mur du missile
        wall_out.point = *b;
        wall_hit.hit = 1;
        wall_hit.out = &wall_out;
        return &wall_hit;
    }
    return 0;
}
GigueCsnHit *csnVectorUnder(Vec3f *p, void *cells, unsigned long mask) {
    floor_out.mask = g_water ? 4 : 1;                 // attribut du sol (CsnHitOut +0x18) ; le mot 0 vaut 1
    floor_hit.hit = 1;
    floor_hit.out = &floor_out;
    return &floor_hit;
}
void camera_quake(long k) { quake_n++; }
long is_edit_mode(void) { return edit; }
void LockOn_offer_object_as_target(void *o) { lock_n++; }
void radar_add_marker(Vec3f *p, long c, long a, long b) { radar_n++; }
static void se(long id) {
    last_se = id;
    if (id >= EXT167A_SE_GIGUE && id < EXT167A_SE_GIGUE + 10)
        se_n[id - EXT167A_SE_GIGUE]++;
    if (id == 0x20000)
        se_rocket++;
}
void snd_play_se_at_pos(long id, Vec3f *p, long a, long b) { se(id); }
void snd_play_se_for_owner(long id, void *o, Vec3f *p, long a, long b) { se(id); }
void *TParticleCtrl_spawn_once(Vec3f *p, long kind) { once_n++; last_kind = kind; return emitter_obj[0]; }
void *TParticleCtrl_spawn_emitter_rot_flags(Vec3f *p, Ang3 *a, long kind, long flags) {
    last_kind = kind;
    return emitter_obj[1 + (emit_n++ & 3)];
}
void TParticleCtrl_set_entry(void *c, const void *entry) { set_entry_n++; last_entry = entry; }
void TParticleCtrl_set_rotation(void *c, Ang3 *a) { last_rot = *a; }
void TParticleCtrl_set_position(void *c, Vec3f *p) { set_pos_n++; }
void TParticleCtrl_suppress_emission(void *c) { suppress_n++; }
void TTecZarua_create(void *e, Vec3f *a, Vec3f *b, long level) { zarua++; tech_level = level; }
void TTecJelin_create(void *e, Vec3f *a, Vec3f *b, long level) { jelin++; }
void *TTecRaFoieExplosion_ctor(void *o, Vec3f *p, unsigned long tier, void *parent, float size) {
    explosion_n++;
    explosion_size = size;
    explosion_at = *p;
    return o;
}
void TBreakUpMdl_create(void *t, void *params, void *texlist, Vec3f *p, long a) { breakup_calls++; }
void enemy_award_exp_and_request_drop(void *e) { exp_calls++; }
void entity_send_set_entry_cleared(void *e) { cleared_calls++; }
void TObjAction_show_miss_text(void *e, Vec3f *p) { miss_n++; }
float TObjAction_take_physical_damage(void *e, void *src, float k) { base_hits++; return 12.0f; }
float TObjAction_receive_attack(void *e, void *src, GigueHit h, GigueSphere *s) { base_hits++; return h.power; }
float TObjAction_receive_player_attack(void *e, void *src, GigueSphere *s) { base_hits++; return 14.0f; }
long TObjAction_update_paralysis(void *e) { return g_paralysis; }
void entity_draw_simple_motion(void *e) { draws++; }
void entity_draw_easy_motion(void *e) { easy++; }
void entity_draw_ground_shadow(void *e, Vec3f *s) { shadows++; shadow_size = s->x; }
void njCnkSimpleDrawMotion(NjObject *o, void *m, float f) { motion_draws += (void *)o == &objs[1] && m == &motions[5]; }
void njCnkSimpleDrawObject(NjObject *o) { obj_draws++; }
static float p_recv(void *t, void *src, GigueHit h, GigueSphere *s) {
    recv_kind[recv_n & 7] = h.kind;
    recv_power[recv_n++ & 7] = h.power;
    recv_from = src;
    return h.power;
}

static unsigned long *res;
static long nres;
static void check(long id, long ok) { res[nres++] = (unsigned long)(id << 1 | (ok ? 1 : 0)); }
static long same(const char *a, const char *b) {
    while (*a && *a == *b) {
        a++;
        b++;
    }
    return *a == *b;
}
typedef void (*Fn)(void *);
typedef void *(*Dtor)(void *, short);
typedef float (*Hit1)(void *, void *, float);
typedef float (*Hit2)(void *, void *, GigueHit, GigueSphere *);
typedef float (*Hit3)(void *, void *, GigueSphere *);
static void frame(void *e) { ((Fn)(*(void ***)((char *)e + 0x18))[2 + 1])(e); }
static void frames(void *e, long n) { for (long i = 0; i < n; i++) frame(e); }
static long until(Gigue *e, long phase, long max) {       // images jusqu'à la phase voulue, -1 sinon
    for (long i = 0; i < max; i++) {
        if (e->phase == phase)
            return i;
        frame(e);
    }
    return -1;
}
static Gigue *make(float *rec) {
    enemy = 0;
    Gigue *e = (Gigue *)ext167a_gigue_create(rec);
    enemy = e;
    entity_list[0] = &player;
    entity_list[1] = e;
    num_players = 1;
    num_enemies = 1;
    return e;
}
static void place(float x, float z) {                     // joueur et sa distance à l'origine
    player.pos.x = x;
    player.pos.y = 0.0f;
    player.pos.z = z;
    player.center = player.pos;
    player.center.y = 8.0f;
    g_near = root(x * x + z * z);
}
static void clear_counts(void) {
    for (long i = 0; i < 12; i++)
        se_n[i] = 0;
    se_rocket = once_n = emit_n = set_entry_n = suppress_n = recv_n = quake_n = 0;
}

long selftest_main(unsigned long *out) {
    long i, n;
    res = out;
    for (i = 0; i < 2 + 89; i++)
        TObjEnemyCustom_vtable[i] = player_vt[i] = (void *)is_frame_stub;
    TObjEnemyCustom_vtable[2 + 12] = (void *)in_view3;
    TObjEnemyCustom_vtable[2 + 20] = (void *)on_frame;
    TObjEnemyCustom_vtable[2 + 76] = (void *)get_node;
    player_vt[2 + 25] = (void *)p_recv;
    for (i = 0; i < 2 + 15; i++)
        TObjColli_vtable[i] = TObjMotion_vtable[i] = (void *)stub_generic;
    TObjMotion_vtable[2 + 12] = (void *)in_view3;
    table_vt[2] = (void *)table_dtor;
    for (i = 0; i < 2 + 9; i++)
        fade_vt[i] = cam_vt[i] = (void *)stub_generic;
    fade_vt[2 + 5] = (void *)f_in;
    fade_vt[2 + 6] = fade_vt[2 + 7] = (void *)f_draw;
    fade_vt[2 + 8] = (void *)f_active;
    cam_vt[2 + 6] = (void *)c_begin;
    cam_vt[2 + 7] = (void *)c_end;
    player.vt = player_vt;

    // ---- chargement
    float rec[16];                                        // x, y, z, param1..5 ; param7 (+0x3E) nul
    for (i = 0; i < 16; i++)
        rec[i] = 0.0f;
    rec[4] = 50.0f;
    bml_fail = 1;
    ext167a_gigue_load_assets();
    check(1, bml_released == 1 && ext167a_gigue_create(rec) == 0);
    bml_fail = 0;
    ext167a_gigue_load_assets();
    check(2, same(bml_desc->file, "zone167a_gigue.bml") && bml_desc->model_count == 3 && bml_desc->motion_count == 9
             && same(bml_desc->models[2], "gi_gue_barrier.nj") && same(bml_desc->motions[8], "redu_redu_barrier.njm"));
#ifdef SELFTEST_DC
    check(3, bp_n == 4 && bp_idx[0] == 0x1A && bp_idx[1] == 0x1A && bp_idx[2] == 0x1A && bp_idx[3] == 0x1A);
#else
    Bp167a bp;                                            // difficulté 3, puis hors bornes : 0
    difficulty = 3;
    ext167a_bp_get(&bp);
    long ok = bp.stats == table + 3 * 41 && bp.move == table + 3 * 41 + 29;
    difficulty = 9;
    ext167a_bp_get(&bp);
    difficulty = 0;
    check(3, bp_n == 0 && ok && bp.stats == table && bp.attack == table + 9 && bp.resist == table + 21);
#endif

    // ---- création au sol, apparition
    place(1000.0f, 0.0f);
    Gigue *e = make(rec);
    check(4, sizeof(Gigue) == 0x474 && sizeof(GigueShot) == 0x128 && sizeof(GigueMissile) == 0x124
             && sizeof(GigueBarrier) == 0x140 && e && e->size == 0x474 && e->hp == 100 && e->hp_max == 100
             && e->param6 == 0 && e->model == (NjObject *)&objs[0]);
    check(5, e->view_range == 300.0f && e->view_angle == 0x3000 && e->barrier_frames == 60 && e->barrier_chance == 0.5f
             && e->tech_chance == 0.5f && e->start_height == 150.0f && e->center.y == 5.0f && (e->attribute & 1)
             && e->spheres[0].flags == 0x10001 && e->spheres[1].flags == 0x14000002);
    check(6, e->vt[2 + 88] == (void *)is_frame_stub && e->vt[2 + 24] != e->vt[2 + 25]
             && same(((const char *(*)(void *))e->vt[2 + 13])(e), "Gi Gue") && e->requested_phase == 7 && (e->custom & 1));
    fade_in = 0;
    frames(e, 10);
    long p7 = e->phase;
    long hidden = e->entity_flags & 0x4000000;
    fade_in = 1;
    frame(e);
    check(7, p7 == 7 && hidden && e->phase == 0 && !(e->custom & 5) && !(e->entity_flags & 0x4000000) && se_n[0] == 1);

    // ---- repos : ronde de 150 images, pause de 90 ; sphère et centre
    frames(e, 150);
    n = e->ai_state;
    long m0 = e->motion_index;
    frames(e, 90);
    check(8, n == 2 && m0 == 0 && e->phase == 0 && e->ai_state == 0 && lock_n > 0 && radar_n == lock_n);
    check(9, e->center.y == 15.0f && e->spheres[0].local.y == 25.0f && (e->spheres[0].flags & 6) == 2);

    // ---- joueur vu : recherche, puis série de tirs
    place(0.0f, 120.0f);
    e->angle_y = 0x2000;                                  // joueur hors du secteur (angle 0x3000 / 2)
    frame(e);
    frame(e);
    n = e->phase;
    long a0 = e->angle_y;
    frame(e);
    check(10, n == 1 && e->phase == 1 && a0 == 0x2000 + 2 * 0x180 && e->angle_y == a0 + 0x180 && e->target == &player
              && e->motion_index == 1);
    e->angle_y = 0;
    e->attack_count = 0;
    frames(e, 2);
    check(11, e->phase == 9 && e->attack_count == 1 && e->motion_index == 3 && e->target_count == 1 && e->targets[0] == 0
              && e->timer <= 20);
    clear_counts();
    g_rand = 0.9f;                                        // ni confusion, ni barrière
    unsigned long before = pool_used;
    long shots = 0;
    GigueShot *s = 0;
    for (i = 0; i < 70 && e->ai_state != 4; i++) {
        before = pool_used;
        frame(e);
        if (pool_used > before) {
            shots++;
            if (s == 0)
                s = (GigueShot *)(pool + before);
        }
    }
    // le fondu de motion (5 images) mange le premier essai : deux tirs partent sur trois quand i4 < 21
    check(12, shots == 2 && e->shot_count == 3 && e->ai_state == 4 && emit_n == 4 && se_n[5] > 0);
    check(13, s && s->target_id == 0 && s->shooter_id == 0x1010 && s->special == 0 && s->timer == 0 && s->accel == 6.0f
              && s->dir.x > 4.9f && s->dir.x < 5.0f && s->dir.z > 4.9f && s->dir.z < 5.0f && s->pos.y == 20.0f);
#ifdef SELFTEST_DC
    check(14, set_entry_n == 0 && last_kind == 0xF4);
#else
    check(14, set_entry_n == 4 && last_entry == particles + 38 && last_kind == 0xF4);
#endif

    // ---- tir guidé : départ, guidage, coup simple, secousse du joueur local
    clear_counts();
    frame(s);
    long started = s->state == 1 && se_n[5] == 1;
    for (i = 0; i < 90 && !(s->base.flags & 1); i++)
        frame(s);
    check(15, started && i > 10 && i < 40 && recv_n == 1 && recv_kind[0] == 1 && recv_power[0] == 180.0f && recv_from == e);
    check(16, quake_n == 1 && e->quake_cooldown == 30 && last_kind == 0x8E);
    // coup spécial : confusion ; délai : émission retenue
    s->base.flags = 0;
    s->state = 0;
    s->timer = 3;
    s->accel = 6.0f;                                      // l'accélération baisse de 0,5 par image
    s->special = 1;
    clear_counts();
    frames(s, 2);
    long held = suppress_n == 4 && s->state == 0;
    for (i = 0; i < 90 && !(s->base.flags & 1); i++)
        frame(s);
    check(17, held && recv_n == 2 && recv_kind[1] == 0x12 && recv_power[1] == 180.0f && quake_n == 0);
    // décor, puis 90 images sans cible
    s->base.flags = 0;
    s->state = 1;
    s->timer = 0;
    g_wall = 2;
    frame(s);
    long wall = s->base.flags & 1;
    g_wall = 0;
    s->base.flags = 0;
    s->timer = 0;
    s->target_id = 0x2222;
    frames(s, 89);
    n = s->base.flags & 1;
    frame(s);
    check(18, wall && !n && (s->base.flags & 1));
    freed = 0;
    ((Dtor)s->base.vt[2])(s, 1);
    check(19, freed == 1 && s->trail[0] == 0 && s->trail[1] == 0);

    // ---- fin de série : errance de 45 images, puis barrière (tirage sous param4 + 0,5)
    g_rand = 0.4f;
    clear_counts();
    n = until(e, 12, 60);
    check(20, n >= 44 && n <= 46);
    before = pool_used;
    frames(e, 3);
    GigueBarrier *b = (GigueBarrier *)(pool + before);
    check(21, pool_used > before && b->base.size == 0x140 && (e->custom & 0x80000) && b->frames == 60 && b->owner_id == 0x1010
              && b->base.model == (NjObject *)&objs[2] && e->ai_state == 2);
    e->angle_y = 0x1234;
    frames(b, 3);
    long st0 = b->state;
    frame(b);
    check(22, st0 == 0 && b->state == 1 && b->motion_index == 1 && se_n[9] == 1 && b->base.angle_y == 0x1234
              && b->base.pos.y == 0.0f);
    // coups arrêtés : MISS, riposte au missile, une fois par slot
    GigueHit hit;
    hit.kind = 0;
    hit.power = 50.0f;
    float r1 = ((Hit1)e->vt[2 + 24])(e, &player, 1.0f);
    float r2 = ((Hit2)e->vt[2 + 25])(e, &player, hit, 0);
    float r3 = ((Hit3)e->vt[2 + 26])(e, &player, 0);
    check(23, r1 == 0.0f && r2 == 0.0f && r3 == 0.0f && miss_n == 3 && base_hits == 0 && e->requested_phase == 10);
    player_sphere = e->spheres[0];
    e->target_id = 0;
    e->angle_y = 0;
    frame(e);
    frame(b);
    long closing = b->state == 2 && b->motion_index == 2;
    for (i = 0; i < 40 && !(b->base.flags & 1); i++)
        frame(b);
    ((Dtor)b->base.vt[2])(b, 1);
    check(24, e->phase == 10 && closing && i > 3 && i < 20 && !(e->custom & 0x80000));
    r1 = ((Hit1)e->vt[2 + 24])(e, &player, 1.0f);
    r2 = ((Hit2)e->vt[2 + 25])(e, &player, hit, 0);
    r3 = ((Hit3)e->vt[2 + 26])(e, &player, 0);
    check(25, r1 == 12.0f && r2 == 50.0f && r3 == 14.0f && base_hits == 3);

    // ---- missile : part à la 40e image, en ligne droite vers le centre visé
    clear_counts();
    g_rand = 0.9f;
    before = pool_used;
    for (i = 0; i < 60 && pool_used == before && e->phase == 10; i++)
        frame(e);
    GigueMissile *m = (GigueMissile *)(pool + before);
    check(26, pool_used > before && i == 40 && m->base.size == 0x124 && m->power == 399.0f && m->speed == 5.0f && m->tip.y == 30.0f
              && m->dir.z > 0.9f && m->dir.y < 0.0f && se_n[7] == 1 && se_n[6] > 0 && se_rocket == 1 && last_rot.x == 0x4000
              && m->base.spheres && m->base.spheres->shape == 1);
    n = until(e, 0, 3);
    check(27, n > 0);                                     // fin de minuterie : repos (tirage 0,9)
    frames(m, 10);
    check(28, m->travelled == 50.0f && m->tip.z > 48.0f && m->tip.z < 50.0f && m->frame == 10.0f && !(m->base.flags & 1));
    ((Fn)m->base.vt[2 + 2])(m);
    g_box = 1;
    clear_counts();
    player.entity_flags = 0;
    frame(m);
    check(29, motion_draws == 1 && (m->base.flags & 1) && explosion_n == 1 && explosion_size == 40.0f
              && explosion_at.z == 120.0f && recv_n == 1 && recv_kind[0] == 0 && recv_power[0] == 399.0f
              && (player.entity_flags & 0x600) == 0x600 && se_n[8] == 1);
    g_box = 0;
    player.entity_flags = 0;
    // décor : explose sur place, joueur trop loin
    m->base.flags = 0;
    m->tip.z = 10.0f;
    g_wall = 1;
    clear_counts();
    frame(m);
    g_wall = 0;
    check(30, (m->base.flags & 1) && explosion_n == 2 && recv_n == 0);
    m->base.flags = 0;
    for (i = 0; i < 300 && !(m->base.flags & 1); i++)
        frame(m);
    ((Dtor)m->base.vt[2])(m, 1);
    check(31, i > 180 && i < 202);                        // portée 1000

    // ---- troisième vue de la cible : vol d'approche
    e->phase = 1;
    e->requested_phase = 1;
    e->ai_state = 1;
    e->attack_count = 2;
    e->angle_y = 0;
    e->target_id = 0;
    place(0.0f, 120.0f);
    frame(e);
    check(32, e->requested_phase == 13 && e->attack_count == 0);
    clear_counts();
    frames(e, 61);
    check(33, e->phase == 13 && e->ai_state == 2 && (e->entity_flags & 0x1000000) && se_n[3] == 1 && e->motion_index == 1);
    e->fly_point.x = 60.0f;
    e->fly_point.z = 0.0f;
    frames(e, 23);
    check(34, e->ai_state == 3 && e->hover > 50.0f && e->hover < 51.0f && (e->spheres[0].flags & 6) == 4 && once_n > 0
              && se_n[1] == 23);
    ((Fn)e->vt[2 + 70])(e);                               // coup reçu en vol d'approche : pas de recul
    check(35, e->requested_phase == 13 && !(e->custom & 0x10000));
    frames(e, 12);
    long arrived = e->ai_state == 4 && e->pos.x > 49.0f;
    long solid = 0;
    for (i = 0; i < 60 && e->phase == 13; i++) {
        frame(e);
        solid |= e->spheres[1].flags & 1;
    }
    check(36, arrived && solid && e->phase == 0 && e->hover == 0.0f && !(e->spheres[1].flags & 1)
              && !(e->entity_flags & 0x1000000));
    e->pos.x = 0.0f;
    e->prev_pos = e->pos;

    // ---- joueur tout près : techniques (tirage sous param5 + 0,5), puis vol
    place(0.0f, 40.0f);
    g_rand = 0.3f;
    e->phase = 1;
    e->requested_phase = 1;
    e->ai_state = 1;
    e->angle_y = 0;
    clear_counts();
    until(e, 11, 3);
    n = until(e, 13, 60);
    check(37, n > 0 && zarua == 1 && jelin == 1 && tech_level == 4 && se_n[4] > 0);

    // ---- recul au sol, puis gros coup : riposte par les tirs
    e->phase = 0;
    e->requested_phase = 0;
    e->ai_state = 1;
    e->entity_flags = 0;
    e->hover = 0.0f;
    e->prev_hp = 100;
    e->hp = 90;
    place(1000.0f, 0.0f);
    ((Fn)e->vt[2 + 70])(e);
    check(38, e->requested_phase == 4 && e->target_phase == 4 && (e->custom & 0x10001) == 0x10001);
    frame(e);
    n = until(e, 0, 60);
    check(39, n > 15 && n < 45 && e->prev_hp == 90 && !(e->custom & 1));
    e->hp = 50;
    e->killer_id = 0;
    ((Fn)e->vt[2 + 70])(e);
    frame(e);
    for (i = 0; i < 60 && e->phase == 4; i++)
        frame(e);
    check(40, e->phase == 9 && e->target_id == 0 && e->prev_hp == 50);

    // ---- rendu : fondu d'apparition, ombre, caméra proche, trop loin
    ((Fn)e->vt[2 + 2])(e);
    long d1 = draws, s1 = shadows;
    float z1 = shadow_size;
    e->custom |= 4;
    cam_near = 1;
    view = 2;
    ((Fn)e->vt[2 + 2])(e);
    long d2 = fade_draws;
    fade_active = 0;
    ((Fn)e->vt[2 + 2])(e);
    e->custom &= ~4;
    view = 0;
    ((Fn)e->vt[2 + 2])(e);
    check(41, d1 == 1 && s1 == 1 && z1 == 5.0f && d2 == 2 && easy == 1 && shadows == 2 && cam_begin == 2 && cam_end == 3
              && _nj_control_3d_flag_ == 0x401);
    view = 1;
    edit = 1;
    ((Fn)e->vt[2 + 2])(e);
    n = e->phase_timer;
    frame(e);
    edit = 0;
    check(42, obj_draws == 1 && draws == 1);

    // ---- mort
    clear_counts();
    ((Fn)e->vt[2 + 71])(e);
    frame(e);
    check(43, breakup_calls == 1 && exp_calls == 1 && cleared_calls == 1 && se_n[2] == 1 && (e->flags & 1) && last_kind == 0xFC
              && once_n == 2);
    freed = 0;
    ((Dtor)e->vt[2])(e, 1);
    check(44, freed == 1);

    // ---- arrivée par le ciel : param1 = 1, hauteur param3 + 150
    rec[3] = 1.0f;
    rec[5] = 30.0f;
    g_rand = 0.9f;
    clear_counts();
    e = make(rec);
    n = e->requested_phase;
    frame(e);
    check(45, n == 14 && e->phase == 14 && e->hover > 177.0f && e->hover < 178.0f && !(e->custom & 0x40000)
              && (e->entity_flags & 0x1000000));
    n = until(e, 1, 200);
    check(46, n > 70 && n < 90 && e->hover == 0.0f && se_n[0] == 1 && se_n[1] >= n - 1);

    // ---- série de tirs : seul un joueur dans le demi-angle 0x1800 est visé
    place(0.0f, 120.0f);
    long cone = 1;
    for (i = 0; i < 2; i++) {
        e->phase = 9;
        e->requested_phase = 9;
        e->ai_state = 0;
        e->angle_y = i ? 0x1000 : 0x2000;
        frame(e);
        cone &= e->target_count == i && e->ai_state == i;
    }
    check(47, cone);

    // ---- paralysie pendant l'apparition, libération
    rec[3] = 0.0f;
    fade_in = 0;
    e = make(rec);
    frames(e, 3);
    long q0 = ((long (*)(void *))e->vt[2 + 45])(e);
    g_paralysis = 1;
    long q1 = ((long (*)(void *))e->vt[2 + 45])(e);
    ext167a_gigue_release_assets();
    check(48, q0 == 0 && q1 == 1 && e->requested_phase == 0 && breakup_dtor == 1 && bml_released == 2
              && ext167a_gigue_create(rec) == 0);
    return nres;
}

}
