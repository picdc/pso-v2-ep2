// Phase 145 (docs/250-ennemi-ep2-1.md) : essai de dolmolm.cpp sous qemu-sh4, sans le jeu.
// tools/enemy145.py --selftest compile ce fichier et dolmolm.cpp avec mwshc, les lie à 0x10001000 et lance
// le tout sous qemu-sh4 (mode utilisateur). Les fonctions du jeu sont remplacées par des bouchons : ceux de
// ce fichier enregistrent leurs arguments ; les autres (nom absent d'ici) renvoient 0.
// Ce qui est essayé : chargement (descripteur du BML, tables de points, BattleParam, vtable), création
// (variantes, champs, slots), IA (slots 66..68), tirage du recul après l'attaque, recul (phase 10),
// danse et retenue du joueur (phase 11), apparition (slot 89), effet de mort (slot 92).
// Pas dans le manifeste : ce n'est pas une source de l'extension.
// @flags -O4
#include "include/enemy145.h"

extern "C" {

// ---- état des bouchons -------------------------------------------------------------------------
static char pool[0x8000];
static unsigned long pool_used;
static float g_rand;
static long g_turn;
static long g_blocked;
static long hold_calls, hold_frames;
static float hold_radius;
static long vel_calls, vel_angle;
static float vel_speed;
static long fill_calls, fill_first[4], fill_last[4];
static long bp_idx[8], bp_n;
static const void *bml_desc;
static long bml_flags;
static long fade_hidden, fade_started, emerge_calls, dead_calls, dead_kind, deadspot_kind;

unsigned long current_floor = 0x10;
unsigned long difficulty = 1;
float _nj_unit_matrix_[16];
unsigned long _nj_control_3d_flag_, _nj_constant_attr_and_, _nj_constant_attr_or_;
unsigned long saved_nj_control_3d_flag, saved_nj_constant_attr_and, saved_nj_constant_attr_or;
void *tl_04;
struct THeap { long f; };
THeap heap0;
THeap *obj_heap = &heap0;

static Obj player;
static NjObject objs[2];
static BmlEntry entries[2];
static MotionEntry motions[9];
static BinModel model;
static char stats0[0x40];
static BpAttack attack0;
static char resist0[0x40];
static char fake_trace[0x40];
static unsigned long move_tab[4 * 2 * 12];
extern const unsigned long *const ext145_move_table = move_tab;   // extern : liaison externe malgré const

void stub_generic(void) {}

static void *bump(unsigned long n) {
    void *p = pool + pool_used;
    pool_used += (n + 31) & ~31;
    for (unsigned long i = 0; i < n; i++)
        ((char *)p)[i] = 0;
    return p;
}

void *THeap_heap_alloc(THeap *h, unsigned long n) { return bump(n); }
void *syMalloc_wrap(unsigned long n) { return bump(n); }
void *TObjControl_ctor(void *c, void *parent) { return c; }
void *TObjEnePackBase_ctor(void *o, void *parent) {
    Dolm *e = (Dolm *)o;
    e->sink_limit = -20.0f;
    e->return_step = 0.8f;
    return o;
}

// fondu : slot 3 cacher, 5 apparaître (fini), 8 visible
static void fade_hide(Fade *f) { fade_hidden++; f->level = 0.0f; }
static long fade_in(Fade *f) { return 1; }
static long fade_visible(Fade *f) { return 1; }
static void *fade_vt[2 + 9] = { 0, 0, (void *)stub_generic, (void *)stub_generic, (void *)stub_generic,
    (void *)fade_hide, (void *)stub_generic, (void *)fade_in, (void *)stub_generic, (void *)stub_generic,
    (void *)fade_visible };
void *TMaterialFadeAdditive_ctor(Fade *f) { f->vt = fade_vt; return f; }
void *TMaterialFadeAdditive_dtor(Fade *f, short del) { return f; }
void enemy_fade_start_appear(Fade *f) { fade_started++; }
void enemy_play_emerge_effect(Vec3f *p) { emerge_calls++; }

void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c) {
    BinModel *bm = (BinModel *)m;
    bml_desc = desc;
    bml_flags = flags;
    for (long i = 0; i < 2; i++) {
        entries[i].object = &objs[i];
        entries[i].texlist = &objs[i];
    }
    for (long i = 0; i < 9; i++)
        motions[i].motion = &motions[i];
    bm->entry = entries;
    bm->motion = motions;
}
void *mpt_init(void *t, float a, float b, float step, long channels) {
    if (a == 0.0f && b == 20.0f && step == 0.8f && channels == 2)
        ((long *)t)[0] = 0x4D50;                 // paramètres attendus
    return t;
}
void mpt_fill_nodes(void *t, NjObject *o, void *motion, long first, long last) {
    if (fill_calls < 4) {
        fill_first[fill_calls] = first;
        fill_last[fill_calls] = last;
    }
    fill_calls++;
}
void *battle_param_get_stats(long k) { bp_idx[bp_n++ & 7] = k; return stats0; }
void *battle_param_get_attack_data(long k) { bp_idx[bp_n++ & 7] = k; return &attack0; }
void *battle_param_get_resist_data(long k) { bp_idx[bp_n++ & 7] = k; return resist0; }
void TObjEnemy_set_battle_params(void *o, void *s, void *a, void *r) {
    Dolm *e = (Dolm *)o;
    e->current_hp = 100;
    e->bp_attack = (BpAttack *)a;
    e->stats = (CharStats *)s;
}
void entity_alloc_collision_spheres(void *o, Sphere *s, long n) { ((Dolm *)o)->spheres = s; }
Obj *TAttackTrace_Polygon_create(unsigned long c1, unsigned long c2) { return (Obj *)fake_trace; }
float entity_rand_float(void *e) { return g_rand; }
Obj *get_player_by_id(unsigned long id) { return id == 0 ? &player : 0; }
Obj *get_enemy_by_id(unsigned long id) { return 0; }
float vec3_dist_sq_xz(Vec3f *a, Vec3f *b) {
    float x = a->x - b->x, z = a->z - b->z;
    return x * x + z * z;
}
float fabsf(float x) { return x < 0.0f ? -x : x; }
float atan2f(float y, float x) { return 0.0f; }
long angle_diff_abs(long a, long b) { long d = (a - b) & 0xFFFF; return d > 0x8000 ? 0x10000 - d : d; }
long entity_turn_toward_direction(void *e, long speed, Vec3f *v) { return g_turn; }
long player_send_impose_hold(Obj *p, Vec3f *pos, long frames, float r) {
    hold_calls++;
    hold_frames = frames;
    hold_radius = r;
    return 1;
}
void entity_set_velocity_from_angle(void *e, float speed, long angle) {
    vel_calls++;
    vel_speed = speed;
    vel_angle = angle;
}
long entity_is_view_blocked(void *e, Vec3f *p) { return g_blocked; }
long entity_test_collision_flags(void *e, long i, unsigned long f) { return 0; }
long is_edit_mode(void) { return 0; }
void njCalcVector(void *m, Vec3f *v, Vec3f *out) { *out = *v; }
void njAddVector(Vec3f *a, Vec3f *b) { a->x += b->x; a->y += b->y; a->z += b->z; }
void njSubVector(Vec3f *a, Vec3f *b) { a->x -= b->x; a->y -= b->y; a->z -= b->z; }
void enemy_death_effect_e5_on_floor(Vec3f *p, long a) { dead_calls++; dead_kind = a; }
void TDeadSpot_create_type1_medium(Vec3f *p, long a) { deadspot_kind = a; }
// attaque DC (8C0E4DD8), étape 2 seulement
void pb_update_attack(void *o) {
    Dolm *e = (Dolm *)o;
    if (e->phase_step == 2) {
        e->phase_timer--;
        if (e->phase_timer < 0) {
            e->game_flags &= ~0x200000;
            e->phase_timer = 0;
        }
    }
}

