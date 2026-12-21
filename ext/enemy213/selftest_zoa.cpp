// Phase 213 (docs/dc/331-sinow-zoa.md) : essai de zoa.cpp sous qemu-sh4, sans le jeu.
// tools/dc/enemy213.py --selftest compile ce fichier avec zoa.cpp et bp213.cpp (mwshc), les lie et lance le tout sous
// qemu-sh4 (mode utilisateur). Les fonctions du jeu sont remplacées par des bouchons : ceux de ce fichier imitent le
// jeu ou enregistrent leurs arguments ; les autres ne font rien.
// Ce qui est essayé : chargement, fichier absent, repli sans table GC, création de Zoa et de Zele et paramètres de
// placement, les dix-neuf phases, ruée (et abandons), coup d'épée (renversement, vol d'arme), Barta (Gi, Ra, cône),
// soutien (normal, Ultime), furtivité (montée, descente, perte, états subis), téléportation, recul, mort, rendu,
// libération.
// Ce qui ne l'est pas : le vrai décor, les vraies collisions, le vrai dessin, le son, les vraies techniques.
// Pas dans le manifeste : ce n'est pas une source de l'extension.
// @cases 43
// @flags -O4
#include "include/enemy213.h"
#include "include/zoa.h"

extern "C" {

// ---- globales du jeu ---------------------------------------------------------------------------
struct THeap { long f; };
static THeap heap0;
THeap *obj_heap = &heap0;
void *tl_04;
unsigned long difficulty = 0;
unsigned long _nj_control_3d_flag_ = 0x401;
unsigned long saved_nj_control_3d_flag;
float online_view_far = 300.0f, online_view_near = 150.0f;
float _nj_unit_matrix_[16];
void *TObjEneDD_ST_vtable[2 + 110];
extern const unsigned long *const ext213_bp_table = 0;       // repli DC

void stub_generic(void) {}

// ---- état des bouchons -------------------------------------------------------------------------
static char pool[0x10000];
static unsigned long pool_used;
static long freed, heap_fail, sy_freed;
static const BmlDesc213 *bml_desc;
static long bml_fail, bml_released;
static NjObject objs[64];
static NjCnkModel mdl9, mdl38;
static unsigned long plist9[4] = { 0x00000017, 0x11111111, 0, 0 };      // matériau DAS : couleur en +4
static unsigned long plist38[4] = { 0x00000008, 0x22222222, 0, 0 };     // morceau de texture : pas de couleur
static TexName tex6[6];
static TexList tl6 = { tex6, 6 };
static BmlEntry entries[1];
static NjMotion mots[11];
static MotionEntry motions[11];
static long bp_idx[8], bp_n, bp_ok, drop_rt, machine;
static ZoaMove move0, move1;
static char stats0[0x40], resist0[0x40], stats1[0x40], resist1[0x40];
static long attack0[12], attack1[12];
static void *fade_vt[2 + 9];
static long fade_begin, fade_end, fades_freed;
static long last_se, se_list[64], se_n;
static long once_ids[8], once_n, counted_id, counted_n;
static float warp_y;
static long warps;
static float frame_at = -1.0f;                  // image atteinte (TObjMotion_frame_reached)
static long g_retarget, g_visible = 1, g_find, g_block, g_nofloor, g_land = 1, g_water, wall_left, g_canhit = 1;
static float g_dmg = 10.0f;
static float rq[8];
static long rq_n, rq_i;
static float g_rand = 0.99f;
static long immob, untarget, target, spheres_off, defeated, cleared, probe_on, invincible, airborne, grounded;
static long turns, locks, radar, parent_hits, knock, finds, anims;
static long draws, easy_draws, object_draws;
static float tr_y;
static void (*node_cb)(void *);
static ZoaSphere spheres_store[8];
static long sphere_n, spheres_freed;
static ZoaPoly ground_poly = { { 0.0f, -1.0f, 0.0f }, { 0.0f, 1.0f, 0.0f } };
static ZoaFloor floor0 = { 0, &ground_poly };
static ZoaObj player, player2;
static ZoaItem weapon;
static void *player_vt[2 + 30];
static long took_hit, took_damage, unequip_id, f8_n, boom_n, breakup_n;
static const void *breakup_table;
static long breakup_pieces;
static long gi_n, ra_n, sifta_n, deband_n, zarua_n, jelin_n, tech_level, gi_angle;
static Vec3f gi_pos;
static long table_made, table_freed;
static NjMotion *table_motion;
static float table_frame;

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
    for (long i = 0; i < 40; i++)
        r = 0.5f * (r + x / r);
    return r;
}
static float fabs_(float x) { return x < 0.0f ? -x : x; }

void *THeap_heap_alloc(THeap *h, unsigned long n) { return heap_fail ? 0 : bump(n); }
void THeap_heap_free(THeap *h, void *p) { freed++; }
void *syMalloc_wrap(unsigned long n) { return bump(n); }
void syFree_operator_delete(void *p) { sy_freed++; }
void *TObjEneDD_ST_ctor(void *o, void *parent) { zero(o, 0, 0x3DC); return o; }
void *TObjEneDD_ST_dtor(void *o, short del) { return o; }
void TObjEnemy_setup_collision_spheres(void *o, ZoaSphere *s, long n) {
    Zoa *e = (Zoa *)o;
    e->spheres = &spheres_store[sphere_n++ & 7];
    *e->spheres = *s;
    e->sphere_count = n;
}
void entity_free_collision_spheres(void *e) { spheres_freed++; }
void entity_set_collision_flags(void *o, long i, unsigned long f) { ((Zoa *)o)->spheres[i].flags |= f; }
void entity_clear_collision_flags(void *o, long i, unsigned long f) { ((Zoa *)o)->spheres[i].flags &= ~f; }
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c) {
    BinModel *bm = (BinModel *)m;
    bml_desc = (const BmlDesc213 *)desc;
    bm->entry = 0;
    bm->motion = 0;
    if (bml_fail)
        return;
    for (long i = 0; i < 6; i++)
        tex6[i].texaddr = 0x100 + i;
    entries[0].object = objs;
    entries[0].texlist = &tl6;
    for (long i = 0; i < 11; i++) {
        mots[i].nb_frame = 30 + i;
        motions[i].motion = &mots[i];
    }
    bm->entry = entries;
    bm->motion = motions;
}
void TBinModel_release(void *m, long a) { bml_released++; }
NjObject *object_tree_get_node(NjObject *root, long n) { return root == objs && n < 64 ? &objs[n] : 0; }
void *node_point_table_init_with_motion(void *t, NjObject *o, NjMotion *m, float f) {
    table_made++;
    table_motion = m;
    table_frame = f;
    return t;
}
void *node_point_table_dtor(void *t, short del) { table_freed++; return t; }
void *battle_param_get_stats(long k) { bp_idx[bp_n++ & 7] = k; return k == 6 ? stats0 : stats1; }
void *battle_param_get_attack_data(long k) { bp_idx[bp_n++ & 7] = k; return k == 6 ? (void *)attack0 : (void *)attack1; }
void *battle_param_get_resist_data(long k) { bp_idx[bp_n++ & 7] = k; return k == 6 ? resist0 : resist1; }
void *battle_param_get_movement_data(long k) { bp_idx[bp_n++ & 7] = k; return k == 6 ? &move0 : &move1; }

