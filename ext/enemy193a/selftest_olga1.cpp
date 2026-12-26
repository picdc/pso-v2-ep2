// Phase 193, lot 193a (docs/dc/313a-olga-forme1.md) : essai de olga1.cpp, olga1_fx.cpp et zanzo193.cpp sous qemu-sh4,
// sans le jeu. tools/dc/enemy193a.py --selftest compile ce fichier avec les sources du lot (mwshc), les lie à
// 0x10001000 et lance le tout, deux fois : avec de fausses tables (écrites ici), puis SELFTEST_DC (bp_dc.cpp : replis).
// convert le lance une troisième fois avec SELFTEST_REAL et gc_data193a.cpp, hors du dépôt.
// Les fonctions du jeu sont des bouchons : ceux de ce fichier imitent le jeu (arbre d'objets d'après l'exécutable DC,
// matrices réduites à leur translation) ou notent leurs arguments ; les autres ne font rien. Les aides ext193_* du
// contrôleur sont imitées ici (comportement de ext/enemy193/olga_common.cpp).
// Ce qui n'est pas essayé : le vrai contrôleur, les vraies collisions, le vrai dessin, le son, la mémoire du jeu.
// Pas dans le manifeste : ce n'est pas une source de l'extension.
// @cases 31
// @flags -O4
#include "include/olga1.h"

