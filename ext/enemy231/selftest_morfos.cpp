// Phase 231 (scratch/p231/doc.md) : essai de morfos.cpp sous qemu-sh4, sans le jeu.
// tools/dc/enemy231.py --selftest compile ce fichier avec morfos.cpp et gc_none.cpp (mwshc), les lie à 0x10001000
// et lance le tout sous qemu-sh4 (mode utilisateur). Les fonctions du jeu sont remplacées par des bouchons : ceux de
// ce fichier imitent le jeu ou enregistrent leurs arguments ; les autres ne font rien.
// Ce qui est essayé : chargement, fichier absent, fiches, paramètres de placement, chaque phase, défilement des
// textures, bras, tir, coups reçus (face, dos, mur), toupie, mort, rendu (nœuds 6 et 10, mur, ombre, eau),
// immobilisation, confusion, mode édition, Ultimate, libération.
// Ce qui ne l'est pas : le vrai décor, les vraies collisions, le vrai dessin, le son.
// Pas dans le manifeste : ce n'est pas une source de l'extension.
// @cases 32
// @flags -O4
#include "include/enemy231.h"

extern "C" {

// ---- globales du jeu ---------------------------------------------------------------------------
struct THeap { long f; };
static THeap heap0;
THeap *obj_heap = &heap0;
void *tl_04, *tl_06;
long num_players = 1;
MorfObj *entity_list[64];
static long entity_count;
static unsigned long dc_ptcl[0x200 * EXT231_PTCL_WORDS];
unsigned long *particle_entries = dc_ptcl;
unsigned long difficulty = 0;
unsigned long frame_counter = 1;
unsigned long _nj_control_3d_flag_ = 0xC11;
void *TObjEneDD_ST_vtable[2 + 110];
void *TObjMotion_vtable[2 + 15];
void *TObject_vtable[2 + 5];

void stub_generic(void) {}

// divisions entières de la bibliothèque (8C18EEBC __l_modu, __l_divs) : r4 / r5, sans '/' ni '%'
static unsigned long udiv(unsigned long a, unsigned long b, unsigned long *rem) {
    unsigned long q = 0, r = 0;
    for (long i = 31; i >= 0; i--) {
        r = r << 1 | (a >> i & 1);
        if (r >= b) {
            r -= b;
            q |= 1UL << i;
        }
    }
    *rem = r;
    return q;
}
unsigned long _l_modu(unsigned long a, unsigned long b) {
    unsigned long r;
    udiv(a, b, &r);
    return r;
}
long _l_divs(long a, long b) {
    unsigned long r;
    unsigned long q = udiv(a < 0 ? -a : a, b < 0 ? -b : b, &r);
    return (a < 0) != (b < 0) ? -(long)q : (long)q;
}

// ---- calcul ------------------------------------------------------------------------------------
#define PI 3.14159265f
static float root(float x) {
    if (x <= 0.0f)
        return 0.0f;
    float r = x > 1.0f ? x : 1.0f;
    for (long i = 0; i < 30; i++)
        r = 0.5f * (r + x / r);
    return r;
}
static float sin_r(float x) {
    while (x > PI)
        x -= 2.0f * PI;
    while (x < -PI)
        x += 2.0f * PI;
    float t = x, s = x;
    for (long k = 1; k < 8; k++) {
        t = -t * x * x / (float)((2 * k) * (2 * k + 1));
        s += t;
    }
    return s;
}
float njSin(long a) { return sin_r((float)(a & 0xFFFF) * (2.0f * PI / 65536.0f)); }
float njCos(long a) { return njSin(a + 0x4000); }
static float atan_r(float x) {                    // |x| quelconque
    long halves = 0;
    while (x > 0.25f || x < -0.25f) {
        x = x / (1.0f + root(1.0f + x * x));
        halves++;
    }
    float t = x, s = x;
    for (long k = 1; k < 8; k++) {
        t = -t * x * x;
        s += t / (float)(2 * k + 1);
    }
    while (halves-- > 0)
        s *= 2.0f;
    return s;
}
float atan2f(float y, float x) {
    if (x > 0.0f)
        return atan_r(y / x);
    if (x < 0.0f)
        return y >= 0.0f ? atan_r(y / x) + PI : atan_r(y / x) - PI;
    return y > 0.0f ? PI / 2 : y < 0.0f ? -PI / 2 : 0.0f;
}
float fabsf(float x) { return x < 0.0f ? -x : x; }
float floorf(float x) {
    long i = (long)x;
    return (float)(x < (float)i ? i - 1 : i);
}
long angle_diff_s16(long a, long b) { return (short)((b & 0xFFFF) - (a & 0xFFFF)); }
long angle_diff_abs(long a, long b) {
    long d = angle_diff_s16(a, b);
    return d < 0 ? -d : d;
}
float vec3_dist_sq_xz(Vec3f *a, Vec3f *b) { return (a->x - b->x) * (a->x - b->x) + (a->z - b->z) * (a->z - b->z); }
float vec3_normalize_xz(Vec3f *v) {
    float d = root(v->x * v->x + v->z * v->z);
    v->x = d > 0.0f ? v->x / d : 0.0f;
    v->y = 0.0f;
    v->z = d > 0.0f ? v->z / d : 0.0f;
    return d;
}

// ---- état des bouchons -------------------------------------------------------------------------
static char pool[0x40000];
static unsigned long pool_used;
static long alloc_fail, freed, bml_fail, bml_released;
static const BmlDesc231 *bml_desc;
static BmlEntry entries[3];
static MotionEntry motions[6];
static NjObject obj_arm, obj_body, obj_body_child, obj_wall;
static NjModel mdl_child, mdl_wall;
static short body_list[40], wall_list[16];
static long bp_idx[16], bp_n;
static MorfMove move0;
static char stats0[0x40], resist0[0x40], attack0[0x40], attack1[0x40];
static void *fade_vt[2 + 9];
static long fade_in, fade_out, fade_shown, fade_draws, fade_visible = 1, near_cam, fade_frames;
static long fades_in_started, fades_out_started, appear_started, appear_fx, death_fx, dead_spots;
static long last_se, se_n, pitch_n;
static long ptcl_made, ptcl_last_mode, ptcl_last_flags, created_id, created_n;
static const void *ptcl_last_entry;
static long ptcl_rot[3];
static float frame_at = -1.0f, g_rand = 0.5f;
static long g_found, g_visible, g_wall, g_confused, g_ultimate, g_blocked_id = -1, immob, edit;
static long untarget, target, drop_rt, draws, easy, wall_draws, shadows, dark, defeated, advance_n, moves;
static long retarget_iv, los_iv, base_hits, light_set, light_restored, water;
static MorfSphere spheres_store[64];
static long sphere_n;
static MorfPoly water_poly;
static MorfFloor water_hit = { 1, &water_poly };
static MorfObj player, player2;
static void *player_vt[2 + 30];
static long hits, knocks, recvs, can_hit = 1;
static float knock_push, recv_power;
static void (*node_cb)(void *);
static long cur_node;

static void *bump(unsigned long n) {
    if (alloc_fail)
        return 0;
    void *p = pool + pool_used;
    pool_used += (n + 31) & ~31;
    for (unsigned long i = 0; i < n; i++)
        ((char *)p)[i] = 0x5A;                    // mémoire sale : un champ oublié se voit
    return p;
}
static void zero(void *p, unsigned long n) {
    for (unsigned long a = 0; a < n; a++)
        ((char *)p)[a] = 0;
}
void *THeap_heap_alloc(THeap *h, unsigned long n) { return bump(n); }
void THeap_heap_free(THeap *h, void *p) { freed++; }
void *syMalloc_wrap(unsigned long n) { return bump(n); }
void *TObject_ctor(void *o, void *parent) { zero(o, 0x20); return o; }
void *TObjMotion_ctor(void *o, void *parent) { zero(o, 0x134); return o; }
void *TObjEneDD_ST_ctor(void *o, void *parent) {
    zero(o, 0x3DC);
    ((MorfObj *)o)->entity_id = 0xFFFF;
    ((MorfObj *)o)->target_id = 0xFFFF;
    return o;
}
static void list_remove(MorfObj *e) {
    for (long i = 0; i < entity_count; i++)
        if (entity_list[i] == e) {
            for (entity_count--; i < entity_count; i++)
                entity_list[i] = entity_list[i + 1];
            entity_list[entity_count] = 0;
        }
}
void *TObjEneDD_ST_dtor(void *o, short del) { list_remove((MorfObj *)o); return o; }
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c) {
    BinModel *bm = (BinModel *)m;
    bml_desc = (const BmlDesc231 *)desc;
    zero(entries, sizeof(entries));
    bm->entry = entries;                          // le jeu alloue les tables même si le fichier manque
    bm->motion = motions;
    if (bml_fail)
        return;
    entries[0].object = &obj_arm;
    entries[1].object = &obj_body;
    entries[2].object = &obj_wall;
}
void TBinModel_release(void *m, long a) { bml_released++; }
void *battle_param_get_stats(long k) { bp_idx[bp_n++ & 15] = k; return stats0; }
void *battle_param_get_attack_data(long k) { bp_idx[bp_n++ & 15] = k; return k == 0x50 ? attack1 : attack0; }
void *battle_param_get_resist_data(long k) { bp_idx[bp_n++ & 15] = k; return resist0; }
void *battle_param_get_movement_data(long k) { bp_idx[bp_n++ & 15] = k; return &move0; }

