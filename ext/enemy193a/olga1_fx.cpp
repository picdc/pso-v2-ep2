// Phase 193, lot 193a (docs/dc/313a-olga-forme1.md) : objets de la première forme d'Olga Flow : particules, tirs
// éparpillés (TBoss6Kakusan), ondes du sabre (TBoss6SwordShot), boule de gravité (TBoss6GravBall), mines (TBoss6Mine).
// Réécrits d'après le comportement GC (802B9xxx..802C1xxx) ; aucun code GC recopié.
// @flags -O4
// Entrées de particleentrya31.dat (0x210..0x21E), dans l'ordre ; lues par tools/dc/enemy193a.py.
// @part193a 210 211 212 213 214 215 216 217 218 219 21A 21B 21C 21D 21E
#include "include/olga1.h"

extern "C" {

struct THeap;
struct AttackDesc193a { long type; float power; float radius; float push; unsigned long flags; };
extern THeap *obj_heap;                                   // 8C4EA2E0
// @sym 8C4EA2E0 obj_heap
extern void *tl_04;                                       // 8C45C994
// @sym 8C45C994 tl_04
extern unsigned long *particle_entries;                   // 8C47FC00 (0x98 octets par entrée)
// @sym 8C47FC00 particle_entries
extern void *TObject_vtable[];                            // 8C26CAA4 (2 + 5 mots)
// @sym 8C26CAA4 TObject_vtable
extern void *TObjEneDD_ST_vtable[];                       // 8C26DB1C (2 + 110 mots)
// @sym 8C26DB1C TObjEneDD_ST_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);                    // 8C122AC8
// @sym 8C122AC8 THeap_heap_alloc
void THeap_heap_free(THeap *h, void *p);                              // 8C122B3C
// @sym 8C122B3C THeap_heap_free
void *syMalloc_wrap(unsigned long n);                                 // 8C011ECC
// @sym 8C011ECC syMalloc_wrap
void *TObject_ctor(void *o, void *parent);                            // 8C0330E4
// @sym 8C0330E4 TObject_ctor
void *TObject_dtor(void *o, short del);                               // 8C03311C
// @sym 8C03311C TObject_dtor
void *TObjEneDD_ST_ctor(void *o, void *parent);                       // 8C05C01C
// @sym 8C05C01C TObjEneDD_ST_ctor
void *TObjEneDD_ST_dtor(void *o, short del);                          // 8C05C0E0
// @sym 8C05C0E0 TObjEneDD_ST_dtor
void *IntList_ctor(void *l, long n);                                  // 8C0F3734
// @sym 8C0F3734 IntList_ctor
void *IntList_dtor(void *l, short del);                               // 8C0F374C
// @sym 8C0F374C IntList_dtor
void TObjEnemy_call_init_from_enemy_entry(void *e, void *rec);        // 8C05A388
// @sym 8C05A388 TObjEnemy_call_init_from_enemy_entry
void enemy_reset_map_state_entry(void *e);                            // 8C05A2F0
// @sym 8C05A2F0 enemy_reset_map_state_entry
void TObjEnemy_init_position(void *e);                                // 8C059FD0
// @sym 8C059FD0 TObjEnemy_init_position
void TObjEnemy_setup_collision_spheres(void *e, OlSphere *s, long n); // 8C05B2BC
// @sym 8C05B2BC TObjEnemy_setup_collision_spheres
void TObjEnemy_init_battle_params(void *e, void *s, void *a, void *r);// 8C05BCAC
// @sym 8C05BCAC TObjEnemy_init_battle_params
void entity_set_attribute_dark(void *e);                                // 8C05B9FC
// @sym 8C05B9FC entity_set_attribute_dark
void entity_free_collision_spheres(void *e);                          // 8C052480
// @sym 8C052480 entity_free_collision_spheres
void entity_spheres_place_from_offsets(void *e, Vec3f *p);            // 8C05B33C
// @sym 8C05B33C entity_spheres_place_from_offsets
void entity_collide_with_players_and_enemies(void *e);                // 8C0524DC
// @sym 8C0524DC entity_collide_with_players_and_enemies
void LockOn_offer_object_as_target_wrap(void *e);                     // 8C05A464
// @sym 8C05A464 LockOn_offer_object_as_target_wrap
long radar_add_marker_scaled(Vec3f *p, long color, short kind, short flags, float scale);// 8C103200
// @sym 8C103200 radar_add_marker_scaled
void attack_probe_strike_at_point_listed(void *e, Vec3f *p, AttackDesc193a *d, void *list);// 8C05B694
// @sym 8C05B694 attack_probe_strike_at_point_listed
OlEnemy *get_player_by_id(long id);                                   // 8C021EF8
// @sym 8C021EF8 get_player_by_id
long is_edit_mode(void);                                              // 8C03D67C
// @sym 8C03D67C is_edit_mode
long snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);         // 8C05FF54
// @sym 8C05FF54 snd_play_se_at_pos
long snd_play_se_for_owner(long id, void *owner, Vec3f *pos, long a, long b);// 8C0600D8
// @sym 8C0600D8 snd_play_se_for_owner
void *TParticleCtrl_ctor4(void *c, Vec3f *p, const long *ang, const void *entry, long mode, long delay, long limit, long own, unsigned short flags);// 8C0A74D4
// @sym 8C0A74D4 TParticleCtrl_ctor4
void TParticleCtrl_set_position(void *c, Vec3f *p);                   // 8C0A796C
// @sym 8C0A796C TParticleCtrl_set_position
void TParticleCtrl_set_rotation(void *c, const long *ang);            // 8C0A79B0
// @sym 8C0A79B0 TParticleCtrl_set_rotation
void vec3_to_angles_bams(Vec3f *v, long *ax, long *az);               // 8C0C53F8
// @sym 8C0C53F8 vec3_to_angles_bams
long angle_approach(long a, long target, long step);                  // 8C0C52F4
// @sym 8C0C52F4 angle_approach
long rand(void);                                                      // 8C12BD28
// @sym 8C12BD28 rand
float atan2f(float y, float x);                                       // 8C130718
// @sym 8C130718 atan2f
float njSin(long a);                                                  // 8C38BA4C
// @sym 8C38BA4C njSin
float njCos(long a);                                                  // 8C399094
// @sym 8C399094 njCos
float njSqrt(float x);                                                // 8C38C600
// @sym 8C38C600 njSqrt
void enemy_draw_select_render_state(void);                            // 8C108AC4
// @sym 8C108AC4 enemy_draw_select_render_state
void entity_draw_simple_motion(void *e);                              // 8C01CC90
// @sym 8C01CC90 entity_draw_simple_motion
void njSetTexture(void *texlist);                                     // 8C38F718
// @sym 8C38F718 njSetTexture
void njPushMatrixEx(void);                                            // 8C397DA8
// @sym 8C397DA8 njPushMatrixEx
void njPopMatrixEx(void);                                             // 8C397C50
// @sym 8C397C50 njPopMatrixEx
void njTranslateEx(Vec3f *v);                                         // 8C38F980
// @sym 8C38F980 njTranslateEx
void njRotateX(void *m, long a);                                      // 8C38AC68
// @sym 8C38AC68 njRotateX
void njRotateY(void *m, long a);                                      // 8C38AED0
// @sym 8C38AED0 njRotateY

