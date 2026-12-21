// Phase 184, lot A (docs/dc/298-tour.md) : essai de delbiter.cpp sous qemu-sh4, sans le jeu.
// tools/dc/enemy184a.py --selftest compile ce fichier avec delbiter.cpp et bp184a.cpp (mwshc), les lie et lance le
// tout sous qemu-sh4 (mode utilisateur). Les fonctions du jeu sont remplacées par des bouchons : ceux de ce fichier
// imitent le jeu ou enregistrent leurs arguments ; les autres ne font rien.
// Ce qui est essayé : chargement, fichier absent, création et paramètres, les treize phases, charge, griffes,
// hurlement, rayon (vol, décor, objet, durée), électrisation, recul et ses suites, mort, rendu, libération.
// Ce qui ne l'est pas : le vrai décor, les vraies collisions, le vrai dessin, le son.
// Pas dans le manifeste : ce n'est pas une source de l'extension.
// @cases 47
// @flags -O4
#include "include/enemy184a.h"
#include "include/delbiter.h"

extern "C" {

// ---- globales du jeu ---------------------------------------------------------------------------
struct THeap { long f; };
static THeap heap0;
THeap *obj_heap = &heap0;
void *tl_04;
unsigned long difficulty = 0;
long num_players = 2;
BiterObj *entity_list[4];
BiterObj *collision_hit_list[16];
static unsigned long dc_ptcl[0x101 * EXT184A_PTCL_WORDS];
unsigned long *particle_entries = dc_ptcl;
unsigned long _nj_control_3d_flag_ = 0x401;
unsigned long saved_nj_control_3d_flag;
float online_view_far = 300.0f, online_view_near = 150.0f;
void *TObjEneDD_ST_vtable[2 + 110];
void *TObjEneDD_Damage_vtable[2 + 18];
extern const unsigned long *const ext184a_bp_table = 0;      // replis DC
extern const unsigned long *const ext184a_ptcl_table = 0;

void stub_generic(void) {}

// ---- état des bouchons -------------------------------------------------------------------------
static char pool[0x10000];
static unsigned long pool_used;
static long freed, heap_fail;
static const BmlDesc184a *bml_desc;
static long bml_fail, bml_released, uv_built, uv_freed, uv_scroll;
static long objs[1], lists[1];
static BmlEntry entries[1];
static MotionEntry motions[10];
static long bp_idx[8], bp_n, bp_ok, drop_rt, dark;
static BiterMove move0;
static char stats0[0x40], resist0[0x40];
static short attack0[0x20];
static void *fade_vt[2 + 9], *cam_vt[2 + 9];
static long fade_in, fade_out, fade_hidden, fade_shown, fade_begin, fade_end, cam_begin, fades_freed, near_cam, fade_away;
static long last_se, se_count, owner_se;
static const void *last_entry;
static long last_mode, ptcl_made, ptcl_set, last_flags;
static long last_ang[3];
static Vec3f last_ptcl_pos;
static long once_ids[4], once_n;
static float once_obj[0x68 / 4];
static float frame_at = -1.0f;                  // image atteinte (TObjMotion_frame_reached)
static long g_retarget, g_visible = 1, g_blocked, g_wall, g_decor, g_touch, g_object, g_confused, g_wall_see;
static float g_rand = 0.99f;
static long immob, untarget, target, spheres_off, defeated, dead_spots, cleared, probe_on, death_fx, immune;
static long draws, easy_draws, object_draws, shadow_calls, anims, set_player, node_rot, node_points;
static float scale;
static void (*node_cb)(void *);
static BiterSphere spheres_store[32];
static long sphere_n, spheres_freed;
static BiterPoly ground = { { 0.0f, -1.0f, 0.0f }, { 0.0f, 1.0f, 0.0f }, 0, 0 };
static BiterFloor floor0 = { 1, &ground };
static BiterObj player, player2;
static void *player_vt[2 + 30];
static long recv_n, recv_kind, rush_n;
static float recv_power, rush_force;
static long slash_hits, slash_flags, beam_hits, beam_flags;
static float slash_push, beam_power;
static Vec3f claw_pos;
static long list_data[8], lists_freed, damage_freed;
static long search_enemies, search_players;

static void *bump(unsigned long n) {
    void *p = pool + pool_used;
    pool_used += (n + 31) & ~31;
    if (pool_used > sizeof(pool))
        pool_used = 0;
    for (unsigned long i = 0; i < n; i++)
        ((char *)p)[i] = 0x5A;                    // mémoire sale : un champ oublié se voit
    return p;
}
static void zero(void *p, unsigned long a, unsigned long b) {
    for (; a < b; a++)
        ((char *)p)[a] = 0;
}
static float sq(float x) {
    if (x <= 0.0f)
        return 0.0f;
    float r = x > 1.0f ? x : 1.0f;
    for (long i = 0; i < 30; i++)
        r = 0.5f * (r + x / r);
    return r;
}

void *THeap_heap_alloc(THeap *h, unsigned long n) { return heap_fail ? 0 : bump(n); }
void THeap_heap_free(THeap *h, void *p) { freed++; }
void *syMalloc_wrap(unsigned long n) { return bump(n); }
void *TObjColli_ctor(void *o, void *parent) { zero(o, 0, 0xE4); return o; }
void *TObjEneDD_ST_ctor(void *o, void *parent) { zero(o, 0, 0x3DC); return o; }
void *entity_alloc_collision_spheres(void *o, BiterSphere *s, long n) {
    BiterObj *e = (BiterObj *)o;
    e->spheres = &spheres_store[sphere_n++ & 31];
    *e->spheres = *s;
    e->sphere_count = n;
    return e->spheres;
}
void entity_free_collision_spheres(void *e) { spheres_freed++; }
void TObjEnemy_setup_collision_spheres(void *e, BiterSphere *s, long n) { entity_alloc_collision_spheres(e, s, n); }
void *damage_ctor_spheres(void *o, void *parent, void *owner, BiterSphere *s, long n) {
    zero(o, 0, 0xE8);
    entity_alloc_collision_spheres(o, s, n);
    return o;
}
void *TObjEneDD_Damage_ctor(void *o, void *parent, void *owner) {
    static BiterSphere s;
    return damage_ctor_spheres(o, parent, owner, &s, 1);
}
void *TObjEneDD_Damage_dtor(void *o, short del) { damage_freed++; return o; }
void *bringer_rush_ctor(void *o, void *parent, void *src, void *t, float force) { rush_n++; rush_force = force; return o; }
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c) {
    BinModel *bm = (BinModel *)m;
    bml_desc = (const BmlDesc184a *)desc;
    bm->entry = 0;
    bm->motion = 0;
    if (bml_fail)
        return;
    entries[0].object = (NjObject *)objs;
    entries[0].texlist = (NjTexList *)lists;
    bm->entry = entries;
    bm->motion = motions;
}
void TBinModel_release(void *m, long a) { bml_released++; }
BiterUv *strip_uv_table_build(BiterUv *t, NjObject *o, long tex) { uv_built += o == (NjObject *)objs && tex == 0; return t; }
void *strip_uv_table_destroy(BiterUv *t, short del) { uv_freed++; return t; }
void strip_uv_scroll_from_base(BiterUv *t, short du, short dv) { uv_scroll = du; }
void *battle_param_get_stats(long k) { bp_idx[bp_n++ & 7] = k; return stats0; }
void *battle_param_get_attack_data(long k) { bp_idx[bp_n++ & 7] = k; return attack0; }
void *battle_param_get_resist_data(long k) { bp_idx[bp_n++ & 7] = k; return resist0; }
void *battle_param_get_movement_data(long k) { bp_idx[bp_n++ & 7] = k; return &move0; }