extern "C" {

// ---- globales du jeu ---------------------------------------------------------------------------
struct THeap { long f; };
struct CsnCtrl { char _pad_0000[0x20]; void *entries[0x200]; };
struct CsnRec { char head[0x24]; float scale[3]; long params[3]; };
struct AttackDesc { long type; float power; float radius; float push; unsigned long flags; };
struct Ptcl { OlObj o; long mode; };
static THeap heap0;
THeap *obj_heap = &heap0;
static OlObj root04, root07, rootcsn;
void *tl_04 = &root04;
unsigned long local_slot = 0;
static CsnCtrl csn0;
CsnCtrl *map_csn_ctrl = &csn0;
unsigned long difficulty = 0;
static unsigned long dc_ptcl[0x180 * EXT193A_PTCL_WORDS];
unsigned long *particle_entries = dc_ptcl;
void *TObjEneDD_ST_vtable[2 + 110];
void *TObject_vtable[2 + 5];

static unsigned long table[4 * EXT193A_BP_WORDS];
#if !defined SELFTEST_REAL && !defined SELFTEST_DC
static unsigned long particles[EXT193A_PTCL_N * EXT193A_PTCL_WORDS];
extern const unsigned long *const ext193a_bp_table = table;
extern const unsigned long *const ext193a_ptcl_table = particles;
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
static char slots[512][0x200], big[64][0x1000];
static char used[512], big_used[64];
static long live, live_max, bad_free;
static unsigned long bytes, bytes_max;
static unsigned short slot_size[512], big_size[64];
static void *take(unsigned long n) {
    long i;
    char *p = 0;
    if (n > 0x200) {
        for (i = 0; i < 64 && big_used[i]; i++)
            ;
        if (i < 64 && n <= 0x1000) {
            big_used[i] = 1;
            big_size[i] = (unsigned short)n;
            p = big[i];
        }
    } else {
        for (i = 0; i < 512 && used[i]; i++)
            ;
        if (i < 512) {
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
void syFree_wrap(void *p) { give(p); }
static void zero(void *p, unsigned long a, unsigned long b) {
    for (; a < b; a++)
        ((char *)p)[a] = 0;
}

// ---- arbre d'objets : +0x08 précédent (en boucle), +0x0C suivant, +0x14 premier enfant ----------------------------------------
typedef void (*Fn)(void *);
typedef void *(*Dtor)(void *, short);
#define PREV(o) (*(OlObj **)((char *)(o) + 0x08))
#define NEXT(o) (*(OlObj **)((char *)(o) + 0x0C))
#define CHILD(o) (*(OlObj **)((char *)(o) + 0x14))
static void link(OlObj *o, OlObj *p) {
    OlObj *f = p ? CHILD(p) : 0;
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
static void unlink(OlObj *o) {
    OlObj *f = o->parent ? CHILD(o->parent) : 0;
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
    ((OlObj *)o)->vt = TObject_vtable;
    link((OlObj *)o, (OlObj *)parent);
    return o;
}
void *TObject_dtor(void *v, short del) {
    OlObj *o = (OlObj *)v;
    while (CHILD(o))
        ((Dtor)CHILD(o)->vt[2])(CHILD(o), 1);
    unlink(o);
    if (del > 0)
        give(o);
    return o;
}
void TObject_run_tasks(void *v) {
    OlObj *c = CHILD(v), *n;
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
    for (OlObj *c = CHILD(v); c; c = NEXT(c))
        n++;
    return n;
}
void TObject_render_nodes(void *v) {
    for (OlObj *c = CHILD(v); c; c = NEXT(c))
        if (!(c->flags & 0x11))
            ((Fn)c->vt[2 + 2])(c), TObject_render_nodes(c);
}
static long ents;
void *TObjEneDD_ST_ctor(void *o, void *parent) {
    TObject_ctor(o, parent);
    zero(o, 0x20, 0x3DC);
    ((OlEnemy *)o)->phase = 0x41A3;
    ents++;
    return o;
}
void *TObjEneDD_ST_dtor(void *o, short del) {
    ents--;
    return TObject_dtor(o, del);
}
static long sph_live, sph_bad;
void entity_free_collision_spheres(void *e) {
    if (((OlEnemy *)e)->spheres) {
        give(((OlEnemy *)e)->spheres);
        sph_live--;
    }
    ((OlEnemy *)e)->spheres = 0;
}
void TObjEnemy_setup_collision_spheres(void *e, OlSphere *s, long n) {
    OlSphere *p = (OlSphere *)take(sizeof(OlSphere) * n);
    for (long i = 0; p && i < n; i++)
        p[i] = s[i];
    sph_live++;
    ((OlEnemy *)e)->spheres = p;
    ((OlEnemy *)e)->sphere_count = n;
}
static long sph_on[8];
void entity_spheres_place_from_offsets(void *e, Vec3f *p) {
    OlEnemy *o = (OlEnemy *)e;
    for (long i = 0; i < o->sphere_count; i++)
        o->spheres[i].world = p[i];
}
static long collides;
void entity_collide_with_players_and_enemies(void *e) {
    OlEnemy *o = (OlEnemy *)e;
    collides++;
    for (long i = 0; i < o->sphere_count && i < 8; i++) {
        sph_on[i] += o->spheres[i].flags & 1;
        sph_bad += (o->spheres[i].flags & ~1UL) != 0x10002;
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
void vec3_to_angles_bams(Vec3f *v, long *ax, long *az) { *ax = *az = 0; }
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
static long scales;
static float scale_x, scale_z;
void njScale(void *m, float x, float y, float z) { scales++; scale_x = x; scale_z = z; }
void enemy_camera_calc_point(const Vec3f *p, Vec3f *o) {
    o->x = p->x + mstack[mp].x;
    o->y = p->y + mstack[mp].y;
    o->z = p->z + mstack[mp].z;
}

// ---- BML commun (doublure) : 14 modèles, 62 motions ---------------------------------------------------------
static long model_mark[14];
static NjTexList texlist0;
static BmlEntry bml_ents[14];
static NjMotion mo[62];
static MotionEntry bml_list[62];
static BinModel bml0;
static long bml_none;

// ---- jeu ---------------------------------------------------------------------------------------
static long chain, edit, draws, link_draws, draw_bad, polys, poly_bad, blends, locks, markers, cams, vib, bad;
static long strikes, strike_type1, strike_bad, ray_draws;
static long se_n[SE_N], ptcl_n[EXT193A_PTCL_N], ptcl_live, ptcl_dc, ptcl_fallback, ptcl_146, csn_made, csn_live, csn_bad;
static float strike_power;
static Vec3f cam_at, cam_eye;
static long bp_idx[16], bp_n;
static float stats0[16];
static short max_hp0 = 5000;

#define MOVE(k) (table + 58 + (k) * 12)
static void *bp_get(long k, unsigned long *p) { bp_idx[bp_n++ & 15] = k; return p; }
void *battle_param_get_stats(long k) { return bp_get(k, table + (k == 0x2D ? 9 : 0)); }
void *battle_param_get_attack_data(long k) { return bp_get(k, table + 18 + (k == 0x2D ? 12 : 0)); }
void *battle_param_get_resist_data(long k) { return bp_get(k, table + 42 + (k == 0x2D ? 8 : 0)); }
void *battle_param_get_movement_data(long k) { return bp_get(k, MOVE(k == 0x2B ? 0 : k == 0x2D ? 1 : 2)); }
static long lists;
void *IntList_ctor(void *l, long n) { lists++; return l; }
void *IntList_dtor(void *l, short del) { lists--; if (del > 0) give(l); return l; }
void int_list_clear(void *l) {}

void TObjEnemy_call_init_from_enemy_entry(void *o, void *rec) {     // 8C012AA8
    OlEnemy *e = (OlEnemy *)o;
    char *r = (char *)rec;
    e->set_index = *(short *)r;
    e->entity_id = *(unsigned short *)(r + 6);
    e->pos = *(Vec3f *)(r + 0x10);
    e->room = *(short *)(r + 8);
}
static long mine_ids_bad, mine_n;
void TObjEnemy_init_position(void *o) {
    OlEnemy *e = (OlEnemy *)o;
    e->effect_pos = e->center = e->pos;
}
void TObjEnemy_init_battle_params(void *o, void *s, void *a, void *r) {
    OlEnemy *e = (OlEnemy *)o;
    if (s) {
        e->stats = stats0;
        e->max_hp = e->current_hp = max_hp0;
    }
}
long boss_any_player_in_photon_chain(void) { return chain; }
void LockOn_offer_object_as_target_wrap(void *e) { locks++; }
long radar_add_marker_scaled(Vec3f *p, long c, short k, short f, float s) { markers++; return 0; }
long is_edit_mode(void) { return edit; }
void camera_set_player_relative_view(Vec3f *at, Vec3f *eye) { cams++; cam_at = *at; cam_eye = *eye; }
static void sound(long id) { if ((unsigned long)(id - EXT193A_SE) >= SE_N) bad++; else se_n[id - EXT193A_SE]++; }
long snd_play_se_at_pos(long id, Vec3f *p, long a, long b) { sound(id); return 0; }
long snd_play_se_for_owner(long id, void *o, Vec3f *p, long a, long b) { sound(id); return 0; }

// joueurs : 0 et 1 présents, 2 et 3 absents
static OlEnemy players[4];
static long player_gone[4] = { 0, 0, 1, 1 };
static void *player_vt[2 + 110];
OlEnemy *get_player_by_id(long id) { return id >= 0 && id < 2 ? &players[id] : 0; }
void attack_probe_strike_at_point_listed(void *e, Vec3f *p, AttackDesc *d, void *l) {
    strikes++;
    strike_type1 += d->type == 1;
    strike_power = d->power;
    strike_bad += d->flags != 1 || d->radius <= 0.0f || d->push <= 0.0f || d->power < 1.0f || (d->type != 0 && d->type != 1)
                  || e == 0 || (p != &players[0].pos && p != &players[1].pos);
}

// particules : mode 1 une image ; émetteur jusqu'au drapeau 1
static void *ptcl_vt[2 + 5];
static void *ptcl_dtor(void *o, short del) { ptcl_live--; return TObject_dtor(o, del); }
static void ptcl_run(void *v) { if (((Ptcl *)v)->mode == 1) ((OlObj *)v)->flags |= 1; }
void *TParticleCtrl_ctor4(void *o, Vec3f *p, const long *ang, const void *entry, long mode, long a, long limit, long own,
                          unsigned short flags) {
    Ptcl *c = (Ptcl *)o;
    TObject_ctor(c, &root07);
    c->o.vt = ptcl_vt;
    c->mode = mode;
    ptcl_live++;
    bad += flags != 0x40 || ang == 0 || (mode != 0 && mode != 1);
    long k = (const unsigned long *)entry - particle_entries;
    if (k >= 0 && k < 0x180 * EXT193A_PTCL_WORDS) {
        ptcl_dc++;
        k = _l_divs(k, EXT193A_PTCL_WORDS);
        ptcl_fallback += k == 0x121;
        ptcl_146 += k == 0x146;
    } else {
        k = _l_divs((const unsigned long *)entry - ext193a_ptcl_table, EXT193A_PTCL_WORDS);
        if (k >= 0 && k < EXT193A_PTCL_N)
            ptcl_n[k]++;
        else
            bad++;
    }
    return c;
}
void TParticleCtrl_set_position(void *c, Vec3f *p) {}
void TParticleCtrl_set_rotation(void *c, const long *a) {}

// boîte de collision de la carte
static void *csn_vt[2 + 5];
static CsnRec csn_rec;
static void *csn_dtor(void *o, short del) {
    for (long i = 0; i < 0x200; i++)
        if (csn0.entries[i] == (char *)o + 0x30C)
            csn0.entries[i] = 0;
    csn_live--;
    return TObject_dtor(o, del);
}
void *TObjMapCsn_create(void *rec) {
    OlObj *o = (OlObj *)take(0x400);
    TObject_ctor(o, &rootcsn);
    o->vt = csn_vt;
    csn_rec = *(CsnRec *)rec;
    csn0.entries[0] = (char *)o + 0x30C;
    csn_made++;
    csn_live++;
    return o;
}

// ---- dessin : chaque nœud à une place qui dépend de son rang -----------------------------------------------
static void (*node_cb)(void);
void set_object_node_callback(void (*cb)(void)) { node_cb = cb; }
static float node_x(long n) { return (float)(n - 50) * 4.0f; }
void entity_draw_simple_motion(void *v) {
    OlEnemy *e = (OlEnemy *)v;
    Vec3f base = mstack[mp];
    long k = (long *)e->model - model_mark;
    draw_bad += k != 2 && k != 3 && k != 6;
    if (e->motion_ctrl & 4) {
        link_draws++;
        draw_bad += e->link_motion[1] != e->motion || e->link_motion[0] == 0 || e->motion_frame <= 0.0f || e->motion_frame >= 1.0f;
    } else
        draw_bad += e->motion_frame < 0.0f || e->motion_frame >= (float)(long)e->motion->nb_frame;
    draws++;
    for (long n = 0; n < 100; n++) {
        mstack[mp].x = base.x + node_x(n);
        mstack[mp].y = base.y + 5.0f - (float)(n & 3) * 10.0f;
        mstack[mp].z = base.z + 1.0f;
        if (node_cb)
            node_cb();
    }
    mstack[mp] = base;
}
void njCnkSimpleDrawObject(NjObject *o) { ray_draws++; draw_bad += (long *)o != model_mark; }
void njDrawPolygon3DEx(void *v, long n, long trans) { polys++; poly_bad += (n != 4 && n != 14) || trans != 1; }
void blend_mode_set_additive(void) { blends++; }
void blend_mode_set_alpha(void) { blends--; }

// ---- aides du contrôleur (comportement de ext/enemy193/olga_common.cpp) -----------------------------------
static long plot0[4], child_next, quake, tube, tints, uv_live, places;
static Olga1 *cur;
BinModel *ext193_bml(void) { return bml_none ? 0 : &bml0; }
long ext193_form1_alive(void) { return cur && !ext193a_finished(cur); }
long ext193_story_mode(void) { return 0; }
long ext193_normal(void) { return difficulty == 0; }
long ext193_child_ids_left(void *plot) {
    bad += plot != plot0;
    return child_next > 0 && child_next < 0x1FE ? 0x1FD - child_next : 0;
}
long ext193_child_ids(void *plot, unsigned short *id, short *index) {
    if (ext193_child_ids_left(plot) <= 0)
        return 0;
    *index = (short)(0x40 + child_next);
    *id = (unsigned short)(0x1000 + child_next);
    child_next++;
    return 1;
}
void ext193_quake_on(void *plot) { quake++; bad += plot != plot0; }
void ext193_quake_off(void *plot) { quake--; }
void ext193_tube_start(void *plot) { tube++; }
void ext193_tube_stop(void *plot) { tube--; }
long ext193_player_targetable(void *p) {
    for (long i = 0; i < 4; i++)
        if (p == &players[i])
            return !player_gone[i];
    bad++;
    return 0;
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

void ext193_place_player(void *p, Vec3f *pos) { places++; ((OlEnemy *)p)->pos = *pos; }
void ext193_vibrate(float radius, Vec3f *pos, short power, long freq) { vib++; }
long ext193_jitter(float k, long n) { return n < 1 ? 1 : n; }
float ext193_ease(float t) { return t < 0.0f ? 0.0f : t > 1.0f ? 1.0f : (1.0f - njCos((long)(t * 32768.0f))) * 0.5f; }
float ext193_rand(unsigned long *s) {
    unsigned long v = *s * 0x41C64E6D + 0x3039;
    *s = (v >> 16) & 0x7FFF;
    return (float)*s / 32767.0f;
}
void ext193_tint_red(float a, float t) { tints++; bad += a < 0.0f || a > 1.0f || t < 0.0f || t > 1.01f; }
void ext193_tint_off(void) { tints--; }
void ext193_uv_build(UvScroll193 *s, const UvDesc193 *d, long n) {
    s->count = n;
    s->u = s->v = 0;
    s->tables = (void **)take(n * 4);
    uv_live++;
}
void ext193_uv_scroll(UvScroll193 *s, long du, long dv) { s->u += du; s->v += dv; }
void ext193_uv_free(UvScroll193 *s) {
    if (s->tables) {
        give(s->tables);
        uv_live--;
    }
    s->tables = 0;
}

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
    ptcl_vt[2] = (void *)ptcl_dtor;
    ptcl_vt[3] = (void *)ptcl_run;
    csn_vt[2] = (void *)csn_dtor;
    root04.vt = root07.vt = rootcsn.vt = TObject_vtable;
    for (i = 0; i < 4; i++)
        players[i].o.vt = player_vt;
    for (i = 0; i < 14; i++) {
        bml_ents[i].object = (NjObject *)&model_mark[i];
        bml_ents[i].texlist = &texlist0;
    }
    for (i = 0; i < 62; i++) {
        mo[i].nb_frame = 30 + (i & 7) * 4;          // N46 (sabre) et N51 (laser) : au moins 23 images
        bml_list[i].motion = &mo[i];
    }
    bml0.entry = bml_ents;
    bml0.motion = bml_list;
    // mouvements : 0x2B (réels : sabre, tirs, laser, rayon, envol, durée ; entiers : seuils, cri), 0x2D, 0x2F
    for (long d = 0; d < 4; d++) {
        unsigned long *p = table + d * EXT193A_BP_WORDS + 58;
        static const float f[3][6] = { { 770.0f, 320.0f, 630.0f, 450.0f, 1000.0f, 50.0f }, { 880.0f, 300.0f, 20.0f, 0, 0, 0 },
                                       { 1.0f, 1.0f, 1.2f, 180.0f, 0.1f, 20.0f } };
        static const long v[6] = { 210, 420, 300, 450, 150, 150 };
        for (long k = 0; k < 3; k++)
            for (long j = 0; j < 6; j++)
                ((float *)p)[k * 12 + j] = f[k][j];
        for (long j = 0; j < 6; j++)
            p[6 + j] = v[j];
        for (long k = 1; k < 3; k++)
            for (long j = 6; j < 12; j++)
                p[k * 12 + j] = 0;
    }
}

static Olga1 *make(void) {
    static long rec[0x40 / 4];
    OlgaSpawn193 s;
    for (long i = 0; i < 0x40 / 4; i++)
        rec[i] = 0;
    ((short *)rec)[0] = 0x40;
    ((short *)rec)[3] = 0x1000;
    s.plot = plot0;
    s.rec = rec;
    s.entity_id = 0x1000;
    s.set_index = 0x40;
    s.second = 0;
    s.variant = 0;
    child_next = 1;
    players[0].pos.x = 20.0f;
    players[0].pos.y = 0.0f;
    players[0].pos.z = 150.0f;
    players[1].pos.x = -80.0f;
    players[1].pos.y = 0.0f;
    players[1].pos.z = -60.0f;
    cur = (Olga1 *)ext193a_create(&s);
    return cur;
}
static long clock, bound_bad, phase_bad, nodes_bad, mines_max, mine_kills;
static long phase_seen[0x30], phase_frames[0x30];
static OlMine *mines[64];
static long find_mines(void) {                      // mines vivantes de root04
    long n = 0;
    for (OlObj *c = CHILD(&root04); c; c = NEXT(c))
        if (c != &cur->e.o && n < 64)
            mines[n++] = (OlMine *)c;
    return n;
}
// une image : tâches, puis dessin
static void frame(void) {
    clock++;
    players[0].pos.x = 150.0f * njSin(clock * 37);
    players[0].pos.z = 150.0f * njCos(clock * 53);
    if (cur && cur->phase != 0x1E && cur->phase != 0x1F) {   // le second joueur reste sous la forme, sauf pris par la boule
        players[1].pos.x = cur->e.pos.x + 40.0f * njSin(clock * 91);
        players[1].pos.z = cur->e.pos.z + 40.0f * njCos(clock * 91);
        players[1].pos.y = 0.0f;
    }
    TObject_run_tasks(&root04);
    TObject_run_tasks(&root07);
    TObject_run_tasks(&rootcsn);
    if (cur) {
        long p = cur->phase;
        if (p >= 0 && p <= 0x28) {
            phase_seen[p] = 1;
            phase_frames[p]++;
        } else
            phase_bad++;
        bound_bad += !(absf(cur->e.pos.x) < 400.0f && absf(cur->e.pos.z) < 400.0f && cur->e.pos.y > -600.0f && cur->e.pos.y < 400.0f);
        bound_bad += cur->e.phase != (short)p || cur->ray < 0.0f || cur->ray > 1.0f || cur->flash < 0.0f || cur->flash > 1.0f;
    }
    long n = find_mines();
    if (n > mines_max)
        mines_max = n;
    TObject_render_nodes(&root04);
    if (cur && cur->body[1].x == 0.0f && cur->body[1].z == 0.0f)
        nodes_bad++;
    bad += mp != 0 || tints != 0 || blends != 0;
}
static void drain(void) {
    for (long i = 0; i < 10; i++) {
        TObject_run_tasks(&root07);
        TObject_run_tasks(&rootcsn);
    }
}
static void kill_form(void) {                       // le contrôleur détruit la forme (GC : drapeau 1)
    if (cur)
        cur->e.o.flags |= 1;
    cur = 0;
    for (long i = 0; i < 40; i++) {
        TObject_run_tasks(&root04);
        drain();
    }
}
static long clean(void) {
    return live == 0 && ents == 0 && sph_live == 0 && lists == 0 && ptcl_live == 0 && uv_live == 0 && csn_live == 0
        && bad_free == 0 && mp == 0 && CHILD(&root04) == 0 && CHILD(&root07) == 0 && CHILD(&rootcsn) == 0;
}
static void clear_counts(void) {
    long i;
    for (i = 0; i < SE_N; i++)
        se_n[i] = 0;
    for (i = 0; i < 0x30; i++)
        phase_seen[i] = phase_frames[i] = 0;
    for (i = 0; i < EXT193A_PTCL_N; i++)
        ptcl_n[i] = 0;
    strikes = strike_type1 = ptcl_dc = ptcl_fallback = ptcl_146 = csn_made = mines_max = mine_kills = polys = 0;
    draws = link_draws = ray_draws = cams = vib = places = 0;
    for (i = 0; i < 8; i++)
        sph_on[i] = 0;
}
// combat simulé : coups au corps toutes les 16 images, deux temps sur trois ; mort à l'image `kill` ; rend le nombre d'images
static long fight(long d, long kill) {
    long i;
    difficulty = d;
    ext193a_release_assets();
    ext193a_load_assets();
    max_hp0 = 30000;
    Olga1 *b = make();
    max_hp0 = 5000;
    if (b == 0)
        return 0;
    for (i = 0; i < kill + 400; i++) {
        if (i < kill && (i & 15) == 15 && _l_mods(_l_divs(i, 500 + d * 100), 3) != 2 && b->e.current_hp > 31)
            b->e.current_hp -= 30;                 // des coups, puis un temps de calme
        if (i == kill)
            b->e.current_hp = 0;
        long n = find_mines();
        for (long k = 0; k < n; k++)               // une mine sur trois est abattue quand elle monte
            if (mines[k]->state == 2 && (mines[k]->seed & 3) == 0 && mines[k]->e.current_hp > 0) {
                mines[k]->e.current_hp = 0;
                mine_kills++;
            }
        frame();
        if (ext193a_finished(b))
            break;
    }
    return i;
}


#define NET_N 9000
#define NET_KILL 8000
static struct { short phase, x, y, z, hp, mines, how, ids; } track[NET_N];
static long net_bad, net_worst, net_first, net_end, net_seen, net_mines, net_mines_top, net_heard;
// le même combat chez celui qui mène (role 1), puis chez l'autre : paquets en retard de lag images, arrivée à l'image from ;
// takeover : à cette image, celui qui menait est parti
static void net_run(long role, long lag, long from, long takeover) {
    long i, next = 0, s0;
    ext193a_release_assets();
    ext193a_load_assets();
    online = 1;
    lead = role;
    if (role)
        sent_n = 0;
    s0 = sent_n;
    clock = from;
    max_hp0 = 30000;
    Olga1 *b = make();
    max_hp0 = 5000;
    if (from) {
        child_next = 0x101;                         // ses identifiants viennent des paquets
        b->e.current_hp = track[from].hp;
        ext193a_joined(b);
    }
    net_bad = net_worst = net_seen = net_mines = net_mines_top = 0;
    net_first = net_end = net_heard = -1;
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
            ext193a_net(b, &c);
            next++;
        }
        if (role) {
            if (_l_mods(i, 150) == 149)
                ext193a_repeat(b);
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
            track[i].how = (short)(b->mode | b->weak << 1 | b->flipped << 2);
            track[i].ids = (short)child_next;
        }
        if (ext193a_finished(b)) {
            net_end = i;
            break;
        }
        if (role || t < 1 || t >= NET_KILL - 1 || takeover)     // la mort cache la dernière image
            continue;
        if (net_first < 0) {
            if (next == 0 || sent[next - 1].at < from)
                continue;
            if (net_heard < 0)
                net_heard = t - from;
            if ((sent[next - 1].c.b[9] & 0x80) || track[t].phase != b->phase)      // action redite : à son début, pas au même point
                continue;
            net_first = t - from;
        }
        if (track[t].phase != b->phase) {           // un changement tombe une image plus tôt ou plus tard ; 0x27 : il attend le paquet
            net_bad += track[t - 1].phase != b->phase && track[t + 1].phase != b->phase && b->phase != 0x27;
            continue;
        }
        net_seen++;
        short how = (short)(b->mode | b->weak << 1 | b->flipped << 2);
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

// combat jusqu'à la phase p (mêmes coups que fight)
static Olga1 *seek(long p) {
    max_hp0 = 30000;
    Olga1 *b = make();
    max_hp0 = 5000;
    for (long i = 0; b && i < 60000 && b->phase != p; i++) {
        if ((i & 15) == 15 && _l_mods(_l_divs(i, 800), 3) != 2 && b->e.current_hp > 31)
            b->e.current_hp -= 30;
        frame();
    }
    return b;
}

long selftest_main(unsigned long *buf) {
    selftest_buf = buf;
    Olga1 *b;
    long i, n, ok;
    init();

    // chargement : sans BML commun, pas de forme
    bml_none = 1;
    ext193a_load_assets();
    check(1, make() == 0 && live == 0);
    bml_none = 0;

    // création
#if defined SELFTEST_DC
    bp_n = 0;
#endif
    b = make();
    ok = b && b->phase == 0 && b->e.phase == 0 && near_eq(b->e.pos.y, 300.0f) && near_eq(b->e.pos.z, 280.0f)
         && b->e.angle_x == 0x8000 && b->flipped == 1 && b->e.sphere_count == 7 && b->e.current_hp == max_hp0
         && b->marked_hp == max_hp0 && b->duration == 90 && b->emit[1] != 0 && b->emit[0] == 0 && b->plot == plot0
         && ext193a_create((OlgaSpawn193 *)0) == 0;
    check(2, ok && sph_live == 1 && lists == 1 && uv_live == 2 && count_children(&b->child_root) == 2 && ol_boss == b);
#if defined SELFTEST_REAL
    ok = b->mv[MV_STRIKE] > 100 && b->mv[MV_HURT0] > 100 && b->mv[MV_SCREAM_B] > 100 && b->bp_mine > 100 && b->bp_kakusan > 100;
#else
    ok = b->mv[MV_STRIKE] == 770 && b->mv[MV_LASER] == 630 && b->mv[MV_RAY] == 450 && b->mv[MV_TKOF] == 1000 && b->mv[MV_MOVE1] == 50
         && b->mv[MV_HURT0] == 210 && b->mv[MV_HURT1] == 420 && b->mv[MV_HURT_TOP] == 300 && b->mv[MV_HURT_BOMB] == 450
         && b->mv[MV_SCREAM_A] == 150 && b->mv[MV_SCREAM_B] == 150 && b->mv[MV_MOVE1_WEAK] == 20 && b->bp_kakusan == 320
         && b->bp_mine == 880 && near_eq(b->bp_homing, 0.1f);
#endif
#if defined SELFTEST_DC
    ok = ok && bp_n >= 6 && bp_idx[0] == 0x2B;
#endif
    check(3, ok);

    // arrivée : 90 images, de (0, 300, 280) à (0, 100, 280), puis la phase 1 en haut
    clear_counts();
    chain = 1;
    frame();
    frame();
    ok = b->left == 90 && near_eq(b->e.pos.y, 300.0f);
    chain = 0;
    for (n = 0; n < 200 && b->phase == 0; n++)
        frame();
    check(4, ok && n == 91 && b->phase == 1 && b->mode == 0 && near_eq(b->e.pos.y, 100.0f) && near_eq(b->e.pos.z, 280.0f)
             && b->emit[0] != 0 && b->emit[1] == 0);

    // dessin : jambes et corps, nœuds relevés, pile de matrices rendue, couleur posée puis ôtée
    ok = draws >= 2 * n && nodes_bad == 0 && draw_bad == 0 && near_eq(b->body[1].x, b->e.pos.x + node_x(9) + 20.0f)
         && near_eq(b->legs[0].x, b->e.pos.x + node_x(15) + 25.0f) && near_eq(b->body[10].y, b->body[9].y + 1.0f);
    check(5, ok && cams > 0 && markers > 0 && locks > 0 && collides > 0 && sph_bad == 0 && bad == 0);

    // édition : ni tâche ni dessin
    edit = 1;
    long d0 = draws, l0 = b->left;
    frame();
    edit = 0;
    check(6, draws == d0 && b->left == l0);

    // mort en pleine phase : 0x28 tout de suite, la forme a fini ; le contrôleur la détruit
    b->e.current_hp = 0;
    frame();
    check(7, b->phase == 0x28 && ext193a_finished(b) && (b->e.entity_flags & 0x800));
    kill_form();
    check(8, clean());

    // quatre combats jusqu'à la mort
    static long frames_of[4], phases_of[4], mines_of[4], kills_of[4], csn_of[4], strikes_of[4], t1_of[4];
    static long seen_of[4][0x30];
    for (long d = 0; d < 4; d++) {
        clear_counts();
        frames_of[d] = fight(d, 20000 + d * 1500);
        for (i = 0, n = 0; i < 0x29; i++) {
            n += phase_seen[i];
            seen_of[d][i] = phase_seen[i];
        }
        phases_of[d] = n;
        mines_of[d] = mines_max;
        kills_of[d] = mine_kills;
        csn_of[d] = csn_made;
        strikes_of[d] = strikes;
        t1_of[d] = strike_type1;
        ok = cur && ext193a_finished(cur) && phase_frames[0x28] > 0;
        kill_form();
        check(9 + d, ok && clean() && phase_bad == 0 && bound_bad == 0 && bad == 0 && draw_bad == 0 && poly_bad == 0
                     && sph_bad == 0 && strike_bad == 0);
    }
    // Normal : jamais la boule de gravité, le bombardement ni les mines ; les autres difficultés les voient
    ok = frames_of[0] >= 20000 && !seen_of[0][0x1D] && !seen_of[0][0x1E] && !seen_of[0][0x25] && mines_of[0] == 0 && csn_of[0] == 0;
    check(13, ok);
    long tough = 0, mined = 0;
    for (long d = 1; d < 4; d++) {
        tough += seen_of[d][0x1D] && seen_of[d][0x1E] && seen_of[d][0x20] && csn_of[d] > 0;
        mined += seen_of[d][0x25] && mines_of[d] >= 18 && kills_of[d] > 0;
    }
    check(14, tough >= 2 && mined >= 2);
    // les phases d'attaque du haut et du bas, et les deux descentes, sont vues au fil des combats
    static const unsigned char want[] = { 1, 2, 3, 4, 5, 6, 8, 0xB, 0x10, 0x15, 0x16, 0x17, 0x18, 0x19, 0x1A, 0x1B, 0x1C,
                                          0x21, 0x22, 0x23, 0x24, 0x26, 0x28 };
    for (i = 0, ok = 1; i < (long)sizeof want; i++)
        ok = ok && (seen_of[0][want[i]] | seen_of[1][want[i]] | seen_of[2][want[i]] | seen_of[3][want[i]]);
    check(15, ok);
    // joueurs touchés (genre 0 ; genre 1 : envol et mines), sons dans la plage du lot
    ok = strikes_of[1] > 0 && strikes_of[2] > 0 && strikes_of[3] > 0 && t1_of[1] + t1_of[2] + t1_of[3] > 0;
    check(16, ok && bad == 0);

    // tirs, ondes, boule, traînées, particules GC ou repli
    clear_counts();
    fight(2, 6000);
    kill_form();
    ok = ptcl_146 > 0;
#if defined SELFTEST_DC || defined SELFTEST_REAL
    ok = ok && (ptcl_fallback > 0 || ptcl_n[4] > 0);
#else
    ok = ok && ptcl_n[4] > 0 && ptcl_n[2] > 0 && ptcl_n[7] > 0 && ptcl_n[0] > 0 && ptcl_n[1] > 0 && ptcl_fallback == 0;
#endif
    check(17, ok && polys > 0 && clean());
    check(18, se_n[SE_KAKUSAN] > 0 && se_n[SE_SCREAM] > 0 && se_n[SE_HIT] == 0 && se_n[SE_GLIDE] > 0 && se_n[SE_TURN] > 0);

    // boîte de la carte : posée au sol en 0x1E, retirée à la remontée
    ok = csn_made == 0 || (csn_rec.params[0] == 2 && csn_rec.scale[0] == 30.0f && csn_rec.scale[1] == 25.0f && csn_live == 0);
    check(19, ok);

    // détruite pendant les mines : les mines s'en vont sans compter, rien ne fuit
    difficulty = 3;
    ext193a_load_assets();
    b = seek(0x25);
    for (n = 0; n < 60; n++)
        frame();
    long alive_mines = find_mines();
    kill_form();
    check(20, b == ol_boss || ol_boss == 0);
    check(21, alive_mines >= 18 && clean());

    // mines touchées : on_hit, puis tuées ; elles comptent pour la forme
    b = seek(0x25);
    n = find_mines();
    for (long k = 0; k < n; k++)
        mines[k]->e.current_hp = 0;
    frame();
    frame();
    long dead = b->mines_dead, all = b->mines;
    for (i = 0; i < 20 && b->phase == 0x25; i++)
        frame();
    check(22, all >= 18 && dead == all && b->phase != 0x25);
    kill_form();
    check(23, clean());

    // tas : la forme, ses traînées et ses listes ; plus de mémoire après
    check(24, live_max < 160 && bytes == 0 && bytes_max < 0xC000);
    // en ligne : 25 celui qui mène, 26 l'autre, 27 avec retard, 28 arrivé en plein combat, 29 il prend la suite
    difficulty = 2;
    net_run(1, 0, 0, 0);
    check(25, sent_n > 15 && sent_bad == 0 && net_end >= NET_KILL && net_mines_top >= 18);
#define FOLLOWS (net_bad == 0 && net_worst < 30 && net_mines < 200 && net_seen > 1500 && sent_bad == 0 && net_end >= NET_KILL)
    net_run(0, 0, 0, 0);
    check(26, FOLLOWS && net_mines_top >= 18);
    net_run(0, 9, 0, 0);
    check(27, FOLLOWS);
    net_run(0, 5, 3000, 0);
    check(28, FOLLOWS && net_heard >= 0 && net_heard < 700 && net_first < 1000);
    net_run(0, 5, 0, 3000);
    check(29, sent_bad == 0 && net_end >= NET_KILL);
    check(30, clean());
    // Normal : celui qui menait part pendant 0x1C, que rien d'autre ne finit ; l'autre reprend le combat
    difficulty = 0;
    ext193a_release_assets();
    ext193a_load_assets();
    b = seek(0x1C);
    ok = b && b->phase == 0x1C;
    online = 1;
    lead = 0;
    for (n = 0; ok && n < 2000 && b->left >= 0; n++)
        frame();
    ok = ok && b->phase == 0x1C && b->left < 0;
    lead = 1;
    for (n = 0; ok && n < 10; n++)
        frame();
    check(31, ok && b->phase != 0x1C);
    online = 0;
    kill_form();
    return nres;
}

}