static void f_frames(MorfFade *f, long n) { fade_frames = n; f->speed = 2.0f / (float)n; }
static void f_show(MorfFade *f) { fade_shown++; }
static long f_out(MorfFade *f) { return fade_out; }
static long f_in(MorfFade *f) { return fade_in; }
static void f_draw(MorfFade *f) { fade_draws++; }
static long f_visible(MorfFade *f) { return fade_visible; }
static void *fade_ctor(MorfFade *f) { zero(f, sizeof(MorfFade)); f->vt = fade_vt; return f; }
void *TMaterialFadeColorAlpha_ctor(MorfFade *f) { return fade_ctor(f); }
void *TMaterialFadeAdditive_ctor(MorfFade *f) { return fade_ctor(f); }
void *TMaterialFadeAlpha_ctor(MorfFade *f) { return fade_ctor(f); }
long camera_fade_check(MorfFade *f, Vec3f *p) { return near_cam; }
void enemy_fade_start_in(MorfFade *f) { fades_in_started++; }
void enemy_fade_start_out(MorfFade *f) { fades_out_started++; }
void enemy_fade_start_appear(MorfFade *f) { appear_started++; }
void enemy_play_appear_effect(Vec3f *p) { appear_fx++; }
void enemy_death_effect_e8_ec(Vec3f *p) { death_fx++; }
void TDeadSpot_Dark_create_8C108664(Vec3f *p, long a) { dead_spots++; }

