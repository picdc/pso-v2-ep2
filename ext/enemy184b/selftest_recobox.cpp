// Phase 184, lot B (scratch/p184/b/doc.md) : essai de recobox.cpp sous qemu-sh4, sans le jeu.
// tools/dc/enemy184b.py --selftest compile ce fichier avec recobox.cpp et bp184b.cpp (mwshc), les lie à 0x10001000
// et lance le tout sous qemu-sh4 (mode utilisateur). Les fonctions du jeu sont remplacées par des bouchons : ceux de
// ce fichier imitent le jeu ou enregistrent leurs arguments ; les autres ne font rien.
// Ce qui est essayé : chargement, fichier absent, lecture de la fiche (nombre d'enfants, param1, 2, 4, 6), boîte
// inerte, chaque phase de la boîte et du Recon, identifiants des enfants et tri de la liste, rentrée, recul, mort
// du Recon et de la boîte, bombe, rendu, libération.
// Ce qui ne l'est pas : le vrai décor, les vraies collisions, le vrai dessin, le son.
// Pas dans le manifeste : ce n'est pas une source de l'extension.
// @cases 45
// @flags -O4
#include "include/enemy184b.h"
#include "include/recobox.h"

extern "C" {

// ---- globales du jeu ---------------------------------------------------------------------------
struct THeap { long f; };
static THeap heap0;
THeap *obj_heap = &heap0;
void *tl_04, *tl_05;
unsigned long difficulty = 0;
long num_players = 1;
RecObj *entity_list[64];
static long entity_count;
static unsigned long dc_ptcl[0x100 * EXT184B_PTCL_WORDS];
unsigned long *particle_entries = dc_ptcl;
unsigned long _nj_control_3d_flag_ = 0x401;
unsigned long saved_nj_control_3d_flag;
void *TObjEneDD_ST_vtable[2 + 110];
void *TObject_vtable[2 + 5];
extern const unsigned long *const ext184b_bp_table = 0;      // replis DC
extern const unsigned long *const ext184b_ptcl_table = 0;

void stub_generic(void) {}

// ---- état des bouchons -------------------------------------------------------------------------
static char pool[0x40000];
static unsigned long pool_used;
static long alloc_fail, freed, bml_fail, bml_released, nodes_freed;
static const BmlDesc184b *bml_desc;
static long objs[6];
static NjTexName tex[2];
static NjTexList texlist0 = { tex, 2 };
static BmlEntry entries[6];
static MotionEntry motions[10];
static long bp_idx[16], bp_n;
static RecMove move0;
static char stats0[0x40], resist0[0x40];
static RecAttack attack0;
static void *fade_vt[2 + 9], *nodes_vt[2 + 2];
static long fade_in, fade_out, fade_shown, fade_started, fade_draws, fade_visible = 1, near_cam;
static long last_se, hum_se, hum_n;
static long ptcl_made, ptcl_suppressed, ptcl_last_mode, once_n, counted_n, breaks, chips, chip_count[4];
static const void *ptcl_last_entry;
static Vec3f ptcl_at;
static float frame_at = -1.0f, g_rand = 0.5f, g_sym = 0.0f, g_floor = 0.0f;
static long g_found, g_visible, g_wall, g_nofloor, g_confused, g_ultimate, immob, edit;
static long awarded, cleared, updates_sent, untarget, target, airborne, grounded, drop_rt, draws, simple, shadows;
static long tilt;
static RecSphere spheres_store[64];
static long sphere_n;
static RecPoly ground = { { 0.0f, 0.0f, 0.0f }, { 0.0f, 1.0f, 0.0f } };
static RecFloor floor0 = { 0, &ground };
static RecObj player, player2;
static RecSphere player_sphere;
static void *player_vt[2 + 30];
static long hits, knocks;
static float hit_power, knock_push;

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
static float root(float x) {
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
void *TObject_ctor(void *o, void *parent) { zero(o, 0x20); return o; }
void *TObjEneDD_ST_ctor(void *o, void *parent) {
    zero(o, 0x3DC);
    ((RecObj *)o)->entity_id = 0xFFFF;
    return o;
}
static void list_remove(RecObj *e) {
    for (long i = 0; i < entity_count; i++)
        if (entity_list[i] == e) {
            for (entity_count--; i < entity_count; i++)
                entity_list[i] = entity_list[i + 1];
            entity_list[entity_count] = 0;
        }
}
void *TObjEneDD_ST_dtor(void *o, short del) { list_remove((RecObj *)o); return o; }
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c) {
    BinModel *bm = (BinModel *)m;
    bml_desc = (const BmlDesc184b *)desc;
    zero(entries, sizeof(entries));
    bm->entry = entries;                          // le jeu alloue les tables même si le fichier manque
    bm->motion = motions;
    if (bml_fail)
        return;
    for (long i = 0; i < 6; i++) {
        entries[i].object = (NjObject *)&objs[i];
        entries[i].texlist = i < 4 ? &texlist0 : 0;
    }
}
void TBinModel_release(void *m, long a) { bml_released++; }
static void *nodes_dtor(void *t, short del) { nodes_freed++; return t; }
void *node_point_table_init(RecNodes *t, NjObject *o) { t->vt = nodes_vt; return t; }
void *battle_param_get_stats(long k) { bp_idx[bp_n++ & 15] = k; return stats0; }
void *battle_param_get_attack_data(long k) { bp_idx[bp_n++ & 15] = k; return &attack0; }
void *battle_param_get_resist_data(long k) { bp_idx[bp_n++ & 15] = k; return resist0; }
void *battle_param_get_movement_data(long k) { bp_idx[bp_n++ & 15] = k; return &move0; }

static void f_show(RecFade *f) { fade_shown++; }
static long f_out(RecFade *f) { return fade_out; }
static long f_in(RecFade *f) { return fade_in; }
static void f_draw(RecFade *f) { fade_draws++; }
static long f_visible(RecFade *f) { return fade_visible; }
void *TMaterialFadeAdditive_ctor(RecFade *f) { f->vt = fade_vt; return f; }
void *TMaterialFadeAlpha_ctor(RecFade *f) { f->vt = fade_vt; return f; }
long camera_fade_check(RecFade *f, Vec3f *p) { return near_cam; }
void enemy_fade_start_appear(RecFade *f) { fade_started++; }

void *TParticleCtrl_ctor4(void *c, Vec3f *p, const long *ang, const void *entry, long mode, long delay, long limit,
                          long own, unsigned short flags) {
    zero(c, 0x68);
    ptcl_made++;
    ptcl_last_entry = entry;
    ptcl_last_mode = mode;
    return c;
}
void TParticleCtrl_suppress_emission(void *c) { ptcl_suppressed++; }
void TParticleCtrl_set_position(void *c, Vec3f *p) { ptcl_at = *p; }
void *TParticleCtrl_spawn_once_flags(Vec3f *p, long id, unsigned short flags) { once_n++; return 0; }
void *TParticleCtrl_spawn_counted(Vec3f *p, long id, long delay, long count) { counted_n += id == 0x79; return 0; }
void TBreakUpMdl_create(RecNodes *t, const RecBreak *p, NjTexList *x, Vec3f *pos, long angle) { breaks += p->frames == 20; }
void *TObjChip_ctor(void *o, void *parent, RecChip *p) {
    if (p->model == &objs[3 + (chips & 3)] && p->texlist == &texlist0)
        chip_count[chips & 3] = p->count;
    chips++;
    return o;
}

// machinerie d'état DC (TObjEnemy_set_phase 8C05A200, TObjEneDD_update_phase 8C05A188, update 8C05A088)
typedef void (*Fn)(void *);
typedef void *(*Dtor)(void *, short);
typedef void (*PhaseFn)(void *, long, long);
#define CALL(e, n) (((Fn)(e)->vt[2 + (n)])(e))
static void run(RecObj *e, long p, long ev) { ((PhaseFn)e->vt[2 + 93])(e, p, ev); }
void TObjEnemy_set_phase(void *o, long p) {
    RecObj *e = (RecObj *)o;
    run(e, e->phase, 5);
    run(e, p, 4);
    e->phase = (short)p;
}
static void update_phase(RecObj *e) {
    if (e->phase == e->requested_phase)
        run(e, e->phase, 3);
    run(e, e->phase, 0);
    e->requested_phase = e->phase;
}
static long dd_update(RecObj *e) {
    if (e->entity_flags & 0x800) {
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
static long in_view(RecObj *e, float a, float b) { return 1; }
static long is_confused(RecObj *e) { return g_confused; }
static void v_untarget(RecObj *e) { untarget++; }
static void v_target(RecObj *e) { target++; }
static void v_air(RecObj *e) { airborne++; }
static void v_ground(RecObj *e) { grounded++; }
static void *v_land(RecObj *e) { return g_nofloor ? 0 : &floor0; }
static void v_collide(RecObj *e) { CALL(e, 94); }
static long v_find(RecObj *e, float r) { e->target_entity = g_found ? &player : 0; return g_found; }
void enemy_set_ai_state(void *o, long s) { ((RecObj *)o)->flinch_return_phase = s; }
void TObjEnemy_clear_damage_state(void *o) { ((RecObj *)o)->entity_flags &= ~0x200; }
struct Rec { short index, children, f4, f6, f8, fA, fC, fE; Vec3f pos; float p1, p2, p4; long p6; };
void TObjEnemy_call_init_from_enemy_entry(void *o, void *rec) {
    RecObj *e = (RecObj *)o;
    Rec *r = (Rec *)rec;
    e->pos = r->pos;
    e->entry_param1 = r->p1;
    e->entry_param2 = r->p2;
    e->entry_param4 = r->p4;
    e->entry_param6 = r->p6;
    e->entity_id = 0x1010 + r->index;
    e->state_index = 0x20 + r->index;
    e->set_entry = rec;
}
void TObjEnemy_init_position(void *o) {               // entity_register : liste triée, sans doublon
    RecObj *e = (RecObj *)o;
    long i = 0, j;
    e->center = e->pos;
    while (i < entity_count && entity_list[i]->entity_id < e->entity_id)
        i++;
    if (i < entity_count && entity_list[i]->entity_id == e->entity_id)
        return;
    for (j = entity_count++; j > i; j--)
        entity_list[j] = entity_list[j - 1];
    entity_list[i] = e;
}
RecObj *get_entity_by_id(unsigned short id) {
    for (long i = 0; i < entity_count; i++)
        if (entity_list[i]->entity_id == id)
            return entity_list[i];
    return 0;
}
void TObjEnemy_setup_collision_spheres(void *o, RecSphere *s, long n) {
    RecObj *e = (RecObj *)o;
    e->spheres = &spheres_store[sphere_n++ & 63];
    *e->spheres = *s;
    e->sphere_count = n;
}
void TObjEnemy_init_battle_params(void *o, void *s, void *a, void *r) {
    ((RecObj *)o)->attack = (RecAttack *)a;
    ((RecObj *)o)->current_hp = 100;
}
void TObjEnemy_set_drop_rt_index(void *e, long i) { drop_rt = i; }
long TObjEnemy_send_state_update(void *e, long kind) { updates_sent++; return 0; }
void enemy_award_exp_and_request_drop(void *e) { awarded++; }
void entity_send_set_entry_cleared(void *e) { cleared++; }
long entity_is_alive(void *o) { return o && !(((RecObj *)o)->entity_flags & 0x800); }
long entity_is_action_object(void *o) { return o != 0; }
long all_parents_unqueued_for_destruction(void *o) { return !(((RecObj *)o)->flags & 1); }
long is_ultimate_difficulty(void) { return g_ultimate; }
float entity_rand_float(void *e) { return g_rand; }
float entity_rand_symmetric(void *e) { return g_sym; }

// cible
long TObjEneDD_ST_check_target_visible_or_any(void *o) { return g_visible && ((RecObj *)o)->target_entity; }
long TObjEneDD_ST_find_nearest_player_target(void *o, float r) {
    RecObj *e = (RecObj *)o;
    e->target_entity = g_found ? &player : 0;
    e->target_id = g_found ? player.entity_id : 0xFFFF;
    return g_found;
}
long TObjEneDD_ST_find_nearest_target(void *o, float r) { return TObjEneDD_ST_find_nearest_player_target(o, r); }
void TObjEneDD_ST_clear_target(void *o) { ((RecObj *)o)->target_entity = 0; ((RecObj *)o)->target_id = 0xFFFF; }
void TObjEneDD_ST_set_target_id(void *o, unsigned short id) {
    ((RecObj *)o)->target_id = id;
    ((RecObj *)o)->target_entity = get_entity_by_id(id);
}
void TObjEneDD_ST_target_point_from_target(void *o) { ((RecObj *)o)->target_pos = ((RecObj *)o)->target_entity->pos; }
float vec3_normalize_xz(Vec3f *v) {
    float d = root(v->x * v->x + v->z * v->z);
    v->x = d > 0.0f ? v->x / d : 0.0f;
    v->y = 0.0f;
    v->z = d > 0.0f ? v->z / d : 0.0f;
    return d;
}
void TObjEneDD_ST_update_target_direction(void *o) {
    RecObj *e = (RecObj *)o;
    e->target_dir.x = e->target_pos.x - e->pos.x;
    e->target_dir.z = e->target_pos.z - e->pos.z;
    e->target_distance = vec3_normalize_xz(&e->target_dir);
}
long players_sorted_by_distance(void *e, RecDist *out, float range) {
    long n = 0;
    for (long i = 0; i < num_players; i++)
        out[n++].id = entity_list[i]->entity_id;
    return n;
}

// déplacement et décor
static void *shift(void *o, float x, float z) {
    RecObj *e = (RecObj *)o;
    e->pos.x += x;
    e->pos.z += z;
    return g_nofloor ? 0 : &floor0;
}
void *enemy_move_slide_update_floor(void *o, float x, float z, float k) { return shift(o, x * k, z * k); }
void *enemy_move_slide_snap_floor(void *o, float x, float z, float k) { return shift(o, x * k, z * k); }
void *enemy_turn_and_move_slide_update_floor(void *o, long turn, float k) {
    RecObj *e = (RecObj *)o;
    e->angle_y = 0;
    return shift(o, e->target_dir.x * k, e->target_dir.z * k);
}
long entity_find_floor(void *e, Vec3f *p, Vec3f *n) { p->y = g_floor; return !g_nofloor; }
void entity_set_collision_sphere_world_pos(void *o, Vec3f *p, long n) { ((RecObj *)o)->spheres[n].world = *p; }
void *csnVector(Vec3f *a, Vec3f *b, long m) { return g_wall && m == 0x100 ? &floor0 : 0; }
static RecFloor *under(void) { ground.point.y = g_floor; return g_nofloor ? 0 : &floor0; }
RecFloor *csnVecterUnder(Vec3f *p, long m) { return under(); }
RecFloor *csnVectorUnder(Vec3f *p, void *cells, long m) { return under(); }
long TObjMotion_frame_reached(void *e, float f) { return f == frame_at; }
long is_edit_mode(void) { return edit; }
long is_online_game(void) { return 0; }
long snd_play_se_at_pos(long id, Vec3f *p, long a, long b) { last_se = id; return 0; }
long snd_play_se_for_owner(long id, void *o, Vec3f *p, long a, long b) { hum_se = id; hum_n++; return 0; }
float atan2f(float y, float x) { return x < 0.0f ? 3.141592f : 0.0f; }
float fabsf(float x) { return x < 0.0f ? -x : x; }
long angle_approach(long a, long t, long s) { return t; }
float vec3_dist_sq_xz(Vec3f *a, Vec3f *b) {
    return (a->x - b->x) * (a->x - b->x) + (a->z - b->z) * (a->z - b->z);
}
float njInnerProduct(Vec3f *a, Vec3f *b) { return a->x * b->x + a->z * b->z; }
float njSin(long a) { return 0.0f; }
float njCos(long a) { return 1.0f; }
void entity_draw_simple_motion(void *e) { draws++; }
void njCnkSimpleDrawObject(NjObject *o) { simple += o == (NjObject *)&objs[2]; }
void njRotateX(void *m, long a) { tilt = a; }
void TObjEneDD_draw_ground_shadow(void *e, Vec3f *s) { shadows++; }
void draw_ground_shadow_at(Vec3f *p, Vec3f *n, long a, Vec3f *s) { shadows++; }

static float p_recv(void *t, void *src, RecSphere *s, RecHit h) { hits++; hit_power = h.power; return 1.0f; }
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
static int near_eq(float a, float b) { float d = a - b; return d < 0.01f && d > -0.01f; }
static void generic(void **v, long n) { for (long i = 0; i < n; i++) v[i] = (void *)stub_generic; }
static Recobox *make_at(short index, short children, float p1, float p2, float p4, long p6) {
    static Rec rec[16];
    Rec *r = &rec[index & 15];
    zero(r, sizeof(Rec));
    r->index = index;
    r->children = children;
    r->p1 = p1;
    r->p2 = p2;
    r->p4 = p4;
    r->p6 = p6;
    return (Recobox *)ext184b_recobox_create(r);
}
static void drop(void *o) { ((Dtor)((RecObj *)o)->vt[2])(o, 1); }
static void frame(void *o) { CALL((RecObj *)o, 1); }
static void frames(void *o, long n) { while (n-- > 0) frame(o); }
static void done(void *o) { ((RecObj *)o)->motion_ctrl |= 0x10; frame(o); ((RecObj *)o)->motion_ctrl &= ~0x10; }
static Recon *child(Recobox *b, long k) { return (Recon *)get_entity_by_id(b->entity_id + k); }
static void tick(Recobox *b, long n) {                    // une image : boîte, Recons, destructions
    while (n-- > 0 && !(b->flags & 1)) {
        frame(b);
        for (long k = 1; k <= 30; k++) {
            Recon *r = child(b, k);
            if (r && r->name && same(r->name, "TObjEneRecon")) {
                frame(r);
                if (r->flags & 1)
                    drop(r);
            }
        }
    }
}
static void put_player(float x, float z) {
    player.pos.x = x;
    player.pos.y = 0.0f;
    player.pos.z = z;
    player.center = player.pos;
}
static void open_box(Recobox *b) {                        // jusqu'à la phase 4
    g_found = 1;
    fade_in = 1;
    frames(b, 4);
    done(b);
}
static long sorted(void) {
    for (long i = 1; i < entity_count; i++)
        if (entity_list[i - 1]->entity_id >= entity_list[i]->entity_id)
            return 0;
    return 1;
}
static RecBomb *drop_a_bomb(Recon *r) {
    TObjEnemy_set_phase(r, 3);
    r->requested_phase = 3;
    frames(r, 17);
    frame_at = 10.0f;
    unsigned long at = pool_used;
    frame(r);
    frame_at = -1.0f;
    return (RecBomb *)(pool + at);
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
    TObjEneDD_ST_vtable[2 + 103] = (void *)v_air;
    TObjEneDD_ST_vtable[2 + 104] = (void *)v_ground;
    TObjEneDD_ST_vtable[2 + 105] = (void *)is_confused;
    TObjEneDD_ST_vtable[2 + 108] = (void *)v_land;
    TObjEneDD_ST_vtable[2 + 109] = (void *)v_find;
    generic(TObject_vtable, 2 + 5);
    generic(fade_vt, 2 + 9);
    fade_vt[2 + 2] = (void *)f_show;
    fade_vt[2 + 4] = (void *)f_out;
    fade_vt[2 + 5] = (void *)f_in;
    fade_vt[2 + 6] = (void *)f_draw;
    fade_vt[2 + 8] = (void *)f_visible;
    nodes_vt[2] = (void *)nodes_dtor;
    generic(player_vt, 2 + 30);
    player_vt[2 + 25] = (void *)p_recv;
    player_vt[2 + 27] = (void *)p_knock;
    player.vt = player_vt;
    player.entity_id = 0;
    player_sphere.r0 = 4.0f;
    player.spheres = &player_sphere;
    player2 = player;
    player2.entity_id = 1;
    entity_list[0] = &player;
    entity_count = 1;
    attack0.power = 234;
    attack0.range = 25.0f;
    attack0.angle = 0x300;
    attack0.radius = 15.0f;
    move0.speed = 1.15f;
    move0.bomb_radius = 18.0f;
    move0.bomb_power = 193.0f;
    move0.bomb_speed = 3.0f;
    move0.bomb_seconds = 8;
    move0.lance_wait = 12;

    // 1-3. chargement, fichier absent
    bml_fail = 1;
    ext184b_recobox_load_assets();
    check(1, bml_released == 1 && make_at(0, 11, 0.0f, 0.0f, 1.0f, 0) == 0);
    bml_fail = 0;
    ext184b_recobox_load_assets();
    check(2, same(bml_desc->file, "zone184b_reco.bml") && bml_desc->model_count == 6 && bml_desc->motion_count == 10
             && same(bml_desc->models[5], "b_parts_b_parts03.nj") && same(bml_desc->motions[9], "wait_me7_all.njm"));
    check(3, bp_n == 8 && bp_idx[0] == 0x41 && bp_idx[4] == 0x42);

    // 4-9. fiche : enfants et paramètres
    Recobox *b = make_at(0, 11, -45.0f, 50.0f, 1.0f, 0);
    check(4, b && sizeof(Recobox) == 0x484 && sizeof(Recon) == 0x460 && sizeof(RecBomb) == 0x64
             && sizeof(RecChip) == 0x4C && b->total_limit == 10 && b->active_limit == 1 && b->mount == 0
             && near_eq(b->height_offset, -45.0f) && near_eq(b->radius_offset, 50.0f) && drop_rt == 0x43
             && b->phase == 0 && (b->box_flags & 1) && b->slots[29] == 0xFFFF && near_eq(b->spheres->world.y, 20.0f));
    Recobox *z = make_at(0x40, 0, 0.0f, 0.0f, 0.0f, 0);
    Recobox *t1 = make_at(0x41, 11, 0.0f, 0.0f, 0.01f, 0);
    Recobox *t2 = make_at(0x42, 1, 0.0f, 0.0f, 6.0f, 1);
    Recobox *t3 = make_at(0x43, 60, 0.0f, -90.0f, 9.0f, 2);
    Recobox *t4 = make_at(0x84, 4, 0.0f, 0.0f, 5.0f, -3);
    check(5, z->total_limit == 0 && z->active_limit == 0);
    check(6, t1->total_limit == 0 && t1->active_limit == 0 && t2->total_limit == 0 && t2->active_limit == 0);
    check(7, t3->total_limit == 30 && t3->active_limit == 6 && near_eq(t3->radius_offset, -30.0f));
    check(8, t2->mount == 1 && t3->mount == 2 && t4->mount == 0 && t4->total_limit == 3 && t4->active_limit == 3);
    alloc_fail = 1;
    check(9, make_at(5, 11, 0.0f, 0.0f, 1.0f, 0) == 0);
    alloc_fail = 0;

    // 10-11. boîte sans enfant : jamais d'ouverture, mais elle meurt et compte dans la vague
    g_found = 1;
    fade_in = 1;
    tick(z, 400);
    check(10, z->phase == 2 && z->spawned == 0 && entity_count == 1 + 6);
    z->entity_flags |= 0x200;
    frame(z);
    long p_hit = z->phase;
    z->entity_flags |= 0x800;
    frames(z, 2);
    check(11, p_hit == 2 && !(z->entity_flags & 0x200) && z->phase == 6 && awarded == 1 && cleared == 1 && (z->flags & 1)
              && chips == 3 && chip_count[0] == 5 && chip_count[1] == 6 && chip_count[2] == 6 && once_n == 2);
    drop(z);
    drop(t1);
    drop(t2);
    drop(t4);

    // 12-14. boîte : apparition, attente, ouverture, premier Recon, fermeture
    put_player(0.0f, 100.0f);
    g_found = 0;
    fade_in = 0;
    frame(b);
    long a1 = b->phase, a2 = b->box_flags & 1;
    immob = 1;
    frame(b);
    immob = 0;
    long a3 = b->phase;
    frame(b);
    fade_in = 1;
    frames(b, 3);
    check(12, a1 == 1 && a2 == 0 && a3 == 0 && b->phase == 2 && b->flinch_return_phase == 2);
    g_found = 1;
    frame(b);
    long o1 = b->phase;
    done(b);
    check(13, o1 == 3 && b->phase == 4 && b->motion_index == 2 && b->interval == 30);
    frames(b, 28);
    n = b->spawned;
    last_se = 0;
    frames(b, 1);
    Recon *r = child(b, 1);
    check(14, n == 0 && b->spawned == 1 && b->active == 1 && r && last_se == 0x30029 && r->entity_id == 0x1011
              && r->state_index == 0x21 && r->set_entry == 0 && r->box_id == 0x1010 && drop_rt == 0x44
              && near_eq(r->cruise_height, 0.0f) && near_eq(r->orbit_radius, 100.0f) && near_eq(r->attack_height, 15.0f));
    frame(b);
    long c1 = b->phase;
    done(b);
    frames(b, 60);
    check(15, c1 == 5 && b->phase == 2 && b->spawned == 1);          // un seul à la fois : reste fermée

    // 16. hauteur de vol sous le sol (param1 = -45) : le Recon sort quand même (le GC restait bloqué)
    g_visible = 1;
    g_found = 0;
    for (n = 0; n < 200 && r->phase == 0; n++)
        frame(r);
    check(16, r->phase == 1 && near_eq(r->fly_y, 5.0f));
    drop(r);
    drop(b);

    // 17-21. six Recons : identifiants, tri, total
    b = make_at(0, 11, 0.0f, 0.0f, 6.0f, 0);
    open_box(b);
    g_found = 0;
    frames(b, 30 * 6);
    long ids = 1;
    for (i = 1; i <= 6; i++)
        ids &= child(b, i) != 0 && child(b, i)->state_index == 0x20 + i && b->slots[i - 1] == 0x1010 + i;
    check(17, b->active == 6 && b->spawned == 6 && ids && sorted() && entity_count == 2 + 1 + 6);
    r = child(b, 1);
    long m = untarget;
    for (n = 0; n < 400 && r->phase == 0; n++)
        frame(r);
    check(18, r->phase == 1 && near_eq(r->fly_y, 45.0f) && n > 20 && n < 200 && target > 0 && airborne > 0 && grounded > 0);
    // guet : 150 images sans cible, puis rentrée : identifiant rendu
    r->retarget_counter = 0;
    long ang = r->angle_y;
    frame(r);
    check(19, ((r->angle_y - ang) & 0xFFFF) == 0x400 && r->phase == 1 && hum_se == 0x30029 + 8);
    frames(r, 149);
    frame(r);
    long w5 = r->phase;
    frames(r, 5);
    long still = b->active;
    fade_out = 1;
    frame(r);
    check(20, w5 == 5 && still == 6 && counted_n == 1 && b->active == 5 && b->spawned == 5 && b->slots[0] == 0xFFFF
              && (r->flags & 1) && b->active_ids[0] == 0x1016 && b->active_ids[5] == 0xFFFF);
    drop(r);
    fade_out = 0;
    // Recon abattu : son identifiant ne ressert pas
    r = child(b, 2);
    r->entity_flags |= 0x800;
    n = awarded;
    for (i = 0; i < 300 && !(r->flags & 1); i++)
        frame(r);
    check(21, awarded == n + 1 && r->sub == 3 && r->phase == 8 && b->active == 4 && b->spawned == 5
              && b->slots[1] == 0x1012 && breaks == 1 && last_se == 0x30029 + 6 && i > 20);
    drop(r);

    // 22-23. relance : d'abord la place rendue (+1), puis la suivante (+7) ; jamais plus de dix en tout
    TObjEnemy_set_phase(b, 4);
    b->requested_phase = 4;
    frames(b, 30);
    long first = child(b, 1) != 0 && child(b, 2) == 0 && child(b, 7) == 0;
    frames(b, 31);
    check(22, first && child(b, 7) != 0 && child(b, 2) == 0 && b->active == 6 && b->spawned == 7 && sorted());
    for (n = 0; n < 40 && b->spawned < 10; n++) {
        for (i = 1; i <= 10; i++)
            if (child(b, i)) {
                r = child(b, i);
                r->entity_flags |= 0x800;
                for (long q = 0; q < 300 && !(r->flags & 1); q++)
                    frame(r);
                drop(r);
                break;
            }
        TObjEnemy_set_phase(b, 4);
        b->requested_phase = 4;
        frames(b, 31);
    }
    for (i = 1; i <= 10; i++)
        if (child(b, i)) {
            r = child(b, i);
            r->entity_flags |= 0x800;
            for (long q = 0; q < 300 && !(r->flags & 1); q++)
                frame(r);
            drop(r);
        }
    TObjEnemy_set_phase(b, 2);
    b->requested_phase = 2;
    g_found = 1;
    frames(b, 200);
    check(23, b->spawned == 10 && b->active == 0 && b->phase == 2 && b->slots[9] == 0x101A && b->slots[10] == 0xFFFF);
    drop(b);

    // 24-27. vol autour de la cible, choix de l'attaque
    b = make_at(0, 11, 0.0f, 0.0f, 3.0f, 0);
    open_box(b);
    frames(b, 90);
    r = child(b, 1);
    Recon *r2 = child(b, 2), *r3 = child(b, 3);
    g_visible = 1;
    for (n = 0; n < 400 && r->phase != 4; n++)
        frame(r);
    long p4 = r->phase;
    frame(r);
    long far_sub = r->sub;                                // à 150 du point visé : il s'approche
    for (n = 0; n < 100 && r->sub == 0; n++)
        frame(r);
    check(24, p4 == 4 && far_sub == 0 && r->sub == 1 && n > 40 && n < 70 && r->orbit_speed == (long)(0.925926f * 65536.0f / (50.0f * 6.283184f))
              && near_eq(r->target_pos.z, 150.0f) && near_eq(r->target_pos.y, 45.0f));
    r->sub = 2;
    r->bomb_swing = 0x5001;
    frame(r);
    check(25, r->phase == 3 && r->attacking == 1 && r->bomb_swing == 0);
    r2->phase = 4;
    r2->requested_phase = 4;
    r2->attacking = 1;
    r2->target_id = 0;
    r3->phase = 4;
    r3->requested_phase = 4;
    r3->target_entity = &player;
    r3->target_id = 0;
    r3->lance_swing = -0x8001;
    r->attacking = 1;
    r->target_id = 0;
    run((RecObj *)r3, 4, 3);
    long full = r3->phase == 4 && r3->sub == 2 && r3->attacking == 0;   // deux attaquent déjà : il tourne
    g_ultimate = 1;
    run((RecObj *)r3, 4, 3);
    g_ultimate = 0;
    check(26, full && r3->phase == 2 && r3->lance_swing == 0);
    // deux joueurs : le second est libre
    entity_list[entity_count] = 0;
    for (i = entity_count++; i > 1; i--)
        entity_list[i] = entity_list[i - 1];
    entity_list[1] = &player2;
    num_players = 2;
    TObjEnemy_set_phase(r3, 4);
    r3->target_id = 0;
    r3->lance_swing = 0x8001;
    run((RecObj *)r3, 4, 3);
    check(27, r3->phase == 2 && r3->target_id == 1);
    list_remove(&player2);
    num_players = 1;

    // 28-31. lance
    r->phase = 4;
    r->target_entity = &player;
    r->pos = player.pos;
    r->pos.z -= 60.0f;
    r->fly_y = 15.0f;
    TObjEnemy_set_phase(r, 2);
    r->requested_phase = 2;
    for (n = 0; n < 100 && r->sub == 0; n++)
        frame(r);
    check(28, r->sub == 1 && n > 20 && r->target_distance < 30.0f && !(r->entity_flags & 0x1000000)
              && hum_se == 0x30029 + 7);
    frames(r, 12);
    long s2 = r->sub;
    ptcl_made = 0;
    frame_at = 3.0f;
    frame(r);
    check(29, s2 == 2 && r->motion_index == 2 && last_se == 0x30029 + 1 && ptcl_made == 1 && ptcl_last_mode == 1
              && ptcl_last_entry == dc_ptcl + 0x45 * EXT184B_PTCL_WORDS);
    hits = 0;
    knocks = 0;
    frame_at = 7.0f;
    frame(r);
    long far_hits = hits;                                 // à plus de 15 : raté
    frame_at = -1.0f;
    r->pos.z = player.pos.z - 14.0f;
    frames(r, 5);
    check(30, far_hits == 0 && last_se == 0x30029 + 2 && hits == 1 && knocks == 1 && near_eq(hit_power, 234.0f)
              && near_eq(knock_push, 7.0f));
    frame_at = 31.0f;
    frame(r);
    frame_at = -1.0f;
    long off = r->striking;
    r->motion_ctrl |= 0x10;
    frame(r);
    frame(r);
    r->motion_ctrl &= ~0x10;
    check(31, off == 0 && r->phase == 4 && r->sub <= 1 && r->attacking == 0);

    // 32-36. bombe
    r->fly_y = 45.0f;
    r->pos.z = 0.0f;
    r->pos.x = 0.0f;
    RecBomb *bo = drop_a_bomb(r);
    check(32, bo->size == 0x64 && last_se == 0x30029 + 3 && near_eq(bo->pos.y, 45.0f) && near_eq(bo->vel.z, 3.0f)
              && bo->life == 240 && bo->owner_id == r->entity_id && r->motion_index == 3);
    done(r);
    frame(r);
    long back = r->phase == 4 && r->attacking == 0;
    put_player(0.0f, 300.0f);
    for (n = 0; n < 200 && bo->state < 2; n++)
        frame(bo);
    check(33, back && bo->state == 2 && near_eq(bo->pos.y, 0.0f) && bo->pos.z > 40.0f && bo->pos.z < 60.0f && n > 30);
    hits = 0;
    frames(bo, 5);
    long calm = bo->state == 2 && !(bo->flags & 1);
    put_player(0.0f, bo->pos.z + 4.5f);
    once_n = 0;
    frames(bo, 2);
    check(34, calm && (bo->flags & 1) && hits == 1 && near_eq(hit_power, 193.0f) && once_n == 2
              && last_se == 0x30029 + 4);
    // durée écoulée au sol : souffle à 18 ; en vol, contre le décor : sans blessure
    bo = drop_a_bomb(r);
    put_player(0.0f, 300.0f);
    for (n = 0; n < 200 && bo->state < 2; n++)
        frame(bo);
    put_player(0.0f, bo->pos.z + 17.0f);
    hits = 0;
    while (!(bo->flags & 1) && n < 400) {
        frame(bo);
        n++;
    }
    long life = n;
    long blast = hits;
    bo = drop_a_bomb(r);
    g_wall = 1;
    frame(bo);
    g_wall = 0;
    put_player(0.0f, 0.0f);
    frame(bo);
    check(35, life == 241 && blast == 1 && (bo->flags & 1) && hits == 1);
    bo = drop_a_bomb(r);
    ((Fn)bo->vt[2 + 2])(bo);
    long bomb_draw = simple;
    freed = 0;
    drop(bo);
    bo = drop_a_bomb(r);
    g_nofloor = 1;
    frames(bo, 2);
    g_nofloor = 0;
    check(36, bomb_draw == 1 && shadows == 1 && freed == 1 && (bo->flags & 1));

    // 37-39. recul et retour, confusion, cible perdue
    put_player(0.0f, 100.0f);
    TObjEnemy_set_phase(r, 4);
    r->requested_phase = 4;
    r->target_entity = &player;
    r->velocity.z = -8.0f;
    r->entity_flags |= 0x200;
    float z0 = r->pos.z;
    frame(r);
    check(37, r->phase == 6 && r->motion_index == 4 && last_se == 0x30029 + 9 && near_eq(r->pos.z, z0 - 8.0f)
              && near_eq(r->velocity.z, -4.0f));
    r->motion_ctrl |= 0x10;
    frame(r);
    r->motion_ctrl &= ~0x10;
    check(38, r->phase == 4 && !(r->entity_flags & 0x200));
    TObjEnemy_set_phase(r, 2);
    r->requested_phase = 2;
    g_visible = 0;
    g_found = 0;
    frames(r, 2);
    long lost = r->phase;
    TObjEnemy_set_phase(r, 4);
    r->requested_phase = 4;
    frames(r, 2);
    check(39, lost == 1 && r->phase == 5);

    // 40. immobilisé : pas de phase, traînée coupée ; traînée alternée sinon
    TObjEnemy_set_phase(r, 1);
    r->requested_phase = 1;
    r->retarget_counter = 0;
    frames(r, 2);
    float x1 = ptcl_at.x;
    frame(r);
    float x2 = ptcl_at.x;
    immob = 1;
    n = ptcl_suppressed;
    ang = r->angle_y;
    frame(r);
    immob = 0;
    check(40, near_eq(x1 - x2, 6.0f) || near_eq(x2 - x1, 6.0f));

    // 41. rendu
    draws = 0;
    shadows = 0;
    fade_draws = 0;
    CALL(r, 2);
    long d1 = draws;
    CALL(b, 2);
    tilt = 0;
    t3->box_flags = 0;
    CALL(t3, 2);
    near_cam = 1;
    CALL(b, 2);
    near_cam = 0;
    check(41, ptcl_suppressed == n + 1 && r->angle_y == ang && d1 == 1 && draws == 4 && shadows == 1 && tilt == 0x4000
              && fade_draws == 1 && _nj_control_3d_flag_ == 0x401 && near_eq(b->center.y, 0.0f));

    // 42-43. mort de la boîte : ses Recons tombent, sans relancer la vague avant le dernier
    n = cleared;
    updates_sent = 0;
    long before = b->active;
    b->entity_flags |= 0x800;
    frames(b, 5);
    long waits = b->phase == 6 && cleared == n && !(b->flags & 1) && (b->box_flags & 1);
    tick(b, 400);
    check(42, before == 3 && waits && updates_sent == 3 && b->active == 0);
    check(43, cleared == n + 1 && (b->flags & 1) && child(b, 1) == 0
              && child(b, 2) == 0 && child(b, 3) == 0);
    drop(b);

    // 44. boîte disparue : le Recon se détruit ; plafond et mur : vitesse de départ
    b = make_at(0, 3, 0.0f, 0.0f, 1.0f, 2);
    open_box(b);
    frames(b, 30);
    r = child(b, 1);
    long wall = r && near_eq(r->launch.z, 2.0f) && near_eq(r->launch.y, 0.0f);
    b->flags |= 1;
    frame(r);
    long gone = r->flags & 1;
    drop(r);
    drop(b);
    b = make_at(0, 3, 0.0f, 0.0f, 1.0f, 1);
    open_box(b);
    frames(b, 30);
    r = child(b, 1);
    check(44, wall && gone && r && near_eq(r->launch.y, -5.0f));

    // 45. libération
    void *tr = 0;
    frames(r, 1);
    tr = r->trail;
    freed = 0;
    drop(r);
    drop(b);
    drop(t3);
    ext184b_recobox_release_assets();
    check(45, freed == 3 && tr && (((RecObj *)tr)->flags & 1) && entity_count == 1 && nodes_freed == 1
              && bml_released == 2 && make_at(0, 11, 0.0f, 0.0f, 1.0f, 0) == 0);
    return nres;
}

}