static void f_show(BiterFade *f) { fade_shown++; }
static void f_hide(BiterFade *f) { fade_hidden++; }
static long f_out(BiterFade *f) { return fade_out; }
static long f_in(BiterFade *f) { return fade_in; }
static void f_begin(BiterFade *f) { fade_begin++; }
static void f_end(BiterFade *f) { fade_end++; }
static void c_begin(BiterFade *f) { cam_begin++; }
void *color_fade_ctor(BiterFade *f) { f->vt = fade_vt; return f; }
void *color_fade_dtor(BiterFade *f, short del) { fades_freed++; return f; }
void enemy_fade_start_out(BiterFade *f) { fade_away++; }
void *TMaterialFadeAlpha_ctor(BiterFade *f) { f->vt = cam_vt; return f; }
void *TMaterialFadeAlpha_dtor(BiterFade *f, short del) { fades_freed++; return f; }
long camera_fade_check(BiterFade *f, Vec3f *p) { return near_cam; }

void *TParticleCtrl_ctor4(void *c, Vec3f *p, const long *ang, const void *entry, long mode, long delay, long limit,
                          long own, unsigned short flags) {
    zero(c, 0, 0x68);
    ptcl_made++;
    last_entry = entry;
    last_mode = mode;
    last_flags = flags;
    last_ptcl_pos = *p;
    for (long i = 0; i < 3; i++)
        last_ang[i] = ang[i];
    return c;
}
void *TParticleCtrl_spawn_once(Vec3f *p, long id) { once_ids[once_n++ & 3] = id; return once_obj; }
void TParticleCtrl_set_position(void *c, Vec3f *p) { ptcl_set++; last_ptcl_pos = *p; }
static int entry_is(long dc) { return last_entry == particle_entries + dc * EXT184A_PTCL_WORDS; }

// liste d'entiers
BiterList *int_list_init_capacity(BiterList *l, long n) { l->data = list_data; l->count = 0; l->capacity = n; return l; }
void *int_list_dtor_wrap(BiterList *l, short del) { lists_freed++; return l; }
void int_list_clear(BiterList *l) { l->count = 0; }
long int_list_add_unique(BiterList *l, long v) {
    for (long i = 0; i < l->count; i++)
        if (l->data[i] == v)
            return 0;
    l->data[l->count++] = v;
    return 1;
}

