// Phase 154, lot B (docs/dc/256b-merillia-gee-berill.md) : essai de berill.cpp sous qemu-sh4, sans le jeu.
// tools/dc/enemy154b.py --selftest compile ce fichier, berill.cpp et bp154b.cpp avec mwshc, les lie à
// 0x10001000 et lance le tout sous qemu-sh4 (mode utilisateur). Les fonctions du jeu sont remplacées par des
// bouchons : ceux de ce fichier enregistrent leurs arguments ; les autres (nom absent d'ici) ne font rien.
// Ce qui est essayé : chargement (descripteur du BML, BattleParam de la table GC, textures du Spigell, yeux,
// vtable copiée puis slots propres), création des deux variantes (paramètres du placement, butin, furtivité),
// fonctions pures (param1, param6, drapeaux GC -> DC, places de téléportation), départ (0) et sortie du sol (1),
// tâche (centre, verrouillage), radar, coup reçu, dégât (14), fin d'attaque, bond possible, sonde, saut arrière
// et choix (9), coup d'épée (Spigell : objet retiré ; Berill : renversement), mort en morceaux (15), attente au
// plafond (4), chute (5), techniques (16, 11), rendu furtif, destructeur.
// Pas dans le manifeste : ce n'est pas une source de l'extension.
// @cases 36
// @flags -O4
#include "include/enemy154b.h"
#include "include/berill.h"

