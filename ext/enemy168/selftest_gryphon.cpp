// Phase 168, lot A (docs/dc/280-gal-gryphon.md) : essai de gryphon.cpp et gryphon_fx.cpp sous qemu-sh4, sans le jeu.
// tools/dc/enemy168.py --selftest compile ce fichier avec les sources du lot (mwshc), les lie à 0x10001000 et
// lance le tout, deux fois : avec de fausses tables (écrites ici), puis SELFTEST_DC (sans tables : replis DC).
// convert le lance une troisième fois avec SELFTEST_REAL et gc_data168.cpp, hors du dépôt : seul le dernier cas
// change alors (combat simulé avec les vrais scripts).
// Les fonctions du jeu sont des bouchons : ceux de ce fichier imitent le jeu (motions d'après TObjMotion DC
// prouvé, arbre d'objets, sol plat d'un rayon de 400) ou notent leurs arguments ; les autres ne font rien.
// Ce qui n'est pas essayé : le vrai décor, les vraies collisions, le vrai dessin, le son, la mémoire du jeu.
// Pas dans le manifeste : ce n'est pas une source de l'extension.
// @cases 50
// @flags -O4
#include "include/enemy168.h"
#include "include/gryphon.h"

extern "C" {

// ---- globales du jeu ---------------------------------------------------------------------------
struct THeap { long f; };
struct WindowCtrl { char _pad_0000[0x20]; unsigned long block_flags; };
struct CameraCtrl { char _pad_0000[0x90]; Vec3f eye; char _pad_009C[0xE0 - 0x9C]; GryPlayer *player; };
struct LightParams { Vec3f dir, vec; float specular, diffuse, ambient; };
struct DemoState { char kind, flag; unsigned short flags; };
static THeap heap0;
THeap *obj_heap = &heap0;
static GryObj root01, root04, root07, root_ptcl;
void *tl_01 = &root01, *tl_04 = &root04, *tl_07 = &root07;
static WindowCtrl window0;
WindowCtrl *window_ctrl = &window0;
static GryObj radar0;
GryObj *rader_map_core = &radar0;
static CameraCtrl camera0;
CameraCtrl *camera_ctrl = &camera0;
static GryState states[4];
GryState *map_enemy_states = states;
LightParams light_params_8C428D80;
void *light_cnk_simple;
unsigned long _nj_control_3d_flag_ = 0x401;
unsigned long difficulty = 0;
static unsigned long dc_ptcl[0x100 * EXT168_PTCL_WORDS];
unsigned long *particle_entries = dc_ptcl;
void *TObjEneDD_ST_vtable[2 + 110];
void *TObject_vtable[2 + 5];
void *TObjColli_vtable[2 + 15];
void *TTecZondeEff_vtable[2 + 5];

static unsigned long table[4 * EXT168_BP_WORDS];
#define MOVE(d, n) (table + (d) * EXT168_BP_WORDS + 9 + 5 * 12 + 8 + (n) * 12)
#define ATTACK(d, n) (table + (d) * EXT168_BP_WORDS + 9 + (n) * 12)
#ifndef SELFTEST_REAL
#ifdef SELFTEST_DC
extern const unsigned long *const ext168_bp_table = 0;
extern const unsigned long *const ext168_ptcl_table = 0;
#else
static unsigned long particles[EXT168_PTCL_N * EXT168_PTCL_WORDS];
extern const unsigned long *const ext168_bp_table = table;
extern const unsigned long *const ext168_ptcl_table = particles;
#endif
#define NO_I { { 0, 0 }, { 0, 0 }, { 0, 0 }, { 0, 0 } }
#define NO_F { { 0.0f, 0.0f }, { 0.0f, 0.0f }, { 0.0f, 0.0f }, { 0.0f, 0.0f } }
#define STAND(n) { 1, 1000 + n, 0, NO_I, NO_F }                   // script n : repos de 1000 + n images
#define CENTRE { 0xA, -1, 0, { { 1, 0 }, { 0x60, 0 }, { 0, 0 }, { 0, 0 } }, \
                 { { 0.8f, 0.0f }, { -80.0f, 160.0f }, { -80.0f, 160.0f }, { 0.0f, 0.0f } } }   // vol vers le milieu
static const ScriptEntry fake[] = {
    STAND(0), STAND(1), STAND(2), STAND(3), STAND(4), STAND(5), STAND(6), STAND(7), STAND(8), STAND(9), STAND(10),
    STAND(11), STAND(12), STAND(13), STAND(14), STAND(15), STAND(16), STAND(17), STAND(18), STAND(19), STAND(20),
    STAND(21), STAND(22), STAND(23), STAND(24),
    // 25 : pour l'essai à deux consoles, toutes les phases d'attaque, avec du hasard
    { 9, 60, 60, { { 0, 0 }, { 0x60, 0x20 }, { 0, 0 }, { 0, 0 } }, { { 0.75f, 0.2f }, { 280.0f, 40.0f }, { 0.0f, 0.0f }, { 0.0f, 0.0f } } },
    { 7, -1, 0, NO_I, NO_F },
    { 8, 30, 30, { { 0, 0 }, { 0x30, 0x20 }, { 0, 0 }, { 0, 0 } }, { { 0.8f, 0.3f }, { 0.0f, 0.0f }, { 0.0f, 0.0f }, { 0.0f, 0.0f } } },
    { 0xA, -1, 0, { { 0, 0 }, { 0x60, 0 }, { 0, 0 }, { 0, 0 } }, { { 0.8f, 0.0f }, { 250.0f, 100.0f }, { 0.0f, 0.0f }, { 0.0f, 0.0f } } },
    { 0xC, -1, 0, NO_I, NO_F }, { 0xD, 20, 20, NO_I, NO_F },
    { 0xE, 60, 60, { { 0, 0 }, { 0x70, 0 }, { 0, 0 }, { 0, 0 } }, { { 3.5f, 0.0f }, { 275.0f, 0.0f }, { 0.0f, 0.0f }, { 0.0f, 0.0f } } },
    { 0x10, -1, 0, NO_I, NO_F },
    CENTRE,
    { 0xC, -1, 0, NO_I, NO_F }, { 0xD, 10, 10, NO_I, NO_F }, { 0xF, -1, 0, NO_I, NO_F }, { 6, -1, 0, NO_I, NO_F }, CENTRE,
    { 0x11, -1, 0, NO_I, NO_F }, { 0xD, 10, 10, NO_I, NO_F }, { 0x13, -1, 0, NO_I, NO_F }, CENTRE,
    { 0x11, -1, 0, NO_I, NO_F }, { 0xD, 20, 10, NO_I, NO_F }, { 0x12, -1, 0, NO_I, NO_F },
    { 2, 60, 60, NO_I, NO_F }, { 0x14, -1, 0, NO_I, NO_F }, { 0x15, 60, 30, NO_I, NO_F }, { 0x16, -1, 0, NO_I, NO_F },
    { 0x17, -1, 0, NO_I, NO_F }, { 0x18, 20, 20, NO_I, NO_F }, { 0x19, -1, 0, NO_I, NO_F },
    { 0x1A, -1, 0, NO_I, NO_F }, { 0x1B, 100, 60, NO_I, NO_F }, { 0x1C, -1, 0, NO_I, NO_F }, { 0x1F, -1, 0, NO_I, NO_F },
    { 6, -1, 0, NO_I, NO_F }, { 0x1D, -1, 0, NO_I, NO_F }, { 0x1E, 120, 60, NO_I, NO_F }, { 0x20, -1, 0, NO_I, NO_F },
    { 6, -1, 0, NO_I, NO_F }, { 0xB, -1, 0, NO_I, NO_F }, { 6, -1, 0, NO_I, NO_F }, { 0x21, 0, 0, { { 7, 0 }, { 0, 0 }, { 0, 0 }, { 0, 0 } }, NO_F },
    { 6, -1, 0, NO_I, NO_F }, { 5, -1, 0, NO_I, NO_F }, { 0x22, -1, 0, NO_I, NO_F } };
#define FAKE_DEATH 65
extern const ScriptEntry *const ext168_scripts = fake;
extern const unsigned short ext168_script_first[EXT168_SCRIPTS] = {
    0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, FAKE_DEATH, FAKE_DEATH + 1, FAKE_DEATH + 1, FAKE_DEATH + 1 };
#define NET_SCRIPT 25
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