// machinerie d'état DC (TObjEnemy_set_phase 8C05A200, TObjEneDD_update_phase 8C05A188)
typedef void (*PhaseFn)(void *, long, long);
void TObjEnemy_set_phase(void *o, long p) {
    Biter *e = (Biter *)o;
    ((PhaseFn)e->vt[2 + 93])(e, e->phase, 5);
    ((PhaseFn)e->vt[2 + 93])(e, p, 4);
    e->phase = (short)p;
}
static void update_phase(Biter *e) {
    ((PhaseFn)e->vt[2 + 93])(e, e->phase, 3);
    ((PhaseFn)e->vt[2 + 93])(e, e->phase, 0);
}
static long dd_update(Biter *e) { return immob ? 4 : 0; }
static long view_ret = 1;
static long in_view(Biter *e, float a, float b) { return view_ret; }
static long in_view_online(Biter *e, float a, float b, float c) { return a == 150.0f && b == 300.0f ? view_ret : 0; }
static long is_confused(Biter *e) { return g_confused; }
static void v_untarget(Biter *e) { untarget++; }
static void v_target(Biter *e) { target++; }
static void v_spheres_off(Biter *e) { spheres_off++; }
void enemy_set_ai_state(void *o, long s) { ((Biter *)o)->flinch_return_phase = s; }
void TObjEnemy_clear_damage_state(void *e) { cleared++; }
void TObjEnemy_call_init_from_enemy_entry(void *o, void *rec) {
    Biter *e = (Biter *)o;
    float *r = (float *)rec;
    e->pos.x = e->spawn_pos.x = r[0];
    e->pos.y = e->spawn_pos.y = r[1];
    e->pos.z = e->spawn_pos.z = r[2];
    e->entry_param1 = r[3];
    e->entry_param2 = r[4];
    e->entry_param3 = r[5];
    e->entry_param4 = r[6];
    e->entry_param5 = r[7];
    e->entry_param6 = ((long *)rec)[8];
    e->entity_id = 0x1010;
}
void TObjEnemy_init_battle_params(void *o, void *s, void *a, void *r) {
    bp_ok = s == stats0 && a == attack0 && r == resist0;
    ((Biter *)o)->max_hp = ((Biter *)o)->current_hp = 1000;
}
void entity_set_attribute_dark(void *e) { dark++; }
void TObjEnemy_set_drop_rt_index(void *e, long i) { drop_rt = i; }

// collisions
void collision_hit_list_clear(void) {
    for (long i = 0; i < 16; i++)
        collision_hit_list[i] = 0;
}
void entity_collide_with_players(void *o) {
    BiterObj *e = (BiterObj *)o;
    e->spheres->flags &= ~0x900000;
    if (g_touch) {
        e->spheres->flags |= 0x100000;
        collision_hit_list[0] = &player2;         // joueur distant : ignoré
        collision_hit_list[1] = &player;
    }
}
void entity_collide_with_objects(void *o) {
    BiterObj *e = (BiterObj *)o;
    e->spheres->flags &= ~0x400000;
    if (g_object)
        e->spheres->flags |= 0x400000;
}
long attack_probe_hit_targets(void *p, BiterPush *u, BiterHit *h, BiterList *l) {
    beam_hits++;
    beam_flags = u->flags;
    beam_power = h->power;
    return 0;
}
long attack_probe_hit_targets2(void *p, BiterPush *u, BiterList *l) {
    slash_hits++;
    slash_push = u->push;
    slash_flags = u->flags;
    claw_pos = ((BiterObj *)p)->pos;
    return 0;
}