static const char kakusan_name[] = "TBoss6Kakusan";
static const char shot_name[] = "TBoss6SwordShot";
static const char grav_name[] = "TBoss6GravBall";
static const char mine_name[] = "TBoss6Mine";
static void *kakusan_vt[2 + 5], *shot_vt[2 + 5], *grav_vt[2 + 5], *mine_vt[2 + 112];
static Bp193a mine_bp;
#define P_FALLBACK 0x121
#define TO_ANGLE 10430.38f
enum { M_MINE = 2, N_MINE = 0 };

static void nothing(void *o) {}
static void se(long k, Vec3f *p) { snd_play_se_at_pos(EXT193A_SE + k, p, 0, 0); }
static void hold(void *o, long k, Vec3f *p) { snd_play_se_for_owner(EXT193A_SE + k, o, p, 0, 0); }
static float flat(float x, float z) { return njSqrt(x * x + z * z); }
static OlEnemy *player(long i) {
    OlEnemy *p = get_player_by_id(i);
    return p && ext193_player_targetable(p) ? p : 0;
}

// ---- aides communes au lot -----------------------------------------------------------------------
void *ol_new(unsigned long size, void *parent, void **vt, const char *name) {
    OlObj *o = (OlObj *)THeap_heap_alloc(obj_heap, size);
    if (o) {
        TObject_ctor(o, parent);
        o->vt = vt;
        o->name = name;
        o->size = (unsigned short)size;
        for (char *c = (char *)(o + 1); c < (char *)o + size; c++)
            *c = 0;
    }
    return o;
}
void ol_free(void *o, short del) {
    TObject_dtor(o, 0);
    if (del > 0)
        THeap_heap_free(obj_heap, o);
}
float ol_rand(void) { return (float)(rand() & 0x7FFF) / 32768.0f; }
void *ol_list_new(void) {
    void *l = syMalloc_wrap(0x10);
    return l ? IntList_ctor(l, 4) : 0;
}
void ol_list_delete(void **list) {
    if (*list)
        IntList_dtor(*list, 1);
    *list = 0;
}
// entrée GC embarquée ; sans disque GC, une entrée du DC. Genres sous 0x200 : table DC.
void *ol_particle(Vec3f *p, const long *ang, long id, long mode) {
    static const long none[3] = { 0, 0, 0 };
    const unsigned long *t = particle_entries;
    if (id < 0)
        return 0;
    if (id < 0x200)
        t += id * EXT193A_PTCL_WORDS;
    else if (ext193a_ptcl_table && id >= 0x210 && id < 0x210 + EXT193A_PTCL_N)
        t = ext193a_ptcl_table + (id - 0x210) * EXT193A_PTCL_WORDS;
    else
        t += P_FALLBACK * EXT193A_PTCL_WORDS;
    void *c = THeap_heap_alloc(obj_heap, 0x68);
    if (c)
        TParticleCtrl_ctor4(c, p, ang ? ang : none, t, mode, 0, 0, 0, 0x40);
    return c;
}
void ol_once(Vec3f *p, long id) { ol_particle(p, 0, id, 1); }
void ol_drop(void *pp) {
    OlObj **o = (OlObj **)pp;
    if (*o) {
        (*o)->flags |= 1;
        *o = 0;
    }
}
// GC : PV du joueur ôtés par la fonction de coup du joueur (genre 0 ou 1). DC : sonde de coup posée sur le joueur,
// comme les coups du Gol Dragon ; la puissance est la quantité GC.
void ol_hurt(void *attacker, void *pl, long type, long amount, void *list) {
    AttackDesc193a d = { 0, 0.0f, 5.0f, 5.0f, 1 };
    if (attacker == 0 || pl == 0)
        return;
    d.type = type;
    d.power = (float)amount;
    attack_probe_strike_at_point_listed(attacker, &((OlEnemy *)pl)->pos, &d, list);
}