extern "C" {

// ---- état des bouchons -------------------------------------------------------------------------
static char pool[0x10000];
static unsigned long pool_used;
static float rand_q[8];
static long rand_n, rand_i;
static float g_frame = -1.0f;
static long g_fade_done, g_land, g_retarget, g_visible, g_probe_hit, g_ultimate, g_vis = 1, g_alive;
static long se_ids[32], se_n;
static long coll_set, coll_clear, lockon_n, radar_n, hide_n, show_n, begin_n, end_n, counted_n, warp_n;
static long phase_set_n, clear_dmg_n, knock_n, unequip_id, particle_kind, breakup_n, explode_n, f8_n;
static long draw_n, resta_n, sifta_n, deband_n, gifoie_n, rafoie_n, invinc_n, uninvinc_n, free_n, spheres_free_n;
static long ddst_dtor_n, fade_dtor_n, probe_angle;
static float mat0;
static unsigned long flag_in_draw;
static const void *bml_desc;
static long bml_flags;

unsigned long difficulty = 1;
unsigned long _nj_control_3d_flag_, _nj_constant_attr_and_, _nj_constant_attr_or_;
void *tl_04;
struct THeap { long f; };
THeap heap0;
THeap *obj_heap = &heap0;
void *TObjEneMe3Shinowa_vtable[2 + 124];
static unsigned long bp_tab[4 * EXT154B_BP_N * 41];
extern const unsigned long *const ext154b_bp_table = bp_tab;   // extern : liaison externe malgré const

void stub_generic(void) {}

static BerObj player;
static void *player_vt[2 + 30];
static BerItem item;
static NjObject objs[40];
static CnkModel eye_models[2];
static long eye_plist_l[2][2];
#define eye_plist(i) ((short *)eye_plist_l[i])
static void *np_vt[2 + 3] = { 0, 0, (void *)stub_generic, (void *)stub_generic, (void *)stub_generic };
static BmlEntry entries[1];
static MotionEntry motions[11];
static NjMotion154b njm[11];
static TexName154b texnames[6];
static TexList154b texlist = { texnames, 6 };

static void *bump(unsigned long n) {
    void *p = pool + pool_used;
    pool_used += (n + 31) & ~31;
    for (unsigned long i = 0; i < n; i++)
        ((char *)p)[i] = 0;
    return p;
}

void *THeap_heap_alloc(THeap *h, unsigned long n) { return bump(n); }
void THeap_heap_free(THeap *h, void *p) { free_n++; }
void *syMalloc_wrap(unsigned long n) { return bump(n); }
void *TObjEneDD_ST_ctor(void *o, void *parent) { return o; }
void *TObjEneDD_ST_dtor(void *o, short del) { ddst_dtor_n++; return o; }

// fondu : slots 2 show, 3 hide, 4 fade_out, 5 fade_in, 6 begin, 7 end
static void fade_show(BerFade *f) { show_n++; }
static void fade_hide(BerFade *f) { hide_n++; }
static long fade_done(BerFade *f) { return g_fade_done; }
static void fade_begin(BerFade *f) { begin_n++; }
static void fade_end(BerFade *f) { end_n++; }
static void *fade_vt[2 + 9] = { 0, 0, (void *)stub_generic, (void *)stub_generic, (void *)fade_show,
    (void *)fade_hide, (void *)fade_done, (void *)fade_done, (void *)fade_begin, (void *)fade_end, (void *)stub_generic };
void *TMaterialFadeAdditive_ctor(BerFade *f) { f->vt = fade_vt; f->a = -1.0f; return f; }
void *TMaterialFadeAdditive_dtor(BerFade *f, short del) { fade_dtor_n++; return f; }
void enemy_play_warp_in_effect(Vec3f *p) { warp_n++; }
void *TParticleCtrl_spawn_counted(Vec3f *p, long kind, long delay, long limit) { counted_n++; return 0; }
void *TParticleCtrl_spawn_once(Vec3f *p, long kind) { particle_kind = kind; return 0; }

void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c) {
    BinModel *bm = (BinModel *)m;
    bml_desc = desc;
    bml_flags = flags;
    entries[0].object = &objs[0];
    entries[0].texlist = &texlist;
    for (long i = 0; i < 11; i++) {
        njm[i].nb_frame = 30;
        motions[i].motion = &njm[i];
    }
    bm->entry = entries;
    bm->motion = motions;
}
NjObject *object_tree_get_node(NjObject *root, long n) { return &objs[n]; }
void *node_point_table_init_with_motion(void *t, NjObject *o, void *mo, float frame) {
    *(float *)t = frame;
    ((void **)t)[2] = np_vt;
    return t;
}
void TObjEnemy_call_init_from_enemy_entry(void *o, void *rec) {
    Berill *e = (Berill *)o;
    float *p = (float *)((char *)rec + 0x2C);
    e->entry_param1 = p[0];
    e->entry_param2 = p[1];
    e->entry_param3 = p[2];
    e->entry_param4 = p[3];
    e->entry_param5 = p[4];
    e->entry_param6 = *(long *)(p + 5);
    e->pos.y = 50.0f;
    e->spawn_pos.y = 50.0f;
}
void TObjEnemy_setup_collision_spheres(void *o, BerSphere *s, long n) { ((Berill *)o)->spheres = s; }
void TObjMotion_set_motion(void *o, short m) { ((Berill *)o)->motion_index = m; }
void TObjEnemy_set_drop_rt_index(void *o, long i) { ((Berill *)o)->drop_rt_index = i; }
void TObjEnemy_set_phase(void *o, long p) { ((Berill *)o)->phase = (short)p; phase_set_n++; }
void TObjEnemy_clear_damage_state(void *o) { clear_dmg_n++; }
float entity_rand_float(void *e) { return rand_i < rand_n ? rand_q[rand_i++] : 0.5f; }
static void rands(float a, float b, float c) { rand_q[0] = a; rand_q[1] = b; rand_q[2] = c; rand_n = 3; rand_i = 0; }
long TObjMotion_frame_reached(void *e, float f) { return f == g_frame; }
void entity_set_collision_flags(void *e, long i, unsigned long f) { coll_set |= f; }
void entity_clear_collision_flags(void *e, long i, unsigned long f) { coll_clear |= f; }
void entity_free_collision_spheres(void *e) { spheres_free_n++; }
long is_edit_mode(void) { return 0; }
long is_ultimate_difficulty(void) { return g_ultimate; }
long is_online_game(void) { return 0; }
long enemy_is_editor_selected(void *e) { return 0; }
void LockOn_offer_object_as_target_wrap(void *e) { lockon_n++; }
void snd_play_se_at_pos(long se, Vec3f *pos, long a, long b) { se_ids[se_n++ & 31] = se; }
long entity_is_active_target(void *e) { return e != 0; }
long entity_is_alive(void *e) { return g_alive; }
void entity_knock_back_target_kind18(void *e, void *t) { knock_n++; }
long TObjEneDD_ST_check_target_or_retarget(void *o, float range) {
    Berill *e = (Berill *)o;
    if (g_retarget)
        e->target_entity = &player;
    return g_retarget;
}
long TObjEneDD_ST_check_target_visible(void *e) { return g_visible; }
long TObjEneDD_ST_check_target_visible_or_any(void *e) { return g_visible; }
long TObjEneDD_ST_find_nearest_target(void *o, float range) { return TObjEneDD_ST_check_target_or_retarget(o, range); }
void TObjEneDD_ST_update_target_direction(void *o) {
    Berill *e = (Berill *)o;
    e->target_dir.x = 0.0f;
    e->target_dir.z = 1.0f;
}
float vec3_normalize_xz(Vec3f *v) { return 0.0f; }
long angle_approach(long a, long b, long step) { return b; }
float atan2f(float y, float x) { return 0.0f; }
// sinus : angle 16 bits, série de Taylor après réduction à [-pi, pi]
float njSin(long a) {
    a &= 0xFFFF;
    if (a >= 0x8000)
        a -= 0x10000;
    float x = (float)a * 6.2831853f / 65536.0f;
    float x2 = x * x;
    float t = x, s = x;
    for (long k = 1; k < 10; k++) {
        t *= -x2 / (float)((2 * k) * (2 * k + 1));
        s += t;
    }
    return s;
}
float njCos(long a) { return njSin(a + 0x4000); }
long entity_turn_toward_direction(void *e, long step, Vec3f *dir) { return 0; }
long entity_try_set_destination(void *e, Vec3f p) { return 0; }
void *csnVector(Vec3f *a, Vec3f *b, unsigned long mask) { return 0; }
void *csnVecterUnder(Vec3f *p, unsigned long mask) { return (void *)1; }
long scene_find_room_at_position(Vec3f *p) { return 0; }
// sonde : la sphère porte les drapeaux de sonde (0x13A01) pendant l'essai ; bit 0x100000 si obstacle
void entity_collide_with_enemies(void *o) {
    Berill *e = (Berill *)o;
    if (e->spheres->flags == 0x13A01) {
        probe_angle = e->angle_y;
        if (g_probe_hit)
            e->spheres->flags |= 0x100000;
    }
}
void particle_spawn_f8_at(Vec3f *p, long n) { f8_n++; }
void spawn_explosion_particles(Vec3f *p) { explode_n++; }
void TBreakUpMdl_create(void *t, const void *params, void *tl, Vec3f *pos, long angle) { breakup_n++; }
long clamp_technique_level(long l) { return l < 1 ? 1 : l > 30 ? 30 : l; }
void TTecResta_create(void *o, Vec3f *p, long l) { resta_n++; }
void TTecSifta_create(void *o, Vec3f *p, long l) { sifta_n++; }
void TTecDeband_create(void *o, Vec3f *p, long l) { deband_n++; }
void TTecGiFoie_create(void *o, Vec3f *p, long l) { gifoie_n++; }
void TTecRaFoie_create_cast(void *o, Vec3f *a, Vec3f *b, long l) { rafoie_n++; }
BerItem *TObjPlayer_get_equipped_item(void *inv, long slot) { return slot == 6 ? &item : 0; }
void player_send_unequip_item(void *p, unsigned long id) { unequip_id = (long)id; }
float TObjAction_receive_attack(void *e, void *src, void *sphere, BerAttackArg atk) { return 1.0f; }
void njSetConstantMaterial(float *argb) { mat0 = argb[0]; }
void entity_draw_simple_motion(void *e) { draw_n++; flag_in_draw = _nj_control_3d_flag_; }

