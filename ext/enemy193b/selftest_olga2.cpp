// Phase 193, lot 193b (docs/dc/313b-olga-forme2.md) : essai de olga2.cpp, olga2_fx.cpp et bp193b.cpp sous qemu-sh4,
// sans le jeu. tools/dc/enemy193b.py --selftest compile ce fichier avec les sources du lot (mwshc), les lie à
// 0x10001000 et lance le tout, deux fois : avec de fausses tables (écrites ici), puis SELFTEST_DC (bp_dc.cpp : replis).
// convert le lance une troisième fois avec SELFTEST_REAL et gc_data193b.cpp, hors du dépôt.
// Les fonctions du jeu sont des bouchons : ceux de ce fichier imitent le jeu (arbre d'objets et motions d'après
// l'exécutable DC, matrices réduites à leur translation, pieds qui se lèvent au fil de la motion) ou notent leurs
// arguments ; les autres ne font rien. Les aides ext193_* du contrôleur sont imitées ici.
// Ce qui n'est pas essayé : le vrai contrôleur, les vraies collisions, le vrai dessin, le son, la mémoire du jeu.
// Pas dans le manifeste : ce n'est pas une source de l'extension.
// @cases 31
// @flags -O4
#include "include/olga193.h"
#include "include/olga193b.h"

