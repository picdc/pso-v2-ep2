// Phase 154, lot B (docs/dc/256b-merillia-gee-berill.md) : essai de merillia.cpp sous qemu-sh4, sans le jeu.
// tools/dc/enemy154b.py --selftest compile ce fichier, merillia.cpp et bp154b.cpp avec mwshc, les lie à
// 0x10001000 et lance le tout sous qemu-sh4 (mode utilisateur). Les fonctions du jeu sont remplacées par des
// bouchons : ceux de ce fichier enregistrent leurs arguments ; les autres (nom absent d'ici) renvoient 0.
// Ce qui est essayé : chargement (descripteur du BML, BattleParam de la table GC, vtables), création des deux
// variantes (champs, paramètres du placement, slots, nom), apparition en fondu (13), guet (12), sortie de
// terre (0), IA (slots 66..68), repos qui enfouit (1 -> 11), s'enfouir (11), coup reçu et réactions (7),
// tir de spores (10) et objet des spores (coup + poison), fuite (4), effet de mort, niveau de technique,
// clignotement du rendu pendant le fondu, tâche (centre, compteur).
// Pas dans le manifeste : ce n'est pas une source de l'extension.
// @cases 40
// @flags -O4
#include "include/enemy154b.h"
#include "include/merillia.h"

extern "C" {

// ---- état des bouchons -------------------------------------------------------------------------
static char pool[0x10000];
static unsigned long pool_used;
static float rand_q[8];
static long rand_n, rand_i;
static long g_nearest = 0xFFFF;
static float g_frame = -1.0f;
static long g_idle_motion, g_csn, g_fade_done, g_vis = 1;
static float g_flee_dist = 1.0e6f;
static long se_ids[16], se_n;
static long fade_started, emerge_calls, draw_calls, dead_kind, deadspot_kind;
static long coll_set, coll_clear;
static float capture_frame;
static long spore_level, particle_id, recv_n, recv_type[4], recv_sphere;
static float recv_power[4];
static void *recv_attacker, *spore_owner;
static Vec3f spore_at;
static const void *bml_desc;
static long bml_flags;

unsigned long current_floor = 0x12;
unsigned long difficulty = 1;
float _nj_unit_matrix_[16];
unsigned long _nj_control_3d_flag_, _nj_constant_attr_and_, _nj_constant_attr_or_;
unsigned long saved_nj_control_3d_flag, saved_nj_constant_attr_and, saved_nj_constant_attr_or;
static char node_buf[0x1900];
char *node_matrix_buffer = node_buf;
void *tl_04;
struct THeap { long f; };
THeap heap0;
THeap *obj_heap = &heap0;
void *TObjEnePackBase_vtable[2 + 99];
void *TTecTargetPointBase_vtable[2 + 7];
static unsigned long bp_tab[4 * EXT154B_BP_N * 41];
extern const unsigned long *const ext154b_bp_table = bp_tab;   // extern : liaison externe malgré const

static MerilObj player;
static void *player_vt[2 + 30];
static MerilObj colli;
static MerilSphere colli_sphere;
static NjObject objs[2];
static BmlEntry entries[2];
static MotionEntry motions[12];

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
    Meril *e = (Meril *)o;
    e->sink_limit = -20.0f;
    e->return_step = 0.8f;
    return o;
}

// fondu : slot 5 apparaître, 6 / 7 matériau, 8 visible
static long fade_in(MerilFade *f) { return g_fade_done; }
static long fade_visible(MerilFade *f) { return 1; }
static void *fade_vt[2 + 9] = { 0, 0, (void *)stub_generic, (void *)stub_generic, (void *)stub_generic,
    (void *)stub_generic, (void *)stub_generic, (void *)fade_in, (void *)stub_generic, (void *)stub_generic,
    (void *)fade_visible };
void *TMaterialFadeAdditive_ctor(MerilFade *f) { f->vt = fade_vt; return f; }
void enemy_fade_start_appear(MerilFade *f) { fade_started++; }
void enemy_play_emerge_effect(Vec3f *p) { emerge_calls++; }

