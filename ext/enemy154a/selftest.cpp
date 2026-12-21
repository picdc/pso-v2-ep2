// Phase 154, lot A (docs/dc/256a-gibbon.md) : essai de gibbon.cpp et gibbles.cpp sous qemu-sh4, sans le jeu.
// tools/dc/enemy154a.py --selftest compile ce fichier avec les deux sources, les lie à 0x10001000 et lance le
// tout sous qemu-sh4 (mode utilisateur). Les fonctions du jeu sont remplacées par des bouchons : ceux de ce
// fichier imitent le jeu au plus simple (tas, motion, phases de TObjEneDD_ST, coups) ; les autres renvoient
// sans effet. Cas : disposition des structures, chargement (BML, BattleParam DC puis GC, tables de points),
// vtables, création des trois variantes, puis quelques images de chaque phase (enchaînements, sons, coups).
// Pas dans le manifeste : ce n'est pas une source de l'extension.
// @flags -O4
#include "include/enemy154a.h"

extern "C" {

// ---- jeu factice -------------------------------------------------------------------------------
struct THeap { long f; };
THeap heap0;
THeap *obj_heap = &heap0;
void *tl_04, *tl_07;
unsigned long difficulty = 1;
unsigned long frame_counter = 1;
unsigned long local_slot = 0;
unsigned long current_floor = 0x12;
float _nj_unit_matrix_[16];
unsigned long _nj_control_3d_flag_, _nj_constant_attr_and_, _nj_constant_attr_or_;
unsigned long saved_nj_control_3d_flag, saved_nj_constant_attr_and, saved_nj_constant_attr_or;
Ent *entity_list[8];
long num_players = 1;
long num_enemies = 0;
Ent *collision_hit_list[16];
void *ext154a_wolf_vtable[2 + 112];
void *ext154a_saver_vtable[2 + 89];

struct Player {                     // joueur factice : champs DC lus par les deux classes
    char _pad_0000[0x18];
    void **vt;                      // +0x18
    char _pad_001C[0x20 - 0x1C];
    unsigned short entity_id;       // +0x20
    char _pad_0022[0x34 - 0x22];
    unsigned long entity_flags;     // +0x34
    char _pad_0038[0x3C - 0x38];
    Vec3f pos;                      // +0x3C
    char _pad_0048[0x64 - 0x48];
    long angle_y;                   // +0x64
    char _pad_0068[0xDC - 0x68];
    Sphere *spheres;                // +0xDC
    long sphere_count;              // +0xE0
    char _pad_00E4[0x1AA - 0xE4];
    short atp_min, atp_max;         // +0x1AA
    char _pad_01AE[0x310 - 0x1AE];
    unsigned long action_flags;     // +0x310
    char _pad_0314[0x324 - 0x314];
    Vec3f center;                   // +0x324
    char _pad_0330[0x37C - 0x330];
    unsigned long floor;            // +0x37C
    char _pad_0380[0x818 - 0x380];
    unsigned long char_flags;       // +0x818
};
static Player pl[2];
static Sphere pl_sphere;

static char pool[0x10000];
static unsigned long pool_used;
static float g_rand;
static long g_find, g_visible, g_blocked, g_floor = 1, g_dest = 1, g_turn, g_fade_in = 1, g_fade_vis, g_para;
static long g_can_hit = 1, g_colli_hit, g_state;
static float g_hit_k = 5.0f;
static long g_frames = 30;
static long bp_idx[16], bp_n;
static const void *bml_desc[2];
static long bml_n, bml_flags;
static long mpt_n, mpt_nodes[4];
static float mpt_max[4];
static long fade_hidden, fade_started, fade_shown, emerge_calls;
static long snd[0x20], snd_megid, snd_zonde;
static long part_cc, part_f3, part_b9;
static long tec_foie, tec_foie_cast, tec_barta, tec_gizonde, tec_megid, tec_megid_cast, tec_zondeeff;
static long zonde_count, zonde_id;
static long hitk_n, hit_n, knock_n, self_hit_kinds[4], self_hit_n;
static float hit_amount, knock_k;
static long deadspot_kind, deadspot2_kind, death_fx, award_n, cleared_n, quake_n;
static float vel_speed;
static long vel_n;
static long ids = 0x1000;
static Ent *registry[8];
static long nreg;

void stub_generic(void) {}

// divisions entières de la bibliothèque (8C18ECD0 __l_divs, __l_modu) : r4 / r5, sans '/' ni '%'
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

static void *bump(unsigned long n) {
    void *p = pool + pool_used;
    pool_used += (n + 31) & ~31UL;
    for (unsigned long i = 0; i < n; i++)
        ((char *)p)[i] = 0;
    return p;
}
static float sq(float x) {                  // racine par Newton (pas de bibliothèque)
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
void *TObjControl_ctor(void *c, void *parent) { return c; }
static void reg(void *o) {
    Ent *e = (Ent *)o;
    e->entity_id = (unsigned short)ids++;
    if (nreg < 8)
        registry[nreg++] = e;
}
void ext154a_dd_ctor(void *o, void *parent) { reg(o); }
void TObjEnemy_ctor(void *o, void *parent) { reg(o); }
void TObjEnemy_set_drop_rt_index(void *o, long i) { ((Gib *)o)->drop_rt_index = i; }
Ent *get_entity_by_id(unsigned short id) {
    for (long i = 0; i < nreg; i++)
        if (registry[i]->entity_id == id)
            return registry[i];
    return 0;
}
static void *colli_vt[2 + 4];
void ext154a_colli_ctor(void *o, void *parent) { ((Colli *)o)->vt = colli_vt; }
static void copy_spheres(void *o, Sphere *d, long n) {
    Sphere *s = (Sphere *)bump(n * sizeof(Sphere));
    for (long i = 0; i < n; i++)
        s[i] = d[i];
    ((Ent *)o)->spheres = s;
    ((Ent *)o)->sphere_count = n;
}
void entity_alloc_collision_spheres(void *o, Sphere *d, long n) { copy_spheres(o, d, n); }
void TObjEnemy_setup_collision_spheres(void *o, Sphere *d, long n) { copy_spheres(o, d, n); }

// fondus : 2 montrer, 3 cacher, 4 disparaître, 5 apparaître, 8 visible
static void f_show(Fade *f) { fade_shown++; }
static void f_hide(Fade *f) { fade_hidden++; }
static long f_out(Fade *f) { return 1; }
static long f_in(Fade *f) { return g_fade_in; }
static long f_vis(Fade *f) { return g_fade_vis; }
static void *fade_vt[2 + 9] = { 0, 0, (void *)stub_generic, (void *)stub_generic, (void *)f_show, (void *)f_hide,
    (void *)f_out, (void *)f_in, (void *)stub_generic, (void *)stub_generic, (void *)f_vis };
void *TMaterialFadeAdditive_ctor(Fade *f) { f->vt = fade_vt; return f; }
void *TMaterialFadeAlpha_ctor(Fade *f) { f->vt = fade_vt; return f; }
void enemy_fade_start_appear(Fade *f) { fade_started++; }
void enemy_play_emerge_effect(Vec3f *p) { emerge_calls++; }

static NjObject *objs[2];
static char objmem[2][0x40];
static BmlEntry entries[2];
static NjMotion njm[10];
static MotionEntry motions[10];
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c) {
    BinModel *bm = (BinModel *)m;
    bml_desc[bml_n++ & 1] = desc;
    bml_flags = flags;
    for (long i = 0; i < 2; i++) {
        objs[i] = (NjObject *)objmem[i];
        entries[i].object = objs[i];
        entries[i].texlist = objmem[i];
    }
    for (long i = 0; i < 10; i++) {
        njm[i].nb_frame = 20 + i;
        motions[i].motion = &njm[i];
    }
    bm->entry = entries;
    bm->motion = motions;
}
static Vec3f mpt_pts[2];
void *ext154a_mpt_init(void *t, long ch, float a, float b, float step) {
    if (mpt_n < 4)
        mpt_max[mpt_n] = ch == 2 && a == 0.0f && step == 1.0f ? b : -1.0f;
    return t;
}
void ext154a_mpt_fill_nodes(void *t, NjObject *o, void *motion, long n0, long n1) {
    if (mpt_n < 4)
        mpt_nodes[mpt_n] = n0 << 8 | n1;
    mpt_n++;
}
Vec3f *ext154a_mpt_get_frame(void *t, float f) { return mpt_pts; }
void njCalcPoints(void *m, Vec3f *src, Vec3f *dst, long n) {
    for (long i = 0; i < n; i++)
        dst[i] = src[i];
}

static char stats_dc[0x40];
static BpAttack atk_dc;
static char resist_dc[0x40];
static float move_dc[12] = { 1.0f, 3.0f, 0.8f, 0.5f, 0.0f, 0.0f, 0.0f };
void *battle_param_get_stats(long k) { bp_idx[bp_n++ & 15] = k; return stats_dc; }
void *battle_param_get_attack_data(long k) { bp_idx[bp_n++ & 15] = k; return &atk_dc; }
void *battle_param_get_resist_data(long k) { bp_idx[bp_n++ & 15] = k; return resist_dc; }
void *battle_param_get_movement_data(long k) { bp_idx[bp_n++ & 15] = k; return move_dc; }
void TObjEnemy_init_battle_params(void *o, void *s, void *a, void *r) {
    Gib *e = (Gib *)o;
    e->stats = (CharStats *)s;
    e->bp_attack = (BpAttack *)a;
    e->current_hp = 100;
}
void TObjEnemy_set_battle_params(void *o, void *s, void *a, void *r) {
    Gbl *e = (Gbl *)o;
    if (s) {
        e->stats = (CharStats *)s;
        e->current_hp = 1000;
    }
    if (a)
        e->bp_attack = (BpAttack *)a;
}

struct Rec { Vec3f pos; long angle; float p1, p2, p3, p4, p5; long p6; };
void TObjEnemy_call_init_from_enemy_entry(void *o, void *r) {
    Gib *e = (Gib *)o;
    Rec *rec = (Rec *)r;
    e->pos = e->spawn_pos = rec->pos;
    e->angle_y = rec->angle;
    e->entry_param1 = rec->p1;
    e->entry_param2 = rec->p2;
    e->entry_param3 = rec->p3;
    e->entry_param4 = rec->p4;
    e->entry_param5 = rec->p5;
    e->entry_param6 = rec->p6;
}
static void init_rec(void *o, void *r) { TObjEnemy_call_init_from_enemy_entry(o, r); }

// motion (comme TObjMotion 8C01C5F0 / 8C01CF68, sans fondu de motions) : +0xF2 motion chargée,
// +0xF4 mode de boucle (1 boucle, 2 enchaîne sur la suivante, 3 tient la dernière image, 5 tenue)
static short *m_loaded(void *o) { return (short *)((char *)o + 0xF2); }
static short *m_loop(void *o) { return (short *)((char *)o + 0xF4); }
static void m_change(Gib *e, long i) {
    MotionDef *t = &e->motion_table[i];
    *m_loaded(e) = (short)i;
    e->motion_ctrl &= ~0x10;
    e->motion_flags = t->flags;
    e->motion_speed = t->speed;
    *m_loop(e) = (short)(t->kind & 0xFFFF);
    e->motion_frame_count = (float)g_frames;
    e->motion_frame = 0.0f;
}
void TObjMotion_set_motion(void *o, short m) { m_change((Gib *)o, m); }
void TObjMotion_advance_motion(void *o) {
    Gib *e = (Gib *)o;
    e->motion_frame += e->motion_speed;
    float last = e->motion_frame_count - 1.0f;
    if (e->motion_index != *m_loaded(e)) {
        if (e->motion_frame >= e->motion_frame_count)
            e->motion_frame -= e->motion_speed;
        m_change(e, e->motion_index);
    }
    switch (*m_loop(e)) {
    case 1:
        if (e->motion_frame >= e->motion_frame_count)
            e->motion_frame -= e->motion_frame_count;
        break;
    case 2:
        if (e->motion_frame >= last) {
            e->motion_index = (short)(e->motion_table[e->motion_index].kind >> 16);
            m_change(e, e->motion_index);
        }
        break;
    case 3:
        if (e->motion_frame >= last) {
            *m_loop(e) = 5;
            e->motion_frame -= e->motion_speed;
            e->motion_speed = 0.0f;
            e->motion_ctrl |= 0x30;
        }
        break;
    }
}
long TObjMotion_frame_reached(void *o, float f) {
    Gib *e = (Gib *)o;
    return e->motion_index == *m_loaded(e) && f < e->motion_frame && e->motion_frame <= f + e->motion_speed;
}
struct DNode { DNode *prev; DNode *next; };
void dlist_remove(DNode *n, DNode **head, DNode **tail) {
    if (n->prev)
        n->prev->next = n->next;
    else
        *head = n->next;
    if (n->next)
        n->next->prev = n->prev;
    else
        *tail = n->prev;
}
void dlist_push_front(DNode *n, DNode **head, DNode **tail) {
    if (*tail) {
        n->prev = *tail;
        (*tail)->next = n;
    } else {
        n->prev = 0;
        *head = n;
    }
    *tail = n;
    n->next = 0;
}

// phases de TObjEneDD (8C05A188, 8C05A200, 8C05A254)
void TObjEnemy_set_phase(void *o, long p) {
    Gib *e = (Gib *)o;
    ((void (*)(void *, long, long))VT(e, 93))(e, e->phase, 5);
    ((void (*)(void *, long, long))VT(e, 93))(e, p, 4);
    e->phase = (short)p;
}
static void update_phase(void *o) {
    Gib *e = (Gib *)o;
    ((void (*)(void *, long, long))VT(e, 93))(e, e->phase, 3);
    ((void (*)(void *, long, long))VT(e, 93))(e, e->phase, 0);
}
void enemy_set_ai_state(void *o, long s) { ((Gib *)o)->resume_phase = s; }
static long cur_state(void *o) { return g_state; }
static void self_take_hit(void *o, void *src, long k, DamageArg d) {
    if (self_hit_n < 4)
        self_hit_kinds[self_hit_n] = d.kind;
    self_hit_n++;
}
static long one(void *o, long n) { return 1; }

// cible
static long t_can_hit(void *t, void *src, float k) { return g_can_hit; }
static float t_hitk(void *t, void *src, float k) { hitk_n++; return g_hit_k; }
static float t_hit(void *t, void *src, long k, DamageArg d) { hit_n++; hit_amount = d.amount; return g_hit_k; }
static void t_knock(void *t, void *src, float k) { knock_n++; knock_k = k; }
static void *pl_vt[2 + 30];

long TObjEneDD_ST_check_target_or_retarget(void *o, float r) {
    ((Gib *)o)->target_ent = g_find ? (Ent *)&pl[0] : 0;
    return g_find;
}
long TObjEneDD_ST_find_nearest_target(void *o, float r) { return TObjEneDD_ST_check_target_or_retarget(o, r); }
void TObjEneDD_ST_clear_target(void *o) { ((Gib *)o)->target_ent = 0; }
void TObjEneDD_ST_target_point_from_target(void *o) {
    Gib *e = (Gib *)o;
    if (e->target_ent)
        e->target_pt = e->target_ent->pos;
}
void TObjEneDD_ST_update_target_direction(void *o) {
    Gib *e = (Gib *)o;
    Vec3f d = e->target_pt;
    d.x -= e->pos.x;
    d.y = 0.0f;
    d.z -= e->pos.z;
    float l = sq(d.x * d.x + d.z * d.z);
    e->target_dist = l;
    if (l > 0.0f) {
        d.x /= l;
        d.z /= l;
    }
    e->target_dir = d;
}
long TObjEneDD_ST_check_target_visible(void *o) { return g_visible; }
long TObjEneDD_ST_check_target_visible_or_any(void *o) { return g_visible; }
long entity_is_alive(void *o) { return o != 0; }
long enemy_is_blocked_for(void *o, long n) { return g_blocked; }
void *enemy_probe_obstacle_ahead(void *o, float x, float z, float k) { return 0; }
float entity_rand_float(void *o) { return g_rand; }
float entity_rand_range(void *o, float lo, float hi) { return lo + g_rand * (hi - lo); }
float vec3_normalize_xz(Vec3f *v) {
    float l = sq(v->x * v->x + v->z * v->z);
    if (l > 0.0f) {
        v->x /= l;
        v->z /= l;
    }
    v->y = 0.0f;
    return l;
}
long vec_cross_y_is_negative(Vec3f *a, Vec3f *b) { return 0; }
static CsnHit csn_hit;
static Vec3f csn_pt;
CsnHit *csnVector(Vec3f *a, Vec3f *b, long m) { return 0; }
static long csn_bad;                              // tampon de cellules ni vide ni rempli par le jeu (phase 230)
#define CSN_MARK 0x8CC5C500L
CsnHit *csnVectorUnder(Vec3f *p, void *cells, long m) {
    long *b = (long *)cells;
    if (b[0] != 0 && b[0] != CSN_MARK)
        csn_bad++;
    for (long i = 0; i < 15; i++)                     // le jeu écrit jusqu'à 15 cellules puis 0
        b[i] = CSN_MARK;
    b[15] = 0;
    csn_hit.point = &csn_pt;
    return g_floor ? &csn_hit : 0;
}
float chord_to_radius(long a, float l) { return 10.0f; }
long angle_diff_s16(long a, long b) { return (short)(b - a); }
long angle_diff_abs(long a, long b) { long d = (short)(b - a); return d < 0 ? -d : d; }
long angle_midpoint(long a, long b) { return (a + b) / 2; }
long angle_approach(long c, long t, long s) {
    long d = (short)(t - c);
    if (d > s)
        return c + s;
    if (d < -s)
        return c - s;
    return t;
}
float floorf(float x) { long i = (long)x; return (float)(x < (float)i ? i - 1 : i); }
float atan2f(float y, float x) { return 0.0f; }
float njSin(long a) { return 0.0f; }
float njCos(long a) { return 1.0f; }
float njInvertSqrt(float x) { float r = sq(x); return r > 0.0f ? 1.0f / r : 0.0f; }
float njSqrt(float x) { return sq(x); }
long is_ultimate_difficulty(void) { return difficulty == 3; }
long is_edit_mode(void) { return 0; }
long is_online_game(void) { return 0; }
long entity_try_set_destination(void *o, Vec3f p) { ((Gib *)o)->dest = p; return g_dest; }
long entity_turn_toward_direction(void *o, long s, Vec3f *d) { return g_turn; }
long entity_turn_toward_destination(void *o, long s) { return g_turn; }
void entity_set_xz_velocity_toward(void *o, Vec3f a, Vec3f b, float s) { vel_n++; vel_speed = s; }
float vec3_dist_sq_xz(Vec3f *a, Vec3f *b) {
    float x = a->x - b->x, z = a->z - b->z;
    return x * x + z * z;
}
float entity_distance_to_entity(void *a, void *b, Vec3f *d) {
    Ent *x = (Ent *)a, *y = (Ent *)b;
    d->x = y->pos.x - x->pos.x;
    d->y = 0.0f;
    d->z = y->pos.z - x->pos.z;
    return d->x * d->x + d->z * d->z;
}
float entity_distance_to_player_id(void *a, long i, Vec3f *d) { return entity_distance_to_entity(a, entity_list[i], d); }
long entity_is_view_blocked(void *o, Vec3f *p) { return 0; }
Ent *get_player_by_id(unsigned long id) { return id < 2 ? (Ent *)&pl[id] : 0; }
Ent *get_enemy_by_id(unsigned short id) { return 0; }
void entity_collide_with_players(void *o) {
    Colli *c = (Colli *)o;
    if (c->vt == colli_vt && g_colli_hit) {
        c->spheres->flags |= 0x100000;
        collision_hit_list[0] = (Ent *)&pl[0];
        collision_hit_list[1] = 0;
    }
}
void collision_hit_list_clear(void) { collision_hit_list[0] = 0; }
long TObjAction_update_paralysis(void *o) { return g_para; }
long TObjAction_update_freeze(void *o) { return g_para; }
void TParticleCtrl_spawn_once(Vec3f *p, long k) {
    if (k == 0xF3)
        part_f3++;
    if (k == 0xB9)
        part_b9++;
}
void TParticleCtrl_spawn_once_rot(Vec3f *p, Vec3i *r, long k) { if (k == 0xCC) part_cc++; }
void snd_play_se_at_pos(long id, Vec3f *p, long a, long b) {
    if (id >= 0x30050 && id < 0x30070)
        snd[id - 0x30050]++;
    if (id == 0x2000B)
        snd_megid++;
    if (id == 0x20008)
        snd_zonde++;
}
void TTecFoie_create(void *s, Vec3f *p, long a, long l) { tec_foie++; }
void TTecFoie_create_cast(void *s, Vec3f *p, Vec3f *t, long l) { tec_foie_cast++; }
void TTecGiBarta_create(void *s, Vec3f *p, long a, long l) { tec_barta++; }
void TTecGiZonde_create(void *s, Vec3f *p, TechTargets *t, long l) {
    tec_gizonde++;
    zonde_count = t->count;
    zonde_id = t->slots[0].id;
}
void TTecMegid_create(void *s, Vec3f *p, long a, long l) { tec_megid++; }
void TTecMegid_create_cast(void *s, Vec3f *p, Vec3f *t, long l) { tec_megid_cast++; }
void *TTecZondeEff_ctor2(void *o, void *pa, Vec3f *p, Vec3f *d, long s, long n, float a, float b) { tec_zondeeff++; return o; }
void TDeadSpot_create(Vec3f *p, long a) { deadspot_kind = a; }
void TDeadSpot_create_type2_medium(Vec3f *p, long a) { deadspot2_kind = a; }
void enemy_death_effect_e4_on_floor(Vec3f *p, long a) { death_fx = a; }
void enemy_award_exp_and_request_drop(void *o) { award_n++; }
void entity_send_set_entry_cleared(void *o) { cleared_n++; }
void camera_quake(long n) { quake_n++; }
void njAddVector(Vec3f *a, Vec3f *b) { a->x += b->x; a->y += b->y; a->z += b->z; }
void njSubVector(Vec3f *a, Vec3f *b) { a->x -= b->x; a->y -= b->y; a->z -= b->z; }
void njCalcVector(void *m, Vec3f *v, Vec3f *out) { *out = *v; }
long camera_fade_check(Fade *f, Vec3f *p) { return 0; }

// ---- essais ------------------------------------------------------------------------------------
void ext154a_gibbon_load_assets(void);
void ext154a_gibbles_load_assets(void);
void *ext154a_gibbon_create(void *rec);
void *ext154a_gibbles_create(void *rec);
static unsigned long bp_tab[4 * 5 * BP_WORDS];
extern const unsigned long *const ext154a_bp_table = 0;

static unsigned long *res;
static long nres;
static void check(long id, long ok) { res[nres++] = (unsigned long)(id << 1 | (ok ? 1 : 0)); }
static long streq(const char *a, const char *b) {
    for (long i = 0;; i++) {
        if (a[i] != b[i])
            return 0;
        if (!a[i])
            return 1;
    }
}
struct Desc { const char *file; const char *const *models; const char *const *motions; short nm, nmo; };
#define OFF(T, f) ((long)&((T *)0)->f)
#define RUN(e) ((Fn)(e)->vt[2 + 1])(e)
static void run_n(void *e, long n) {
    for (long i = 0; i < n; i++) {
        frame_counter++;
        RUN((Gib *)e);
    }
}
static void run_until(Gib *e, long phase, long max) {
    for (long i = 0; i < max && e->phase != phase; i++) {
        frame_counter++;
        RUN(e);
    }
}
static void place(Player *p, float x, float z) {
    p->pos.x = x;
    p->pos.y = 0.0f;
    p->pos.z = z;
    p->center = p->pos;
    p->center.y = 10.0f;
}

long selftest_main(unsigned long *out) {
    res = out;
    for (long i = 0; i < 2 + 112; i++)
        ext154a_wolf_vtable[i] = (void *)stub_generic;
    ext154a_wolf_vtable[2 + 25] = (void *)self_take_hit;
    ext154a_wolf_vtable[2 + 89] = (void *)cur_state;
    ext154a_wolf_vtable[2 + 91] = (void *)update_phase;
    for (long i = 0; i < 2 + 89; i++)
        ext154a_saver_vtable[i] = (void *)stub_generic;
    ext154a_saver_vtable[2 + 20] = (void *)one;
    ext154a_saver_vtable[2 + 88] = (void *)init_rec;
    for (long i = 0; i < 2 + 4; i++)
        colli_vt[i] = (void *)stub_generic;
    for (long i = 0; i < 2 + 30; i++)
        pl_vt[i] = (void *)stub_generic;
    pl_vt[2 + 22] = (void *)t_can_hit;
    pl_vt[2 + 24] = (void *)t_hitk;
    pl_vt[2 + 25] = (void *)t_hit;
    pl_vt[2 + 27] = (void *)t_knock;
    for (long i = 0; i < 2; i++) {
        pl[i].vt = pl_vt;
        pl[i].entity_id = (unsigned short)i;
        pl[i].floor = 0x12;
        pl[i].spheres = &pl_sphere;
        entity_list[i] = (Ent *)&pl[i];
    }
    pl_sphere.radius = 5.0f;

    // 1. disposition (déplacements DC de TObjEnemy, TObjEneDD_ST, champs propres)
    check(1, sizeof(Gib) == 0x520 && sizeof(Gbl) == 0x410 && OFF(Gib, phase) == 0x30A && OFF(Gib, center) == 0x324
             && OFF(Gib, target_ent) == 0x3AC && OFF(Gib, target_dist) == 0x3C8 && OFF(Gib, node) == 0x3DC
             && OFF(Gib, near_target) == 0x51C && OFF(Gbl, gflags) == 0x390 && OFF(Gbl, cam_fade) == 0x3F4
             && OFF(Gib, drop_rt_index) == 0x38C && OFF(Gib, entry_param6) == 0x384 && OFF(Gib, motion_frame) == 0xF8);

    // 2. chargement sans table GC : fiches DC (loup 2/3, Delsaber 82/87/89/88/81/81)
    ext154a_gibbon_load_assets();
    ext154a_gibbles_load_assets();
    const Desc *d0 = (const Desc *)bml_desc[0], *d1 = (const Desc *)bml_desc[1];
    check(2, bml_n == 2 && bml_flags == 1 && streq(d0->file, "zone154a_gibon.bml") && d0->nm == 2 && d0->nmo == 9
             && streq(d0->models[1], "gibonb_gibon.nj") && streq(d0->motions[8], "walk_gibon.njm")
             && streq(d1->file, "zone154a_gibb.bml") && d1->nm == 1 && d1->nmo == 10
             && streq(d1->motions[7], "punch_gibb_body.njm"));
    check(3, bp_n == 12 && bp_idx[0] == 2 && bp_idx[1] == 2 && bp_idx[2] == 2 && bp_idx[3] == 3 && bp_idx[5] == 3
             && bp_idx[6] == 82 && bp_idx[7] == 87 && bp_idx[8] == 89 && bp_idx[9] == 88 && bp_idx[10] == 81
             && bp_idx[11] == 81);
    check(4, mpt_n == 2 && mpt_nodes[0] == (0x1F << 8 | 0x35) && mpt_nodes[1] == (0x1F << 8 | 0x35)
             && mpt_max[0] == 19.0f && mpt_max[1] == 26.0f);

    // table GC factice : fiche (hauteur 20), attaques (portée 30, puissance 100 * rang + difficulté), mouvement
    for (long d = 0; d < 4; d++)
        for (long k = 0; k < 5; k++) {
            unsigned long *w = &bp_tab[(d * 5 + k) * BP_WORDS];
            ((CharStats *)w)->height = 20.0f;
            ((CharStats *)w)->tech_level = 5;
            BpAttack *a = (BpAttack *)(w + BP_ATTACK);
            a->power = (short)(100 * k + d);
            a->range = 30.0f;
            a->half_angle = 0x2000;
            float *m = (float *)(w + BP_MOVE);
            m[0] = 0.7f;
            m[1] = 7.0f;
            m[2] = 0.8f;
            m[3] = 0.3f;
        }
    *(const unsigned long **)&ext154a_bp_table = bp_tab;
    bp_n = 0;
    ext154a_gibbon_load_assets();
    ext154a_gibbles_load_assets();
    check(5, bp_n == 0 && mpt_n == 4);

    // 3. création : Ul (groupe 2, apparition sur place) et Zol (même groupe, saut)
    Rec ru = { { 0.0f, 0.0f, 0.0f }, 0, 2.7f, 0.5f, 0.1f, 0.2f, 0.05f, 0 };
    Rec rz = { { 100.0f, 0.0f, 0.0f }, 0, 2.0f, 2.0f, 0.0f, 0.0f, 0.0f, 1 };
    Gib *u = (Gib *)ext154a_gibbon_create(&ru);
    Gib *z = (Gib *)ext154a_gibbon_create(&rz);
    check(6, u && u->size == 0x520 && !u->is_leader && u->group == 2 && u->spot_appear == 1 && u->model == objs[0]
             && u->drop_rt_index == 0x3B && u->stats == (CharStats *)&bp_tab[(1 * 5 + 0) * BP_WORDS]
             && u->bp_attack == (BpAttack *)&bp_tab[(1 * 5 + 0) * BP_WORDS + BP_ATTACK] && u->wall_margin == 15.0f
             && u->backjump_chance > 0.499f && u->backjump_chance < 0.501f && u->backfoie_chance > 0.349f
             && u->backfoie_chance < 0.351f && u->phase == 0 && u->attack_colli && u->attack_colli->spheres->radius == 6.0f
             && u->spheres->radius == 8.0f && u->center.y == 10.0f);
    check(7, z && z->is_leader == 1 && z->spot_appear == 0 && z->model == objs[1] && z->texlist == objmem[1]
             && z->drop_rt_index == 0x3C && z->stats == (CharStats *)&bp_tab[(1 * 5 + 1) * BP_WORDS] && z->spheres->radius == 12.0f
             && streq(((const char *(*)(void *))z->vt[2 + 13])(z), "Zol Gibbon")
             && streq(((const char *(*)(void *))u->vt[2 + 13])(u), "Ul Gibbon"));
    check(8, u->vt[2 + 93] != (void *)stub_generic && u->vt[2 + 94] != (void *)stub_generic
             && u->vt[2 + 95] == (void *)stub_generic && u->vt[2 + 91] == (void *)update_phase
             && u->vt[2 + 70] != u->vt[2 + 71] && u->vt == z->vt);

    // 4. départ : le membre prend l'id du chef et son centre, puis apparaît sur place ; le chef saute
    run_n(u, 2);
    run_n(z, 2);
    check(9, u->phase == 2 && u->leader_id == z->entity_id && u->group_home.x == 100.0f && fade_started == 1
             && emerge_calls == 1 && z->phase == 1 && z->pos.z < -96.0f && z->pos.z > -97.0f);
    g_find = 0;
    run_n(u, 1);
    run_until(z, 3, 60);
    check(10, u->phase == 3 && u->motion_index == 4 && z->phase == 3 && snd[5] >= 1 && snd[6] >= 1 && snd[0] >= 1);

    // 5. repos -> attente (réveil) -> cri -> errance
    u->gflags |= 1;
    run_n(u, 1);
    long p5 = u->phase, c5 = u->c0;
    run_until(u, 6, 20);
    long p6 = u->phase;
    run_until(u, 8, 80);
    check(11, p5 == 5 && c5 == 9 && p6 == 6 && u->phase == 8 && snd[2] >= 1 && u->target_speed == 0.3f && u->f0 == 12.0f);

    // 6. errance : joueur à moins de 150 -> course (tirage 0) ; recul puis reprise de la course
    g_find = 1;
    g_visible = 1;
    place(&pl[0], 50.0f, 0.0f);
    g_rand = 0.0f;
    run_n(u, 2);
    check(12, u->phase == 9 && u->run_accum < 1.0f && u->near_target == 1 && u->resume_phase == 9);
    u->prev_hp = u->current_hp;
    long h0 = snd[3];
    ((Fn)u->vt[2 + 70])(u);
    long p16 = u->phase;
    run_until(u, 9, 60);
    check(13, p16 == 16 && u->phase == 9 && snd[3] == h0 + 1);

    // 7. tour de la cible : joueur à 20 -> saut arrière (chance 0.5) puis sort (chance 0.35)
    TObjEnemy_set_phase(u, 11);
    u->c0 = 46;
    place(&pl[0], 20.0f, 0.0f);
    run_n(u, 1);
    check(14, u->phase == 19 && u->target_dist == 60.0f && u->current_speed > 1.81f && u->current_speed < 1.82f);
    run_until(u, 20, 60);
    long p20 = u->phase;
    g_turn = 0;
    run_until(u, 8, 80);
    check(15, p20 == 20 && u->phase == 8 && tec_foie_cast == 1 && part_cc == 1 && tec_barta == 0);

    // 8. sorts en Ultimate : chef Megid visé, membre Gizonde sur la cible
    difficulty = 3;
    z->target_ent = (Ent *)&pl[0];
    TObjEnemy_set_phase(z, 20);
    run_until(z, 8, 80);
    TObjEnemy_set_phase(u, 20);
    run_until(u, 8, 80);
    check(16, tec_megid_cast == 1 && snd_megid == 1 && tec_gizonde == 1 && zonde_count == 1 && zonde_id == 0
             && snd_zonde == 1);
    difficulty = 1;

    // 9. saut d'attaque : coup à l'image 22 (coup + projection 7), puis bond d'esquive
    TObjEnemy_set_phase(u, 12);
    long hk = hitk_n, kn = knock_n;
    run_until(u, 14, 60);
    check(17, u->phase == 14 && hitk_n == hk + 1 && knock_n == kn + 1 && knock_k == 7.0f && u->near_target == 1);

    // 10. mort du chef : rage du membre (20 images), tache au sol 50, disparition
    z->killer_id = 0;
    ((Fn)z->vt[2 + 71])(z);
    check(18, z->phase == 17 && u->rage_timer == 20 && u->rage_killer == 0 && snd[4] == 1);
    run_until(z, 18, 400);
    run_n(z, 1);
    check(19, z->phase == 18 && deadspot_kind == 50 && death_fx == 70 && (z->flags & 1));
    g_find = 0;
    g_frames = 60;
    TObjEnemy_set_phase(u, 3);
    run_until(u, 15, 30);
    long p15 = u->phase;
    run_n(u, 45);
    check(20, p15 == 15 && self_hit_n == 2 && self_hit_kinds[0] == 10 && self_hit_kinds[1] == 9 && snd[1] >= 1);

    // 11. rendu (sans plantage), membre mort : tache moyenne
    ((Fn)u->vt[2 + 2])(u);
    ((Fn)z->vt[2 + 2])(z);
    ((Fn)u->vt[2 + 71])(u);
    run_until(u, 18, 400);
    check(21, u->phase == 18 && deadspot2_kind == 50);

    // ---- Gibbles ----
    Rec rg = { { 0.0f, 0.0f, 0.0f }, 0, 50.0f, 3.7f, 0.4f, 0.6f, 0.0f, 5 };
    Gbl *g = (Gbl *)ext154a_gibbles_create(&rg);
    check(22, g && g->size == 0x410 && g->gauge == 150 && g->gauge_max == 150 && g->mask_bit == 3 && g->target_mask == 8
             && g->jump_chance == 0.4f && g->flinch_jump_chance == 0.6f && g->entry_param6 == 0 && g->drop_rt_index == 0x3D
             && g->gflags == 1 && g->phase == 0 && g->colli_hand && g->colli_hand->spheres->radius == 15.0f
             && g->stats == (CharStats *)&bp_tab[(1 * 5 + 2) * BP_WORDS]
             && g->bp_attack == (BpAttack *)&bp_tab[(1 * 5 + 2) * BP_WORDS + BP_ATTACK]
             && (g->entity_flags & 0x6040000) == 0x6040000 && fade_hidden == 1 && g->center.y == 15.0f
             && g->spheres->y == 15.0f && g->stun_state == 0x101);
    check(23, ((Vec3f * (*)(void *)) g->vt[2 + 10])(g) == &g->center
             && streq(((const char *(*)(void *))g->vt[2 + 13])(g), "Gibbles")
             && g->vt[2 + 20] == (void *)one && g->vt[2 + 40] != (void *)stub_generic);

    // 12. attente puis apparition (chute, onde à l'atterrissage)
    num_players = 1;
    place(&pl[0], 0.0f, 20.0f);
    g->target = (Ent *)&pl[0];
    g->target_id = 0;
    ((Fn)g->vt[2 + 67])(g);
    long q1 = g->phase;
    run_n(g, 3);
    ((Fn)g->vt[2 + 67])(g);
    long q2 = g->phase;
    long hn = hit_n;
    g_frames = 30;
    run_n(g, 2);
    float y0 = g->yoff;
    run_n(g, 100);
    check(24, q1 == 1 && q2 == 2 && y0 < 100.0f && y0 > 95.0f && hit_n == hn + 1 && hit_amount == 401.0f
             && (pl[0].entity_flags & 0x600) && quake_n == 1 && snd[10] == 1 && (g->gflags & 4) && g->yoff == 0.0f);
    ((Fn)g->vt[2 + 67])(g);
    check(25, g->phase == 3 && g->motion_index == 1);

    // 13. portée et choix de l'attaque
    g->gflags = 4;
    long r0 = ((FnL)g->vt[2 + 39])(g);
    long i0 = g->attack_index;
    g->gflags = 4 | 0x10;
    long r1 = ((FnL)g->vt[2 + 39])(g);
    long i1 = g->attack_index;
    g->gflags = 4 | 8;
    long r2 = ((FnL)g->vt[2 + 39])(g);
    long i2 = g->attack_index;
    place(&pl[0], 0.0f, 300.0f);
    g->gflags = 4;
    long r3 = ((FnL)g->vt[2 + 39])(g);
    place(&pl[0], 0.0f, 20.0f);
    check(26, r0 && i0 == 0 && r1 && i1 == 1 && r2 && i2 == 2 && !r3);
    g->gflags = 4;
    g->attack_index = 1;
    ((Fn)g->vt[2 + 68])(g);
    long a1 = g->phase, m1 = g->motion_index;
    g->attack_index = 2;
    ((Fn)g->vt[2 + 68])(g);
    long a2 = g->phase, m2 = g->motion_index;
    g->attack_index = 0;
    ((Fn)g->vt[2 + 68])(g);
    check(27, a1 == 6 && m1 == 4 && a2 == 5 && m2 == 3 && g->phase == 4 && g->phase_step == 1 && g->motion_index == 2
             && g->bp_attack == (BpAttack *)&bp_tab[(1 * 5 + 2) * BP_WORDS + BP_ATTACK] && (g->entity_flags & 0x200000));

    // 14. trois coups : sons, ondes au sol (puissance de l'attaque 0), coups de la main, attente de 7
    g_colli_hit = 1;
    long s8 = snd[8], hn2 = hit_n, hk2 = hitk_n;
    g_frames = 50;
    for (long i = 0; i < 200 && g->phase_step != 7; i++)
        run_n(g, 1);
    long st = g->phase_step;
    run_n(g, 8);
    check(28, st == 7 && snd[8] == s8 + 3 && hit_n == hn2 + 3 && hit_amount == 201.0f && hitk_n > hk2 && part_f3 >= 3
             && g->phase_step == 0 && !(g->gflags & 0x100) && csn_bad == 0);

    // 15. garde : joueur de face qui attaque -> jauge 150 - 0.2 * (300 + 400) = 10, puis vide
    pl[0].action_flags = 0xE0;
    pl[0].atp_min = 300;
    pl[0].atp_max = 400;
    pl[0].angle_y = 0;
    long w = ((FnL)g->vt[2 + 40])(g);
    ((Fn)g->vt[2 + 69])(g);
    long gp = g->phase;
    run_n(g, 1);
    long gauge1 = g->gauge;
    g->gflags &= ~0x20;
    g->phase_step = 0;
    run_n(g, 1);
    check(29, w && g->guard_attacker == (Ent *)&pl[0] && gp == 7 && g->motion_index == 7 && gauge1 == 10
             && g->gauge == 0 && (g->gflags & 8) && snd[9] == 2);
    pl[0].action_flags = 0;

    // 16. coup reçu pendant une attaque : pas de recul ; sinon recul puis saut (chance 0.6)
    g->gflags = 4 | 0x100;
    g->phase = 4;
    ((Fn)g->vt[2 + 70])(g);
    long nr = g->phase;
    g->gflags = 4;
    ((Fn)g->vt[2 + 70])(g);
    long fl = g->phase;
    g_rand = 0.1f;
    g_frames = 20;
    run_until((Gib *)g, 6, 60);
    check(30, nr == 4 && fl == 8 && g->phase == 6 && (g->gflags & 0x90) == 0x90);

    // 17. saut : attente 0, élan vers la cible, chute, atterrissage (onde, motion 6), retour en poursuite
    place(&pl[0], 0.0f, 100.0f);
    long vn = vel_n, s11 = snd[11];
    run_n(g, 2);
    long j1 = g->phase_step;
    float ys = g->yspeed;
    run_until((Gib *)g, 3, 200);
    check(31, j1 == 1 && ys == 12.5f && vel_n == vn + 1 && vel_speed > 2.28f && vel_speed < 2.29f && snd[11] == s11 + 1
             && g->phase == 3 && g->motion_index == 1 && !(g->gflags & 0x100) && g->yoff == 0.0f);

    // 18. recherche : classe préférée (bit 3) à 50, autre joueur à 40 -> préférée ; à 20 -> la plus proche
    num_players = 2;
    place(&pl[0], 0.0f, 50.0f);
    pl[0].char_flags = 8;
    place(&pl[1], 0.0f, 40.0f);
    pl[1].char_flags = 1;
    g->gflags = 4;
    ((Fn)g->vt[2 + 37])(g);
    long t0 = g->target_id;
    place(&pl[1], 0.0f, 20.0f);
    ((Fn)g->vt[2 + 37])(g);
    check(32, t0 == 0 && g->target_id == 1 && g->target == (Ent *)&pl[1]);
    num_players = 1;
    g->target = (Ent *)&pl[0];
    g->target_id = 0;

    // 19. paralysie pendant l'attente : réveil en poursuite
    g->phase = 1;
    g_para = 1;
    long pr = ((FnL)g->vt[2 + 45])(g);
    g_para = 0;
    check(33, pr == 1 && g->phase == 3 && (g->gflags & 4) && g->motion_index == 1);

    // 20. sans cible : errance ; caché et visible : disparition (saut, fondu), retour au départ
    ((Fn)g->vt[2 + 66])(g);
    long wd = g->phase;
    g->phase = 0;
    g_fade_vis = 1;
    ((Fn)g->vt[2 + 66])(g);
    long vd = g->phase;
    g->pos.x = 30.0f;
    long sh = fade_shown;
    run_n(g, 25);
    check(34, wd == 11 && vd == 10 && fade_shown == sh + 1 && g->pos.x == 0.0f && (g->gflags & 0xFFFF) == 1);
    ((Fn)g->vt[2 + 2])(g);

    // 21. mort : expérience, tache au sol 10, enfoncement de 25, destruction
    long an = award_n;
    ((Fn)g->vt[2 + 71])(g);
    long dp = g->phase;
    run_n(g, 320);
    check(35, dp == 9 && award_n == an + 1 && cleared_n == 1 && deadspot_kind == 10 && snd[14] == 1 && (g->flags & 1));
    return nres;
}

}