extern "C" {

// ---- globales du jeu ---------------------------------------------------------------------------
struct THeap { long f; };
struct CsnRec { char head[0x0C]; Vec3f pos; long ang[3]; Vec3f scale; long params[3]; };
struct Ptcl { ObObj o; long mode; };
static THeap heap0;
THeap *obj_heap = &heap0;
static ObObj root04, root07, rootcsn;
void *tl_04 = &root04;
unsigned long local_slot = 0;
unsigned long difficulty = 0;
static unsigned long dc_ptcl[0x180 * EXT193B_PTCL_WORDS];
unsigned long *particle_entries = dc_ptcl;
void *TObjEneDD_ST_vtable[2 + 110];
void *TObject_vtable[2 + 5];

static unsigned long table[4 * EXT193B_BP_WORDS];
#if !defined SELFTEST_REAL && !defined SELFTEST_DC
static unsigned long particles[EXT193B_PTCL_N * EXT193B_PTCL_WORDS];
extern const unsigned long *const ext193b_bp_table = table;
extern const unsigned long *const ext193b_ptcl_table = particles;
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

// ---- mémoire : cases de 0x200, plus des grandes -------------------------------------------------
static char slots[768][0x200], big[16][0x1000];
static char used[768], big_used[16];
static long live, live_max, bad_free;
static unsigned long bytes, bytes_max;
static unsigned short slot_size[768], big_size[16];
static void *take(unsigned long n) {
    long i;
    char *p = 0;
    if (n > 0x200) {
        for (i = 0; i < 16 && big_used[i]; i++)
            ;
        if (i < 16 && n <= 0x1000) {
            big_used[i] = 1;
            big_size[i] = (unsigned short)n;
            p = big[i];
        }
    } else {
        for (i = 0; i < 768 && used[i]; i++)
            ;
        if (i < 768) {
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
typedef void (*FnL)(void *, long);
typedef void *(*Dtor)(void *, short);
typedef float (*Recv)(void *, void *, void *, ObHit);
#define PREV(o) (*(ObObj **)((char *)(o) + 0x08))
#define NEXT(o) (*(ObObj **)((char *)(o) + 0x0C))
#define CHILD(o) (*(ObObj **)((char *)(o) + 0x14))
static void link(ObObj *o, ObObj *p) {
    ObObj *f = p ? CHILD(p) : 0;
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
static void unlink(ObObj *o) {
    ObObj *f = o->parent ? CHILD(o->parent) : 0;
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
    ((ObObj *)o)->vt = TObject_vtable;
    link((ObObj *)o, (ObObj *)parent);
    return o;
}
void *TObject_dtor(void *v, short del) {
    ObObj *o = (ObObj *)v;
    while (CHILD(o))
        ((Dtor)CHILD(o)->vt[2])(CHILD(o), 1);
    unlink(o);
    if (del > 0)
        give(o);
    return o;
}
void TObject_queue_destruction_safe(void *o) {
    if (o)
        ((ObObj *)o)->flags |= 1;
}
void TObject_run_tasks(void *v) {
    ObObj *c = CHILD(v), *n;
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
    for (ObObj *c = CHILD(v); c; c = NEXT(c))
        n++;
    return n;
}
void TObject_render_nodes(void *v) {
    for (ObObj *c = CHILD(v); c; c = NEXT(c))
        if (!(c->flags & 0x11))
            ((Fn)c->vt[2 + 2])(c), TObject_render_nodes(c);
}
static long ents;
void *TObjEneDD_ST_ctor(void *o, void *parent) {
    TObject_ctor(o, parent);
    zero(o, 0x20, 0x3DC);
    ((ObEnemy *)o)->phase = 0x41A3;
    ents++;
    return o;
}
void *TObjEneDD_ST_dtor(void *o, short del) {
    ents--;
    return TObject_dtor(o, del);
}
static long sph_live, sph_bad;
void entity_free_collision_spheres(void *e) {
    if (((ObEnemy *)e)->spheres) {
        give(((ObEnemy *)e)->spheres);
        sph_live--;
    }
    ((ObEnemy *)e)->spheres = 0;
}
static long sph_gc;
void TObjEnemy_setup_collision_spheres(void *e, ObSphere *s, long n) {
    ObSphere *p = (ObSphere *)take(sizeof(ObSphere) * n);
    for (long i = 0; p && i < n; i++) {
        p[i] = s[i];
        sph_gc += (s[i].flags & 0x18003) != 0x10003;     // drapeaux DC : 0x8000 est la valeur GC, intouchable ici (docs/dc/313b)
    }
    sph_live++;
    ((ObEnemy *)e)->spheres = p;
    ((ObEnemy *)e)->sphere_count = n;
}
void entity_spheres_place_from_offsets(void *e, Vec3f *p) {
    ObEnemy *o = (ObEnemy *)e;
    for (long i = 0; i < o->sphere_count; i++)
        o->spheres[i].world = p[i];
}
static long collides, sph_off;
void entity_collide_with_players_and_enemies(void *e) { collides++; }

// ---- motions : même suite que TObjMotion DC (8C01C5F0, 8C01C9E8, 8C01C838) ----------------------------------------
struct Anim {
    char _pad_0000[0xE8];
    unsigned long ctrl, flags;
    short index, loaded;
    long mode;
    float frame, count, speed, def;
    long pending;
    long f_10C;
    ObMotionDef *table;
    MotionEntry *list;
};
static long motion_bad;
static void resolve(Anim *a, long i) {
    long b = a->table[i].bml;
    motion_bad += b < 0 || b >= 62;
    a->count = (float)(long)a->list[b].motion->nb_frame;
    a->flags = a->table[i].flags;
    a->frame = 0.0f;
    a->loaded = (short)i;
}
void TObjMotion_set_motion(void *o, short i) {
    Anim *a = (Anim *)o;
    a->index = i;
    resolve(a, i);
    a->speed = a->table[i].speed;
    a->mode = a->table[i].mode;
    a->ctrl &= ~4;
    a->def = 0.2f;
}
static void change_motion(Anim *a, short i) {
    a->ctrl &= ~0x10;
    resolve(a, i);
    a->mode = 4;
    a->ctrl |= 6;
    a->pending = a->table[i].mode;
    a->speed = a->def;
}
void TObjMotion_advance_motion(void *o) {
    Anim *a = (Anim *)o;
    a->frame += a->speed;
    a->ctrl &= ~0x2A;
    float last = a->count - 1.0f;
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
    case 4:
        if (a->frame >= 1.0f) {
            a->frame = 0.0f;
            a->speed = a->table[a->index].speed;
            a->mode = a->pending;
            a->ctrl = (a->ctrl & ~4) | 8;
        }
        break;
    }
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
static unsigned long seed = 1234567;
long rand(void) {
    seed = seed * 1103515245 + 12345;
    return seed >> 16 & 0x7FFF;
}
static float absf(float x) { return x < 0.0f ? -x : x; }
long angle_diff_s16(long a, long b) { return (short)(b - a); }
long angle_approach(long a, long b, long step) {
    long d = (short)(b - a);
    if (d <= step && -step <= d)
        return b & 0xFFFF;
    return (a + (d < 0 ? -step : step)) & 0xFFFF;
}

// ---- matrices réduites à leur translation ------------------------------------------------------------
static Vec3f mstack[16];
static long mp, mp_bad;
void njPushMatrixEx(void) { mstack[mp + 1] = mstack[mp]; if (++mp > 14) mp_bad++; }
void njPopMatrixEx(void) { if (--mp < 0) { mp = 0; mp_bad++; } }
void njTranslateEx(Vec3f *v) { mstack[mp].x += v->x; mstack[mp].y += v->y; mstack[mp].z += v->z; }
void enemy_camera_calc_point(const Vec3f *p, Vec3f *o) {
    o->x = p->x + mstack[mp].x;
    o->y = p->y + mstack[mp].y;
    o->z = p->z + mstack[mp].z;
}

// ---- BML commun (doublure) : 14 modèles, 62 motions ; BML des rochers : 7 modèles ------------------------------------
static long model_mark[14], rock_mark[7];
static NjTexList texlist0, rock_tex;
static BmlEntry bml_ents[14], rock_ents[7];
static NjMotion mo[62];
static MotionEntry bml_list[62];
static BinModel bml0;
static long bml_none, rock_none, rock_loads, rock_releases, rock_bad, rock_live;
void TBinModel_load_bml(void *m, long flags, const void *d, long a, long b, long c) {
    const char *file = *(const char *const *)d;
    rock_loads++;
    rock_bad += flags != 1 || file[0] != 'z' || file[8] != 'r' || ((const short *)d)[6] != 7;
    if (!rock_none) {
        ((BinModel *)m)->entry = rock_ents;
        rock_live = 1;
    }
}
void TBinModel_release(void *m, long a) { rock_releases++; rock_live = 0; give(m); }

// ---- jeu ---------------------------------------------------------------------------------------
static long chain, edit, draws, draw_bad, rock_draws, mine_draws, locks, markers, cams, cam_restore, quakes, vib, bad;
static long strikes, strike_bad, statuses[3], possess_hits, attr[4];
static long se_n[SE_N], ptcl_n[EXT193B_PTCL_N], ptcl_live, ptcl_dc, ptcl_fallback, csn_made, csn_live;
static long bp_idx[16], bp_n, reloads;
static float stats0[16];
static short max_hp0 = 6000;
static short mag_hp0 = 400;

#define MOVE(k) (table + 87 + (k) * 12)
static void *bp_get(long k, unsigned long *p) { bp_idx[bp_n++ & 15] = k; return p; }
static long kind_of(long k) { return k == 0x2C ? 0 : k == 0x2E ? 1 : 2; }
void *battle_param_get_stats(long k) { return bp_get(k, table + kind_of(k) * 9); }
void *battle_param_get_attack_data(long k) { return bp_get(k, table + 27 + kind_of(k) * 12); }
void *battle_param_get_resist_data(long k) { return bp_get(k, table + 63 + kind_of(k) * 8); }
void *battle_param_get_movement_data(long k) { return bp_get(k, MOVE(k - 0x2C)); }

void TObjEnemy_call_init_from_enemy_entry(void *o, void *rec) {     // 8C012AA8
    ObEnemy *e = (ObEnemy *)o;
    char *r = (char *)rec;
    e->set_index = *(short *)r;
    e->entity_id = *(unsigned short *)(r + 6);
    e->pos = *(Vec3f *)(r + 0x10);
    e->room = *(short *)(r + 8);
}
static unsigned short ids_seen[64];
static long ids_n, ids_bad;
void TObjEnemy_init_position(void *o) {                             // inscrit l'identifiant : pas de doublon vivant
    ObEnemy *e = (ObEnemy *)o;
    e->center = e->pos;
    for (long i = 0; i < ids_n; i++)
        ids_bad += ids_seen[i] == e->entity_id;
    if (ids_n < 64)
        ids_seen[ids_n++] = e->entity_id;
}
static long drop_index = -1, map_resets, damage_clears, prev_saves, textures, tex_bad;
void TObjEnemy_set_drop_rt_index(void *e, long i) { drop_index = i; }
void enemy_reset_map_state_entry(void *e) { map_resets++; }
void TObjEnemy_clear_damage_state(void *e) { damage_clears++; }
void TObjEnemy_save_prev_phase(void *e) { prev_saves++; }
void njSetTexture(void *t) { textures++; tex_bad += t == 0; }
void njRotateX(void *m, long a) {}
void njRotateY(void *m, long a) {}
void njRotateZ(void *m, long a) {}
void enemy_draw_select_render_state(void) {}
void nj_control_3d_clear_0x400(void) {}
void FUN_8c39ec04(void) {}
static void *init_stats, *init_attack, *init_resist;    // dernières fiches données
void TObjEnemy_init_battle_params(void *o, void *s, void *a, void *r) {
    ObEnemy *e = (ObEnemy *)o;
    init_stats = s;
    init_attack = a;
    init_resist = r;
    if (s) {
        e->stats = stats0;
        e->max_hp = e->current_hp = e->o.name[6] != 'M' ? max_hp0 : e->o.name[9] == 0 ? mag_hp0 : 40;
    }
}
void TObjEnemy_reload_battle_params_keep_hp(void *o, void *s, void *a, void *r) {
    short *x = (short *)r;
    reloads++;
    bad += s != 0 || a != 0 || r == 0;
    short top = x[1];                               // toutes au plus haut, sauf une
    long hi = 0;
    for (long i = 2; i <= 5; i++)
        if (x[i] > top)
            top = x[i];
    for (long i = 1; i <= 5; i++)
        hi += x[i] == top;
    bad += hi < 4;
}
void entity_set_attribute_native(void *e) { attr[0]++; }
void entity_set_attribute_abeast(void *e) { attr[1]++; }
void entity_set_attribute_machine(void *e) { attr[2]++; }
void entity_set_attribute_dark(void *e) { attr[3]++; }
long boss_any_player_in_photon_chain(void) { return chain; }
void LockOn_offer_object_as_target_wrap(void *e) { locks++; }
long radar_add_marker_scaled(Vec3f *p, long c, short k, short f, float s) { markers++; return 0; }
long is_edit_mode(void) { return edit; }
void camera_quake(long k) { quakes++; }
void camera_restore_player_mode(void) { cam_restore++; }
static Vec3f cam_at, cam_eye;
void camera_set_player_relative_view(Vec3f *at, Vec3f *eye) { cams++; cam_at = *at; cam_eye = *eye; }
static void sound(long id) { if ((unsigned long)(id - EXT193B_SE) >= SE_KEPT) bad++; else se_n[id - EXT193B_SE]++; }
long snd_play_se_at_pos(long id, Vec3f *p, long a, long b) { sound(id); return 0; }
long snd_play_se_for_owner(long id, void *o, Vec3f *p, long a, long b) { sound(id); bad += o == 0; return 0; }

// joueurs : 0 et 1 présents, 2 et 3 absents
static ObEnemy players[4];
static long player_gone[4] = { 0, 0, 1, 1 };
static void *player_vt[2 + 110];
void *get_player_by_id(long id) { return id >= 0 && id < 2 ? &players[id] : 0; }
static float p_recv(ObEnemy *p, void *src, void *sphere, ObHit h) {
    strikes++;
    strike_bad += h.kind != 0 || h.power < 1.0f || src == 0 || (p != &players[0] && p != &players[1]);
    return h.power;
}
static void p_status(long k) { statuses[k]++; }
static void p_conf(void *p, long a) { p_status(0); }
static void p_freeze(void *p, long a) { p_status(1); }
static void p_shock(void *p, long a) { p_status(2); }

// coup reçu par la forme ou un mag (parent DC : PV retirés)
static long recv_n;
static float e_recv(ObEnemy *e, void *src, void *sphere, ObHit h) {
    recv_n++;
    e->current_hp -= (short)h.power;
    return h.power;
}
static long took;
static long took_damage(void *e) { return took; }

// particules : mode 1 une image ; émetteur jusqu'au drapeau 1
static void *ptcl_vt[2 + 5];
static void *ptcl_dtor(void *o, short del) { ptcl_live--; return TObject_dtor(o, del); }
static void ptcl_run(void *v) { if (((Ptcl *)v)->mode == 1) ((ObObj *)v)->flags |= 1; }
void *TParticleCtrl_ctor4(void *o, Vec3f *p, const long *ang, const void *entry, long mode, long a, long limit, long own,
                          unsigned short flags) {
    Ptcl *c = (Ptcl *)o;
    TObject_ctor(c, &root07);
    c->o.vt = ptcl_vt;
    c->mode = mode;
    ptcl_live++;
    bad += flags != 0x40 || ang == 0 || (mode != 0 && mode != 1);
    long k = (const unsigned long *)entry - particle_entries;
    if (k >= 0 && k < 0x180 * EXT193B_PTCL_WORDS) {
        ptcl_dc++;
        k = _l_divs(k, EXT193B_PTCL_WORDS);
        ptcl_fallback += k == 0x121;
    } else {
        k = _l_divs((const unsigned long *)entry - ext193b_ptcl_table, EXT193B_PTCL_WORDS);
        if (k >= 0 && k < EXT193B_PTCL_N)
            ptcl_n[k]++;
        else
            bad++;
    }
    return c;
}
void TParticleCtrl_set_position(void *c, Vec3f *p) { bad += c == 0 || p == 0; }

// boîte de collision de la carte
static void *csn_vt[2 + 5];
static CsnRec csn_rec;
static void *csn_dtor(void *o, short del) { csn_live--; return TObject_dtor(o, del); }
void *TObjMapCsn_create(CsnRec *rec) {
    ObObj *o = (ObObj *)take(0x100);
    TObject_ctor(o, &rootcsn);
    o->vt = csn_vt;
    csn_rec = *rec;
    csn_made++;
    csn_live++;
    return o;
}

// ---- dessin : nœuds à une place fixe, sauf les pieds (motion) -----------------------------------------------
// pieds GC : nœuds 0x1E (A) et 0x16 (B), pas 0x20 et 0x18 ; le pied posé recule pendant que l'autre avance
static void (*node_cb)(void);
void set_object_node_callback(void (*cb)(void)) { node_cb = cb; }
static float node_x(long n) { return (float)(n - 40) * 0.5f; }
void entity_draw_simple_motion(void *v) {
    ObEnemy *e = (ObEnemy *)v;
    Anim *a = (Anim *)v;
    Vec3f base = mstack[mp];
    long k = (long *)e->model - model_mark;
    draw_bad += k != 1 && k != 4 && k != 5;
    draws++;
    if (k == 1)
        return;                                     // mag : pas de nœud relevé
    float c = a->count > 0.0f ? a->frame / a->count : 0.0f;
    long ph = (long)(c * 65536.0f * 2.0f);
    float s = njSin(ph), co = njCos(ph);
    for (long n = 0; n < 0x60; n++) {
        mstack[mp].x = base.x + node_x(n);
        mstack[mp].y = base.y + 30.0f;
        mstack[mp].z = base.z + 1.0f;
        if (n == 0x1E || n == 0x20 || n == 0x16 || n == 0x18) {
            long side = n == 0x16 || n == 0x18;
            float up = side ? -co : co;
            mstack[mp].y = base.y + (up > 0.0f ? up * 12.0f : 0.0f);
            mstack[mp].z = base.z + (side ? -s : s) * 12.0f;
        }
        if (node_cb)
            node_cb();
    }
    mstack[mp] = base;
}
void njCnkSimpleDrawObject(NjObject *o) {
    rock_draws++;
    rock_bad += (long *)o < rock_mark || (long *)o >= rock_mark + 7;
}
void draw_object_motion_simple(NjObject *o, NjMotion *m, float f) {
    mine_draws++;
    draw_bad += (long *)o != &model_mark[2] || m != &mo[0] || f < 0.0f || f >= 10.0f;
}

// ---- aides du contrôleur (comportement de ext/enemy193/olga_common.cpp) -----------------------------------
static long plot0[4], child_next, places, hits_direct;
static Olga2 *cur;
BinModel *ext193_bml(void) { return bml_none ? 0 : &bml0; }
long ext193_story_mode(void) { return 0; }
long ext193_normal(void) { return difficulty == 0; }
long ext193_child_ids(void *plot, unsigned short *id, short *index) {
    bad += plot != plot0;
    if (child_next <= 0 || child_next >= 0x1FD)    // comme ext193_child_ids_left : 0x1FD - n restants
        return 0;
    *index = (short)(0x40 + child_next);
    *id = (unsigned short)(0x1000 + child_next);
    child_next++;
    return 1;
}
long ext193_player_targetable(void *p) {
    if (p == 0)
        return 0;
    for (long i = 0; i < 4; i++)
        if (p == &players[i])
            return !player_gone[i];
    bad++;
    return 0;
}
long ext193_player_here(void *p) { return ext193_player_targetable(p); }
long ext193_hit_player(unsigned short id, long n) { hits_direct++; bad += id > 1 || n < 1; return n; }
static unsigned short sorted[4];
long ext193_sort_players(void) {
    long n = 0;
    for (long i = 0; i < 2; i++)
        if (!player_gone[i])
            sorted[n++] = (unsigned short)i;
    if (n == 2 && players[1].current_hp > players[0].current_hp)
        sorted[0] = 1, sorted[1] = 0;
    return n;
}
unsigned short ext193_sorted_player(long i) { return i >= 0 && i < ext193_sort_players() ? sorted[i] : 0xFFFF; }
unsigned short ext193_random_player(void) {
    long n = ext193_sort_players();
    return n ? sorted[rand() % n] : 0xFFFF;
}
// en ligne (docs/dc/566) : les paquets de la console qui mène sont notés, puis rejoués à l'autre
static struct { long at, kind; NetBits c; } sent[1200];
static long sent_n, sent_bad, online, lead, net_now;
long ext193_online(void) { return online; }
long ext193_leads(void) { return !online || lead; }
long ext193_child_at(void *plot, long n) {
    if (n > 0)
        child_next = n;
    return child_next;
}
void ext193_net_send(long kind, void *form, const NetBits *c) {
    if (!online)
        return;
    sent_bad += !lead || c->at > NET_BODY * 8;
    if (sent_n < 1200) {
        sent[sent_n].at = net_now;
        sent[sent_n].kind = kind;
        sent[sent_n++].c = *c;
    }
}

void ext193_place_player(void *p, Vec3f *pos) { places++; ((ObEnemy *)p)->pos = *pos; }
void ext193_vibrate(float radius, Vec3f *pos, short power, long freq) { vib++; }
long ext193_jitter(float k, long n) { return n < 1 ? 1 : n; }
float ext193_room2_distance(Vec3f *p) {
    float dx = p->x - OLGA193_ROOM2_X, dz = p->z;
    return sq(dx * dx + dz * dz);
}
float ext193_ease(float t) { return t < 0.0f ? 0.0f : t > 1.0f ? 1.0f : (1.0f - njCos((long)(t * 32768.0f))) * 0.5f; }

// ---- essai -------------------------------------------------------------------------------------
static unsigned long *selftest_buf;
static long nres;
static void check(long k, long ok) { selftest_buf[nres++] = k << 1 | (ok != 0); }

static long near_eq(float a, float b) { return absf(a - b) < 0.05f; }

static void init(void) {
    long i;
    for (i = 2; i < 112; i++)
        TObjEneDD_ST_vtable[i] = player_vt[i] = (void *)stub_generic;
    for (i = 2; i < 7; i++)
        TObject_vtable[i] = ptcl_vt[i] = csn_vt[i] = (void *)stub_generic;
    TObject_vtable[2] = (void *)TObject_dtor;
    TObjEneDD_ST_vtable[2 + 25] = (void *)e_recv;
    TObjEneDD_ST_vtable[2 + 41] = (void *)took_damage;
    player_vt[2 + 25] = (void *)p_recv;
    player_vt[2 + 56] = (void *)p_conf;
    player_vt[2 + 57] = (void *)p_freeze;
    player_vt[2 + 58] = (void *)p_shock;
    ptcl_vt[2] = (void *)ptcl_dtor;
    ptcl_vt[3] = (void *)ptcl_run;
    csn_vt[2] = (void *)csn_dtor;
    root04.vt = root07.vt = rootcsn.vt = TObject_vtable;
    for (i = 0; i < 4; i++) {
        players[i].o.vt = player_vt;
        players[i].current_hp = (short)(1000 - i * 100);
    }
    for (i = 0; i < 14; i++) {
        bml_ents[i].object = (NjObject *)&model_mark[i];
        bml_ents[i].texlist = &texlist0;
    }
    for (i = 0; i < 7; i++) {
        rock_ents[i].object = (NjObject *)&rock_mark[i];
        rock_ents[i].texlist = i ? 0 : &rock_tex;
    }
    for (i = 0; i < 62; i++) {
        mo[i].nb_frame = 30 + (i & 7) * 4;
        bml_list[i].motion = &mo[i];
    }
    bml0.entry = bml_ents;
    bml0.motion = bml_list;
    // résistances : feu .. obscurité (shorts 1..5) de 20 à 40 ; mouvements 0x2C, 0x2D, 0x2E, 0x2F
    for (long d = 0; d < 4; d++) {
        unsigned long *p = table + d * EXT193B_BP_WORDS;
        for (long k = 0; k < 3; k++)
            for (long j = 1; j <= 5; j++)
                ((short *)(p + 63 + k * 8))[j] = (short)(20 + j * 4);
        static const float f[4][6] = { { 40.0f, 30.0f, 50.0f, 25.0f, 35.0f, 60.0f }, { 0.0f, 22.0f, 50.0f, 0, 0, 0 },
                                       { 150.0f, 2.0f, 1.2f, 1.2f, 0, 0 }, { 1.0f, 1.0f, 1.5f, 120.0f, 0, 0 } };
        static const long v[6] = { 300, 600, 500, 60, 25, 10 };
        for (long k = 0; k < 4; k++) {
            for (long j = 0; j < 6; j++)
                ((float *)(p + 87))[k * 12 + j] = f[k][j];
            for (long j = 6; j < 12; j++)
                p[87 + k * 12 + j] = 0;
        }
        for (long j = 0; j < 6; j++)
            p[87 + 6 + j] = v[j];
    }
}

static Olga2 *make(long variant) {
    static long rec[0x40 / 4];
    OlgaSpawn193 s;
    for (long i = 0; i < 0x40 / 4; i++)
        rec[i] = 0;
    ((short *)rec)[0] = 0x40 + 0x1FF;              // contrôleur : rang 0x40, identifiant 0x1000 ; forme 2 : + 0x1FF
    ((short *)rec)[3] = 0x1000 + 0x1FF;
    s.plot = plot0;
    s.rec = rec;
    s.entity_id = 0x1000 + 0x1FF;
    s.set_index = 0x40 + 0x1FF;
    s.second = 1;
    s.variant = variant;
    child_next = 1;
    ids_n = 0;
    players[0].pos.x = OLGA193_ROOM2_X + 20.0f;
    players[0].pos.y = 0.0f;
    players[0].pos.z = 150.0f;
    players[1].pos.x = OLGA193_ROOM2_X - 80.0f;
    players[1].pos.y = 0.0f;
    players[1].pos.z = -60.0f;
    cur = (Olga2 *)ext193b_create(&s);
    return cur;
}
static long clock, bound_bad, phase_bad, nodes_bad, mines_max, mine_kills, mag_kills, mags_dead_seen, berserk_frames;
static long phase_seen[0x24], phase_frames[0x24], mag_phase_seen[6];
static ObMine *mines[64];
static long find_mines(void) {                      // mines vivantes de root04 (ni la forme ni ses mags)
    long n = 0;
    for (ObObj *c = CHILD(&root04); c; c = NEXT(c))
        if (c->name && c->name[0] == 'T' && c->name[6] == 'M' && c->name[9] == 'M' && n < 64)
            mines[n++] = (ObMine *)c;
    return n;
}
static long find_mags(ObMag **out) {
    long n = 0;
    for (ObObj *c = CHILD(&root04); c; c = NEXT(c))
        if (c->name && c->name[6] == 'M' && c->name[9] == 0 && n < 2)
            out[n++] = (ObMag *)c;
    return n;
}
// une image : joueurs qui tournent, tâches, puis dessin
static void frame(void) {
    clock++;
    players[0].pos.x = OLGA193_ROOM2_X + 150.0f * njSin(clock * 37);
    players[0].pos.z = 150.0f * njCos(clock * 53);
    if (cur) {                                      // le second joueur reste près de la forme
        players[1].pos.x = cur->e.pos.x + 40.0f * njSin(clock * 91);
        players[1].pos.z = cur->e.pos.z + 40.0f * njCos(clock * 91);
        players[1].pos.y = 0.0f;
    }
    TObject_run_tasks(&root04);
    TObject_run_tasks(&root07);
    TObject_run_tasks(&rootcsn);
    if (cur) {
        long p = cur->phase;
        if (p >= 0 && p <= 0x23) {
            phase_seen[p] = 1;
            phase_frames[p]++;
        } else
            phase_bad++;
        float dx = cur->e.pos.x - OLGA193_ROOM2_X, dz = cur->e.pos.z;
        bound_bad += dx * dx + dz * dz > 400.0f * 400.0f || absf(cur->e.pos.y) > 0.01f;
        bound_bad += cur->e.phase != (short)p || cur->blend < 0.0f || cur->blend > 1.0f || cur->tint < 0.0f || cur->tint > 1.0f;
        bound_bad += cur->hist[0] != p;
        berserk_frames += cur->berserk;
        for (long i = 0; i < 2; i++)
            if (cur->mag[i]) {
                ObMag *m = cur->mag[i];
                mag_phase_seen[m->phase]++;
                bound_bad += m->phase < 0 || m->phase > 5 || m->grey < 0.0f || m->grey > 1.0f || m->charge < 0.0f
                             || m->charge > 1.0f || m->olga != cur;
            }
    }
    long n = find_mines();
    if (n > mines_max)
        mines_max = n;
    TObject_render_nodes(&root04);
    if (cur && !cur->dead && cur->nodes[0].x == 0.0f && cur->nodes[0].z == 0.0f)
        nodes_bad++;
    bad += mp != 0;
}
static void drain(void) {
    for (long i = 0; i < 10; i++) {
        TObject_run_tasks(&root04);
        TObject_run_tasks(&root07);
        TObject_run_tasks(&rootcsn);
    }
}
static void kill_form(void) {                       // le contrôleur détruit la forme (GC : drapeau 1)
    if (cur)
        cur->e.o.flags |= 1;
    cur = 0;
    for (long i = 0; i < 4; i++)
        drain();
}
static long clean(void) {
    return live == rock_live && ents == 0 && sph_live == 0 && ptcl_live == 0 && csn_live == 0 && ext193b_objects == 0
        && ext193b_rocks_live() == 0 && bad_free == 0 && mp == 0 && CHILD(&root04) == 0 && CHILD(&root07) == 0
        && CHILD(&rootcsn) == 0;
}
static void clear_counts(void) {
    long i;
    for (i = 0; i < SE_N; i++)
        se_n[i] = 0;
    for (i = 0; i < 0x24; i++)
        phase_seen[i] = phase_frames[i] = 0;
    for (i = 0; i < 6; i++)
        mag_phase_seen[i] = 0;
    for (i = 0; i < EXT193B_PTCL_N; i++)
        ptcl_n[i] = 0;
    strikes = ptcl_dc = ptcl_fallback = csn_made = mines_max = mine_kills = mag_kills = berserk_frames = 0;
    draws = rock_draws = mine_draws = cams = vib = places = quakes = hits_direct = possess_hits = 0;
    statuses[0] = statuses[1] = statuses[2] = 0;
}
// combat simulé : coups (receive_attack) toutes les 16 images, deux temps sur trois ; mort à l'image `kill`
static long fight(long d, long kill, long variant) {
    long i;
    difficulty = d;
    ext193b_release_assets();
    ext193b_load_assets();
    Olga2 *b = make(variant);
    if (b == 0)
        return 0;
    for (i = 0; i < kill + 400; i++) {
        if (i < kill && (i & 15) == 15 && _l_mods(_l_divs(i, 400 + d * 100), 3) != 2 && b->e.current_hp > 41) {
            ObHit h;
            h.kind = (i & 64) ? 0 : (i & 128) ? b->resist_kind : 2;   // physique, élément faible, ou un autre
            h.power = 40.0f;
            short before = b->e.current_hp;
            ((Recv)b->e.o.vt[2 + 25])(b, &players[i & 1], 0, h);
            if (b->e.current_hp != before) {
                b->e.last_attacker_id = (unsigned short)(i & 1);
                took = 1;
                ((Fn)b->e.o.vt[2 + 70])(b);
            }
        }
        if (i == kill)
            b->e.current_hp = 0;
        player_gone[0] = player_gone[1] = i >= 3000 && i < 4500;   // personne à viser : marche sans cible (4, 5)
        ObMag *mg[2];
        long nm = find_mags(mg);
        for (long k = 0; k < nm; k++)               // un mag abattu de temps en temps
            if ((i % 700) == 350 + k * 50 && ext193b_mag_alive(mg[k])) {
                ((Fn)mg[k]->e.o.vt[2 + 70])(mg[k]);
                mg[k]->e.current_hp = 0;
                mag_kills++;
            }
        long n = find_mines();
        for (long k = 0; k < n; k++)               // une mine sur trois est abattue quand elle est armée
            if (mines[k]->phase == 2 && (mines[k]->roll % 3) == 0 && mines[k]->e.current_hp > 0) {
                mines[k]->e.current_hp = 0;
                mine_kills++;
            }
        frame();
        took = 0;
        if (ext193b_finished(b))
            break;
    }
    player_gone[0] = player_gone[1] = 0;
    return i;
}


#define NET_N 9000
#define NET_KILL 8000
static struct { short phase, x, y, z, hp, mines, how, ids, wanted; } track[NET_N];
static long net_bad, net_worst, net_first, net_end, net_seen, net_mines, net_mines_top, net_fell;
// le même combat chez celui qui mène (role 1), puis chez l'autre : paquets en retard de lag images, arrivée à l'image from ;
// takeover : à cette image, celui qui menait est parti
static void net_run(long role, long lag, long from, long takeover) {
    long i, next = 0, s0;
    ext193b_release_assets();
    ext193b_load_assets();
    online = 1;
    lead = role;
    if (role)
        sent_n = 0;
    s0 = sent_n;
    clock = from;
    Olga2 *b = make(1);
    if (from) {
        child_next = 0x101;                         // ses identifiants viennent des paquets
        b->e.current_hp = track[from].hp;
        ext193b_joined(b);
    }
    net_bad = net_worst = net_fell = net_seen = net_mines = net_mines_top = 0;
    net_first = net_end = -1;
    while (!role && next < s0 && sent[next].at < from)
        next++;
    for (i = from; i < NET_N; i++) {
        long t = i - (role ? 0 : lag);
        net_now = i;
        clock = t;
        if (takeover && t >= takeover)
            lead = 1;
        while (!lead && next < s0 && sent[next].at <= t) {
            NetBits c = sent[next].c;
            c.at = 0;
            ext193b_net(b, sent[next].kind, &c);
            net_fell += sent[next].kind == NET_ROCKS;
            next++;
        }
        if (role) {
            if ((i & 15) == 15 && _l_mods(_l_divs(i, 600), 3) != 2 && b->e.current_hp > 41)
                b->e.current_hp -= 40;
            if (i == NET_KILL)
                b->e.current_hp = 0;
        } else if (t >= from)
            b->e.current_hp = takeover && t >= takeover ? (short)(t < NET_KILL ? 500 : 0) : track[t].hp;
        frame();
        long m = find_mines();
        if (m > net_mines_top)
            net_mines_top = m;
        if (role) {
            track[i].phase = (short)b->phase;
            track[i].x = (short)b->e.pos.x;
            track[i].y = (short)b->e.pos.y;
            track[i].z = (short)b->e.pos.z;
            track[i].hp = b->e.current_hp;
            track[i].mines = (short)m;
            track[i].how = (short)(b->weak | b->resist_kind << 2 | b->third << 5 | b->berserk << 6 | b->defend << 7 | (b->target & 3) << 8 | b->iai << 10);
            track[i].wanted = (short)ext193b_rocks_wanted();
            track[i].ids = (short)child_next;
        }
        if (ext193b_finished(b)) {
            net_end = i;
            break;
        }
        if (role || t < 1 || t >= NET_KILL - 1 || takeover)     // la mort cache la dernière image
            continue;
        if (net_first < 0) {
            if (next == 0 || sent[next - 1].at < from || track[t].phase != b->phase)
                continue;
            net_first = t - from;
        }
        if (track[t].phase != b->phase) {           // un changement tombe une image plus tôt ou plus tard ; 0x22 : il attend le paquet
            net_bad += track[t - 1].phase != b->phase && track[t + 1].phase != b->phase && b->phase != 0x22;
            continue;
        }
        net_seen++;
        short how = (short)(b->weak | b->resist_kind << 2 | b->third << 5 | b->berserk << 6 | b->defend << 7 | (b->target & 3) << 8 | b->iai << 10), wanted = (short)ext193b_rocks_wanted();
        if (net_fell) {                             // juste après une chute : les mêmes places, à une près (un mag peut en casser une)
            short w = (short)(track[t].wanted - wanted);
            net_bad += w > 1 || w < -1;
            net_fell = 0;
        }
        net_bad += (track[t].how != how && track[t - 1].how != how && track[t + 1].how != how)
                   || (net_mines_top && track[t].ids != child_next && track[t - 1].ids != child_next && track[t + 1].ids != child_next);
        net_mines += track[t].mines != m && track[t - 1].mines != m && track[t + 1].mines != m;
        long dx = 0x7FFF;                           // place la plus proche, à une image près (les vols sont rapides)
        for (long k = t - 1; k <= t + 1; k++) {
            long u = track[k].x - (long)b->e.pos.x, v = track[k].y - (long)b->e.pos.y, w = track[k].z - (long)b->e.pos.z;
            u = (u < 0 ? -u : u) + (v < 0 ? -v : v) + (w < 0 ? -w : w);
            if (u < dx)
                dx = u;
        }
        if (track[t - 1].phase != track[t].phase || track[t + 1].phase != track[t].phase)
            continue;                               // au changement, une image d'avance ou de retard
        if (dx > net_worst)
            net_worst = dx;
    }
    online = 0;
    if (!role && !takeover)
        sent_bad += sent_n != s0;                   // celui qui suit n'envoie rien
    sent_n = role ? sent_n : s0;
    kill_form();
}

long selftest_main(unsigned long *buf) {
    selftest_buf = buf;
    Olga2 *b;
    long i, n, ok;
    init();

    // chargement : sans BML commun, pas de forme ; sans BML des rochers, la forme vit quand même
    bml_none = 1;
    ext193b_load_assets();
    check(1, make(0) == 0 && live == 1 && rock_loads == 1 && rock_bad == 0);   // le BML des rochers reste chargé
    bml_none = 0;
    ext193b_release_assets();
    check(2, live == 0 && rock_releases == 1);

    // création
#if defined SELFTEST_DC
    bp_n = 0;
#endif
    ext193b_load_assets();
    attr[0] = attr[1] = attr[2] = attr[3] = 0;
    b = make(2 | 4 * 2);                            // variante : faible 2 (machine), élément 3 (foudre)
    ObMag *mg[2];
    ok = b && b->phase == 0 && b->e.phase == 0 && near_eq(b->e.pos.x, OLGA193_ROOM2_X) && near_eq(b->e.pos.z, 0.0f)
         && b->e.angle_y == 0x8000 && b->e.sphere_count == 3 && b->e.current_hp == max_hp0 && b->plot == plot0
         && b->weak == 2 && b->resist_kind == 3 && attr[2] >= 1 && reloads >= 1 && b->possessed == 0xFFFF
         && ext193b_create((OlgaSpawn193 *)0) == 0 && drop_index == 0x4F && map_resets == 3;
    check(3, ok && sph_gc == 0 && sph_live == 3 && ents == 3 && find_mags(mg) == 2 && b->mag[0] && b->mag[1]
             && b->mag[0]->e.entity_id == 0x11FE && b->mag[1]->e.entity_id == 0x11FD && b->mag[1]->e.set_index == 0x23D && b->mag[0]->e.current_hp == mag_hp0);
#if defined SELFTEST_REAL
    ok = b->p_stomp > 0 && b->p_dpb_at > 0 && b->p_bsk_at > 0 && b->p_kamae > 0 && b->mag[0]->dead_wait > 0;
#else
    ok = b->p_stomp == 30 && b->p_possess == 35 && b->p_bj_wait == 60 && b->p_dpb_at == 300 && b->p_bsk_at == 600
         && b->p_bsk_end == 500 && b->p_kamae == 60 && b->p_pct3 == 25 && b->p_pct6 == 10 && near_eq(b->p_bsk_k, 1.5f)
         && b->p_info == 120 && near_eq(b->p_walk3[0], 1.2f) && b->mag[0]->dead_wait == 150 && near_eq(b->mag[0]->speed_k, 2.0f);
#endif
#if defined SELFTEST_DC
    ok = ok && bp_n >= 9 && bp_idx[0] == 0x2C;
#endif
    check(4, ok);

    // attente : 90 images, puis une décision ; dessin : nœuds relevés, pile rendue, caméra, marques
    clear_counts();
    chain = 1;
    frame();
    frame();
    ok = b->timer == 90;
    chain = 0;
    for (n = 0; n < 200 && b->phase == 0; n++)
        frame();
    check(5, ok && n == 90 && b->phase != 0 && b->phase != 0x22 && nodes_bad == 0 && draws >= n && draw_bad == 0);
    ok = near_eq(b->nodes[0].x, b->e.pos.x + node_x(1)) && near_eq(b->nodes[0].y, 30.0f) && near_eq(b->nodes[18].z, b->e.pos.z + 2.0f);
    check(6, ok && prev_saves > 0 && textures > 0 && tex_bad == 0 && cams > 0 && markers > 0 && locks > 0 && collides > 0 && bad == 0 && motion_bad == 0);

    // édition : ni tâche ni dessin
    edit = 1;
    long d0 = draws, t0 = b->timer;
    frame();
    edit = 0;
    check(7, draws == d0 && b->timer == t0);

    // mort en pleine phase : 0x23 tout de suite, la forme a fini, les mags s'en vont ; le contrôleur la détruit
    b->e.current_hp = 0;
    frame();
    frame();
    check(8, b->phase == 0x23 && ext193b_finished(b) && (b->e.entity_flags & 0x800) && b->mag[0] == 0 && find_mags(mg) == 0);
    Vec3f where;
    ext193b_position(b, &where);
    short ra, rb, rout[4];
    b->e.last_attacker_id = 1;
    b->e.killer_id = 0;
    b->hitters[0] = 1;
    ext193b_rewards(b, &ra, &rb, rout);
    ok = ra == 1 && rb == 0 && rout[0] == 1 && rout[1] == -1 && damage_clears == 0 && near_eq(where.x, b->e.pos.x);
    // le contrôleur reçoit les fiches de la forme (GC 802AC180) : l'expérience de la victoire est lue dans ses statistiques
    static ObEnemy chief;
    chief.stats = 0;
    chief.o.name = b->e.o.name;
    init_stats = init_attack = init_resist = 0;
    ext193b_stats(&chief);
    ok = ok && chief.stats && init_stats && init_stats == ext193b_bp.stats[BP_OLGA]
         && init_attack == ext193b_bp.attack[BP_OLGA] && init_resist == ext193b_bp.resist[BP_OLGA];
    long r0 = cam_restore;
    kill_form();
    check(9, ok && clean() && cam_restore == r0 + 1);

    // quatre combats jusqu'à la mort
    static long frames_of[4], strikes_of[4], csn_of[4], mines_of[4], bsk_of[4], mk_of[4], status_of[4], rocks_of[4];
    static long seen_of[4][0x24], mag_of[4][6];
    for (long d = 0; d < 4; d++) {
        clear_counts();
        frames_of[d] = fight(d, 16000 + d * 2000, d * 5);
        for (i = 0; i < 0x24; i++)
            seen_of[d][i] = phase_seen[i];
        for (i = 0; i < 6; i++)
            mag_of[d][i] = mag_phase_seen[i];
        strikes_of[d] = strikes;
        csn_of[d] = csn_made;
        mines_of[d] = mines_max;
        bsk_of[d] = berserk_frames;
        mk_of[d] = mine_kills;
        status_of[d] = statuses[0] + statuses[1] + statuses[2];
        rocks_of[d] = rock_draws;
        ok = cur && ext193b_finished(cur) && phase_frames[0x23] > 0;
        kill_form();
        check(10 + d, ok && clean() && phase_bad == 0 && bound_bad == 0 && bad == 0 && draw_bad == 0 && rock_bad == 0
                      && strike_bad == 0 && motion_bad == 0 && ids_bad == 0);
    }
    // Normal : jamais la furie ; au-delà, furie, possession et retour au calme
    ok = bsk_of[0] == 0 && !seen_of[0][0x18] && !seen_of[0][0x1B];
    long furious = 0;
    for (long d = 1; d < 4; d++)
        furious += bsk_of[d] > 0 && seen_of[d][0x18] && seen_of[d][0x1B] && seen_of[d][0x1C];
    check(14, ok && furious >= 2);
    // phases vues au fil des combats
    // (0x22 ne dure jamais une image : sa décision tombe aussitôt ; 0x19 est rare ; des coups enchaînés 0x12..0x17, deux au moins)
    static const unsigned char want[] = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0xA, 0xB, 0xC, 0xD, 0xE, 0xF, 0x10, 0x11, 0x18,
                                          0x1A, 0x1B, 0x1C, 0x1D, 0x1E, 0x1F, 0x23 };
    for (i = 0, ok = 1; i < (long)sizeof want; i++)
        ok = ok && (seen_of[0][want[i]] | seen_of[1][want[i]] | seen_of[2][want[i]] | seen_of[3][want[i]]);
    for (i = 0x12, n = 0; i <= 0x17; i++)
        n += (seen_of[0][i] | seen_of[1][i] | seen_of[2][i] | seen_of[3][i]) != 0;
    check(15, ok && n >= 2);
    // rochers : tombés, posés (boîte), dessinés ; plus à Normal qu'en Ultimate (4 - difficulté + 1)
    check(16, csn_of[0] > 0 && csn_of[3] > 0 && rocks_of[0] > 0 && csn_rec.params[0] == 2
              && (near_eq(csn_rec.scale.x, 7.2f) || near_eq(csn_rec.scale.x, 14.4f)) && near_eq(csn_rec.scale.y, 35.0f));
    // joueurs touchés à chaque difficulté ; mags : tirs, mines, morts et réveils
    ok = strikes_of[0] > 0 && strikes_of[1] > 0 && strikes_of[2] > 0 && strikes_of[3] > 0;
    long mined = 0, revived = 0;
    for (long d = 0; d < 4; d++) {
        mined += mines_of[d] >= 3 && mk_of[d] > 0;
        revived += mag_of[d][4] > 0 && mag_of[d][5] > 0 && mag_of[d][2] > 0 && mag_of[d][3] > 0;
    }
    check(17, ok && mined >= 2 && revived >= 2);
    // mines : statut selon l'élément (chance 50 %) ou coup
    check(18, status_of[0] + status_of[1] + status_of[2] + status_of[3] > 0);

    // sons et particules d'un combat
    clear_counts();
    fight(2, 9000, 7);
    kill_form();
    ok = se_n[SE_STEP] > 0 && se_n[SE_WAVE] > 0 && se_n[SE_ROCKS] > 0 && se_n[SE_LAND] > 0 && se_n[SE_CRUSH] > 0
         && se_n[SE_MAG_LOOP] > 0 && se_n[SE_SEARCH] > 0;
    check(19, ok && bad == 0 && clean());
#if defined SELFTEST_DC || defined SELFTEST_REAL
    ok = ptcl_fallback > 0 || ptcl_n[12] > 0;
#else
    ok = ptcl_n[12] > 0 && ptcl_n[18] > 0 && ptcl_n[20] > 0 && ptcl_n[9] > 0 && ptcl_fallback == 0 && ptcl_dc == 0;
#endif
    check(20, ok);

    // détruite avec des mines, des rochers et des éclats en vie : rien ne fuit
    difficulty = 3;
    b = make(1);
    for (i = 0; i < 20000 && (find_mines() == 0 || ext193b_rocks_live() == 0); i++) {
        if ((i & 15) == 15 && b->e.current_hp > 2000)
            b->e.current_hp -= 30;
        frame();
    }
    check(21, find_mines() > 0 && ext193b_rocks_live() > 0 && count_children(&b->child_root) >= 0);
    kill_form();
    check(22, clean());

    // furie : un coup d'un autre élément frappe le joueur possédé, pas la forme
    difficulty = 2;
    b = make(0);
    for (i = 0; i < 40000 && !(b->berserk && b->possessed != 0xFFFF && b->phase == 0x1B); i++) {
        if ((i & 15) == 15 && b->e.current_hp > 1000) {
            b->e.current_hp -= 40;
            ((Fn)b->e.o.vt[2 + 70])(b);
        }
        frame();
    }
    ok = b->berserk && b->possessed != 0xFFFF;
    short hp = b->e.current_hp;
    long h0 = hits_direct, r1 = recv_n;
    ObHit h;
    h.kind = b->resist_kind == 1 ? 2 : 1;
    h.power = 50.0f;
    ((Recv)b->e.o.vt[2 + 25])(b, &players[0], 0, h);
    ok = ok && b->e.current_hp == hp && hits_direct == h0 + 1 && recv_n == r1;
    h.kind = b->resist_kind;
    ((Recv)b->e.o.vt[2 + 25])(b, &players[0], 0, h);
    check(23, ok && b->e.current_hp == hp - 50 && recv_n == r1 + 1);
    kill_form();

    // chute de rochers : (4 - difficulté) + 1 places hors histoire ; mag touché seulement quand il est à portée, et
    // ses PV perdus comptent à la forme
    ok = 1;
    for (long d = 0; d < 4; d++) {
        difficulty = d;
        b = make(0);
        ext193b_rocks_fall(b, 0);
        ok = ok && ext193b_rocks_wanted() == 5 - d;
        kill_form();
    }
    difficulty = 1;
    b = make(0);
    ok = ok && find_mags(mg) == 2;
    ObMag *m0 = b->mag[0];
    h.kind = 1;
    h.power = 30.0f;
    m0->phase = 1;                                  // retour : hors d'atteinte
    hp = m0->e.current_hp;
    ((Recv)m0->e.o.vt[2 + 25])(m0, &players[0], 0, h);
    ok = ok && m0->e.current_hp == hp;
    m0->phase = 0;
    long dmg0 = b->dmg;
    ((Recv)m0->e.o.vt[2 + 25])(m0, &players[0], 0, h);
    ok = ok && m0->e.current_hp == hp - 30;
    frame();
    check(24, ok && b->dmg >= dmg0 + 30);
    kill_form();

    // tas : la forme et ses mags (grandes cases), petits objets ; plus rien après
    ext193b_release_assets();
    check(25, clean() && live == 0 && bytes == 0 && live_max < 400 && bytes_max < 0x10000);
    // en ligne : 26 celui qui mène, 27 l'autre, 28 avec retard, 29 arrivé en plein combat, 30 il prend la suite
    difficulty = 2;
    net_run(1, 0, 0, 0);
    check(26, sent_n > 15 && sent_bad == 0 && net_end >= NET_KILL && net_mines_top >= 3);
    // les mags volent librement de chaque côté : une mine peut éclater plus tôt d'un côté (5 % des images au plus)
#define FOLLOWS (net_bad == 0 && net_worst < 30 && net_mines * 20 < net_seen && net_seen > 1500 && sent_bad == 0 && net_end >= NET_KILL)
    net_run(0, 0, 0, 0);
    check(27, FOLLOWS && net_mines_top >= 3);
    net_run(0, 9, 0, 0);
    check(28, FOLLOWS);
    net_run(0, 5, 3000, 0);
    check(29, FOLLOWS && net_first < 700);
    net_run(0, 5, 0, 3000);
    check(30, sent_bad == 0 && net_end >= NET_KILL);
    check(31, clean());
    ext193b_release_assets();
    return nres;
}

}