// ---- mémoire : cases de 0x300, plus quelques grandes -------------------------------------------
static char slots[256][0x300], big[8][0x800];
static char used[256], big_used[8];
static long live, live_max, bad_free;
static unsigned long bytes, bytes_max;              // tas du jeu : objets du lot, sans le BML
static unsigned short slot_size[256], big_size[8];
static void *take(unsigned long n) {
    long i;
    char *p = 0;
    if (n > 0x300) {
        for (i = 0; i < 8 && big_used[i]; i++)
            ;
        if (i < 8 && n <= 0x800) {
            big_used[i] = 1;
            big_size[i] = (unsigned short)n;
            p = big[i];
        }
    } else {
        for (i = 0; i < 256 && used[i]; i++)
            ;
        if (i < 256) {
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
        u = &used[k = (p - slots[0]) / 0x300], bytes -= slot_size[k];
    else if (p >= big[0] && p < big[0] + sizeof big)
        u = &big_used[k = (p - big[0]) / 0x800], bytes -= big_size[k];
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
// tampon provisoire de la motion d'entrée : pas de place réelle, seulement compté
static long big_tmp, big_tmp_n;
void *nj_texture_buffer = &nj_texture_buffer;
void *syMalloc_wrap(unsigned long n) {
    if (n != 0x70000)
        return take(n);
    big_tmp_n++;
    return big_tmp++ ? 0 : &big_tmp;
}
void syFree_wrap(void *p) { if (p == &big_tmp) big_tmp--; else give(p); }
static void zero(void *p, unsigned long a, unsigned long b) {
    for (; a < b; a++)
        ((char *)p)[a] = 0;
}

// ---- arbre d'objets : +0x08 suivant, +0x14 premier enfant ----------------------------------------
typedef void (*Fn)(void *);
typedef void *(*Dtor)(void *, short);
typedef void (*PhaseFn)(void *, long, long);
#define NEXT(o) (*(GryObj **)((char *)(o) + 0x08))
#define CHILD(o) (*(GryObj **)((char *)(o) + 0x14))
void *TObject_ctor(void *o, void *parent) {
    zero(o, 0, 0x20);
    GryObj *p = (GryObj *)parent;
    ((GryObj *)o)->parent = p;
    ((GryObj *)o)->vt = TObject_vtable;
    if (p) {
        GryObj **q = &CHILD(p);
        while (*q)
            q = &NEXT(*q);
        *q = (GryObj *)o;
    }
    return o;
}
void *TObject_dtor(void *v, short del) {
    GryObj *o = (GryObj *)v;
    while (CHILD(o))
        ((Dtor)CHILD(o)->vt[2])(CHILD(o), 1);
    if (o->parent) {
        GryObj **q = &CHILD(o->parent);
        while (*q && *q != o)
            q = &NEXT(*q);
        if (*q)
            *q = NEXT(o);
    }
    if (del > 0)
        give(o);
    return o;
}
void TObject_run_tasks(void *v) {
    GryObj *c = CHILD(v), *n;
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
static long count_children(void *v) {
    long n = 0;
    for (GryObj *c = CHILD(v); c; c = NEXT(c))
        n++;
    return n;
}
static long node_renders;
static unsigned long node_flag;
void TObject_render_nodes(void *o) { node_renders++; node_flag = _nj_control_3d_flag_; }
void *TObjEneDD_ST_ctor(void *o, void *parent) { TObject_ctor(o, parent); zero(o, 0x20, 0x3DC); return o; }
static long spheres_made, spheres_freed, listed;
static GrySphere sphere_store[2][10];
void *TObjEneDD_ST_dtor(void *o, short del) { return TObject_dtor(o, del); }
void *TObjColli_ctor(void *o, void *parent) { TObject_ctor(o, parent); zero(o, 0x20, 0xE4); return o; }
void *TObjColli_dtor(void *o, short del) { return TObject_dtor(o, del); }
void entity_list_insert(void *e) { listed++; }
unsigned short entity_list_remove(void *e) { listed--; return 0; }
unsigned short entity_reserve_object_ids(long n) { return 0x4100; }
void *entity_alloc_collision_spheres(void *e, GrySphere *s, long n) {
    GryColliC *c = (GryColliC *)e;
    c->spheres = sphere_store[1];
    c->spheres[0] = *s;
    c->sphere_count = n;
    spheres_made++;
    return c->spheres;
}
void entity_free_collision_spheres(void *e) { spheres_freed++; }

// ---- motions : même suite que TObjMotion::advance_motion DC (decomp/tests/mwshc/units/TObjMotion.cpp) --------
static const short frames_of[27] = { 30, 30, 30, 40, 30, 20, 40, 500, 30, 30, 40, 30, 14, 30, 14, 14, 150, 20, 30, 20, 20,
                                     20, 10, 35, 10, 30, 30 };
struct Anim {
    char _pad_0000[0xE8];
    unsigned long ctrl, flags;
    short index, loaded;
    long mode;
    float frame, count, speed, def;
    long pending;
    long f_10C;
    GryMotionDef *table;
};
void TObjMotion_set_motion(void *o, short i) {
    Anim *a = (Anim *)o;
    a->index = a->loaded = i;
    a->speed = a->table[i].speed;
    a->mode = a->table[i].mode;
    a->count = (float)frames_of[a->table[i].bml];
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
    a->count = (float)frames_of[a->table[i].bml];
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
long angle_diff_s16(long a, long b) { return (short)(b - a); }
float njInvertSqrt(float x) { return 1.0f / sq(x); }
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
static unsigned long *rng_word(GryRng *r) { return (unsigned long *)r; }
void *PSOV2Encryption_ctor(GryRng *r) { *rng_word(r) = 0; return r; }
static unsigned long last_seed;
void PSOV2Encryption_init(GryRng *r, unsigned long s) { *rng_word(r) = last_seed = s; }
unsigned long PSOV2Encryption_next(GryRng *r) { return *rng_word(r) = *rng_word(r) * 1664525 + 1013904223; }

// ---- sol : disque de rayon 400, hauteur ground.point.y ---------------------------------------------
static GryPoly ground = { { 0.0f, 0.0f, 0.0f }, { 0.0f, 1.0f, 0.0f } };
static GryFloor floor0 = { 0, &ground };
GryFloor *csnVecterUnder(Vec3f *p, long m) { return p->x * p->x + p->z * p->z < 160000.0f ? &floor0 : 0; }
static long wall;
void enemy_compute_step_stop_at_wall(void *o, Vec3f *out, float dx, float dz, float k) {
    Gry *e = (Gry *)o;
    *out = e->pos;
    if (!wall) {
        out->x += dx * k;
        out->z += dz * k;
    }
}
void enemy_turn_and_move_stop_snap_floor(void *o, long turn, float speed) {
    Gry *e = (Gry *)o;
    e->pos.x += njSin(e->angle_y) * speed;
    e->pos.z += njCos(e->angle_y) * speed;
}

// ---- jeu ---------------------------------------------------------------------------------------
union PlayerRoom { GryPlayer p; char all[0x400]; };                 // l'étage est en +0x37C
static PlayerRoom player0, player1;
#define player player0.p
static long bml_fail, bml_released, hit_lists;
static const BmlDesc168 *bml_desc, *bml_intro;
static void *intro_buffer;                         // nj_texture_buffer vu par le chargement de la motion d'entrée
static long objs[2][4];
static NjTexName tex[3];
static NjTexList texlist0 = { tex, 3 };
static BmlEntry entries[2];
static MotionEntry motions[27], rest[26];           // rangs du BML GC ; rangs du BML DC sans la motion d'entrée
static long bp_idx[16], bp_n;
static void *cur_attack;
static long attack_of[5];
static long strikes, strike_attack, strike_kind, reward, quest, drop_rt, untarget, target, v81, cleared, cam_mode, cam_back;
static long quakes, vib, adx, hud_views, lockons, radars, interaction, retarget_calls, damaged, damage_cleared;
static float strike_power, strike_radius, strike_push;
static Vec3f first_at, strike_at, reward_at, view_at, view_eye;
static float first_power;                          // premier coup depuis clear_counts
static long se_n[32], ptcl_n[EXT168_PTCL_N], ptcl_once, ptcl_live, ptcl_hushed;
static const void *last_entry;
static long pushes, pillars, pillar_demos, chain, edit, visible = 1;
static DemoState demo0;
static DemoCam168 demo_set;
static long demo_fov;
static long fade_on, fade_draws, fade_starts, draws, shadows, node_calls;
static void (*node_cb)(void);
static unsigned long draw_flag;

void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c) {
    BinModel *bm = (BinModel *)m;
    if (((const BmlDesc168 *)desc)->model_count == 0) {
        bml_intro = (const BmlDesc168 *)desc;
        intro_buffer = nj_texture_buffer;
        bm->entry = 0;
        motions[7].motion = (NjMotion *)&texlist0;          // non nul, jamais lu
        bm->motion = bml_fail == 1 ? 0 : motions + 7;       // la motion 7 du BML GC
        return;
    }
    bml_desc = (const BmlDesc168 *)desc;
    for (long k = 0; k < 26; k++)
        rest[k] = motions[k + (k >= 7)];
    bm->entry = 0;
    bm->motion = 0;
    if (bml_fail)
        return;
    for (long i = 0; i < 2; i++) {
        entries[i].object = (NjObject *)objs[i];
        entries[i].texlist = &texlist0;
    }
    bm->entry = entries;
    bm->motion = rest;
}
void TBinModel_reset(void *m) { ((BinModel *)m)->entry = 0; ((BinModel *)m)->motion = 0; }
void TBinModel_release(void *m, long a) { bml_released++; give(m); }
static void *bp_get(long k, unsigned long *p) { bp_idx[bp_n++ & 15] = k; return p; }
void *battle_param_get_stats(long k) { return bp_get(k, table); }
void *battle_param_get_attack_data(long k) { return bp_get(k, ATTACK(0, k - 0x1E)); }
void *battle_param_get_resist_data(long k) { return bp_get(k, table + 9 + 60); }
void *battle_param_get_movement_data(long k) { return bp_get(k, MOVE(0, k - 0x1E)); }

static void fade_draw(GryFade *f) { fade_draws++; }
static void *fade_vt[2 + 9];
void *TMaterialFadeAlpha_ctor(GryFade *f) { f->vt = fade_vt; return f; }
void *TMaterialFadeAlpha_dtor(GryFade *f, short del) { return f; }
void camera_fade_start(GryFade *f) { fade_on = 1; fade_starts++; }
void camera_fade_stop(GryFade *f) { fade_on = 0; }
long camera_fade_is_active(GryFade *f) { return fade_on; }
void *IntList_ctor(void *l, long n) { hit_lists++; return l; }
void *IntList_dtor(void *l, short del) { hit_lists--; if (del > 0) give(l); return l; }

void TObjEnemy_call_init_from_enemy_entry(void *o, void *rec) {
    Gry *e = (Gry *)o;
    e->set_index = *(long *)rec;
    e->entity_id = 0x1000;
}
void TObjEnemy_setup_collision_spheres(void *o, GrySphere *s, long n) {
    Gry *e = (Gry *)o;
    for (long i = 0; i < n && i < 10; i++)
        sphere_store[0][i] = s[i];
    e->spheres = sphere_store[0];
    e->sphere_count = n;
}
void TObjEnemy_init_battle_params(void *o, void *s, void *a, void *r) {
    static char stats0[0x40];
    Gry *e = (Gry *)o;
    cur_attack = a;
    if (s) {
        e->stats = stats0;
        e->max_hp = e->current_hp = 7000;
    }
}
void TObjEnemy_set_drop_rt_index(void *e, long i) { drop_rt = i; }
static long phase_seen[0x23];
void TObjEnemy_set_phase(void *o, long p) {
    Gry *e = (Gry *)o;
    ((PhaseFn)e->o.vt[2 + 93])(e, e->phase, 5);
    ((PhaseFn)e->o.vt[2 + 93])(e, p, 4);
    e->phase = (short)p;
    if (p >= 0 && p < 0x23)
        phase_seen[p]++;
}
static long took_damage(void *e) { return damaged; }
static void v_untarget(void *e) { untarget++; }
static void v_target(void *e) { target++; }
static void v_81(void *e, long k) { v81 += k == 0; }
void TObjEnemy_clear_damage_state(void *e) { damage_cleared++; }
void entity_spheres_place_from_offsets(void *o, Vec3f *p) {
    Gry *e = (Gry *)o;
    for (long i = 0; i < e->sphere_count; i++)
        e->spheres[i].world = p[i];
}
void collision_sphere_set_high_mask(GrySphere *s) { s->flags = (s->flags | 4) & ~2; }
void collision_sphere_set_low_mask(GrySphere *s) { s->flags = (s->flags | 2) & ~4; }
void entity_update_collision_spheres(void *o) { ((GryColliC *)o)->spheres->world = ((GryColliC *)o)->pos; }
// phase 367 : deux consoles. Le chef enregistre ses paquets, l'autre les reçoit plus tard.
static long online, floor_leader, sent_n, sent_bad, state_n, both;
static struct { long at; long w[4]; } sent[1024];
static long clock_net;
long local_slot, current_floor;
void (*ext365_boss_net)(void *cmd);
long is_online_game(void) { return online; }
long boss_is_floor_leader(void) { return floor_leader; }
void send_subcommand_immediate(void *c) {
    sent_bad += !online || ((unsigned char *)c)[0] != 0x19 || ((unsigned char *)c)[1] != 4 || sent_n >= 1024;
    if (sent_n < 1024) {
        sent[sent_n].at = clock_net;
        for (long i = 0; i < 4; i++)
            sent[sent_n].w[i] = ((long *)c)[i];
        sent_n++;
    }
}
void enemy_send_state_6x0A(void *e, void *s) { state_n++; sent_bad += !online || s != 0; }
void TObjEneDD_ST_set_target_id(void *e, unsigned short id) { ((Gry *)e)->target_id = id; }
long TObjEneDD_ST_check_target_or_retarget(void *o, float r) {     // en ligne, le joueur visé change toutes les 130 images
    retarget_calls++;
    ((Gry *)o)->target_id = (unsigned short)(online ? _l_divs(clock_net, 130) & 1 : 0);
    return 1;
}
long TObjEneDD_ST_check_target_visible(void *o) { return visible; }
void TObjEneDD_ST_target_point_from_target(void *o) { ((Gry *)o)->target_pos = (((Gry *)o)->target_id == 1 ? player1.p : player).pos; }
void TObjEneDD_ST_update_target_direction(void *o) {
    Gry *e = (Gry *)o;
    e->target_dir.x = e->target_pos.x - e->pos.x;
    e->target_dir.y = 0.0f;
    e->target_dir.z = e->target_pos.z - e->pos.z;
    e->target_distance = vec3_normalize_safe(&e->target_dir);
}
void enemy_on_defeated(void *o) { reward++; reward_at = ((Gry *)o)->pos; }
void entity_send_set_entry_cleared(void *e) { cleared++; }
void quest_flag_set_or_send(long f) { quest = f; }
long boss_any_player_in_photon_chain(void) { return chain; }
void LockOn_offer_object_as_target_wrap(void *e) { lockons++; }
long radar_add_marker_scaled(Vec3f *p, long c, short k, short f, float s) { radars++; return 0; }
void vec3_scale_distance_from_camera(Vec3f *p, Vec3f *out, float k) { *out = *p; }
GryPlayer *get_player_by_id(long id) { return id == 0 ? &player : id == 1 && both ? &player1.p : 0; }
long entity_is_alive(void *e) { return 1; }
static void strike(Vec3f *p, AttackDesc168 *d, long kind) {
    if (strikes++ == 0) {
        first_power = d->power;
        first_at = *p;
    }
    strike_kind = kind;
    strike_power = d->power;
    strike_radius = d->radius;
    strike_push = d->push;
    strike_at = *p;
    strike_attack = -1;
    for (long i = 0; i < 5; i++)
        if (cur_attack == (void *)attack_of[i])
            strike_attack = i;
}
void attack_probe_strike_at_point_listed(void *e, Vec3f *p, AttackDesc168 *d, void *l) { strike(p, d, 1); }
void attack_probe_strike2_at_point_listed(void *e, Vec3f *p, AttackDesc168 *d, void *l) { strike(p, d, 2); }
void attack_probe_strike2_at_owner(void *e, AttackDesc168 *d) { strike(&((Gry *)e)->pos, d, 3); }
long is_edit_mode(void) { return edit; }
void camera_quake(long k) { quakes++; }
void camera_quake_custom(float a, long n) { quakes++; }
void camera_set_mode(long m) { cam_mode = m; }
void camera_restore_player_mode(void) { cam_mode = 0; cam_back++; }
void camera_set_player_relative_view(Vec3f *at, Vec3f *eye) { hud_views++; view_at = *at; view_eye = *eye; }
DemoState *demo_camera_get_params(void) { return &demo0; }
void demo_camera_set_params(DemoCam168 *p, long fov) { demo_set = *p; demo_fov = fov; }
void local_player_request_interaction_phase(void) { interaction++; }
void local_player_end_interaction_phase(void) { interaction--; }
void vibration_start_custom(long a, long b, long c) { vib++; }
static void sound(long id) { se_n[(id - EXT168_SE) & 31]++; }
long snd_play_se_at_pos(long id, Vec3f *p, long a, long b) { sound(id); return 0; }
long snd_play_se_for_owner(long id, void *o, Vec3f *p, long a, long b) { sound(id); return 0; }
void snd_play_adx_effect(const char *n) { adx++; }

// particules : une fois (meurt à l'image suivante) ou émetteur (jusqu'au drapeau 1)
static void *ptcl_dtor(void *o, short del) { ptcl_live--; return TObject_dtor(o, del); }
static void ptcl_run(void *o) {
    if (*(long *)((char *)o + 0x20) == 1)
        ((GryObj *)o)->flags |= 1;
}
static void *ptcl_vt[2 + 5];
void *TParticleCtrl_ctor4(void *c, Vec3f *p, const long *ang, const void *entry, long mode, long a, long b, long d,
                          unsigned short flags) {
    TObject_ctor(c, &root_ptcl);
    ((GryObj *)c)->vt = ptcl_vt;
    *(long *)((char *)c + 0x20) = mode;
    last_entry = entry;
    ptcl_live++;
    ptcl_once += mode == 1;
    if (ext168_ptcl_table)
        ptcl_n[((const unsigned long *)entry - ext168_ptcl_table) / EXT168_PTCL_WORDS % EXT168_PTCL_N]++;
    return c;
}
void TParticleCtrl_suppress_emission(void *c) { ptcl_hushed++; }

// éclair de la Zonde : champs lus et écrits par le lot
static long bolts, bolt_bad;
void *TTecZondeEff_ctor2(void *o, void *parent, Vec3f *start, Vec3f *dir, long step, long delay, float len, float width) {
    GryBolt *b = (GryBolt *)o;
    TObject_ctor(o, parent);
    zero(o, 0x20, 0x298);
    b->start = *start;
    b->dir = *dir;
    b->length = len;
    b->width = width;
    bolts++;
    if (!(len >= 0.5f))
        bolt_bad++;
    return o;
}
void TTecZondeEff_run_task(void *o) {
    GryBolt *b = (GryBolt *)o;
    if (b->point_count < 2 || b->point_count > 13 || b->texture_index < 0 || b->texture_index > 15)
        bolt_bad++;
    if (++b->frame_count > 8)
        b->o.flags |= 1;
}

// ---- dessin : positions des nœuds du boss ------------------------------------------------------------
static Gry *drawn;
static const Vec3f node_at[15] = {
    { 0.0f, 0.0f, 0.0f }, { -15.0f, -60.0f, 30.0f }, { 15.0f, -60.0f, 30.0f }, { -20.0f, 10.0f, 0.0f },
    { -60.0f, 10.0f, 0.0f }, { -100.0f, 5.0f, 0.0f }, { -140.0f, 0.0f, 0.0f }, { 20.0f, 10.0f, 0.0f },
    { 60.0f, 10.0f, 0.0f }, { 100.0f, 5.0f, 0.0f }, { 140.0f, 0.0f, 0.0f }, { 0.0f, -5.0f, 60.0f },
    { -15.0f, -60.0f, -30.0f }, { 15.0f, -60.0f, -30.0f }, { 0.0f, -55.0f, 75.0f } };
static Vec3f mat_pos;
static long mat_rot;
static void to_world(const Vec3f *pos, long ang, const Vec3f *v, Vec3f *out) {
    Vec3f r;
    r.x = pos->x + v->x * njCos(ang) + v->z * njSin(ang);
    r.y = pos->y + v->y;
    r.z = pos->z - v->x * njSin(ang) + v->z * njCos(ang);
    *out = r;
}
void set_object_node_callback(void (*cb)(void)) { node_cb = cb; }
void enemy_camera_calc_point(Vec3f *p, void *out) {
    to_world(&mat_pos, mat_rot, &node_at[node_calls % 15], (Vec3f *)out);
    node_calls++;
}
void nj_control_3d_clear_0x400(void) { _nj_control_3d_flag_ &= ~0x400; }
void entity_draw_simple_motion(void *o) {
    Gry *e = (Gry *)o;
    draws++;
    drawn = e;
    draw_flag = _nj_control_3d_flag_;
    if (e->model == (NjObject *)objs[1])
        shadows++;
    if (node_cb)
        for (long i = 0; i < 0xA4; i++)
            node_cb();
}
void njUnitMatrix(void *m) { mat_pos.x = mat_pos.y = mat_pos.z = 0.0f; mat_rot = 0; }
void njTranslateEx(Vec3f *v) { mat_pos = *v; }
void njRotateY(void *m, long a) { mat_rot = a; }
void njCalcPoint(void *m, const Vec3f *v, Vec3f *out) { to_world(&mat_pos, mat_rot, v, out); }

static void a_push(Vec3f *p, AttackDesc168 *d) { pushes++; }
static void a_pillars(Vec3f *p, AttackDesc168 *d) { pillars++; }
static void a_demo(void) { pillar_demos++; }

// ---- essai ---------------------------------------------------------------------------------------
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
static void generic(void **v, long n) { for (long i = 0; i < n; i++) v[i] = (void *)stub_generic; }
static int near_eq(float a, float b) { float d = a - b; return d < 0.5f && d > -0.5f; }
static void setf(unsigned long *p, float f) { *(float *)p = f; }
static void clear_counts(void) {
    long i;
    for (i = 0; i < 32; i++)
        se_n[i] = 0;
    for (i = 0; i < EXT168_PTCL_N; i++)
        ptcl_n[i] = 0;
    for (i = 0; i < 0x23; i++)
        phase_seen[i] = 0;
    strikes = pushes = pillars = pillar_demos = quakes = vib = adx = bolts = ptcl_once = ptcl_hushed = cam_back = 0;
    target = untarget = retarget_calls = 0;
}
// une image du jeu : tâches, puis rendu (qui donne les points du squelette)
static long frame(Gry *e) {
    ((Fn)e->o.vt[2 + 1])(e);
    TObject_run_tasks(&root01);
    TObject_run_tasks(&root07);
    TObject_run_tasks(&root_ptcl);
    if (e->o.flags & 1)
        return 0;
    ((Fn)e->o.vt[2 + 2])(e);
    return 1;
}
static Gry *make(long set) { long rec[4] = { 0, 0, 0, 0 }; rec[0] = set; return (Gry *)ext168_gryphon_create(rec); }
static void destroy(Gry *e) {
    ((Dtor)e->o.vt[2])(e, 1);
    for (long i = 0; i < 12; i++) {
        TObject_run_tasks(&root01);
        TObject_run_tasks(&root07);
        TObject_run_tasks(&root_ptcl);
    }
}
static void begin(Gry *e, long phase, long frames) {       // comme une action de script
    e->actions[0].phase = (short)phase;
    e->actions[0].frames = (short)frames;
    for (long i = 0; i < 4; i++)
        e->actions[0].p[i].i = 0;
    e->action = &e->actions[0];
    TObjEnemy_set_phase(e, phase);
}
static void act(Gry *e, long phase, long frames) {
    clear_counts();
    begin(e, phase, frames);
}
static long until(Gry *e, long phase, long max) {           // images passées dans la phase
    long n = 0;
    e->boss_flags &= ~GF_ACTION;                             // pas de script suivant
    while (e->phase == phase && n < max) {
        frame(e);
        n++;
    }
    return n;
}
static void place(Gry *e, float x, float z, long ang, long altitude) {
    static const float y[4] = { 65.0f, 180.0f, 67.0f, 8000.0f };
    e->altitude = altitude;
    e->pos.x = x;
    e->pos.y = y[altitude];
    e->pos.z = z;
    e->angle_x = 0;
    e->angle_y = ang;
    e->angle_z = 0;
    e->velocity.x = e->velocity.y = e->velocity.z = 0.0f;
    e->spin = 0;
}

#ifndef SELFTEST_REAL
static long choose(Gry *e, long group, float r) {            // numéro du script choisi
    static ScriptEntry s = { 0x21, 0, 0, { { 0, 0 }, { 0, 0 }, { 0, 0 }, { 0, 0 } }, { { 0, 0 }, { 0, 0 }, { 0, 0 }, { 0, 0 } } };
    s.i[0].v = group;
    e->script = &s;
    e->action = &e->actions[1];
    e->boss_flags |= GF_ACTION;
    g_rand = (long)(r * 32768.0f);
    frame(e);
    g_rand = -1;
    return e->actions[0].frames - 999;
}
#endif

// combat : le boss suit ses scripts ; le joueur tourne autour du centre
static long fight(long level, long n, long *dead) {
    long i, rec = 0, ok = 1;
    GryPower *w = gry_power();
    w->level = level;
    Gry *e = make(rec);
    clear_counts();
    TObjEnemy_set_phase(e, 1);                               // sans la démo d'entrée
    place(e, 23.0f, 991.0f, 0x8F7E, 1);
    e->script = ext168_scripts + ext168_script_first[0];
    e->action = &e->actions[1];
    e->boss_flags |= GF_ACTION;
    for (i = 0; i < n; i++) {
        player.pos.x = 150.0f * njSin(i * 40);
        player.pos.z = 150.0f * njCos(i * 40);
        if (i == n - 2000)
            e->current_hp = 0;
        if (!frame(e))
            break;
        Vec3f p = e->pos;
        if (!(p.x > -3000.0f && p.x < 3000.0f && p.z > -3000.0f && p.z < 3000.0f && p.y > 50.0f && p.y < 8001.0f)
            || e->phase < 0 || e->phase > 0x22 || e->altitude < 0 || e->altitude > 3)
            ok = 0;
    }
    *dead = i < n;
    destroy(e);
    return ok;
}

// Le même combat chez celui qui mène (role 1), puis chez l'autre (role 0). `lag` : retard des paquets ; `from` : image d'arrivée.
// `slot` : numéro de cette console ; le jeu donne le rôle au numéro 0, même s'il vient d'arriver.
#define NET_FRAMES 9000
#define NET_KILL 7000
static struct { short phase, rank, x, y, z, target, altitude; } track[NET_FRAMES];
static long leaver;                                 // image où le chef quitte l'étage
static long net_bad, net_worst, net_target, net_first, net_seen, net_end, net_reward, net_mine;
static void net_run(long role, long slot, long lag, long from) {
    long i, k, next = 0, r0 = reward, s0;
    for (i = 0; i < 0x23; i++)
        phase_seen[i] = 0;
    online = both = 1;
    local_slot = slot;
    floor_leader = slot == 0;
    if (role)
        sent_n = 0;
    clock_net = from;
    Gry *e = make(0);
    if (role && slot)
        both = 0;                                   // le numéro 0 n'est pas encore là
    floor_leader |= role;
    s0 = sent_n;
    net_bad = net_worst = net_target = net_seen = 0;
    net_first = net_end = -1;
    while (!role && next < s0 && sent[next].at < from)
        next++;
    for (i = from; i < NET_FRAMES; i++) {
        long t = i - (role ? 0 : lag);
        clock_net = i;
        player.pos.x = 150.0f * njSin(t * 40);
        player.pos.z = 150.0f * njCos(t * 40);
        player1.p.pos.x = 200.0f * njCos(t * 25);
        player1.p.pos.z = -100.0f;
        *(long *)(player0.all + 0x37C) = leaver && t >= leaver;
        floor_leader |= leaver && t >= leaver;
        while (!role && next < s0 && sent[next].at <= t)
            ext365_boss_net(sent[next++].w);
        if (t == NET_KILL)
            e->current_hp = 0;
#if !defined SELFTEST_REAL && !defined SELFTEST_DC
        if (role && e->phase == 1 && e->action->frames > 20) {
            e->action->frames = 20;
            e->script = ext168_scripts + NET_SCRIPT;
        }
#endif
        if (!frame(e)) {
            net_end = i;
            break;
        }
        k = e->script ? e->script - ext168_scripts : -1;
        if (role) {
            track[i].phase = e->phase;
            track[i].rank = (short)k;
            track[i].x = (short)e->pos.x;
            track[i].y = (short)e->pos.y;
            track[i].z = (short)e->pos.z;
            track[i].target = (short)e->target_id;
            track[i].altitude = (short)e->altitude;
            continue;
        }
        long same = t > from && track[t].phase == e->phase && track[t].rank == k;
        if (same && k >= 0 && net_first < 0)
            net_first = t - from;
        if (net_first < 0 || t >= NET_FRAMES - 2)
            continue;
        if (!same) {                                // un changement tombe une image plus tôt ou plus tard ; 0x21 : il attend le paquet
            net_bad += track[t - 1].phase != e->phase && track[t + 1].phase != e->phase && e->phase != 0x21;
            continue;
        }
        net_seen++;
        net_target += e->target_id != track[t].target && e->target_id != track[t - 1].target;
        long dx = track[t].x - (long)e->pos.x, dz = track[t].z - (long)e->pos.z, dy = track[t].y - (long)e->pos.y;
        k = (dx < 0 ? -dx : dx) + (dz < 0 ? -dz : dz);
        if (e->phase == track[t - 2].phase && (dy < 0 ? -dy : dy) > 60 && e->altitude != 3)
            net_bad++;
        if (e->phase == track[t - 2].phase && e->altitude != track[t].altitude && e->altitude != track[t - 1].altitude && e->altitude != track[t + 1].altitude)
            net_bad++;
        if (k > net_worst)
            net_worst = k;
    }
    online = 0;
    net_reward = reward - r0;
    net_mine = sent_n - s0;                         // paquets envoyés par celui qui suit
    if (!role)
        sent_n = s0;
    destroy(e);
    for (i = 0; i < 80; i++)
        TObject_run_tasks(&root_ptcl);
    both = 0;
}

long selftest_main(unsigned long *out) {
    long i, n, ok;
    Vec3f a, b;
    res = out;
    generic(TObjEneDD_ST_vtable, 2 + 110);
    generic(TObject_vtable, 2 + 5);
    generic(TObjColli_vtable, 2 + 15);
    generic(TTecZondeEff_vtable, 2 + 5);
    generic(fade_vt, 2 + 9);
    generic(ptcl_vt, 2 + 5);
    ptcl_vt[2 + 0] = (void *)ptcl_dtor;
    ptcl_vt[2 + 1] = (void *)ptcl_run;
    fade_vt[2 + 6] = (void *)fade_draw;
    TObjEneDD_ST_vtable[2 + 41] = (void *)took_damage;
    TObjEneDD_ST_vtable[2 + 81] = (void *)v_81;
    TObjEneDD_ST_vtable[2 + 93] = 0;                         // nul dans le jeu
    TObjEneDD_ST_vtable[2 + 101] = (void *)v_untarget;
    TObjEneDD_ST_vtable[2 + 102] = (void *)v_target;
    ext168_arena.push = a_push;
    ext168_arena.pillars = a_pillars;
    ext168_arena.pillar_demo = a_demo;
    for (i = 0; i < 4; i++) {
        unsigned long *m = MOVE(i, 2);
        setf(m + 0, 500.0f);                                 // onde, boule, tornade, éclairs
        setf(m + 1, 80.0f);
        setf(m + 2, 60.0f);
        setf(m + 3, 650.0f);
        setf(m + 4, 100.0f);
        m[6] = 1;
        m[7] = 35;
        m[8] = 36;
        m[9] = 15;
        for (n = 0; n < 6; n++) {                            // caméra : 0, 1.. puis 10, 11..
            setf(MOVE(i, 0) + n, (float)n);
            setf(MOVE(i, 1) + n, 10.0f + (float)n);
        }
    }
    states[1].flags = 0x12008;
    player.pos.x = 0.0f;
    player.pos.y = 0.0f;
    player.pos.z = 150.0f;
    *(GryPlayer **)((char *)&camera0 + 0xE0) = &player;      // « player » est une macro ici

    // 1. chargement manqué : pas de boss
    bml_fail = 1;
    ext168_gryphon_load_assets();
    long no_intro = make(0) == 0 && bml_released == 1 && live == 0;
    bml_fail = 2;                                   // la motion d'entrée seule
    ext168_gryphon_load_assets();
    check(1, no_intro && make(0) == 0 && bml_released == 3 && live == 0 && big_tmp == 0 && big_tmp_n == 2
             && nj_texture_buffer == &nj_texture_buffer);

    // 2. chargement : descripteur, HUD et radar cachés
    bml_fail = 0;
    ext168_gryphon_load_assets();
    check(2, bml_desc->model_count == 2 && bml_desc->motion_count == 26 && same(bml_desc->file, "zone168_gryphon.bml")
             && same(bml_desc->models[1], "boss5_ss_body.nj") && same(bml_desc->motions[25], "tunout_boss5_s_body.njm")
             && bml_intro->motion_count == 1 && same(bml_intro->motions[0], "op_boss5_s_body.njm")
             && intro_buffer == &big_tmp && nj_texture_buffer == &nj_texture_buffer && big_tmp == 0
             && window0.block_flags == 1 && radar0.flags == 0x10);

    // 3. paramètres de combat
    Bp168 bp;
    difficulty = 3;
    ext168_bp_get(&bp);
#ifdef SELFTEST_DC
    check(3, bp_n == 20 && bp_idx[10] == 0x1E && bp_idx[15] == 0x21 && bp.move[2] == (void *)MOVE(0, 2));
#elif defined SELFTEST_REAL
    check(3, bp_n == 0 && bp.stats == (void *)(ext168_bp_table + 3 * EXT168_BP_WORDS));
#else
    check(3, bp_n == 0 && bp.stats == table + 3 * EXT168_BP_WORDS && bp.attack[4] == ATTACK(3, 4) && bp.resist == table + 3 * EXT168_BP_WORDS + 69
             && bp.move[2] == MOVE(3, 2));
#endif
    difficulty = 0;
    ext168_bp_get(&bp);
    for (i = 0; i < 5; i++)
        attack_of[i] = (long)bp.attack[i];
    GryPower *w = gry_power();
    w->level = 0;

    // 4. déjà vaincu : pas de démo, entrée finie, HUD rendu
    Gry *e = make(1);
    long hud = window0.block_flags | radar0.flags;
    ok = e->boss_flags == GF_DEFEATED && hud == 0 && count_children(&root01) == 0;
    frame(e);
    check(4, ok && cleared == 1 && (e->o.flags & 1));
    destroy(e);

    // 5. création
    e = make(0);
    check(5, ext168_gryphon_get() == e && e->phase == 4 && e->boss_flags == GF_NO_SPHERES && e->sphere_count == 10 && drop_rt == 0x4D
             && e->set_index == 0 && e->wall_margin == 20.0f && hit_lists == 1 && listed == 1 && e->colli
             && !(e->colli->c->spheres->flags & 1) && e->motion_index == 25 && e->demo_active == 1 && interaction == 1
             && window0.block_flags == 1 && sizeof(Gry) == 0x700 && e->o.size == 0x700 && e->wing_ptcl[15] == 0 && e->horns[1] == 0);

    // 6. démo d'entrée : caméra, particules, pilier, sons ; puis première action du script 0
    clear_counts();
    ok = cam_mode == 2 && demo_set.kind == 1 && demo_set.f_08 == 1.0f && demo_fov == 0x238E;
    n = until(e, 4, 700);
    check(6, ok && n > 495 && n < 510 && pillar_demos == 1 && vib == 4 && se_n[10] == 1 && se_n[11] == 3 && se_n[0] == 1 && ptcl_once == 4);
    check(7, cam_mode == 0 && cam_back == 1 && count_children(&root01) == 0 && window0.block_flags == 0 && radar0.flags == 0
             && interaction == 0 && near_eq(e->pos.x, 23.0f) && e->pos.z > 900.0f && !(e->boss_flags & GF_NO_SPHERES)
             && e->script == ext168_scripts + ext168_script_first[0] + 1);

    // 8. choix du script suivant, selon le groupe, le hasard, les PV et le niveau
#ifdef SELFTEST_REAL
    check(8, 1);
    check(9, 1);
#elif defined SELFTEST_DC
    check(8, 1);                                             // scripts de repli : voir le cas 39
    check(9, 1);
#else
    ok = choose(e, 0, 0.5f) == 2 && choose(e, 0, 0.7f) == 3 && choose(e, 0, 0.95f) == 4;
    ok = ok && choose(e, 1, 0.5f) == 5;
    e->current_hp = 700;
    ok = ok && choose(e, 1, 0.5f) == 6;
    e->current_hp = 7000;
    ok = ok && choose(e, 2, 0.5f) == 10 && choose(e, 3, 0.1f) == 11 && choose(e, 3, 0.35f) == 12 && choose(e, 3, 0.5f) == 13;
    ok = ok && choose(e, 3, 0.7f) == 14 && choose(e, 3, 0.9f) == 15 && choose(e, 4, 0.1f) == 16 && choose(e, 4, 0.5f) == 17;
    ok = ok && choose(e, 4, 0.9f) == 18 && choose(e, 5, 0.5f) == 22 && choose(e, 6, 0.5f) == 4;
    check(8, ok);
    w->level = 6;                                            // Ultimate : scripts durs, plongeon
    e->boss_flags &= ~GF_SCRIPT;
    ok = choose(e, 4, 0.1f) == 19 && choose(e, 4, 0.5f) == 20 && choose(e, 4, 0.9f) == 21 && choose(e, 2, 0.1f) == 9;
    ok = ok && choose(e, 1, 0.39f) == 9 && choose(e, 1, 0.9f) == 9 && choose(e, 1, 0.9f) == 5;
    e->boss_flags &= ~GF_SCRIPT;
    w->level = 8;
    ok = ok && choose(e, 1, 0.65f) == 5;
    w->level = 0;
    check(9, ok);
#endif

    // 10. marche : pas, coups de pied avec l'attaque 0, herbe poussée, cible suivie
    place(e, 0.0f, 0.0f, 0, 0);
    act(e, 2, 120);
    n = until(e, 2, 300);
    check(10, n == 120 && se_n[16] == 8 && pushes == 8 && strikes == 8 && strike_attack == 0 && strike_radius == 15.0f && strike_kind == 2
              && retarget_calls == 120 && e->pos.z > 60.0f && !(e->boss_flags & GF_WALL) && e->phase == 0x21);

    // 11. envol : mort impossible pendant la montée, deux coups de pied, altitude 180
    place(e, 0.0f, 0.0f, 0, 0);
    act(e, 6, -1);
    ok = 0;
    float y = 0.0f;
    e->boss_flags &= ~GF_ACTION;
    for (n = 0; e->phase == 6 && n < 300; n++) {
        frame(e);
        if (e->phase == 6 && (e->boss_flags & GF_BUSY))
            ok = 1;
        if (e->pos.y > y)
            y = e->pos.y;
    }
    check(11, ok && n > 70 && n < 95 && y <= 180.5f && e->pos.y == 180.0f && e->altitude == 1 && strikes == 2 && quakes == 1
              && se_n[11] == 1 && e->pos.z > 20.0f && !(e->boss_flags & GF_BUSY));

    // 12. boule : charge, vol, chute sur la cible, tornade
    place(e, 0.0f, -200.0f, 0, 1);
    act(e, 7, -1);
    n = until(e, 7, 200);
    ok = n > 40 && n < 60 && se_n[13] == 1 && se_n[14] == 1 && count_children(&e->child_root) == 2 && e->mouth_ptcl[0] == 0;
    e->boss_flags &= ~GF_ACTION;
    clear_counts();
    for (n = 0; strikes == 0 && n < 100; n++)
        frame(e);
    check(12, ok && first_power == w->shockwave && strike_radius == 15.0f && strike_kind == 1 && near_eq(first_at.z, 150.0f) && near_eq(first_at.y, 0.0f)
              && pushes == 1 && se_n[17] == 1);
    for (i = 0; i < 5; i++)
        frame(e);
    ok = count_children(&e->child_root) == 2 && strike_power == w->tornado && se_n[19] > 0;
    for (n = 0; count_children(&e->child_root) > 1 && n < 600; n++)
        frame(e);
    check(13, ok && n > 400 && n < 440 && ptcl_hushed == 124);

    // 14. vol tourné, cercle, vol vers un point
    place(e, 0.0f, 200.0f, 0, 1);
    act(e, 8, 30);
    e->action->p[0].i = 0x40;
    e->action->p[1].f = 1.0f;
    n = until(e, 8, 100);
    ok = n == 30 && e->angle_y > 0x400 && e->pos.z > 230.0f;
    place(e, 0.0f, 200.0f, 0, 1);
    act(e, 9, 200);
    e->action->p[0].i = 0x60;
    e->action->p[1].i = 1;
    e->action->p[2].f = 0.75f;
    e->action->p[3].f = 300.0f;
    n = until(e, 9, 300);
    float r = sq(e->pos.x * e->pos.x + e->pos.z * e->pos.z);
    check(14, ok && n == 200 && r > 200.0f && r < 360.0f && strikes == 0);
    place(e, 0.0f, 0.0f, 0x2000, 1);
    act(e, 10, -1);
    e->action->p[0].f = 250.0f;
    e->action->p[1].f = 0.0f;
    e->action->p[2].f = 0.8f;
    e->action->p[3].i = 96;
    e->wanted_angle = 0x4000;
    n = until(e, 10, 1000);
    check(15, n > 60 && n < 400 && near_eq(e->pos.x / 10.0f, 25.0f) && near_eq((float)(e->angle_y - 0x4000) / 1024.0f, 0.0f));

    // 16. pose au sol : secousse, coup large de l'attaque 2
    place(e, 0.0f, 0.0f, 0, 1);
    act(e, 11, -1);
    y = 0.0f;
    e->boss_flags &= ~GF_ACTION;
    for (n = 0; e->phase == 11 && n < 300; n++) {
        frame(e);
        if (e->pos.y > y)
            y = e->pos.y;
    }
    check(16, y == 180.0f && n > 70 && n < 100 && e->pos.y == 65.0f && e->altitude == 0 && strikes == 1 && strike_attack == 2 && strike_kind == 3
              && strike_radius == w->landing_radius && pushes == 1 && quakes == 1 && se_n[0] == 1 && cur_attack == (void *)attack_of[0]);

    // 17. rase-mottes : descente, ligne droite, virage penché, remontée
    place(e, 0.0f, -300.0f, 0, 1);
    act(e, 12, -1);
    y = 0.0f;
    e->boss_flags &= ~GF_ACTION;
    for (n = 0; e->phase == 12 && n < 300; n++) {
        frame(e);
        if (e->pos.y > y)
            y = e->pos.y;
    }
    ok = n > 40 && n < 90 && y > 290.0f && y < 301.0f && e->altitude == 2 && e->pos.y == 67.0f && e->angle_x == 0;
    place(e, 0.0f, -300.0f, 0, 2);
    act(e, 13, 20);
    n = until(e, 13, 100);
    check(17, ok && n == 20 && strikes == 200 && pillars >= 200 && strike_attack == 3 && e->wing_ptcl[0] && e->wing_ptcl[15] && se_n[9] == 20);
    act(e, 14, 100);
    e->action->p[0].i = -112;
    e->action->p[1].f = 3.5f;
    e->action->p[2].f = 275.0f * 275.0f;
    long lean = 0;
    e->boss_flags &= ~GF_ACTION;
    for (n = 0; e->phase == 14 && n < 300; n++) {
        frame(e);
        if (e->angle_z > lean)
            lean = e->angle_z;
    }
    check(18, n == 100 && lean > 0x100 && lean <= 0x600 && e->angle_z == 0);
    place(e, 0.0f, 0.0f, 0, 2);
    act(e, 16, -1);
    n = until(e, 16, 300);
    check(19, n > 60 && n < 130 && e->pos.y == 180.0f && e->altitude == 1 && e->angle_x == 0 && e->wing_ptcl[0] == 0 && e->wing_ptcl[15] == 0);

    // 20. rase-mottes puis pose ; serres en avant
    place(e, 0.0f, 0.0f, 0, 2);
    act(e, 15, -1);
    n = until(e, 15, 300);
    ok = n > 40 && n < 80 && e->altitude == 0 && e->pos.y == 65.0f && strikes == 1 && quakes == 1;
    place(e, 0.0f, 0.0f, 0, 1);
    act(e, 17, -1);
    n = until(e, 17, 300);
    ok = ok && n > 25 && n < 60 && (e->boss_flags & GF_CLAWS) && e->altitude == 2;
    act(e, 13, 10);
    n = until(e, 13, 100);
    ok = ok && strikes == 20 && strike_radius == 50.0f && e->mouth_ptcl[2] && e->wing_ptcl[0] == 0;
    act(e, 18, -1);
    n = until(e, 18, 300);
    check(20, ok && n > 40 && n < 90 && e->altitude == 0 && !(e->boss_flags & (GF_CLAWS | GF_BUSY)) && e->mouth_ptcl[2] == 0);
    e->boss_flags |= GF_CLAWS;
    place(e, 0.0f, 0.0f, 0, 2);
    act(e, 19, -1);
    n = until(e, 19, 300);
    check(21, n > 40 && n < 90 && e->pos.y == 180.0f && !(e->boss_flags & GF_CLAWS));

    // 22. charge : élan, morsure à chaque image, freinage ; arrêtée par un mur
    place(e, 0.0f, -100.0f, 0, 0);
    act(e, 20, -1);
    n = until(e, 20, 100);
    act(e, 21, 60);
    n = until(e, 21, 100);
    ok = n == 60 && strikes >= 60 && e->pos.z > 50.0f && (strike_attack == 4 || strike_attack == 0);
    act(e, 22, -1);
    n = until(e, 22, 100);
    check(22, ok && n > 30 && n < 50 && strike_attack == 2 && !(e->boss_flags & (GF_WALL | GF_NO_DAMP)));
    place(e, 0.0f, -100.0f, 0, 0);
    wall = 1;
    act(e, 21, 60);
    until(e, 21, 100);
    wall = 0;
    check(23, e->pos.z == -100.0f);

    // 24. accroupi : collision avant posée à 30 devant, coupée en se relevant ; corne au sol, attaque 1
    place(e, 10.0f, 0.0f, 0, 0);
    act(e, 23, -1);
    n = until(e, 23, 100);
    GrySphere *s = e->colli->c->spheres;
    ok = n > 25 && n < 50 && se_n[8] >= 1 && strike_attack == 1 && strike_radius == 5.0f;
    act(e, 24, 30);
    frame(e);
    ok = ok && (s->flags & 1) && near_eq(s->world.x, 10.0f) && near_eq(s->world.z, 30.0f);
    act(e, 25, -1);
    n = until(e, 25, 100);
    check(24, ok && !(s->flags & 1) && n > 20);

    // 25. éclairs des cornes, niveau 0 : deux lignes de coups qui avancent
    act(e, 26, -1);
    n = until(e, 26, 100);
    ok = n > 25 && n < 60 && se_n[7] == 1;
    act(e, 27, 100);
    e->action->p[0].i = 77;
    frame(e);
    ok = ok && e->horns[0] && e->horns[1] && count_children(&e->child_root) == 3 && strike_power == w->lightning
         && strike_radius == 6.0f && strike_push == 20.0f;
    n = until(e, 27, 200);
    check(25, ok && strikes == 298 && bolts == 100 && bolt_bad == 0
              && e->horns[0] == 0 && se_n[6] == 100 && !(s->flags & 1));
    act(e, 28, -1);
    n = until(e, 28, 100);
    check(26, n > 40 && n < 70 && se_n[5] == 1 && count_children(&e->child_root) == 1);

    // 27. niveau 4 : éclairs du halo et éclairs lancés vers les joueurs
    w->level = 4;
    act(e, 27, 100);
    n = until(e, 27, 200);
    for (i = 0; i < 60; i++)
        frame(e);
    check(27, bolts > 190 && bolt_bad == 0 && se_n[18] == 5 && count_children(&e->child_root) == 1);
    w->level = 0;

    // 28. montée hors de vue, chute en vrille : 8000 -> sol, éclairs, coup au sol
    place(e, 0.0f, 0.0f, 0, 1);
    act(e, 29, -1);
    n = until(e, 29, 200);
    ok = n > 45 && n < 70 && e->altitude == 3 && e->pos.y == 8000.0f;
    act(e, 30, 150);
    n = until(e, 30, 300);
    check(28, ok && n == 150 && e->altitude == 0 && e->pos.y == 65.0f && e->angle_x == 0 && e->angle_z == 0 && se_n[3] == 1 && se_n[4] == 1
              && quakes == 1 && se_n[18] > 5 && bolt_bad == 0 && !(e->boss_flags & GF_BUSY) && !(e->motion_ctrl & 1));
    for (i = 0; i < 80; i++)
        frame(e);

    // 29. rugissement : onde de 31 images, rayon 7 par image, puissance qui baisse
    act(e, 31, -1);
    float p0 = 0.0f;
    e->boss_flags &= ~GF_ACTION;
    for (n = 0; e->phase == 31 && n < 200; n++) {
        long before = strikes;
        frame(e);
        if (before == 0 && strikes)
            p0 = strike_power;
    }
    for (i = 0; i < 70; i++)
        frame(e);
    check(29, n > 60 && n < 90 && se_n[2] == 1 && near_eq(p0, w->snarl * 2.0f) && strikes == 31 && strike_radius == 210.0f
              && strike_power == w->snarl && ptcl_hushed == 31 * 32 && count_children(&e->child_root) == 1);

    // 30. sursaut après la chute
    act(e, 32, -1);
    n = until(e, 32, 200);
    check(30, n > 70 && n < 100 && se_n[1] == 1 && e->altitude == 0);

    // 31. sphères selon l'altitude
    place(e, 0.0f, 0.0f, 0, 0);
    begin(e, 1, 100);
    frame(e);
    frame(e);
    GrySphere *q = e->spheres;
    ok = (q[0].flags & 7) == 5 && (q[1].flags & 7) == 3 && q[0].r0 == 10.0f && (q[6].flags & 1) && !(q[0].flags & 0x600)
         && q[0].r2 == (float)w->size_body && q[5].r2 == (float)w->size_rump && q[9].r2 == (float)w->size_wings;
    place(e, 0.0f, 0.0f, 0, 2);
    begin(e, 13, 100);
    frame(e);
    check(31, ok && (q[0].flags & 0x607) == 0x603 && q[0].r0 == 110.0f && !(q[6].flags & 1) && (q[5].flags & 1));

    // 32. rendu : quinze points, ombre, drapeaux rendus, enfants dessinés
    place(e, 0.0f, 0.0f, 0, 0);
    begin(e, 1, 100);
    draws = shadows = node_calls = node_renders = 0;
    _nj_control_3d_flag_ = 0x401;
    ((Fn)e->o.vt[2 + 2])(e);
    ok = draws == 2 && shadows == 1 && node_calls == 15 && node_cb == 0 && _nj_control_3d_flag_ == 0x401 && !(draw_flag & 0x400);
    check(32, ok && node_renders == 1 && (node_flag & 0x400) && e->model == (NjObject *)objs[0] && near_eq(e->points[11].z, 60.0f)
              && near_eq(e->sphere_points[5].z, 60.0f) && near_eq(e->sphere_points[9].x, 100.0f));

    // 33. transparence quand un pied cache le joueur à la caméra
    camera0.eye.x = -15.0f;
    camera0.eye.y = 40.0f;
    camera0.eye.z = -200.0f;
    player.pos.x = -15.0f;
    fade_draws = 0;
    ((Fn)e->o.vt[2 + 2])(e);
    ok = fade_on && fade_draws == 1;
    player.pos.x = 400.0f;
    ((Fn)e->o.vt[2 + 2])(e);
    check(33, ok && !fade_on && fade_draws == 1);
    player.pos.x = 0.0f;

    // 34. caméra du joueur : trois jeux de points, puis celui sans boss
    GryMove *m0 = (GryMove *)bp.move[0];
    float *m1 = (float *)bp.move[1];
    frame(e);
    ok = view_at.y == m0->cam_ground_at[0] && view_at.z == m0->cam_ground_at[1] && view_eye.y == m0->cam_ground_eye[0];
    e->altitude = 1;
    ext168_gryphon_get_camera_points(&a, &b);
    ok = ok && a.y == m0->cam_fly_at[0] && b.y == m1[0] && b.z == m1[1];
    e->altitude = 3;
    ext168_gryphon_get_camera_points(&a, &b);
    check(34, ok && a.y == m1[2] && a.z == m1[3] && b.y == m1[4] && b.z == m1[5]);
    e->altitude = 0;

    // 35. chaîne de photons : le boss attend ; dégâts effacés ; mode édition
    begin(e, 2, 100);
    clear_counts();
    chain = 1;
    frame(e);
    ok = retarget_calls == 0;
    chain = 0;
    damaged = 1;
    damage_cleared = 0;
    frame(e);
    damaged = 0;
    edit = 1;
    draws = 0;
    n = e->actions[0].frames;
    frame(e);
    edit = 0;
    check(35, ok && retarget_calls == 1 && damage_cleared == 1 && draws == 1 && e->actions[0].frames == n);

    // 36. courbe, éclair trop court, éclair long
    GryPoint c[4];
    for (i = 0; i < 4; i++) {
        c[i].p.x = (float)i * 100.0f;
        c[i].p.y = i == 0 || i == 3 ? 0.0f : 80.0f;
        c[i].p.z = 0.0f;
        c[i].w = 0.0f;
    }
    gry_bezier(0.5f, c, 4, &a);
    ok = near_eq(a.x, 150.0f) && near_eq(a.y, 60.0f);
    bolts = 0;
    gry_bolt(c, 4, 0.3f, 0.3f, 8.0f);
    ok = ok && bolts == 0;
    gry_bolt(c, 4, 0.0f, 1.0f, 8.0f);
    GryBolt *bo = (GryBolt *)CHILD(&root07);
    check(36, ok && bolts == 1 && bo && bo->point_count == 13 && near_eq(bo->cur[6].y, 60.0f) && near_eq(bo->base[12].x, 300.0f)
              && bo->offset[0] == 0.0f && bo->offset[12] == 0.0f);

    // 37. mort au sol : envol, chute vers le centre, récompense au centre, fin
    place(e, 100.0f, 0.0f, 0, 0);
    begin(e, 1, 1000);
    for (i = 0; i < 3; i++)
        frame(e);
    clear_counts();
    e->boss_flags |= GF_ACTION;
    e->current_hp = 0;
    e->target_id = 0;
    gry_shock_create(e, &e->points[11], &e->target_dir, &player.pos, 0);
    frame(e);
    ok = e->boss_flags & GF_DYING;
    long dying = 0;
    for (n = 1; n < 1200 && frame(e); n++)
        if (e->phase == 5 && ++dying == 1)
            ok = ok && near_eq(sq(e->pos.x * e->pos.x + e->pos.z * e->pos.z) / 20.0f, 30.0f) && e->pos.y == 360.0f
                 && demo_set.kind == 2 && demo_fov == 0x31C7 && window0.block_flags == 1 && untarget == 1 && adx == 1;
    check(37, ok && phase_seen[5] == 1 && dying > 330 && dying < 370 && e->phase == 0x22 && (e->o.flags & 1) && se_n[12] == 1);
    check(38, reward == 1 && near_eq(reward_at.x, 0.0f) && near_eq(reward_at.y, 2.0f) && quest == 0x52 && (e->entity_flags & 0x12008) == 0x12008
              && v81 == 1 && window0.block_flags == 0 && cam_mode == 0 && cam_back == 1);
    destroy(e);

    // 39. combats simulés, quatre niveaux : le boss reste dans ses bornes et meurt, rien ne reste en mémoire
    long dead, all = 1;
    for (i = 0; i < 4; i++)
        all &= fight(i * 2, 12000, &dead) && dead;
    for (i = 0; i < 12; i++)
        TObject_run_tasks(&root_ptcl);
    check(39, all && reward == 5 && live == 2 && bad_free == 0 && bolt_bad == 0 && ptcl_live == 0 && listed == 0 && hit_lists == 0
              && live_max < 250 && bytes_max < 0xC000 && ext168_gryphon_get() == 0);

    // 40. libération
    ext168_gryphon_release_assets();
    ext168_gryphon_release_assets();
    check(40, bml_released == 5 && live == 0 && bad_free == 0 && make(0) == 0);

    // deux consoles
    ext168_gryphon_load_assets();
    w = gry_power();
    w->level = 6;
    net_run(1, 0, 0, 0);
    for (i = 6, ok = 1; i < 0x21; i++)
        ok = ok && phase_seen[i];
#if defined SELFTEST_REAL || defined SELFTEST_DC
    ok = 1;
#endif
    check(41, ok && sent_n > 8 && state_n > 8 && sent_bad == 0 && net_end > NET_KILL && net_reward == 1);
#define FOLLOWS (net_bad == 0 && net_worst < NET_NEAR && net_target == 0 && net_mine == 0 && net_seen > 1000 && net_end > NET_KILL && net_reward == 1)
#define NET_NEAR 60                                 // en vol, il avance de 14 par image
    net_run(0, 1, 0, 0);
    check(42, FOLLOWS);
    net_run(0, 1, 9, 0);
    check(43, FOLLOWS);
    net_run(0, 1, 5, 3000);                         // arrivé en plein combat
    check(44, FOLLOWS && net_first < 700);
    // le numéro 0 revient dans le combat que mène le numéro 1 : il le suit, avec son boss neuf
    net_run(1, 1, 0, 0);
    check(45, sent_bad == 0 && net_end > NET_KILL && net_reward == 1);
    net_run(0, 0, 5, 2500);
    check(46, FOLLOWS);
    // celui qui mène sort : l'autre prend la suite et finit le combat
    net_run(1, 0, 0, 0);
    for (i = 0; i < sent_n && sent[i].at < 3000; i++)
        ;
    sent_n = i;
    leaver = 3000;
    net_run(0, 1, 5, 0);
    leaver = 0;
    check(47, net_mine > 5 && net_end > NET_KILL && net_reward == 1);
    // un seul paquet reçu par le numéro 0 qui revient : le rappel du chef (il ne prend pas le rôle), puis une action en vol
    net_run(1, 1, 0, 0);
    for (long want = 0; want < 2; want++) {
        for (i = 0; i < sent_n; i++) {
            const unsigned char *w = (const unsigned char *)sent[i].w;       // 5 : altitude ; 11 : 0x80, sans action
            if (want ? !(w[11] & 0x80) && (w[5] >> 4 & 3) && track[sent[i].at].altitude == (w[5] >> 4 & 3) : i > 0 && (w[11] & 0x80) && sent[i].at - sent[i - 1].at == 150)
                break;
        }
        online = both = floor_leader = 1;
        local_slot = 0;
        long had = sent_n;
        e = make(0);
        frame(e);
        if (i < had)
            ext365_boss_net(sent[i].w);
        if (want)
            check(49, i < had && e->altitude == track[sent[i].at].altitude);
        else {
            for (long n = 0; n < 1200; n++)
                frame(e);
            check(48, i < had && sent_n == had);
        }
        sent_n = had;
        online = both = 0;
        destroy(e);
    }
    check(50, ext365_boss_net == 0 && live == 2 && bad_free == 0);     // hors de l'arène, 6x19 reste au jeu
    ext168_gryphon_release_assets();
    return nres;
}

}