// ---- tirs éparpillés (GC 802B9A38..) -----------------------------------------------------------------
static float norm(Vec3f *v) {
    float d = njSqrt(v->x * v->x + v->y * v->y + v->z * v->z);
    if (d > 1e-5f) {
        v->x /= d;
        v->y /= d;
        v->z /= d;
    }
    return d;
}
void ol_kakusan_create(Olga1 *b, Vec3f *at, Vec3f *vel, unsigned short pl) {
    OlKakusan *k = (OlKakusan *)ol_new(sizeof(OlKakusan), &b->child_root, kakusan_vt, kakusan_name);
    if (k == 0)
        return;
    k->player = pl;
    k->at = k->prev = *at;
    k->vel = *vel;
    k->damage = b->bp_kakusan;
    k->homing = b->bp_homing;
    k->ptcl = ol_particle(at, 0, 0x214, 0);
}
static void *kakusan_dtor(OlKakusan *k, short del) {
    if (k) {
        ol_drop(&k->ptcl);
        ol_free(k, del);
    }
    return k;
}
static void kakusan_run(OlKakusan *k) {
    Vec3f d;
    long ang[3] = { 0, 0, 0 };
    k->prev = k->at;
    OlEnemy *pl = k->player == 0xFFFF ? 0 : player(k->player);
    if (pl && k->count >= 7 && k->count <= 37) {
        Vec3f v = k->vel;
        float speed = norm(&v);
        d.x = pl->pos.x - k->at.x;
        d.y = pl->pos.y + 10.0f - k->at.y;
        d.z = pl->pos.z - k->at.z;
        norm(&d);
        d.x = d.x * k->homing + v.x;
        d.y = d.y * k->homing + v.y;
        d.z = d.z * k->homing + v.z;
        norm(&d);
        k->vel.x = d.x * speed;
        k->vel.y = d.y * speed;
        k->vel.z = d.z * speed;
    }
    k->at.x += k->vel.x;
    k->at.y += k->vel.y;
    k->at.z += k->vel.z;
    if (k->ptcl) {
        d.x = k->at.x - k->prev.x;
        d.y = k->at.y - k->prev.y;
        d.z = k->at.z - k->prev.z;
        vec3_to_angles_bams(&d, &ang[0], &ang[2]);
        TParticleCtrl_set_position(k->ptcl, &k->at);
        TParticleCtrl_set_rotation(k->ptcl, ang);
    }
    if (k->at.y > 200.0f || k->at.y < -200.0f || flat(k->at.x, k->at.z) > 400.0f || ol_boss == 0) {
        k->o.flags |= 1;
        return;
    }
    // du point courant vers le précédent, par pas de 7.5
    d.x = k->prev.x - k->at.x;
    d.y = k->prev.y - k->at.y;
    d.z = k->prev.z - k->at.z;
    float len = norm(&d);
    for (long i = 0; i < 4; i++) {
        OlEnemy *p = player(i);
        if (p == 0)
            continue;
        for (float t = 0.0f; t <= len; t += 7.5f) {
            float x = k->at.x + d.x * t, y = k->at.y + d.y * t, z = k->at.z + d.z * t;
            if (p->pos.y - 7.5f <= y && y <= p->pos.y + 22.5f && flat(p->pos.x - x, p->pos.z - z) <= 5.0f) {
                ol_hurt(ol_boss, p, 0, ext193_jitter(0.1f, k->damage), 0);
                break;
            }
        }
    }
    k->count++;
}