void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c) {
    BinModel *bm = (BinModel *)m;
    bml_desc = desc;
    bml_flags = flags;
    for (long i = 0; i < 2; i++) {
        entries[i].object = &objs[i];
        entries[i].texlist = &objs[i];
    }
    for (long i = 0; i < 12; i++)
        motions[i].motion = &motions[i];
    bm->entry = entries;
    bm->motion = motions;
}
void TObjEnemy_set_battle_params(void *o, void *s, void *a, void *r) {
    Meril *e = (Meril *)o;
    e->current_hp = 100;
    e->max_hp = 100;
    e->stats = (MerilStats *)s;
}
void entity_alloc_collision_spheres(void *o, MerilSphere *s, long n) { ((Meril *)o)->spheres = s; }
float entity_rand_float(void *e) { return rand_i < rand_n ? rand_q[rand_i++] : 0.5f; }
static void rands(float a, float b) { rand_q[0] = a; rand_q[1] = b; rand_n = 2; rand_i = 0; }
MerilObj *get_player_by_id(unsigned long id) { return id == 0 ? &player : 0; }
unsigned short entity_find_nearest_player_in_view(void *e, void *a, float r) { return (unsigned short)g_nearest; }
float vec3_dist_sq_xz(Vec3f *a, Vec3f *b) {
    float x = a->x - b->x, z = a->z - b->z;
    return x * x + z * z;
}
long TObjMotion_frame_reached(void *e, float f) { return f == g_frame; }
void entity_set_collision_flags(void *e, long i, unsigned long f) { coll_set |= f; }
void entity_clear_collision_flags(void *e, long i, unsigned long f) { coll_clear |= f; }
long is_edit_mode(void) { return 0; }
void snd_play_se_at_pos(long se, Vec3f *pos, long a, long b) { se_ids[se_n++ & 15] = se; }
void pb_update_idle(void *o) { ((Meril *)o)->motion_index = (short)g_idle_motion; }
float entity_flee_from_point(void *e, Vec3f p, float step) { return g_flee_dist; }
void *csnVector(Vec3f *a, Vec3f *b, long mask) { return g_csn && mask == 0x400008E0 ? (void *)1 : 0; }
float njUnitVector(Vec3f *v) { return 1.0f; }
void njCalcVector(void *m, Vec3f *v, Vec3f *out) { *out = *v; }
void njAddVector(Vec3f *a, Vec3f *b) { a->x += b->x; a->y += b->y; a->z += b->z; }
long entity_capture_node_matrices_shared(void *e, float frame) { capture_frame = frame; return 1; }
void njCalcPoint(void *m, Vec3f *v, Vec3f *out) { out->x = 1.0f; out->y = 2.0f; out->z = 3.0f; }
void enemy_death_effect_e5_on_floor(Vec3f *p, long a) { dead_kind = a; }
void TDeadSpot_create_type1_medium(Vec3f *p, long a) { deadspot_kind = a; }
void entity_draw_simple_motion(void *e) { draw_calls++; }
void TParticleCtrl_spawn_once(Vec3f *pos, long type) { particle_id = type; }
void *TTecTargetPointBase_ctor2(void *t, void *owner, Vec3f *p, long level) {
    MerilSpore *s = (MerilSpore *)t;
    s->owner = owner;
    s->pos = *p;
    s->colli = &colli;
    colli.spheres = &colli_sphere;
    colli_sphere.radius = 10.0f;
    spore_owner = owner;
    spore_at = *p;
    spore_level = level;
    return t;
}
static void *spore_owner_by_id;
void *get_entity_by_id(unsigned short id) { return id == 0x1000 ? spore_owner_by_id : 0; }
void tech_area_apply_to_targets(void *t) {
    MerilSpore *s = (MerilSpore *)t;
    s->hit_sphere = 0x55;
    ((void (*)(void *, void *))s->vt[2 + 5])(s, &player);
}
static long player_recv(void *self, void *attacker, long sphere, MerilAttack a) {
    if (recv_n < 4) {
        recv_type[recv_n] = a.type;
        recv_power[recv_n] = a.power;
    }
    recv_n++;
    recv_attacker = attacker;
    recv_sphere = sphere;
    return 1;
}

