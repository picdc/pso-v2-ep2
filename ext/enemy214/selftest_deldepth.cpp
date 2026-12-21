// Phase 214 (docs/dc/332-deldepth.md) : essai de deldepth.cpp sous qemu-sh4, sans le jeu.
// tools/dc/enemy214.py --selftest compile ce fichier avec deldepth.cpp et bp214.cpp (mwshc), les lie et lance le
// tout sous qemu-sh4 (mode utilisateur). Les fonctions du jeu sont remplacées par des bouchons : ceux de ce fichier
// imitent le jeu ou enregistrent leurs arguments ; les autres ne font rien.
// Ce qui est essayé : chargement, fichier absent, création, les quatorze états, émersion et plongée, nage (contact,
// mur, sol refusé), transformations, Barta / Megid, mine (lancement, trajectoire, explosion au sol, à 200, à 335
// images, sans sol), recul et mort sous les deux formes, rendu, animateur, libération, repli sans table.
// Ce qui ne l'est pas : le vrai décor, les vraies collisions, le vrai dessin, le son.
// Pas dans le manifeste : ce n'est pas une source de l'extension.
// @cases 40
// @flags -O4
#include "include/enemy214.h"
#include "include/deldepth.h"

extern "C" {

// ---- globales du jeu ---------------------------------------------------------------------------
struct THeap { long f; };
static THeap heap0;
THeap *obj_heap = &heap0;
void *tl_04;
unsigned long difficulty = 0;
unsigned long frame_counter = 1;
DdObj *collision_hit_list[16];
static DdEnemyState states[0xB50];
DdEnemyState *map_enemy_states = states;
unsigned long _nj_control_3d_flag_ = 0x401, _nj_constant_attr_and_ = 0x11, _nj_constant_attr_or_ = 0x22;
unsigned long saved_nj_control_3d_flag, saved_nj_constant_attr_and, saved_nj_constant_attr_or;
void *TObjEnemy_vtable[2 + 89];
extern const unsigned long *const ext214_bp_table = 0;      // repli DC

void stub_generic(void) {}

// ---- état des bouchons -------------------------------------------------------------------------
static char pool[0x8000];
static unsigned long pool_used;
static long freed, heap_fail, sy_freed, enemy_dtors;
static const BmlDesc214 *bml_desc;
static long bml_fail, bml_released;
static long objs[3], lists[3];
static BmlEntry entries[3];
static MotionEntry motions[12];
static NjMotion njm[12];
static const unsigned long njm_frames[12] = { 20, 20, 10, 15, 10, 30, 20, 20, 20, 18, 20, 20 };   // mesuré (BML DC)
static long bp_idx[8], bp_n, bp_ok;
static DdStats stats0 = { 150, 0, 132, 270, 75, 80, 5, 10, 20.0f };
static char attack0[0x30], resist0[0x20];
static long last_se, se_count, appear, awards, sent, sent_flags, cleared, dead_spots, restored, set_motion;
static long barta, megid, ra_barta, tec_level, last_clamp;
static Vec3f ra_from, ra_to;
static void *ra_owner;
static float g_rand = 0.99f;
static long g_player = 1, g_enemy, g_touch, g_wall, g_bad_floor, g_no_floor, g_under_none, g_wall_calls;
static float g_floor_y = 0.0f;
static Vec3f player_pos;
static long hit22, hit24, hit27;
static float k22, k24, k27;
static void *hit_src;
static long advance, draws_simple, draws_motion, draws_object, shadows, sprites, tints, lockons, radars, view_ret = 1;
static long last_radar_color;
static Vec3f last_radar;
static float last_frame;
static void *last_child;
static DdHitOut wall_out = { { 0.0f, 0.0f, 0.0f }, { 1.0f, 0.0f, 0.0f }, 0, 0 };
static DdHit wall_hit = { 1, &wall_out };
static DdHitOut under_out = { { 0.0f, 0.0f, 0.0f }, { 0.0f, 1.0f, 0.0f }, 0, 0 };
static DdHit under_hit = { 1, &under_out };
static DdSphere spheres_store[8];
static long sphere_n, spheres_freed;
static DdObj player, player2;
static void *player_vt[2 + 40];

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
    for (long i = 0; i < 40; i++)
        r = 0.5f * (r + x / r);
    return r;
}
static float fabs_(float x) { return x < 0.0f ? -x : x; }