// ---- ondes du sabre (GC 802BA0xx) ---------------------------------------------------------------------
void ol_shot_create(Olga1 *b, Vec3f *at, float radius, long show) {
    OlShot *s = (OlShot *)ol_new(sizeof(OlShot), &b->child_root, shot_vt, shot_name);
    if (s == 0)
        return;
    s->at = *at;
    s->radius = radius;
    s->damage = b->mv[MV_STRIKE];
    if (show) {                                     // GC : particules à l'échelle radius / 15 ; DC : taille fixe
        ol_once(at, 0x212);
        ol_once(at, 0x213);
    }
}
static void *shot_dtor(OlShot *s, short del) {
    if (s)
        ol_free(s, del);
    return s;
}
static void shot_run(OlShot *s) {
    if (++s->count > 8 || ol_boss == 0) {
        s->o.flags |= 1;
        return;
    }
    for (long i = 0; i < 4; i++) {
        OlEnemy *p = player(i);
        if (p && flat(p->pos.x - s->at.x, p->pos.z - s->at.z) <= s->radius)
            ol_hurt(ol_boss, p, 0, ext193_jitter(0.1f, s->damage), 0);
    }
}

// ---- boule de gravité (GC 802BB0xx..802BC1xx) ----------------------------------------------------------
static const short grav_kind[9] = { 0x217, 0x218, 0x219, 0x21A, 0x21B, 0x216, 0x216, 0x216, 0x216 };
enum { G_FALL, G_HOLD, G_END };
static void grav_start(OlGrav *g, long i, Vec3f *p) {
    if (g->ptcl[i] == 0)
        g->ptcl[i] = ol_particle(p, 0, grav_kind[i], 0);
}
static void grav_stop(OlGrav *g, long i) { ol_drop(&g->ptcl[i]); }
void ol_grav_create(Olga1 *b, Vec3f *at) {
    OlGrav *g = (OlGrav *)ol_new(sizeof(OlGrav), &b->child_root, grav_vt, grav_name);
    if (g == 0)
        return;
    g->at = *at;
    grav_start(g, 0, at);
    grav_start(g, 1, at);
}
static void *grav_dtor(OlGrav *g, short del) {
    if (g) {
        for (long i = 0; i < 9; i++)
            grav_stop(g, i);
        ol_free(g, del);
    }
    return g;
}
static void grav_point(OlGrav *g, long id, Vec3f *out, float y) {
    long a = id << 14;
    out->x = g->at.x + 2.5f * njSin(a);
    out->y = y;
    out->z = g->at.z + 2.5f * njCos(a);
}
static void grav_attract(OlGrav *g) {                                           // GC 802BB5xx
    for (long i = 0; i < 4; i++) {
        OlEnemy *p = player(i);
        Vec3f q;
        if (p == 0) {
            grav_stop(g, 5 + i);
            continue;
        }
        grav_point(g, i, &q, p->pos.y);
        float dx = q.x - p->pos.x, dz = q.z - p->pos.z, d = flat(dx, dz);
        if (d > 10.0f) {
            if (g->count & 1) {
                grav_stop(g, 5 + i);
                continue;
            }
            float k = g->pull * (1.0f - d / 225.0f) * 3.0f;
            if (k < 1.0f)
                k = 1.0f;
            q.x = p->pos.x + dx / d * k;
            q.z = p->pos.z + dz / d * k;
            ext193_place_player(p, &q);
        } else {
            ext193_place_player(p, &q);
            grav_start(g, 5 + i, &q);
        }
    }
}
static void grav_hold(OlGrav *g) {                                              // GC 802BB9xx
    for (long i = 0; i < 4; i++) {
        OlEnemy *p = player(i);
        Vec3f q;
        if (p == 0) {
            grav_stop(g, 5 + i);
            continue;
        }
        float dx = p->pos.x - g->at.x, dz = p->pos.z - g->at.z, d = flat(dx, dz);
        if (d <= 10.0f) {
            grav_point(g, i, &q, p->pos.y);
            ext193_place_player(p, &q);
        } else if (d <= 32.5f) {
            q.x = g->at.x + dx / d * 33.5f;
            q.y = p->pos.y;
            q.z = g->at.z + dz / d * 33.5f;
            ext193_place_player(p, &q);
        } else
            grav_stop(g, 5 + i);
    }
}
static void grav_run(OlGrav *g) {
    long ph = ol_boss_phase(), i;
    switch (g->state) {
    case G_FALL:
        if (g->at.y > 10.0f) {
            g->at.y -= 2.0f;
            if (g->at.y < 10.0f)
                g->at.y = 10.0f;
        } else {
            float d = flat(g->at.x, g->at.z), k = 0.6666667f;
            if (d > 1e-5f) {
                if (k > d)
                    k = d;
                g->at.x -= g->at.x / d * k;
                g->at.z -= g->at.z / d * k;
            }
            grav_start(g, 2, &g->at);
            g->pull += 0.033333335f;
            if (g->pull > 1.0f)
                g->pull = 1.0f;
            grav_attract(g);
            hold(g, SE_GRAV_PULL, &g->at);
        }
        if (ph == 0x1E || ph == 0x1F) {
            grav_stop(g, 0);
            grav_stop(g, 1);
            grav_stop(g, 2);
            grav_start(g, 4, &g->at);
            g->count = g->round = 0;
            g->state = G_HOLD;
            se(SE_GRAV_GRAB, &g->at);
        } else if (ph != 0x1D && ph != 0x27)
            g->o.flags |= 1;
        break;
    case G_HOLD:
        grav_hold(g);
        hold(g, SE_GRAV_LOOP, &g->at);
        if (g->round < 0x4C) {
            if ((g->round & 0xF) == 0)
                grav_start(g, 3, &g->at);
            else if ((g->round & 0xF) == 10)
                grav_stop(g, 3);
        } else if (g->round < 0x96) {
            if ((g->round & 0xF) == 0)
                grav_start(g, 3, &g->at);
            else if ((g->round & 0xF) == 0xE)
                grav_stop(g, 3);
        } else if (g->round == 0x96)
            grav_start(g, 3, &g->at);
        g->round++;
        if (ph == 0x20) {
            for (i = 3; i < 9; i++)
                grav_stop(g, i);
            g->state = G_END;
            g->count_b = 0;
            se(SE_GRAV_END, &g->at);
        } else if (ph == 0x1F) {
            if (!g->burst) {
                ol_once(&g->at, 0x21C);
                ol_once(&g->at, 0x21D);
                g->burst = 1;
            }
            for (i = 5; i < 9; i++)
                grav_stop(g, i);
        } else if (ph != 0x1D && ph != 0x1E && ph != 0x27)
            g->o.flags |= 1;
        break;
    default:
        if (++g->count_b > 30)
            g->o.flags |= 1;
        break;
    }
    g->count++;
    for (i = 0; i < 9; i++)
        if (g->ptcl[i]) {
            OlEnemy *p = i >= 5 ? get_player_by_id(i - 5) : 0;
            TParticleCtrl_set_position(g->ptcl[i], p ? &p->pos : &g->at);
        }
}

