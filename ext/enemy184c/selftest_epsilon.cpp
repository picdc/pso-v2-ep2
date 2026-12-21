// Phase 184, lot C : essai de epsilon.cpp sous qemu-sh4, sans le jeu.
// tools/dc/enemy184c.py --selftest compile ce fichier avec epsilon.cpp et bp184c.cpp (mwshc), les lie à 0x10001000
// et lance le tout sous qemu-sh4 (mode utilisateur). Les fonctions du jeu sont remplacées par des bouchons : ceux de
// ce fichier imitent le jeu ou enregistrent leurs arguments ; les autres ne font rien.
// Ce qui est essayé : fichier absent ou incomplet, chargement, création du corps et des quatre gardes (identifiants,
// liste triée), toutes les phases des deux classes, boucliers, coups reçus, mort, rendu, libération.
// Ce qui ne l'est pas : le vrai décor, les vraies collisions, le vrai dessin, le son.
// Pas dans le manifeste : ce n'est pas une source de l'extension.
// @cases 46
// @flags -O4
#include "include/enemy184c.h"
#include "include/epsilon.h"

extern "C" {

// ---- globales du jeu ---------------------------------------------------------------------------
struct THeap { long f; };
static THeap heap0;
THeap *obj_heap = &heap0;
void *tl_04, *tl_07;
unsigned long difficulty = 0;
long num_players = 1, num_enemies;
EpBase *entity_list[32];
EpBase *collision_hit_list[16];
static unsigned long dc_ptcl[0x100 * EXT184C_PTCL_WORDS];
unsigned long *particle_entries = dc_ptcl;
unsigned long _nj_control_3d_flag_ = 0x401;
unsigned long saved_nj_control_3d_flag;
void *TObjEneDD_ST_vtable[2 + 110];
extern const unsigned long *const ext184c_bp_table = 0;      // replis DC
extern const unsigned long *const ext184c_ptcl_table = 0;

void stub_generic(void) {}

// ---- état des bouchons -------------------------------------------------------------------------
static char pool[0x18000];
static unsigned long pool_used;
static long freed, alloc_fail_after = -1;
static const BmlDesc184c *bml_desc;
static long bml_fail, bml_released;
static unsigned char plists[7][8];
static NjModel models[7];
static NjObject objects[7];
static NjTexName tex0;
static NjTexList texlist0 = { &tex0, 1 };
static BmlEntry entries[7];
static NjMotion motion_data[4];
static MotionEntry motions[4];
static long points_made, points_freed, breaks_made, breaks_freed, node_asked;
static Vec3f claw_points[2] = { { 10.0f, 5.0f, 0.0f }, { -10.0f, 5.0f, 0.0f } };
static char stats0[0x40];
static long bp_idx[8], bp_n;
static void *fade_vt[2 + 9];
static long fade_in, fade_out, fade_begin, fade_frames, near_cam;
static long last_se, se_mask, hit_se;
static long keep_hum, keep_other[16];
static long ptcl_made, rt_index;
static const void *last_ptcl_entry;
static float g_rand = 0.6f;
static long g_target, immob, g_confused, g_view_blocked, g_decor, g_edit, g_online;
static long untarget, target, resets, cleared_damage, defeated, broke, exploded, f8;
static void *broke_table;
static long draws, easy, rings, lines, shields, shadows;
static unsigned long last_tint;
static float ring_scale, shield_frame_seen;
static float moved_k;
static long g_collide, g_push, miss;
static EpSphere spheres_store[64];
static long sphere_n;
static long phys, recv, precv;
static EpBase player, player2;
static void *player_vt[2 + 45];
static long p_hits, p_kind, p_knocks, p_is_dead;
static float p_power;

static void *bump(unsigned long n) {
    if (alloc_fail_after == 0)
        return 0;
    if (alloc_fail_after > 0)
        alloc_fail_after--;
    void *p = pool + pool_used;
    pool_used += (n + 31) & ~31;
    for (unsigned long i = 0; i < n; i++)
        ((char *)p)[i] = 0x5A;                    // mémoire sale : un champ oublié se voit
    return p;
}
static void zero(void *p, unsigned long n) {
    for (unsigned long i = 0; i < n; i++)
        ((char *)p)[i] = 0;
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
void *TObjColli_ctor(void *o, void *parent) { zero(o, 0xE4); return o; }
void *TObjEneDD_ST_ctor(void *o, void *parent) { zero(o, 0x3DC); return o; }

// liste des entités triée par identifiant (8C054178)
static long entity_n;
static void list_insert(EpBase *e) {
    long i = entity_n++;
    for (; i > 0 && entity_list[i - 1]->entity_id > e->entity_id; i--)
        entity_list[i] = entity_list[i - 1];
    entity_list[i] = e;
    if (e->entity_id >= 0x1000)
        num_enemies++;
}
static void list_remove(EpBase *e) {
    long j = 0;
    for (long i = 0; i < entity_n; i++)
        if (entity_list[i] != e)
            entity_list[j++] = entity_list[i];
        else if (e->entity_id >= 0x1000)
            num_enemies--;
    entity_n = j;
}
EpBase *get_entity_by_id(unsigned short id) {
    for (long i = 0; i < entity_n; i++)
        if (entity_list[i]->entity_id == id)
            return entity_list[i];
    return 0;
}
void *TObjEneDD_ST_dtor(void *o, short del) { list_remove((EpBase *)o); return o; }
void TObjEnemy_init_position(void *o) {
    EpBase *e = (EpBase *)o;
    e->prev_pos = e->spawn_pos = e->pos;
    list_insert(e);
}
void TObjEnemy_init_as_child(void *o, void *parent) {
    EpBase *e = (EpBase *)o;
    e->pos.x = e->pos.y = e->pos.z = 0.0f;
    e->room = ((EpBase *)parent)->room;
    e->wave = ((EpBase *)parent)->wave;
}
struct Rec { float x, y, z, p1, p2, p3, p4; };
void TObjEnemy_call_init_from_enemy_entry(void *o, void *rec) {
    EpBase *e = (EpBase *)o;
    Rec *r = (Rec *)rec;
    e->pos.x = r->x;
    e->pos.y = r->y;
    e->pos.z = r->z;
    e->entry_param1 = r->p1;
    e->entry_param2 = r->p2;
    e->entry_param3 = r->p3;
    e->entry_param4 = r->p4;
    e->entity_id = 0x1010;
    e->index = 7;
    e->room = 3;
    e->wave = 2;
}

void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c) {
    BinModel *bm = (BinModel *)m;
    bml_desc = (const BmlDesc184c *)desc;
    bm->entry = 0;
    bm->motion = 0;
    if (bml_fail == 1)
        return;
    for (long i = 0; i < 7; i++) {
        models[i].plist = plists[i];
        objects[i].model = &models[i];
        entries[i].object = &objects[i];
    }
    if (bml_fail == 2)
        entries[6].object = 0;
    entries[0].texlist = &texlist0;
    for (long j = 0; j < 4; j++) {
        motion_data[j].frames = 30;
        motions[j].motion = &motion_data[j];
    }
    bm->entry = entries;
    bm->motion = motions;
}
void TBinModel_release(void *m, long a) { bml_released++; }
EpPointTable *motion_point_table_init(EpPointTable *t, long ch, float a, float b, float step) {
    t->points = claw_points;
    points_made++;
    return t;
}
void *motion_point_table_dtor(EpPointTable *t, short del) { points_freed++; return t; }
void motion_point_table_fill_nodes(EpPointTable *t, NjObject *o, void *motion, long n0, long n1) {
    node_asked = node_asked << 8 | n1;
}
void node_point_table_init(void *t, NjObject *o) { breaks_made++; }
void node_point_table_dtor(void *t, short del) { breaks_freed++; }
NjObject *object_tree_get_node(NjObject *o, long n) { return o; }
void *battle_param_get_stats(long k) { bp_idx[bp_n++ & 7] = k; return stats0; }
void *battle_param_get_attack_data(long k) { return stats0; }
void *battle_param_get_resist_data(long k) { return stats0; }

// fondus : niveau 2 = plein
static void f_frames(EpFade *f, long n) { fade_frames = n; }
static void f_show(EpFade *f) { f->level = 2.0f; }
static long f_is_out(EpFade *f) { return fade_out; }
static long f_is_in(EpFade *f) {
    f->level = fade_in ? 2.0f : 1.0f;
    return fade_in;
}
static void f_begin(EpFade *f) { fade_begin++; }
void *TMaterialFadeAdditive_ctor(EpFade *f) { f->vt = fade_vt; f->level = 0.0f; return f; }
void *TMaterialFadeAlpha_ctor(EpFade *f) { f->vt = fade_vt; f->level = 0.0f; return f; }
void enemy_fade_start_appear(EpFade *f) { f->level = -6.0f; }
long camera_fade_check(EpFade *f, Vec3f *p) { return near_cam; }

void *TParticleCtrl_ctor4(void *c, Vec3f *p, const long *ang, const void *entry, long mode, long delay, long limit,
                          long own, unsigned short flags) {
    zero(c, 0x68);
    ptcl_made++;
    last_ptcl_entry = entry;
    return c;
}

// machinerie d'état DC (TObjEnemy_set_phase 8C05A200, TObjEneDD_update_phase 8C05A188)
typedef void (*PhaseFn)(void *, long, long);
void TObjEnemy_set_phase(void *o, long p) {
    EpBase *e = (EpBase *)o;
    ((PhaseFn)e->vt[2 + 93])(e, e->phase, 5);
    ((PhaseFn)e->vt[2 + 93])(e, p, 4);
    e->phase = (short)p;
}
static void update_phase(EpBase *e) {
    ((PhaseFn)e->vt[2 + 93])(e, e->phase, 3);
    ((PhaseFn)e->vt[2 + 93])(e, e->phase, 0);
}
static long dd_update(EpBase *e) { return immob ? 4 : 0; }
static long in_view(EpBase *e, float a, float b) { return 1; }
static long in_view3(EpBase *e, float a, float b, float c) { return 2; }
static long is_confused(EpBase *e) { return g_confused; }
static void v_untarget(EpBase *e) { untarget++; }
static void v_target(EpBase *e) { target++; }
static void v_reset(EpBase *e) { resets++; }
static void v_miss(EpBase *e, Vec3f *p) { miss++; }
void TObjEnemy_clear_damage_state(void *e) { cleared_damage++; }
void TObjEnemy_set_drop_rt_index(void *e, long i) { rt_index = i; }
void enemy_set_ai_state(void *e, long s) {}
void enemy_on_defeated(void *e) { defeated++; }
void TObjEnemy_setup_collision_spheres(void *o, EpSphere *s, long n) {
    EpBase *e = (EpBase *)o;
    e->spheres = &spheres_store[sphere_n];
    for (long i = 0; i < n; i++)
        spheres_store[sphere_n++] = s[i];
    e->sphere_count = n;
}
void *entity_alloc_collision_spheres(void *o, EpSphere *s, long n) {
    TObjEnemy_setup_collision_spheres(o, s, n);
    return ((EpBase *)o)->spheres;
}
void entity_set_collision_flags(void *e, long i, unsigned long f) { ((EpBase *)e)->spheres[i].flags |= f; }
void entity_clear_collision_flags(void *e, long i, unsigned long f) { ((EpBase *)e)->spheres[i].flags &= ~f; }
void collision_hit_list_clear(void) {
    for (long i = 0; i < 16; i++)
        collision_hit_list[i] = 0;
}
void entity_collide_with_players(void *o) {
    EpBase *e = (EpBase *)o;
    e->spheres->flags &= ~0x100000;
    if (g_collide) {
        e->spheres->flags |= 0x100000;
        collision_hit_list[0] = &player;
    }
}
void TObjEneDD_update_collisions(void *o) {
    EpBase *e = (EpBase *)o;
    e->spheres->flags &= ~0x800000;
    if (g_push)
        e->spheres->flags |= 0x800000;
}

// cible et déplacements
long TObjEneDD_ST_check_target_or_retarget(void *o, float r) {
    ((EpBase *)o)->target_entity = g_target ? &player : 0;
    return g_target && r == 400.0f;
}
void TObjEneDD_ST_target_point_from_target(void *o) {
    EpBase *e = (EpBase *)o;
    if (e->target_entity)
        e->target_pos = e->target_entity->pos;
}
float vec3_normalize_xz(Vec3f *v) {
    float d = sq(v->x * v->x + v->z * v->z);
    if (d > 0.0f) {
        v->x /= d;
        v->z /= d;
    }
    return d;
}
void TObjEneDD_ST_update_target_direction(void *o) {
    EpBase *e = (EpBase *)o;
    e->target_dir.x = e->target_pos.x - e->pos.x;
    e->target_dir.y = 0.0f;
    e->target_dir.z = e->target_pos.z - e->pos.z;
    e->target_distance = vec3_normalize_xz(&e->target_dir);
}
void *enemy_move_slide_update_floor(void *o, float x, float z, float k) {
    EpBase *e = (EpBase *)o;
    e->pos.x += x * k;
    e->pos.z += z * k;
    moved_k = k;
    return 0;
}
static long body_steps, body_turns;
static float body_speed;
void *TObjEneDD_ST_turn_and_move_slide_snap_floor(void *e, long step, float speed) { body_steps++; body_speed = speed; return 0; }
void TObjEneDD_ST_turn_toward_target_dir(void *e, long step) { body_turns++; }
long entity_is_action_object(void *e) { return e != 0; }
long entity_is_view_blocked(void *e, Vec3f *p) { return g_view_blocked; }
long entity_find_floor(void *e, Vec3f *p, Vec3f *n) { p->y = 0.0f; return 1; }
void *csnVector(Vec3f *a, Vec3f *b, long m) { return g_decor ? b : 0; }
EpBase *get_player_by_id(long i) { return i == 0 ? &player : 0; }
void *TTecRaFoieExplosion_ctor(void *o, Vec3f *p, unsigned long t, void *parent, float size) { exploded++; return o; }
void TBreakUpMdl_create(void *t, EpBreak *p, void *tl, Vec3f *pos, long a) { broke++; broke_table = t; }
void particle_spawn_f8_at(Vec3f *p, long n) { f8++; }

long is_edit_mode(void) { return g_edit; }
long is_online_game(void) { return g_online; }
long snd_play_se_at_pos(long id, Vec3f *p, long a, long b) {
    if (id == 0x20028)
        hit_se++;
    else {
        last_se = id;
        se_mask |= 1 << (id - SE_BASE);
    }
    return 0;
}
long snd_play_se_for_owner(long id, void *o, Vec3f *p, long a, long b) { keep_other[(id - SE_BASE) & 15]++; return 0; }
float entity_rand_float(void *e) { return g_rand; }
float vec3_dist_sq_xz(Vec3f *a, Vec3f *b) { return (a->x - b->x) * (a->x - b->x) + (a->z - b->z) * (a->z - b->z); }
// angles : quatre directions suffisent ici
float atan2f(float y, float x) {
    if (y > x && y > -x)
        return 1.570796f;
    if (y < x && y < -x)
        return -1.570796f;
    return x < 0.0f ? 3.141592f : 0.0f;
}
float njSin(long a) {
    float x = (float)(short)a * (6.283184f / 65536.0f), s = x, t = x;
    for (long i = 1; i < 10; i++) {
        t *= -x * x / (float)((2 * i) * (2 * i + 1));
        s += t;
    }
    return s;
}
float njCos(long a) { return njSin(a + 0x4000); }
static Vec3f at;
void njTranslateEx(Vec3f *v) { at = *v; }
void njCalcPoint(void *m, Vec3f *v, Vec3f *out) {
    out->x = v->x + at.x;
    out->y = v->y + at.y;
    out->z = v->z + at.z;
}

// coups
float TObjAction_take_physical_damage(void *e, void *src, float k) { phys++; return 1.0f; }
float TObjAction_receive_attack(void *e, void *src, EpSphere *s, EpHit h) { recv++; return 1.0f; }
float TObjAction_receive_player_attack(void *e, void *src, EpSphere *s) { precv++; return 1.0f; }
static float p_recv(void *t, void *src, EpSphere *s, EpHit h) {
    p_hits++;
    p_kind = h.kind;
    p_power = h.power;
    return 5.0f;
}
static void p_knock(void *t, void *src) { p_knocks++; }
static long p_dead(void *t) { return p_is_dead; }

// dessin
void entity_draw_simple_motion(void *e) { draws++; }
void entity_draw_easy_motion(void *e) { easy++; }
void enemy_draw_tinted(void *e, unsigned long c) { last_tint = c; }
void TObjEneDD_draw_ground_shadow(void *e, Vec3f *s) { shadows++; }
void njCnkSimpleDrawObject(NjObject *o) { rings += o == &objects[4]; }
void njScale(void *m, float x, float y, float z) { ring_scale = x; }
void njCnkSimpleDrawMotion(NjObject *o, NjMotion *m, float f) { shields += o == &objects[3]; shield_frame_seen = f; }
void njDrawLine3D(EpLine *l, long n, unsigned long a) { lines += l->num == 2 && n == 1; }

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
static int near_eq(float a, float b) { float d = a - b; return d < 0.02f && d > -0.02f; }
typedef void (*Fn)(void *);
typedef void *(*Dtor)(void *, short);
typedef float (*Phys)(void *, void *, float);
typedef float (*Recv)(void *, void *, EpSphere *, EpHit);
typedef float (*PRecv)(void *, void *, EpSphere *);
static float hit_kind(void *e, long k) {
    EpHit h;
    h.kind = k;
    h.power = 10.0f;
    return ((Recv)((EpBase *)e)->vt[2 + 25])(e, &player, 0, h);
}

// une image : toutes les entités, puis les destructions demandées
static void tick(void) {
    EpBase *l[32];
    long n = entity_n, i;
    for (i = 0; i < n; i++)
        l[i] = entity_list[i];
    for (i = 0; i < n; i++)
        if (l[i]->entity_id >= 0x1000 && !(l[i]->flags & 1))
            ((Fn)l[i]->vt[2 + 1])(l[i]);
    for (i = 0; i < n; i++)
        if (l[i]->entity_id >= 0x1000 && (l[i]->flags & 1))
            ((Dtor)l[i]->vt[2 + 0])(l[i], 1);
}
static long run_to(EpBase *e, long phase, long max) {        // images jusqu'à la phase, -1 sinon
    for (long i = 0; i <= max; i++) {
        if (e->phase == phase)
            return i;
        tick();
    }
    return -1;
}
static void render(void *o) { ((Fn)((EpBase *)o)->vt[2 + 2])(o); }
static Epsilon *make(float p1, float p3) {
    Rec r = { 100.0f, 0.0f, 50.0f, 0.0f, 0.0f, 0.0f, 0.0f };
    r.p1 = p1;
    r.p3 = p3;
    return (Epsilon *)ext184c_epsilon_create(&r);
}
static EpGuard *guard(long i) { return (EpGuard *)get_entity_by_id((unsigned short)(0x1011 + i)); }
static long sorted(void) {
    for (long i = 1; i < entity_n; i++)
        if (entity_list[i - 1]->entity_id >= entity_list[i]->entity_id)
            return 0;
    return 1;
}

long selftest_main(unsigned long *out) {
    long i, n;
    res = out;
    for (i = 0; i < 2 + 110; i++)
        TObjEneDD_ST_vtable[i] = (void *)stub_generic;
    void **v = TObjEneDD_ST_vtable + 2;
    v[11] = (void *)in_view;
    v[12] = (void *)in_view3;
    v[31] = (void *)v_miss;
    v[64] = (void *)v_reset;
    v[89] = (void *)dd_update;
    v[91] = (void *)update_phase;
    v[93] = 0;                                    // nul dans le jeu
    v[101] = (void *)v_untarget;
    v[102] = (void *)v_target;
    v[105] = (void *)is_confused;
    for (i = 0; i < 2 + 9; i++)
        fade_vt[i] = (void *)stub_generic;
    fade_vt[2 + 1] = (void *)f_frames;
    fade_vt[2 + 2] = (void *)f_show;
    fade_vt[2 + 4] = (void *)f_is_out;
    fade_vt[2 + 5] = (void *)f_is_in;
    fade_vt[2 + 6] = (void *)f_begin;
    for (i = 0; i < 2 + 45; i++)
        player_vt[i] = (void *)stub_generic;
    player_vt[2 + 25] = (void *)p_recv;
    player_vt[2 + 27] = (void *)p_knock;
    player_vt[2 + 42] = (void *)p_dead;
    player.vt = player_vt;
    player.pos.x = 100.0f;
    player.pos.z = 100.0f;
    player.center = player.pos;
    list_insert(&player);

    // 1-4. fichier absent, fichier incomplet, chargement
    bml_fail = 1;
    ext184c_epsilon_load_assets();
    check(1, bml_released == 1 && make(0.0f, 0.0f) == 0);
    bml_fail = 2;
    ext184c_epsilon_load_assets();
    check(2, bml_released == 2 && make(0.0f, 0.0f) == 0);
    bml_fail = 0;
    ext184c_epsilon_load_assets();
    check(3, same(bml_desc->file, "zone184c_epsilon.bml") && bml_desc->model_count == 7 && bml_desc->motion_count == 4
             && points_made == 2 && breaks_made == 2 && node_asked == 0x263A);
    check(4, bp_n == 2 && bp_idx[0] == 0x23 && bp_idx[1] == 0x24);

    // 5-9. création
    alloc_fail_after = 0;
    check(5, make(0.0f, 0.0f) == 0 && entity_n == 1);      // plus de mémoire
    alloc_fail_after = -1;
    Epsilon *e = make(0.0f, 0.0f);
    check(6, sizeof(EpBase) == 0x3DC && sizeof(Epsilon) == 0x498 && sizeof(EpGuard) == 0x444 && e->size == 0x498
             && near_eq(e->speed, 0.5f) && e->turn == 512 && e->beam_frames == 600 && e->open_frames == 600
             && e->color == 2 && rt_index == 0x54);
    n = 1;
    for (i = 0; i < 4; i++) {
        EpGuard *g = guard(i);
        if (g == 0 || e->guards[i] != 0x1011 + i || g->index != 8 + i || g->room != 3 || g->wave != 2
            || g->body_id != 0x1010 || !(g->bits & 0x10) || !near_eq(g->pos.x, 100.0f)
            || g->spheres->flags != 0x110023 || g->probe == 0 || g->probe->spheres->r0 != 36.0f)
            n = 0;
    }
    check(7, n && entity_n == 6 && sorted());
    check(8, e->phase == 0 && e->bits == 0x43 && e->model == &objects[0] && !(e->spheres[0].flags & 1)
             && (e->spheres[1].flags & 1));
    check(9, same(((const char *(*)(void *))e->vt[2 + 13])(e), "Epsilon")
             && same(((const char *(*)(void *))guard(0)->vt[2 + 13])(guard(0)), "Epsigard"));

    // 10-12. attente, apparition, immobilisation
    tick();
    render(e);
    check(10, e->phase == 0 && (e->bits & 0x80) && draws == 0 && keep_other[0] == 1);
    g_target = 1;
    tick();
    long p1 = e->phase;
    immob = 1;
    tick();
    immob = 0;
    check(11, p1 == 1 && e->phase == 0);
    tick();
    tick();
    render(e);
    check(12, e->phase == 1 && fade_begin == 1 && draws == 1 && e->pos.x == 100.0f);
    fade_in = 1;
    tick();
    check(13, e->phase == 2 && e->bits == 0x42);

    // 14-19. rayon
    player.pos.z = 80.0f;
    player.center = player.pos;
    e->bits &= ~0x100;
    for (i = 0; i < 3; i++)
        tick();
    check(14, e->aim_id == 0 && e->aim_step == 1 && (e->bits & 0x100) && body_steps > 0 && near_eq(body_speed, 0.5f)
              && near_eq(e->aim.z, 54.5f) && keep_other[8] == 3);
    render(e);
    check(15, lines == 1 && plists[0][4] == 0 && plists[0][5] == 255 && plists[0][6] == 255);      // jaune
    for (i = 0; i < 208 + 50; i++)
        tick();
    check(16, e->aim_step == 3 && exploded == 1 && p_hits == 1 && p_kind == 1 && p_power == 500.0f
              && (player.entity_flags & 0x600) == 0x600 && hit_se == 1 && last_se == SE_BASE + 9);
    player.entity_flags = 0;
    g_view_blocked = 1;
    e->aim_step = 1;
    e->aim_id = 0;
    tick();
    check(17, e->aim_step == 0 && e->aim_id == 0xFFFF && !(e->bits & 0x100));
    g_view_blocked = 0;
    player2 = player;                              // deux joueurs : rangs 2, 0, 1, 3 modulo 2
    player2.entity_id = 1;
    player2.center.z = 350.0f;
    list_insert(&player2);
    num_players = 2;
    n = 0;
    for (i = 0; i < 4; i++) {
        e->aim_step = 0;
        e->aim_count = i;                          // tirage i + 1 : 0, 1, 1, 2 -> 0, 1, 1, 0
        tick();
        n = n * 10 + e->aim_id;
    }
    check(18, n == 110);
    player2.entity_flags = 0x800;                  // à terre : plus visé
    e->aim_step = 0;
    e->aim_count = 1;
    tick();
    check(19, e->aim_id == 0 && sorted());
    list_remove(&player2);
    num_players = 1;

    // 20-23. ouverture : les gardes sortent
    e->aim_step = 0;
    e->beam_timer = 1;
    tick();
    tick();
    check(20, e->phase == 3 && e->beam_timer == 600 && last_se == SE_BASE + 7);
    EpGuard *g = guard(0);
    float z0 = g->pos.z;
    check(21, !(e->bits & 2) && e->model == &objects[1] && (e->spheres[0].flags & 1) && !(e->spheres[1].flags & 1)
              && g->phase == 1 && resets == 4 && !(g->bits & 0x100) && near_eq(moved_k, 2.0f));
    n = run_to(e, 4, 70);
    check(22, n > 15 && n < 60 && g->pos.z > z0 - 3.0f && g->pos.z < z0 + 3.0f && g->pos.x > 150.0f);
    tick();
    check(23, g->phase == 2 && guard(3)->phase == 2 && (g->bits & 4) && (e->bits & 0x400) && g->angle_y > 0x3F00);

    // 24-25. orbite ; bloqué par un joueur
    for (i = 0; i < 100; i++)
        tick();
    float dx = g->pos.x - 100.0f, dz = g->pos.z - 50.0f, r = sq(dx * dx + dz * dz);
    check(24, r > 44.0f && r < 56.0f && near_eq(moved_k, 1.5f));
    g_push = 1;
    tick();
    tick();
    long o1 = g->orbit;
    tick();
    long held = e->bits & 0x20;
    g_push = 0;
    long stopped = g->orbit == o1;
    tick();
    tick();
    check(25, held && stopped && g->orbit != o1 && !(e->bits & 0x20));

    // 26-29. boucliers
    g_rand = 0.99f;                                // ligne 19 : les quatre
    e->bits |= 0x400;
    for (i = 0; i < 4; i++)
        guard(i)->bits &= ~0x20;
    e->shield_timer = 1;
    long made = ptcl_made;
    tick();
    check(26, (guard(0)->bits & 0x20) && (guard(3)->bits & 0x20) && !(e->bits & 0x400) && ptcl_made == made + 4
              && last_ptcl_entry == dc_ptcl + 0xD0 * EXT184C_PTCL_WORDS);
    g_collide = 1;
    p_hits = p_knocks = 0;
    tick();
    check(27, p_hits == 4 && p_knocks == 4 && p_kind == 3 && p_power == 300.0f);       // jaune : foudre
    p_is_dead = 1;
    tick();
    check(28, p_hits == 4);
    g_collide = p_is_dead = 0;
    for (i = 0; i < 10; i++)
        tick();
    render(g);
    long sh = shields;
    for (i = 0; i < 42; i++)
        tick();
    check(29, sh == 1 && !(g->bits & 0x20) && g->shield_ptcl == 0 && keep_other[2] > 0);

    // 30-33. coups sur le corps ouvert
    g_rand = 0.0f;                                 // plus de boucliers
    miss = 0;
    hit_kind(e, 3);                                // sa couleur
    check(30, miss == 1 && recv == 0 && hit_kind(e, 1) == 1.0f && recv == 1);
    player.special_type = 10;
    ((PRecv)e->vt[2 + 26])(e, &player, 0);
    long m1 = miss;
    player.special_type = 9;
    ((PRecv)e->vt[2 + 26])(e, &player, 0);
    ((PRecv)e->vt[2 + 26])(e, 0, 0);
    check(31, m1 == 2 && precv == 1 && miss == 3);
    ((Phys)e->vt[2 + 24])(e, &player, 1.0f);
    check(32, phys == 1);
    ((Fn)e->vt[2 + 70])(e);
    long p8 = e->phase;
    tick();
    render(e);
    long t1 = last_tint == 0xFF220000;
    n = run_to(e, 4, 30);
    check(33, p8 == 8 && t1 && n > 10 && cleared_damage == 1 && (e->bits & 0x10));
    tick();
    check(34, e->step == 1 && e->timer == 29);
    for (i = 0; i < 31; i++)
        tick();
    check(35, e->step == 0 && !(e->bits & 0x10));

    // 36. gardes invulnérables
    miss = 0;
    recv = 0;
    ((Phys)g->vt[2 + 24])(g, &player, 1.0f);
    ((PRecv)g->vt[2 + 26])(g, &player, 0);
    hit_kind(g, 1);
    hit_kind(g, 20);
    check(36, miss == 3 && recv == 1);

    // 37-39. fermeture, anneau, couleur suivante
    e->open_timer = 1;
    n = run_to(e, 5, 5);
    check(37, n > 0 && e->close_ptcl && e->open_timer == 600);
    fade_out = 1;
    n = run_to(e, 6, 120);
    check(38, n > 60 && g->phase == 0 && (g->bits & 0x10) && near_eq(g->pos.x, 100.0f) && fade_frames == 20
              && e->close_ptcl == 0 && e->model == &objects[0] && (e->bits & 0x42) == 0x42 && e->ring_ptcl);
    tick();
    for (i = 0; i < 44; i++)
        tick();
    render(e);
    check(39, rings == 1 && near_eq(ring_scale, 1.0f) && e->color == 3 && e->rgb.y < 200.0f && e->rgb.y > 60.0f
              && e->rgb.z > 60.0f && plists[4][6] == 255);
    n = run_to(e, 2, 60);
    check(40, n > 20 && e->ring_ptcl == 0 && e->rgb.y == 0.0f && e->rgb.z == 255.0f && last_se == SE_BASE + 4);
    miss = 0;
    recv = 0;
    ((Phys)e->vt[2 + 24])(e, &player, 1.0f);       // fermé
    hit_kind(e, 1);
    hit_kind(e, 20);
    ((Fn)e->vt[2 + 70])(e);
    check(41, miss == 2 && recv == 1 && e->phase == 2);

    // 42. disparition : effacé, retour au départ ; cible revenue avant
    fade_out = 0;
    g_target = 0;
    e->pos.x = 130.0f;
    tick();
    tick();
    long p7 = e->phase;
    fade_out = 1;
    n = run_to(e, 0, 5);
    long back = near_eq(e->pos.x, 100.0f) && (e->bits & 1);
    g_target = 1;
    TObjEnemy_set_phase(e, 7);
    e->bits &= ~0x80;
    tick();
    tick();
    check(42, p7 == 7 && n > 0 && back && e->phase == 2);

    // 43-44. mort : les gardes dehors explosent, les rangés partent ; le corps les attend
    e->beam_timer = 1;
    e->aim_step = 0;
    n = run_to(e, 4, 80);
    tick();
    TObjEnemy_set_phase(guard(3), 3);
    tick();                                        // rangé
    broke = f8 = 0;
    ((Fn)e->vt[2 + 71])(e);
    tick();
    long gone = guard(3) == 0 && guard(0)->phase == 4;
    for (i = 0; i < 18; i++)
        tick();
    long body_here = get_entity_by_id(0x1010) == e;
    tick();
    tick();
    check(43, n > 0 && defeated == 1 && gone && f8 == 3 && body_here && broke == 4);
    freed = 0;
    tick();
    tick();
    tick();
    check(44, entity_n == 1 && num_enemies == 0 && freed >= 1);

    // 45. corps détruit d'office : ses gardes le suivent ; fondu de caméra, en ligne, mode édition
    Epsilon *e2 = make(-3.0f, -30.0f);
    long par = e2->speed == 0.0f && e2->beam_frames == 150;
    e2->fade.level = 2.0f;
    e2->bits &= ~1;
    g_online = near_cam = 1;
    long b0 = fade_begin;
    render(e2);
    long cam = easy == 1 && fade_begin == b0 + 1;
    g_edit = 1;
    render(e2);
    tick();
    long ed = easy == 1 && e2->phase == 0;
    g_edit = g_online = near_cam = 0;
    ((Dtor)e2->vt[2 + 0])(e2, 1);
    long flagged = guard(0)->flags & 1;
    tick();
    check(45, par && cam && ed && flagged && entity_n == 1);

    // 46. libération
    long rel = bml_released;
    ext184c_epsilon_release_assets();
    ext184c_epsilon_release_assets();
    check(46, points_freed == 2 && breaks_freed == 2 && bml_released == rel + 1 && make(0.0f, 0.0f) == 0);
    return nres;
}

}
