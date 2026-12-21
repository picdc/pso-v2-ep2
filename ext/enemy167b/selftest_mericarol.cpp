// Phase 167, lot B (docs/dc/278-mericarol.md) : essai de mericarol.cpp sous qemu-sh4, sans le jeu.
// tools/dc/enemy167b.py --selftest compile ce fichier avec mericarol.cpp et bp167b.cpp (mwshc), les lie à
// 0x10001000 et lance le tout sous qemu-sh4 (mode utilisateur). Les fonctions du jeu sont remplacées par des
// bouchons : ceux de ce fichier imitent le jeu ou enregistrent leurs arguments ; les autres ne font rien.
// Ce qui est essayé : chargement, création des variantes, apparition, repos, poursuite, crachat, bombe (vol,
// décor, durée, joueur touché, confusion, ombre), rire, griffes, charge, recul et ses suites, malédiction, gaz, mort,
// rendu et textures, mode édition, libération.
// Ce qui ne l'est pas : le vrai décor, les vraies collisions, le vrai dessin, le son.
// Pas dans le manifeste : ce n'est pas une source de l'extension.
// @cases 46
// @flags -O4
#include "include/enemy167b.h"
#include "include/mericarol.h"

extern "C" {

// ---- globales du jeu ---------------------------------------------------------------------------
struct THeap { long f; };
static THeap heap0;
THeap *obj_heap = &heap0;
void *tl_04;
unsigned long difficulty = 0;
long num_players = 1;
MeriObj *entity_list[4];
MeriObj *collision_hit_list[16];
static MeriCamera cam;
MeriCamera *camera_ctrl = &cam;
static unsigned long dc_ptcl[0x100 * EXT167B_PTCL_WORDS];
unsigned long *particle_entries = dc_ptcl;
unsigned long _nj_control_3d_flag_ = 0x401;
unsigned long saved_nj_control_3d_flag;
float online_view_far = 300.0f, online_view_near = 150.0f;
void *TObjEneDD_ST_vtable[2 + 110];
void *TObjEneDD_Damage_vtable[2 + 18];
void *TTecTargetPointBase_vtable[2 + 7];
void *TObject_vtable[2 + 5];
extern const unsigned long *const ext167b_bp_table = 0;      // replis DC
extern const unsigned long *const ext167b_ptcl_table = 0;

void stub_generic(void) {}

// ---- état des bouchons -------------------------------------------------------------------------
static char pool[0x10000];
static unsigned long pool_used;
static long freed;
static const BmlDesc167b *bml_desc;
static long bml_fail, bml_released;
static long objs[1];
static NjTexName tex[9];
static NjTexList texlist0 = { tex, 9 };
static BmlEntry entries[1];
static MotionEntry motions[8];
static long bp_idx[16], bp_n;
static MeriMove move0;
static char stats0[0x40], attack0[0x40], resist0[0x40];
static long points_made, points_freed, mouth_nodes;
static Vec3f points2[2];
static long trace_segs, trace_made;
static void *fade_vt[2 + 9];
static long fade_in, fade_hidden, fade_shown, fade_draws, fade_started, near_cam;
static long last_se, se_count, breath_count, last_ptcl_mode, ptcl_made, ptcl_set;
static const void *last_ptcl_entry;
static Vec3f last_ptcl_pos;
static long once_ids[4], once_n;
static float frame_at = -1.0f;                  // image atteinte (TObjMotion_frame_reached)
static long g_retarget, g_visible = 1, g_blocked, g_wall_at_100, g_decor, g_overlap, g_collide, g_confused;
static unsigned short g_near = 0xFFFF;
static float g_rand = 0.5f, g_max_probe, near_radius;
static long set_targets, immob, untarget, target, invinc, defeated, dead_spots, cleared_damage, probe_on;
static float moved;
static long draws, shadow_calls, bomb_shadows, drop_rt;
static unsigned long tex_seen;
static MeriSphere spheres_store[16];
static long sphere_n;
static MeriPoly ground = { { 0.0f, 0.0f, 0.0f }, { 0.0f, 1.0f, 0.0f } };
static MeriFloor floor0 = { 0, &ground };

static MeriObj player;
static void *player_vt[2 + 30];
static long find_calls, damage_calls, knock_calls, recv_calls, recv_kind;
static float recv_power;
static long bomb_kinds[4], bomb_hits;
static float bomb_power;
static void *owner_obj;

static void *bump(unsigned long n) {
    void *p = pool + pool_used;
    pool_used += (n + 31) & ~31;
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

void *THeap_heap_alloc(THeap *h, unsigned long n) { return bump(n); }
void THeap_heap_free(THeap *h, void *p) { freed++; }
void *syMalloc_wrap(unsigned long n) { return bump(n); }
void *TObject_ctor(void *o, void *parent) { zero(o, 0, 0x20); return o; }
void *TObjColli_ctor(void *o, void *parent) { zero(o, 0, 0xE4); return o; }
void *TObjEneDD_ST_ctor(void *o, void *parent) { zero(o, 0, 0x3DC); return o; }
void *TObjEneDD_Damage_ctor(void *o, void *parent, void *owner) {
    MeriBomb *b = (MeriBomb *)o;
    zero(o, 0, 0xE8);
    b->spheres = &spheres_store[sphere_n++ & 15];
    b->spheres->flags = 2;
    b->sphere_count = 1;
    b->owner = owner;
    return o;
}
static MeriObj gas_colli;
static MeriSphere gas_sphere;
void *TTecTargetPointBase_ctor2(void *o, void *owner, Vec3f *p, long level) {
    MeriGas *t = (MeriGas *)o;
    zero(o, 0, 0x108);
    t->pos = *p;
    t->colli = &gas_colli;
    gas_colli.spheres = &gas_sphere;
    return o;
}
void tech_area_apply_to_targets(void *o) {
    ((void (*)(void *, void *))((MeriGas *)o)->vt[2 + 5])(o, &player);
}
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c) {
    BinModel *bm = (BinModel *)m;
    bml_desc = (const BmlDesc167b *)desc;
    bm->entry = 0;
    bm->motion = 0;
    if (bml_fail)
        return;
    entries[0].object = (NjObject *)objs;
    entries[0].texlist = &texlist0;
    for (long i = 0; i < 8; i++)
        motions[i].motion = &motions[i];
    bm->entry = entries;
    bm->motion = motions;
}
void TBinModel_release(void *m, long a) { bml_released++; }
MeriPointTable *motion_point_table_init(MeriPointTable *t, long ch, float a, float b, float step) {
    points_made++;
    t->points = points2;
    t->first = a;
    t->last = b;
    return t;
}
void *motion_point_table_dtor(MeriPointTable *t, short del) { points_freed++; return t; }
void motion_point_table_fill_nodes(MeriPointTable *t, NjObject *o, void *motion, long n0, long n1) {
    if (motion == &motions[3] && n0 == 0x43)
        mouth_nodes++;
}
Vec3f *motion_point_table_get_frame(MeriPointTable *t, float f) { return points2; }
static void trace_add(void *t, Vec3f *a, Vec3f *b) { trace_segs++; }
static void *trace_vt[2 + 6];
MeriObj *TAttackTrace_Polygon_create(unsigned long c0, unsigned long c1) {
    MeriObj *o = (MeriObj *)bump(0x40);
    o->flags = 0;
    o->vt = trace_vt;
    trace_made++;
    return o;
}
void *battle_param_get_stats(long k) { bp_idx[bp_n++ & 15] = k; return stats0; }
void *battle_param_get_attack_data(long k) { bp_idx[bp_n++ & 15] = k; return attack0; }
void *battle_param_get_resist_data(long k) { bp_idx[bp_n++ & 15] = k; return resist0; }
void *battle_param_get_movement_data(long k) { bp_idx[bp_n++ & 15] = k; return &move0; }

static void fade_show(MeriFade *f) { fade_shown++; }
static void fade_hide(MeriFade *f) { fade_hidden++; }
static long fade_is_in(MeriFade *f) { return fade_in; }
static void fade_draw(MeriFade *f) { fade_draws++; }
static long fade_visible(MeriFade *f) { return 1; }
void *TMaterialFadeAdditive_ctor(MeriFade *f) { f->vt = fade_vt; return f; }
void *TMaterialFadeAlpha_ctor(MeriFade *f) { f->vt = fade_vt; return f; }
long camera_fade_check(MeriFade *f, Vec3f *p) { return near_cam; }
void enemy_fade_start_appear(MeriFade *f) { fade_started++; }

void *TParticleCtrl_ctor4(void *c, Vec3f *p, const long *ang, const void *entry, long mode, long delay, long limit,
                          long own, unsigned short flags) {
    zero(c, 0, 0x68);
    ptcl_made++;
    last_ptcl_entry = entry;
    last_ptcl_mode = mode;
    last_ptcl_pos = *p;
    return c;
}
static float once_obj[0x68 / 4];
void *TParticleCtrl_spawn_once(Vec3f *p, long id) { once_ids[once_n++ & 3] = id; return once_obj; }
void TParticleCtrl_set_position(void *c, Vec3f *p) { ptcl_set++; last_ptcl_pos = *p; }

// machinerie d'état DC (TObjEnemy_set_phase 8C05A200, TObjEneDD_update_phase 8C05A188)
typedef void (*PhaseFn)(void *, long, long);
void TObjEnemy_set_phase(void *o, long p) {
    Meri *e = (Meri *)o;
    ((PhaseFn)e->vt[2 + 93])(e, e->phase, 5);
    ((PhaseFn)e->vt[2 + 93])(e, p, 4);
    e->phase = (short)p;
}
static void update_phase(Meri *e) {
    ((PhaseFn)e->vt[2 + 93])(e, e->phase, 3);
    ((PhaseFn)e->vt[2 + 93])(e, e->phase, 0);
}
static long dd_update(Meri *e) { return immob ? 4 : 0; }
static long in_view(Meri *e, float a, float b) { return 1; }
static long is_confused(Meri *e) { return g_confused; }
static void v_untarget(Meri *e) { untarget++; }
static void v_target(Meri *e) { target++; }
static void v_invinc(Meri *e) { invinc++; e->entity_flags |= 0x04000000; }
void enemy_set_ai_state(void *o, long s) { ((Meri *)o)->flinch_return_phase = s; }
void TObjEnemy_clear_damage_state(void *e) { cleared_damage++; }
void TObjEnemy_call_init_from_enemy_entry(void *o, void *rec) {
    Meri *e = (Meri *)o;
    float *r = (float *)rec;
    e->pos.x = r[0];
    e->pos.y = r[1];
    e->pos.z = r[2];
    e->entry_param1 = r[3];
    e->entry_param2 = r[4];
    e->entry_param3 = r[5];
    e->entry_param6 = ((long *)rec)[6];
    e->entity_id = 0x1010;
}
void TObjEnemy_setup_collision_spheres(void *o, MeriSphere *s, long n) {
    Meri *e = (Meri *)o;
    e->spheres = &spheres_store[sphere_n++ & 15];
    *e->spheres = *s;
    e->sphere_count = n;
}
void *entity_alloc_collision_spheres(void *o, MeriSphere *s, long n) {
    MeriObj *e = (MeriObj *)o;
    e->spheres = &spheres_store[sphere_n++ & 15];
    *e->spheres = *s;
    e->sphere_count = n;
    return e->spheres;
}
static long bp_ok;
void TObjEnemy_init_battle_params(void *o, void *s, void *a, void *r) {
    bp_ok = s == stats0 && a == attack0 && r == resist0;
    ((Meri *)o)->stats = stats0;
}
void TObjEnemy_set_drop_rt_index(void *e, long i) { drop_rt = i; }

// collisions
void collision_hit_list_clear(void) {
    for (long i = 0; i < 16; i++)
        collision_hit_list[i] = 0;
}
static void touch(void *o, long on) {
    MeriObj *e = (MeriObj *)o;
    e->spheres->flags &= ~0x500000;
    if (on) {
        e->spheres->flags |= 0x100000;
        collision_hit_list[0] = &player;
    }
}
void entity_collide_with_players(void *o) { touch(o, g_collide); }
void entity_flag_overlap_with_players(void *o) { touch(o, g_overlap); }

// cible
long TObjEneDD_ST_check_target_or_retarget(void *o, float r) {
    ((Meri *)o)->target_entity = g_retarget ? &player : 0;
    return g_retarget;
}
long TObjEneDD_ST_check_target_visible(void *o) { return g_visible; }
long TObjEneDD_ST_check_target_visible_or_any(void *o) { return g_visible; }
void TObjEneDD_ST_target_point_from_target(void *o) { ((Meri *)o)->target_pos = ((Meri *)o)->target_entity->pos; }
void TObjEneDD_ST_update_target_direction(void *o) {
    Meri *e = (Meri *)o;
    float x = e->target_pos.x - e->pos.x, z = e->target_pos.z - e->pos.z;
    float d = sq(x * x + z * z);
    e->target_distance = d;
    e->target_dir.x = d > 0.0f ? x / d : 0.0f;
    e->target_dir.y = 0.0f;
    e->target_dir.z = d > 0.0f ? z / d : 1.0f;
}
void TObjEneDD_ST_set_target_id(void *o, unsigned short id) {
    ((Meri *)o)->target_id = id;
    ((Meri *)o)->target_entity = &player;
    set_targets++;
}
void TObjEneDD_ST_clear_target(void *o) { ((Meri *)o)->target_entity = 0; }
unsigned short find_nearest_visible_living_player(void *e, float r) { near_radius = r; return g_near; }
unsigned short find_nearest_visible_enemy_in_radius(void *e, float r) { return 0x1020; }
long entity_is_alive(void *p) { return p != 0; }
long entity_is_active_target(void *p) { return p != 0; }
MeriObj *get_entity_by_id(unsigned short id) { return id == 0x1010 ? (MeriObj *)owner_obj : 0; }
void enemy_on_defeated(void *e) { defeated++; }
void enemy_enable_obstacle_probe(void *e) { probe_on = 1; }
void enemy_disable_obstacle_probe(void *e) { probe_on = 0; }
void *enemy_probe_obstacle_ahead(void *e, float dx, float dz, float d) {
    g_max_probe = d;
    return g_wall_at_100 ? &floor0 : 0;
}
void *enemy_move_probe_to_wall_snap_floor(void *o, float x, float z, float k) {
    Meri *e = (Meri *)o;
    e->pos.x += x * k;
    e->pos.z += z * k;
    moved = k;
    return 0;
}
long enemy_is_blocked_for(void *e, long n) { return g_blocked; }
void TDeadSpot_create_type1_medium(Vec3f *p, long a) { dead_spots++; }
void TObjMotion_advance_motion(void *o) {}
long TObjMotion_frame_reached(void *e, float f) { return f == frame_at; }
void *csnVector(Vec3f *a, Vec3f *b, long m) { return g_decor && m == 0x1EFF ? &floor0 : 0; }
MeriFloor *csnVecterUnder(Vec3f *p, long m) { return &floor0; }
MeriFloor *csnVectorUnder(Vec3f *p, void *cells, long m) { return &floor0; }
static long edit;
long is_edit_mode(void) { return edit; }
long is_online_game(void) { return 0; }
long snd_play_se_at_pos(long id, Vec3f *p, long a, long b) { last_se = id; se_count++; return 0; }
static long step_se;
long snd_play_se_for_owner(long id, void *o, Vec3f *p, long a, long b) {
    if (id == EXT167B_SE + 10)
        breath_count++;
    else
        step_se = id;
    return 0;
}
float entity_rand_float(void *e) { return g_rand; }
float atan2f(float y, float x) { return x < 0.0f ? 3.141592f : 0.0f; }
float fabsf(float x) { return x < 0.0f ? -x : x; }
long angle_approach(long a, long t, long s) {
    long d = (short)(t - a);
    return a + (d > s ? s : d < -s ? -s : d);
}
long angle_diff_abs(long a, long b) { long d = (short)(a - b); return d < 0 ? -d : d; }
float vec3_dist_sq_xz(Vec3f *a, Vec3f *b) {
    return (a->x - b->x) * (a->x - b->x) + (a->z - b->z) * (a->z - b->z);
}
float njScalor(Vec3f *v) { return sq(v->x * v->x + v->y * v->y + v->z * v->z); }
void vec3_normalize_safe(Vec3f *v) {
    float d = njScalor(v);
    if (d > 0.0f) {
        v->x /= d;
        v->y /= d;
        v->z /= d;
    }
}
float njSin(long a) { return 0.0f; }
float njCos(long a) { return 1.0f; }
void njCalcPoint(void *m, Vec3f *v, Vec3f *out) { out->x = 1.0f; out->y = 22.0f; out->z = 3.0f; }
static void seen(void *e) { draws++; tex_seen = ((Meri *)e)->texlist->textures[0].texaddr; }
void entity_draw_simple_motion(void *e) { seen(e); }
void entity_draw_easy_motion(void *e) { seen(e); }
static long object_draws;
void njCnkSimpleDrawObject(NjObject *o) { object_draws++; tex_seen = tex[0].texaddr; }
void TObjEneDD_draw_ground_shadow(void *e, Vec3f *s) { shadow_calls++; }
void draw_ground_shadow_at(Vec3f *p, Vec3f *n, long a, Vec3f *s) { bomb_shadows++; }

static long p_find(void *t, void *src, float k) { find_calls++; return 1; }
static void p_damage(void *t, void *src, float k) { damage_calls++; }
static void p_knock(void *t, void *src, float k) { knock_calls++; }
static float p_recv(void *t, void *src, MeriSphere *s, MeriHit h) {
    recv_calls++;
    recv_kind = h.kind;
    recv_power = h.power;
    return 5.0f;
}
static void bomb_hit(void *b, MeriObj *t, MeriPush *p, MeriHit *h) {
    bomb_kinds[bomb_hits++ & 3] = h->kind;
    bomb_power = h->power;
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
static void frame(void *o) { ((Fn)((MeriObj *)o)->vt[2 + 1])(o); }
static void frames(void *o, long n) { for (long i = 0; i < n; i++) frame(o); }
struct Rec { float x, y, z, p1, p2, p3; long p6; };
static Meri *make(long p6) {
    Rec r = { 0.0f, 0.0f, 0.0f, 0.0f, -0.3f, 0.2f, 0 };      // placement GC de map_jungle03, salle 5
    r.p6 = p6;
    return (Meri *)ext167b_mericarol_create(&r);
}
static void put_player(float z) {
    player.pos.x = 0.0f;
    player.pos.y = 0.0f;
    player.pos.z = z;
    player.center = player.pos;
    player.center.y = 10.0f;
}
static void generic(void **v, long n) { for (long i = 0; i < n; i++) v[i] = (void *)stub_generic; }
static int near_eq(float a, float b) { float d = a - b; return d < 0.01f && d > -0.01f; }
static MeriBomb *bomb_of(Meri *e) {                  // crachat complet : rend la bombe
    TObjEnemy_set_phase(e, 4);
    frame_at = 10.0f;
    unsigned long at = pool_used;
    ((PhaseFn)e->vt[2 + 93])(e, 4, 0);
    frame_at = -1.0f;
    return (MeriBomb *)(pool + at);
}

long selftest_main(unsigned long *out) {
    res = out;
    generic(TObjEneDD_ST_vtable, 2 + 110);
    TObjEneDD_ST_vtable[2 + 11] = (void *)in_view;
    TObjEneDD_ST_vtable[2 + 89] = (void *)dd_update;
    TObjEneDD_ST_vtable[2 + 91] = (void *)update_phase;
    TObjEneDD_ST_vtable[2 + 93] = 0;                  // nul dans le jeu
    TObjEneDD_ST_vtable[2 + 97] = (void *)v_invinc;
    TObjEneDD_ST_vtable[2 + 101] = (void *)v_untarget;
    TObjEneDD_ST_vtable[2 + 102] = (void *)v_target;
    TObjEneDD_ST_vtable[2 + 105] = (void *)is_confused;
    generic(TObjEneDD_Damage_vtable, 2 + 18);
    TObjEneDD_Damage_vtable[2 + 16] = (void *)bomb_hit;
    generic(TTecTargetPointBase_vtable, 2 + 7);
    generic(TObject_vtable, 2 + 5);
    generic(trace_vt, 2 + 6);
    trace_vt[2 + 5] = (void *)trace_add;
    generic(fade_vt, 2 + 9);
    fade_vt[2 + 2] = (void *)fade_show;
    fade_vt[2 + 3] = (void *)fade_hide;
    fade_vt[2 + 5] = (void *)fade_is_in;
    fade_vt[2 + 6] = (void *)fade_draw;
    fade_vt[2 + 8] = (void *)fade_visible;
    generic(player_vt, 2 + 30);
    player_vt[2 + 22] = (void *)p_find;
    player_vt[2 + 24] = (void *)p_damage;
    player_vt[2 + 25] = (void *)p_recv;
    player_vt[2 + 27] = (void *)p_knock;
    player.vt = player_vt;
    player.entity_id = 0;
    player.current_tp = 77;
    entity_list[0] = &player;
    for (long i = 0; i < 9; i++)
        tex[i].texaddr = 100 + i;
    move0.dash_power = 11.0f;
    move0.gas_power = 22.0f;
    move0.bomb_power = 33.0f;
    move0.bomb_speed = 2.0f;
    move0.gas_radius = 55.0f;
    move0.gas_release = 0.6f;
    move0.spit_delay = 5;
    move0.gas_frames = 4;
    move0.claw_rest = 3;
    move0.confuse_percent = 30;

    // 1-3. chargement
    bml_fail = 1;
    ext167b_mericarol_load_assets();
    check(1, bml_released == 1 && make(0) == 0);
    bml_fail = 0;
    ext167b_mericarol_load_assets();
    check(2, bml_desc && same(bml_desc->file, "zone167b_meri.bml") && bml_desc->model_count == 1
             && bml_desc->motion_count == 8 && same(bml_desc->motions[3], "fire_bm9_s_meri_body.njm")
             && points_made == 3 && mouth_nodes == 1);
    check(3, bp_n == 12 && bp_idx[0] == 0x3A && bp_idx[4] == 0x45 && bp_idx[8] == 0x46);

    // 4-7. création, variantes
    Meri *e = make(0);
    owner_obj = e;
    check(4, e && sizeof(Meri) == 0x460 && sizeof(MeriBomb) == 0x144 && sizeof(MeriCurse) == 0x2C
             && sizeof(MeriGas) == 0x110 && e->size == 0x460 && bp_ok && drop_rt == 0x38 && trace_made == 2);
    check(5, near_eq(e->charge_chance, 0.5f) && near_eq(e->dash_speed, 2.7f) && near_eq(e->gas_chance, 0.3f)
             && e->phase == 0 && e->meri_flags == 0 && fade_hidden == 1 && untarget == 1
             && e->spheres->r0 == 25.0f && e->spheres->flags == 0x10003 && e->probe->spheres->r0 == 50.0f
             && e->center.y == 20.0f && e->spheres->local.y == 20.0f);
    Meri *m1 = make(1);
    long rt1 = drop_rt;
    Meri *m2 = make(2);
    check(6, m1->variant == 1 && rt1 == 0x39 && m2->variant == 2 && drop_rt == 0x3A
             && same(((const char *(*)(Meri *))m1->vt[2 + 13])(m1), "Merikle")
             && same(((const char *(*)(Meri *))m2->vt[2 + 13])(m2), "Mericus"));
    g_rand = 0.8f;
    long v0 = make(-1)->variant;
    g_rand = 0.85f;
    long v1 = make(-1)->variant;
    g_rand = 0.95f;
    long v2 = make(3)->variant;
    check(7, v0 == 0 && v1 == 1 && v2 == 2);
    g_rand = 0.5f;

    // 8-10. apparition puis repos
    frame(e);
    check(8, e->phase == 1 && fade_started == 1 && (e->meri_flags & 0x28) == 0x28);
    long hit_before = cleared_damage;
    ((Fn)e->vt[2 + 70])(e);
    check(9, e->phase == 1 && cleared_damage == hit_before + 1);      // ferme : pas de recul
    fade_in = 1;
    frame(e);
    check(10, e->phase == 2 && (e->meri_flags & 0x28) == 0 && e->target_entity == 0);

    // 11-13. cible, réveil, poursuite, crachat après le délai
    put_player(100.0f);
    g_retarget = 1;
    frame(e);
    check(11, e->phase == 3 && e->motion_index == 4 && last_se == EXT167B_SE + 7);
    e->target_distance = 100.0f;
    frames(e, 5);
    long p5 = e->phase;
    frames(e, 2);
    check(12, p5 == 3 && e->phase == 4 && e->motion_index == 0 && breath_count > 5);
    e->motion_ctrl |= 0x10;
    frame(e);
    check(13, e->phase == 3 && e->motion_index == 3);
    e->motion_ctrl &= ~0x10;

    // 14. changement de cible toutes les 20 images, seulement pour un joueur plus proche de 30
    e->retarget_count = 20;
    e->timer = 0;
    g_near = 0;
    set_targets = 0;
    frame(e);
    long normal_targets = set_targets;
    e->retarget_count = 20;
    g_confused = 1;
    frame(e);
    check(14, normal_targets == 1 && near_eq(near_radius, 70.0f) && e->target_id == 0x1020);
    g_confused = 0;
    g_near = 0xFFFF;
    // 15. cible perdue : retour au repos
    e->target_distance = 301.0f;
    frame(e);
    check(15, e->phase == 2);

    // 16-24. bombe
    e->target_entity = &player;
    g_rand = 0.5f;
    MeriBomb *b = bomb_of(e);
    check(16, last_se == EXT167B_SE + 9 && b->size == 0x144 && b->hit.kind == 0 && b->hit.power == 33.0f
              && b->confuse == 0 && b->spheres->r0 == 2.0f && b->owner_id == 0x1010 && b->at.y == 22.0f);
    check(17, near_eq(njScalor(&b->vel), 2.0f) && near_eq(njScalor(&b->look), 5.0f) && b->vel.z > 1.9f
              && b->vel.y < 0.0f);
    ptcl_made = 0;
    float z0 = b->at.z;
    frame(b);
    check(18, b->at.z > z0 && b->pos.y == 0.0f && b->has_floor == 1 && b->head && b->trail && ptcl_made == 2
              && last_ptcl_entry == dc_ptcl + 0xD0 * EXT167B_PTCL_WORDS && (b->spheres->flags & 6) == 4);
    ((Fn)b->vt[2 + 2])(b);
    check(19, bomb_shadows == 1);
    frames(b, 10);
    check(20, (b->spheres->flags & 6) == 2 && ptcl_made == 2 && ptcl_set == 20);
    g_overlap = 1;
    frame(b);
    check(21, (b->flags & 1) && bomb_hits == 1 && bomb_kinds[0] == 0 && bomb_power == 33.0f && (e->meri_flags & 2));
    void *head = b->head;
    ((Dtor)b->vt[2])(b, 1);
    check(22, (((MeriObj *)head)->flags & 1) && b->head == 0 && freed == 1);
    g_overlap = 0;
    // décor, durée, hauteur
    e->meri_flags &= ~2;
    g_decor = 1;
    b = bomb_of(e);
    frame(b);
    long stopped = b->flags & 1;
    g_decor = 0;
    b = bomb_of(e);
    g_overlap = 1;
    player.center.y = 200.0f;                          // trop haut : pas touché
    frames(b, 149);
    long alive = b->flags & 1;
    frame(b);
    check(23, stopped && !alive && (b->flags & 1) && bomb_hits == 1);
    put_player(100.0f);
    // confusion de Mericarol, effets des variantes, Ultime
    g_rand = 0.3f;
    bomb_hits = 0;
    b = bomb_of(e);
    frame(b);
    long k1 = bomb_of(m1)->hit.kind, k2 = bomb_of(m2)->hit.kind;
    difficulty = 3;
    long ku = bomb_of(m2)->hit.kind;
    difficulty = 0;
    check(24, bomb_hits == 2 && bomb_kinds[0] == 0 && bomb_kinds[1] == 0x12 && k1 == 2 && k2 == 3 && ku == 5);
    g_overlap = 0;

    // 25-26. rire après une bombe au but
    frame(e);
    check(25, e->phase == 8 && e->motion_index == 7 && last_se == EXT167B_SE + 3);
    e->motion_frames = 40.0f;
    frame_at = 39.0f;
    frame(e);
    check(26, e->phase == 3 && !(e->meri_flags & 2));
    frame_at = -1.0f;

    // 27-29. griffes au contact
    put_player(40.0f);
    e->timer = 0;
    g_rand = 0.9f;
    frames(e, 2);
    check(27, e->phase == 5 && e->motion_index == 8);
    g_collide = 1;
    trace_segs = 0;
    frame_at = 7.0f;
    frame(e);
    long se7 = last_se;
    frame_at = 8.0f;
    frame(e);
    check(28, se7 == EXT167B_SE + 8 && find_calls == 1 && damage_calls == 1 && knock_calls == 1 && trace_segs == 4);
    g_collide = 0;
    e->motion_frames = 40.0f;
    e->motion_speed = 0.5f;
    frame_at = 38.5f;
    frame(e);
    long rest = e->step;
    frame_at = -1.0f;
    frames(e, 3);
    long end = e->step;
    frame(e);
    check(29, rest == 1 && end == 2 && e->phase == 3);

    // 30-32. gaz : charge, lâcher, mort subite ; gaz retenu : rire
    e->target_distance = 40.0f;
    g_rand = 0.3f;
    frame(e);
    check(30, e->phase == 9 && e->motion_index == 2);
    g_rand = 0.7f;
    frames(e, 4);
    long st = e->step;
    frame_at = 10.0f;
    unsigned long at = pool_used;
    frame(e);
    frame_at = -1.0f;
    MeriGas *g = (MeriGas *)(pool + at);
    recv_calls = 0;
    ptcl_made = 0;
    g->owner = 0;
    frame(g);
    check(31, st == 1 && last_se == EXT167B_SE + 1 && g->pos.y == 20.0f && gas_sphere.r0 == 55.0f && recv_calls == 1
              && recv_kind == 5 && recv_power == 22.0f && ptcl_made == 2 && last_ptcl_mode == 1 && (g->flags & 1));
    e->motion_ctrl |= 0x10;
    frames(e, 2);
    long after_gas = e->phase;
    e->motion_ctrl &= ~0x10;
    TObjEnemy_set_phase(e, 9);
    g_rand = 0.5f;
    frames(e, 5);
    check(32, after_gas == 3 && e->phase == 8);

    // 33-36. recul et suites
    TObjEnemy_set_phase(e, 2);
    ((Fn)e->vt[2 + 70])(e);
    check(33, e->phase == 10 && e->motion_index == 5 && last_se == EXT167B_SE + 5);
    e->max_hp = 100;
    e->current_hp = 90;
    e->flinch_return_phase = 3;
    e->motion_ctrl |= 0x10;
    g_rand = 0.04f;
    frame(e);
    long p_curse = e->phase;
    TObjEnemy_set_phase(e, 10);
    g_rand = 0.5f;
    frame(e);
    long p_back = e->phase;
    TObjEnemy_set_phase(e, 10);
    e->current_hp = 19;
    frame(e);
    long p_low = e->phase;
    check(34, p_curse == 7 && p_back == 3 && p_low == 3);
    // charge entre 1/5 et 1/2 des PV
    put_player(100.0f);
    e->target_entity = &player;
    e->target_pos = player.pos;
    TObjEnemy_set_phase(e, 10);
    e->current_hp = 50;
    g_wall_at_100 = 0;
    frame(e);
    e->motion_ctrl &= ~0x10;
    check(35, e->phase == 6 && e->step == 0 && probe_on == 1 && g_max_probe == 100.0f);
    frames(e, 9);
    check(36, e->step == 1 && e->motion_index == 1 && (e->meri_flags & 0x20) && (e->spheres->flags & 0xE00) == 0xE00
              && last_se == EXT167B_SE + 7);
    // 37-39. course : sonde, pas, joueur heurté une fois, arrêt après 200, ralenti
    g_collide = 1;
    recv_calls = 0;
    frame_at = 5.0f;
    once_n = 0;
    frame(e);
    frame_at = -1.0f;
    frames(e, 3);
    check(37, near_eq(g_max_probe, 81.0f) && near_eq(moved, 2.7f) && recv_calls == 1 && recv_kind == 0
              && recv_power == 11.0f && (player.entity_flags & 0x600) == 0x600 && step_se == EXT167B_SE
              && once_n == 1 && once_ids[0] == 0xF3);
    g_collide = 0;
    long n = 4;
    while (e->step == 1 && n < 200) {
        frame(e);
        n++;
    }
    check(38, n == 75 && e->step == 2 && !(e->meri_flags & 0x20));
    frames(e, 10);
    long s3 = e->step;
    frame(e);
    check(39, s3 == 3 && moved < 1.0f && e->phase == 3 && probe_on == 0 && (e->spheres->flags & 0xE00) == 0);
    e->pos.x = 0.0f;
    e->pos.z = 0.0f;

    // 40-41. malédiction : effet sur le joueur, PT à zéro
    TObjEnemy_set_phase(e, 7);
    long inv = (e->entity_flags & 0x04000000) != 0;
    put_player(50.0f);
    cam.eye.x = 0.0f;
    cam.eye.y = 14.0f;
    cam.eye.z = 150.0f;
    frames(e, 6);
    at = pool_used;
    frame(e);
    MeriCurse *c = (MeriCurse *)(pool + at);
    long tp_before = player.current_tp;
    frame(c);
    check(40, inv && e->timer == 1 && last_se == EXT167B_SE + 6 && c->target == &player && c->ptcl
              && near_eq(last_ptcl_pos.z, 70.0f) && near_eq(last_ptcl_pos.y, 14.0f));
    frames(c, 9);
    long c9 = c->flags & 1;
    frame(c);
    frames(e, 19);
    long tp_after = player.current_tp;
    frames(e, 5);
    check(41, tp_before == 77 && !c9 && (c->flags & 1) && tp_after == 0 && e->phase == 3
              && !(e->entity_flags & 0x04000000));

    // 42-43. rendu : textures de la variante le temps du dessin, fondu
    e->meri_flags &= ~8;
    draws = 0;
    shadow_calls = 0;
    ((Fn)e->vt[2 + 2])(e);
    unsigned long t0 = tex_seen;
    ((Fn)m1->vt[2 + 2])(m1);
    unsigned long t1 = tex_seen;
    ((Fn)m2->vt[2 + 2])(m2);
    check(42, draws == 3 && shadow_calls == 3 && t0 == 100 && t1 == 103 && tex_seen == 106 && tex[0].texaddr == 100
              && tex[2].texaddr == 102 && _nj_control_3d_flag_ == 0x401);
    fade_draws = 0;
    e->meri_flags |= 8;
    ((Fn)e->vt[2 + 2])(e);
    e->meri_flags &= ~8;
    near_cam = 1;
    ((Fn)e->vt[2 + 2])(e);
    near_cam = 0;
    edit = 1;
    ((Fn)m2->vt[2 + 2])(m2);
    frame(m2);
    edit = 0;
    check(43, fade_draws == 2 && draws == 5 && object_draws == 1 && tex_seen == 106);

    // 44. immobilisé pendant l'apparition : montré et mis au repos
    m1->phase = 1;                                     // le cas 24 l'avait mis en crachat
    immob = 1;
    frame(m1);
    immob = 0;
    check(44, m1->phase == 2 && fade_shown == 1);

    // 45. mort : expérience, effet, enfoncement, destruction
    ((Fn)e->vt[2 + 71])(e);
    ((Fn)e->vt[2 + 71])(e);
    e->motion_ctrl |= 0x10;
    frame(e);
    long spot = dead_spots;
    n = 0;
    while (e->phase == 11 && n < 1000) {
        frame(e);
        n++;
    }
    frame(e);
    check(45, defeated == 1 && spot == 1 && n >= 300 && n <= 303 && e->phase == 12 && (e->flags & 1)
              && last_se == EXT167B_SE + 4);

    // 46. libération
    freed = 0;
    MeriObj *tr = e->traces[1];
    ((Dtor)e->vt[2])(e, 1);
    ext167b_mericarol_release_assets();
    check(46, freed == 1 && (tr->flags & 1) && e->probe == 0 && points_freed == 3 && bml_released == 2 && make(0) == 0);
    return nres;
}

}