void *TParticleCtrl_ctor4(void *c, Vec3f *p, const long *ang, const void *entry, long mode, long delay, long limit,
                          long own, unsigned short flags) {
    zero(c, 0x68);
    ptcl_made++;
    ptcl_last_entry = entry;
    ptcl_last_mode = mode;
    ptcl_last_flags = flags;
    for (long i = 0; i < 3; i++)
        ptcl_rot[i] = ang[i];
    return c;
}
void *TParticleCtrl_create(Vec3f *p, long id) {
    created_id = id;
    created_n++;
    void *c = bump(0x68);
    zero(c, 0x68);
    return c;
}

// machinerie d'état DC (TObjEnemy_set_phase 8C05A200, TObjEneDD_update_phase 8C05A188, update 8C05CB60)
typedef void (*Fn)(void *);
typedef void *(*Dtor)(void *, short);
typedef void (*PhaseFn)(void *, long, long);
#define CALL(e, n) (((Fn)(e)->vt[2 + (n)])(e))
static void run(MorfObj *e, long p, long ev) { ((PhaseFn)e->vt[2 + 93])(e, p, ev); }
void TObjEnemy_set_phase(void *o, long p) {
    MorfObj *e = (MorfObj *)o;
    run(e, e->phase, 5);
    run(e, p, 4);
    e->phase = (short)p;
}
static void update_phase(MorfObj *e) {
    if (e->phase == e->requested_phase)
        run(e, e->phase, 3);
    run(e, e->phase, 0);
    e->requested_phase = e->phase;
}
static long dd_update(MorfObj *e) {
    if (e->entity_flags & 0x800) {
        e->entity_flags &= ~0x800;
        CALL(e, 71);
        return 1;
    }
    if (immob)
        return 4;
    if (e->entity_flags & 0x200) {
        CALL(e, 70);
        return 2;
    }
    return 0;
}
static long in_view(MorfObj *e, float a, float b) { return 1; }
static long is_confused(MorfObj *e) { return g_confused; }
static void v_untarget(MorfObj *e) { untarget++; }
static void v_target(MorfObj *e) { target++; }
static void v_collide(MorfObj *e) { CALL(e, 94); }
static long v_edit_n;
static void v_edit(MorfObj *e) { v_edit_n++; }
void enemy_set_ai_state(void *o, long s) { ((MorfObj *)o)->resume_phase = s; }
void TObjEnemy_clear_damage_state(void *o) { ((MorfObj *)o)->entity_flags &= ~0x200; }
struct Rec { short index, children, f4, f6, f8, fA, fC, fE; Vec3f pos; float p1, p2, p3, p4; long p6; };
void TObjEnemy_call_init_from_enemy_entry(void *o, void *rec) {
    MorfObj *e = (MorfObj *)o;
    Rec *r = (Rec *)rec;
    e->pos = r->pos;
    e->spawn_pos = r->pos;
    e->entry_param1 = r->p1;
    e->entry_param2 = r->p2;
    e->entry_param3 = r->p3;
    e->entry_param4 = r->p4;
    e->entry_param6 = r->p6;
    e->entity_id = 0x1010 + r->index;
    e->set_entry = rec;
}
void TObjEnemy_init_position(void *o) {
    MorfObj *e = (MorfObj *)o;
    long i = 0, j;
    e->center = e->pos;
    while (i < entity_count && entity_list[i]->entity_id < e->entity_id)
        i++;
    for (j = entity_count++; j > i; j--)
        entity_list[j] = entity_list[j - 1];
    entity_list[i] = e;
}
MorfObj *get_entity_by_id(unsigned short id) {
    for (long i = 0; i < entity_count; i++)
        if (entity_list[i]->entity_id == id)
            return entity_list[i];
    return 0;
}
MorfObj *get_player_by_id(unsigned short id) { return id < 0x1000 ? get_entity_by_id(id) : 0; }
void TObjEnemy_setup_collision_spheres(void *o, MorfSphere *s, long n) {
    MorfObj *e = (MorfObj *)o;
    e->spheres = &spheres_store[sphere_n++ & 63];
    *e->spheres = *s;
    e->sphere_count = n;
}
void TObjEnemy_init_battle_params(void *o, void *s, void *a, void *r) {
    ((MorfObj *)o)->current_hp = 320;
    ((MorfObj *)o)->max_hp = 320;
}
void TObjEnemy_set_drop_rt_index(void *e, long i) { drop_rt = i; }
void TObjAction_take_physical_damage(void *e, void *src, float k) { base_hits++; }
void entity_set_attribute_dark(void *e) { dark++; }
void TObjEneDD_ST_init_retarget_interval(void *e, long n) { retarget_iv = n; }
void TObjEneDD_ST_init_los_check_interval(void *e, long n) { los_iv = n; }
long entity_is_alive(void *o) { return o && !(((MorfObj *)o)->entity_flags & 0x800); }
long entity_is_active_target(void *o) { return 1; }
long entity_is_action_object(void *o) { return o != 0; }
short get_entity_room_id(void *o) { return 0; }
long is_ultimate_difficulty(void) { return g_ultimate; }
float entity_rand_float(void *e) { return g_rand; }
void enemy_on_defeated(void *e) { defeated++; }
void TObjMotion_advance_motion(void *e) { advance_n++; }
long TObjMotion_frame_reached(void *e, float f) { return f == frame_at; }
long is_edit_mode(void) { return edit; }
long is_online_game(void) { return 0; }
long snd_play_se_at_pos(long id, Vec3f *p, long a, long b) { last_se = id; se_n++; return 0; }
void snd_pitch_last_se_ultimate(short d) { pitch_n += d == -256; }