// ---- mines (GC 802BCxxx..802C0xxx) ---------------------------------------------------------------------
enum { MI_ARC, MI_WAIT, MI_RISE, MI_SPREAD, MI_HOLD, MI_DIVE, MI_BOOM, MI_KILLED };
static OlSphere mine_sphere = { { 0.0f, 0.0f, 0.0f }, 15.0f, 0.0f, 0, 0x10003, { 0.0f, 0.0f, 0.0f }, 0.0f };

long ol_mine_create(Olga1 *b, Vec3f *at, Vec3f *to, long angle, unsigned long seed) {
    unsigned short id;
    short index;
    long rec[0x40 / 4];
    short *s = (short *)rec;
    if (!ext193_child_ids(b->plot, &id, &index))
        return 0;
    OlMine *m = (OlMine *)THeap_heap_alloc(obj_heap, sizeof(OlMine));
    if (m == 0)
        return 0;
    TObjEneDD_ST_ctor(m, tl_04);
    for (char *c = (char *)&m->counted; c < (char *)(m + 1); c++)
        *c = 0;
    m->e.o.vt = mine_vt;
    m->e.o.name = mine_name;
    m->e.o.size = sizeof(OlMine);
    for (long i = 0; i < 0x40 / 4; i++)
        rec[i] = b->rec[i];
    s[0] = (short)(s[0] + (index - b->e.set_index));    // même décalage que l'identifiant de la forme
    s[3] = (short)(s[3] + (short)(id - b->e.entity_id));
    TObjEnemy_call_init_from_enemy_entry(m, rec);
    enemy_reset_map_state_entry(m);
    TObjEnemy_init_position(m);
    BinModel *bm = ext193_bml();
    m->e.model = bm->entry[M_MINE].object;
    m->e.texlist = bm->entry[M_MINE].texlist;
    m->e.motion = bm->motion[N_MINE].motion;
    m->e.pos = m->base = *at;
    m->e.prev_pos = m->e.center = m->e.effect_pos = *at;
    m->to = *to;
    m->angle = angle;
    m->seed = seed;
    m->counted = 1;
    m->damage = b->bp_mine;
    float r = ext193_rand(&m->seed);
    m->wait_a = (long)(r * 136.0f + 7.0f);
    m->spread = 150 - m->wait_a;
    r = ext193_rand(&m->seed);
    m->wait_b = (long)(r * 57.0f + 3.0f);
    r = ext193_rand(&m->seed);
    m->reach = r * 80.0f + 120.0f;
    TObjEnemy_setup_collision_spheres(m, &mine_sphere, 1);
    TObjEnemy_init_battle_params(m, mine_bp.stats[BP_MINE], mine_bp.attack[BP_MINE], mine_bp.resist[BP_MINE]);
    entity_set_attribute_dark(m);                      // GC TBoss6Mine_ctor : 800195A0(8) (phase 498)
    m->ptcl = ol_particle(&m->e.pos, 0, 0x146, 0);
    return 1;
}
static void *mine_dtor(OlMine *m, short del) {
    if (m) {
        m->e.o.vt = mine_vt;
        ol_drop(&m->ptcl);
        if (m->counted)
            ol_mine_dead();
        entity_free_collision_spheres(m);
        TObjEneDD_ST_dtor(m, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, m);
    }
    return m;
}
static void mine_state(OlMine *m, long s) {
    m->state = s;
    m->count = 0;
}
static void mine_turn(OlMine *m) {                                              // GC 802BDxxx : vers le point visé
    float dx = m->to.x - m->e.pos.x, dy = m->to.y - m->e.pos.y, dz = m->to.z - m->e.pos.z;
    long want_y = (long)(atan2f(dx, dz) * TO_ANGLE) & 0xFFFF;
    long want_x = (long)(atan2f(-dy, flat(dx, dz)) * TO_ANGLE);
    if (want_x > 0x2000)
        want_x = 0x2000;
    else if (want_x < -0x2000)
        want_x = -0x2000;
    m->rot_y = angle_approach(m->rot_y, want_y, 0x1111);
    m->rot_x = angle_approach(m->rot_x, want_x & 0xFFFF, 0x444);
    m->spin = m->spin + 0x888 & 0xFFFF;
}
static void mine_boom(OlMine *m) {
    for (long i = 0; i < 4; i++) {
        OlEnemy *p = player(i);
        if (p && flat(p->pos.x - m->e.pos.x, p->pos.z - m->e.pos.z) <= 22.5f)
            ol_hurt(m, p, 1, ext193_jitter(0.1f, m->damage), 0);
    }
    se(SE_MINE_BOOM, &m->e.pos);
    ol_once(&m->e.pos, 0xFB);
    ol_once(&m->e.pos, 0xFC);
    ext193_vibrate(100.0f, &m->e.pos, 0xC0, 0xF);
    m->e.o.flags |= 1;
}
static void mine_run(OlMine *m) {
    float d;
    if (is_edit_mode())
        return;
    ((Fn193a)VT193A(m, 50))(m);                     // dégâts reçus, comme le parent
    ((Fn193a)VT193A(m, 51))(m);
    if (m->e.current_hp <= 0 && m->state < MI_BOOM)
        mine_state(m, MI_KILLED);
    if (ol_boss == 0 || !ext193_form1_alive()) {
        m->counted = 0;
        m->e.o.flags |= 1;
        return;
    }
    switch (m->state) {
    case MI_ARC: {
        float k = m->reach / 30.0f;
        m->e.pos.x = m->base.x += k * njSin(m->angle);
        m->base.z += k * njCos(m->angle);
        m->e.pos.z = m->base.z;
        if (m->count >= 15)
            m->base.y += (-50.0f - m->base.y) * 0.25f;
        m->e.pos.y = m->base.y - 100.0f * njSin(m->count * 0x8000 / 30);
        if (++m->count >= 30)
            mine_state(m, MI_WAIT);
        break;
    }
    case MI_WAIT:
        if (++m->count >= m->wait_a)
            mine_state(m, MI_RISE);
        break;
    case MI_RISE:
        m->anim += 0.33333334f;
        if (m->anim >= 10.0f)
            m->anim -= 10.0f;
        m->e.pos.y += 0.69444f;
        hold(m, SE_MINE_RISE, &m->e.pos);
        if (m->e.pos.y >= 75.0f) {
            m->e.pos.y = 75.0f;
            m->base = m->e.pos;
            mine_state(m, MI_SPREAD);
        }
        break;
    case MI_SPREAD: {
        m->anim += 0.8333333f;
        if (m->anim > 9.0f)
            m->anim = 9.0f;
        d = flat(m->e.pos.x, m->e.pos.z);
        long a = (long)(atan2f(m->e.pos.x, m->e.pos.z) * TO_ANGLE);
        long left = m->spread - m->count;
        if (left > 0)
            d += (120.0f - d) / (float)left;
        else
            d = 120.0f;
        m->e.pos.x = d * njSin(a);
        m->e.pos.z = d * njCos(a);
        if (++m->count >= m->spread)
            mine_state(m, MI_HOLD);
        break;
    }
    case MI_HOLD:
        if (++m->count >= m->wait_b) {
            se(SE_MINE_DIVE, &m->e.pos);
            mine_state(m, MI_DIVE);
        }
        break;
    case MI_DIVE: {
        Vec3f v = { m->to.x - m->e.pos.x, m->to.y - m->e.pos.y, m->to.z - m->e.pos.z };
        mine_turn(m);
        d = norm(&v);
        if (d <= 8.333333f || m->e.pos.y <= 0.0f) {
            if (d <= 8.333333f)
                m->e.pos = m->to;
            mine_state(m, MI_BOOM);
        } else {
            m->e.pos.x += v.x * 8.333333f;
            m->e.pos.y += v.y * 8.333333f;
            m->e.pos.z += v.z * 8.333333f;
        }
        break;
    }
    case MI_BOOM:
        mine_turn(m);
        mine_boom(m);
        return;
    default:
        ol_once(&m->e.pos, 0xFC);
        m->e.o.flags |= 1;
        return;
    }
    if (flat(m->e.pos.x, m->e.pos.z) > 500.0f) {
        m->e.o.flags |= 1;
        return;
    }
    m->e.center = m->e.effect_pos = m->e.pos;
    entity_spheres_place_from_offsets(m, &m->e.pos);
    if (m->e.spheres) {
        m->e.spheres->flags &= ~1UL;
        if (m->state == MI_RISE)
            m->e.spheres->flags |= 1;
    }
    if (m->state == MI_RISE) {
        entity_collide_with_players_and_enemies(m);
        LockOn_offer_object_as_target_wrap(m);
    }
    radar_add_marker_scaled(&m->e.pos, m->state == MI_RISE ? 0xFFFFA24C : 0xFF7F5126, 1, 1, 1.0f);
    m->flash -= 0.06666667f;
    if (m->flash < 0.0f)
        m->flash = 0.0f;
    if (m->ptcl)
        TParticleCtrl_set_position(m->ptcl, &m->e.pos);
}
static void mine_render(OlMine *m) {
    BinModel *bm = ext193_bml();
    if (is_edit_mode() || bm == 0 || m->e.model == 0)
        return;
    enemy_draw_select_render_state();
    njPushMatrixEx();
    njTranslateEx(&m->e.pos);
    njRotateY(0, m->rot_y);
    njRotateX(0, m->rot_x);
    njRotateY(0, m->spin);
    njSetTexture(m->e.texlist);
    m->e.motion_ctrl &= ~4UL;
    m->e.motion_frame = m->anim;
    entity_draw_simple_motion(m);
    njPopMatrixEx();
}
static void mine_on_hit(OlMine *m) {
    m->e.entity_flags &= ~0x200UL;
    m->flash = 1.0f;
}
static void mine_on_death(OlMine *m) { mine_state(m, MI_KILLED); }
static const char *mine_get_name(OlMine *m) { return "Mine"; }