void *THeap_heap_alloc(THeap *h, unsigned long n) { return heap_fail ? 0 : bump(n); }
void THeap_heap_free(THeap *h, void *p) { freed++; }
void *syMalloc_wrap(unsigned long n) { return bump(n); }
void syFree_operator_delete(void *p) { sy_freed++; }
void *TObjControl_ctor(void *o, void *parent) { zero(o, 0, 0x24); return o; }
void TObjEnemy_ctor(void *o, void *parent) {
    zero(o, 0, 0x390);
    ((DdObj *)o)->vt = TObjEnemy_vtable;
    if (parent && parent != tl_04)
        last_child = o;
}
void TObjEnemy_dtor(void *e, short del) { enemy_dtors++; }
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c) {
    BinModel *bm = (BinModel *)m;
    bml_desc = (const BmlDesc214 *)desc;
    bm->entry = 0;
    bm->motion = 0;
    if (bml_fail)
        return;
    for (long i = 0; i < 3; i++) {
        entries[i].object = (NjObject *)&objs[i];
        entries[i].texlist = &lists[i];
    }
    for (long i = 0; i < 12; i++) {
        njm[i].nb_frame = njm_frames[i];
        motions[i].motion = &njm[i];
    }
    bm->entry = entries;
    bm->motion = motions;
}
void TBinModel_release(void *m, long a) { bml_released++; }
void *battle_param_get_stats(long k) { bp_idx[bp_n++ & 7] = k; return &stats0; }
void *battle_param_get_attack_data(long k) { bp_idx[bp_n++ & 7] = k; return attack0; }
void *battle_param_get_resist_data(long k) { bp_idx[bp_n++ & 7] = k; return resist0; }
long is_edit_mode(void);
void entity_register(void *e) {}
void TObjEnemy_set_battle_params(void *o, void *s, void *a, void *r) {
    Dd *e = (Dd *)o;
    bp_ok = s == &stats0 && a == attack0 && r == resist0;
    e->stats = &stats0;
    e->current_hp = 270;
}
void *entity_alloc_collision_spheres(void *o, DdSphere *s, long n) {
    DdObj *e = (DdObj *)o;
    e->spheres = &spheres_store[sphere_n++ & 7];
    *e->spheres = *s;
    e->sphere_count = n;
    return e->spheres;
}
void entity_free_collision_spheres(void *e) { spheres_freed++; }
long entity_find_floor(void *e, Vec3f *p, Vec3f *n) {
    if (g_no_floor)
        return 0;
    p->y = g_floor_y;
    if (n) {
        n->x = 0.0f;
        n->y = 1.0f;
        n->z = 0.0f;
    }
    return 1;
}
void collision_hit_list_clear(void) {
    for (long i = 0; i < 16; i++)
        collision_hit_list[i] = 0;
}
void entity_collide_with_players(void *o) {
    if (g_touch) {
        collision_hit_list[0] = &player2;         // joueur d'une autre console : ignoré
        collision_hit_list[1] = &player;
    }
}
long entity_id_is_player(unsigned short id) { return id < 0x1000; }
void LockOn_offer_object_as_target(void *e) { lockons++; }
void radar_add_marker(Vec3f *p, long c, long a, long b) {
    radars++;
    last_radar = *p;
    last_radar_color = c;
}
void TObjMotion_set_motion(void *e, short m) { set_motion++; }
void TObjMotion_advance_motion(void *e) { advance++; }
float entity_rand_float(void *e) { return g_rand; }
static void vec_to_player(void *o, Vec3f *d) {
    Dd *e = (Dd *)o;
    d->x = player_pos.x - e->pos.x;
    d->y = player_pos.y - e->pos.y;
    d->z = player_pos.z - e->pos.z;
}
static float last_view_r;
unsigned short entity_find_nearest_player_in_view(void *o, Vec3f *d, float r) {
    Vec3f v;
    last_view_r = r;
    vec_to_player(o, &v);
    if (!g_player || sq(v.x * v.x + v.y * v.y + v.z * v.z) >= r)
        return 0xFFFF;
    if (d)
        *d = v;
    return 0;
}
unsigned short enemy_find_nearest_in_range(void *o, Vec3f *d, float r) {
    if (!g_enemy || !(((Dd *)o)->entity_flags & 0x2000000))      // il doit s'exclure le temps de l'appel
        return 0xFFFF;
    d->x = 0.0f;
    d->y = 0.0f;
    d->z = 50.0f;
    return 0x1011;
}
void entity_distance_to_player_id(void *o, long id, Vec3f *d) { vec_to_player(o, d); }
DdHit *csnVector(Vec3f *a, Vec3f *b, unsigned long mask) {
    g_wall_calls++;
    if (mask != 0x400008E0)
        return &wall_hit;
    if (g_wall == 2)
        return &wall_hit;                         // mur partout
    if (g_wall == 1 && (g_wall_calls & 1))
        return &wall_hit;                         // mur devant, libre le long
    return 0;
}
DdHit *csnVectorUnder(Vec3f *p, void *cells, unsigned long mask) {
    if (g_under_none)
        return 0;
    under_out.mask = mask == 0x16EF && g_bad_floor ? 0x20 : (mask == 0x4000 ? g_bad_floor * 0x4000 : 0);
    under_out.pos = *p;
    under_out.normal.x = 0.0f;
    under_out.normal.y = mask == 0x4000 ? 0.5f : 1.0f;
    return &under_hit;
}
void *csnLookAt(Vec3f *a, Vec3f *b) { return g_wall == 2 ? (void *)&wall_hit : 0; }      // mur partout
float vec3_normalize_xz(Vec3f *v) {
    float d = sq(v->x * v->x + v->z * v->z);
    if (d > 0.0f) {
        v->x /= d;
        v->z /= d;
    }
    v->y = 0.0f;
    return d;
}
// trigonométrie : sinus par série, arc tangente approchée (0,005 rad)
static float rad(long a) {
    a &= 0xFFFF;
    float r = (float)a * 6.2831853f / 65536.0f;
    if (r > 3.1415927f)
        r -= 6.2831853f;
    return r;
}
static float sin_r(float x) {
    float x2 = x * x, t = x, s = x;
    for (long i = 1; i < 8; i++) {
        t *= -x2 / (float)((2 * i) * (2 * i + 1));
        s += t;
    }
    return s;
}
float njSin(long a) { return sin_r(rad(a)); }
float njCos(long a) { return sin_r(rad(a + 0x4000)); }
float atan2f(float y, float x) {
    float ax = fabs_(x), ay = fabs_(y);
    if (ax == 0.0f && ay == 0.0f)
        return 0.0f;
    float z = ax > ay ? ay / ax : ax / ay;
    float r = 0.7853982f * z + 0.273f * z * (1.0f - z);
    if (ay > ax)
        r = 1.5707964f - r;
    if (x < 0.0f)
        r = 3.1415927f - r;
    return y < 0.0f ? -r : r;
}
float fabsf(float x) { return fabs_(x); }
long angle_diff_abs(long a, long b) {
    long d = (short)(a - b);
    return d < 0 ? -d : d;
}
long angle_approach(long a, long t, long s) {
    long d = (short)(t - a);
    return a + (d > s ? s : d < -s ? -s : d);
}
float njScalor(Vec3f *v) { return sq(v->x * v->x + v->y * v->y + v->z * v->z); }
void njUnitVector(Vec3f *v) {
    float d = njScalor(v);
    if (d > 0.0f) {
        v->x /= d;
        v->y /= d;
        v->z /= d;
    }
}
void njAddVector(Vec3f *a, Vec3f *b) {
    a->x += b->x;
    a->y += b->y;
    a->z += b->z;
}
long snd_play_se_at_pos(long id, Vec3f *p, long a, long b) { last_se = id; se_count++; return 0; }
void enemy_play_appear_effect(Vec3f *p) { appear++; }
void enemy_award_exp_and_request_drop(void *e) { awards++; }
void enemy_send_state_6x0A(void *e, DdEnemyState *s) { sent++; sent_flags = s->flags; }
long entity_send_set_entry_cleared(void *e) { cleared++; return 1; }
void TDeadSpot_Dark_create(Vec3f *p, long a) { dead_spots++; }
long clamp_technique_level(long l) { last_clamp = l; return l; }
void TTecBarta_create(void *s, Vec3f *p, long a, long l) { barta++; tec_level = l; }
void TTecMegid_create(void *s, Vec3f *p, long a, long l) { megid++; tec_level = l; }
void TTecRaBarta_create_cast(void *s, Vec3f *f, Vec3f *t, long l) {
    ra_barta++;
    ra_owner = s;
    ra_from = *f;
    ra_to = *t;
    tec_level = l;
}
void tint_draw_begin(float a, float r, float g, float b) {
    tints++;
    saved_nj_constant_attr_and = _nj_constant_attr_and_;
    saved_nj_constant_attr_or = _nj_constant_attr_or_;
    saved_nj_control_3d_flag = _nj_control_3d_flag_;
    _nj_control_3d_flag_ |= 0x20;
    _nj_constant_attr_and_ = 0xFF00;
}
void njCnkSimpleDrawMotion(NjObject *o, NjMotion *m, float f) { draws_motion++; last_frame = f; }
void njCnkSimpleDrawObject(NjObject *o) { draws_object++; }
void entity_draw_simple_motion(void *e) { draws_simple++; }
void entity_draw_ground_shadow(void *e, Vec3f *s) { shadows += s->x == 2.0f && s->y == 2.0f && s->z == 2.0f; }
void draw_shadow_sprite(void) { sprites++; }
static long edit;
long is_edit_mode(void) { return edit; }