// cible : slots 22 can_be_hit, 24 take_hit, 27 take_damage
static long pl_can(void *t, void *a, float k) { return 1; }
static float pl_hit(void *t, void *a, float k) { return 5.0f; }
// vtable du frère (Shinowa) : slots de la base
static long vt_zero(void *e) { return 0; }
static long vt_land(void *e) { return g_land; }
static void vt_radar(void *e) { radar_n++; }
static void vt_inv(void *e) { invinc_n++; }
static void vt_uninv(void *e) { uninvinc_n++; }
static long vt_view(void *e, float a, float b) { return g_vis; }

static unsigned long *outp;
static long nres;
static void check(long id, long ok) { outp[nres++] = (unsigned long)(id << 1 | (ok ? 1 : 0)); }

static void ev(Berill *e, long phase, long event) { ((void (*)(void *, long, long))e->vt[2 + 93])(e, phase, event); }
static void to(Berill *e, long phase) { e->phase = (short)phase; ev(e, phase, 4); }
static void tick(Berill *e) { ev(e, e->phase, 0); ev(e, e->phase, 3); }

struct Rec { char pad[0x2C]; float p1, p2, p3, p4, p5; long p6; char tail[0x48 - 0x44]; };

long ext154b_berill_is_stealth(float p1);
long ext154b_berill_appears_ground(float p1);
long ext154b_berill_kind(long p6);
unsigned long ext154b_berill_gc_flags(unsigned long f);
void ext154b_berill_warp_slots(float r0, float r1, long out[3]);
long ext154b_berill_probe(Berill *e, long angle, float size);

