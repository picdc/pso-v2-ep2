// Phase 184, lot D : essai de illgill.cpp et lily.cpp sous qemu-sh4, sans le jeu.
// tools/dc/enemy184d.py --selftest compile ce fichier avec eux (mwshc), les lie à 0x10001000 et lance le tout sous
// qemu-sh4 (mode utilisateur), deux fois : avec une fausse table GC (combat et particules), puis avec SELFTEST_DC
// (sans table : replis DC). Les fonctions du jeu sont des bouchons : ceux de ce fichier imitent le jeu (avance de
// motion d'après TObjMotion DC prouvé) ou notent leurs arguments ; les autres ne font rien. Pas dans le manifeste.
// @cases 60
// @flags -O4
#include "include/enemy184d.h"

#pragma auto_inline off

#define SE_FIRST 0x30001                // SE_BASE de illgill.cpp ; le Del Lily suit (12 sons plus loin)

extern "C" {

// ---- globales du jeu ---------------------------------------------------------------------------
struct THeap { long f; };
static THeap heap0;
THeap *obj_heap = &heap0;
static long tl4;
void *tl_04 = &tl4;
unsigned long difficulty = 0, local_slot = 0, current_floor = 5;
Ent *entity_list[16];
long num_players = 1, num_enemies = 0;
float _nj_unit_matrix_[16];
float game_camera[16];
unsigned long _nj_control_3d_flag_, _nj_constant_attr_and_, _nj_constant_attr_or_;
unsigned long saved_nj_control_3d_flag, saved_nj_constant_attr_and, saved_nj_constant_attr_or;
void *ext184d_enemy_vtable[2 + 89];
void *ext184d_control_vtable[2 + 5];
void *ext184d_flower_vtable[2 + 112];
BinModel *TObjEneRe2Flower_model;
long flower_node_index = 9, re2_flower_node_angle = 9;
Vec3f *re2flower_bomb_points;
void *re2_flower_bp_movement;

// fiches d'essai (pas celles du disque)
static unsigned long tables[4 * ILL_BP_WORDS];
static unsigned long lily_tables[4 * LILY_BP_WORDS];
static unsigned long particles[3 * 38];
#ifdef SELFTEST_DC
extern const unsigned long *const ext184d_ill_bp_table = 0;
extern const unsigned long *const ext184d_lily_bp_table = 0;
extern const unsigned long *const ext184d_particle_table = 0;
#define GC_DATA 0
#else
extern const unsigned long *const ext184d_ill_bp_table = tables;
extern const unsigned long *const ext184d_lily_bp_table = lily_tables;
extern const unsigned long *const ext184d_particle_table = particles;
#define GC_DATA 1
#endif

void stub_generic(void) {}

// ---- état des bouchons -------------------------------------------------------------------------
static char pool[0x30000];
static unsigned long pool_used;
static long alloc_fail;
static const BmlDesc *bml_desc;
static long bml_fail, bml_released, freed;
static BmlEntry entries[1];
static MotionEntry motions[10];
static const short frames_of[10] = { 40, 30, 30, 20, 60, 60, 40, 20, 40, 70 };
static long objs[1];
static long bp_idx[16], bp_n;
static long fade_in = 1, fade_out = 1, fade_active = 1, fade_hidden, fade_draws, fade_frames;
static void *fade_vt[2 + 9];
static long last_se, se_n[32], other_se;
static long create_n, kinds[16], once_n, last_once, rot_n, set_entry_n, set_pos_n, killed_fx, suppress_n;
static const void *last_entry;
static Ent fx_pool[32];
static long fx_used;
static float g_rand = 0.5f;
static long g_paralysis, g_freeze, edit, g_view_blocked, g_floor = 1, g_dest = 1, g_touch, g_dest_calls;
static float g_near = 1.0e9f;
static Ent player, player2;
static Ill foe;
static void *player_vt[2 + 89];
static long evade_ok = 1, phys_n, recv_n, recv_kind, freeze_n, shock_n, knock_n, effhit_n;
static float phys_k, recv_power, knock_k;
static long hold_n, hold_frames, quake_n, lock_n, radar_n, exp_calls, cleared_calls, spot_n, death_fx, appear_n;
static long draws, easy, view = 1;
static void (*node_cb)(void *);
static long wander_n, steer_n, follow_n, moves;
static long node_n;
static Sphere psphere = { 0, 0, 0, 5.0f, 0, 0, 1, { 0, 0, 0, 0 } };

static void *bump(unsigned long n) {
    if (alloc_fail)
        return 0;
    void *p = pool + pool_used;
    pool_used += (n + 31) & ~31;
    for (unsigned long i = 0; i < n; i++)
        ((char *)p)[i] = 0x5A;                  // tas non mis à zéro, comme dans le jeu
    return p;
}
static void zero(void *p, unsigned long n) {
    for (unsigned long i = 0; i < n; i++)
        ((char *)p)[i] = 0;
}
float njSqrt(float x) {
    if (x <= 0.0f)
        return 0.0f;
    float r = x > 1.0f ? x : 1.0f;
    for (long i = 0; i < 30; i++)
        r = 0.5f * (r + x / r);
    return r;
}
float fabsf(float x) { return x < 0.0f ? -x : x; }
static float sine(float a) {
    float s = 0.0f, t = a;
    for (long k = 1; k < 20; k += 2) {
        s += t;
        t *= -a * a / (float)((k + 1) * (k + 2));
    }
    return s;
}
float njSin(long a) { return sine((float)(short)a * 6.2831853f / 65536.0f); }
float njCos(long a) { return njSin(a + 0x4000); }
float atan2f(float y, float x) {
    float n = njSqrt(x * x + y * y), lo = 0.0f, hi = 3.1415927f;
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
static long to_bams(float r) { return (long)(r * 65536.0f / 6.283184f); }

void *THeap_heap_alloc(THeap *, unsigned long n) { return bump(n); }
void THeap_heap_free(THeap *, void *) { freed++; }
void *syMalloc_wrap(unsigned long n) {
    void *p = bump(n);
    if (p)
        zero(p, n);
    return p;
}
void TBinModel_load_bml(void *m, long, const void *desc, long, long, long) {
    BinModel *bm = (BinModel *)m;
    bml_desc = (const BmlDesc *)desc;
    if (bml_fail)
        return;
    entries[0].object = (NjObject *)&objs[0];
    entries[0].texlist = &entries[0];
    for (long i = 0; i < 10; i++)
        motions[i].motion = &motions[i];
    bm->entry = entries;
    bm->motion = motions;
}
void TBinModel_release(void *, long) { bml_released++; }
void *battle_param_get_stats(long k) { bp_idx[bp_n++ & 15] = k; return tables; }
void *battle_param_get_attack_data(long k) { bp_idx[bp_n++ & 15] = k; return tables + 9; }
void *battle_param_get_resist_data(long k) { bp_idx[bp_n++ & 15] = k; return tables + 57; }
void *battle_param_get_movement_data(long k) { bp_idx[bp_n++ & 15] = k; return tables + 65; }

static long f_frames(Fade *f, long n) { fade_frames = n; f->speed = 0.1f; return 0; }
static long f_hide(Fade *) { fade_hidden++; return 0; }
static long f_out(Fade *) { return fade_out; }
static long f_in(Fade *) { return fade_in; }
static long f_active(Fade *) { return fade_active; }
static long f_begin(Fade *) { fade_draws++; return 0; }
void *TMaterialFadeAdditive_ctor(Fade *f) { f->vt = fade_vt; return f; }

// motion : même suite que TObjMotion::advance_motion DC (decomp/tests/mwshc/units/TObjMotion.cpp), mélange compris
static short loaded, anim_mode;
static void start_motion(Ill *e, short i, long blend) {
    MotionDef *d = &e->motion_table[i];
    loaded = i;
    e->motion_frame = 0.0f;
    e->motion_frame_count = (float)frames_of[d->bml];
    e->motion_speed = blend ? 0.2f : d->speed;
    e->motion_flags = d->flags;
    e->motion_ctrl = blend ? 4 : 0;             // 4 : mélange, aucune image atteinte
    anim_mode = blend ? 4 : d->mode;
}
void TObjMotion_set_motion(void *o, short i) {
    Ill *e = (Ill *)o;
    start_motion(e, i, 0);
}
void TObjMotion_advance_motion(void *o) {
    Ill *e = (Ill *)o;
    e->motion_frame += e->motion_speed;
    if (e->motion_index != loaded)
        start_motion(e, e->motion_index, 1);
    float last = e->motion_frame_count - 1.0f;
    MotionDef *d = &e->motion_table[loaded];
    switch (anim_mode) {
    case 1:
        if (e->motion_frame >= e->motion_frame_count)
            e->motion_frame -= e->motion_frame_count;
        break;
    case 2:
        if (e->motion_frame >= last) {
            e->motion_index = d->next;
            start_motion(e, d->next, 1);
        }
        break;
    case 3:
        if (e->motion_frame >= last) {
            e->motion_frame -= e->motion_speed;
            e->motion_speed = 0.0f;
            e->motion_ctrl |= 0x10;
            anim_mode = 5;
        }
        break;
    case 4:
        if (e->motion_frame >= 1.0f) {
            e->motion_frame = 0.0f;
            e->motion_speed = d->speed;
            anim_mode = d->mode;
            e->motion_ctrl &= ~4;
        }
        break;
    }
}
long TObjMotion_frame_reached(void *o, float f) {
    Ill *e = (Ill *)o;
    return !(e->motion_ctrl & 4) && e->motion_index == loaded && f < e->motion_frame && e->motion_frame <= f + e->motion_speed;
}

// matrices : une rotation Y
static long mat_y;
void njPushMatrix(void *) { mat_y = 0; }
void njRotateY(void *, long a) { mat_y += a; }
void njCalcPoint(void *, Vec3f *v, Vec3f *out) {
    float s = njSin(mat_y), c = njCos(mat_y), x = v->x, z = v->z;
    out->x = x * c + z * s;
    out->y = v->y;
    out->z = z * c - x * s;
}
void njAddVector(Vec3f *a, Vec3f *b) { a->x += b->x; a->y += b->y; a->z += b->z; }
void njSubVector(Vec3f *a, Vec3f *b) { a->x -= b->x; a->y -= b->y; a->z -= b->z; }
float vec3_dist_sq_xz(Vec3f *a, Vec3f *b) {
    float x = a->x - b->x, z = a->z - b->z;
    return x * x + z * z;
}
long angle_diff_abs(long a, long b) {
    long d = (short)(a - b);
    return d < 0 ? -d : d;
}
long angle_approach(long a, long b, long step) {
    long d = (short)(b - a);
    return d > step ? a + step : d < -step ? a - step : b;
}

// entités
static long on_frame(void *, long) { return 1; }
static long in_view3(void *, float, float, float) { return view; }
static void init_entry(Ill *e, float *r) {
    e->pos.x = r[0];
    e->pos.y = r[1];
    e->pos.z = r[2];
    e->spawn_pos = e->pos;
    e->entry_param1 = r[3];
    e->entry_param2 = r[4];
    e->entity_id = 0x1010;
}
void TObjEnemy_ctor(void *o, void *) { zero(o, 0x390); ((Ill *)o)->target_id = 0xFFFF; }
void entity_alloc_collision_spheres(void *o, Sphere *d, long n) {
    Ill *e = (Ill *)o;
    e->spheres = (Sphere *)bump(sizeof(Sphere) * n);
    for (long i = 0; i < n; i++)
        e->spheres[i] = d[i];
    e->sphere_count = n;
}
void TObjEnemy_set_battle_params(void *o, void *s, void *a, void *) {
    Ill *e = (Ill *)o;
    if (s) {
        e->stats = (CharStats *)s;
        e->max_hp = e->current_hp = e->stats->hp;
    }
    if (a)
        e->bp_attack = (BpAttack *)a;
}
void TObjEnemy_init_battle_params(void *o, void *s, void *a, void *r) { TObjEnemy_set_battle_params(o, s, a, r); }
Ent *get_player_by_id(unsigned long id) { return id == 0 ? &player : id == 1 ? &player2 : 0; }
Ent *get_enemy_by_id(unsigned short id) { return id == 0x1020 ? (Ent *)&foe : 0; }
unsigned short entity_find_nearest_player_in_view(void *, void *, float r) { return g_near <= r ? 0 : 0xFFFF; }
long entity_is_view_blocked(void *, Vec3f *) { return g_view_blocked; }
long entity_find_floor(void *, Vec3f *, void *) { return g_floor; }
float entity_rand_float(void *) { return g_rand; }
float entity_distance_to_entity(void *a, void *b, Vec3f *d) {
    *d = ((Ent *)b)->center;
    njSubVector(d, &((Ent *)a)->center);
    return d->x * d->x + d->z * d->z;
}
long entity_try_set_destination(void *o, Vec3f p) {
    g_dest_calls++;
    if (g_dest)
        ((Ill *)o)->dest = p;
    return g_dest;
}
long entity_turn_toward_direction(void *o, long step, Vec3f *d) {
    Ill *e = (Ill *)o;
    long a = to_bams(atan2f(d->x, d->z)), before = angle_diff_abs(e->angle_y, a);
    e->angle_y = angle_approach(e->angle_y, a, step);
    return before;
}
void entity_set_velocity_from_angle(void *o, float v, long a) {
    Ill *e = (Ill *)o;
    e->velocity.x = njSin(a) * v;
    e->velocity.z = njCos(a) * v;
}
void entity_move_with_floor(void *o) {
    Ill *e = (Ill *)o;
    moves++;
    e->pos.x += e->velocity.x;
    e->pos.z += e->velocity.z;
}
float entity_follow_point(void *o, long turn, Vec3f p, float) {
    Ill *e = (Ill *)o;
    follow_n++;
    njSubVector(&p, &e->pos);
    e->angle_y = angle_approach(e->angle_y, to_bams(atan2f(p.x, p.z)), turn);
    return p.x * p.x + p.z * p.z;
}
float entity_steer_toward_point(void *o, long, Vec3f p, float speed, float) {
    Ill *e = (Ill *)o;
    steer_n++;
    e->dest = p;
    entity_set_velocity_from_angle(e, speed, e->angle_y);
    entity_move_with_floor(e);
    return 1.0f;
}
void entity_wander_around_home(void *, float, float, float, long) { wander_n++; }
Sphere *entity_spheres_collide(void *, void *, float) { return g_touch ? &psphere : 0; }
void entity_set_collision_flags(void *o, long i, unsigned long f) { ((Ill *)o)->spheres[i].flags |= f; }
void entity_clear_collision_flags(void *o, long i, unsigned long f) { ((Ill *)o)->spheres[i].flags &= ~f; }
long TObjAction_update_paralysis(void *) { return g_paralysis; }
long TObjAction_update_freeze(void *) { return g_freeze; }
long is_edit_mode(void) { return edit; }
void enemy_award_exp_and_request_drop(void *) { exp_calls++; }
void entity_send_set_entry_cleared(void *) { cleared_calls++; }
void enemy_on_defeated(void *) { exp_calls++; cleared_calls++; }
void ext184d_dead_spot_dark(Vec3f *, long) { spot_n++; }
void TDeadSpot_Dark_create(Vec3f *, long n) { spot_n += n == 50; }
void enemy_death_effect_e8_ec(Vec3f *) { death_fx++; }
void enemy_play_appear_effect(Vec3f *) { appear_n++; }
void TEffHit_create(Vec3f *) { effhit_n++; }
void player_send_impose_hold(void *, Vec3f *, long n, float r) { hold_n += r == 0.0f; hold_frames = n; }
void camera_quake(long) { quake_n++; }
void LockOn_offer_object_as_target(void *) { lock_n++; }
void radar_add_marker(Vec3f *, long, long, long) { radar_n++; }
static void se(long id) {
    last_se = id;
    if (id >= SE_FIRST && id < SE_FIRST + 21)
        se_n[id - SE_FIRST]++;
    else
        other_se++;
}
void snd_play_se_at_pos(long id, Vec3f *, long, long) { se(id); }
void snd_play_se_for_owner(long id, void *, Vec3f *, long, long) { se(id); }
static void *new_fx(long kind) {
    Ent *p = &fx_pool[fx_used++ & 31];
    p->flags = 0;
    kinds[create_n++ & 15] = kind;
    return p;
}
void *TParticleCtrl_create(Vec3f *, long kind) { return new_fx(kind); }
void *TParticleCtrl_spawn_once(Vec3f *, long kind) { once_n++; last_once = kind; return 0; }
void *TParticleCtrl_spawn_once_flags(Vec3f *, long kind, unsigned short) { once_n++; last_once = kind; return 0; }
void *TParticleCtrl_spawn_once_rot(Vec3f *, Ang3 *, long kind) { rot_n++; return new_fx(kind); }
void *TParticleCtrl_spawn_emitter_rot(Vec3f *, Ang3 *, long kind) { rot_n++; return new_fx(kind); }
void TParticleCtrl_set_entry(void *, const void *entry) { set_entry_n++; last_entry = entry; }
void TParticleCtrl_set_position(void *, Vec3f *) { set_pos_n++; }
void TParticleCtrl_suppress_emission(void *) { suppress_n++; }
void TObject_queue_destruction_safe(void *o) {
    if (o) {
        killed_fx++;
        ((Ent *)o)->flags |= 1;
    }
}
void set_object_node_callback(void (*cb)(void *)) { node_cb = cb; }
void camera_transform_point(void *, Vec3f *, Vec3f *out) { out->x = (float)node_n; }
static void walk_nodes(void) {
    if (node_cb)
        for (node_n = 0; node_n < 0x40; node_n++)
            node_cb(0);
}
void entity_draw_simple_motion(void *) { draws++; walk_nodes(); }
void entity_draw_easy_motion(void *) { easy++; walk_nodes(); }

// joueur
static long p_evade(void *, void *, float) { return evade_ok; }
static float p_phys(void *, void *, float k) { phys_n++; phys_k = k; return 20.0f * k; }
static float p_recv(void *, void *, Sphere *, Attack a) { recv_n++; recv_kind = a.kind; recv_power = a.power; return 0.0f; }
static void p_knock(void *, void *, float k) { knock_n++; knock_k = k; }
static void p_freeze(void *, Sphere *) { freeze_n++; }
static void p_shock(void *) { shock_n++; }

// fleur DC
static long start_n, idle_n, track_n, despawn_n, curse_fx, low_pitch, font_new, font_free, megid_n, megid_level;
static long hp_to, hp_from, hp_val, strike_kind, strike_mask, anim_slot[128];
static float strike_power, strike_radius, strike_k;
static Ent *curse_target;
static long ult;
static void v94(void *) { anim_slot[94]++; }
static void v97(void *) { anim_slot[97]++; }
static void v101(void *) { anim_slot[101]++; }
static void v102(void *) { anim_slot[102]++; }
static void v108(void *) { anim_slot[108]++; }
static const char *base_name(void *) { return "?"; }
static MotionDef flower_motions[8] = {
    { 3, 0, 0, 0.6f, 0 }, { 1, 0, 4, 0.3f, 0 }, { 1, 0, 5, 0.5f, 0 }, { 2, 2, 6, 0.6f, 0 }, { 3, 0, 1, 0.5f, 0 },
    { 3, 0, 2, 0.5f, 0 }, { 1, 0, 3, 0.6f, 0 }, { 1, 0, 0, 2.0f, 0 } };
static Sphere flower_spheres[2] = { { 0, 0, 0, 5.0f, 0, 0, 0x10003, { 0 } }, { 0, 0, 0, 5.0f, 0, 0, 0x10003, { 0 } } };
void TObjEneRe2Flower_ctor(void *o, void *, void *rec) {
    Lily *e = (Lily *)o;
    zero(e, sizeof(Lily));
    e->vt = ext184d_flower_vtable;
    init_entry((Ill *)e, (float *)rec);
    e->flower_flags = 0x400;                    // le tirage DC a donné une Nar Lily
    e->attribute_flags = 2;
    e->drop_rt_index = 14;
    entity_alloc_collision_spheres(e, flower_spheres, 2);
    e->model = TObjEneRe2Flower_model->entry->object;
    e->motion_table = flower_motions;
    e->motion_index = 1;
    e->fade.vt = fade_vt;
    TObjMotion_set_motion(e, 1);
}
void TObjEneRe2Flower_state_start(void *, long) { start_n++; }
void TObjEneRe2Flower_state_idle(void *o, long ev) { idle_n++; if (ev == 4) ((Lily *)o)->spheres[1].flags &= ~1; }
void TObjEneRe2Flower_state_track_target(void *o, long ev) { track_n++; if (ev == 4) ((Lily *)o)->spheres[1].flags |= 1; }
void TObjEneRe2Flower_state_despawn(void *, long) { despawn_n++; }
Ent *TObjEneRe2Flower_find_curse_target(void *) { return curse_target; }
void *TObjEneRe2Flower_EffCurse3_ctor(void *o, void *, void *) { curse_fx++; return o; }
void bios_font_texture_create(void) { font_new++; }
void bios_font_texture_release(void) { font_free++; }
void TObjEnemy_set_phase(void *o, long p) {     // 8C05A200
    Lily *e = (Lily *)o;
    ((void (*)(void *, long, long))VT(e, 93))(e, e->phase, 5);
    ((void (*)(void *, long, long))VT(e, 93))(e, p, 4);
    e->phase = (short)p;
}
void enemy_set_ai_state(void *o, long s) { ((Lily *)o)->after_flinch_phase = s; }
long is_ultimate_difficulty(void) { return ult; }
long clamp_technique_level(long l) { return l > 14 ? 14 : l; }
void TTecMegid_create(void *, Vec3f *, long, long level) { megid_n++; megid_level = level; }
void snd_pitch_last_se_ultimate(long d) { low_pitch += d == -0x200; }
long entity_is_active_target(void *o) { return o != 0; }
long entity_is_alive(void *o) { return o != 0; }
void player_send_change_hp(unsigned short f, long t, long v) { hp_from = f; hp_to = t; hp_val = v; }
void attack_probe_strike_at_owner(void *, void *a) {
    long *w = (long *)a;
    float *f = (float *)a;
    strike_kind = w[0];
    strike_power = f[1];
    strike_radius = f[2];
    strike_k = f[3];
    strike_mask = w[4];
}

// ---- cas ---------------------------------------------------------------------------------------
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
static void clear_counts(void) {
    long i;
    for (i = 0; i < 32; i++)
        se_n[i] = 0;
    create_n = once_n = rot_n = set_entry_n = set_pos_n = killed_fx = suppress_n = other_se = 0;
    phys_n = recv_n = freeze_n = shock_n = knock_n = effhit_n = hold_n = quake_n = lock_n = radar_n = 0;
    exp_calls = cleared_calls = spot_n = death_fx = appear_n = draws = easy = fade_draws = 0;
    wander_n = steer_n = follow_n = moves = low_pitch = megid_n = curse_fx = g_dest_calls = 0;
}
static void frame(void *e) { ((Fn)VT(e, 1))(e); }
static void frames(void *e, long n) { for (long i = 0; i < n; i++) frame(e); }
static long until_step(Ill *e, long step, long max) {
    for (long i = 0; i < max; i++) {
        if (e->phase_step == step)
            return i;
        frame(e);
    }
    return -1;
}
static long until_free(Ill *e, long max) {              // images jusqu'à la fin de l'attaque
    for (long i = 0; i < max; i++) {
        if (!(e->entity_flags & 0x200000))
            return i;
        frame(e);
    }
    return -1;
}
static long in_range(Ill *e) { return ((FnL)VT(e, 39))(e); }
static void place(float x, float z) {
    player.pos.x = x;
    player.pos.z = z;
    player.center = player.pos;
}
static Ill *make(float *rec) {
    fade_in = 1;
    Ill *e = (Ill *)ext184d_illgill_create(rec);
    clear_counts();
    return e;
}
static Ill *awake(float *rec) {                         // sorti de l'apparition, cible acquise
    Ill *e = make(rec);
    frames(e, 2);
    g_near = 100.0f;
    ((Fn)VT(e, 37))(e);
    ((Fn)VT(e, 67))(e);
    clear_counts();
    return e;
}
static void begin_attack(Ill *e, long want) {
    e->attack_index = want;
    ((Fn)VT(e, 68))(e);
    clear_counts();
}
static void lily_events(Lily *e, long n) {              // TObjEneDD_update_phase : 3 puis 0
    for (long i = 0; i < n; i++) {
        ((void (*)(void *, long, long))VT(e, 93))(e, e->phase, 3);
        ((void (*)(void *, long, long))VT(e, 93))(e, e->phase, 0);
    }
}

static void fill_tables(void) {
    for (long d = 0; d < 4; d++) {
        unsigned long *p = tables + d * ILL_BP_WORDS;
        CharStats *s = (CharStats *)p;
        s->mst = 70;
        s->hp = (short)(400 * (d + 1));
        s->height = 25.0f;
        s->tech_level = 45;
        for (long i = 0; i < 4; i++) {
            BpAttack *a = (BpAttack *)(p + 9 + i * 12);
            a->range = i < 2 ? 35.0f : 50.0f;
            a->half_angle = i < 2 ? 0x11C7 : i == 2 ? 0xD82 : 0x1C71;
        }
        BpMove *m = (BpMove *)(p + 65);
        m->f[0] = 20.0f;
        m->f[1] = 1.0f;
        m->i[0] = d + 1;
        m->i[1] = 100;
        p = lily_tables + d * LILY_BP_WORDS;
        ((CharStats *)p)->hp = (short)(1000 + d);
        m = (BpMove *)(p + 29);
        m->f[0] = 500.0f;
        m->i[0] = 13;
    }
}

long selftest_main(unsigned long *buf) {
    float rec[8] = { 10.0f, 0.0f, 20.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f };
    long i, n;
    res = buf;
    fill_tables();
    for (i = 0; i < 2 + 9; i++)
        fade_vt[i] = (void *)stub_generic;
    fade_vt[2 + FADE_FRAMES] = (void *)f_frames;
    fade_vt[2 + FADE_HIDE] = (void *)f_hide;
    fade_vt[2 + FADE_OUT] = (void *)f_out;
    fade_vt[2 + FADE_IN] = (void *)f_in;
    fade_vt[2 + FADE_BEGIN] = (void *)f_begin;
    fade_vt[2 + FADE_VISIBLE] = (void *)f_active;
    for (i = 0; i < 2 + 89; i++)
        ext184d_enemy_vtable[i] = player_vt[i] = (void *)stub_generic;
    ext184d_enemy_vtable[2 + 12] = (void *)in_view3;
    ext184d_enemy_vtable[2 + 20] = (void *)on_frame;
    ext184d_enemy_vtable[2 + 88] = (void *)init_entry;
    for (i = 0; i < 2 + 5; i++)
        ext184d_control_vtable[i] = (void *)stub_generic;
    for (i = 0; i < 2 + 112; i++)
        ext184d_flower_vtable[i] = (void *)stub_generic;
    ext184d_flower_vtable[2 + 13] = (void *)base_name;
    ext184d_flower_vtable[2 + 94] = (void *)v94;
    ext184d_flower_vtable[2 + 97] = (void *)v97;
    ext184d_flower_vtable[2 + 101] = (void *)v101;
    ext184d_flower_vtable[2 + 102] = (void *)v102;
    ext184d_flower_vtable[2 + 108] = (void *)v108;
    player_vt[2 + 22] = (void *)p_evade;
    player_vt[2 + 24] = (void *)p_phys;
    player_vt[2 + 25] = (void *)p_recv;
    player_vt[2 + 27] = (void *)p_knock;
    player_vt[2 + 57] = (void *)p_freeze;
    player_vt[2 + 58] = (void *)p_shock;
    player.vt = player2.vt = foe.vt = player_vt;
    player.floor = player2.floor = 5;
    player.spheres = &psphere;
    player2.entity_id = 1;
    foe.entity_id = 0x1020;
    entity_list[0] = &player;

    // ---- fichier absent, mémoire pleine
    check(1, ext184d_illgill_create(rec) == 0 && ext184d_lily_create(rec) == 0);
    bml_fail = 1;
    ext184d_illgill_load_assets();
    check(2, bml_released == 1 && ext184d_illgill_create(rec) == 0);
    ext184d_illgill_release_assets();
    ext184d_lily_load_assets();
    check(3, bml_released == 2 && ext184d_lily_create(rec) == 0 && TObjEneRe2Flower_model == 0 && font_new == 0);
    ext184d_lily_release_assets();
    check(4, bml_released == 2 && font_free == 0);
    alloc_fail = 1;
    ext184d_illgill_load_assets();
    check(5, ext184d_illgill_create(rec) == 0);
    alloc_fail = bml_fail = 0;

    // ---- chargement, création
    bp_n = 0;
    ext184d_illgill_load_assets();
    check(6, bml_desc->model_count == 1 && bml_desc->motion_count == 10 && same(bml_desc->file, "zone184d_illgill.bml")
              && same(bml_desc->motions[9], "dead_darkand_body.njm") && bp_n == (GC_DATA ? 0 : 7));
    alloc_fail = 1;
    check(7, ext184d_illgill_create(rec) == 0);
    alloc_fail = 0;
    fade_hidden = 0;
    Ill *e = make(rec);
    check(8, e && sizeof(Ill) == 0x41C && e->size == 0x41C && e->phase == 0 && e->appearing == 1 && fade_hidden == 1
              && e->scale.x == 1.2f && (e->attribute_flags & 8) && e->target_id == 0xFFFF && e->fx[0] == 0);
    check(9, e->center.y == 12.5f && e->center.x == 10.0f && e->current_hp == 400 && e->prev_hp == 400
              && e->spheres->radius == 7.2f && !(e->entity_flags & 0x2000));
    check(10, same(((const char *(*)(void *))VT(e, 13))(e), "Ill Gill"));

    // ---- phase 0 : apparition, ronde, retour
    g_near = 100.0f;
    place(10.0f, 60.0f);
    ((Fn)VT(e, 37))(e);
    check(11, e->target == 0);                          // pas de cible pendant l'apparition
    fade_in = 0;
    frames(e, 5);
    check(12, e->phase_step == 1 && appear_n == 1 && e->appearing && (e->entity_flags & 0x4040000) == 0x4040000);
    fade_in = 1;
    frames(e, 2);
    check(13, e->phase_step == 2 && !e->appearing && !(e->entity_flags & 0x4040000) && wander_n == 1 && lock_n == 7
              && radar_n == 7);
    e->pos.x = 200.0f;
    e->angle_y = 0;
    frames(e, 3);
    check(14, wander_n == 1 && moves == 3 && e->pos.x < 199.0f && e->motion_index == 1);
    g_floor = 0;
    frame(e);
    check(15, e->motion_index == 0);
    g_floor = 1;

    // ---- recherche, portée, choix de l'attaque
    e = awake(rec);
    check(16, e->target == &player && e->phase == 2 && e->motion_index == 1);
    place(10.0f, 40.0f);
    e->angle_y = 0;
    check(17, in_range(e) == 1 && e->attack_index == 0);
    place(10.0f, 70.0f);
    n = in_range(e) == 1 && e->attack_index == 2;
    e->angle_y = 0x1400;
    n = n && in_range(e) == (GC_DATA ? 1 : 0) && (!GC_DATA || e->attack_index == 3);
    check(18, GC_DATA ? n : 1);
    e->angle_y = 0;
    player.player_flags = 1;                            // déjà tenu par l'ombre : le poing seul
    n = in_range(e);
    player.player_flags = 0;
    check(19, n == 0);
    place(10.0f, 200.0f);
    n = in_range(e);
    e->entity_flags |= 0x2000;
    check(20, n == 0 && in_range(e) == 1 && e->attack_index == 3);
    e->entity_flags &= ~0x2000;
    player.entity_flags = 0x800;
    n = in_range(e);
    frame(e);
    check(21, n == 0 && e->target == 0);
    player.entity_flags = 0;
    num_enemies = 1;
    entity_list[1] = (Ent *)&foe;
    foe.center.x = 10.0f;
    foe.center.z = 30.0f;
    e->entity_flags |= 0x10;                            // confus : l'ennemi le plus proche
    ((Fn)VT(e, 37))(e);
    check(22, e->target == (Ent *)&foe && e->target_id == 0x1020);
    num_enemies = 0;
    entity_list[1] = 0;

    // ---- phase 2 : poursuite
    e = awake(rec);
    place(110.0f, 20.0f);                               // à 90 degrés
    frame(e);
    n = e->phase_step == 0 && follow_n == 1;
    i = until_step(e, 2, 40);
    check(23, n && i > 5 && i < 20);
    clear_counts();
    e->motion_frame = 0.0f;
    frames(e, 45);
    check(24, steer_n > 30 && se_n[0] >= 2 && e->pos.x > 30.0f);
    place(1000.0f, 20.0f);
    e->phase_step = 0;
    frame(e);
    check(25, e->target == 0);

    // ---- phase 3 : poing, quatre effets
    place(10.0f, 40.0f);
    g_rand = 0.36f;                                     // 0,36 : ni mort, puis foudre
    e = awake(rec);
    e->angle_y = 0;
    begin_attack(e, 0);
    n = e->phase == 3 && (e->entity_flags & 0x200000);
    frame(e);
    check(26, n && e->punch == 2 && e->motion_index == 2 && e->hit_frame == 30 && create_n == 2 && kinds[0] == 0xA1
               && kinds[1] == 0x188 && se_n[5] == 1);
    n = until_step(e, 3, 200);
    check(27, n > 30 && se_n[6] == 1 && recv_n == 1 && recv_kind == 3 && shock_n == 1 && se_n[10] == 1 && killed_fx == 2
               && set_pos_n > 30);
    // ((1 + 1) * 20 + 45 / 4) * 5 - 70 / 2
    check(28, recv_power == 220.0f);
    n = until_free(e, 100);
    check(29, n == 31 && e->timer == 0);
    g_rand = 0.6f;
    begin_attack(e, 0);
    until_step(e, 3, 200);
    check(30, e->punch == 1 && kinds[0] == 0x1E && kinds[1] == 0x1F && freeze_n == 1 && effhit_n == 1 && phys_n == 1
               && phys_k == 0.6f && recv_n == 0 && se_n[10] == 1);
    player.res_ice = 50;                                // 0,75 - 0,5 < 0,6 : pas de gel, le coup reste
    begin_attack(e, 0);
    until_step(e, 3, 200);
    check(31, freeze_n == 0 && phys_n == 1);
    player.res_ice = 0;
    g_rand = 0.2f;
    begin_attack(e, 0);
    until_step(e, 2, 10);
    check(32, e->punch == 3 && e->motion_index == 3 && e->hit_frame == 35 && create_n == 3 && kinds[2] == 0x1C8);
    until_step(e, 3, 200);
    check(33, recv_n == 1 && recv_kind == 5 && recv_power == 50.0f && phys_n == 1 && phys_k == 1.0f && se_n[11] == 1
               && se_n[10] == 0 && killed_fx == 3);
    e->entry_param2 = 0.2f;                             // fiches des quêtes de la Tour : coup simple
    begin_attack(e, 0);
    until_step(e, 3, 200);
    check(34, e->punch == 0 && e->motion_index != 2 && create_n == 3 && recv_n == 0 && phys_n == 1 && knock_n == 1
               && knock_k == 20.0f && se_n[10] == 1);
    evade_ok = 0;
    begin_attack(e, 0);
    until_step(e, 3, 200);
    evade_ok = 1;
    check(35, phys_n == 0 && recv_n == 0 && se_n[10] == 0);
    begin_attack(e, 0);
    until_step(e, 2, 10);
    e->current_hp = 300;
    e->entity_flags |= 0x200;
    ((Fn)VT(e, 70))(e);                                 // touché pendant le poing : pas de recul
    check(36, e->phase == 3 && e->prev_hp == 300 && !(e->entity_flags & 0x200));

    // ---- phase 4 : charge
    e = awake(rec);
    e->angle_y = 0;
    place(10.0f, 120.0f);
    begin_attack(e, 3);
    n = e->phase == 4 && e->motion_index == 7;
    frame(e);
    check(37, n && e->phase_step == 1 && (e->entity_flags & 0x4000000) && (e->spheres->flags & 0x100) && se_n[1] == 1
               && e->dest.z > 150.0f && e->motion_index == 8);
    n = until_step(e, 2, 30);
    check(38, n == 11 && !(e->entity_flags & 0x4000000) && !(e->spheres->flags & 0x100) && create_n == 2
               && kinds[0] == 0xF4 && set_entry_n == (GC_DATA ? 2 : 0));
    g_touch = 1;
    frames(e, 5);
    check(39, phys_n == 1 && knock_k == 40.0f && quake_n == 1 && (player.entity_flags & 0x400) && se_n[2] == 5
               && e->pos.z > 38.0f);
    player.entity_flags = 0;
    g_touch = 0;
    n = until_step(e, 4, 200);
    check(40, n > 10 && n < 60 && e->rushed[0] == 0 && e->rush_frames == 0 && killed_fx == 2 && e->fx[0] == 0);
    n = until_free(e, 100);
    check(41, n == 21 && e->target == 0 && e->target_id == 0xFFFF);
    e = awake(rec);
    e->angle_y = 0;
    g_dest = 0;                                         // aucun chemin : la charge s'arrête
    begin_attack(e, 3);
    frame(e);
    check(42, e->phase_step == 4 && g_dest_calls == 2 && se_n[1] == 0);
    g_dest = 1;
    e->phase_step = 0;
    e->entity_flags |= 0x2000;
    e->target_id = 0x1020;                              // un ennemi n'est pas une cible de charge
    frame(e);
    check(43, e->target == 0 && !(e->entity_flags & 0x4202000));

    // ---- phase 5 : ombre
    place(10.0f, 65.0f);
    e = awake(rec);
    e->angle_y = 0;
    begin_attack(e, 2);
    frame(e);
    n = e->phase == 5 && e->phase_step == 1 && e->motion_index == 4;
    i = until_step(e, 2, 60);
    check(44, n && i > 10 && rot_n == 2 && kinds[0] == 0xF7 && set_entry_n == (GC_DATA ? 2 : 0) && e->fx[0] != 0);
    Kage *k = (Kage *)(pool + pool_used);               // prochain objet du tas
    n = until_step(e, 4, 100);
    check(45, n > 20 && se_n[7] == n && k->state == 0 && k->frames == 180 && k->id == 0 && k->pos.z == 65.0f);
    n = until_free(e, 60);
    check(46, n == 11 && killed_fx == 1 && e->fx[0] == 0);
    k->flags = 0;
    frame(k);
    check(47, hold_n == 1 && hold_frames == 180 && k->state == 1);
    for (i = 0; i < 400 && !(k->flags & 1); i++)
        frame(k);
    check(48, i == 183 && se_n[8] == 182 && hold_n == 1);
    begin_attack(e, 2);
    e->target_id = 0;
    until_step(e, 2, 100);
    unsigned long used = pool_used;
    place(-40.0f, -20.0f);                              // sorti de l'angle : pas d'ombre
    frame(e);
    check(49, e->phase_step == 4 && pool_used == used);

    // ---- phases 7 et 8 : recul, colère, mort
    place(10.0f, 60.0f);
    e = awake(rec);
    e->current_hp = 200;
    ((Fn)VT(e, 70))(e);
    n = e->phase == 7 && e->motion_index == 5;
    e->entity_flags |= 0x600;
    for (i = 0; i < 200 && (e->entity_flags & 0x600); i++)
        frame(e);
    frame(e);
    check(50, n && i > 30 && i < 60 && se_n[3] == 1 && e->prev_hp == 200 && !(e->entity_flags & 0x2000));
    ((Fn)VT(e, 66))(e);
    e->current_hp = 99;                                 // moins du quart des PV : ne fait plus que charger
    ((Fn)VT(e, 70))(e);
    e->entity_flags |= 0x200;
    for (i = 0; i < 200 && (e->entity_flags & 0x200); i++)
        frame(e);
    check(51, (e->entity_flags & 0x2000) && e->target == 0 && e->target_id == 0xFFFF);
    clear_counts();
    ((Fn)VT(e, 71))(e);
    ((Fn)VT(e, 71))(e);
    n = e->phase == 8 && exp_calls == 1 && cleared_calls == 1 && last_once == 0xF2 && !(e->spheres->flags & 0x10001);
    for (i = 0; i < 300 && !(e->flags & 1); i++)
        frame(e);
    check(52, n && i > 60 && i < 90 && se_n[4] == 1 && se_n[9] == 1 && spot_n == 1 && death_fx == 1 && last_once == 0xF0);

    // ---- états, rendu, param1, destruction
    rec[3] = 1.0f;
    e = make(rec);
    n = (e->entity_flags & 0x2000) && ((FnL)VT(e, 48))(e) == 0 && e->appearing;
    g_freeze = 1;
    check(53, n && ((FnL)VT(e, 48))(e) == 1 && !e->appearing && !(e->entity_flags & 0x4040000));
    rec[3] = 0.0f;
    e = make(rec);
    ((Fn)VT(e, 2))(e);
    n = fade_draws == 1 && draws == 1;
    e->appearing = 0;
    view = 2;
    ((Fn)VT(e, 2))(e);
    n = n && easy == 1 && e->hand.x == 50.0f && e->muzzle.x == 44.0f && e->trail0.x == 40.0f && e->trail1.x == 27.0f;
    view = 0;
    ((Fn)VT(e, 2))(e);
    view = 1;
    check(54, n && e->hand.x == 10.0f && draws + easy == 2);
    e->fx[1] = &fx_pool[0];
    killed_fx = freed = 0;
    ((void *(*)(void *, short))VT(e, 0))(e, 1);
    bml_released = 0;
    ext184d_illgill_release_assets();
    ext184d_illgill_release_assets();
    check(55, killed_fx == 1 && freed == 1 && bml_released == 1 && ext184d_illgill_create(rec) == 0);

    // ---- Del Lily
    ext184d_lily_load_assets();
    n = TObjEneRe2Flower_model != 0 && font_new == 1 && flower_node_index == 0 && bml_desc->motion_count == 7
        && same(bml_desc->models[0], "dkflower_root.nj");
    Lily *l = (Lily *)ext184d_lily_create(rec);
    check(56, n && l && sizeof(Lily) == 0x448 && (l->flower_flags & 0xC00) == 0x800 && l->attribute_flags == 8
               && l->spheres[0].radius == 10.0f && l->spheres[1].radius == 20.0f && l->drop_rt_index == 0x53
               && l->current_hp == (GC_DATA ? 1000 : 400) && same(((const char *(*)(void *))VT(l, 13))(l), "Del Lily")
               && ext184d_flower_vtable[2 + 93] != l->vt[2 + 93]);
    clear_counts();
    TObjEnemy_set_phase(l, 1);
    n = appear_n == 1 && (l->flower_flags & 8) && !(l->spheres[0].flags & 1) && (l->spheres[1].flags & 1);
    lily_events(l, 1);
    n = n && l->phase == 2 && !(l->flower_flags & 8) && !(l->spheres[0].flags & 1) && (l->spheres[1].flags & 1);
    TObjEnemy_set_phase(l, 3);                          // poursuite : sphère 0, son propre
    n = n && (l->spheres[0].flags & 1) && track_n == 1 && se_n[20] == 1;
    TObjEnemy_set_phase(l, 4);
    lily_events(l, 80);
    n = n && megid_n == 1 && megid_level == (GC_DATA ? 13 : 1) && se_n[12] == 1 && l->phase == 3;
    check(57, n && l->charge_particles == 0);
    l->flower_target = &player;
    clear_counts();
    TObjEnemy_set_phase(l, 5);
    lily_events(l, 120);
    n = l->phase == 3 && phys_n >= 2 && knock_k == 3.0f && se_n[18] == phys_n;
    curse_target = &player2;
    TObjEnemy_set_phase(l, 6);
    lily_events(l, 40);
    check(58, n && l->phase == 3 && curse_fx == 1 && se_n[13] == 1 && hp_val == 1 && hp_to == 1 && hp_from == 0x1010);
    clear_counts();
    g_rand = 0.2f;
    TObjEnemy_set_phase(l, 9);
    l->max_hp = 100;
    l->current_hp = 20;                                 // moins du quart : rafale après le recul
    for (i = 0; i < 300 && l->phase == 9; i++)
        lily_events(l, 1);
    n = l->phase == 8 && se_n[17] == 1 && l->after_flinch_phase == 8;
    for (i = 0; i < 600 && l->phase == 8; i++)
        lily_events(l, 1);
    check(59, n && i > 440 && i < 460 && l->phase == 10 && se_n[15] == 1 && se_n[14] > 5 && strike_kind == 0
               && strike_power == (GC_DATA ? 500.0f : 20.0f) && strike_k == strike_power && strike_radius == 30.0f
               && strike_mask == 1 && se_n[16] == 1 && exp_calls == 1);
    fade_out = 0;
    lily_events(l, 150);
    n = l->frames == 1 && spot_n == 1 && death_fx == 1 && fade_frames == 10 && l->fade.level == 3.0f
        && l->fade.color[0] == 1.0f && l->fade.color[1] == 0.0f && (l->flower_flags & 8) && l->pos.y == 0.0f;
    fade_out = 1;
    lily_events(l, 2);
    ext184d_lily_release_assets();
    ext184d_lily_release_assets();
    check(60, n && l->phase == 11 && despawn_n > 0 && bml_released == 2 && font_free == 1 && TObjEneRe2Flower_model == 0
               && ext184d_lily_create(rec) == 0 && other_se == 0);
    return nres;
}

}
