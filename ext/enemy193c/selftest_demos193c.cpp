// Phase 193, lot 193c (docs/dc/313c-olga-demos.md) : essai de demos193c.cpp sous qemu-sh4, sans le jeu.
// tools/dc/enemy193c.py --selftest compile ce fichier avec demos193c.cpp (mwshc), les lie à 0x10001000 et lance le tout,
// deux fois : avec une fausse table de particules (écrite ici), puis SELFTEST_DC (ptcl_dc.cpp : repli).
// Les fonctions du jeu et les aides ext193_* du contrôleur sont des bouchons qui notent leurs arguments ; les autres ne
// font rien. Chaque démo est jouée image par image (run_task puis render) jusqu'à sa destruction, puis détruite.
// Ce qui n'est pas essayé : le vrai dessin, la vraie caméra, le son, les vraies collisions, la mémoire du jeu.
// Pas dans le manifeste : ce n'est pas une source de l'extension.
// @cases 29
// @flags -O4
#include "include/olga193.h"
#include "include/demo193c.h"

extern "C" {

struct THeap { long f; };
struct NjObject { long f; };
struct DemoCam { char kind, flag; short f_02; float f_04, f_08; };
struct Ang3 { long x, y, z; };
struct CsnCtrl { char _pad_0000[0x20]; void *entries[0x200]; };
struct SetRec { char head[0x0C]; Vec3f pos; long ang[3]; Vec3f scale; long params[3]; };
static THeap heap0;
THeap *obj_heap = &heap0;
void *TObject_vtable[2 + 5];
static unsigned long dc_ptcl[0x200 * EXT193C_PTCL_WORDS];
unsigned long *particle_entries = dc_ptcl;
static CsnCtrl csn0;
CsnCtrl *map_csn_ctrl = &csn0;
unsigned long local_slot = 0;
#ifndef SELFTEST_DC
static unsigned long particles[EXT193C_PTCL_N * EXT193C_PTCL_WORDS];
extern const unsigned long *const ext193c_ptcl_table = particles;
#endif

void stub_generic(void) {}

// ---- tas : blocs pris dans une réserve, comptés --------------------------------------------------------------------
static char pool[0x40000];
static unsigned long pool_used;
static long live;
void *THeap_heap_alloc(THeap *h, unsigned long n) {
    n = (n + 7) & ~7UL;
    if (pool_used + n > sizeof(pool))
        return 0;
    char *p = pool + pool_used;
    pool_used += n;
    for (unsigned long i = 0; i < n; i++)
        p[i] = (char)0xA5;                              // tas sale : le constructeur doit tout poser
    live++;
    return p;
}
void THeap_heap_free(THeap *h, void *p) { live--; }

// ---- objets --------------------------------------------------------------------------------------------------------
static void *last_parent;
void *TObject_ctor(void *o, void *parent) {
    DemoObj193 *d = (DemoObj193 *)o;
    d->flags = 0;
    d->parent = (DemoObj193 *)parent;
    d->vt = TObject_vtable;
    last_parent = parent;
    return o;
}
void *TObject_dtor(void *o, short del) { return o; }

// ---- particules ----------------------------------------------------------------------------------------------------
struct Ptcl { DemoObj193 o; Vec3f pos; const unsigned long *entry; long mode; unsigned short flags; };
static long ptcl_made, ptcl_once, ptcl_dropped, ptcl_moves;
static const unsigned long *last_entry;
static long kind_count[0x240];
void *TParticleCtrl_ctor4(void *c, Vec3f *p, const long *ang, const void *entry, long mode, long delay, long limit, long own, unsigned short flags) {
    Ptcl *t = (Ptcl *)c;
    t->o.flags = 0;
    t->pos = *p;
    t->entry = (const unsigned long *)entry;
    t->mode = mode;
    t->flags = flags;
    last_entry = t->entry;
    ptcl_made++;
    ptcl_once += mode == 1;
    return c;
}
void TParticleCtrl_set_position(void *c, Vec3f *p) { ((Ptcl *)c)->pos = *p; ptcl_moves++; }
void TObject_queue_destruction_safe(void *o) {
    if (o) {
        ((DemoObj193 *)o)->flags |= 1;
        ptcl_dropped++;
    }
}
static void count_kinds(void) {                       // genre d'après l'entrée (table du lot ou du DC)
    for (long i = 0; i < 0x240; i++)
        kind_count[i] = 0;
}

// ---- caméra --------------------------------------------------------------------------------------------------------
static long cam_mode = -1, cam_restored, cam_fov;
static DemoCam cam_set;
static Vec3f cam_org;
void camera_set_mode(long m) { cam_mode = m; }
void camera_restore_player_mode(void) { cam_restored++; cam_mode = 0; }
void demo_camera_set_params(DemoCam *p, long fov) { cam_set = *p; cam_fov = fov; }
void demo_camera_set_origin(Vec3f *a, Vec3f *b, Ang3 *ang) { cam_org = *a; }

// ---- liste d'effets de nœuds : chaque état prend une place qui dépend de son nœud ------------------------------------------
struct NodeList { const long *desc; Vec3f *states; };
static NodeList lists[64];
static long nlists, lists_live, node_cb_on, node_cb_bad;
static Vec3f mtx;                                       // matrice réduite à sa translation
static Vec3f mstack[8];
static long mp;
void *node_effect_list_create(const long *desc, Vec3f *states) {
    NodeList *l = &lists[nlists++ & 63];
    l->desc = desc;
    l->states = states;
    for (const long *d = desc; *d != -1; d += 4, states++)
        states->x = states->y = states->z = 0.0f;
    lists_live++;
    return l;
}
void free9_if_not_null(void *p) {
    if (p)
        lists_live--;
}
static NodeList *drawing;
void node_effect_list_begin_draw(void *l) { drawing = (NodeList *)l; node_cb_on++; }
void object_node_callback_clear(void *l) { node_cb_bad += drawing != l; drawing = 0; node_cb_on--; }

// ---- dessin --------------------------------------------------------------------------------------------------------
static long draws, draws_obj[16], pushes, mag_i;
static Vec3f mag_pos[2];
static float last_frame[16];
static NjObject objs[16];
static NjTexList texs[16];
static NjMotion mots[62];
static long fade_calls, fade_bad, fade_on_now;
static float last_alpha;
void njPushMatrixEx(void) { mstack[mp++ & 7] = mtx; pushes++; }
void njPopMatrixEx(void) { mtx = mstack[--mp & 7]; pushes--; }
void njTranslateEx(Vec3f *v) { mtx.x += v->x; mtx.y += v->y; mtx.z += v->z; }
static NjTexList *tex_now;
void njSetTexture(NjTexList *t) { tex_now = t; }
void draw_object_motion_simple(NjObject *o, NjMotion *m, float frame) {
    long k = 0;
    while (k < 16 && o != &objs[k])                     // sans division
        k++;
    draws++;
    if (k >= 0 && k < 16) {
        draws_obj[k]++;
        if (k == 1)
            mag_pos[mag_i++ & 1] = mtx;
        last_frame[k] = frame;
        node_cb_bad += tex_now != &texs[k];
    }
    if (drawing)                                        // nœud n : 10 n au-dessus du point dessiné
        for (long i = 0; drawing->desc[4 * i] != -1; i++) {
            drawing->states[i] = mtx;
            drawing->states[i].y += 10.0f * (float)drawing->desc[4 * i];
        }
}

// ---- sons, vibrations ----------------------------------------------------------------------------------------------
static long se_count[EXT193C_SE_N + 4], se_bad, hold_count[EXT193C_SE_N + 4], vib, vib_bad;
long snd_play_se_at_pos(long id, Vec3f *pos, long a, long b) {
    long n = id - EXT193C_SE;
    if (n < 0 || n >= EXT193C_SE_N || pos)
        se_bad++;
    else
        se_count[n]++;
    return 0;
}
long snd_play_se_for_owner(long id, void *owner, Vec3f *pos, long a, long b) {
    long n = id - EXT193C_SE;
    if (n < 0 || n >= EXT193C_SE_N || owner == 0)
        se_bad++;
    else
        hold_count[n]++;
    return 0;
}
void vibration_play_pattern(long n) { vib++; vib_bad += n != 2; }

// ---- joueurs, collisions -------------------------------------------------------------------------------------------
static DemoPlayer193 players[4];
static long present[4], targetable[4], here[4];
static long photon;
long boss_any_player_in_photon_chain(void) { return photon; }
DemoPlayer193 *get_player_by_id(long id) { return id >= 0 && id < 4 && present[id] ? &players[id] : 0; }
static SetRec walls[16];
static long nwalls;
static char wall_objs[16][0x324];
void *TObjMapCsn_create(SetRec *rec) {
    long k = nwalls++ & 15;
    walls[k] = *rec;
    ((DemoObj193 *)wall_objs[k])->flags = 0;
    for (long i = 0; i < 0x200; i++)
        if (map_csn_ctrl->entries[i] == 0) {
            map_csn_ctrl->entries[i] = wall_objs[k] + 0x30C;
            break;
        }
    return wall_objs[k];
}

// ---- calcul --------------------------------------------------------------------------------------------------------
static float absf(float x) { return x < 0.0f ? -x : x; }
static float sq(float x) {
    if (x <= 0.0f)
        return 0.0f;
    float r = x > 1.0f ? x : 1.0f;
    for (long i = 0; i < 40; i++)
        r = 0.5f * (r + x / r);
    return r;
}
float njSin(long a) {
    float s = 1.0f;
    a = (short)a;
    if (a < 0) {
        a = -a;
        s = -1.0f;
    }
    if (a > 0x4000)
        a = 0x8000 - a;
    float x = (float)a * (3.14159265f / 32768.0f), y = x * x;
    return s * x * (1.0f - y / 6.0f * (1.0f - y / 20.0f * (1.0f - y / 42.0f * (1.0f - y / 72.0f))));
}
float njCos(long a) { return njSin(a + 0x4000); }
float njSqrt(float x) { return sq(x); }

// ---- aides du contrôleur -------------------------------------------------------------------------------------------
static long state = -1, mags, uv_built, uv_scrolls, uv_freed, zanzo_made, zanzo_sets, zanzo_bad;
static BinModel model;
static BmlEntry entries[14];
static MotionEntry motions[62];
static long bml_on = 1;
static Vec3f zanzo_pts[3];
static char zanzo_obj[4];
static void *zanzo_parent;
long ext193_state(void) { return state; }
BinModel *ext193_bml(void) { return bml_on ? &model : 0; }
static long slot(void *p) {                             // sans division (pas de bibliothèque d'exécution ici)
    for (long i = 0; i < 4; i++)
        if (p == &players[i])
            return i;
    return 0;
}
long ext193_player_here(void *p) { return here[slot(p)]; }
long ext193_player_targetable(void *p) { return targetable[slot(p)]; }
void ext193_darken(float a) {
    fade_calls++;
    fade_bad += fade_on_now || a <= 0.0f || a >= 1.0f;
    fade_on_now = 1;
    last_alpha = a;
}
void ext193_darken_off(void) { fade_bad += !fade_on_now; fade_on_now = 0; }
void ext193_uv_build(UvScroll193 *s, const UvDesc193 *d, long n) {
    uv_built += n == 2 && d[0].model == 3 && d[1].model == 6 && d[0].node == 1;
    s->count = n;
}
void ext193_uv_scroll(UvScroll193 *s, long du, long dv) { uv_scrolls += s->count == 2 && du == 8 && dv == 0; }
void ext193_uv_free(UvScroll193 *s) { uv_freed++; }
void ext193_mag_reequip(void) { mags++; }
void *ext193_zanzo_create(void *parent, long points, long length) {
    zanzo_made++;
    zanzo_parent = parent;
    zanzo_bad += points != 3 || length != 15;
    return zanzo_obj;
}
void ext193_zanzo_set(void *z, const Vec3f *pts, const unsigned long *colors) {
    zanzo_sets++;
    zanzo_bad += z != zanzo_obj || colors[0] != 0xFFFF4000 || colors[1] != 0xFFFFFF60;
    for (long i = 0; i < 3; i++)
        zanzo_pts[i] = pts[i];
}

// ---- essai ---------------------------------------------------------------------------------------------------------
static unsigned long *selftest_buf;
static long nres;
static void check(long k, long ok) { selftest_buf[nres++] = k << 1 | (ok != 0); }
static long near_eq(float a, float b) { return absf(a - b) < 0.05f; }

typedef void (*Fn)(void *);
typedef void *(*FnD)(void *, short);
static DemoObj193 plot;
static long frames;

static void reset(void) {
    long i;
    for (i = 0; i < EXT193C_SE_N + 4; i++)
        se_count[i] = hold_count[i] = 0;
    for (i = 0; i < 16; i++)
        draws_obj[i] = 0;
    se_bad = vib = vib_bad = draws = pushes = fade_calls = fade_bad = fade_on_now = 0;
    ptcl_made = ptcl_once = ptcl_dropped = ptcl_moves = 0;
    cam_restored = mags = uv_built = uv_scrolls = uv_freed = zanzo_made = zanzo_sets = zanzo_bad = 0;
    node_cb_on = node_cb_bad = 0;
    mtx.x = mtx.y = mtx.z = 0.0f;
    mp = 0;
    cam_mode = -1;
    count_kinds();
}
// une image : run_task puis render, comme la boucle du jeu ; rend 1 quand l'objet s'est marqué à détruire
static long step(void *o) {
    DemoObj193 *d = (DemoObj193 *)o;
    ((Fn)d->vt[3])(d);
    ((Fn)d->vt[4])(d);
    frames++;
    return d->flags & 1;
}
static long play(void *o, long max) {                  // images jouées jusqu'à la destruction
    frames = 0;
    while (frames < max && !step(o))
        ;
    return frames;
}
static void destroy(void *o) {
    DemoObj193 *d = (DemoObj193 *)o;
    ((FnD)d->vt[2])(d, 1);
}
static void *made(void) { return (void *)(pool + pool_used); }     // adresse du prochain bloc

long selftest_main(unsigned long *buf) {
    long i, n, ok;
    void *d;
    selftest_buf = buf;
    for (i = 0; i < 2 + 5; i++)
        TObject_vtable[i] = (void *)stub_generic;
    for (i = 0; i < 14; i++) {
        entries[i].object = &objs[i];
        entries[i].texlist = &texs[i];
    }
    for (i = 0; i < 62; i++)
        motions[i].motion = &mots[i];
    model.entry = entries;
    model.motion = motions;
    for (i = 0; i < 0x200; i++)
        dc_ptcl[i * EXT193C_PTCL_WORDS] = i;
#ifndef SELFTEST_DC
    for (i = 0; i < EXT193C_PTCL_N; i++)
        particles[i * EXT193C_PTCL_WORDS] = 0x1000 + i;
#endif

    // 1 : chargement : cinq vtables, render en +4
    ext193c_load_assets();
    reset();
    state = 1;
    d = made();
    ext193c_demo10(&plot);
    DemoObj193 *o = (DemoObj193 *)d;
    check(1, o->vt != TObject_vtable && o->vt[4] != (void *)stub_generic && o->vt[3] != (void *)stub_generic &&
             o->vt[5] == (void *)stub_generic && last_parent == &plot);

    // 2 : Demo10 : caméra de démo, jeu 1, motion 2, origine (0, 25, 75)
    check(2, cam_mode == 2 && cam_set.kind == 1 && cam_set.flag == 2 && cam_fov == 0x416C && near_eq(cam_set.f_08, 0.7f) &&
             near_eq(cam_org.y, 25.0f) && near_eq(cam_org.z, 75.0f) && uv_built == 1);

    // 3 : Demo10 dure 500 images ; sons, vibrations, défilement, image de motion bornée à 349
    n = play(d, 2000);
    check(3, n == 500 && se_count[0] == 1 && se_count[1] == 1 && se_count[2] == 2 && vib == 5 && !vib_bad && !se_bad &&
             uv_scrolls == 500 && near_eq(last_frame[6], 349.0f) && draws_obj[3] == 500 && draws_obj[6] == 500);

    // 4 : Demo10 : la lueur change trois fois (quatre émetteurs), suit le nœud 0 du corps
    check(4, ptcl_made == 4 && ptcl_once == 0 && ptcl_dropped == 3 && ptcl_moves >= 498 && !node_cb_bad && node_cb_on == 0 &&
             pushes == 0);

    // 5 : Demo10 détruite : caméra rendue, mags, défilement et liste libérés, dernier émetteur jeté
    destroy(d);
    check(5, cam_restored == 1 && mags == 1 && uv_freed == 1 && lists_live == 0 && ptcl_dropped == 4 && live == 4);

    // 6 : Demo10 s'arrête dès que l'état change
    reset();
    d = made();
    ext193c_demo10(&plot);
    for (i = 0; i < 10; i++)
        step(d);
    state = 2;
    n = draws_obj[3];
    check(6, step(d) == 1 && draws_obj[3] == n);     // rien n'est dessiné : les modèles peuvent être libérés (phase 489)
    destroy(d);

    // 7 : Demo11 : origine (0, 0, 70), motion 0 ; 257 images ; pas de mags
    reset();
    state = 3;
    d = made();
    ext193c_demo11(&plot, 0);
    check(7, cam_set.flag == 0 && near_eq(cam_org.z, 70.0f) && cam_mode == 2);
    n = play(d, 2000);
    destroy(d);
    check(8, n == 257 && se_count[3] == 4 && se_count[2] == 1 && se_count[4] == 1 && se_count[5] == 1 &&
             hold_count[6] == 120 && vib == 8 && mags == 0 && cam_restored == 1 && lists_live == 0);

    // 9 : Demo11 : fondu de 192 à 203 (à 191 l'opacité vaut encore 1), rien dessiné ensuite
    check(9, fade_calls == 12 && !fade_bad && draws_obj[6] == 203 && last_frame[6] > 141.9f && last_frame[6] < 142.3f);

    // 10 : Demo11 : éclats 0x13C/0x13D toutes les 4 images après 184, 0x21C/0x21D deux fois ; un émetteur 0x21F
    //      (quatre fenêtres, dont deux jointives : il change de nœud sans être recréé)
    check(10, ptcl_once == 2 * 18 + 4 && ptcl_made - ptcl_once == 3 && ptcl_dropped == 3);

    // 11 : Demo15 : dix boîtes, paramètre 2, autour de la salle 2 ; l'âme part de l'angle 0x6000, rayon 230
    reset();
    state = 4;
    nwalls = 0;
    for (i = 0; i < 0x200; i++)
        map_csn_ctrl->entries[i] = 0;
    d = made();
    void *d15 = ext193c_demo15(&plot);
    ok = d15 == d && nwalls == 10;
    for (i = 0; i < 10; i++)
        ok &= walls[i].params[0] == 2 && walls[i].pos.x < -9800.0f && walls[i].pos.x > -10200.0f && walls[i].scale.x > 0.0f;
    ok &= walls[2].ang[1] == 0xD800 && near_eq(walls[9].scale.z, 120.0f) && near_eq(walls[0].pos.x, -10010.0f);
    check(11, ok && ptcl_made == 1 && cam_mode == -1);

    // 12 : personne près de l'âme : pas fini ; un joueur visé posé dessus : fini
    for (i = 0; i < 4; i++)
        present[i] = targetable[i] = here[i] = 0;
    step(d);
    ok = ext193c_demo15_done(d) == 0 && ext193c_demo15_done(0) == 0;
    present[1] = targetable[1] = 1;
    {
        float r = njSin(873 * 2) * 40.0f + 230.0f;      // position après deux images
        players[1].pos.x = OLGA193_ROOM2_X + njSin(0x6000 + 54 * 2) * r;
        players[1].pos.z = njCos(0x6000 + 54 * 2) * r + 20.0f;   // 20 de côté : touche
    }
    step(d);
    ok &= ext193c_demo15_done(d) == 1;
    players[1].pos.z += 10.0f;                          // 30 : ne touche plus
    step(d);
    ok &= ext193c_demo15_done(d) == 0;
    targetable[1] = 0;
    players[1].pos.z -= 30.0f;                          // dessus mais pas visé
    step(d);
    ok &= ext193c_demo15_done(d) == 0;
    // en ligne : la même place, remise d'un coup (docs/dc/566) ; le joueur est où l'âme sera à l'image 300
    ext193c_demo15_at(d, 299);
    targetable[1] = 1;
    {
        float r = njSin(873 * 300) * 40.0f + 230.0f;
        players[1].pos.x = OLGA193_ROOM2_X + njSin(0x6000 + 54 * 300) * r;
        players[1].pos.z = njCos(0x6000 + 54 * 300) * r + 20.0f;
    }
    step(d);
    ok &= ext193c_demo15_done(d) == 1;
    targetable[1] = 0;
    check(12, ok);

    // 13 : Demo15 : forme 1 à l'image 0 au centre de la salle 2 ; son entretenu à chaque image ; figée pendant une chaîne
    n = hold_count[7];
    photon = 1;
    step(d);
    photon = 0;
    check(13, n == 5 && hold_count[7] == 5 && near_eq(last_frame[3], 0.0f) && draws_obj[6] == 6 && !se_bad);

    // 14 : Demo15 ne finit pas seule ; elle part quand l'état change ; destruction : âme et boîtes rendues
    n = play(d, 3000);
    ok = n == 3000;
    for (i = 3; i < 0x1FF; i++)                         // une boîte déjà partie (sortie de zone) : on n'y touche pas
        map_csn_ctrl->entries[i] = map_csn_ctrl->entries[i + 1];
    ((DemoObj193 *)wall_objs[3])->flags = 0;
    state = 5;
    ok &= step(d) == 1;
    destroy(d);
    n = 0;
    for (i = 0; i < 10; i++)
        n += ((DemoObj193 *)wall_objs[i])->flags & 1;
    check(14, ok && n == 9 && ptcl_dropped == 1 && cam_restored == 0);

    // 15 : Demo20 : salle 2, motion 3 ; 407 images ; sons ; mags
    reset();
    state = 5;
    d = made();
    ext193c_demo20(&plot);
    check(15, cam_set.flag == 3 && near_eq(cam_org.x, OLGA193_ROOM2_X) && cam_mode == 2);
    n = play(d, 2000);
    check(16, n == 407 && se_count[8] == 1 && se_count[9] == 1 && se_count[10] == 1 && se_count[11] == 1 &&
             hold_count[12] == 407 && vib == 7 && !se_bad);

    // 17 : Demo20 : forme 1 jusqu'à 141, corps 2 dès 115, marque toujours, deux mags dès 386 ; fondus bien fermés
    check(17, draws_obj[3] == 141 && draws_obj[4] == 407 - 114 && draws_obj[12] == 407 && draws_obj[1] == 2 * (407 - 385) &&
             !fade_bad && fade_on_now == 0 && fade_calls == 27 + 27 + 14 && near_eq(last_frame[12], 284.0f));

    // 18 : Demo20 : particules : 4 bouffées, 9 émetteurs (un par fenêtre), tous jetés à la fin
    destroy(d);
    check(18, ptcl_once == 4 && ptcl_made - ptcl_once == 9 && ptcl_dropped == 9 && mags == 1 && cam_restored == 1 &&
             lists_live == 0);

    // 19 : Demo20 : les mags sont dessinés aux nœuds 4 et 5 (nœuds 72 et 75 du corps 2)
    check(19, near_eq(mag_pos[0].x, OLGA193_ROOM2_X) && near_eq(mag_pos[0].y, 720.0f) && near_eq(mag_pos[1].y, 750.0f));

    // 20 : Demo21 : origine bornée à 60 du centre de la salle 2 ; y du centre
    reset();
    state = 7;
    Vec3f p;
    p.x = OLGA193_ROOM2_X + 300.0f;
    p.y = 50.0f;
    p.z = 0.0f;
    d = made();
    ext193c_demo21(&plot, &p);
    ok = near_eq(cam_org.x, OLGA193_ROOM2_X + 60.0f) && near_eq(cam_org.y, 0.0f) && cam_set.flag == 1;
    destroy(d);
    p.x = OLGA193_ROOM2_X + 30.0f;
    p.z = -40.0f;
    d = made();
    ext193c_demo21(&plot, &p);
    ok &= near_eq(cam_org.x, OLGA193_ROOM2_X + 30.0f) && near_eq(cam_org.z, -40.0f);
    destroy(d);
    p.x = OLGA193_ROOM2_X + 42.0f;                      // à 70 : ramené à 60
    p.z = -56.0f;
    d = made();
    ext193c_demo21(&plot, &p);
    ok &= near_eq(cam_org.x, OLGA193_ROOM2_X + 36.0f) && near_eq(cam_org.z, -48.0f);
    destroy(d);
    d = made();
    ext193c_demo21(&plot, 0);
    ok &= near_eq(cam_org.x, OLGA193_ROOM2_X) && near_eq(cam_org.z, 0.0f);
    check(20, ok && zanzo_made == 4 && zanzo_parent == d && !zanzo_bad);
    destroy(d);

    // 21 : Demo21 : 714 images ; sons ; traîne nourrie de 430 à 713
    reset();
    d = made();
    ext193c_demo21(&plot, 0);
    present[0] = here[0] = 1;
    present[2] = here[2] = 1;
    players[0].entity_flags = players[2].entity_flags = 0;
    players[0].pos.x = players[2].pos.x = OLGA193_ROOM2_X;
    players[0].pos.z = players[2].pos.z = 6.4f;
    n = play(d, 2000);
    check(21, n == 714 && se_count[13] == 1 && se_count[14] == 2 && se_count[15] == 1 && hold_count[16] == 129 &&
             hold_count[17] == 100 && vib == 7 && !se_bad && zanzo_sets == 714 - 430 && !zanzo_bad);

    // 22 : la traîne va du nœud 2 au nœud 3 de l'arme, milieu entre les deux
    check(22, near_eq(zanzo_pts[0].y, 20.0f) && near_eq(zanzo_pts[2].y, 30.0f) && near_eq(zanzo_pts[1].y, 25.0f));

    // 23 : à l'image 570, seul le joueur local posé au point est renversé
    check(23, players[0].entity_flags == 0x600 && players[2].entity_flags == 0);

    // 24 : Demo21 : quatre modèles enchaînés avec fondus
    check(24, draws_obj[4] == 270 && draws_obj[5] == 300 - 258 && draws_obj[8] == 428 - 286 && draws_obj[13] == 714 - 427 &&
             !fade_bad && fade_on_now == 0 && near_eq(last_frame[13], 499.0f));

    // 25 : Demo21 : particules ; destruction : quatre émetteurs jetés, trois listes, caméra, mags
    destroy(d);
    check(25, ptcl_once == 1 + 4 + 2 + 142 && ptcl_made - ptcl_once == 4 && ptcl_dropped == 4 && lists_live == 0 &&
             mags == 1 && cam_restored == 1);

    // 26 : particules du lot : la table générée, sinon le repli ; les autres genres : la table du DC
    reset();
    state = 7;
    d = made();
    ext193c_demo21(&plot, 0);
    for (i = 0; i < 571; i++)
        step(d);
    ok = last_entry[0] == 0xE3;                         // 0xE3 : table du DC
    destroy(d);
    reset();
    state = 4;
    d = made();
    ext193c_demo15(&plot);
#ifdef SELFTEST_DC
    ok &= last_entry[0] == 0x121;                       // 0x225 sans disque : repli
#else
    ok &= last_entry[0] == 0x1000 + 9;                  // 0x225 : dixième genre du lot
#endif
    destroy(d);
    check(26, ok);

    // 27 : sans BML : rien n'est dessiné, rien ne plante
    reset();
    bml_on = 0;
    state = 1;
    d = made();
    ext193c_demo10(&plot);
    n = play(d, 2000);
    destroy(d);
    bml_on = 1;
    check(27, n == 500 && draws == 0 && node_cb_on == 0);

    // 28 : tas sale : tout est posé par la création (image et compteur à zéro)
    reset();
    state = 3;
    d = made();
    ext193c_demo11(&plot, 0);
    step(d);
    n = draws_obj[6] == 1 && near_eq(last_frame[6], 0.7f);
    state = 4;                                      // l'état change au milieu : elle finit sans rien dessiner
    check(28, n && step(d) == 1 && draws_obj[6] == 1);
    destroy(d);

    // 29 : tout bloc pris est rendu (hors particules, détruites par le jeu)
    check(29, lists_live == 0);
    return nres;
}

}