long selftest_main(unsigned long *out) {
    outp = out;
    for (long i = 0; i < 2 + 124; i++)
        TObjEneMe3Shinowa_vtable[i] = (void *)vt_zero;
    TObjEneMe3Shinowa_vtable[2 + 3] = (void *)stub_generic;
    TObjEneMe3Shinowa_vtable[2 + 11] = (void *)vt_view;
    TObjEneMe3Shinowa_vtable[2 + 97] = (void *)vt_inv;
    TObjEneMe3Shinowa_vtable[2 + 98] = (void *)vt_uninv;
    TObjEneMe3Shinowa_vtable[2 + 106] = (void *)vt_radar;
    TObjEneMe3Shinowa_vtable[2 + 108] = (void *)vt_land;
    for (long i = 0; i < 2 + 30; i++)
        player_vt[i] = (void *)stub_generic;
    player_vt[2 + 22] = (void *)pl_can;
    player_vt[2 + 24] = (void *)pl_hit;
    player.vt = player_vt;
    player.player_type = 1;
    player.pos.z = 30.0f;
    item.item_id = 0x00010077;
    for (long i = 0; i < 6; i++)
        texnames[i].texaddr = 0x100 + i;
    // yeux : nœud 9 matériau diffuse (0x11), nœud 13 sans (0x10), nœud 38 type 0x13
    eye_plist(0)[0] = 0x11;
    eye_plist(1)[0] = 0x10;
    eye_models[0].plist = eye_plist(0);
    eye_models[1].plist = eye_plist(1);
    objs[9].model = &eye_models[0];
    objs[13].model = &eye_models[1];
    objs[38].model = &eye_models[0];
    // mouvement GC (Berill, difficulté 1) : +0x00 3.0, +0x0C 0.9, +0x10 0.05, +0x14 0.5, +0x18 5, +0x1C 40
    unsigned long *mv = bp_tab + (1 * EXT154B_BP_N + EXT154B_BP_BERILL) * 41 + 29;
    ((float *)mv)[0] = 3.0f;
    ((float *)mv)[3] = 0.9f;
    ((float *)mv)[4] = 0.05f;
    unsigned long *ms = bp_tab + (1 * EXT154B_BP_N + EXT154B_BP_SPIGELL) * 41 + 29;
    ((float *)ms)[0] = 4.0f;
    ((float *)ms)[5] = 0.5f;
    ms[6] = 5;
    ms[7] = 40;
    ms[8] = 2;
    ms[9] = 7;

    // 1. chargement
    ext154b_berill_load_assets();
    const BmlDesc154b *d = (const BmlDesc154b *)bml_desc;
    long name_ok = d != 0;
    const char *want = "zone154b_beril.bml";
    for (long i = 0; name_ok && (i == 0 || want[i - 1]); i++)
        name_ok = d->file[i] == want[i];
    check(1, name_ok && bml_flags == 1 && d->model_count == 1 && d->motion_count == 11
             && d->models[0][9] == '.' && d->models[0][10] == 'n' && d->motions[5][0] == 'd');
    // 2. textures du Spigell : copie, 0..2 -> 3..5, liste d'origine intacte
    Rec r0;
    for (long i = 0; i < (long)sizeof(r0); i++)
        ((char *)&r0)[i] = 0;
    r0.p1 = 0.5f;
    r0.p2 = 0.1f;
    r0.p3 = 0.2f;
    r0.p4 = 0.3f;
    r0.p5 = 0.4f;
    Berill *e = (Berill *)ext154b_berill_create(&r0);
    Rec r1 = r0;
    r1.p1 = 3.5f;
    r1.p6 = 1;
    Berill *f = (Berill *)ext154b_berill_create(&r1);
    TexList154b *sp = f ? (TexList154b *)f->texlist : 0;
    check(2, sp && sp != &texlist && sp->count == 6 && sp->textures != texnames && sp->textures[0].texaddr == 0x103
             && sp->textures[2].texaddr == 0x105 && sp->textures[3].texaddr == 0x103 && texnames[0].texaddr == 0x100);
    // 3. vtable : copie du frère puis slots propres
    check(3, e && e->vt[2 + 3] == (void *)stub_generic && e->vt[2 + 108] == (void *)vt_land
             && e->vt[2 + 93] != (void *)vt_zero && e->vt[2 + 13] != (void *)vt_zero && e->vt[2 + 25] != (void *)vt_zero
             && e->vt[2 + 118] != (void *)vt_zero && e->vt[2 + 123] != (void *)vt_zero);
    // 4. création du Berill (param1 0.5 : sol + furtif)
    check(4, e && e->size == 0x468 && e->kind == 0 && e->stealth == 1 && e->appear_ground == 1 && e->drop_rt_index == 0x3E
             && e->texlist == &texlist && e->phase == 0 && e->motion_index == 2 && (e->sflags & 2)
             && (coll_set & 0x10000000) && hide_n == 2 && e->wall_margin == 10.0f && e->variant_params->turn == 0x600);
    check(5, e && e->cloak_chance > 0.399f && e->cloak_chance < 0.401f && e->tech_chance > 0.599f && e->tech_chance < 0.601f
             && e->warp_chance > 0.799f && e->warp_chance < 0.801f && e->decloak_chance > 0.499f && e->decloak_chance < 0.501f
             && e->spheres && e->spheres->w3 == 8.0f && e->spheres->flags == 0x10003);
    // 6. Spigell (param1 3.5 : plafond, visible)
    check(6, f && f->kind == 1 && f->stealth == 0 && f->appear_ground == 0 && f->drop_rt_index == 0x3F
             && f->motion_index == 0 && (coll_clear & 0x10000000));
    // 7. nom affiché
    const char *n0 = ((const char *(*)(void *))e->vt[2 + 13])(e);
    const char *n1 = ((const char *(*)(void *))f->vt[2 + 13])(f);
    check(7, n0[6] == 'B' && n0[11] == 'l' && n0[12] == 0 && n1[6] == 'S' && n1[12] == 'l' && n1[13] == 0);
    // 8. fonctions pures
    check(8, ext154b_berill_is_stealth(0.0f) && ext154b_berill_is_stealth(1.9f) && !ext154b_berill_is_stealth(2.0f)
             && ext154b_berill_appears_ground(0.9f) && !ext154b_berill_appears_ground(1.0f)
             && ext154b_berill_appears_ground(2.0f) && !ext154b_berill_appears_ground(3.0f)
             && ext154b_berill_kind(1) == 1 && ext154b_berill_kind(0) == 0 && ext154b_berill_kind(-1) == 0);
    check(9, ext154b_berill_gc_flags(0x8003) == 0x10003 && ext154b_berill_gc_flags(0x9D01) == 0x13A01
             && ext154b_berill_gc_flags(0x380000) == 0x700000 && ext154b_berill_gc_flags(0x8000000) == 0x10000000);
    long ws[3];
    ext154b_berill_warp_slots(0.9f, 0.9f, ws);          // a = 1, b = 1, c = 0 <= a -> c = 1
    long ok10 = ws[0] == 1 && ws[1] == 1 && ws[2] == -2;
    ext154b_berill_warp_slots(0.0f, 0.0f, ws);          // a = -1, c = -1 -> 0
    check(10, ok10 && ws[0] == -1 && ws[1] == 0 && ws[2] == 1);
    // 11. bp et motions : vitesse 7 = 0.9, vitesse 4 = 0.05 -> 0.1 ; yeux : nœuds 9 et 38 seulement
    eye_plist_l[0][1] = 0;
    e->eye_color = 0x12345678;
    long dn = draw_n;
    e->stealth = 0;
    e->sflags = 0;
    ((void (*)(void *))e->vt[2 + 2])(e);
    e->stealth = 1;
    check(11, eye_plist_l[0][1] == 0x12345678 && eye_plist_l[1][1] == 0
             && draw_n == dn + 1);

    // 12. départ : 6 images puis sortie du sol (Berill) / apparition au plafond (Spigell)
    g_land = 0;
    for (long i = 0; i < 7 && e->phase == 0; i++)
        tick(e);
    for (long i = 0; i < 7 && f->phase == 0; i++)
        tick(f);
    check(12, e->phase == 1 && f->phase == 3 && e->step == 6 && e->home_y == 50.0f);
    // 13. sortie du sol : furtif -> particule comptée, fondu ; fin -> chasse invisible (2)
    long w0 = warp_n;
    to(e, 1);
    long c1 = counted_n;
    g_fade_done = 0;
    tick(e);
    long p13 = e->phase;
    g_fade_done = 1;
    tick(e);
    check(13, c1 == 1 && warp_n == w0 && p13 == 1 && e->phase == 2 && (e->sflags & 7) == 5 && e->motion_index == 2);
    // 14. plafond : effet d'apparition, fondu, puis attente
    to(f, 3);
    tick(f);
    check(14, warp_n == w0 + 1 && f->phase == 4);
    g_fade_done = 0;

    // 15. tâche : centre = pos + hauteur + 12, verrouillage sauf drapeau 0x40000 (effacé)
    e->height = 3.0f;
    e->pos.y = 10.0f;
    long l0 = lockon_n;
    e->sflags |= 0x40000;
    ((void (*)(void *))e->vt[2 + 1])(e);
    long l1 = lockon_n;
    ((void (*)(void *))e->vt[2 + 1])(e);
    check(15, l1 == l0 && lockon_n == l0 + 1 && !(e->sflags & 0x40000) && e->center.y == 25.0f
             && e->effect_pos.y == 25.0f && e->spheres->height == 15.0f);
    // 16. radar : pas de marque invisible en chasse, marque ailleurs
    e->height = 0.0f;
    long r0n = radar_n;
    ev(e, 2, 5);
    long r1n = radar_n;
    ev(e, 13, 5);
    check(16, r1n == r0n && radar_n == r0n + 1);
    // 17. coup reçu : joueur + tirage sous la chance -> fin de furtivité (18) ; ennemi -> rien
    e->phase = 2;
    player.entity_id = 0x1000;
    BerAttackArg atk = { 0, 0 };
    rands(0.1f, 0.1f, 0.1f);
    ((float (*)(void *, void *, void *, BerAttackArg))e->vt[2 + 25])(e, &player, 0, atk);
    long p17a = e->phase;
    e->phase = 2;
    player.entity_id = 0;
    rands(0.1f, 0.1f, 0.1f);
    ((float (*)(void *, void *, void *, BerAttackArg))e->vt[2 + 25])(e, &player, 0, atk);
    check(17, p17a == 6 && e->phase == 18);
    // 18. dégât : libre -> 14 ; occupé -> état effacé, et furtif + tirage -> 18
    e->sflags = 0;
    e->phase = 6;
    ((void (*)(void *))e->vt[2 + 70])(e);
    long p18 = e->phase;
    e->sflags = 1;
    e->phase = 6;
    long cd = clear_dmg_n;
    rands(0.9f, 0.9f, 0.9f);
    ((void (*)(void *))e->vt[2 + 70])(e);
    check(18, p18 == 14 && e->phase == 6 && clear_dmg_n == cd + 1);
    // 19. fin de dégât : furtif, tirage au-dessus -> phase d'après dégât
    e->after_flinch_phase = 13;
    e->motion_ctrl = 0x10;
    rands(0.9f, 0.9f, 0.9f);
    to(e, 14);
    long se19 = se_ids[(se_n - 1) & 31];
    tick(e);
    e->motion_ctrl = 0;
    check(19, se19 == EXT154B_SE_BERIL + 3 && e->phase == 13);
    // 20. fin d'attaque : premier coup, tirage 0.6 -> approche ; deuxième -> saut arrière
    e->attack_count = 0;
    rands(0.6f, 0.6f, 0.6f);
    ((void (*)(void *))e->vt[2 + 112])(e);
    long p20 = e->phase;
    ((void (*)(void *))e->vt[2 + 112])(e);
    check(20, p20 == 6 && e->phase == 9 && e->attack_count == 2);
    // 21. bond possible : 100 < distance < 150, sonde libre, pas de 0x10000
    e->sflags = 0;
    e->target_distance = 120.0f;
    g_probe_hit = 0;
    long a1 = ((long (*)(void *))e->vt[2 + 111])(e);
    g_probe_hit = 1;
    long a2 = ((long (*)(void *))e->vt[2 + 111])(e);
    g_probe_hit = 0;
    e->target_distance = 90.0f;
    long a3 = ((long (*)(void *))e->vt[2 + 111])(e);
    e->target_distance = 120.0f;
    e->sflags = 0x10000;
    long a4 = ((long (*)(void *))e->vt[2 + 111])(e);
    check(21, a1 == 1 && a2 == 0 && a3 == 0 && a4 == 0 && e->spheres->flags == 0x10003 && e->spheres->w3 == 8.0f);
    // 22. sonde : angle essayé puis rendu
    e->angle_y = 0x1234;
    long hit = ext154b_berill_probe(e, 0x9234, 80.0f);
    check(22, hit == 0 && probe_angle == 0x9234 && e->angle_y == 0x1234);
    // 23. saut arrière : cible, sonde libre -> recul (direction inversée, vitesse 7.11)
    g_retarget = 1;
    e->angle_y = 0;
    to(e, 9);
    check(23, e->step == 0 && e->target_dir.z == -1.0f && e->speed > 7.1f && e->speed < 7.12f && probe_angle == 0x8000);
    // 24. choix après le saut : furtif -> technique (Berill : Gi Foie, 16) ; tirages au-dessus -> approche
    e->step = 3;
    e->stealth = 1;
    rands(0.1f, 0.9f, 0.9f);
    ev(e, 9, 3);
    long p24a = e->phase;
    e->phase = 9;
    rands(0.9f, 0.1f, 0.9f);                            // tech 0.9 > 0.6, téléportation 0.1 <= 0.8
    ev(e, 9, 3);
    long p24b = e->phase;
    e->phase = 9;
    e->stealth = 0;
    rands(0.1f, 0.9f, 0.9f);                            // visible : 0.1 <= furtivité 0.4 -> 17
    ev(e, 9, 3);
    check(24, p24a == 16 && p24b == 12 && e->phase == 17);
    // 25. Spigell : technique -> soutien si tirage <= move +0x14
    f->phase = 9;
    f->step = 3;
    f->stealth = 1;
    rands(0.1f, 0.3f, 0.9f);
    ev(f, 9, 3);
    check(25, f->phase == 11);
    // 26. coup d'épée du Spigell : objet de la place 6 retiré, particule 0x1D0, son du coup
    f->target_entity = &player;
    g_frame = 15.0f;
    ((void (*)(void *))f->vt[2 + 110])(f);
    check(26, unequip_id == 0x00010077 && particle_kind == 0x1D0 && se_ids[(se_n - 1) & 31] == EXT154B_SE_BERIL + 5);
    // 27. Berill : renversement à l'image 23 sous 1/6
    e->target_entity = &player;
    g_frame = 23.0f;
    rands(0.1f, 0.1f, 0.1f);
    ((void (*)(void *))e->vt[2 + 110])(e);
    long k1 = knock_n;
    g_frame = 15.0f;
    rands(0.1f, 0.1f, 0.1f);
    ((void (*)(void *))e->vt[2 + 110])(e);
    check(27, k1 == 1 && knock_n == 1);
    g_frame = -1.0f;
    // 28. mort : fin de motion -> particule, 20 images -> morceaux, explosion, son ; puis destruction
    to(e, 15);
    long sf = e->sflags;
    e->motion_ctrl = 0x10;
    tick(e);
    long f28 = f8_n;
    for (long i = 0; i < 20; i++)
        tick(e);
    tick(e);
    e->motion_ctrl = 0;
    check(28, (sf & 0xF) == 0 && f28 == 1 && breakup_n == 1 && explode_n == 1 && (e->sflags & 2) && (e->flags & 1)
             && se_ids[(se_n - 1) & 31] == EXT154B_SE_BERIL + 1);
    // 29. attente au plafond : cible vue -> yeux allumés puis alpha croissant ; perdue -> éteints ; 30 -> chute
    g_land = 0;
    f->pos.y = 40.0f;
    f->home_y = 100.0f;
    to(f, 4);
    g_retarget = 1;
    g_visible = 1;
    tick(f);
    tick(f);
    unsigned long eye1 = f->eye_color;
    g_visible = 0;
    tick(f);
    check(29, eye1 == 0x100000FF && f->eye_color == 0 && f->height == 60.0f);
    g_visible = 1;
    for (long i = 0; i < 40 && f->phase == 4; i++)
        tick(f);
    ev(f, 4, 5);
    check(30, f->phase == 5 && f->eye_color == 0x1C00FFFF && f->height == 0.0f);
    // 31. chute : vitesse -0.3 par image jusqu'à -5, réception puis attente
    f->home_y = 100.0f;
    to(f, 5);
    for (long i = 0; i < 200 && f->step < 2; i++)
        tick(f);
    long se31 = se_ids[(se_n - 1) & 31];
    f->motion_ctrl = 0x10;
    tick(f);
    f->motion_ctrl = 0;
    check(31, f->speed == -5.0f && se31 == EXT154B_SE_BERIL + 2 && f->phase == 13 && f->motion_index == 9);
    // 32. technique : Ultimate -> Ra Foie, sinon Gi Foie
    BerAttack atkp = { 0, 0, 0, 0, 0.0f, 0x2000 };
    e->bp_attack = &atkp;
    e->flags = 0;
    e->target_entity = &player;
    to(e, 16);
    tick(e);
    g_frame = 10.0f;
    tick(e);
    long gi = gifoie_n;
    g_ultimate = 1;
    e->step = 1;
    tick(e);
    g_ultimate = 0;
    g_frame = -1.0f;
    check(32, e->motion_index == 8 && gi == 1 && rafoie_n == 1);
    // 33. soutien Ultimate : Resta à la fin de motion, Shifta à 5, Deband à 10, fin après 40
    g_ultimate = 1;
    to(f, 11);
    f->motion_ctrl = 0x10;
    tick(f);
    f->motion_ctrl = 0;
    for (long i = 0; i < 60 && f->phase == 11; i++)
        tick(f);
    g_ultimate = 0;
    check(33, resta_n == 1 && sifta_n == 1 && deband_n == 1 && f->phase == 6);
    // 34. rendu furtif : une image sur deux, alpha -0.8, drapeau 0x820 pendant le dessin puis rendu
    e->stealth = 1;
    e->sflags = 0;
    _nj_control_3d_flag_ = 0x5;
    long d0 = draw_n;
    ((void (*)(void *))e->vt[2 + 2])(e);
    ((void (*)(void *))e->vt[2 + 2])(e);
    check(34, draw_n == d0 + 1 && mat0 == -0.8f && flag_in_draw == 0x825 && _nj_control_3d_flag_ == 5);
    // 35. caché : rien ; fondu : begin / end
    e->sflags = 2;
    d0 = draw_n;
    ((void (*)(void *))e->vt[2 + 2])(e);
    e->sflags = 4;
    e->stealth = 0;
    long b0 = begin_n;
    ((void (*)(void *))e->vt[2 + 2])(e);
    check(35, draw_n == d0 + 1 && begin_n == b0 + 1 && end_n == b0 + 1);
    // 36. destructeur : sphères, fondu, base, tas
    ((void *(*)(void *, short))e->vt[2 + 0])(e, 1);
    check(36, spheres_free_n == 1 && fade_dtor_n == 1 && ddst_dtor_n == 1 && free_n == 1);
    ext154b_berill_release_assets();
    return nres;
}

}