// vtable de TObjEneBeast : slot 20 is_my_update_frame (1), slot 88 init_from_record, le reste vide
struct Rec { float x, y, z; long param6; float param3, param4; };
static void init_from_record(void *o, void *r) {
    Dolm *e = (Dolm *)o;
    Rec *rec = (Rec *)r;
    e->pos.x = rec->x;
    e->pos.y = rec->y;
    e->pos.z = rec->z;
    e->entry_param6 = rec->param6;
    e->entry_param3 = rec->param3;
    e->entry_param4 = rec->param4;
}
static long one(void *o, long n) { return 1; }
void *TObjEneBeast_vtable[2 + 99];

// ---- essais ------------------------------------------------------------------------------------
void *ext145_dolm_create(void *rec);
void ext145_dolm_load_assets(void);
extern void *ext145_create_ship[];
extern void *ext145_assets_ship[];

static unsigned long *res;
static long nres;
static void check(long id, long ok) { res[nres++] = (unsigned long)(id << 1 | (ok ? 1 : 0)); }

long selftest_main(unsigned long *out) {
    res = out;
    for (long i = 0; i < 2 + 99; i++)
        TObjEneBeast_vtable[i] = (void *)stub_generic;
    TObjEneBeast_vtable[2 + 20] = (void *)one;
    TObjEneBeast_vtable[2 + 88] = (void *)init_from_record;
    for (long d = 0; d < 4; d++)
        for (long k = 0; k < 2; k++) {
            float *m = (float *)&move_tab[(d * 2 + k) * 12];
            m[0] = 0.5f + d + k * 0.25f;     // pas
            m[1] = 0.6f;
            m[2] = 0.7f;
            m[3] = 0.8f;
            m[4] = 25.0f;                    // rayon de danse
            move_tab[(d * 2 + k) * 12 + 6] = 0x400;
            move_tab[(d * 2 + k) * 12 + 7] = 3 + k;
        }
    attack0.distance_x = 10.0f;

    // 1. chargement
    ext145_dolm_load_assets();
    const char *const *desc = (const char *const *)bml_desc;
    const char *name = desc ? desc[0] : 0;
    long name_ok = name != 0;
    const char *want = "zone145_dolm.bml";
    for (long i = 0; name_ok && (i == 0 || want[i - 1]); i++)
        name_ok = name[i] == want[i];
    check(1, name_ok && bml_flags == 1 && ((short *)bml_desc)[6] == 2 && ((short *)bml_desc)[7] == 9);
    check(2, fill_calls == 0 && bp_n == 6 && bp_idx[0] == 76 && bp_idx[1] == 79 && bp_idx[2] == 75
             && bp_idx[3] == 77 && bp_idx[4] == 80 && bp_idx[5] == 76);
    check(3, ((unsigned long *)ext145_create_ship)[6 * 4] == 0xDD && ext145_create_ship[6 * 4 + 1] == (void *)ext145_dolm_create
             && ((unsigned long *)ext145_create_ship)[7 * 4] == 0xFFFF
             && ext145_assets_ship[9 * 2] == (void *)ext145_dolm_load_assets && ext145_assets_ship[10 * 2] == 0);

    // 2. création : Dolmolm (param6 0) puis Dolmdarl (param6 1)
    Rec r0 = { 10.0f, 0.0f, 0.0f, 0, 0.1f, 0.2f };
    Dolm *e = (Dolm *)ext145_dolm_create(&r0);
    check(4, e && e->size == 0x400 && e->variant == 0 && e->entry_param6 == 0 && e->drop_rt_index == 0x40
             && e->model == &objs[0] && e->texlist == &objs[0]);
    check(5, e && e->vt[2 + 1] != (void *)stub_generic && e->vt[2 + 66] != (void *)stub_generic
             && e->vt[2 + 20] == (void *)one && e->vt[2 + 93] == (void *)stub_generic);
    check(6, e && e->motion_index == 1 && e->appear_pending == 1 && fade_hidden == 1 && e->center.y == 20.0f
             && e->spheres && e->spheres->radius == 8.0f && e->params->search_radius == 225.0f
             && (e->attribute_flags & 2) && (e->game_flags & 0x40000));
    check(7, e && e->back_chance > 0.399f && e->back_chance < 0.401f && e->grab_chance > 0.499f && e->grab_chance < 0.501f
             && e->move == (Move *)&move_tab[2 * 12] && e->move_step == 1.5f && e->motion_speed_alt == 0.8f);
    check(8, fill_calls == 2 && fill_first[0] == 0x1C && fill_last[0] == 0x1D && fill_first[1] == 0x14 && fill_last[1] == 0x15);
    Rec r1 = { 0.0f, 0.0f, 0.0f, 1, 0.0f, 0.0f };
    Dolm *f = (Dolm *)ext145_dolm_create(&r1);
    check(9, f && f->variant == 2 && f->entry_param6 == 1 && f->drop_rt_index == 0x41 && f->model == &objs[1]
             && f->params->search_radius == 300.0f && f->move == (Move *)&move_tab[3 * 12]);

    // 3. apparition (slot 89) : fondu lancé, puis fini, puis phase 1
    ((Fn)e->vt[2 + 89])(e);
    long s1 = e->phase_step;
    ((Fn)e->vt[2 + 89])(e);
    long s2 = e->phase_step, ap = e->appear_pending;
    ((Fn)e->vt[2 + 89])(e);
    check(10, s1 == 1 && fade_started == 1 && emerge_calls == 1 && s2 == 2 && ap == 0 && e->phase == 1);

    // 4. IA
    e->phase = 1;
    e->appear_pending = 0;
    ((Fn)e->vt[2 + 67])(e);
    check(11, e->phase == 3 && e->motion_index == 7);
    e->game_flags |= 0x1000;
    ((Fn)e->vt[2 + 67])(e);
    check(12, e->phase == 4 && e->motion_index == 5);
    e->game_flags &= ~0x1000;
    e->phase = 10;
    ((Fn)e->vt[2 + 66])(e);
    ((Fn)e->vt[2 + 67])(e);
    ((Fn)e->vt[2 + 68])(e);
    check(13, e->phase == 10);
    e->phase = 3;
    ((Fn)e->vt[2 + 66])(e);
    check(14, e->phase == 1 && e->motion_index == 1 && (e->game_flags & 0x04040000) == 0x04040000);
    // attaque : joueur à 15 (rayon 25), tirage sous la chance de danse -> phase 11
    player.pos.x = 10.0f;
    player.pos.y = 0.0f;
    player.pos.z = 15.0f;
    player.center = player.pos;
    player.center.y = 10.0f;
    player.floor = 0x10;
    player.entity_id = 0;
    e->target_id = 0;
    e->phase = 3;
    g_rand = 0.3f;
    ((Fn)e->vt[2 + 68])(e);
    check(15, e->phase == 11 && e->phase_step == 0 && (e->game_flags & 0x200000));
    // tirage au-dessus : attaque ordinaire, motion 4 (<= 0.5) ou 3
    e->phase = 3;
    g_rand = 0.9f;
    ((Fn)e->vt[2 + 68])(e);
    check(16, e->phase == 5 && e->phase_step == 1 && e->motion_index == 3);
    // joueur 30 plus haut : rien
    e->phase = 3;
    player.pos.y = 30.0f;
    ((Fn)e->vt[2 + 68])(e);
    check(17, e->phase == 3);
    player.pos.y = 0.0f;

    // 5. tâche : fin d'attaque, tirage du recul
    e->phase = 5;
    e->phase_step = 2;
    e->phase_timer = 1;
    g_rand = 0.1f;
    ((Fn)e->vt[2 + 1])(e);
    long p1 = e->phase;
    ((Fn)e->vt[2 + 1])(e);
    check(18, p1 == 5 && e->phase == 10 && e->phase_step == 0 && e->center.y == e->pos.y + 20.0f);
    e->phase = 5;
    e->phase_step = 2;
    e->phase_timer = 0;
    g_rand = 0.95f;
    ((Fn)e->vt[2 + 1])(e);
    check(19, e->phase == 5);

    // 6. recul : vitesse x2 puis pas de return_step * 4 à l'opposé de l'angle ; fin hors d'atteinte
    player.spheres = &((Sphere *)pool)[0];        // rayon 0 (pool remis à zéro par bump)
    player.sphere_count = 0;
    e->target = &player;
    e->phase = 10;
    e->phase_step = 0;
    e->motion_speed = 1.0f;
    e->angle_y = 0x1000;
    ((Fn)e->vt[2 + 1])(e);
    check(20, e->phase_step == 1 && e->motion_speed == 2.0f && e->back_dist == 0.0f);
    e->return_step = 1.0f;
    g_blocked = 0;
    ((Fn)e->vt[2 + 1])(e);
    check(21, vel_calls == 1 && vel_angle == 0x9000 && vel_speed == 4.0f && e->back_dist == 4.0f && e->phase_step == 1);
    for (long i = 0; i < 12 && e->phase == 10 && e->phase_step == 1; i++)
        ((Fn)e->vt[2 + 1])(e);
    check(22, e->phase_step == 2 && e->back_dist >= 50.0f);
    ((Fn)e->vt[2 + 1])(e);
    check(23, e->phase == 3 && e->motion_index == 2);
    g_blocked = 1;
    e->phase = 10;
    e->phase_step = 1;
    ((Fn)e->vt[2 + 1])(e);
    check(24, e->phase_step == 2);
    g_blocked = 0;

    // 7. danse : étape 1 (tourné) -> 3 (motion 12), retenue de hold_seconds * 30 images, rayon 0
    e->phase = 11;
    e->phase_step = 0;
    e->target_id = 0;
    e->angle_y = 0;
    player.player_flags = 0;
    ((Fn)e->vt[2 + 1])(e);
    long g0 = e->phase_step;
    g_turn = 0x100;
    ((Fn)e->vt[2 + 1])(e);
    long g1 = e->phase_step, m1 = e->motion_index;
    e->motion_flags = 4;
    ((Fn)e->vt[2 + 1])(e);
    check(25, g0 == 1 && g1 == 3 && m1 == 12 && hold_calls == 1 && hold_frames == 90 && hold_radius == 0.0f);
    player.player_flags = 1;                      // retenue reçue (sub6x2C_handler)
    e->motion_flags = 1;
    ((Fn)e->vt[2 + 1])(e);
    long g3 = e->phase_step;
    ((Fn)e->vt[2 + 1])(e);
    check(26, g3 == 2 && e->phase == 3 && e->motion_index == 2 && (e->game_flags & 0x200000) == 0);
    // joueur déjà retenu : attaque ordinaire
    player.player_flags = 1;
    e->phase = 11;
    e->phase_step = 0;
    g_rand = 0.2f;
    ((Fn)e->vt[2 + 1])(e);
    check(27, e->phase == 5 && e->motion_index == 4 && hold_calls == 1);
    // joueur hors du rayon : fin de la danse
    player.player_flags = 0;
    player.pos.z = 100.0f;
    e->phase = 11;
    e->phase_step = 0;
    ((Fn)e->vt[2 + 1])(e);
    check(28, e->phase_step == 2 && e->target == 0);

    // 8. effet de mort (slot 92)
    ((Fn)e->vt[2 + 92])(e);
    check(29, dead_calls == 1 && dead_kind == 0x23 && deadspot_kind == 15);
    return nres;
}

}