// vtable de TObjEnePackBase : 12 visibilité, 20 is_my_update_frame (1), 88 init_from_record, le reste vide
struct Rec { float x, y, z; float p1, p2, p3, p4, p5; long p6; };
static void init_from_record(void *o, void *r) {
    Meril *e = (Meril *)o;
    Rec *rec = (Rec *)r;
    e->pos.x = rec->x;
    e->pos.y = rec->y;
    e->pos.z = rec->z;
    e->spawn_pos = e->pos;
    e->entry_param1 = rec->p1;
    e->entry_param2 = rec->p2;
    e->entry_param3 = rec->p3;
    e->entry_param4 = rec->p4;
    e->entry_param5 = rec->p5;
    e->entry_param6 = rec->p6;
}
static long one(void *o, long n) { return 1; }
static long vis(void *o, float a, float b, float c) { return g_vis; }

// ---- essais ------------------------------------------------------------------------------------
void *ext154b_merillia_create(void *rec);
void ext154b_merillia_load_assets(void);

static unsigned long *res;
static long nres;
static void check(long id, long ok) { res[nres++] = (unsigned long)(id << 1 | (ok ? 1 : 0)); }
static void task(Meril *e) { ((Fn154b)e->vt[2 + 1])(e); }
static long near(float a, float b) { float d = a - b; return d < 0.001f && d > -0.001f; }
static long str_eq(const char *a, const char *b) {
    for (long i = 0;; i++) {
        if (a[i] != b[i])
            return 0;
        if (a[i] == 0)
            return 1;
    }
}