// slots de TObjEnemy imités
static void enemy_init(void *o, void *rec) {
    Dd *e = (Dd *)o;
    float *r = (float *)rec;
    e->pos.x = e->spawn_pos.x = r[0];
    e->pos.y = e->spawn_pos.y = r[1];
    e->pos.z = e->spawn_pos.z = r[2];
    e->entry_param1 = r[3];
    e->set_index = 7;
    e->entity_id = 0x1010;
}
static long in_view(void *e, float a, float b) { return a == 500.0f && b == 20.0f ? view_ret : 0; }
static void restore_state(void *e, DdEnemyState *s) { restored += s->flags == 0x800; }
static long p22(void *t, void *s, float k) { hit22++; k22 = k; hit_src = s; return 0; }
static float p24(void *t, void *s, float k) { hit24++; k24 = k; return 0.0f; }
static void p27(void *t, void *s, float k) { hit27++; k27 = k; }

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
static void frame(void *o) {
    frame_counter++;
    ((Fn)((DdObj *)o)->vt[2 + 1])(o);
}
static void frames(void *o, long n) { for (long i = 0; i < n; i++) frame(o); }
static void render(void *o) { ((Fn)((DdObj *)o)->vt[2 + 2])(o); }
static void slot(void *o, long n) { ((Fn)((DdObj *)o)->vt[2 + n])(o); }
static int near_eq(float a, float b) { float d = a - b; return d < 0.01f && d > -0.01f; }
struct Rec { float x, y, z, p1; };
static Dd *make(float p1) {
    Rec r = { 0.0f, 0.0f, 0.0f, 0.0f };
    r.p1 = p1;
    return (Dd *)ext214_deldepth_create(&r);
}
static void put(float x, float z) {
    player_pos.x = x;
    player_pos.y = 0.0f;
    player_pos.z = z;
}
static void home(Dd *e, long anim) {                // Deldepth au départ, face à +z, forme voulue
    e->pos = e->spawn_pos;
    e->angle_y = 0;
    e->entity_flags = 0;
    e->anim->anim = anim;
}
static void go(Dd *e, long s) {                     // entrée dans un état par le jeu : un coup reçu, etc.
    ext214_deldepth_enter(e, s);
}
static void generic(void **v, long n) { for (long i = 0; i < n; i++) v[i] = (void *)stub_generic; }
static long until(Dd *e, long state, long max) {     // images jusqu'à l'état voulu (max + 1 : jamais)
    for (long i = 1; i <= max; i++) {
        frame(e);
        if (e->state == state)
            return i;
    }
    return max + 1;
}
static void done(Dd *e) {                           // une image où la motion du corps est finie
    e->motion_ctrl |= 0x10;
    frame(e);
    e->motion_ctrl &= ~0x10;
}
static DdMine *mine_of(Dd *e) {                     // tir : rend la mine
    last_child = 0;
    go(e, 10);
    frames(e, 8);
    return (DdMine *)last_child;
}
static long mine_life(DdMine *b) {                  // images jusqu'à l'explosion
    long n = 0;
    while (!(b->flags & 1) && n < 1000) {
        ((Fn)b->vt[2 + 1])(b);
        n++;
    }
    return n;
}