// cible
static void set_target(MorfObj *e, MorfObj *t) {
    e->target_entity = t;
    e->target_id = t ? t->entity_id : 0xFFFF;
}
long TObjEneDD_ST_check_target_or_retarget(void *o, float r) {
    set_target((MorfObj *)o, g_found && r == 400.0f ? &player : 0);
    return g_found;
}
long TObjEneDD_ST_check_target_visible(void *o) {
    if (!g_visible)
        set_target((MorfObj *)o, 0);
    return g_visible && ((MorfObj *)o)->target_entity;
}
void TObjEneDD_ST_clear_target(void *o) { set_target((MorfObj *)o, 0); }
void TObjEneDD_ST_set_target_id(void *o, unsigned short id) { set_target((MorfObj *)o, get_entity_by_id(id)); }
void TObjEneDD_ST_target_point_from_target(void *o) {
    MorfObj *e = (MorfObj *)o;
    if (e->target_entity)
        e->target_pos = e->target_entity->pos;
}
void TObjEneDD_ST_update_target_direction(void *o) {
    MorfObj *e = (MorfObj *)o;
    e->target_dir.x = e->target_pos.x - e->pos.x;
    e->target_dir.z = e->target_pos.z - e->pos.z;
    e->target_distance = vec3_normalize_xz(&e->target_dir);
}
long enemy_move_probe_to_wall_snap_floor(void *o, float x, float z, float k) {
    MorfObj *e = (MorfObj *)o;
    e->pos.x += x * k;
    e->pos.z += z * k;
    moves++;
    return 1;
}
void *csnVector(Vec3f *a, Vec3f *b, long m) { return g_wall && m == -1 ? &water_hit : 0; }
MorfFloor *csnVectorUnder(Vec3f *p, void *cells, long m) {
    water_poly.mask = m;
    water_poly.point = *p;
    return water ? &water_hit : 0;
}
void *csnLookAt(Vec3f *a, Vec3f *b) {
    for (long i = 0; i < num_players; i++)
        if (entity_list[i]->entity_id == g_blocked_id && &entity_list[i]->center == b)
            return &water_hit;
    return 0;
}

// dessin
void set_object_node_callback(void (*cb)(void *)) { node_cb = cb; }
void camera_view_calc_point(Vec3f *p, Vec3f *out) {
    out->x = (float)cur_node;
    out->y = p->x + p->y + p->z;
    out->z = 0.0f;
}
static void walk_nodes(void) {
    for (cur_node = 0; cur_node < 12; cur_node++)
        if (node_cb)
            node_cb(0);
}
void entity_draw_simple_motion(void *e) { draws++; walk_nodes(); }
void entity_draw_easy_motion(void *e) { easy++; walk_nodes(); }
void njCnkSimpleDrawModel(NjModel *m) { wall_draws += m == &mdl_wall && !(_nj_control_3d_flag_ & 0x810); }
void TObjEneDD_draw_ground_shadow(void *e, Vec3f *s) { shadows += s->x == 2.0f && s->y == 1.0f; }
void TObjEneDD_set_simple_light(void *e) { light_set++; }
void TObjEneDD_restore_area_light(void *e) { light_restored++; }

static float p_recv(void *t, void *src, MorfSphere *s, MorfHit h) { recvs++; recv_power = h.power; return 1.0f; }
static long p_can(void *t, void *src, float k) { return can_hit && k == 1.0f; }
static void p_hit(void *t, void *src, float k) { hits += k == 1.0f; }
static void p_knock(void *t, void *src, float k) { knocks++; knock_push = k; }

// ---- appui de l'essai ----------------------------------------------------------------------------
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
static int near_eq(float a, float b) { float d = a - b; return d < 0.05f && d > -0.05f; }
static void generic(void **v, long n) { for (long i = 0; i < n; i++) v[i] = (void *)stub_generic; }
static Morfos *make_at(short index, float p1, float p2, float p3, float p4, long p6) {
    static Rec rec[16];
    Rec *r = &rec[index & 15];
    zero(r, sizeof(Rec));
    r->index = index;
    r->p1 = p1;
    r->p2 = p2;
    r->p3 = p3;
    r->p4 = p4;
    r->p6 = p6;
    return (Morfos *)ext231_morfos_create(r);
}
static void drop(void *o) { ((Dtor)((MorfObj *)o)->vt[2])(o, 1); }
static void frame(void *o) { CALL((MorfObj *)o, 1); frame_counter++; }
static void frames(void *o, long n) { while (n-- > 0) frame(o); }
static void done(void *o) { ((MorfObj *)o)->motion_ctrl |= 0x10; frame(o); ((MorfObj *)o)->motion_ctrl &= ~0x10; }
static void render(void *o) { CALL((MorfObj *)o, 2); }
static void put_player(MorfObj *p, float x, float z) {
    p->pos.x = x;
    p->pos.y = 0.0f;
    p->pos.z = z;
    p->center = p->pos;
    p->center.y = 10.0f;
}
static void at_frame(void *o, float f) { frame_at = f; frame(o); frame_at = -1.0f; }
static long until_phase(Morfos *e, long p, long max) {
    long n = 0;
    while (e->phase != p && n < max) {
        frame(e);
        n++;
    }
    return n;
}
static void set_phase(Morfos *e, long p) {
    TObjEnemy_set_phase(e, p);
    e->requested_phase = p;
}
static const unsigned long *dc_entry(long id) { return dc_ptcl + id * EXT231_PTCL_WORDS; }
// liste de polygones : matériau, texture 0 et sa bande, texture 2 (bornée) et sa bande, fin
static void build_lists(void) {
    static const short body[] = { 0x0013, 2, 7, 7, 0x3408, 0, 0x0041, 5, 1, 1, 9, 100, 200,
                                  0x3408, 2, 0x0041, 8, 1, 2, 3, 10, 20, 4, 30, 40, 0x00FF };
    static const short wall[] = { 0x3408, 0, 0x0041, 5, 1, -1, 5, 50, 60, 0x00FF };
    for (unsigned long i = 0; i < sizeof(body) / 2; i++)
        body_list[i] = body[i];
    for (unsigned long i = 0; i < sizeof(wall) / 2; i++)
        wall_list[i] = wall[i];
}