long selftest_main(unsigned long *out) {
    res = out;
    for (long i = 0; i < 2 + 99; i++)
        TObjEnePackBase_vtable[i] = (void *)stub_generic;
    TObjEnePackBase_vtable[2 + 12] = (void *)vis;
    TObjEnePackBase_vtable[2 + 20] = (void *)one;
    TObjEnePackBase_vtable[2 + 88] = (void *)init_from_record;
    for (long i = 0; i < 2 + 7; i++)
        TTecTargetPointBase_vtable[i] = (void *)stub_generic;
    for (long i = 0; i < 2 + 30; i++)
        player_vt[i] = (void *)stub_generic;
    player_vt[2 + 25] = (void *)player_recv;
    player.vt = player_vt;
    player.floor = 0x12;
    // table GC simulée : difficulté 1, entrées 0 (Merillia) et 1 (Meriltas)
    for (long k = 0; k < 2; k++) {
        unsigned long *row = &bp_tab[(1 * EXT154B_BP_N + k) * 41];
        ((float *)row)[4] = 20.0f;                // hauteur (stats +0x10)
        row[6] = 40;                              // niveau (stats +0x18)
        float *mv = (float *)(row + 29);
        mv[0] = 1.0f + k;                         // pas
        mv[1] = 0.6f;
        mv[2] = 0.4f;
        mv[3] = 0.3f;
        mv[4] = 50.0f + k;                        // puissance des spores
        mv[5] = 2.5f;                             // pas de fuite
        row[29 + 6] = 50;                         // seuil de PV 50 %
    }

    // 1. chargement
    ext154b_merillia_load_assets();
    const BmlDesc154b *d = (const BmlDesc154b *)bml_desc;
    check(1, d && str_eq(d->file, "zone154b_meril.bml") && bml_flags == 1 && d->model_count == 2
             && d->motion_count == 12 && str_eq(d->models[1], "re8_b_srbeast_wola_body.nj")
             && str_eq(d->motions[0], "appear_re8_b_beast_wola_body.njm")
             && str_eq(d->motions[11], "umari_re8_b_beast_wola_body.njm"));

    // 2. création : Merillia (param6 0)
    Rec r0 = { 10.0f, 0.0f, 0.0f, 0.5f, 0.0f, 1.0f, 30.0f, 20.0f, 0 };
    Meril *e = (Meril *)ext154b_merillia_create(&r0);
    check(2, e && e->size == 0x400 && sizeof(Meril) == 0x400 && sizeof(MerilSpore) == 0x110 && e->variant == 0
             && e->entry_param6 == 0 && e->drop_rt_index == 0x0D && e->model == &objs[0] && e->texlist == &objs[0]);
    check(3, e && e->vt[2 + 1] != (void *)stub_generic && e->vt[2 + 66] != (void *)stub_generic
             && e->vt[2 + 89] != (void *)stub_generic && e->vt[2 + 92] != (void *)stub_generic
             && e->vt[2 + 97] != (void *)stub_generic && e->vt[2 + 20] == (void *)one
             && e->vt[2 + 91] == (void *)stub_generic && e->vt[2 + 93] == (void *)stub_generic
             && e->vt[2 + 98] == (void *)stub_generic);
    check(4, e && e->phase == 13 && e->phase_step == 0 && e->motion_index == 1 && e->appear_pending == 1
             && e->center.y == 10.0f && e->spheres->radius == 7.0f && e->spheres->flags == 0x10003
             && e->params->search_radius == 225.0f && (e->attribute_flags & 2) && (e->game_flags & 0x40000));
    check(5, e && near(e->flee_chance, 0.3f) && near(e->shoot_chance, 0.8f) && e->flee_frames == 330
             && e->detect_radius == 120.0f && e->flee_step == 2.5f && near(e->hp_ratio, 0.5f)
             && e->move_step == 1.0f && e->motion_speed_alt == 0.3f && e->move->spore_power == 50.0f);
    check(6, e && str_eq(((const char *(*)(void *))e->vt[2 + 13])(e), "Merillia"));
    // Meriltas : param6 5 borné à 1 ; param1 et param3 nuls bornés à 0 ; param5 très négatif -> 15
    Rec r1 = { 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, -200.0f, 5 };
    Meril *f = (Meril *)ext154b_merillia_create(&r1);
    check(7, f && f->variant == 1 && f->entry_param6 == 1 && f->drop_rt_index == 0x0E && f->model == &objs[1]
             && f->params->search_radius == 250.0f && f->move_step == 2.0f && f->flee_chance == 0.0f
             && f->shoot_chance == 0.0f && f->detect_radius == 15.0f
             && str_eq(((const char *(*)(void *))f->vt[2 + 13])(f), "Meriltas"));

    // 3. apparition initiale en fondu (13) puis guet (12)
    task(e);
    long s1 = e->phase_step;
    g_fade_done = 0;
    task(e);
    long s1b = e->phase_step;
    g_fade_done = 1;
    task(e);
    long s2 = e->phase_step;
    task(e);
    check(8, s1 == 1 && fade_started == 1 && emerge_calls == 1 && s1b == 1 && s2 == 2 && e->phase == 12);
    // guet : joueur à 150 (rayon 120) puis à 100
    player.pos.x = 10.0f;
    player.pos.z = 150.0f;
    player.center = player.pos;
    g_nearest = 0;
    task(e);
    long ph_far = e->phase;
    player.pos.z = 100.0f;
    task(e);
    check(9, ph_far == 12 && e->phase == 0 && e->phase_step == 0 && e->target == &player);
    g_nearest = 0xFFFF;
    player.pos.z = 100.0f;
    current_floor = 0x13;                         // autre étage : pas de cible
    f->phase = 12;
    g_nearest = 0;
    task(f);
    check(10, f->phase == 12);
    current_floor = 0x12;
    g_nearest = 0xFFFF;

    // 4. sortie de terre (0)
    se_n = 0;
    coll_set = coll_clear = 0;
    task(e);
    check(11, e->phase_step == 1 && e->motion_index == 11 && (e->game_flags & 0x4000000) && (coll_set & 0x14000000)
              && se_n == 1 && se_ids[0] == EXT154B_SE_MERIL + 1);
    g_frame = 10.0f;
    e->motion_flags = 0x20;
    task(e);
    check(12, se_n == 2 && se_ids[1] == EXT154B_SE_MERIL + 3 && e->phase_step == 1);
    g_frame = -1.0f;
    e->motion_flags = 1;
    task(e);
    check(13, e->phase_step == 2 && e->appear_pending == 0 && e->motion_index == 0 && !(e->game_flags & 0x4000000));
    g_nearest = 0;
    task(e);
    check(14, e->phase == 1 && e->target_id == 0);

    // 5. IA
    e->phase = 3;
    ((Fn154b)e->vt[2 + 66])(e);
    check(15, e->phase == 1 && e->phase_step == 0 && (e->game_flags & 0x04040000) == 0x04040000);
    e->phase = 12;
    ((Fn154b)e->vt[2 + 66])(e);
    ((Fn154b)e->vt[2 + 67])(e);
    ((Fn154b)e->vt[2 + 68])(e);
    long ph12 = e->phase;
    e->phase = 4;
    ((Fn154b)e->vt[2 + 66])(e);
    check(16, ph12 == 12 && e->phase == 4);
    e->phase = 1;
    ((Fn154b)e->vt[2 + 68])(e);
    check(17, e->phase == 3 && e->motion_index == 7);
    rands(0.3f, 0.3f);
    ((Fn154b)e->vt[2 + 68])(e);
    check(18, e->phase == 5 && e->phase_step == 1 && e->motion_index == 4 && (e->game_flags & 0x200000));
    e->game_flags |= 0x1000;
    ((Fn154b)e->vt[2 + 67])(e);
    check(19, e->phase == 4 && e->motion_index == 5);
    e->game_flags &= ~0x1000;
    e->phase = 6;
    ((Fn154b)e->vt[2 + 67])(e);
    check(20, e->phase == 3 && e->phase_step == 1 && e->motion_index == 2);

    // 6. repos : immobile près du point de départ -> s'enfouit ; loin -> non
    e->phase = 1;
    e->phase_step = 1;
    g_idle_motion = 0;
    task(e);
    check(21, e->phase == 11 && e->phase_step == 0 && e->target == 0);
    e->phase = 1;
    e->pos.x = 500.0f;
    task(e);
    long far_phase = e->phase;
    e->pos.x = 10.0f;
    e->phase = 1;
    g_idle_motion = 2;
    task(e);
    check(22, far_phase == 1 && e->phase == 1);

    // 7. s'enfouir (11) puis guet (12)
    e->phase = 11;
    e->phase_step = 0;
    e->appear_pending = 0;
    se_n = 0;
    task(e);
    check(23, e->phase_step == 1 && e->motion_index == 13 && se_n == 1 && se_ids[0] == EXT154B_SE_MERIL + 3
              && (e->game_flags & 0x4000000));
    e->motion_flags = 0x20;
    task(e);
    long s11 = e->phase_step;
    e->motion_flags = 1;
    task(e);
    long ap = e->appear_pending;
    task(e);
    check(24, s11 == 1 && ap == 1 && e->phase == 12 && e->motion_index == 1 && !(e->game_flags & 0x04040000));
    e->phase = 11;
    e->phase_step = 0;
    task(e);
    check(25, e->phase_step == 2);                // déjà enfouie : rien à jouer

    // 8. coup reçu (7) : fin de motion, PV sous le seuil
    e->appear_pending = 0;
    e->phase = 7;
    e->motion_flags = 1;
    e->current_hp = 80;                           // au-dessus de 50 % : pas de réaction
    task(e);
    check(26, e->phase == 7 && e->prev_hp == 80);
    e->current_hp = 40;
    rands(0.9f, 0.9f);                            // pas de fuite (> 0,3), tir si <= 0,8 : non
    task(e);
    check(27, e->phase == 7);
    rands(0.9f, 0.5f);                            // tir
    task(e);
    check(28, e->phase == 10 && e->phase_step == 0 && (e->game_flags & 0x200000));
    e->phase = 7;
    rands(0.1f, 0.1f);                            // fuite
    task(e);
    check(29, e->phase == 4 && e->phase_step == 0 && e->provoked_frames == 330);

    // 9. tir de spores (10)
    e->phase = 10;
    e->phase_step = 0;
    e->entity_id = 0x1000;
    task(e);
    check(30, e->phase_step == 1 && e->motion_index == 12 && (e->game_flags & 0x200000));
    e->motion_flags = 4;
    g_frame = 13.0f;
    se_n = 0;
    unsigned long before = pool_used;
    task(e);
    MerilSpore *sp = (MerilSpore *)(pool + before);
    check(31, spore_owner == e && spore_at.x == 1.0f && spore_at.z == 3.0f && capture_frame == 13.0f
              && spore_level == 14 && se_n == 1 && se_ids[0] == EXT154B_SE_MERIL + 4);
    check(32, sp->vt[2 + 1] != (void *)stub_generic && sp->power == 50.0f && sp->kind == 15
              && colli_sphere.radius == 20.0f && sp->owner_id == 0x1000 && str_eq(sp->name, "TTecKafun"));
    g_frame = -1.0f;
    e->motion_flags = 1;
    task(e);
    check(33, e->phase_step == 2 && e->motion_index == 0 && e->phase_timer == 15);
    rands(0.9f, 0.9f);
    for (long i = 0; i < 16; i++)
        task(e);
    check(34, e->phase == 1 && !(e->game_flags & 0x200000));
    // objet des spores : particule 0xD3, coup brut puis poison, destruction
    spore_owner_by_id = e;
    ((Fn154b)sp->vt[2 + 1])(sp);
    check(35, particle_id == 0xD3 && recv_n == 2 && recv_type[0] == 0 && recv_type[1] == 15
              && recv_power[0] == 50.0f && recv_power[1] == 50.0f && recv_attacker == e && recv_sphere == 0x55
              && (sp->flags & 1));

    // 10. fuite (4)
    e->phase = 4;
    e->phase_step = 0;
    e->target = &player;
    e->provoked_frames = 2;
    se_n = 0;
    task(e);
    long fs = e->phase_step;
    task(e);
    check(36, fs == 1 && se_n == 1 && se_ids[0] == EXT154B_SE_MERIL + 1 && e->phase_step == 1 && e->provoked_frames == 1);
    g_csn = 1;                                    // mur devant
    task(e);
    g_csn = 0;
    long fs2 = e->phase_step;
    player.pos.x = 10.0f;
    player.pos.z = 50.0f;                         // à 50 : reste
    g_nearest = 0;
    task(e);
    check(37, fs2 == 2 && e->phase == 1 && e->motion_index == 10);
    e->phase = 4;
    e->phase_step = 1;
    e->target = 0;
    g_nearest = 0xFFFF;
    task(e);
    check(38, e->phase == 11);

    // 11. effet de mort ; niveau de technique en Ultimate
    ((Fn154b)e->vt[2 + 92])(e);
    difficulty = 3;
    e->phase = 10;
    e->phase_step = 1;
    e->motion_flags = 4;
    g_frame = 13.0f;
    task(e);
    g_frame = -1.0f;
    difficulty = 1;
    check(39, dead_kind == 0x23 && deadspot_kind == 15 && spore_level == 29);

    // 12. rendu : une image sur deux pendant le fondu (13), toutes ensuite
    e->phase = 13;
    draw_calls = 0;
    for (long i = 0; i < 4; i++)
        ((Fn154b)e->vt[2 + 2])(e);
    long fade_draws = draw_calls;
    e->phase = 1;
    draw_calls = 0;
    for (long i = 0; i < 4; i++)
        ((Fn154b)e->vt[2 + 2])(e);
    float a0 = e->action_frames;
    task(e);
    check(40, fade_draws == 2 && draw_calls == 4 && e->action_frames == a0 + 1.0f && e->center.y == e->pos.y + 10.0f);
    return nres;
}

}