// cible
long TObjEneDD_ST_check_target_or_retarget(void *o, float r) {
    ((Biter *)o)->target_entity = g_retarget && r == 300.0f ? &player : 0;
    return g_retarget;
}
long TObjEneDD_ST_check_target_visible(void *o) { return g_visible; }
void TObjEneDD_ST_target_point_from_target(void *o) {
    Biter *e = (Biter *)o;
    if (e->target_entity)
        e->target_pos = e->target_entity->pos;
}
void TObjEneDD_ST_update_target_direction(void *o) {
    Biter *e = (Biter *)o;
    float x = e->target_pos.x - e->pos.x, z = e->target_pos.z - e->pos.z;
    float d = sq(x * x + z * z);
    e->target_distance = d;
    e->target_dir.x = d > 0.0f ? x / d : 0.0f;
    e->target_dir.y = 0.0f;
    e->target_dir.z = d > 0.0f ? z / d : 1.0f;
}
static long target_id;
void TObjEneDD_ST_set_target_id(void *o, unsigned short id) {
    target_id = id;
    ((Biter *)o)->target_entity = id == 0 ? &player : &player2;
}
void TObjEneDD_ST_set_target_player(void *o, void *p) { set_player++; ((Biter *)o)->target_entity = (BiterObj *)p; }
void TObjEneDD_ST_clear_target(void *o) { ((Biter *)o)->target_entity = 0; }
long TObjEneDD_ST_find_nearest_target(void *e, float r) { search_enemies++; return 1; }
long TObjEneDD_ST_find_nearest_player_target(void *e, float r) { search_players++; return 1; }
BiterObj *get_player_by_id(long id) { return id == 0 ? &player : 0; }
long entity_is_alive(void *p) { return p != 0; }
void enemy_on_defeated(void *e) { defeated++; }
void enemy_enable_obstacle_probe(void *e) { probe_on = 1; }
void enemy_disable_obstacle_probe(void *e) { probe_on = 0; }
void *enemy_probe_obstacle_ahead(void *e, float dx, float dz, float d) { return g_wall ? &floor0 : 0; }
static void *slide(void *o, float x, float z, float k) {
    Biter *e = (Biter *)o;
    e->pos.x += x * k;
    e->pos.z += z * k;
    return 0;
}
void *enemy_move_probe_to_wall_snap_floor(void *o, float x, float z, float k) { return slide(o, x, z, k); }
void *enemy_move_slide_snap_floor(void *o, float x, float z, float k) { return slide(o, x, z, k); }
long enemy_is_blocked_for(void *e, long n) { return g_blocked; }
void enemy_death_effect_e8_ec(Vec3f *p) { death_fx++; }
void TDeadSpot_Dark_create_8C108664(Vec3f *p, long a) { dead_spots++; }
void TObjMotion_advance_motion(void *o) { anims++; }
long TObjMotion_frame_reached(void *e, float f) { return f == frame_at; }
void *csnVector(Vec3f *a, Vec3f *b, long m) { return g_decor ? &floor0 : 0; }
void *csnLookAt(Vec3f *a, Vec3f *b) { return g_wall_see ? &floor0 : 0; }
BiterFloor *csnVectorUnder(Vec3f *p, void *cells, long m) { return &floor0; }
static long edit;
long is_edit_mode(void) { return edit; }
static long online;
long is_online_game(void) { return online; }
long snd_play_se_at_pos(long id, Vec3f *p, long a, long b) { last_se = id; se_count++; return 0; }
long snd_play_se_for_owner(long id, void *o, Vec3f *p, long a, long b) { owner_se = id; return 0; }
float entity_rand_float(void *e) { return g_rand; }
// angles : l'axe z seul (0 devant, 0x8000 derrière)
float atan2f(float y, float x) { return x < 0.0f ? 3.141592f : 0.0f; }
static long behind(long a) { a &= 0xFFFF; return a > 0x4000 && a < 0xC000; }
float njSin(long a) { return 0.0f; }
float njCos(long a) { return (a & 0xFFFF) == 0x1800 ? 0.83f : behind(a) ? -1.0f : 1.0f; }
long angle_approach(long a, long t, long s) {
    long d = (short)(t - a);
    return a + (d > s ? s : d < -s ? -s : d);
}
long turn_rate_approach_target(long a, long rate, long t, long step, long max) { return rate; }
void rotate_point_2d(float *x, float *z, long a) {}
float vec3_dist_sq_xz(Vec3f *a, Vec3f *b) {
    return (a->x - b->x) * (a->x - b->x) + (a->z - b->z) * (a->z - b->z);
}
float vec3_normalize_xz(Vec3f *v) {
    float d = sq(v->x * v->x + v->z * v->z);
    if (d > 0.0f) {
        v->x /= d;
        v->z /= d;
    }
    v->y = 0.0f;
    return d;
}
void set_object_node_callback(void (*cb)(void *)) { node_cb = cb; }
void njRotateX(void *m, long a) { node_rot += a; }
void njScale(void *m, float x, float y, float z) { scale = x == y && y == z ? x : 0.0f; }
void enemy_camera_calc_point(Vec3f *in, Vec3f *out) {
    node_points++;
    out->x = (float)node_points;
    out->y = 22.0f;
    out->z = 3.0f;
}
void entity_draw_simple_motion(void *e) {
    draws++;
    for (long i = 0; node_cb && i < 63; i++)      // 63 nœuds, comme le modèle GC
        node_cb(0);
}
void entity_draw_easy_motion(void *e) { easy_draws++; }
void njCnkSimpleDrawObject(NjObject *o) { object_draws++; }
void TObjEneDD_draw_ground_shadow(void *e, Vec3f *s) { shadow_calls++; }
static float p_recv(void *t, void *src, BiterSphere *s, BiterHit h) {
    recv_n++;
    recv_kind = h.kind;
    recv_power = h.power;
    return 5.0f;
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
typedef void *(*Dtor)(void *, short);
static void frame(void *o) { ((Fn)((BiterObj *)o)->vt[2 + 1])(o); }
static void frames(void *o, long n) { for (long i = 0; i < n; i++) frame(o); }
static void at(void *o, float f) {                // une image où la motion atteint f
    frame_at = f;
    ((Biter *)o)->motion_frame = f;
    frame(o);
    frame_at = -1.0f;
}
static void done(Biter *e) {                      // une image où la motion est finie
    e->motion_ctrl |= 0x10;
    frame(e);
    e->motion_ctrl &= ~0x10;
}
struct Rec { float x, y, z, p1, p2, p3, p4, p5; long p6; };
static Biter *make(float p1, float p3, float p5, long p6) {
    Rec r = { 0.0f, 0.0f, 0.0f, 0.0f, 0.2f, 0.0f, 0.0f, 0.0f, 0 };     // fiches de la Tour
    r.p1 = p1;
    r.p3 = p3;
    r.p5 = p5;
    r.p6 = p6;
    return (Biter *)ext184a_delbiter_create(&r);
}
static void put(BiterObj *p, float z) {
    p->pos.x = 0.0f;
    p->pos.y = 0.0f;
    p->pos.z = z;
    p->center = p->pos;
}
static void home(Biter *e, long phase) {          // Delbiter au départ, face à +z, dans la phase voulue
    e->pos = e->spawn_pos;
    e->angle_y = 0;
    e->biter_flags = 0;
    e->target_entity = &player;
    TObjEnemy_set_phase(e, phase);
}
static void generic(void **v, long n) { for (long i = 0; i < n; i++) v[i] = (void *)stub_generic; }
static int near_eq(float a, float b) { float d = a - b; return d < 0.01f && d > -0.01f; }
static BiterBeam *beam_of(Biter *e) {             // tir : rend le rayon
    unsigned long p = pool_used;
    at(e, 14.0f);
    return (BiterBeam *)(pool + p);
}

long selftest_main(unsigned long *out) {
    res = out;
    generic(TObjEneDD_ST_vtable, 2 + 110);
    TObjEneDD_ST_vtable[2 + 11] = (void *)in_view;
    TObjEneDD_ST_vtable[2 + 12] = (void *)in_view_online;
    TObjEneDD_ST_vtable[2 + 89] = (void *)dd_update;
    TObjEneDD_ST_vtable[2 + 91] = (void *)update_phase;
    TObjEneDD_ST_vtable[2 + 93] = 0;                  // nul dans le jeu
    TObjEneDD_ST_vtable[2 + 100] = (void *)v_spheres_off;
    TObjEneDD_ST_vtable[2 + 101] = (void *)v_untarget;
    TObjEneDD_ST_vtable[2 + 102] = (void *)v_target;
    TObjEneDD_ST_vtable[2 + 105] = (void *)is_confused;
    generic(TObjEneDD_Damage_vtable, 2 + 18);
    generic(fade_vt, 2 + 9);
    generic(cam_vt, 2 + 9);
    fade_vt[2 + 2] = (void *)f_show;
    fade_vt[2 + 3] = (void *)f_hide;
    fade_vt[2 + 4] = (void *)f_out;
    fade_vt[2 + 5] = (void *)f_in;
    fade_vt[2 + 6] = (void *)f_begin;
    fade_vt[2 + 7] = (void *)f_end;
    cam_vt[2 + 6] = (void *)c_begin;
    generic(player_vt, 2 + 30);
    player_vt[2 + 25] = (void *)p_recv;
    player.vt = player2.vt = player_vt;
    player.entity_id = 0;
    player2.entity_id = 1;
    player.player_type = 1;
    player2.player_type = 2;
    entity_list[0] = &player;
    entity_list[1] = &player2;
    attack0[0] = 7;
    move0.rush_speed = 6.0f;                          // entrée GC 0x0D, Normal
    move0.walk_speed = 0.95f;
    move0.slash_motion = 0.05f;                       // 0,5 au GC : ici pour essayer la borne 0,1
    move0.beam_motion = 2.0f;
    move0.rush_length = 4.0f;
    move0.rush_range = 70.0f;
    move0.slash_rest = 20;
    move0.shock_power = 75;
    move0.rush_power = 630;
    move0.beam_power = 515;
    move0.slash_range = 30;
    move0.shock_seconds = 2;

    // 1-3. chargement ; fichier absent
    bml_fail = 1;
    ext184a_delbiter_load_assets();
    check(1, bml_released == 1 && make(0.0f, 2.0f, 0.5f, 0) == 0 && pool_used < 0x1000);
    ext184a_delbiter_release_assets();
    bml_fail = 0;
    ext184a_delbiter_load_assets();
    check(2, bml_released == 1 && bml_desc && same(bml_desc->file, "zone184a_delb.bml") && bml_desc->model_count == 1
             && bml_desc->motion_count == 10 && same(bml_desc->motions[7], "tpkyu_biter_body.njm") && uv_built == 1);
    check(3, bp_n == 4 && bp_idx[0] == 0x0D && bp_idx[3] == 0x0D);

    // 4-7. création, paramètres de placement
    heap_fail = 1;
    long none = make(0.0f, 2.0f, 0.5f, 0) == 0;
    heap_fail = 0;
    Biter *e = make(0.0f, 2.0f, 0.5f, 0);
    check(4, none && e && sizeof(Biter) == 0x494 && sizeof(BiterBeam) == 0x10C && e->size == 0x494 && bp_ok && dark == 1
             && drop_rt == 0x48 && e->phase == 1 && e->biter_flags == 1 && fade_hidden == 1 && untarget == 1);
    check(5, e->spheres->r0 == 10.0f && e->spheres->flags == 0x810003 && e->claw->spheres->r0 == 15.0f
             && e->claw->spheres->flags == 0x13A03 && e->ram->spheres->local.y == 12.0f && e->center.y == 12.0f
             && near_eq(((BiterMotionDef *)e->motion_table)[4].speed, 0.1f)
             && near_eq(((BiterMotionDef *)e->motion_table)[5].speed, 2.0f));
    check(6, near_eq(e->howl_chance, 0.3f) && near_eq(e->confuse_chance, 0.5f) && near_eq(e->confuse_range, 32.0f)
             && near_eq(e->beam_chance, 0.3f) && near_eq(e->shock_chance, 0.55f) && e->runner == 0);
    Biter *r = make(1.0f, 20.0f, 45.0f, 1);
    Biter *q = make(0.0f, -50.0f, 0.5f, 0);
    check(7, near_eq(r->howl_chance, 1.3f) && near_eq(r->confuse_range, 50.0f) && near_eq(r->shock_chance, 45.05f)
             && r->runner == 1 && q->confuse_range == 10.0f);

    // 8-12. caché, puis arrivée au pas
    put(&player, 200.0f);
    put(&player2, 250.0f);
    frames(e, 5);
    ((Fn)e->vt[2 + 2])(e);
    check(8, e->phase == 1 && draws == 0 && shadow_calls == 0 && e->points[0].y == 12.0f);
    g_retarget = 1;
    frame(e);
    check(9, e->phase == 2 && e->biter_flags == 2 && e->motion_index == 1 && last_se == SE_BASE + 1
             && e->flinch_return_phase == 5);
    at(e, 8.0f);
    check(10, owner_se == SE_BASE + 2 && once_ids[(once_n - 1) & 3] == 0xF0 && near_eq(e->pos.z, 2.4f));
    frames(e, 19);
    check(11, e->step == 1 && e->motion_index == 3 && last_se == SE_BASE + 3 && near_eq(e->pos.z, 25.2f));
    at(e, 21.0f);
    fade_in = 1;
    target = 0;
    done(e);
    long s2 = e->step == 2 && e->biter_flags == 0 && target == 1;
    fade_in = 0;
    frame(e);
    check(12, s2 && e->phase == 5 && once_ids[(once_n - 1) & 3] == 0xF3);

    // 13-15. arrivée en courant : part de 100 derrière, percute, glisse
    frame(r);
    check(13, r->phase == 3 && r->biter_flags == 6 && probe_on && (r->spheres->flags & 0xE00) == 0xE00
              && near_eq(r->pos.z, -94.0f) && r->step == 0);
    frames(r, 15);
    check(14, r->step == 1 && near_eq(r->pos.z, -4.0f) && r->biter_flags == 2 && last_se == SE_BASE + 3);
    fade_in = 1;
    frames(r, 9);
    long run = r->motion_index == 2;
    frame(r);
    run = run && r->motion_index == 3 && near_eq(r->speed, 5.4f) && r->biter_flags == 0;
    done(r);
    fade_in = 0;
    g_retarget = 0;
    frame(r);
    check(15, run && r->phase == 5 && !probe_on && (r->spheres->flags & 0xE00) == 0);

    // 16-18. cible perdue : attente, retour ou disparition
    frame(r);
    put(&player, 50.0f);
    check(16, r->phase == 4 && r->motion_index == 0 && r->flinch_return_phase == 4);
    g_retarget = 1;
    frames(r, 2);
    long back = r->phase == 5;
    g_retarget = 0;
    frames(r, 2);
    long lost = r->phase == 4;
    frames(r, 58);
    lost = lost && r->step == 0;
    frame(r);
    check(17, back && lost && r->step == 1 && fade_shown == 1 && r->biter_flags == 2);
    fade_out = 1;
    frames(r, 2);
    fade_out = 0;
    check(18, r->phase == 1 && r->pos.z == 0.0f && (r->biter_flags & 1));

    // 19-22. approche : au loin il charge, à mi-distance il marche, de près il griffe
    g_retarget = 1;
    home(e, 5);
    put(&player, 200.0f);
    e->target_distance = 200.0f;
    frame(e);
    check(19, e->phase == 6 && e->motion_index == 7 && e->biter_flags == 4 && probe_on && e->hits->count == 0);
    home(e, 5);
    put(&player, 60.0f);
    e->target_distance = 60.0f;
    frame(e);
    long walk = e->phase == 5 && near_eq(e->pos.z, 0.95f);
    at(e, 7.0f);
    check(20, walk && last_se == SE_BASE + 0 && near_eq(e->pos.z, 1.9f));
    e->target_distance = 200.0f;
    e->rush_count = 2;                                // deux charges de suite : plus de charge
    frame(e);
    check(21, e->phase == 5);
    put(&player, 20.0f);
    frame(e);
    long ready = e->step == 1;
    frame(e);
    check(22, ready && e->phase == 7 && e->motion_index == 4 && e->rush_count == 0 && (e->biter_flags & 4));

    // 23-25. griffes : fenêtre 10,8 à 13, attente, deux coups puis l'attaquant est oublié
    e->points[1].x = 9.0f;
    e->motion_frame = 10.0f;
    frame(e);
    long early = slash_hits;
    at(e, 10.8f);
    e->motion_frame = 12.9f;
    frame(e);
    e->motion_frame = 13.5f;
    frame(e);
    check(23, early == 0 && slash_hits == 2 && slash_flags == 1 && slash_push == 7.0f && claw_pos.x == 9.0f
              && last_se == SE_BASE + 5);
    g_confused = 1;
    e->motion_frame = 11.0f;
    frame(e);
    g_confused = 0;
    check(24, slash_flags == 3);
    e->motion_frame = 20.0f;
    e->biter_flags |= 8;
    done(e);
    frames(e, 19);
    long rest = e->step == 1 && e->motion_index == 0;
    frames(e, 2);
    long one = e->phase == 5 && e->slash_count == 1 && (e->biter_flags & 8);
    TObjEnemy_set_phase(e, 7);
    done(e);
    frames(e, 21);
    check(25, rest && one && e->phase == 5 && e->slash_count == 0 && (e->biter_flags & 8) == 0);

    // 26-30. charge
    home(e, 6);
    put(&player, 200.0f);
    at(e, 16.0f);
    long scrape = last_se == SE_BASE + 1 && once_ids[(once_n - 1) & 3] == 0xF3 && e->pos.z == 0.0f;
    done(e);
    check(26, scrape && e->step == 1 && e->motion_index == 2 && (e->spheres->flags & 0xE00) == 0xE00);
    frame(e);
    check(27, e->step == 2 && near_eq(e->pos.z, 6.0f) && last_se == SE_BASE + 3);   // f4 = 4 < vitesse 6
    g_touch = 1;
    recv_n = 0;
    frames(e, 3);
    check(28, recv_n == 1 && recv_kind == 0 && recv_power == 630.0f && rush_n == 1 && rush_force == 12.0f
              && (player.entity_flags & 0x600) == 0x600 && near_eq(e->pos.z, 24.0f));
    frames(e, 7);
    long slow = near_eq(e->speed, 5.4f) && e->motion_index == 3;
    done(e);
    frame(e);
    check(29, slow && e->phase == 5 && e->rush_count == 1 && !probe_on && (e->spheres->flags & 0xE00) == 0);
    // arrêts : mur, objet, cible dépassée (course longue pour l'essai)
    move0.rush_length = 1000.0f;
    g_touch = 0;
    long stops = 0;
    for (long k = 0; k < 5; k++) {
        home(e, 6);
        put(&player, 200.0f);
        done(e);
        frames(e, 3);
        stops += e->step == 1;
        g_wall = k == 0;
        g_blocked = k == 1;
        g_object = k == 2;
        g_touch = k == 3;
        if (k == 4)
            put(&player, -100.0f);
        frame(e);
        stops += e->step == 2;
        g_wall = g_blocked = g_object = g_touch = 0;
    }
    move0.rush_length = 4.0f;
    check(30, stops == 10);

    // 31. charge électrisée : foudre, mort subite en Ultime, joueur invincible non renversé
    home(e, 6);
    e->biter_flags |= 0x10;
    e->shock_frames = 100;
    e->step = 2;
    g_touch = 1;
    player.entity_flags = 0x4000000;
    frame(e);
    long thunder = recv_kind == 3 && recv_power == 75.0f && (player.entity_flags & 0x600) == 0;
    e->hits->count = 0;
    difficulty = 3;
    frame(e);
    difficulty = 0;
    g_touch = 0;
    player.entity_flags = 0;
    check(31, thunder && recv_kind == 5);

    // 32-33. hurlement : confusion à portée, en vue, au tirage
    home(e, 6);
    e->step = 3;
    g_rand = 0.25f;
    frame(e);
    long howl = e->phase == 8 && e->motion_index == 8;
    put(&player, 31.0f);
    put(&player2, 40.0f);
    at(e, 1.0f);
    howl = howl && e->howl_ptcl && entry_is(0xEB);
    recv_n = 0;
    at(e, 11.0f);
    howl = howl && last_ptcl_pos.y == 10.0f && last_se == SE_BASE + 4;
    check(32, howl && recv_n == 1 && recv_kind == 18 && recv_power == 1.0f);
    g_wall_see = 1;
    at(e, 11.0f);
    g_wall_see = 0;
    g_rand = 0.6f;
    at(e, 11.0f);
    BiterObj *hp = e->howl_ptcl;
    at(e, 45.0f);
    long stopd = (hp->flags & 1) && e->howl_ptcl == 0;
    done(e);
    frame(e);
    check(33, recv_n == 1 && stopd && e->phase == 5);

    // 34-38. rayon : le plus loin en vue, se tourne, tire
    home(e, 9);
    put(&player, 100.0f);
    put(&player2, -200.0f);
    frame(e);
    check(34, e->step == 1 && target_id == 1 && (e->aim & 0xFFFF) > 0x7FF0 && e->angle_y == 0);
    long nt = 0;
    while (e->step == 1 && nt < 100) {
        frame(e);
        nt++;
    }
    check(35, e->step == 2 && nt == 43 && e->motion_index == 5);
    at(e, 1.0f);
    long mouth = entry_is(0xED) && last_mode == 1;
    e->points[0].z = 4.0f;
    BiterBeam *b = beam_of(e);
    check(36, mouth && same(b->name, "TObjEneDellBiter_Eff_TpAbsorb1") && b->pos.z == 4.0f && b->dir.z == -1.0f
              && b->power == 515.0f && b->spheres->shape == 1 && entry_is(0xEE) && last_flags == 2 && last_mode == 0
              && last_ang[2] == 0x4000 && last_se == SE_BASE + 6);
    long set0 = ptcl_set;
    frames(b, 4);
    check(37, beam_hits == 4 && beam_power == 515.0f && beam_flags == 3 && near_eq(b->pos.z, -16.0f)
              && b->spheres->r0 == 2.5f && ptcl_set == set0 + 2 && !(b->flags & 1));
    g_decor = 1;
    frame(b);
    g_decor = 0;
    long wall = b->flags & 1;
    BiterBeam *b2 = beam_of(e);
    g_object = 1;
    frame(b2);
    g_object = 0;
    BiterBeam *b3 = beam_of(e);
    frames(b3, 300);
    long alive = !(b3->flags & 1);
    frame(b3);
    BiterObj *bp = b3->ptcl;
    freed = 0;
    ((Dtor)b3->vt[2])(b3, 1);
    check(38, wall && (b2->flags & 1) && alive && (b3->flags & 1) && (bp->flags & 1) && freed == 1 && damage_freed == 1);

    // 39. Ultime : jusqu'à trois tirs ; sinon un seul ; personne en vue : fin
    done(e);
    long single = e->step == 4;
    difficulty = 3;
    home(e, 9);
    long shots = 0;
    for (long k = 0; k < 3000 && e->step != 4; k++) {
        if (e->step == 2) {
            shots++;
            done(e);
        } else
            frame(e);
    }
    difficulty = 0;
    g_wall_see = 1;
    home(e, 9);
    frame(e);
    g_wall_see = 0;
    check(39, single && shots == 3 && e->step == 4 && e->target_entity == 0);

    // 40-42. coup reçu : recul et attaquant visé ; ferme : pas de recul ; suites
    g_rand = 0.99f;
    put(&player, 60.0f);
    home(e, 5);
    e->attacker_id = 0;
    e->velocity.x = 0.0f;
    e->velocity.y = 3.0f;
    e->velocity.z = -5.0f;
    ((Fn)e->vt[2 + 70])(e);
    long kb = e->phase == 10 && e->motion_index == 6 && set_player == 1 && (e->biter_flags & 8) && probe_on;
    frame(e);
    check(40, kb && near_eq(e->pos.z, -5.0f) && near_eq(e->velocity.z, -4.0f));
    done(e);
    long toward = e->phase == 5;
    cleared = 0;
    home(e, 7);
    ((Fn)e->vt[2 + 70])(e);
    check(41, toward && e->phase == 7 && cleared == 1);
    long want[4] = { 12, 8, 5, 8 };                   // électrisé ; trop de PV -> hurle ; rien ; déjà électrisé -> hurle
    long okk = 1;
    for (long k = 0; k < 4; k++) {
        home(e, 10);
        g_rand = k == 2 ? 0.99f : 0.2f;
        e->current_hp = k == 1 ? 501 : 500;
        if (k == 3) {
            e->biter_flags |= 0x10;
            e->shock_frames = 5;
        }
        done(e);
        okk = okk && e->phase == want[k];
    }
    g_rand = 0.99f;
    check(42, okk);

    // 43. électrisation : éclat, halo suivi, durée
    home(e, 12);
    long made = ptcl_made;
    at(e, 23.0f);
    long burst = ptcl_made == made + 2 && entry_is(0xE8);
    done(e);
    burst = burst && (e->biter_flags & 0x10) && e->shock_ptcl[0] && e->shock_ptcl[1] && e->shock_frames == 59;
    BiterObj *halo = e->shock_ptcl[0];
    burst = burst && e->step == 1;
    frames(e, 59);
    burst = burst && (e->biter_flags & 0x10) && ptcl_made == made + 4;
    frames(e, 2);
    check(43, burst && (e->biter_flags & 0x10) == 0 && (halo->flags & 1) && e->shock_ptcl[0] == 0);

    // 44. rendu : fondus, échelle, cou et trois points ; immobilisé ; mode édition ; recherche de cible
    home(e, 5);
    e->turn_rate = 0x123;
    ((Fn)e->vt[2 + 2])(e);
    long dr = draws == 1 && fade_begin == 0 && cam_begin == 0 && near_eq(scale, 0.6f) && node_rot == 0x123
              && node_points == 3 && e->points[0].x == 1.0f && e->points[2].x == 3.0f && node_cb == 0
              && uv_scroll == e->uv && shadow_calls == 1;
    near_cam = 1;
    ((Fn)e->vt[2 + 2])(e);
    e->biter_flags |= 2;
    view_ret = 2;                                     // en ligne, loin : dessin léger
    online = 1;
    ((Fn)e->vt[2 + 2])(e);
    online = 0;
    dr = dr && cam_begin == 1 && fade_begin == 1 && fade_end == 1 && easy_draws == 1;
    view_ret = 0;
    ((Fn)e->vt[2 + 2])(e);
    dr = dr && draws == 2 && e->points[2].y == e->center.y;
    view_ret = 1;
    edit = 1;
    ((Fn)e->vt[2 + 2])(e);
    long an = anims;
    frame(e);
    edit = 0;
    immob = 1;
    frame(e);
    immob = 0;
    ((long (*)(void *, float))e->vt[2 + 109])(e, 10.0f);
    g_confused = 1;
    ((long (*)(void *, float))e->vt[2 + 109])(e, 10.0f);
    g_confused = 0;
    const char *nm = ((const char *(*)(void *))e->vt[2 + 13])(e);      // nom affiché : pas celui de la classe parente
    dr = dr && nm[0] == 'D' && nm[3] == 'b';
    check(44, dr && object_draws == 1 && anims == an && search_players == 1 && search_enemies == 1);

    // 45. mort : une seule fois, effet, fondu sortant, destruction
    ((Fn)e->vt[2 + 71])(e);
    ((Fn)e->vt[2 + 71])(e);
    long dead = e->phase == 11 && defeated == 1 && spheres_off == 1 && fade_away == 1 && last_se == SE_BASE + 7;
    done(e);
    dead = dead && death_fx == 1 && last_se == SE_BASE + 8 && dead_spots == 0;
    frames(e, 5);
    dead = dead && !(e->flags & 1);
    fade_out = 1;
    frames(e, 2);
    check(45, dead && dead_spots == 1 && (e->flags & 1) && defeated == 1);

    // 46. eau (phase 230) : attribut 4 du sol touché (CsnHitOut +0x18) : éclaboussures 0x49 et 0xA4, pas de galop
    home(e, 2);
    ground.mask = 4;
    long n0 = once_n;
    owner_se = 0;
    at(e, 8.0f);
    long wet = owner_se == 0 && once_n == n0 + 2 && once_ids[(once_n - 2) & 3] == 0x49 && once_ids[(once_n - 1) & 3] == 0xA4;
    ground.mask = 0;
    check(46, wet && (char *)&ground.mask - (char *)&ground == 0x18);

    // 47. libération
    freed = damage_freed = spheres_freed = fades_freed = 0;
    e->howl_ptcl = hp;
    hp->flags = 0;
    ((Dtor)e->vt[2])(e, 1);
    ext184a_delbiter_release_assets();
    check(47, freed == 1 && damage_freed == 1 && spheres_freed == 2 && fades_freed == 2 && lists_freed == 1
              && (hp->flags & 1) && e->claw == 0 && e->ram == 0 && uv_freed == 1 && bml_released == 2
              && make(0.0f, 2.0f, 0.5f, 0) == 0);
    return nres;
}

}