long selftest_main(unsigned long *out) {
    long i, n;
    res = out;
    generic(TObjEneDD_ST_vtable, 2 + 110);
    TObjEneDD_ST_vtable[2 + 11] = (void *)in_view;
    TObjEneDD_ST_vtable[2 + 89] = (void *)dd_update;
    TObjEneDD_ST_vtable[2 + 91] = (void *)update_phase;
    TObjEneDD_ST_vtable[2 + 93] = 0;                      // nul dans le jeu
    TObjEneDD_ST_vtable[2 + 95] = (void *)v_collide;
    TObjEneDD_ST_vtable[2 + 101] = (void *)v_untarget;
    TObjEneDD_ST_vtable[2 + 102] = (void *)v_target;
    TObjEneDD_ST_vtable[2 + 105] = (void *)is_confused;
    generic(TObjMotion_vtable, 2 + 15);
    generic(TObject_vtable, 2 + 5);
    generic(fade_vt, 2 + 9);
    fade_vt[2 + 1] = (void *)f_frames;
    fade_vt[2 + 2] = (void *)f_show;
    fade_vt[2 + 4] = (void *)f_out;
    fade_vt[2 + 5] = (void *)f_in;
    fade_vt[2 + 6] = (void *)f_draw;
    fade_vt[2 + 8] = (void *)f_visible;
    generic(player_vt, 2 + 30);
    player_vt[2 + 22] = (void *)p_can;
    player_vt[2 + 24] = (void *)p_hit;
    player_vt[2 + 25] = (void *)p_recv;
    player_vt[2 + 27] = (void *)p_knock;
    player.vt = player_vt;
    player.entity_id = 0;
    player2 = player;
    player2.entity_id = 1;
    entity_list[0] = &player;
    entity_count = 1;
    put_player(&player, 0.0f, 100.0f);
    move0.shot_speed = 7.0f;
    move0.shot_power = 210.0f;
    move0.turn_slow = 500;
    move0.turn_fast = 3000;
    move0.shot_wait = 120;
    move0.spin_frames = 120;
    move0.spin_step = 500;
    for (i = 0; i < 0x200; i++)
        dc_ptcl[i * EXT231_PTCL_WORDS] = i;
    obj_body.child = &obj_body_child;
    obj_body_child.model = &mdl_child;
    mdl_child.plist = body_list;
    obj_wall.model = &mdl_wall;
    mdl_wall.plist = wall_list;
    build_lists();

    // 1-2. fichier absent, chargement et fiches
    bml_fail = 1;
    ext231_morfos_load_assets();
    check(1, bml_released == 1 && make_at(0, 0.0f, 0.0f, 0.0f, 0.0f, 0) == 0);
    bml_fail = 0;
    ext231_morfos_load_assets();
    check(2, same(bml_desc->file, "zone231_morf.bml") && bml_desc->model_count == 3 && bml_desc->motion_count == 6
             && same(bml_desc->models[2], "kabe_wall.nj") && same(bml_desc->motions[5], "wait_kabe_body.njm")
             && bp_n == 5 && bp_idx[0] == 0x40 && bp_idx[1] == 0x40 && bp_idx[2] == 0x50 && bp_idx[3] == 0x40
             && bp_idx[4] == 0x40);

    // 3-5. création et placement
    Morfos *e = make_at(0, 0.2f, 10.0f, 0.3f, 0.4f, 0);
    check(3, e && sizeof(Morfos) == 0x4A0 && sizeof(MorfArm) == 0x13C && sizeof(MorfShot) == 0x44
             && same(e->name, "TObjEneMorfos") && e->size == 0x4A0 && e->phase == 0 && drop_rt == 0x42
             && near_eq(e->wall_margin, 10.0f) && e->spheres->flags == 0x10003 && near_eq(e->spheres->r0, 8.0f)
             && e->motion_index == 0 && e->motion_table->bml == 5 && untarget == 1 && dark == 1 && retarget_iv == 60
             && los_iv == 60 && e->mflags == 0 && e->charge_ptcl == 0 && e->model == &obj_body
             && same(((const char *(*)(void *))e->vt[2 + 13])(e), "Morfos") && fade_shown == 2);
    Morfos *e2 = make_at(1, -1.0f, -30.0f, 0.0f, 0.0f, 2);
    check(4, near_eq(e->step_speed, 0.48f) && near_eq(e->step_length, 30.0f) && near_eq(e->guard_chance, 0.4f)
             && near_eq(e->spin_chance, 0.5f) && e->mobile == 1 && near_eq(e2->step_speed, 0.1f)
             && near_eq(e2->step_length, 5.0f) && e2->mobile == 0 && entity_count == 3);
    alloc_fail = 1;
    check(5, make_at(2, 0.0f, 0.0f, 0.0f, 0.0f, 0) == 0);
    alloc_fail = 0;
    drop(e2);

    // 6-7. apparition
    frame(e);
    check(6, e->phase == 1 && (e->mflags & MF_FADE) && !(e->mflags & MF_HIDDEN) && fades_in_started == 1
             && appear_started == 1 && appear_fx == 1 && untarget == 3 && e->resume_phase == 3);
    frames(e, 3);
    long a1 = e->phase;
    fade_in = 1;
    frame(e);
    check(7, a1 == 1 && e->phase == 3 && !(e->mflags & MF_FADE) && near_eq(e->center.y, 20.0f)
             && near_eq(e->spheres->local.y, 20.0f));

    // 8-9. charge : attend une cible, puis le défilement monte à 12 en 24 images
    frames(e, 5);
    long c0 = e->sub;
    g_found = 1;
    frame(e);
    frames(e, 2);
    long s2 = e->scroll;
    n = until_phase(e, 4, 100);
    check(8, c0 == 0 && s2 == 1 && n == 23 && e->scroll == 12 && pitch_n == 24 && target == 2);
    // une image par valeur 0.5, 1, 1.5.. 12 (floor) puis une à 12 : U du corps +156, V du mur +72 (moitié tronquée)
    check(9, body_list[20] == 10 + 156 && body_list[21] == 20 && body_list[23] == 30 + 156 && body_list[13] == 0x0408
             && body_list[11] == 100 && body_list[4] == 0x3408 && wall_list[7] == 50 && wall_list[8] == 60 + 72
             && wall_list[0] == 0x0408);
    long u0 = body_list[20], v0 = wall_list[8];
    frame(e);
    check(10, body_list[20] == u0 + 12 && wall_list[8] == v0 + 6 && body_list[22] == 4 && body_list[19] == 3);

    // 11. marche : se tourne vers la cible (à droite), avance par pas, voit la cible devant au deuxième pas : tirs
    put_player(&player, 100.0f, 0.0f);
    e->pos.x = e->pos.z = 0.0f;
    e->angle_y = 0;
    set_phase(e, 4);
    moves = 0;
    frame(e);
    long t1 = e->count, aim = e->aim;
    n = 0;
    while (e->count == 1 && n < 100) {
        frame(e);
        n++;
    }
    long turned = e->angle_y == 0x4000 && n == 32;
    n = until_phase(e, 6, 400);
    check(11, t1 == 1 && aim == 0x4000 && turned && e->phase == 6 && moves >= 120 && e->pos.x > 55.0f
              && e->aim == 0xC000 && last_se == 0x30066 + 2);

    // 12-14. tirs : se retourne, charge, tire au dos (vers la cible) ; deuxième salve ; se remet face
    n = 0;
    while (e->sub == 0 && n < 50) {
        frame(e);
        n++;
    }
    long charged = e->sub == 1 && e->motion_index == 2 && ptcl_last_entry == dc_entry(0xF7) && ptcl_last_mode == 1;
    at_frame(e, 1.0f);
    unsigned long at = pool_used;
    se_n = 0;
    at_frame(e, 6.0f);
    MorfShot *s = (MorfShot *)(pool + at);
    check(12, charged && e->sub == 3 && same(s->name, "TObjEneMorfosShot") && near_eq(s->vel.x, 7.0f)
              && near_eq(s->vel.z, 0.0f) && ptcl_last_entry == dc_entry(0xEE) && ptcl_last_mode == 0
              && ptcl_last_flags == 2 && ptcl_rot[1] == 0 && ptcl_rot[2] == 0x4000 && last_se == 0x30066 + 3);
    done(e);
    long w = e->sub;
    frames(e, 119);
    long w2 = e->sub;
    frame(e);
    check(13, w == 4 && e->count == 1 && w2 == 4 && e->sub == 0 && e->aim == 0xC000);
    frame(e);                                             // déjà dos à la cible : charge tout de suite
    at_frame(e, 1.0f);
    at_frame(e, 6.0f);
    done(e);
    long back = e->sub == 5 && e->aim == 0x4000;
    n = until_phase(e, 4, 50);
    check(14, back && e->phase == 4 && (e->angle_y & 0xFFFF) == 0x4000);

    // 15. le tir : avance, touche le joueur proche (à chaque image), s'éteint à 500 ou contre un mur
    put_player(&player, s->pos.x + 14.0f, s->pos.z);
    MorfObjBase *trail = s->trail;
    CALL((MorfObj *)s, 1);
    CALL((MorfObj *)s, 1);
    long r1 = recvs;
    player.pos.y = 50.0f;
    player.center.y = 60.0f;
    CALL((MorfObj *)s, 1);
    long r2 = recvs;
    for (n = 0; n < 80 && !(s->flags & 1); n++)
        CALL((MorfObj *)s, 1);
    drop(s);
    check(15, r1 == 1 && near_eq(recv_power, 210.0f) && r2 == 1 && n == 69 && (trail->flags & 1));
    set_phase(e, 6);
    for (n = 0; n < 100 && e->sub == 0; n++)
        frame(e);
    at_frame(e, 1.0f);
    at = pool_used;
    at_frame(e, 6.0f);
    s = (MorfShot *)(pool + at);
    g_wall = 1;
    CALL((MorfObj *)s, 1);
    g_wall = 0;
    check(16, (s->flags & 1) && near_eq(s->traveled, 7.0f));
    drop(s);

    // 17. près de la cible : tir (hasard < 0.3) ou coup de bras
    put_player(&player, e->pos.x + 20.0f, e->pos.z);
    set_phase(e, 4);
    g_rand = 0.1f;
    frame(e);
    frame(e);
    long p6 = e->phase;
    set_phase(e, 4);
    g_rand = 0.5f;
    g_visible = 1;
    frame(e);
    check(17, p6 == 6 && e->phase == 5 && e->resume_phase == 5);

    // 18-19. coup de bras : visée, bras, coup à l'image 8, attente de 50 images
    at = pool_used;
    se_n = 0;
    for (n = 0; n < 30 && e->sub == 0; n++)               // se tourne vers la cible (turn_fast), puis frappe
        frame(e);
    MorfArm *arm = (MorfArm *)(pool + at);
    long armed = e->sub == 1 && e->motion_index == 1 && last_se == 0x30066 + 1 && same(arm->name, "TObjEneMorfosArm")
                 && arm->owner == e && arm->model == &obj_arm && arm->motion_table->flags == 4;
    at_frame(e, 8.0f);
    check(18, armed && hits == 1 && knocks == 1 && near_eq(knock_push, 5.0f));
    done(e);
    long s1 = e->sub;
    frames(e, 49);
    long s49 = e->sub;
    frame(e);
    long s50 = e->sub;
    frame(e);
    check(19, s1 == 2 && s49 == 2 && s50 == 3 && e->phase == 4);
    // 20. le bras suit le point du nœud 10 et l'angle, puis se détruit à la fin de sa motion
    e->arm_point.x = 3.0f;
    e->angle_y = 0x1234;
    CALL((MorfObj *)arm, 1);
    long follow = near_eq(arm->pos.x, 3.0f) && arm->angle_y == 0x1234 && !(arm->flags & 1);
    arm->motion_ctrl |= 0x10;
    CALL((MorfObj *)arm, 1);
    draws = 0;
    CALL((MorfObj *)arm, 2);
    check(20, follow && (arm->flags & 1) && draws == 1);
    drop(arm);

    // 21-22. rendu : nœuds 6 et 10, ombre, mur, eau, caché
    draws = shadows = wall_draws = 0;
    render(e);
    long r_ok = draws == 1 && shadows == 1 && wall_draws == 0 && near_eq(e->muzzle.x, 6.0f)
                && near_eq(e->arm_point.x, 10.0f) && node_cb == 0 && light_set == light_restored;
    e->mflags |= MF_GUARD;
    unsigned long flag0 = _nj_control_3d_flag_;
    render(e);
    check(21, r_ok && wall_draws == 1 && _nj_control_3d_flag_ == flag0 && shadows == 2);
    water = 1;
    frame_counter = 10;
    frame(e);
    water = 0;
    render(e);
    long wet = shadows == 2 && (e->floor_attr & 4) && water_poly.mask == 4;
    e->floor_attr = 0;
    e->mflags |= MF_HIDDEN;
    render(e);
    e->mflags &= ~MF_HIDDEN;
    check(22, wet && draws == 3);

    // 23-24. coups : de face (pas de recul, mur sous la moitié des PV), de dos (recul, puis reprise)
    e->mflags &= ~MF_GUARD;
    e->angle_y = 0;
    set_phase(e, 4);
    put_player(&player, e->pos.x, e->pos.z + 50.0f);
    e->target_distance = 50.0f;
    e->killer_id = 0;
    e->entity_flags |= 0x200;
    frame(e);
    long front = e->phase == 4 && !(e->entity_flags & 0x200) && !(e->mflags & MF_GUARD);
    e->current_hp = 150;
    g_rand = 0.35f;
    e->entity_flags |= 0x200;
    frame(e);
    check(23, front && e->phase == 4 && (e->mflags & MF_GUARD));
    put_player(&player, e->pos.x, e->pos.z - 50.0f);
    e->entity_flags |= 0x200;
    frame(e);
    long fl = e->phase == 10 && e->motion_index == 3;
    g_rand = 0.6f;                                        // ni mur (déjà dressé) ni toupie : reprise
    done(e);
    check(24, fl && e->phase == 4 && !(e->entity_flags & 0x200));

    // 25. mur : coup de face arrêté (étincelles), coup de dos le brise
    base_hits = 0;
    long made = ptcl_made;
    put_player(&player, e->pos.x, e->pos.z + 50.0f);
    ((void (*)(void *, void *, float))e->vt[2 + 24])(e, &player, 1.0f);
    long stopped = base_hits == 0 && ptcl_made == made + 2 && ptcl_last_entry == dc_entry(0x01);
    put_player(&player, e->pos.x, e->pos.z - 50.0f);
    ((void (*)(void *, void *, float))e->vt[2 + 24])(e, &player, 1.0f);
    long broken = base_hits == 1 && !(e->mflags & MF_GUARD) && (e->mflags & MF_BROKEN);
    ((void (*)(void *, void *, float))e->vt[2 + 24])(e, &player, 1.0f);
    check(25, stopped && broken && base_hits == 2);

    // 26-27. recul après le mur brisé : toupie (hasard <= param4 + 0.1) ; quatre tirs, puis la marche
    e->entity_flags |= 0x200;
    frame(e);
    g_rand = 0.45f;
    done(e);
    check(26, e->phase == 9 && !(e->mflags & MF_BROKEN) && (e->mflags & MF_SPIN) && created_id == 0x10A
              && e->charge_ptcl != 0);
    void *charge = e->charge_ptcl;
    frames(e, 118);                                       // la première image de toupie est celle du changement
    long spinning = e->sub == 0 && e->count2 == 119;
    frame(e);
    long shots = 0;
    long ok = spinning && e->sub == 1 && e->charge_ptcl == 0 && (((MorfObjBase *)charge)->flags & 1);
    for (n = 0; n < 400 && e->phase == 9; n++) {
        if (e->sub == 2)
            at_frame(e, 1.0f);
        else if (e->sub == 3) {
            at_frame(e, 6.0f);
            shots++;
        } else if (e->sub == 4)
            done(e);
        else
            frame(e);
    }
    check(27, ok && shots == 4 && e->phase == 4);
    difficulty = 3;
    set_phase(e, 9);
    shots = 0;
    for (n = 0; n < 400 && e->phase == 9; n++) {
        if (e->sub == 2)
            at_frame(e, 1.0f);
        else if (e->sub == 3) {
            at_frame(e, 6.0f);
            shots++;
        } else if (e->sub == 4)
            done(e);
        else
            frame(e);
    }
    difficulty = 0;
    check(28, shots == 5 && e->phase == 4);

    // 29. seul : disparaît (61 images), caché au point de départ, réapparaît quand une cible revient
    g_found = 0;
    frame(e);                                             // perd la cible
    frame(e);                                             // puis disparaît (première image comptée)
    long p7 = e->phase;
    frames(e, 59);
    long still = e->sub == 0;
    frame(e);
    long fading = e->sub == 1 && (e->mflags & MF_FADE);
    fade_out = 1;
    frame(e);
    frame(e);
    long hid = e->phase == 2 && (e->mflags & MF_HIDDEN) && near_eq(e->pos.x, 0.0f) && near_eq(e->pos.z, 0.0f);
    fade_out = 0;
    g_found = 1;
    frame(e);
    check(29, p7 == 7 && still && fading && hid && e->phase == 1);

    // 30. immobilisé : ni phase ni défilement ; confus : reste en marche sans cible ; mode édition : relit les paramètres
    frames(e, 2);                                         // phase 3
    set_phase(e, 4);
    immob = 1;
    long u1 = body_list[19];
    frame(e);
    long frozen = e->phase == 4 && body_list[19] == u1;
    immob = 0;
    g_confused = 1;
    g_found = 0;
    frame(e);
    long conf = e->phase == 4;
    g_confused = 0;
    edit = 1;
    e->entry_param1 = 1.0f;
    draws = 0;
    frame(e);
    render(e);
    edit = 0;
    check(30, frozen && conf && near_eq(e->step_speed, 1.28f) && draws == 0);

    // 31. Ultimate : ne marche pas ; cible devant la plus lointaine, à vue
    g_ultimate = 1;
    g_found = 1;
    e->angle_y = 0;
    e->pos.x = e->pos.z = 0.0f;
    e->center = e->pos;
    put_player(&player, 0.0f, 100.0f);
    put_player(&player2, 5.0f, 200.0f);
    entity_list[1] = &player2;                            // deux joueurs, liste triée
    entity_list[2] = (MorfObj *)e;
    entity_count = 3;
    num_players = 2;
    g_blocked_id = -1;
    set_phase(e, 4);
    moves = 0;
    for (n = 0; n < 5 && e->count != 3; n++)
        frame(e);
    long far1 = e->count == 3 && e->target_entity == &player2 && moves == 0;
    g_blocked_id = 1;
    set_phase(e, 4);
    for (n = 0; n < 5 && e->count != 3; n++)
        frame(e);
    long far2 = e->count == 3 && e->target_entity == &player;
    num_players = 1;
    entity_list[1] = (MorfObj *)e;
    entity_list[2] = 0;
    entity_count = 2;
    g_ultimate = 0;
    check(31, far1 && far2);

    // 32. mort : éclair, effets, fondu, tache, destruction ; libération
    se_n = 0;
    e->entity_flags |= 0x800;
    frame(e);
    long d1 = e->phase == 11 && defeated == 1 && fade_frames == 10 && near_eq(e->glow.level, 4.0f)
              && near_eq(e->glow.color[0], 1.0f) && e->motion_index == 4;
    fade_out = 1;
    frame(e);
    long d2 = e->count == 0;
    done(e);
    long d3 = e->count == 1 && death_fx == 1 && fades_out_started == 1 && last_se == 0x30066 + 5 && (e->mflags & MF_FADE);
    frame(e);
    frame(e);
    long d4 = (e->mflags & MF_HIDDEN) && dead_spots == 1 && (e->flags & 1);
    freed = 0;
    drop(e);
    ext231_morfos_release_assets();
    check(32, d1 && d2 && d3 && d4 && freed == 1 && entity_count == 1 && bml_released == 2
              && make_at(0, 0.0f, 0.0f, 0.0f, 0.0f, 0) == 0);
    return nres;
}

}