// fondu additif : mêmes règles que TMaterialFadeAdditive DC (8C114B30..)
static void f_frames(ZoaFade *f, long n) { f->speed = 2.0f / (float)n; }
static void f_show(ZoaFade *f) { f->level = 2.0f; }
static void f_hide(ZoaFade *f) { f->level = 0.0f; }
static long f_out(ZoaFade *f) { f->level -= f->speed; return !(f->level > 0.0f); }
static long f_in(ZoaFade *f) { f->level += f->speed; return !(2.0f > f->level); }
static void f_begin(ZoaFade *f) { fade_begin++; }
static void f_end(ZoaFade *f) { fade_end++; }
void *TMaterialFadeAdditive_ctor(ZoaFade *f) { f->vt = fade_vt; f->level = 0.0f; f->speed = 0.04f; return f; }
void *TMaterialFadeAdditive_dtor(ZoaFade *f, short del) { fades_freed++; return f; }
void enemy_fade_start_appear(ZoaFade *f) { f_frames(f, 10); f->level = -(f->speed * 30.0f); }

// machinerie d'état DC (TObjEnemy_set_phase 8C05A200, update_phase : test puis mise à jour)
typedef void (*PhaseFn)(void *, long, long);
static long phase_log[64], phase_n;
void TObjEnemy_set_phase(void *o, long p) {
    Zoa *e = (Zoa *)o;
    phase_log[phase_n++ & 63] = p;
    ((PhaseFn)e->vt[2 + 93])(e, e->phase, 5);
    ((PhaseFn)e->vt[2 + 93])(e, p, 4);
    e->phase = (short)p;
}
static void update_phase(Zoa *e) {
    ((PhaseFn)e->vt[2 + 93])(e, e->phase, 3);
    ((PhaseFn)e->vt[2 + 93])(e, e->phase, 0);
}
static long dd_update(Zoa *e) { return immob ? 4 : 0; }
static long view_ret = 1;
static long in_view(Zoa *e, float a, float b) { return a == 250.0f && b == 15.0f ? view_ret : 0; }
static long in_view_online(Zoa *e, float a, float b, float c) { return a == 150.0f && b == 300.0f ? view_ret : 0; }
static long v_parent_hit(Zoa *e, void *src, float k) { parent_hits++; return 7; }
static void v_untarget(Zoa *e) { untarget++; }
static void v_target(Zoa *e) { target++; }
static void v_spheres_off(Zoa *e) { spheres_off++; }
static void v_inv_on(Zoa *e) { invincible = 1; }
static void v_inv_off(Zoa *e) { invincible = 0; }
static void v_air(Zoa *e) { airborne++; }
static void v_ground(Zoa *e) { grounded++; }
static void v_radar(Zoa *e) { radar++; }
static long v_land(Zoa *e) {
    e->pos.y = 0.0f;
    return g_land;
}
void enemy_set_ai_state(void *o, long s) { ((Zoa *)o)->flinch_return_phase = s; }
void TObjEnemy_clear_damage_state(void *e) { cleared++; }
void TObjEnemy_call_init_from_enemy_entry(void *o, void *rec) {
    Zoa *e = (Zoa *)o;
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
    bp_ok = (s == stats0 && a == attack0 && r == resist0) ? 1 : (s == stats1 && a == attack1 && r == resist1) ? 2 : 0;
}
void entity_set_attribute_machine(void *e) { machine++; }
void TObjEnemy_set_drop_rt_index(void *e, long i) { drop_rt = i; }

// collisions : la sonde (masque 0x13A01) touche si g_block
void entity_collide_with_enemies(void *o) {
    Zoa *e = (Zoa *)o;
    if (e->spheres->flags == 0x13A01 && g_block)
        e->spheres->flags |= 0x100000;
}

