// Phase 173, lot A (docs/dc/286-barba-ray.md) : essai de barba.cpp, barba_fx.cpp et crawfish.cpp sous qemu-sh4, sans
// le jeu. tools/dc/enemy173.py --selftest compile ce fichier avec les sources du lot (mwshc), les lie à 0x10001000 et
// lance le tout, deux fois : avec de fausses tables (écrites ici), puis SELFTEST_DC (bp_dc.cpp : replis). convert le
// lance une troisième fois avec SELFTEST_REAL et gc_data173.cpp, hors du dépôt : le combat simulé suit alors les vrais
// scripts des quatre difficultés.
// Les fonctions du jeu sont des bouchons : ceux de ce fichier imitent le jeu (motions d'après TObjMotion DC prouvé,
// arbre d'objets, matrices réduites à leur translation) ou notent leurs arguments ; les autres ne font rien.
// Ce qui n'est pas essayé : le vrai tunnel, les vraies collisions, le vrai dessin, le son, la mémoire du jeu.
// Pas dans le manifeste : ce n'est pas une source de l'extension.
// @cases 51
// @flags -O4
#include "include/enemy173.h"
#include "include/barba.h"
#include "include/barba173.h"

extern "C" {

// ---- globales du jeu ---------------------------------------------------------------------------
struct THeap { long f; };
struct WindowCtrl { char _pad_0000[0x20]; unsigned long block_flags; };
struct LightParams { Vec3f dir, vec; float specular, diffuse, ambient; };
struct DemoState { char kind, flag; unsigned short flags; };
struct DemoCam { char kind, flag; short f_02; float f_04, f_08; };
struct CsnHit { long f_00; Vec3f *point; };
struct DamageArg { long kind; float amount; };
static THeap heap0;
THeap *obj_heap = &heap0;
static BrObj root04, root07;
void *tl_04 = &root04, *tl_07 = &root07;
static WindowCtrl window0;
WindowCtrl *window_ctrl = &window0;
static BrObj radar0;
BrObj *rader_map_core = &radar0;
static BrState states[4];
BrState *map_enemy_states = states;
LightParams light_params_8C428D80;
void *light_cnk_simple;
unsigned long _nj_control_3d_flag_ = 0x401;
float _nj_unit_matrix_[16];
float game_camera[16];
unsigned long difficulty = 0;
static unsigned long dc_ptcl[0x180 * EXT173_PTCL_WORDS];
unsigned long *particle_entries = dc_ptcl;
static BrEnemy player;
unsigned long num_players = 1;
BrEnemy *entity_list[4] = { &player, 0, 0, 0 };
void *TObjEneDD_ST_vtable[2 + 110];
void *TObjEneDD_vtable[2 + 109];
void *TObjEnemy_vtable[2 + 89];
void *TObjEneDD_Damage_vtable[2 + 18];
void *TObject_vtable[2 + 5];
extern long ext173_tunnel_calls[4];

static unsigned long table[4 * EXT173_BP_WORDS];
#define ATTACK(n) (table + 36 + (n) * 12)
#define MOVE(n) (table + 128 + (n) * 12)
#if !defined SELFTEST_REAL && !defined SELFTEST_DC
static unsigned long particles[EXT173_PTCL_N * EXT173_PTCL_WORDS];
extern const unsigned long *const ext173_bp_table = table;
extern const unsigned long *const ext173_ptcl_table = particles;
// toutes les phases du script GC, à la suite, dans un ordre où les couloirs se tiennent
static const Script173 fake[] = {
    { 1, 0 }, { 3, 0 }, { 8, 0 }, { 5, 0 }, { 0xC, 0 }, { 4, 0 }, { 0xA, 0 }, { 5, 0 }, { 0xD, 0 }, { 6, 0 }, { 9, 0 }, { 0xE, 0 },
    { 0xB, 0 }, { 8, 0 }, { 0xF, 0 }, { 0x11, 0 }, { 0x13, 0 }, { 0x15, 0 }, { 4, 0 }, { 0x10, 0 }, { 0x12, 0 }, { 0x14, 0 },
    { 0x16, 0 }, { 0xE, 0 }, { 0x17, 0 }, { 0x18, 0 }, { 0x18, 0 }, { 0x19, 0 }, { 0xC, 0 }, { 0x28, 0 }, { 0x39, 0 }, { 0x3A, 1 },
    { 0x3B, 1 }, { 0x3C, 1 }, { 0x3D, 1 }, { 0x3F, 1 }, { 0x3E, 0 }, { 0x44, 0 }, { 0x42, 0 }, { 0x43, 0 }, { 0x36, 0 },
    { 0x29, 0 }, { 0x40, 1 }, { 0x41, 1 }, { 0x1E, 0 }, { 0x45, 0 } };
extern const Script173 *const ext173_scripts = fake;
#define FAKE_N (sizeof fake / sizeof fake[0])
extern const unsigned short ext173_script_first[5] = { 0, 0, 0, 0, FAKE_N };
extern const unsigned char ext173_craw_forms[EXT173_FORMS][9] = { { 1, 1, 1, 1, 1, 1, 1, 1, 1 }, { 1, 0, 2, 0, 1, 0, 2, 0, 0 } };
#define PLACES(x, z) { { x, z }, { x, z }, { x, z }, { x, z }, { x, z }, { x, z }, { x, z }, { x, z }, { x, z } }
extern const float ext173_craw_places[4][9][2] = { PLACES(65.0f, 0.0f), PLACES(-65.0f, 0.0f), PLACES(0.0f, 65.0f),
                                                   PLACES(0.0f, -85.0f) };
#endif

void stub_generic(void) {}

// divisions entières de la bibliothèque (8C18ECD0 __l_divs, __l_mods) : r4 / r5, sans '/' ni '%'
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
long _l_divs(long a, long b) {
    unsigned long r, q = udiv(a < 0 ? -a : a, b < 0 ? -b : b, &r);
    return (a < 0) != (b < 0) ? -(long)q : (long)q;
}
long _l_mods(long a, long b) {
    unsigned long r;
    udiv(a < 0 ? -a : a, b < 0 ? -b : b, &r);
    return a < 0 ? -(long)r : (long)r;
}

// ---- mémoire : cases de 0x200, plus quelques grandes -------------------------------------------
static char slots[1024][0x200], big[80][0x1000];
static char used[1024], big_used[80];
static long live, live_max, bad_free;
static unsigned long bytes, bytes_max;              // tas du jeu : objets du lot, sans le BML
static unsigned short slot_size[1024], big_size[80];
static void *take(unsigned long n) {
    long i;
    char *p = 0;
    if (n > 0x200) {
        for (i = 0; i < 80 && big_used[i]; i++)
            ;
        if (i < 80 && n <= 0x1000) {
            big_used[i] = 1;
            big_size[i] = (unsigned short)n;
            p = big[i];
        }
    } else {
        for (i = 0; i < 1024 && used[i]; i++)
            ;
        if (i < 1024) {
            used[i] = 1;
            slot_size[i] = (unsigned short)n;
            p = slots[i];
        }
    }
    if (p == 0)
        return 0;
    for (unsigned long k = 0; k < n; k++)
        p[k] = 0x5A;                                // mémoire sale : un champ oublié se voit
    if (++live > live_max)
        live_max = live;
    if ((bytes += n) > bytes_max)
        bytes_max = bytes;
    return p;
}
static void give(void *q) {
    char *p = (char *)q, *u;
    long k;
    if (p >= slots[0] && p < slots[0] + sizeof slots)
        u = &used[k = (p - slots[0]) / 0x200], bytes -= slot_size[k];
    else if (p >= big[0] && p < big[0] + sizeof big)
        u = &big_used[k = (p - big[0]) / 0x1000], bytes -= big_size[k];
    else {
        bad_free++;
        return;
    }
    if (!*u)
        bad_free++;
    *u = 0;
    live--;
}
void *THeap_heap_alloc(THeap *h, unsigned long n) { return take(n); }
void THeap_heap_free(THeap *h, void *p) { give(p); }
void *syMalloc_wrap(unsigned long n) { return take(n); }
static void zero(void *p, unsigned long a, unsigned long b) {
    for (; a < b; a++)
        ((char *)p)[a] = 0;
}

// ---- arbre d'objets : +0x08 précédent (en boucle), +0x0C suivant, +0x14 premier enfant ----------------------------------------
typedef void (*Fn)(void *);
typedef void *(*Dtor)(void *, short);
typedef void (*PhaseFn)(void *, long, long);
#define PREV(o) (*(BrObj **)((char *)(o) + 0x08))
#define NEXT(o) (*(BrObj **)((char *)(o) + 0x0C))
#define CHILD(o) (*(BrObj **)((char *)(o) + 0x14))
// comme le jeu (8C0330E4) : le « précédent » du premier enfant est le dernier
static void link(BrObj *o, BrObj *p) {
    BrObj *f = p ? CHILD(p) : 0;
    o->parent = p;
    NEXT(o) = 0;
    if (f) {
        PREV(o) = PREV(f);
        NEXT(PREV(f)) = o;
        PREV(f) = o;
    } else {
        PREV(o) = o;
        if (p)
            CHILD(p) = o;
    }
}
static void unlink(BrObj *o) {
    BrObj *f = o->parent ? CHILD(o->parent) : 0;
    if (f == 0)
        return;
    if (f == o) {
        CHILD(o->parent) = NEXT(o);
        if (NEXT(o))
            PREV(NEXT(o)) = PREV(o);
    } else {
        NEXT(PREV(o)) = NEXT(o);
        PREV(NEXT(o) ? NEXT(o) : f) = PREV(o);
    }
}
void *TObject_ctor(void *o, void *parent) {
    zero(o, 0, 0x20);
    ((BrObj *)o)->vt = TObject_vtable;
    link((BrObj *)o, (BrObj *)parent);
    return o;
}
void *TObject_dtor(void *v, short del) {
    BrObj *o = (BrObj *)v;
    while (CHILD(o))
        ((Dtor)CHILD(o)->vt[2])(CHILD(o), 1);
    unlink(o);
    if (del > 0)
        give(o);
    return o;
}
void TObject_run_tasks(void *v) {
    BrObj *c = CHILD(v), *n;
    for (; c; c = n) {
        if (!(c->flags & 1)) {
            ((Fn)c->vt[2 + 1])(c);
            TObject_run_tasks(c);
        }
        n = NEXT(c);
        if (c->flags & 1)
            ((Dtor)c->vt[2])(c, 1);
    }
}
void TObject_set_parent(void *v, void *parent) {
    unlink((BrObj *)v);
    link((BrObj *)v, (BrObj *)parent);
}
static long count_children(void *v) {
    long n = 0;
    for (BrObj *c = CHILD(v); c; c = NEXT(c))
        n++;
    return n;
}
void TObject_render_nodes(void *v) {
    for (BrObj *c = CHILD(v); c; c = NEXT(c))
        if (!(c->flags & 0x11))
            ((Fn)c->vt[2 + 2])(c), TObject_render_nodes(c);
}
static long ents;
void *TObjEneDD_ctor(void *o, void *parent) {
    TObject_ctor(o, parent);
    zero(o, 0x20, 0x3A8);
    ((BrEnemy *)o)->phase = 0x41A3;                 // le vrai constructeur laisse la phase telle que le tas la donne
    ents++;
    return o;
}
void *TObjEneDD_dtor(void *o, short del) { ents--; return TObject_dtor(o, del); }
void *TObjEneDD_ST_ctor(void *o, void *parent) { TObjEneDD_ctor(o, parent); zero(o, 0x3A8, 0x3DC); return o; }
void *TObjEneDD_ST_dtor(void *o, short del) { return TObjEneDD_dtor(o, del); }
void *TObjEnemy_ctor(void *o, void *parent) { return TObjEneDD_ctor(o, parent); }
void *TObjEnemy_dtor(void *o, short del) { return TObjEneDD_dtor(o, del); }
static long sph_live;
static BrSphere *sphere_new(BrSphere *s) {
    BrSphere *p = (BrSphere *)take(sizeof(BrSphere));
    *p = *s;
    sph_live++;
    return p;
}
void entity_free_collision_spheres(void *e) {
    if (((BrEnemy *)e)->spheres) {
        give(((BrEnemy *)e)->spheres);
        sph_live--;
    }
    ((BrEnemy *)e)->spheres = 0;
}
void *entity_alloc_collision_spheres(void *e, BrSphere *s, long n) { return ((BrEnemy *)e)->spheres = sphere_new(s); }
void TObjEnemy_setup_collision_spheres(void *e, BrSphere *s, long n) { ((BrEnemy *)e)->spheres = sphere_new(s); }
void *TObjEneDD_Damage_ctor(void *o, void *parent, void *owner) {
    static BrSphere s0 = { { 0.0f, 0.0f, 0.0f }, 1.0f };
    TObject_ctor(o, parent);
    zero(o, 0x20, 0xE8);
    ((BrBullet *)o)->owner = owner;
    ((BrBullet *)o)->spheres = sphere_new(&s0);
    return o;
}
void *TObjEneDD_Damage_dtor(void *o, short del) {
    give(((BrBullet *)o)->spheres);
    sph_live--;
    return TObject_dtor(o, del);
}

// ---- motions : même suite que TObjMotion::advance_motion DC (decomp/tests/mwshc/units/TObjMotion.cpp) --------
static NjMotion mo[27] = {
    { 0, 15 }, { 0, 16 }, { 0, 20 }, { 0, 26 }, { 0, 21 }, { 0, 60 }, { 0, 60 }, { 0, 200 }, { 0, 150 }, { 0, 33 }, { 0, 40 }, { 0, 34 },
    { 0, 80 }, { 0, 40 }, { 0, 80 }, { 0, 40 }, { 0, 50 }, { 0, 30 }, { 0, 31 }, { 0, 30 }, { 0, 21 },
    { 0, 16 }, { 0, 20 }, { 0, 21 }, { 0, 15 }, { 0, 20 }, { 0, 42 } };
struct Anim {
    char _pad_0000[0xE8];
    unsigned long ctrl, flags;
    short index, loaded;
    long mode;
    float frame, count, speed, def;
    long pending;
    long f_10C;
    BrMotionDef *table;
    MotionEntry *list;
};
void TObjMotion_set_motion(void *o, short i) {
    Anim *a = (Anim *)o;
    a->index = a->loaded = i;
    a->speed = a->table[i].speed;
    a->mode = a->table[i].mode;
    a->count = (float)(long)a->list[a->table[i].bml].motion->nb_frame;
    a->frame = 0.0f;
    a->flags = a->table[i].flags;
    a->def = 0.2f;
}
static void change_motion(Anim *a, short i) {
    a->flags = a->table[i].flags;
    if ((a->ctrl & 1) || (a->flags & 0x80000000)) {
        a->ctrl &= ~0x10;
        TObjMotion_set_motion(a, i);
        return;
    }
    a->ctrl &= ~0x10;
    a->mode = 4;
    a->pending = a->table[i].mode;
    a->frame = 0.0f;
    a->count = (float)(long)a->list[a->table[i].bml].motion->nb_frame;
    a->speed = a->def;
    a->loaded = i;
}
void TObjMotion_advance_motion(void *o) {
    Anim *a = (Anim *)o;
    a->frame += a->speed;
    float last = a->count - 1.0f;
    a->ctrl &= ~0x2A;
    if (a->index != a->loaded)
        change_motion(a, a->index);
    switch (a->mode) {
    case 1:
        if (a->frame >= a->count)
            a->frame -= a->count;
        break;
    case 2:
        if (a->frame >= last) {
            a->index = a->table[a->index].next;
            change_motion(a, a->index);
        }
        break;
    case 3:
        if (a->frame >= last) {
            a->mode = 5;
            a->frame -= a->speed;
            a->speed = 0.0f;
            a->ctrl |= 0x30;
        }
        break;
    case 4:
        if (a->frame >= 1.0f) {
            a->frame = 0.0f;
            a->speed = a->table[a->index].speed;
            a->mode = a->pending;
        }
        break;
    }
}
long TObjMotion_frame_reached(void *o, float f) {
    Anim *a = (Anim *)o;
    return a->frame < f && f <= a->frame + a->speed;
}

// ---- calcul ------------------------------------------------------------------------------------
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
float atan2f(float y, float x) {
    float ay = y < 0.0f ? -y : y, ax = x < 0.0f ? -x : x, z, r;
    if (ax == 0.0f && ay == 0.0f)
        return 0.0f;
    z = ay < ax ? ay / ax : ax / ay;
    r = z / (1.0f + 0.28f * z * z);
    if (ay >= ax)
        r = 1.5707963f - r;
    if (x < 0.0f)
        r = 3.14159265f - r;
    return y < 0.0f ? -r : r;
}
float njSqrt(float x) { return sq(x); }
float vec3_normalize_safe(Vec3f *v) {
    float d = sq(v->x * v->x + v->y * v->y + v->z * v->z);
    if (d > 0.0f) {
        v->x /= d;
        v->y /= d;
        v->z /= d;
    }
    return d;
}
float vec3_normalize_xz(Vec3f *v) {
    float d = sq(v->x * v->x + v->z * v->z);
    if (d > 0.0f) {
        v->x /= d;
        v->z /= d;
    }
    return d;
}
static long g_rand = -1;                            // valeur imposée, ou -1
static unsigned long seed = 1234567;
long rand(void) {
    if (g_rand >= 0)
        return g_rand;
    seed = seed * 1103515245 + 12345;
    return seed >> 16 & 0x7FFF;
}
void vec3_to_angles_bams(Vec3f *v, long *ax, long *az) { *ax = *az = 0; }
void rotate_point_2d(float *x, float *z, long a) {
    float s = njSin(a), c = njCos(a), t = *x * c + *z * s;
    *z = *z * c - *x * s;
    *x = t;
}
static float absf(float x) { return x < 0.0f ? -x : x; }

// ---- matrices réduites à leur translation ------------------------------------------------------------
static Vec3f mstack[16];
static long mp, mp_bad;
static float motion_y;
void njPushMatrixEx(void) { mstack[mp + 1] = mstack[mp]; if (++mp > 14) mp_bad++; }
void njPushMatrix(void *m) { njPushMatrixEx(); mstack[mp].x = mstack[mp].y = mstack[mp].z = 0.0f; }
void njPopMatrixEx(void) { if (--mp < 0) { mp = 0; mp_bad++; } }
void njUnitMatrix(void *m) { mstack[mp].x = mstack[mp].y = mstack[mp].z = 0.0f; }
void njTranslate(void *m, float x, float y, float z) { mstack[mp].x += x; mstack[mp].y += y; mstack[mp].z += z; }
void njTranslateEx(Vec3f *v) { njTranslate(0, v->x, v->y, v->z); }
void njMultiMatrix(void *m, void *n) { float *f = (float *)n; njTranslate(0, f[12], f[13], f[14]); }
void njGetMatrix(void *m) {
    float *f = (float *)m;
    for (long i = 0; i < 16; i++)
        f[i] = i % 5 == 0 ? 1.0f : 0.0f;
    f[12] = mstack[mp].x;
    f[13] = mstack[mp].y;
    f[14] = mstack[mp].z;
}
void njCalcPoint(void *m, const Vec3f *v, Vec3f *o) {
    float x = v->x + mstack[mp].x, y = v->y + mstack[mp].y, z = v->z + mstack[mp].z;
    o->x = x;
    o->y = y;
    o->z = z;
}
void njCalcVector(void *m, const Vec3f *v, Vec3f *o) { Vec3f t = *v; *o = t; }
void njCnkMotionTranslate(void *m, NjObject *o, long a) { mstack[mp].y += motion_y; }
void enemy_camera_calc_point(const Vec3f *p, Vec3f *o) { njCalcPoint(0, p, o); }

// ---- jeu ---------------------------------------------------------------------------------------
static long bml_fail, bml_released, lists, lights, light_on, reward, quest, cleared, v81, interaction, cam_mode, cam_back;
static long quakes, chain, edit, strikes, strike2, shadows, draws, draws_multi, bp_idx[16], bp_n, drops_made, regs, floor_hit;
static long hidden, shown, atk_bad, poison, paralysis, hurt_calls, probe_hit, models_drawn, faded, locks;
static Vec3f reward_at, strike_at, hit_at;
static float strike_power, strike2_radius;
static void *cur_attack;
static const BmlDesc173 *desc_boss, *desc_craw;
static DemoState demo0;
static DemoCam demo_set;
static NjTexName tex[3];
static NjTexList texlist0 = { tex, 3 };
static NjObject body[0x90], tent[15], helm[29], shellb[7 + 27], one[4];
static BmlEntry ents_boss[6], ents_craw[2];
static MotionEntry list_boss[21], list_craw[6];
static long se_n[32], ptcl_n[0x18], ptcl_live;

void TBinModel_load_bml(void *m, long flags, const void *d, long a, long b, long c) {
    BinModel *bm = (BinModel *)m;
    const BmlDesc173 *ds = (const BmlDesc173 *)d;
    if (ds->motion_count == 21) {
        desc_boss = ds;
        if (bml_fail & 1)
            return;
        bm->entry = ents_boss;
        bm->motion = list_boss;
    } else {
        desc_craw = ds;
        if (bml_fail & 2)
            return;
        bm->entry = ents_craw;
        bm->motion = list_craw;
    }
}
void TBinModel_release(void *m, long a) { bml_released++; give(m); }
NjObject *object_tree_get_node(NjObject *root, long n) { return root == body && n < 0x90 ? &body[n] : 0; }
static void *bp_get(long k, unsigned long *p) { bp_idx[bp_n++ & 15] = k; return p; }
void *battle_param_get_stats(long k) { return bp_get(k, table); }
void *battle_param_get_attack_data(long k) { return bp_get(k, ATTACK(k >= 0xF ? k - 0xF : k - 5)); }
void *battle_param_get_resist_data(long k) { return bp_get(k, table + 96); }
void *battle_param_get_movement_data(long k) { return bp_get(k, MOVE(k == 0xF ? 0 : k - 7)); }

void *IntList_ctor(void *l, long n) { lists++; return l; }
void *IntList_dtor(void *l, short del) { lists--; if (del > 0) give(l); return l; }
void *multi_light_alloc(void) { lights++; return &lights; }
void multi_light_free(void *l) { lights--; }
void multi_light_switch_on(void *l) { light_on = 1; }
void multi_light_switch_off(void *l) { light_on = 0; }

void TObjEnemy_call_init_from_enemy_entry(void *o, void *rec) {
    BrEnemy *e = (BrEnemy *)o;
    e->set_index = *(short *)rec;
    e->entity_id = 0x1000;
}
void TObjEnemy_init_as_child(void *o, void *parent) {}
static void craw_init(void *o, void *rec) {
    BrEnemy *e = (BrEnemy *)o;
    char *r = (char *)rec;
    e->set_index = *(short *)r;
    e->entity_id = *(unsigned short *)(r + 6);
    e->pos = *(Vec3f *)(r + 0x10);
    e->angle_y = *(long *)(r + 0x20);
    e->entry_param1 = *(float *)(r + 0x28);
}
void entity_register(void *e) { regs++; }
void TObjEnemy_init_battle_params(void *o, void *s, void *a, void *r) {
    ((BrEnemy *)o)->max_hp = ((BrEnemy *)o)->current_hp = 100;
    if (((BrEnemy *)o)->motion_table && ((BrEnemy *)o)->entity_id == 0x1000)
        cur_attack = a;
}
void TObjEnemy_reload_battle_params_keep_hp(void *o, void *s, void *a, void *r) {
    if (((BrEnemy *)o)->entity_id == 0x1000)
        cur_attack = a;
}
static long phase_seen[0x46], phase_frames[0x46], unknown_phase, end_lane;
static Vec3f end_at;                                // couloir et position à la sortie de la dernière phase
void TObjEnemy_set_phase(void *o, long p) {
    BrEnemy *e = (BrEnemy *)o;
    ((PhaseFn)e->o.vt[2 + 93])(e, e->phase, 5);
    end_lane = ((Barba *)e)->lane;
    end_at = e->pos;
    ((PhaseFn)e->o.vt[2 + 93])(e, p, 4);
    e->phase = (short)p;
    if (p >= 0 && p < 0x46)
        phase_seen[p]++;
    else
        unknown_phase++;
}
void TObjEnemy_clear_damage_state(void *e) {}
static long was_hit(void *v) { return ((BrEnemy *)v)->current_hp != ((BrEnemy *)v)->max_hp; }
static long update_hit(void *v) {                   // TObjEneDD::update réduit au coup reçu
    if (was_hit(v))
        ((Fn)VT173(v, 70))(v);
    return 0;
}
static long v_one(void) { return 1; }
static void v_hide(void *e) { hidden++; ((BrEnemy *)e)->entity_flags |= EF_HIDDEN; ((BrEnemy *)e)->spheres->flags &= ~1; }
static void v_show(void *e) { shown++; ((BrEnemy *)e)->entity_flags &= ~EF_HIDDEN; ((BrEnemy *)e)->spheres->flags |= 1; }
static void v_air(void *e) { ((BrEnemy *)e)->spheres->flags = (((BrEnemy *)e)->spheres->flags & ~2) | 4; }
static void v_ground(void *e) { ((BrEnemy *)e)->spheres->flags = (((BrEnemy *)e)->spheres->flags & ~4) | 2; }
static void v_81(void *e, long k) { v81 += k == 0; }
void TObjEneDD_enable_hit_spheres(void *e) { ((BrEnemy *)e)->spheres->flags |= 1; }
void TObjEneDD_disable_hit_spheres(void *e) { ((BrEnemy *)e)->spheres->flags &= ~1; }
void entity_spheres_place_from_offsets(void *e, Vec3f *p) { ((BrEnemy *)e)->spheres->world = *p; }
void entity_update_collision_spheres_matrix(void *e) { ((BrEnemy *)e)->spheres->world = ((BrEnemy *)e)->pos; }
void entity_update_collision_spheres(void *e) { ((BrEnemy *)e)->spheres->world = ((BrEnemy *)e)->pos; }
void collision_sphere_set_high_mask(BrSphere *s) { s->flags = (s->flags & ~2) | 4; }
void collision_sphere_set_low_mask(BrSphere *s) { s->flags = (s->flags & ~4) | 2; }
void TObjEneDD_ST_set_target_player(void *e, void *p) { ((Barba *)e)->target_entity = (BrEnemy *)p; ((Barba *)e)->target_id = ((BrEnemy *)p)->entity_id; }
void TObjEneDD_ST_clear_target(void *e) { ((Barba *)e)->target_entity = 0; ((Barba *)e)->target_id = 0xFFFF; }
void TObjEneDD_ST_set_target_id(void *e, unsigned long id) {
    ((Barba *)e)->target_id = (unsigned short)id;
    ((Barba *)e)->target_entity = id == 0 && num_players ? &player : 0;
}
// réseau : ce que le chef envoie est noté, puis rejoué chez l'autre
long current_floor, local_slot;
extern void (*ext365_boss_net)(void *cmd);
static long clock, online, chief, sent_n, sent_bad;
static struct { long at, w[4]; } sent[400];
long is_online_game(void) { return online; }
long boss_is_floor_leader(void) { return chief; }
void send_subcommand_immediate(void *cmd) {
    long *w = (long *)cmd;
    unsigned char *c = (unsigned char *)cmd;
    sent_bad += !online || !chief || c[0] != 0x19 || c[1] != 4 || *(unsigned short *)(c + 2) != 0x1000;
    if (chief && sent_n < 400) {
        sent[sent_n].at = clock;
        for (long i = 0; i < 4; i++)
            sent[sent_n].w[i] = w[i];
        sent_n++;
    }
}
long entity_is_alive(void *e) { return e != 0; }
long entity_is_active_target(void *e) { return e != 0; }
float entity_rand_float(void *e) { return (float)rand() / 32768.0f; }
void enemy_on_defeated(void *o) { reward++; reward_at = ((BrEnemy *)o)->pos; }
void entity_send_set_entry_cleared(void *e) { cleared++; }
void quest_flag_set_or_send(long f) { quest = f; }
long boss_any_player_in_photon_chain(void) { return chain; }
void LockOn_offer_object_as_target_wrap(void *e) { locks++; }
void vec3_scale_distance_from_camera(Vec3f *p, Vec3f *out, float k) { *out = *p; }
static long both;                                   // le joueur 1 est là aussi, au même endroit
BrEnemy *get_player_by_id(long id) { return (id == 0 || (id == 1 && both)) && num_players ? &player : 0; }
void attack_probe_strike_at_point_listed(void *e, Vec3f *p, AttackDesc173 *d, void *l) {
    strikes++;
    strike_at = *p;
    strike_power = d->power;
    atk_bad += cur_attack != (void *)br_bp.attack[AT_BODY] || d->radius != 16.0f || l == 0;
}
void attack_probe_strike2_at_point(void *e, Vec3f *p, AttackDesc173 *d) {
    strike2++;
    strike_at = *p;
    strike2_radius = d->radius;
    atk_bad += cur_attack != (void *)br_bp.attack[AT_TENTACLE];
}
long attack_probe_hit_targets_simple(void *probe, const void *f, AttackDesc173 *d) {
    Vec3f *p = &((BrBullet *)probe)->pos;
    float x = p->x - player.pos.x, z = p->z - player.pos.z;
    strike_power = d->power;
    if (x * x + z * z > 64.0f)
        return 0;
    probe_hit++;
    return 1;
}
long entity_find_floor(void *e, Vec3f *p, Vec3f *n) { n->y = 1.0f; return 1; }
long find_floor_below_point(Vec3f *p, Vec3f *out) { *out = *p; return 1; }
CsnHit *csnVector(Vec3f *a, Vec3f *b, long mask) {     // pont du radeau : y = 0 entre z -90 et 90
    static CsnHit h = { 0, &hit_at };
    float k = a->y / (a->y - b->y);
    hit_at.x = a->x + (b->x - a->x) * k;
    hit_at.y = 0.0f;
    hit_at.z = a->z + (b->z - a->z) * k;
    floor_hit = a->y > 0.0f && b->y < 0.0f && hit_at.z > -90.0f && hit_at.z < 90.0f;
    return floor_hit ? &h : 0;
}
long is_edit_mode(void) { return edit; }
void camera_quake(long k) { quakes++; }
void camera_set_mode(long m) { cam_mode = m; }
void camera_restore_player_mode(void) { cam_mode = 0; cam_back++; }
DemoState *demo_camera_get_params(void) { return &demo0; }
void demo_camera_set_params(DemoCam *p, long fov) { demo_set = *p; demo0.flags = 0; }
void local_player_request_interaction_phase(void) { interaction++; }
void local_player_end_interaction_phase(void) { interaction--; }
static void sound(long id) { if ((unsigned long)(id - EXT173_SE) > 20) atk_bad++; else se_n[id - EXT173_SE]++; }
long snd_play_se_at_pos(long id, Vec3f *p, long a, long b) { sound(id); return 0; }
long snd_play_se_for_owner(long id, void *o, Vec3f *p, long a, long b) { sound(id); return 0; }
long entity_find_nearest_player_in_view(void *e, Vec3f *out, float range) {
    if (num_players == 0)
        return 0xFFFF;
    out->x = player.pos.x - ((BrEnemy *)e)->pos.x;
    out->y = 0.0f;
    out->z = player.pos.z - ((BrEnemy *)e)->pos.z;
    return 0;
}
static long craw_floor(void *e, Vec3f *p) { return absf(p->x) <= 76.0f && absf(p->z) <= 76.0f; }
// joueur
static long p_find(void *t, void *src, float k) { return 1; }
static float p_take(void *t, void *src, float k) { hurt_calls++; return 1.0f; }
static float p_receive(void *t, void *src, BrSphere *s, DamageArg d) {
    poison += d.kind == 0xF && d.amount == 100.0f;
    paralysis += d.kind == (difficulty == 3 ? 0x10 : 0x12) && d.amount == 100.0f;
    return 1.0f;
}
static long p_roll(void *t, void *src, long s, float k) { return 1; }
static void *player_vt[2 + 89];
static BrSphere player_sphere = { { 0.0f, 0.0f, 0.0f }, 5.0f };

// particules : mode 1 une image ; émetteur jusqu'au drapeau 1 ou à la limite ; own 1 : gouttes filles
static void *ptcl_vt[2 + 5], *goutte_vt[2 + 5];
struct Ptcl { BrObj o; long mode, limit, own, quiet; char _p[0x48 - 0x30]; float vz; };
static void *ptcl_dtor(void *o, short del) { ptcl_live--; return TObject_dtor(o, del); }
static void *goutte_dtor(void *o, short del) { return TObject_dtor(o, del); }
static void goutte_run(void *o) { if (++((Ptcl *)o)->limit > 5) ((BrObj *)o)->flags |= 1; }
static void ptcl_run(void *v) {
    Ptcl *c = (Ptcl *)v;
    if (c->own && !c->quiet) {
        Ptcl *g = (Ptcl *)take(sizeof(Ptcl));
        if (g) {
            TObject_ctor(g, c);
            g->o.vt = goutte_vt;
            g->limit = 0;
            g->vz = 0.0f;
            drops_made++;
        }
    }
    c->quiet = 0;
    if (c->mode == 1 || (c->limit && --c->limit == 0))
        c->o.flags |= 1;
}
void *TParticleCtrl_ctor4(void *o, Vec3f *p, const long *ang, const void *entry, long mode, long a, long limit, long own,
                          unsigned short flags) {
    Ptcl *c = (Ptcl *)o;
    TObject_ctor(c, &root07);
    c->o.vt = ptcl_vt;
    c->mode = mode;
    c->limit = limit;
    c->own = own;
    c->quiet = 0;
    ptcl_live++;
    if (ext173_ptcl_table) {
        long k = ((const unsigned long *)entry - ext173_ptcl_table) / EXT173_PTCL_WORDS;
        if (k >= 0 && k < EXT173_PTCL_N)
            ptcl_n[k]++;
    }
    return c;
}
void TParticleCtrl_suppress_emission(void *c) { ((Ptcl *)c)->quiet = 1; }

// ---- dessin : le corps ondule ; il suit la position du boss ----------------------------------------------
static void (*node_cb)(void);
static long eval_bad, plates_seen, shell_seen;
void set_object_node_callback(void (*cb)(void)) { node_cb = cb; }
static void draw_body(void) {
    Vec3f base = mstack[mp];
    long p = 0;
    for (long n = 0; n < 0x80; n++) {
        mstack[mp] = base;
        mstack[mp].y += 8.0f * njSin(clock * 0x500 + n * 0x900);
        mstack[mp].z += 60.0f - (float)n;
        if (node_cb)
            node_cb();
        p += (body[n].evalflags & 8) != 0;
        eval_bad += body[n].model == 0 && !(body[n].evalflags & 8);
        eval_bad += n >= 0x18 && body[n].model && (body[n].evalflags & 8);   // un os caché : ses sommets manquent aux surfaces
    }
    mstack[mp] = base;
    plates_seen = p;
    shell_seen = body[0x4D].child == &body[0x4E];
    draws++;
}
void entity_draw_simple_motion(void *e) {
    if (((BrEnemy *)e)->entity_id == 0x1000)
        draw_body();
}
void entity_draw_simple_multi_motion(void *e) { draws_multi++; draw_body(); }
void draw_ground_shadow_at(Vec3f *p, Vec3f *n, long a, Vec3f *s) { shadows++; }
void njCnkSimpleDrawModel(void *m) { models_drawn++; eval_bad += m == 0; }
void njCnkSimpleDrawObject(NjObject *o) { models_drawn++; }
void njCnkSimpleDrawMotion(NjObject *o, void *m, float f) {
    models_drawn++;
    eval_bad += m == 0 || f < 0.0f || f > (float)(long)((NjMotion *)m)->nb_frame;
}
void njSetConstantMaterial(const float *argb) { faded++; eval_bad += argb[0] < 0.0f || argb[0] > 1.0f; }

// ---- essai -------------------------------------------------------------------------------------
static unsigned long *selftest_buf;
static long nres;
static void check(long k, long ok) { selftest_buf[nres++] = k << 1 | (ok != 0); }
static long near_eq(float a, float b) { return absf(a - b) < 0.02f; }

static void init(void) {
    long i, k;
    for (i = 2; i < 112; i++)
        TObjEneDD_ST_vtable[i] = (void *)stub_generic;
    for (i = 2; i < 91; i++)
        TObjEnemy_vtable[i] = player_vt[i] = (void *)stub_generic;
    for (i = 2; i < 7; i++)
        TObject_vtable[i] = ptcl_vt[i] = goutte_vt[i] = (void *)stub_generic;
    for (i = 2; i < 20; i++)
        TObjEneDD_Damage_vtable[i] = (void *)stub_generic;
    TObject_vtable[2] = (void *)TObject_dtor;
    TObjEneDD_ST_vtable[2 + 11] = TObjEnemy_vtable[2 + 11] = (void *)v_one;
    TObjEneDD_ST_vtable[2 + 41] = (void *)was_hit;
    TObjEneDD_ST_vtable[2 + 81] = (void *)v_81;
    TObjEneDD_ST_vtable[2 + 89] = (void *)update_hit;
    TObjEneDD_ST_vtable[2 + 99] = (void *)TObjEneDD_enable_hit_spheres;
    TObjEneDD_ST_vtable[2 + 100] = (void *)TObjEneDD_disable_hit_spheres;
    TObjEneDD_ST_vtable[2 + 101] = (void *)v_hide;
    TObjEneDD_ST_vtable[2 + 102] = (void *)v_show;
    TObjEneDD_ST_vtable[2 + 103] = (void *)v_air;
    TObjEneDD_ST_vtable[2 + 104] = (void *)v_ground;
    for (i = 0; i < 111; i++)
        TObjEneDD_vtable[i] = TObjEneDD_ST_vtable[i];
    TObjEneDD_ST_vtable[2 + 93] = TObjEneDD_vtable[2 + 93] = 0;
    TObjEnemy_vtable[2 + 19] = (void *)craw_floor;
    TObjEnemy_vtable[2 + 88] = (void *)craw_init;
    ptcl_vt[2] = (void *)ptcl_dtor;
    ptcl_vt[3] = (void *)ptcl_run;
    goutte_vt[2] = (void *)goutte_dtor;
    goutte_vt[3] = (void *)goutte_run;
    player_vt[2 + 22] = (void *)p_find;
    player_vt[2 + 24] = (void *)p_take;
    player_vt[2 + 25] = (void *)p_receive;
    player_vt[2 + 29] = (void *)p_roll;
    player.o.vt = player_vt;
    player.spheres = &player_sphere;
    for (i = 0; i < 0x90; i++) {
        body[i].evalflags = 0;
        body[i].model = body;
    }
    body[0x4D].child = &body[0x4E];
    for (i = 0; i < 12; i++)
        tent[i].child = &tent[i + 1];
    tent[12].sibling = &tent[13];
    for (i = 0; i < 14; i++) {
        tent[i].model = tent;
        tent[i].evalflags = 7;
        tent[i].pos.x = 10.0f;
    }
    helm[0].evalflags = shellb[0].evalflags = 0xF;
    helm[0].child = &helm[1];
    for (i = 1; i < 29; i++) {
        helm[i].model = helm;
        helm[i].pos.x = (float)(i - 14);
        helm[i].pos.y = 5.0f;
        helm[i].pos.z = 3.0f;
        helm[i].sibling = i < 28 ? &helm[i + 1] : 0;
    }
    static const char pieces[6] = { 4, 5, 5, 5, 4, 4 };
    NjObject *o = &shellb[7];
    shellb[0].child = &shellb[1];
    for (i = 0; i < 6; i++) {
        shellb[1 + i].evalflags = 0xF;
        shellb[1 + i].child = o;
        shellb[1 + i].sibling = i < 5 ? &shellb[2 + i] : 0;
        for (k = 0; k < pieces[i]; k++, o++) {
            o->model = shellb;
            o->pos.x = (float)(k - 2);
            o->pos.z = 1.0f;
            o->sibling = k < pieces[i] - 1 ? o + 1 : 0;
        }
    }
    NjObject *roots[6] = { body, tent, helm, shellb, one, one + 1 };
    for (i = 0; i < 6; i++) {
        ents_boss[i].object = roots[i];
        ents_boss[i].texlist = i ? 0 : &texlist0;
    }
    for (i = 0; i < 2; i++)
        ents_craw[i].object = &one[2 + i];
    ents_craw[0].texlist = &texlist0;
    for (i = 0; i < 21; i++)
        list_boss[i].motion = &mo[i];
    for (i = 0; i < 6; i++)
        list_craw[i].motion = &mo[21 + i];
    for (i = 0; i < 4; i++) {
        unsigned long *p = table + i * EXT173_BP_WORDS + 128;
        ((float *)p)[0] = 250.0f;
        ((float *)p)[1] = 120.0f;
        p[6] = 2000;
        p[7] = 950;
        p[8] = 1600;
        ((float *)p)[12] = 1.0f;
        p[12 + 6] = 30;
        ((float *)p)[24] = 1.0f;
        p[24 + 6] = 30;
    }
}

static Barba *make(long set) {
    static short rec[0x20];
    rec[0] = (short)set;
    player.pos.x = 20.0f;
    player.pos.y = player.pos.z = 0.0f;
    player.center = player.pos;
    return (Barba *)ext173_barba_create(rec);
}
static long alive(void) { return CHILD(&root04) != 0; }
// une image : tâches, puis dessin ; rend 0 quand le boss est détruit
static long frame(Barba *b) {
    clock++;
    TObject_run_tasks(&root04);
    TObject_run_tasks(&root07);
    if (!alive())
        return 0;
    long p = b->e.phase;
    if (p >= 0 && p < 0x46)
        phase_frames[p]++;
    TObject_render_nodes(&root04);
    return 1;
}
static void drain(void) {
    for (long i = 0; i < 40; i++)
        TObject_run_tasks(&root07);
}
static void destroy(Barba *b) {
    ((Dtor)b->e.o.vt[2])(b, 1);
    drain();
}
static void phase(Barba *b, long p) {
    ((PhaseFn)b->e.o.vt[2 + 93])(b, p, 6);
    TObjEnemy_set_phase(b, p);
}
// joue la phase p jusqu'à ce que le script en change ; rend le nombre d'images, 0 si elle ne finit pas
static long play(Barba *b, long p, long max) {
    long s = b->script_index;
    phase(b, p);
    for (long i = 1; i <= max; i++) {
        if (!frame(b))
            return 0;
        if (b->e.phase != p || b->script_index != s)
            return i;
    }
    return 0;
}
static void quiet(Barba *b) {                       // arrête la phase en cours et vide les objets de passage
    phase(b, 0);
    for (long i = 0; i < 200; i++)
        frame(b);
}
static Barba *fresh(void) {
    Barba *b = make(0);
    phase(b, 0);
    frame(b);
    return b;
}
static BrObj *child_named(void *v, const char *n) {
    for (BrObj *c = CHILD(v); c; c = NEXT(c)) {
        const char *a = c->name, *k = n;
        while (a && *a && *a == *k)
            a++, k++;
        if (a && *a == *k)
            return c;
    }
    return 0;
}
static long count_named(void *v, const char *n) {
    long r = 0;
    for (BrObj *c = CHILD(v); c; c = NEXT(c)) {
        const char *a = c->name, *k = n;
        while (a && *a && *a == *k)
            a++, k++;
        r += a && *a == *k;
    }
    return r;
}
static void hit(void *e, long d) { ((BrEnemy *)e)->current_hp = (short)(((BrEnemy *)e)->max_hp - d); }

// combat simulé : bornes, objets, puis mort ; 1 si tout va bien
static long fight(long d, long frames) {
    long i, ok = 1, r0 = reward;
    difficulty = d;
    ext173_bp_get(&br_bp);
    Barba *b = make(0);
    for (i = 0; i < frames; i++) {
        if (i == 400)
            demo0.flags |= 1;
        player.pos.x = 60.0f * njSin(clock * 37);
        player.pos.z = 60.0f * njCos(clock * 53);
        player.center = player.pos;
        if (i > 500 && i % 40 == 0)
            hit(b, 1);
        if (!frame(b))
            return 0;
        ok &= absf(b->e.pos.x) < 320.0f && b->e.pos.y > -101.0f && b->e.pos.y < 8.0f && b->e.pos.z > -700.0f && b->e.pos.z < 760.0f;
        ok &= b->lane >= 0 && b->lane < 10;
        if (phase_frames[0x3E] > 4000)
            return 0;
    }
    b->body = 0;
    for (i = 0; i < 6000; i++) {
        if (b->e.phase == 0x1C && phase_frames[0x1C] % 250 == 249)
            demo0.flags |= 1;
        if (!frame(b))
            break;
    }
    drain();
    return ok && i < 6000 && reward == r0 + 1;
}

// Le même combat chez le chef (role 1), puis chez l'autre. `lag` : retard des paquets ; `from` : image d'arrivée. Chaque coup n'est donné que
// chez le chef : l'autre n'en sait que ce que les actions lui disent.
#define NET_FRAMES 16000
#define NET_KILL 14000
static struct { short phase, rank, body, shell, craws, broken, x, y; } track[NET_FRAMES];
static long net_phase_bad, net_points_bad, net_craw_bad, net_worst, net_first, net_seen, net_end, net_hidden, net_gap;
static long net_craws(Barba *b) {                   // identifiants présents
    long s = 0;
    for (BrObj *o = b->craw_root->child; o; o = o->next)
        s += ((BrEnemy *)o)->entity_id - 0x1000 + 100;
    return s;
}
static long net_mine;
static void net_run(long role, long lag, long from, long slot) {
    long i, k, next = 0, r0 = reward;
    Barba *b = make(0);
    demo0.flags = 1;
    online = 1;
    local_slot = slot;
    chief = role || slot == 0;                      // le jeu désigne le numéro 0, même s'il vient d'arriver
    both = !role;
    if (role)
        sent_n = 0;
    long s0 = sent_n;
    net_phase_bad = net_points_bad = net_craw_bad = net_worst = net_seen = net_hidden = net_gap = 0;
    net_first = net_end = -1;
    while (!role && next < s0 && sent[next].at < from)
        next++;
    for (i = from; i < NET_FRAMES; i++) {
        long t = i - (role ? 0 : lag);
        clock = i - 1;
        player.pos.x = 60.0f * njSin(i * 37);
        player.pos.z = 60.0f * njCos(i * 53);
        player.center = player.pos;
        while (!role && next < s0 && sent[next].at <= t)
            ext365_boss_net(sent[next++].w);
        if (i == from + 600)
            demo0.flags |= 1;
        if (role && i > 700 && i % 50 == 0 && b->e.phase != 0x1B)
        {
            BrJoint *j = b->joints[i / 100 % 3];
            if (i % 100)
                hit(b, 15);
            else if (!j->broken)
                hit(j, 60);
        }
        if (i == NET_KILL && role)
            b->body = 0;
        if (b->e.phase == 0x1C && ++net_seen == 300)
            demo0.flags |= 1;
        if (!frame(b)) {
            net_end = i;
            break;
        }
        long broken = 0;
        for (k = 0; k < 10; k++)
            broken |= b->joints[k]->broken << k;
        if (role) {
            track[i].phase = b->e.phase;
            track[i].rank = (short)b->script_index;
            track[i].body = (short)b->body;
            track[i].shell = (short)b->shell;
            track[i].craws = (short)net_craws(b);
            track[i].broken = (short)broken;
            track[i].x = (short)b->e.pos.x;
            track[i].y = (short)b->e.pos.y;
            continue;
        }
        long same = t > from && track[t].phase == b->e.phase && track[t].rank == b->script_index;
        if (same && net_first < 0)
            net_first = t - from;
        if (net_first < 0 || t >= NET_KILL || b->e.phase == 1)
            continue;
        if (!same) {                                // un changement tombe une image plus tôt ou plus tard
            net_phase_bad += track[t - 1].phase != b->e.phase && track[t + 1].phase != b->e.phase;
            continue;
        }
        k = track[t].x - (long)b->e.pos.x;
        long d = track[t].y - (long)b->e.pos.y;
        k = (k < 0 ? -k : k) + (d < 0 ? -d : d);
        if (k > net_worst && b->offset_y > -125.0f)   // sous l'eau, il change de place à une image près
            net_worst = k;
        if (track[t - 20].phase == b->e.phase && track[t - 20].rank == b->script_index && t > from + net_first + 1500)
            net_craw_bad += track[t].craws != net_craws(b) && track[t - 1].craws != net_craws(b) && track[t + 1].craws != net_craws(b);
        k = b->body + b->shell - track[t].body - track[t].shell;
        net_points_bad += k < 0 || k > 60 * 3 || (track[t - 200].broken & ~broken) != 0;
        net_hidden += (b->e.entity_flags & EF_HIDDEN) != 0 || window0.block_flags != 0;
        if (k > net_gap)
            net_gap = k;
    }
    online = both = 0;
    net_mine = sent_n - s0;
    if (!role)
        sent_n = s0;
    net_seen = reward - r0;
    if (alive())
        destroy(b);
    drain();
}

long selftest_main(unsigned long *buf) {
    selftest_buf = buf;
    Barba *b;
    long i, n, k, ok;
    BrEnemy *c;
    init();
    root04.vt = root07.vt = TObject_vtable;

    // chargement
    bml_fail = 1;
    ext173_barba_load_assets();
    check(1, make(0) == 0 && live == 0 && br_model == 0);
    ext173_barba_release_assets();
    bml_fail = 0;
    ext173_barba_load_assets();
    check(2, window0.block_flags == 1 && (radar0.flags & 0x10) && desc_boss->model_count == 6 && desc_boss->motion_count == 21
              && desc_craw->model_count == 2 && desc_craw->motion_count == 6 && br_craw_ready() && live == 2);
    if (ext173_bp_table)
        ok = bp_n == 0 && br_bp.move[MV_CRAW1] == (void *)(ext173_bp_table + 128 + 24) && br_bp.resist[1] == (void *)(ext173_bp_table + 104);
    else {
        static const unsigned char want[16] = { 0xF, 0xF, 0x10, 0x10, 8, 8, 9, 9, 0xF, 0x10, 0x11, 8, 9, 0xF, 8, 9 };
        for (i = 0, ok = bp_n == 16; i < 16; i++)
            ok = ok && bp_idx[i] == want[i];
    }
    check(3, ok);

    // création
    unsigned long before = bytes;
    b = make(0);
    ok = b && b->e.phase == 1 && b->e.max_hp == 20000 && b->body == br_move()->body && b->shell == br_move()->shell && b->e.entity_id == 0x1000;
    for (i = 0; i < 10; i++)
        ok = ok && b->joints[i] && b->joints[i]->e.entity_id == 0x1001 + i && b->joints[i]->durability == br_move()->joint;
    for (i = 0; i < 4; i++)
        ok = ok && b->tentacles[i] && b->tentacles[i]->index == i;
    check(4, ok && b->light && b->craw_root && ents == 11 && sph_live == 11 && lists == 1 && lights == 1
              && bytes - before == 0x3884);                           // INSTANCE de tools/dc/enemy173.py

    // démo d'entrée : caméra, sons, puis script
    demo0.flags = 1;
    chain = 1;
    for (i = 0; i < 5; i++)
        frame(b);
    ok = b->count == 0 && cam_mode == 0;
    chain = 0;
    for (i = 0; i < 300; i++)
        frame(b);
    ok = ok && b->e.phase == 1 && cam_mode == 2 && demo_set.kind == 1 && se_n[9] == 1 && se_n[6] == 1 && b->mouth_ptcl == 0
         && window0.block_flags == 1 && interaction == 1 && !(b->e.spheres->flags & 1) && !(b->joints[3]->e.spheres->flags & 1);
    demo0.flags |= 1;
    frame(b);
    frame(b);
    check(5, ok && b->e.phase != 1 && cam_mode == 0 && window0.block_flags == 0 && interaction == 0 && b->script_index == 1);

    // boucle du script
    quiet(b);
    for (i = 0; i < 0x46; i++)
        phase_seen[i] = 0;
    b->script_index = 1;
    long last = 1, loops = 0;
    phase(b, 3);
    for (i = 0; i < 60000 && loops == 0; i++) {
        frame(b);
        if (b->script_index < last)
            loops++;
        last = b->script_index;
    }
    ok = loops == 1 && unknown_phase == 0 && b->script_index == 1 && b->e.phase != 1;
#if !defined SELFTEST_REAL && !defined SELFTEST_DC
    for (k = 3; k <= 0x19; k++)
        ok = ok && (phase_seen[k] > 0 || k == 7);    // 7 : aucune phase
    for (k = 0x3A; k <= 0x44; k++)
        ok = ok && (phase_seen[k] > 0 || k == 7);    // 7 : aucune phase
    ok = ok && phase_seen[0x39] && phase_seen[0x36];
#endif
    check(6, ok);
    destroy(b);
    check(7, live == 2 && ents == 0 && sph_live == 0 && lists == 0 && lights == 0 && ptcl_live == 0 && bad_free == 0 && CHILD(&root07) == 0);

    // nages : chaque trajet finit sur son couloir (le profil s'arrête à moins de 1,5 près ; la suite recale)
    static const unsigned char swims[][3] = { { 3, 0, 1 }, { 5, 0, 3 }, { 6, 1, 2 }, { 8, 1, 0 }, { 9, 2, 3 }, { 0xB, 2, 1 }, { 0xC, 3, 0 },
        { 0xE, 3, 2 }, { 0x2A, 6, 7 }, { 0x2B, 7, 8 }, { 0x2C, 8, 5 }, { 0x2D, 5, 6 }, { 0x2E, 6, 5 }, { 0x2F, 5, 8 }, { 0x30, 8, 7 },
        { 0x31, 7, 6 }, { 0x32, 6, 9 }, { 0x33, 9, 8 }, { 0x34, 8, 9 }, { 0x35, 9, 6 }, { 0x36, 5, 9 }, { 0x37, 9, 7 }, { 0x38, 7, 9 },
        { 0x39, 9, 5 } };
    static const short lx[10] = { -175, 0, 175, 0, 0, -205, 0, 205, 0, 0 }, lz[10] = { 25, 500, 25, -250, 25, 25, 530, 25, -280, 25 };
    b = fresh();
    for (i = 0, ok = 1; i < (long)(sizeof swims / 3); i++) {
        phase(b, swims[i][0]);
        ok = ok && near_eq(b->e.pos.x, lx[swims[i][1]]) && near_eq(b->e.pos.z, lz[swims[i][1]]);
        for (n = 0; n < 900 && b->step == 0; n++)
            frame(b);
        ok = ok && n < 900 && n > 20 && b->lane_target == swims[i][2] && absf(b->e.pos.x - lx[swims[i][2]]) < 1.5f
             && absf(b->e.pos.z - lz[swims[i][2]]) < 1.5f && absf(b->e.pos.y - (swims[i][2] < 5 ? 7.0f : -100.0f)) < 1.5f;
        phase(b, 0);
        ok = ok && b->lane == swims[i][2];
    }
    check(8, ok);

    // plongée sur place : tentacules rentrées, hors d'atteinte, puis retour
    b->lane = 0;
    se_n[8] = se_n[7] = 0;
    phase(b, 0x28);
    for (n = 0; n < 600 && b->step == 0; n++)
        frame(b);
    phase(b, 0);
    frame(b);
    ok = n > 20 && n < 600 && b->lane == 5 && (b->boss_flags & BF_UNDER) && b->tentacles[0]->shrink && b->tentacles[0]->size == 0.0f
         && !(b->e.spheres->flags & 7) && se_n[8] == 1;
    phase(b, 0x29);
    for (n = 0; n < 600 && b->step == 0; n++)
        frame(b);
    phase(b, 0);
    frame(b);
    check(9, ok && n < 600 && b->lane == 0 && !(b->boss_flags & BF_UNDER) && !b->tentacles[0]->shrink && se_n[7] == 1 && (b->e.spheres->flags & 1));

    // touché pendant une nage : il répond par les balles de son côté
    hit(b, 10);
    phase(b, 8);
    for (n = 0; n < 900 && b->e.phase == 8; n++)
        frame(b);
    check(10, b->e.phase == 0xF && !(b->boss_flags & BF_HURT));
    quiet(b);

    // saut par-dessus le radeau
    se_n[5] = se_n[6] = 0;
    b->boss_flags |= BF_HURT;
    phase(b, 4);
    long drops0 = drops_made;
    for (n = 0; n < 600 && b->e.phase == 4; n++)
        frame(b);
    check(11, n < 600 && b->e.phase == 0x10 && b->lane == 2 && se_n[5] >= 2 && se_n[6] == 1 && drops_made > drops0 && b->mouth_ptcl == 0);
    n = play(b, 0xD, 900);
    check(12, n > 40 && end_lane == 1 && absf(end_at.z - 500.0f) < 1.5f);

    // balles : cinq lancers, 3 ou 5 balles chacun, une balle touche
    quiet(b);
    player.pos.x = player.pos.z = 400.0f;
    b->pad_variant = 2;
    long most = 0;
    se_n[10] = 0;
    phase(b, 0xF);
    for (n = 0; n < 400 && b->e.phase == 0xF; n++) {
        frame(b);
        k = count_named(&b->child_root, "TBoss7PhotonBullet");
        most = k > most ? k : most;
    }
    check(13, n < 400 && b->pad_variant == 0 && se_n[10] == 5 && most >= 6 && most <= 15 && shadows > 0);
    quiet(b);
    ok = CHILD(&b->child_root) && count_named(&b->child_root, "TBoss7PhotonBullet") == 0;
    Vec3f dir = { 1.0f, 0.0f, 0.0f }, from = { -60.0f, 18.7f, 0.0f };
    player.pos.x = player.pos.z = 0.0f;
    br_pad_create(b, &from, &dir, 1);
    probe_hit = 0;
    strike_power = 0.0f;
    for (i = 0; i < 60; i++)
        frame(b);
    check(14, ok && probe_hit >= 1 && probe_hit < 5 && near_eq(strike_power, br_move()->bullet_power) && bad_free == 0);

    // charge : le tunnel tourne, l'onde frappe le joueur proche, les tentacules s'accrochent
    quiet(b);
    for (i = 0; i < 4; i++)
        ext173_tunnel_calls[i] = 0;
    quakes = strike2 = 0;
    phase(b, 0x11);
    player.pos.x = -100.0f;
    player.pos.z = 40.0f;
    player.center = player.pos;
    for (n = 0; n < 400 && b->e.phase == 0x11; n++)
        frame(b);
    check(15, n < 400 && ext173_tunnel_calls[3] == 1 && quakes == 1 && strike2 > 0 && (b->boss_flags & BF_SPIN_SE) && b->tentacles[2]->state == 1
               && absf(end_at.x + 100.0f) < 12.0f && b->wake == 0);
    phase(b, 0x12);
    for (n = 0; n < 400 && b->e.phase == 0x12; n++)
        frame(b);
    check(16, ext173_tunnel_calls[2] == 1);

    // frappes une par une : chacune au point du joueur
    quiet(b);
    player.pos.x = 10.0f;
    player.pos.z = -20.0f;
    strike2 = se_n[2] = 0;
    phase(b, 0x13);
    for (n = 0; n < 2000 && b->e.phase == 0x13; n++)
        frame(b);
    check(17, n > 700 && n < 1400 && strike2 == 4 && se_n[2] == 4 && near_eq(strike_at.x, 10.0f) && near_eq(strike_at.z, -20.0f)
              && near_eq(strike2_radius, 8.0f) && cur_attack == br_bp.attack[AT_BODY]);
    // il lâche le radeau
    phase(b, 0x15);
    ok = ext173_tunnel_calls[1] >= 1 && !(b->boss_flags & BF_SPIN_SE);
    for (n = 0; n < 900 && b->e.phase == 0x15; n++)
        frame(b);
    for (i = 0; i < 100; i++)
        frame(b);
    check(18, ok && n < 900 && b->tentacles[0]->state == 0 && b->offset_y == 0.0f);
    // frappe groupée : quatre tentacules, un seul point
    strike2 = 0;
    b->param = 1;
    phase(b, 0x40);
    for (n = 0; n < 1200 && b->e.phase == 0x40; n++)
        frame(b);
    check(19, n < 1200 && strike2 == 4 && near_eq(strike_at.x, 10.0f));
    // sans joueur vivant : un point du radeau
    num_players = 0;
    quiet(b);
    b->param = 0;
    strike2 = 0;
    phase(b, 0x41);
    for (n = 0; n < 1200 && b->e.phase == 0x41; n++)
        frame(b);
    num_players = 1;
    check(20, strike2 == 4 && absf(strike_at.x) <= 120.0f && near_eq(strike_at.y, -1.85f));

    // tentacules : rentrées puis rétablies
    quiet(b);
    b->script_index = 1;
    play(b, 0x42, 5);
    phase(b, 0);
    ok = b->tentacles[1]->shrink;
    for (i = 0; i < 12; i++)
        frame(b);
    ok = ok && b->tentacles[1]->size == 0.0f;
    play(b, 0x43, 5);
    phase(b, 0);
    for (i = 0; i < 12; i++)
        frame(b);
    check(21, ok && !b->tentacles[1]->shrink && b->tentacles[1]->size == 1.0f);

    // pointes : douze, sous le joueur ; poison, une blessure chacune
    quiet(b);
    poison = hurt_calls = se_n[2] = 0;
    phase(b, 0x44);
    for (n = 0; n < 900 && b->e.phase == 0x44; n++)
        frame(b);
    phase(b, 0);
    for (i = 0; i < 200; i++)
        frame(b);
    check(22, n > 240 && n < 280 && se_n[2] == 12 && hurt_calls == 12 && poison > 12 * 40 && count_named(&b->child_root, "TBoss7TentacleNeedle") == 0);
    num_players = 0;
    n = play(b, 0x44, 900);
    num_players = 1;
    phase(b, 0);
    ok = n > 200 && count_named(&b->child_root, "TBoss7TentacleNeedle") == 0;
    br_needle_create(b, &player.pos);               // boss détruit pendant qu'une pointe se prépare
    br_wave_create(b, &player.pos);
    br_pad_create(b, &b->segments[0], &dir, 0);
    phase(b, 4);
    for (i = 0; i < 8; i++)
        frame(b);
    destroy(b);
    check(23, ok && live == 2 && ptcl_live == 0 && sph_live == 0);
    b = fresh();

    // rayon
    se_n[11] = se_n[12] = strikes = 0;
    ok = play(b, 0x17, 300) > 10;
    phase(b, 0x18);
    long beam = 0, lit = 0;
    for (n = 0; n < 600 && b->e.phase == 0x18 && b->laser_count == 0; n++) {
        frame(b);
        beam += b->laser && b->laser->state == 1;
        lit |= light_on;
        if (b->step == 2)
            ok = ok && (n < 1 || b->e.motion_frame >= 13.0f);
    }
    check(24, ok && n < 600 && beam >= 12 && beam <= 16 && strikes > 8 && near_eq(strike_power, br_move()->laser_power) && se_n[11] == 1
              && se_n[12] == 1 && lit && b->laser_count == 1 && draws_multi > 0);
    phase(b, 0);
    for (i = 0; i < 40; i++)
        frame(b);
    check(25, b->laser == 0 && b->trail[0] == 0 && b->trail[1] == 0 && !light_on && child_named(b, "TBoss7LaserPtcl") == 0
              && child_named(b, "TBoss7ParticleTrail") == 0 && play(b, 0x19, 300) > 20);

    // carapace du corps, puis le corps
    quiet(b);
    b->e.pos.x = -175.0f;                           // le vrai script a pu le laisser au fond
    b->e.pos.y = 7.0f;
    b->e.pos.z = 25.0f;
    b->shell = 15;
    b->body = 1000;
    hit(b, 10);
    frame(b);
    ok = b->shell == 5 && b->body == 1000 && !(b->boss_flags & BF_SHELL_BROKEN) && b->e.current_hp == b->e.max_hp && shell_seen;
    hit(b, 10);
    models_drawn = faded = 0;
    frame(b);
    ok = ok && b->shell == 0 && (b->boss_flags & BF_SHELL_PARTS);
    frame(b);
    BrParts *pa = (BrParts *)child_named(b, "TBoss7BreakParts");
    ok = ok && pa && pa->n == 28 && (b->boss_flags & BF_SHELL_HIDDEN) && !shell_seen && body[0x4D].child == &body[0x4E] && se_n[1] == 1;
    hit(b, 10);
    frame(b);
    for (i = 0; i < 170; i++)
        frame(b);
    check(26, ok && b->body == 990 && child_named(b, "TBoss7BreakParts") == 0 && models_drawn > 28);

    // articulation : durabilité, bris, plaques cachées, moitié des dégâts au corps
    BrJoint *j = b->joints[2];
    j->durability = 12;
    hit(j, 10);
    frame(b);
    ok = !j->broken && j->durability == 2 && b->body == 990 && plates_seen == 0;
    hit(j, 10);
    frame(b);
    pa = (BrParts *)child_named(b, "TBoss7BreakParts");
    ok = ok && j->broken && pa && pa->n == 5 && plates_seen == 2 && body[5].evalflags == 0;
    hit(b->joints[9], 10000);
    frame(b);
    ok = ok && b->joints[9]->broken && count_named(b, "TBoss7BreakParts") == 1 && plates_seen == 4;
    hit(j, 10);
    frame(b);
    check(27, ok && b->body == 985 && (b->boss_flags & BF_HURT) && eval_bad == 0 && body[6].evalflags == 0);
    check(28, (j->e.spheres->flags & 7) == 3 && near_eq(j->e.spheres->world.x, b->segments[2].x));

    // écrevisses
    quiet(b);
    b->param = 1;
    regs = 0;
    player.pos.x = player.pos.z = 0.0f;
    for (i = 0; i < 36 * 2; i++)                    // identifiants : 35 au plus
        br_craw_spawn(b, i & 3, 0);
    n = count_children(b->craw_root);
#if !defined SELFTEST_REAL && !defined SELFTEST_DC
    ok = n == 35;
#else
    ok = n <= 35;
#endif
    for (BrObj *o = CHILD(b->craw_root); o; o = NEXT(o)) {
        c = (BrEnemy *)o;
        ok = ok && c->entity_id >= 0x100C && c->entity_id <= 0x1000 + 0xB + 35 && c->set_index == c->entity_id - 0x1000 && near_eq(c->pos.y, 12.0f);
        for (BrObj *q = NEXT(o); q; q = NEXT(q))
            ok = ok && ((BrEnemy *)q)->entity_id != c->entity_id;
        o->flags |= 1;
    }
    frame(b);
    check(29, ok && count_children(b->craw_root) == 0 && regs == n);
#if !defined SELFTEST_REAL && !defined SELFTEST_DC
    b->param = 0;
    hurt_calls = paralysis = 0;
    for (i = 13; i < 21; i++)
        se_n[i + 3] = 0;
    br_craw_spawn(b, 0, 0);
    c = (BrEnemy *)CHILD(b->craw_root);
    ok = c && c->pos.x == 65.0f && near_eq(c->scale.x, 0.8f) && (c->spheres->flags & SPH_IGNORED);
    for (n = 0; n < 400 && CHILD(b->craw_root); n++)
        frame(b);
    check(30, ok && n < 400 && hurt_calls == 1 && se_n[18] == 1 && se_n[20] > 10 && se_n[16] == 1);
    b->param = 1;
    for (difficulty = 2, ok = 1; difficulty < 4; difficulty++) {        // la grande : confusion, paralysie en Ultimate
        br_craw_spawn(b, 1, 2);
        paralysis = 0;
        for (n = 0; n < 400 && CHILD(b->craw_root); n++)
            frame(b);
        ok = ok && n < 400 && paralysis == 1;
    }
    difficulty = 0;
    ok = ok && hurt_calls == 1 && se_n[19] == 2;
    br_craw_spawn(b, 2, 0);                         // tuée en route
    for (i = 0; i < 40; i++)
        frame(b);
    c = (BrEnemy *)CHILD(b->craw_root);
    c->entity_flags |= 0x800;
    for (n = 0; n < 200 && CHILD(b->craw_root); n++)
        frame(b);
    check(31, ok && n > 10 && n < 100 && se_n[17] == 1);
    b->script_index = 31;                           // le script les appelle, puis attend leur départ
    phase(b, 0x3A);
    for (n = 0; n < 60 && b->e.phase == 0x3A; n++)
        frame(b);
    check(32, n > 45 && n < 60);
#else
    check(30, 1);
    check(31, 1);
    check(32, 1);
#endif
    n = play(b, 0x3E, 2000);
    check(33, n && count_children(b->craw_root) == 0);

    // mort
    phase(b, 3);
    for (i = 0; i < 4; i++)
        ext173_tunnel_calls[i] = 0;
    reward = v81 = se_n[15] = quest = 0;
    b->param = 0;
    br_craw_spawn(b, 0, 4);
    b->body = 0;
    frame(b);
    ok = b->e.phase == 0x1B && (b->e.entity_flags & 0x800) == 0;
    for (n = 0; n < 200 && b->e.phase == 0x1B; n++)
        frame(b);
    ok = ok && n > 90 && n < 130 && b->e.phase == 0x1C && cam_mode == 2 && demo_set.kind == 2 && window0.block_flags == 1 && ext173_tunnel_calls[1] == 1;
    for (i = 0; i < 320; i++)
        ok = frame(b) && ok;
    ok = ok && b->e.phase == 0x1C && se_n[15] == 1 && b->mouth_ptcl == 0 && (b->e.entity_flags & 0x800) && b->craw_root->child == 0;
    demo0.flags |= 1;
    for (n = 0; n < 10 && alive(); n++)
        frame(b);
    drain();
    check(34, ok && !alive() && reward == 1 && near_eq(reward_at.y, 12.0f) && near_eq(reward_at.z, -90.0f) && quest == 0x4C && v81 == 1
              && window0.block_flags == 0 && cam_mode == 0 && ext173_tunnel_calls[0] == 1);
    check(35, live == 2 && ents == 0 && sph_live == 0 && lists == 0 && lights == 0 && ptcl_live == 0 && CHILD(&root07) == 0);

    // déjà vaincu
    states[1].flags = 0x12008;
    window0.block_flags = 1;
    b = make(1);
    for (n = 0; n < 5 && alive(); n++)
        TObject_run_tasks(&root04);
    drain();
    check(36, b && !alive() && cleared == 1 && reward == 1 && live == 2 && window0.block_flags == 0);

    // sans le BML des écrevisses : le script continue
    ext173_barba_release_assets();
    bml_fail = 2;
    ext173_barba_load_assets();
    b = fresh();
    ok = !br_craw_ready() && play(b, 0x3A, 200) && play(b, 0x3E, 10);
    destroy(b);
    ext173_barba_release_assets();
    bml_fail = 0;
    ext173_barba_load_assets();
    check(37, ok && live == 2);

    // combats simulés, quatre difficultés
    for (i = 0; i < 0x46; i++)
        phase_frames[i] = 0;
    live_max = live;
    bytes_max = bytes;
    for (i = 0, ok = 1; i < 4; i++) {
        ok &= fight(i, 9000);
        phase_frames[0x3E] = 0;
    }
    check(38, ok && atk_bad == 0 && eval_bad == 0 && mp == 0 && mp_bad == 0 && _nj_control_3d_flag_ == 0x401);
    check(39, live == 2 && ents == 0 && sph_live == 0 && lists == 0 && lights == 0 && ptcl_live == 0 && bad_free == 0 && live_max < 400
              && bytes_max < 0x14000 && unknown_phase == 0);

    ext173_barba_release_assets();
    ext173_barba_release_assets();
    check(40, live == 0 && bad_free == 0 && make(0) == 0);

    // deux consoles
    difficulty = 0;
    ext173_barba_load_assets();
    net_run(1, 0, 0, 0);
    check(41, sent_n > 60 && sent_n < 400 && sent_bad == 0 && net_end > NET_KILL && net_seen == 1);
    net_run(0, 0, 0, 1);
    check(42, net_phase_bad == 0 && net_hidden == 0 && net_points_bad == 0 && net_craw_bad < 30 && net_worst < 25);
    check(43, sent_bad == 0 && net_end > NET_KILL && net_seen == 1);
    net_run(0, 9, 0, 1);
    check(44, net_phase_bad == 0 && net_hidden == 0 && net_points_bad == 0 && net_craw_bad < 30 && net_worst < 25 && net_end > NET_KILL && net_seen == 1);
    for (i = 7000; i < 12000 && (track[i].rank == track[i - 1].rank || track[i].rank != track[i + 170].rank); i++)
        ;
    k = i;
    net_run(0, 5, i + 1, 1);                           // arrivé juste après le début d'une longue action : le rappel la lui donne
    check(45, k < 12000 && net_first >= 0 && net_first < 160 && net_phase_bad == 0 && net_hidden == 0 && net_points_bad == 0 && net_craw_bad < 30 && net_seen == 1);
    net_run(0, 5, NET_KILL + 200, 1);                  // arrivé pendant la démo de mort
    check(46, net_end > 0 && window0.block_flags == 0 && cam_mode == 0);

    // joueur visé absent de l'étage ; plus de chef : la phase attend, puis le nouveau chef reprend
    b = fresh();
    current_floor = 2;
    phase(b, 0x13);
    ok = b->target_id == 0xFFFF;
    current_floor = 0;
    phase(b, 0x13);
    ok = ok && b->target_id == 0;
    online = 1;
    local_slot = 1;
    chief = 0;
    phase(b, 0x3A);
    for (i = 0; i < 900; i++)
        frame(b);
    ok = ok && b->e.phase == 0x3A;
    chief = 1;
    frame(b);
    check(47, ok && b->e.phase != 0x3A);
    online = 0;
    destroy(b);
    ext173_barba_release_assets();
    check(48, ext365_boss_net == 0 && live == 0 && bad_free == 0);

    // le numéro 0 revient dans le combat que mène le numéro 1 : il le suit, avec son boss neuf (phase 366b)
    ext173_barba_load_assets();
    net_run(1, 0, 0, 1);
    check(49, sent_n > 60 && sent_n < 400 && net_end > NET_KILL && net_seen == 1);
    net_run(0, 5, 6000, 0);
    check(50, net_mine == 0 && net_first >= 0 && net_first < 700 && net_phase_bad == 0 && net_hidden == 0 && net_points_bad == 0 && net_craw_bad < 30
              && net_seen == 1);

    // une console en retard : les écrevisses qui lui restaient à sortir naissent quand l'action suivante arrive (phase 443)
    long late = 0;
    for (ok = 1, i = 0; i < 9; i++) {
        online = 1;
        local_slot = 0;
        chief = 1;
        sent_n = 0;
        b = fresh();
        phase(b, 0x3A);
        b->param = 0;
        for (n = 0; n < 200 && b->e.phase == 0x3A; n++)
            frame(b);
        k = net_craws(b);
        long last = sent_n - 1;
        destroy(b);
        drain();
        local_slot = 1;
        chief = 0;
        b = fresh();
        phase(b, 0x3A);
        b->param = 0;
        for (long f = 0; f < n - i * 6 - 1; f++)
            frame(b);
        long before = net_craws(b);
        ext365_boss_net(sent[last].w);
        late += before < k;
        ok = ok && last >= 0 && net_craws(b) == k && b->e.phase != 0x3A;
        destroy(b);
        drain();
        online = 0;
        chief = 1;
        local_slot = 0;
    }
    check(51, ok && late > 2);
    ext173_barba_release_assets();
    return nres;
}

}