long selftest_main(unsigned long *out) {
    res = out;
    generic(TObjEnemy_vtable, 2 + 89);
    TObjEnemy_vtable[2 + 11] = (void *)in_view;
    TObjEnemy_vtable[2 + 86] = (void *)restore_state;
    TObjEnemy_vtable[2 + 88] = (void *)enemy_init;
    generic(player_vt, 2 + 40);
    player_vt[2 + 22] = (void *)p22;
    player_vt[2 + 24] = (void *)p24;
    player_vt[2 + 27] = (void *)p27;
    player.vt = player2.vt = player_vt;
    player.entity_id = 0;
    player2.entity_id = 1;
    player.player_type = 1;
    player2.player_type = 2;

    // 1-2. fichier absent ; chargement et repli de combat (Pofuilly Slime DC, constantes du Slime)
    bml_fail = 1;
    ext214_deldepth_load_assets();
    check(1, bml_released == 1 && make(0.0f) == 0 && pool_used < 0x800);
    ext214_deldepth_release_assets();
    bml_fail = 0;
    difficulty = 2;
    ext214_deldepth_load_assets();
    long load = bml_desc && same(bml_desc->file, "zone214_deld.bml") && bml_desc->model_count == 3
                && bml_desc->motion_count == 12 && same(bml_desc->models[2], "swim_kirai.nj")
                && same(bml_desc->motions[11], "wait_swim_body.njm") && bp_n == 3 && bp_idx[0] == 0x30
                && bp_idx[2] == 0x30;
    difficulty = 0;
    check(2, load);

    // 3-4. création
    heap_fail = 1;
    long none = make(0.0f) == 0;
    heap_fail = 0;
    states[7].flags = 0x800;
    states[7].f_06 = 3;
    Dd *e = make(0.0f);
    check(3, none && e && sizeof(Dd) == 0x3F8 && sizeof(DdMine) == 0x3B4 && sizeof(DdAnim) == 0x2C
             && e->size == 0x3F8 && bp_ok && (e->attribute_flags & 8) && e->drop_rt_index == 0x47
             && states[7].flags == 0 && states[7].f_06 == 0 && e->state == 0 && e->anim->anim == 6
             && (e->entity_flags & 0x4040000) == 0x4040000 && e->alpha == 0.0f && e->y_offset == -2.5f
             && e->timer == 29 && e->target_id == 0xFFFF && same(((const char *(*)(void *))e->vt[2 + 13])(e), "Deldepth"));
    Dd *f = make(-1.0f);
    Dd *g = make(0.4f);
    check(4, e->sphere->r0 == 10.0f && e->sphere->local.y == 15.0f && e->sphere->flags == 0x14010A53
             && !e->targetable && near_eq(e->mine_speed, 0.6f) && f->mine_speed == 0.0f && near_eq(g->mine_speed, 1.0f)
             && e->motion_table[0].bml == 11 && e->motion_table[1].kind == 2 && e->motion_table[5].bml == 10);

    // 5. caché, sans joueur : cinq recherches ratées, retour au point de la fiche
    g_player = 0;
    e->pos.x = 30.0f;
    g_rand = 0.0f;
    e->timer = 1;
    frames(e, 1 + 15 * 4);
    check(5, e->state == 0 && e->failed_search == 5 && e->pos.x == 0.0f && appear == 0);

    // 6. émersion : effet d'apparition, 31 images, puis nage (aucun son du Slime DC à cette place)
    g_player = 1;
    put(0.0f, 100.0f);
    long se0 = se_count;
    long n = until(e, 1, 20);
    long rise = n == 15 && appear == 1 && (e->entity_flags & 0x4040000) == 0 && e->sphere->flags == 0x14010A52;
    frame(e);
    rise = rise && e->body_scale.x == 2.5f && e->alpha == 0.0f && e->y_offset == -2.5f && near_eq(e->progress, 0.0333f);
    n = until(e, 3, 40);
    check(6, rise && (n == 29 || n == 30) && se_count == se0 && e->alpha == 1.0f && e->anim->anim == 7
             && (e->sphere->flags & 0xA00) == 0xA00 && e->targetable);

    // 7. émersion sans joueur : plongée de 90 images, puis caché
    go(e, 1);
    g_player = 0;
    n = until(e, 2, 40);
    long dive = n == 30 && e->anim->anim == 6;
    n = until(e, 0, 100);
    g_player = 1;
    check(7, dive && (n == 90 || n == 91) && e->alpha == 0.0f);

    // 8. nage : direction, distance 70..100, vitesse du repli (0,25 ; plafond 2,5)
    g_rand = 0.0f;                                   // tirage nul : direction droite vers le joueur
    home(e, 6);
    go(e, 3);
    long sw = e->state == 3 && near_eq(e->swim_dir.z, 1.0f) && e->progress == 70.0f && e->swim_speed == 0.0f;
    frame(e);
    float s1 = 0.25f * (njSin(0xC00) + 0.5f) * 0.5f;
    sw = sw && near_eq(e->swim_speed, s1) && near_eq(e->pos.z, s1) && near_eq(e->progress, 70.0f - s1) && e->angle_y == 0;
    float top = 0.0f;
    for (long i = 0; i < 40 && e->state == 3; i++) {
        frame(e);
        if (e->swim_speed > top)
            top = e->swim_speed;
    }
    check(8, sw && top == 2.5f);

    // 9. contact une image sur cinq : joueur de cette console seulement, slots 22, 24, 27 (1 ; 1 ; 5)
    home(e, 6);
    go(e, 3);
    g_touch = 1;
    frame_counter = 9;
    frame(e);
    long c1 = hit22 == 1 && hit24 == 1 && hit27 == 1 && k22 == 1.0f && k24 == 1.0f && k27 == 5.0f && hit_src == e;
    frames(e, 4);
    long c2 = hit22 == 1;
    frame(e);
    g_touch = 0;
    check(9, c1 && c2 && hit22 == 2);

    // 10-12. règle du Slime DC (phase 215) : voie libre acceptée ; mur partout : 14 refus ; pas de sol : refus
    home(e, 7);
    go(e, 3);
    e->swim_speed = 2.0f;
    e->progress = 50.0f;
    g_wall = 1;
    g_wall_calls = 0;
    frame(e);
    check(10, e->pos.z > 1.0f && e->angle_y == 0 && near_eq(e->swim_dir.z, 1.0f));
    g_wall = 2;
    Vec3f before = e->pos;
    frame(e);
    long rot = e->angle_y != 0 && e->pos.x == before.x && e->pos.z == before.z && near_eq(e->swim_dir.y, 0.0f)
               && near_eq(e->swim_dir.x * e->swim_dir.x + e->swim_dir.z * e->swim_dir.z, 1.0f);
    g_wall = 0;
    check(11, rot);
    home(e, 7);
    go(e, 3);
    e->swim_speed = 2.0f;
    g_no_floor = 1;
    before = e->pos;
    frame(e);
    g_no_floor = 0;
    check(12, e->pos.z == before.z && e->angle_y != 0);

    // 13. fin de nage : joueur entre 15 et 50 -> corps ; collé -> nouvelle nage
    home(e, 7);
    go(e, 3);
    e->progress = 0.0f;
    e->swim_speed = 0.0f;
    put(0.0f, 30.0f);
    frame(e);
    long to4 = e->state == 4;
    home(e, 7);
    go(e, 3);
    e->progress = 0.0f;
    e->swim_speed = 0.0f;
    put(0.0f, 10.0f);
    frame(e);
    check(13, to4 && e->state == 3 && e->anim->anim == 7);

    // 14. disque -> corps : invincible, son, 33 images (20 / 0,6), puis rotation ; confus -> toupie
    put(0.0f, 100.0f);
    home(e, 7);
    go(e, 4);
    long t4 = e->anim->anim == 10 && (e->entity_flags & 0x4000000) && last_se == 0x3001D && !e->targetable
              && (e->sphere->flags & 0x14000050) == 0x14000050;
    n = until(e, 6, 40);
    t4 = t4 && n == 33 && !(e->entity_flags & 0x4000000) && e->anim->anim == 0 && e->targetable;
    home(e, 7);
    go(e, 4);
    e->entity_flags |= 0x10;
    n = until(e, 7, 40);
    check(14, t4 && n == 33);

    // 15. corps -> disque : invincible à la fin, nage
    home(e, 0);
    go(e, 5);
    n = until(e, 3, 40);
    check(15, n == 33 && (e->entity_flags & 0x4000000) && e->anim->anim == 7);

    // 16-17. rotation : repli 0x400 ; joueur devant -> cible, visée ; personne -> corps -> disque
    g_rand = 0.0f;
    home(e, 0);
    put(0.0f, 100.0f);
    go(e, 6);
    long r6 = e->turn_speed == 0x400 && e->phase == 0x40000 && e->timer == 0x7FFFFFFF;
    frame(e);
    r6 = r6 && e->target_id == 0;
    n = until(e, 8, 100);
    check(16, r6 && n == 40);
    g_player = 0;
    home(e, 0);
    go(e, 6);
    n = until(e, 5, 400);
    g_player = 1;
    check(17, n == 211 && e->target_id == 0xFFFF);

    // 18. visée : tirage < 0,45 -> Barta / Megid, sinon mine (le test « > 50 » ne joue jamais)
    home(e, 0);
    put(0.0f, 200.0f);
    e->target_id = 0;
    g_rand = 0.3f;
    go(e, 8);
    n = until(e, 9, 100);
    long aim = n == 1 && near_eq(e->pos.z, 0.2f);   // de face : visée finie tout de suite
    home(e, 0);
    e->target_id = 0;
    g_rand = 0.6f;
    go(e, 8);
    n = until(e, 10, 100);
    check(18, aim && n == 1 && e->state == 10);

    // 19-20. Barta à l'image 12 au niveau du mouvement ; Ultime : Megid ; fin -> 5, confus -> 7
    home(e, 0);
    g_rand = 0.0f;
    go(e, 9);
    frames(e, 11);
    long b0 = barta;
    frame(e);
    long bt = b0 == 0 && barta == 1 && tec_level == 9 && last_clamp == 9;   // difficulté 2 au chargement
    n = until(e, 5, 40);
    check(19, bt && n == 18 && megid == 0);
    difficulty = 3;
    home(e, 0);
    go(e, 9);
    e->entity_flags |= 0x10;
    n = until(e, 7, 40);
    difficulty = 0;
    check(20, n == 30 && megid == 1 && barta == 1);

    // 21. mine : image 8, son, point et vitesse du Slime DC (p1 + 0,6), puis 5 à l'image 30
    home(e, 0);
    e->angle_y = 0x4000;                             // face à +x
    DdMine *b = mine_of(e);
    long m1 = b && b->owner == e && last_se == 0x30018 && near_eq(b->pos.x, 15.0f) && near_eq(b->pos.y, 20.0f)
              && near_eq(b->pos.z, 0.0f) && near_eq(b->vel.x, 0.6f) && near_eq(b->vel.z, 0.0f) && b->vel.y == 0.0f
              && b->level == 9 && b->size == 0x3B4 && same(b->name, "TObjEneDelDepthBomb");
    n = until(e, 5, 40);
    check(21, m1 && n == 22);

    // 22. trajectoire : chute de 0,05 par image, avance de la vitesse
    ((Fn)b->vt[2 + 1])(b);
    ((Fn)b->vt[2 + 1])(b);
    check(22, near_eq(b->vel.y, -0.1f) && near_eq(b->pos.y, 19.85f) && near_eq(b->pos.x, 16.2f)
              && near_eq(b->travel, 1.2f) && b->age == 2 && !(b->flags & 1));

    // 23. explosion au sol : Ra Barta du propriétaire, du point de la mine à 5 au-dessus
    n = mine_life(b);
    check(23, n == 26 && (b->flags & 1) && ra_barta == 1 && ra_owner == e && near_eq(ra_to.y - ra_from.y, 5.0f)
              && ra_from.y <= 0.0f && tec_level == 9);

    // 24. explosion après 200 de parcours (p1 = 9,4 : 10 par image)
    Dd *fast = make(9.4f);
    home(fast, 0);
    g_floor_y = -100000.0f;
    b = mine_of(fast);
    n = mine_life(b);
    check(24, n == 20 && ra_barta == 2 && near_eq(b->travel, 200.0f));

    // 25. explosion à 335 images (vitesse nulle, sol très bas)
    Dd *slow = make(-1.0f);
    home(slow, 0);
    g_floor_y = -1.0e7f;
    b = mine_of(slow);
    n = mine_life(b);
    g_floor_y = 0.0f;
    check(25, n == 336 && b->age == 336 && ra_barta == 3);

    // 26. sans sol : explosion immédiate
    b = mine_of(slow);
    g_no_floor = 1;
    n = mine_life(b);
    g_no_floor = 0;
    check(26, n == 1 && ra_barta == 4);

    // 27. rendu de la mine : modèle et ombre ; modèle libéré : la mine s'en va
    b = mine_of(slow);
    long o0 = draws_object, s0 = sprites;
    ((Fn)b->vt[2 + 2])(b);
    check(27, draws_object == o0 + 1 && sprites == s0 + 1 && !(b->flags & 1));

    // 28. attaque ratée : bit 0x100 ôté, corps à l'échelle 1, puis rotation ; confus -> toupie
    home(e, 7);
    e->state = 3;
    e->entity_flags |= 0x100 | 0x4040000;
    slot(e, 69);
    long miss = e->state == 11 && !(e->entity_flags & 0x4040100) && e->anim->anim == 3 && e->body_scale.y == 1.0f;
    done(e);
    long m6 = e->state == 6;
    go(e, 11);
    e->entity_flags |= 0x10;
    done(e);
    check(28, miss && m6 && e->state == 7);

    // 29. recul du corps : son, motion 4, sans collision, puis corps -> disque
    home(e, 0);
    e->state = 6;
    e->entity_flags |= 0x200;
    slot(e, 70);
    long hb = e->state == 12 && e->anim->anim == 4 && last_se == 0x3001A && !e->targetable && !(e->entity_flags & 0x200);
    slot(e, 70);                                     // déjà en recul : rien
    frame(e);
    hb = hb && e->state == 12;
    done(e);
    check(29, hb && e->state == 5);

    // 30. recul du disque : 16 images, puis fin de nage
    home(e, 7);
    e->state = 3;
    put(0.0f, 30.0f);
    slot(e, 70);
    long hd = e->state == 12 && e->anim->anim == 8 && e->timer == 16;
    n = until(e, 4, 40);
    check(30, hd && n == 16);

    // 31. toupie : ennemi devant -> Barta ; sinon fin du compte
    home(e, 0);
    g_rand = 0.0f;
    go(e, 7);
    e->angle_y = -0x888;                             // après la rotation de l'image : face à l'ennemi
    g_enemy = 1;
    frame(e);
    g_enemy = 0;
    long sp = e->state == 9 && e->angle_y == 0 && !(e->entity_flags & 0x2000000);
    home(e, 0);
    go(e, 7);
    n = until(e, 9, 100);
    check(31, sp && n == 31);

    // 32-33. mort du corps puis du disque : points, 34 / 32 images, son, fondu de 5, messages, destruction
    home(e, 0);
    e->state = 6;
    e->alpha = 1.0f;
    slot(e, 71);
    slot(e, 71);
    long d1 = e->state == 13 && awards == 1 && e->anim->anim == 5 && e->timer == 34;
    long se1 = se_count;
    frames(e, 33);
    d1 = d1 && se_count == se1 && e->step == 0;
    frame(e);
    d1 = d1 && e->step == 1 && last_se == 0x3001B;
    frames(e, 5);
    d1 = d1 && e->step == 2 && near_eq(e->alpha, 0.0f) && !(e->flags & 1) && sent == 0;
    long radar0 = radars;
    frame(e);
    check(32, d1 && sent == 1 && sent_flags == 0x800 && states[7].flags == 0x800 && restored == 1 && cleared == 1
              && dead_spots == 1 && (e->flags & 1) && radars == radar0);
    home(g, 7);
    g->state = 3;
    slot(g, 71);
    check(33, g->anim->anim == 9 && g->timer == 32 && awards == 2);

    // 34. animateur : disque en boucle, double bloqué à la dernière image, fin
    DdAnim *a = f->anim;
    a->anim = -1;
    f->state = 11;                                  // attaque ratée, motion jamais finie : rien ne change l'animation
    long fin = 0;
    {
        ext214_deldepth_anim(a, 6);
        for (long i = 0; i < 34; i++)
            frame(f);
        long loop = near_eq(a->frame, 0.2f) && a->duration == 10.0f;
        ext214_deldepth_anim(a, 10);
        for (long i = 0; i < 50; i++)
            frame(f);
        fin = loop && a->frame == 19.0f && a->motion2 == &njm[8] && a->motion1 == &njm[1];
    }
    check(34, fin);

    // 35-37. rendu : corps ; disque ; double ; teinte restaurée ; ombre sauf sol 0x4000 ; hors vue, invisible
    home(g, 0);
    g->state = 6;
    g->alpha = 1.0f;
    long ds = draws_simple, dm = draws_motion, t0 = tints, sh = shadows;
    render(g);
    long r1 = draws_simple == ds + 1 && draws_motion == dm && tints == t0 && shadows == sh + 1;
    g->anim->anim = 7;
    g->alpha = 0.5f;
    render(g);
    r1 = r1 && draws_motion == dm + 1 && tints == t0 + 1 && _nj_control_3d_flag_ == 0x401 && _nj_constant_attr_and_ == 0x11;
    check(35, r1);
    g->anim->anim = 11;
    g->floor_attr = 0x4000;
    render(g);
    check(36, draws_motion == dm + 3 && shadows == sh + 2);
    g->alpha = 0.0f;
    render(g);
    g->alpha = 1.0f;
    view_ret = 0;
    render(g);
    view_ret = 1;
    edit = 1;
    render(g);
    edit = 0;
    check(37, draws_motion == dm + 3 && draws_simple == ds + 1 && shadows == sh + 2);

    // 38. image commune : centre (hauteur / 2), radar, verrouillage si ciblable, bit 1 de la sphère, sol
    home(g, 0);
    g->state = 6;
    g->targetable = 1;
    g->floor_attr = 0;
    long lk = lockons, rd = radars;
    frame_counter = 4;
    frame(g);
    long cm = near_eq(g->center.y, 10.0f) && lockons == lk + 1 && radars == rd + 1 && (g->sphere->flags & 1)
              && last_radar_color == (long)0xFFFFA24C && g->floor_normal.y == 0.5f && g->floor_point.y == 15.0f;
    g_bad_floor = 1;
    frame(g);                                        // pas une image sur cinq : sol inchangé
    cm = cm && g->floor_attr == 0;
    frames(g, 4);
    g_bad_floor = 0;
    cm = cm && g->floor_attr == 0x4000 && lockons == lk + 6;
    go(g, 12);
    frame(g);
    check(38, cm && lockons == lk + 6 && !(g->sphere->flags & 1));

    // 39. mode édition : seule la vitesse de la mine suit param1
    edit = 1;
    g->entry_param1 = 1.4f;
    long st = g->state, rr = radars;
    frame(g);
    edit = 0;
    check(39, near_eq(g->mine_speed, 2.0f) && g->state == st && radars == rr);

    // 40. libération
    freed = sy_freed = spheres_freed = enemy_dtors = 0;
    ((Dtor)g->vt[2])(g, 1);
    b = mine_of(slow);
    ((Dtor)b->vt[2])(b, 1);
    ext214_deldepth_release_assets();
    long rel = bml_released == 2 && make(0.0f) == 0;
    ((Fn)b->vt[2 + 2])(b);                            // mine encore là, modèle libéré : elle s'en va
    check(40, rel && freed == 2 && sy_freed == 1 && spheres_freed == 1 && enemy_dtors == 2 && g->anim == 0
              && (b->flags & 1));
    return nres;
}

}