// cible
long TObjEneDD_ST_check_target_or_retarget(void *o, float r) {
    ((Zoa *)o)->target_entity = g_retarget && r == 200.0f ? &player : 0;
    return g_retarget;
}
long TObjEneDD_ST_check_target_visible(void *o) { return g_visible; }
long TObjEneDD_ST_check_target_visible_or_any(void *o) { return g_visible; }
void TObjEneDD_ST_target_point_from_target(void *o) {
    Zoa *e = (Zoa *)o;
    if (e->target_entity)
        e->target_pos = e->target_entity->pos;
}
void TObjEneDD_ST_update_target_direction(void *o) {
    Zoa *e = (Zoa *)o;
    float x = e->target_pos.x - e->pos.x, z = e->target_pos.z - e->pos.z;
    float d = sq(x * x + z * z);
    e->target_distance = d;
    e->target_dir.x = d > 0.0f ? x / d : 0.0f;
    e->target_dir.y = 0.0f;
    e->target_dir.z = d > 0.0f ? z / d : 1.0f;
}
void TObjEneDD_ST_turn_toward_target_dir(void *e, long s) { turns++; }
long TObjEneDD_ST_find_nearest_target(void *o, float r) {
    finds++;
    if (g_find && r == 200.0f) {
        ((Zoa *)o)->target_entity = &player;
        return 1;
    }
    return 0;
}
long entity_is_alive(void *p) { return p != 0; }
long entity_is_active_target(void *p) { return p != 0; }
void entity_knock_back_target_kind18(void *e, void *t) { knock++; }
void enemy_on_defeated(void *e) { defeated++; }
void enemy_enable_obstacle_probe(void *e) { probe_on = 1; }
void enemy_disable_obstacle_probe(void *e) { probe_on = 0; }
static void *slide(void *o, float x, float z, float k) {
    Zoa *e = (Zoa *)o;
    e->pos.x += x * k;
    e->pos.z += z * k;
    e->pos.y = 0.0f;
    return 0;
}
void *enemy_move_probe_to_wall_snap_floor(void *o, float x, float z, float k) { return slide(o, x, z, k); }
void *enemy_move_probe_stop_snap_floor(void *o, float x, float z, float k) { return slide(o, x, z, k); }
void *enemy_move_slide_update_floor(void *o, float x, float z, float k) { return slide(o, x, z, k); }
void *enemy_move_slide_snap_floor(void *o, float x, float z, float k) { return slide(o, x, z, k); }
void *enemy_turn_and_move_slide_snap_floor(void *o, long s, float k) {
    Zoa *e = (Zoa *)o;
    return slide(o, e->target_dir.x, e->target_dir.z, k);
}
void LockOn_offer_object_as_target_wrap(void *e) { locks++; }
long is_ultimate_difficulty(void) { return difficulty == 3; }
long clamp_technique_level(long l) { return l; }
void TObjMotion_advance_motion(void *e) { anims++; }
long TObjMotion_frame_reached(void *e, float f) { return f == frame_at; }
void *csnVector(Vec3f *a, Vec3f *b, long m) {
    if (wall_left > 0 && m == 0x88E0) {
        wall_left--;
        return &floor0;
    }
    return 0;
}
ZoaFloor *csnVectorUnder(Vec3f *p, void *cells, long m) {
    floor0.attr = g_water ? 4 : 0;
    return g_nofloor || m != 0x15 ? 0 : &floor0;
}
void *csnVecterUnder(Vec3f *p, long m) { return g_nofloor || m != 0x15 ? 0 : &floor0; }
long scene_find_room_at_position(Vec3f *p) { return p->z > 500.0f ? 2 : 1; }
static long edit;
long is_edit_mode(void) { return edit; }
static long online;
long is_online_game(void) { return online; }
long snd_play_se_at_pos(long id, Vec3f *p, long a, long b) {
    last_se = id;
    se_list[se_n++ & 63] = id;
    return 0;
}
float entity_rand_float(void *e) { return rq_i < rq_n ? rq[rq_i++] : g_rand; }
static void rands(float a, float b, float c, float d) {
    rq[0] = a;
    rq[1] = b;
    rq[2] = c;
    rq[3] = d;
    rq_n = 4;
    rq_i = 0;
}
static void rands_off(void) { rq_n = rq_i = 0; }
// angles : sinus par série, atan2 par polynôme (assez précis pour les essais)
static float fsin(long a) {
    a &= 0xFFFF;
    if (a == 0 || a == 0x8000)
        return 0.0f;
    if (a == 0x4000)
        return 1.0f;
    if (a == 0xC000)
        return -1.0f;
    float x = (float)(a >= 0x8000 ? a - 0x10000 : a) * (6.2831853f / 65536.0f);
    if (x > 1.5707963f)
        x = 3.1415926f - x;
    else if (x < -1.5707963f)
        x = -3.1415926f - x;
    float x2 = x * x;
    return x * (1.0f - x2 / 6.0f * (1.0f - x2 / 20.0f * (1.0f - x2 / 42.0f * (1.0f - x2 / 72.0f))));
}
float njSin(long a) { return fsin(a); }
float njCos(long a) { return fsin(a + 0x4000); }
float atan2f(float y, float x) {
    float ax = fabs_(x), ay = fabs_(y);
    if (ax == 0.0f && ay == 0.0f)
        return 0.0f;
    float t = ay <= ax ? ay / ax : ax / ay;
    float t2 = t * t;
    float r = t * (0.99997726f + t2 * (-0.33262347f + t2 * (0.19354346f + t2 * (-0.11643287f + t2 * (0.05265332f
                                                                                                 - 0.01172120f * t2)))));
    if (ay > ax)
        r = 1.5707963f - r;
    if (x < 0.0f)
        r = 3.1415926f - r;
    return y < 0.0f ? -r : r;
}
long angle_approach(long a, long t, long s) {
    long d = (short)(t - a);
    return a + (d > s ? s : d < -s ? -s : d);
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
void vec3_rotate_y_and_add(Vec3f *v, Vec3f *add, long a) {
    v->x += add->x;
    v->y += add->y;
    v->z += add->z;
}
void *TParticleCtrl_spawn_once(Vec3f *p, long id) { once_ids[once_n++ & 7] = id; return 0; }
void *TParticleCtrl_spawn_counted(Vec3f *p, long id, long d, long l) { counted_id = id; counted_n = l; return 0; }
void enemy_play_warp_in_effect(Vec3f *p) { warps++; warp_y = p->y; }
void particle_spawn_f8_at(Vec3f *p, long n) { f8_n += n; }
void spawn_explosion_particles(Vec3f *p) { boom_n++; }
void TBreakUpMdl_create(void *t, const void *params, void *tl, Vec3f *p, long a) {
    breakup_n++;
    breakup_table = t;
    breakup_pieces = *(const long *)params;
}
void TTecGiBarta_create(void *o, Vec3f *p, long a, long l) { gi_n++; gi_pos = *p; gi_angle = a; tech_level = l; }
void TTecRaBarta_create_cast(void *o, Vec3f *f, Vec3f *t, long l) { ra_n++; tech_level = l; }
void TTecSifta_create(void *o, Vec3f *p, long l) { sifta_n++; tech_level = l; }
void TTecDeband_create(void *o, Vec3f *p, long l) { deband_n++; }
void TTecZarua_create(void *o, Vec3f *f, Vec3f *t, long l) { zarua_n += t == &player.center; tech_level = l; }
void TTecJelin_create(void *o, Vec3f *f, Vec3f *t, long l) { jelin_n += t == &player.center; }
void player_send_unequip_item(void *p, long id) { unequip_id = id; }
void player_get_technique_node_point(void *p, Vec3f *out) { *out = ((ZoaObj *)p)->pos; }
void set_object_node_callback(void (*cb)(void *)) { node_cb = cb; }
void enemy_camera_calc_point(Vec3f *in, Vec3f *out) {
    out->x = 3.0f;
    out->y = 33.0f;
    out->z = 3.0f;
}
void entity_draw_simple_motion(void *e) {
    draws++;
    for (long i = 0; node_cb && i < 63; i++)       // 63 nœuds, comme le modèle GC
        node_cb(0);
}
void entity_draw_easy_motion(void *e) { easy_draws++; }
void njCnkSimpleDrawObject(NjObject *o) { object_draws++; }
void njTranslate(void *m, float x, float y, float z) { tr_y = y; }
static long p_can(ZoaObj *t, void *src, float k) { return g_canhit; }
static float p_hit(ZoaObj *t, void *src, float k) { took_hit++; return g_dmg; }
static void p_damage(ZoaObj *t, void *src, float k) { took_damage += k == 3.0f; }

// ---- outils de l'essai ---------------------------------------------------------------------------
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
static void frame(Zoa *e) { ((Fn)e->vt[2 + 1])(e); }
static void frames(Zoa *e, long n) { for (long i = 0; i < n; i++) frame(e); }
static long until_phase(Zoa *e, long p, long max) {   // images jusqu'à la phase p (max + 1 si jamais)
    for (long i = 1; i <= max; i++) {
        frame(e);
        if (e->phase == p)
            return i;
    }
    return max + 1;
}
static void at(Zoa *e, float f) {                 // une image où la motion atteint f
    frame_at = f;
    e->motion_frame = f;
    frame(e);
    frame_at = -1.0f;
}
static void done(Zoa *e) {                        // une image où la motion est finie
    e->motion_ctrl |= 0x10;
    frame(e);
    e->motion_ctrl &= ~0x10;
}
struct Rec { float x, y, z, p1, p2, p3, p4, p5; long p6; };
static Zoa *make(float p1, long p6, float y) {
    Rec r = { 0.0f, 0.0f, 0.0f, 0.0f, 0.1f, 0.2f, 0.3f, 0.4f, 0 };
    r.y = y;
    r.p1 = p1;
    r.p6 = p6;
    return (Zoa *)ext213_zoa_create(&r);
}
static void put(ZoaObj *p, float x, float z) {
    p->pos.x = x;
    p->pos.y = 0.0f;
    p->pos.z = z;
    p->center = p->pos;
    p->center.y = 10.0f;
}
static void home(Zoa *e, long phase) {            // au départ, face à +z, puis la phase voulue
    e->pos = e->spawn_pos;
    e->pos.y = 0.0f;
    e->angle_y = 0;
    e->zoa_flags = 0;
    e->stealth = 0;
    e->reveal = 0;
    e->motion_frame = 0.0f;
    e->motion_ctrl = 0;
    e->target_entity = &player;
    e->entity_flags = 0;
    e->spheres->flags = 0x10003;
    e->fade.level = 0.0f;
    e->phase = 13;
    rands_off();
    TObjEnemy_set_phase(e, phase);
}
static void generic(void **v, long n) { for (long i = 0; i < n; i++) v[i] = (void *)stub_generic; }
static int near_eq(float a, float b) { float d = a - b; return d < 0.01f && d > -0.01f; }
static long se_seen(long id) {
    for (long i = 0; i < 64; i++)
        if (se_list[i] == id)
            return 1;
    return 0;
}
static void se_clear(void) {
    for (long i = 0; i < 64; i++)
        se_list[i] = 0;
}
static long once_seen(long id) {
    for (long i = 0; i < 8; i++)
        if (once_ids[i] == id)
            return 1;
    return 0;
}
static void once_clear(void) {
    for (long i = 0; i < 8; i++)
        once_ids[i] = 0;
}

long selftest_main(unsigned long *out) {
    res = out;
    generic(TObjEneDD_ST_vtable, 2 + 110);
    TObjEneDD_ST_vtable[2 + 11] = (void *)in_view;
    TObjEneDD_ST_vtable[2 + 12] = (void *)in_view_online;
    TObjEneDD_ST_vtable[2 + 22] = (void *)v_parent_hit;
    TObjEneDD_ST_vtable[2 + 89] = (void *)dd_update;
    TObjEneDD_ST_vtable[2 + 91] = (void *)update_phase;
    TObjEneDD_ST_vtable[2 + 93] = 0;                  // nul dans le jeu
    TObjEneDD_ST_vtable[2 + 97] = (void *)v_inv_on;
    TObjEneDD_ST_vtable[2 + 98] = (void *)v_inv_off;
    TObjEneDD_ST_vtable[2 + 100] = (void *)v_spheres_off;
    TObjEneDD_ST_vtable[2 + 101] = (void *)v_untarget;
    TObjEneDD_ST_vtable[2 + 102] = (void *)v_target;
    TObjEneDD_ST_vtable[2 + 103] = (void *)v_air;
    TObjEneDD_ST_vtable[2 + 104] = (void *)v_ground;
    TObjEneDD_ST_vtable[2 + 106] = (void *)v_radar;
    TObjEneDD_ST_vtable[2 + 108] = (void *)v_land;
    generic(fade_vt, 2 + 9);
    fade_vt[2 + 1] = (void *)f_frames;
    fade_vt[2 + 2] = (void *)f_show;
    fade_vt[2 + 3] = (void *)f_hide;
    fade_vt[2 + 4] = (void *)f_out;
    fade_vt[2 + 5] = (void *)f_in;
    fade_vt[2 + 6] = (void *)f_begin;
    fade_vt[2 + 7] = (void *)f_end;
    generic(player_vt, 2 + 30);
    player_vt[2 + 22] = (void *)p_can;
    player_vt[2 + 24] = (void *)p_hit;
    player_vt[2 + 27] = (void *)p_damage;
    player.vt = player2.vt = player_vt;
    player.entity_id = 0;
    player2.entity_id = 1;
    player.player_type = 1;
    player2.player_type = 2;
    weapon.item_id = 0x123;
    player.equip[6] = player2.equip[6] = &weapon;
    objs[0].child = &objs[1];
    mdl9.plist = plist9;
    objs[9].model = &mdl9;
    mdl38.plist = plist38;
    objs[38].model = &mdl38;
    attack0[3] = attack1[3] = 0x1A00;                 // cône de Barta (attaque +0x0C)
    move0.walk_speed = 0.85f;                         // entrées GC 0x43 / 0x44, Normal
    move0.sword_step = 0.5f;
    move0.sword_motion = 0.05f;                       // 0,65 au GC : ici pour essayer la borne 0,1
    move0.damage_motion = 1.5f;
    move0.support_chance = 0.0f;
    move0.hold_frames = 4;
    move0.barta_level = 1;
    move1 = move0;
    move1.walk_speed = 1.3f;
    move1.support_chance = 0.5f;
    move1.tech_level = 12;
    move1.cast_frames = 60;
    move1.hold_frames = 3;
    move1.barta_level = 3;

    // 1-3. fichier absent ; chargement, repli DC ; table de nœuds sur la dernière image de la mort
    bml_fail = 1;
    ext213_zoa_load_assets();
    check(1, bml_released == 1 && make(0.0f, 0, 0.0f) == 0 && table_made == 0 && bp_n == 0);
    ext213_zoa_release_assets();
    bml_fail = 0;
    ext213_zoa_load_assets();
    check(2, bml_released == 1 && bml_desc && same(bml_desc->file, "zone213_zoa.bml") && bml_desc->model_count == 1
             && bml_desc->motion_count == 11 && same(bml_desc->models[0], "me3_y_me3.nj")
             && same(bml_desc->motions[7], "sword_me3_y_me3.njm")
             && same(bml_desc->motions[8], "transform_me3_y_me3_1.njm") && bp_n == 8 && bp_idx[0] == 6
             && bp_idx[3] == 6 && bp_idx[4] == 0x13 && bp_idx[5] == 0x47 && bp_idx[6] == 0x13 && bp_idx[7] == 0x10);
    check(3, table_made == 1 && table_motion == &mots[5] && table_frame == 34.0f);

    // 4-7. création, paramètres de placement, texlist de Zele
    heap_fail = 1;
    long none = make(0.0f, 0, 0.0f) == 0;
    heap_fail = 0;
    Zoa *e = make(0.0f, 0, 0.0f);                     // Zoa, au sol, furtif
    ZoaMotionDef *md = (ZoaMotionDef *)e->motion_table;
    check(4, none && e && sizeof(Zoa) == 0x454 && e->size == 0x454 && same(e->name, "TObjEneMe3SinowZoaReal")
             && bp_ok == 1 && drop_rt == 0x45 && machine == 1 && e->phase == 0 && e->zoa_flags == Z_HIDDEN
             && untarget == 1 && e->texlist == &tl6 && e->variant == 0 && e->flinch_return_phase == 1
             && near_eq(md[7].speed, 0.1f) && near_eq(md[4].speed, 1.5f) && md[2].bml == 9 && md[11].bml == 3
             && e->motion_index == 2);
    check(5, e->spheres->r0 == 12.0f && e->spheres->flags == 0x10003 && e->stealth == 1 && e->ground == 1
             && near_eq(e->stealth_on, 0.4f) && near_eq(e->tech_chance, 0.6f) && near_eq(e->warp_chance, 0.8f)
             && near_eq(e->stealth_off, 0.5f) && e->wall_margin == 10.0f && e->fade.vt == fade_vt
             && e->fade.level == 0.0f && e->reveal == 0 && e->step == 0 && e->counter == 0 && e->fade_color == 0);
    Zoa *z = make(3.0f, 1, 30.0f);                    // Zele au plafond, visible
    TexList *zt = z->texlist;
    check(6, z->variant == 1 && drop_rt == 0x46 && bp_ok == 2 && z->stealth == 0 && z->ground == 0
             && zt != &tl6 && zt->count == 6 && zt->textures[0].texaddr == 0x103 && zt->textures[2].texaddr == 0x105
             && zt->textures[3].texaddr == 0x103 && tex6[0].texaddr == 0x100 && z->flinch_return_phase == 3
             && z->motion_index == 0 && same(((const char *(*)(void *))z->vt[2 + 13])(z), "Sinow Zele")
             && same(((const char *(*)(void *))e->vt[2 + 13])(e), "Sinow Zoa"));
    Zoa *c1 = make(1.0f, 0, 0.0f);
    Zoa *c2 = make(2.0f, 0, 0.0f);
    Zoa *c4 = make(4.5f, 0, 0.0f);
    check(7, c1->stealth == 1 && c1->ground == 0 && c2->stealth == 0 && c2->ground == 1 && c4->stealth == 0
             && c4->ground == 0 && c2->motion_index == 2);

    // 8-9. départ : hauteur de la fiche, pose au sol, phase 3 après 6 images ; Ultime ôte l'interdit de ruée
    frame(z);
    long start = near_eq(z->home_y, 30.0f) && near_eq(z->drop_height, 30.0f) && z->pos.y == 0.0f && z->phase == 0;
    long n3 = until_phase(z, 3, 10);
    check(8, start && n3 == 6 && (z->zoa_flags & (Z_HIDDEN | Z_FADING | Z_FIRM)) == 7 && warps == 1
             && near_eq(warp_y, 20.0f) && z->fade.level < -5.0f);
    c2->zoa_flags |= Z_NO_RUSH;
    TObjEnemy_set_phase(c2, 0);
    long keep = (c2->zoa_flags & Z_NO_RUSH) != 0;
    difficulty = 3;
    TObjEnemy_set_phase(c2, 0);
    difficulty = 0;
    check(9, keep && !(c2->zoa_flags & Z_NO_RUSH));

    // 10. apparition au plafond : fondu entrant (-6 -> 2, 0,2 par image) puis attente au plafond
    long n4 = until_phase(z, 4, 60);
    check(10, n4 >= 39 && n4 <= 42 && !(z->zoa_flags & (Z_FADING | Z_HIDDEN | Z_FIRM)) && z->motion_index == 0
              && z->flinch_return_phase == 5);

    // 11. attente au plafond : lueur qui monte, chute après 30 images avec une cible en vue
    g_retarget = 1;
    put(&player, 0.0f, 100.0f);
    frame(z);
    long glow = z->counter == 1 && z->fade_color == 0x00FF1C00;
    frames(z, 3);
    glow = glow && (z->fade_color >> 24) == 48 && grounded > 0 && near_eq(z->drop_height, 30.0f);
    long n5 = until_phase(z, 5, 40);
    check(11, glow && n5 == 28 && z->fade_color == 0xFFFF1C00 && (z->zoa_flags & Z_FIRM) && z->flinch_return_phase == 0xD
              && z->motion_index == 1);

    // 12. chute : vitesse -0,3 par image depuis 30, atterrissage (son, poussière), attente au sol
    se_clear();
    once_clear();
    long fall = 0;
    for (long i = 0; i < 40 && z->step < 2; i++)
        frame(z), fall++;
    long landed = z->step == 2 && se_seen(SE_LAND) && once_seen(0xF3) && z->home_y == 0.0f;
    done(z);
    long n13 = until_phase(z, 13, 3);
    check(12, fall >= 14 && fall <= 16 && landed && n13 == 1 && !(z->zoa_flags & Z_FIRM) && z->motion_index == 9
              && z->drop_height == 0.0f);

    // 13. apparition au sol furtive : particule, motion arrêtée tant que le fondu est sous -0,75, puis guet
    long n1 = until_phase(e, 1, 10);
    long app = n1 == 7 && counted_id == 0x79 && counted_n == 15 && (e->zoa_flags & 5) == 5;
    long a0 = anims, k = 0;
    while (anims == a0 && k < 40)
        frame(e), k++;
    long n2 = until_phase(e, 2, 30);
    check(13, app && k >= 26 && k <= 28 && n2 + k >= 39 && n2 + k <= 42 && e->motion_index == 9
              && !(e->zoa_flags & (Z_FADING | Z_FIRM)) && (e->spheres->flags & STEALTH_COLLI) && e->flinch_return_phase == 0xD);

    // 14. guet : se tourne vers une cible de dos ; seul, 3600 images puis attente
    g_retarget = 1;
    g_find = 0;
    put(&player, 0.0f, -100.0f);
    long t0 = turns;
    frame(e);
    long turned = turns == t0 + 1 && e->phase == 2;
    e->counter = 3601;
    frame(e);
    check(14, turned && e->phase == 13);

    // 15. guet : cible proche -> attente ; loin : minuterie de 60 images et 1 % -> ruée
    home(e, 2);
    e->stealth = 1;
    g_find = 1;
    put(&player, 0.0f, 30.0f);
    frame(e);                                         // relève la distance
    frame(e);
    long close = e->phase == 13;
    home(e, 2);
    e->stealth = 1;
    put(&player, 0.0f, 100.0f);
    e->target_distance = 100.0f;
    g_rand = 0.5f;
    frame(e);
    long timer = e->phase == 2 && e->alpha == 60;
    g_rand = 0.005f;
    frames(e, 59);
    long wait59 = e->phase == 2;
    frame(e);
    g_rand = 0.99f;
    check(15, close && timer && wait59 && e->phase == 7 && (e->zoa_flags & Z_NO_RUSH));

    // 16. approche : marche vers la cible ; éclaboussures dans l'eau aux images 12 et 28
    home(e, 6);
    put(&player, 0.0f, 300.0f);
    g_retarget = 1;
    frame(e);
    long walk = near_eq(e->pos.z, 0.85f) && e->flinch_return_phase == 6 && e->motion_index == 10;
    g_water = 1;
    once_clear();
    at(e, 12.0f);
    g_water = 0;
    check(16, walk && once_seen(0x49) && once_seen(0xA4) && e->phase == 6);

    // 17. approche : cible perdue -> attente ; écart de hauteur + tirage -> téléportation ; mais coup possible : épée
    g_retarget = 0;
    frame(e);
    frame(e);
    long lost = e->phase == 13;
    g_retarget = 1;
    home(e, 6);
    put(&player, 0.0f, 300.0f);
    player.pos.y = 30.0f;
    g_rand = 0.5f;                                    // téléportation : 0,8
    frame(e);
    frame(e);
    long warp = e->phase == 12;
    home(e, 6);
    put(&player, 0.0f, 20.0f);
    player.pos.y = 30.0f;
    e->target_distance = 20.0f;
    e->target_dir.z = 1.0f;
    long n0 = phase_n;
    frame(e);
    long both = e->phase == 8 && phase_log[n0 & 63] == 12 && phase_log[(n0 + 1) & 63] == 8;
    g_rand = 0.99f;
    player.pos.y = 0.0f;
    check(17, lost && warp && both);

    // 18. approche : ruée entre 50 et 150 si la voie est libre et qu'elle est permise
    home(e, 6);
    put(&player, 0.0f, 100.0f);
    frame(e);
    frame(e);
    long rush = e->phase == 7 && (e->zoa_flags & Z_NO_RUSH) && probe_on;
    home(e, 6);
    e->zoa_flags |= Z_NO_RUSH;
    frames(e, 2);
    long norush = e->phase == 6;
    g_block = 1;
    home(e, 6);
    frames(e, 2);
    g_block = 0;
    check(18, rush && norush && e->phase == 6);

    // 19-20. ruée : repère de motion, visée, bond (invincible) à l'image 14, atterrissage à 23, coup à 25
    home(e, 7);
    put(&player, 0.0f, 100.0f);
    e->motion_ctrl = 8;
    frame(e);
    e->motion_ctrl = 0;
    long s1 = e->step == 1;
    at(e, 10.0f);
    long s2 = e->step == 2;
    e->motion_frame = 14.0f;
    se_clear();
    frame(e);
    check(19, s1 && s2 && e->step == 4 && near_eq(e->speed, 80.0f / 12.857143f) && invincible && se_seen(SE_RUSH));
    float z0 = e->pos.z;
    e->motion_frame = 20.0f;
    frame(e);
    long slid = near_eq(e->pos.z - z0, 80.0f / 12.857143f);
    e->motion_frame = 23.0f;
    se_clear();
    frame(e);
    long land = e->step == 6 && !invincible && se_seen(SE_LAND);
    took_hit = took_damage = 0;
    at(e, 25.0f);
    long hit25 = took_hit == 1 && took_damage == 1 && last_se == SE_SWORD;
    done(e);
    check(20, slid && land && hit25 && e->phase == 6 && !probe_on);

    // 21. ruée abandonnée (voie bouchée, pas de sol, autre salle) ; sans sol sous lui, disparition
    long ab = 0;
    for (long i = 0; i < 3; i++) {
        home(e, 7);
        put(&player, 0.0f, i == 2 ? 600.0f : 100.0f);
        frame(e);
        e->step = 2;
        g_block = i == 0;
        g_nofloor = i == 1;
        e->motion_frame = 14.0f;
        frame(e);
        g_block = g_nofloor = 0;
        long s7 = e->step == 7;
        g_land = i != 1;
        frame(e);
        g_land = 1;
        ab += s7 && e->phase == (i == 1 ? 10 : 6) && !invincible;
    }
    check(21, ab == 3);

    // 22. ruée furtive : se montre pendant le bond (0 -> 0,2), redevient furtive après l'atterrissage
    home(e, 7);
    e->stealth = 1;
    put(&player, 0.0f, 100.0f);
    frame(e);
    e->step = 2;
    e->motion_frame = 14.0f;
    frame(e);
    long rev = e->step == 3 && (e->zoa_flags & Z_REVEALED) && e->reveal == 1 && !(e->spheres->flags & STEALTH_COLLI);
    frames(e, 4);
    long up = e->reveal == 2 && e->fade.level >= 0.2f && e->step == 4 && !(e->spheres->flags & STEALTH_COLLI);
    e->motion_frame = 23.0f;
    frame(e);
    long down = e->step == 5 && e->reveal == 3;
    frames(e, 5);
    check(22, rev && up && down && e->step == 6 && e->reveal == 0 && !(e->zoa_flags & Z_REVEALED) && e->stealth
              && (e->spheres->flags & STEALTH_COLLI));

    // 23. coup d'épée : avance (images 0 à 5), deux coups ; renversement au second si dégâts et 1/6
    home(e, 8);
    put(&player, 0.0f, 20.0f);
    e->motion_frame = 3.0f;
    frame(e);
    long step = near_eq(e->pos.z, 0.5f) && e->flinch_return_phase == 0xC && (e->zoa_flags & Z_NO_RUSH);
    took_hit = knock = 0;
    g_rand = 0.1f;
    at(e, 15.0f);
    long first = took_hit == 1 && knock == 0 && last_se == SE_SWORD;
    at(e, 23.0f);
    long second = took_hit == 2 && knock == 1;
    g_dmg = 0.0f;
    at(e, 23.0f);
    g_dmg = 10.0f;
    g_canhit = 0;
    at(e, 23.0f);
    g_canhit = 1;
    g_rand = 0.99f;
    check(23, step && first && second && knock == 1 && took_hit == 3);

    // 24. coup d'épée : attente de 4 images, puis approche (1er coup, tirage >= 0,5) ou saut arrière (2e coup)
    done(e);
    frames(e, 4);
    long hold = e->step == 2 && e->phase == 8;
    rands(0.6f, 0.6f, 0.6f, 0.6f);
    frames(e, 2);
    long one = e->phase == 6 && e->attack_count == 1 && (e->zoa_flags & Z_ATTACKED);
    rands_off();
    TObjEnemy_set_phase(e, 8);
    done(e);
    frames(e, 6);
    check(24, hold && one && e->phase == 9 && e->attack_count == 0);

    // 25. coup d'épée furtif : attend la montée (motion arrêtée), puis le fondu sortant avant de finir
    home(e, 8);
    e->stealth = 1;
    TObjEnemy_set_phase(e, 8);
    a0 = anims;
    frames(e, 3);
    long waited = anims == a0 && e->reveal == 1;
    frame(e);
    waited = waited && e->reveal == 2;
    frame(e);
    waited = waited && anims > a0;
    done(e);
    frames(e, 5);
    long fadeout = e->step == 3 && e->reveal == 3;
    frames(e, 4);
    rands(0.6f, 0.6f, 0.6f, 0.6f);
    frames(e, 2);
    rands_off();
    check(25, waited && fadeout && e->phase == 6 && e->stealth && (e->spheres->flags & STEALTH_COLLI));

    // 26. Zele : arme ôtée au joueur de cette console touché, pas à un autre
    home(z, 8);
    unequip_id = 0;
    once_clear();
    at(z, 15.0f);
    long stolen = unequip_id == 0x123 && once_seen(0x1D0);
    unequip_id = 0;
    z->target_entity = &player2;
    at(z, 23.0f);
    z->target_entity = &player;
    check(26, stolen && unequip_id == 0 && knock == 1);

    // 27. saut arrière : dos à la cible, bond invincible (15 à 24), puis furtivité (tirage 0,3 <= 0,4)
    home(e, 13);
    g_find = 1;
    put(&player, 0.0f, 50.0f);
    TObjEnemy_set_phase(e, 9);
    long hop = e->step == 0 && near_eq(e->target_dir.z, -1.0f) && near_eq(e->speed, 7.111111f) && probe_on;
    e->motion_frame = 15.0f;
    se_clear();
    frame(e);
    hop = hop && e->step == 1 && invincible && se_seen(SE_HOP);
    e->motion_frame = 20.0f;
    frame(e);
    hop = hop && near_eq(e->pos.z, -7.111111f);
    e->motion_frame = 24.0f;
    frame(e);
    hop = hop && e->step == 2 && !invincible && se_seen(SE_LAND);
    done(e);
    rands(0.3f, 0.9f, 0.9f, 0.9f);
    frame(e);
    rands_off();
    check(27, hop && e->phase == 17 && !probe_on);

    // 28. saut arrière : décisions (furtif : pas de tirage de furtivité), et voie bouchée : pas de bond
    long want[5] = { 16, 6, 12, 11, 16 };
    long dec = 0;
    for (long i = 0; i < 5; i++) {
        Zoa *w = i >= 3 ? z : e;
        home(w, 9);
        w->stealth = i == 0;
        w->step = 3;
        if (i == 0)
            rands(0.5f, 0.99f, 0.99f, 0.99f);         // furtif : technique 0,6 -> Barta
        else if (i == 1)
            rands(0.9f, 0.9f, 0.9f, 0.9f);            // rien -> approche
        else if (i == 2)
            rands(0.9f, 0.9f, 0.7f, 0.9f);            // téléportation 0,8
        else if (i == 3)
            rands(0.9f, 0.5f, 0.4f, 0.9f);            // Zele : technique 0,6, soutien 0,5
        else
            rands(0.9f, 0.5f, 0.7f, 0.9f);            // Zele : Barta
        frame(w);
        dec += w->phase == want[i];
    }
    rands_off();
    g_block = 1;
    home(e, 9);
    g_block = 0;
    check(28, dec == 5 && e->step == 3 && e->phase == 9);

    // 29. disparition (30 images) puis retour au départ, caché
    home(e, 10);
    long fad = (e->zoa_flags & Z_FADING) && e->fade.level == 2.0f && e->step == 1 && e->motion_index == 8;
    e->pos.z = 77.0f;
    long n0b = until_phase(e, 0, 40);
    check(29, fad && n0b >= 30 && n0b <= 32 && e->pos.z == 0.0f && (e->zoa_flags & Z_HIDDEN) && !(e->zoa_flags & Z_FADING));

    // 30. soutien (Zele) : Zalure et Jellen vers la cible à la fin de la motion, puis 60 images, puis approche
    home(z, 11);
    done(z);
    long sup = zarua_n == 1 && jelin_n == 1 && tech_level == 12 && z->step == 2 && z->flinch_return_phase == 0xB;
    long n6 = until_phase(z, 6, 80);
    check(30, sup && n6 >= 60 && n6 <= 62);

    // 31. soutien en Ultime : Shifta et Deband tout de suite, puis Shifta (image 5) et Deband (image 10)
    difficulty = 3;
    home(z, 11);
    done(z);
    long ult = sifta_n == 1 && deband_n == 1 && z->step == 3 && zarua_n == 1;
    frames(z, 5);
    ult = ult && sifta_n == 2 && deband_n == 1;
    frames(z, 5);
    difficulty = 0;
    check(31, ult && deband_n == 2 && z->step == 2);

    // 32. téléportation : fondu de 30 images, puis point près de la cible (le premier est bouché), furtif
    home(e, 12);
    put(&player, 0.0f, 100.0f);
    player.angle_y = 0;
    done(e);
    long tp = (e->zoa_flags & Z_FADING) && last_se == SE_CLOAK && e->step == 1 && e->flinch_return_phase == 0xC;
    frames(e, 28);
    long notyet = e->step == 1;
    wall_left = 1;                                    // a = 0 (derrière la cible) bouché, b = 1 libre
    rands(0.5f, 0.9f, 0.99f, 0.99f);
    long k2 = 0;
    while (e->step == 1 && k2 < 5)
        frame(e), k2++;
    long moved = e->step == 2 && near_eq(e->pos.x, -20.0f) && near_eq(e->pos.z, 100.0f)
                 && (e->angle_y & 0xFFFF) == 0x4000 && (e->zoa_flags & Z_HIDDEN) && wall_left == 0;
    frame(e);
    rands_off();
    check(32, tp && notyet && k2 <= 3 && moved && e->phase == 1 && e->stealth && (e->spheres->flags & STEALTH_COLLI));

    // 33. téléportation : technique choisie (Barta, soutien de Zele) ; sans cible, il attend caché
    long tw[2] = { 16, 11 };
    long tok = 0;
    for (long i = 0; i < 2; i++) {
        Zoa *w = i ? z : e;
        home(w, 12);
        w->step = 2;
        rands(0.1f, 0.1f, 0.9f, 0.9f);
        frame(w);
        tok += w->phase == tw[i] && w->stealth;
    }
    rands_off();
    home(e, 12);
    g_find = 0;
    done(e);
    frames(e, 35);
    g_find = 1;
    check(33, tok == 2 && e->step == 1 && e->phase == 12 && (e->zoa_flags & Z_HIDDEN));

    // 34. attente : cible -> approche ; 90 images sans cible -> disparition
    home(e, 13);
    g_retarget = 1;
    frame(e);
    long seen = e->phase == 6;
    g_retarget = 0;
    home(e, 13);
    long n10 = until_phase(e, 10, 100);
    g_retarget = 1;
    check(34, seen && n10 == 91);

    // 35. coup reçu : recul (son, motion, glissade), retour à la phase de retour ; furtif : furtivité perdue
    home(e, 6);
    e->velocity.x = 0.0f;
    e->velocity.z = -5.0f;
    ((Fn)e->vt[2 + 70])(e);
    long kb = e->phase == 14 && last_se == SE_FLINCH && e->motion_index == 4 && probe_on;
    frame(e);
    kb = kb && near_eq(e->pos.z, -5.0f) && near_eq(e->velocity.z, -4.0f);
    done(e);
    long ret = e->phase == 6 && !probe_on;
    home(e, 8);
    ((Fn)e->vt[2 + 70])(e);
    e->stealth = 1;
    ((Fn)e->vt[2 + 70])(e);
    long stay = e->phase == 14;
    g_rand = 0.3f;
    done(e);
    g_rand = 0.99f;
    check(35, kb && ret && stay && e->phase == 18 && e->stealth == 0);

    // 36. coup reçu ferme (chute) : pas de recul, état effacé, furtivité perdue au tirage
    home(e, 5);
    e->zoa_flags |= Z_FIRM;
    cleared = 0;
    ((Fn)e->vt[2 + 70])(e);
    long firm = e->phase == 5 && cleared == 1;
    e->stealth = 1;
    g_rand = 0.3f;
    ((Fn)e->vt[2 + 70])(e);
    g_rand = 0.99f;
    check(36, firm && cleared == 2 && e->phase == 18 && e->stealth == 0);

    // 37. toute attaque reçue (slot 22) : test du parent ; au guet, il se retourne ; furtif touché : se montre
    typedef long (*HitTest)(void *, void *, float);
    home(e, 2);
    long r1 = ((HitTest)e->vt[2 + 22])(e, &player, 1.0f);
    long turned2 = e->phase == 6;
    home(e, 6);
    e->stealth = 1;
    g_rand = 0.2f;
    long r2 = ((HitTest)e->vt[2 + 22])(e, &player, 1.0f);
    g_rand = 0.99f;
    check(37, r1 == 7 && r2 == 7 && parent_hits == 2 && turned2 && e->phase == 18);

    // 38. mort : une seule fois ; chutes (18, 28), particules, éclatement après 20 images, destruction
    home(e, 6);
    e->stealth = 1;
    ((Fn)e->vt[2 + 71])(e);
    ((Fn)e->vt[2 + 71])(e);
    long dead = e->phase == 15 && defeated == 1 && spheres_off == 1 && e->motion_index == 5 && e->stealth == 0;
    se_clear();
    at(e, 18.0f);
    at(e, 28.0f);
    dead = dead && se_seen(SE_LAND);
    done(e);
    dead = dead && f8_n == 20 && e->step == 1;
    frames(e, 19);
    long nb = breakup_n == 0;
    frame(e);
    long br = breakup_n == 1 && breakup_pieces == 20 && breakup_table != 0 && boom_n == 1 && last_se == SE_BREAK
              && (e->zoa_flags & Z_HIDDEN) && !(e->flags & 1);
    frame(e);
    check(38, dead && nb && br && (e->flags & 1));
    e->flags = 0;

    // 39. Barta : se tourne, lance au point du nœud 3 (Gi Barta ; Ra Barta en Ultime) ; hors du cône : rien ;
    //     furtif : se montre avant, fondu sortant après
    home(e, 16);
    put(&player, 0.0f, 100.0f);
    e->cast_point.x = 3.0f;
    frame(e);
    long turn16 = e->step == 2 && e->motion_index == 8 && (e->zoa_flags & Z_NO_RUSH);
    at(e, 10.0f);
    long gi = gi_n == 1 && tech_level == 1 && gi_pos.x == 3.0f && gi_angle == 0;
    done(e);
    long n6b = until_phase(e, 6, 50);
    long b1 = turn16 && gi && n6b == 41;
    difficulty = 3;
    home(z, 16);
    frame(z);
    at(z, 10.0f);
    difficulty = 0;
    b1 = b1 && ra_n == 1 && tech_level == 3;
    home(e, 16);
    frame(e);
    put(&player, 100.0f, 0.0f);                       // passée sur le côté : hors du cône (0xD00)
    at(e, 10.0f);
    long outc = gi_n == 1 && e->step == 5;
    frame(e);
    put(&player, 0.0f, 100.0f);
    b1 = b1 && outc && e->phase == 6;
    home(e, 16);
    e->stealth = 1;
    frame(e);
    long r16 = e->step == 1 && e->reveal == 1;
    frames(e, 4);
    r16 = r16 && e->step == 2;
    at(e, 10.0f);
    done(e);
    frames(e, 40);
    long f16 = e->step == 4 && e->reveal == 3;
    long n6c = until_phase(e, 6, 10);
    check(39, b1 && r16 && gi_n == 2 && f16 && n6c <= 6 && e->stealth && e->reveal == 0);

    // 40-43. passer furtif ; furtivité perdue ; un gel révèle (40) ; mise à jour commune (41) ; rendu (42) ; libération (43)
    home(e, 17);
    long ck = (e->zoa_flags & Z_FADING) && last_se == SE_CLOAK && e->fade.level == 2.0f && e->motion_index == 12;
    done(e);
    long n6d = until_phase(e, 6, 40);
    ck = ck && n6d >= 29 && n6d <= 31 && e->stealth && (e->spheres->flags & STEALTH_COLLI)
         && !(e->zoa_flags & Z_FADING);
    TObjEnemy_set_phase(e, 18);
    long un = e->stealth == 0 && !(e->spheres->flags & STEALTH_COLLI) && e->fade.level == 0.0f && e->motion_index == 11;
    done(e);
    long n6e = until_phase(e, 6, 40);
    un = un && n6e >= 29 && n6e <= 31;
    home(e, 6);
    e->stealth = 1;
    e->entity_flags = 0x20;
    frame(e);
    long st = e->stealth == 0 && !(e->spheres->flags & STEALTH_COLLI) && e->fade.level == 2.0f;
    home(e, 17);
    e->stealth = 1;
    e->entity_flags = 4;
    frame(e);
    e->entity_flags = 0;
    st = st && e->phase == 18;
    check(40, ck && un && st);
    home(e, 13);
    e->drop_height = 5.0f;
    locks = radar = 0;
    g_retarget = 0;
    frame(e);
    long com = near_eq(e->center.y, 17.0f) && near_eq(e->spheres->local.y, 17.0f) && locks == 1 && radar == 1;
    e->zoa_flags |= Z_NO_LOCK;
    e->stealth = 1;
    frame(e);
    com = com && locks == 1 && radar == 1 && !(e->zoa_flags & Z_NO_LOCK);
    immob = 1;
    long cnt = e->counter;
    frame(e);
    immob = 0;
    com = com && e->counter == cnt;
    check(41, com);
    ((Fn)e->vt[2 + 2])(e);                            // furtif sans fondu : pas dessiné
    long d0 = draws;
    e->stealth = 0;
    e->fade_color = 0x12345678;
    e->zoa_flags = 0;
    ((Fn)e->vt[2 + 2])(e);
    long drawn = draws == d0 + 1 && plist9[1] == 0x12345678 && plist38[1] == 0x22222222 && near_eq(tr_y, 5.0f)
                 && e->cast_point.y == 33.0f && node_cb == 0 && fade_begin == 0;
    e->zoa_flags = Z_FADING;
    view_ret = 2;
    online = 1;
    ((Fn)e->vt[2 + 2])(e);
    online = 0;
    view_ret = 1;
    drawn = drawn && easy_draws == 1 && fade_begin == 1 && fade_end == 1;
    e->zoa_flags = Z_HIDDEN;
    ((Fn)e->vt[2 + 2])(e);
    drawn = drawn && draws == d0 + 1 && e->cast_point.y == e->center.y;
    edit = 1;
    ((Fn)e->vt[2 + 2])(e);
    a0 = anims;
    frame(e);
    edit = 0;
    long f0 = finds;
    ((long (*)(void *, float))e->vt[2 + 109])(e, 200.0f);
    drawn = drawn && object_draws == 1 && anims == a0 && finds == f0 + 1;
    check(42, drawn);
    freed = spheres_freed = fades_freed = 0;
    ((Dtor)e->vt[2])(e, 1);
    ext213_zoa_release_assets();
    long rel = freed == 1 && spheres_freed == 1 && fades_freed == 1 && table_freed == 1 && sy_freed == 1
               && bml_released == 2 && make(0.0f, 0, 0.0f) == 0;
    check(43, rel);
    return nres;
}

}