// ---- chargement ----------------------------------------------------------------------------------
static void table(void **vt, void *dtor, void *run, void *render) {
    for (long i = 0; i < 2 + 5; i++)
        vt[i] = TObject_vtable[i];
    vt[2] = dtor;
    vt[3] = run;
    vt[4] = render ? render : (void *)nothing;
}
void ol_fx_load(void) {
    long i;
    table(kakusan_vt, (void *)kakusan_dtor, (void *)kakusan_run, 0);
    table(shot_vt, (void *)shot_dtor, (void *)shot_run, 0);
    table(grav_vt, (void *)grav_dtor, (void *)grav_run, 0);
    for (i = 0; i < 2 + 110; i++)
        mine_vt[i] = TObjEneDD_ST_vtable[i];
    mine_vt[2 + 0] = (void *)mine_dtor;
    mine_vt[2 + 1] = (void *)mine_run;
    mine_vt[2 + 2] = (void *)mine_render;
    mine_vt[2 + 3] = (void *)nothing;
    mine_vt[2 + 13] = (void *)mine_get_name;
    for (i = 53; i < 60; i++)
        mine_vt[2 + i] = (void *)nothing;
    mine_vt[2 + 69] = (void *)nothing;
    mine_vt[2 + 70] = (void *)mine_on_hit;
    mine_vt[2 + 71] = (void *)mine_on_death;
    mine_vt[2 + 93] = (void *)nothing;
    mine_vt[2 + 94] = (void *)nothing;
    mine_vt[2 + 110] = (void *)nothing;
    mine_vt[2 + 111] = (void *)nothing;
    ext193a_bp_get(&mine_bp);
}

}
