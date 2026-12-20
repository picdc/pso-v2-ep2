// Phase 168, lot A (docs/dc/280-gal-gryphon.md) : objets de Gal Gryphon : boule de la bouche (ShockWave), tornade,
// onde du rugissement (Snarl), éclairs (Lightning, Horn, Wing, LightningEff), collision avant (Colli, Colli_C)
// et démo d'entrée (Demo). Réécrits d'après le comportement de la version GC (80066144..80066F38,
// 8032411C..80325760, 80350E08..803511EC, 80354960..80354E4C).
// Les éclairs dessinés reprennent TTecZondeEff du DC (la Zonde) et ses textures, toujours en mémoire : la texture
// GC f512_inazuma.GVM (262 144 octets) n'est pas convertie.
// Omis : les roches des particules à modèle du GC (0x204, 0x20A, 0x210, 0x21B) : TParticleCtrl n'en a pas sur DC.
// @flags -O4
#include "include/enemy168.h"
#include "include/gryphon.h"

extern "C" {

const unsigned long *ext168_ptcl(void) { return ext168_ptcl_table; }

struct THeap;
struct DemoState { char kind, flag; unsigned short flags; };
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_01;                                       // 8C45C988
extern void *tl_07;                                       // 8C45C9A0
extern unsigned long *particle_entries;                   // 8C47FC00 (0x98 octets par entrée)
extern void *TObject_vtable[];                            // 8C26CAA4 (2 + 5 mots)
extern void *TObjColli_vtable[];                          // 8C26D6EC (2 + 15 mots)
extern void *TTecZondeEff_vtable[];                       // 8C27242C (2 + 5 mots)
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C988 tl_01
// @sym 8C45C9A0 tl_07
// @sym 8C47FC00 particle_entries
// @sym 8C26CAA4 TObject_vtable
// @sym 8C26D6EC TObjColli_vtable
// @sym 8C27242C TTecZondeEff_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);                    // 8C122AC8
// @sym 8C122AC8 THeap_heap_alloc
void THeap_heap_free(THeap *h, void *p);                              // 8C122B3C
// @sym 8C122B3C THeap_heap_free
void *TObject_ctor(void *o, void *parent);                            // 8C0330E4
// @sym 8C0330E4 TObject_ctor
void *TObject_dtor(void *o, short del);                               // 8C03311C
// @sym 8C03311C TObject_dtor
void *TObjColli_ctor(void *o, void *parent);                          // 8C052214
// @sym 8C052214 TObjColli_ctor
void *TObjColli_dtor(void *o, short del);                             // 8C052284
// @sym 8C052284 TObjColli_dtor
void *TTecZondeEff_ctor2(void *o, void *parent, Vec3f *start, Vec3f *dir, long step, long delay, float len, float width);// 8C0D0AEC
// @sym 8C0D0AEC TTecZondeEff_ctor2
void TTecZondeEff_run_task(void *o);                                  // 8C0D0F54
// @sym 8C0D0F54 TTecZondeEff_run_task
void *TParticleCtrl_ctor4(void *c, Vec3f *p, const long *ang, const void *entry, long mode, long delay, long limit, long own, unsigned short flags);// 8C0A74D4
// @sym 8C0A74D4 TParticleCtrl_ctor4
void TParticleCtrl_suppress_emission(void *c);                        // 8C0A75E0
// @sym 8C0A75E0 TParticleCtrl_suppress_emission
void TParticleCtrl_set_position(void *c, Vec3f *p);                   // 8C0A796C
// @sym 8C0A796C TParticleCtrl_set_position
unsigned short entity_reserve_object_ids(long n);                     // 8C01D5FC
// @sym 8C01D5FC entity_reserve_object_ids
void *entity_alloc_collision_spheres(void *e, GrySphere *s, long n);  // 8C0523F4
// @sym 8C0523F4 entity_alloc_collision_spheres
void entity_free_collision_spheres(void *e);                          // 8C052480
// @sym 8C052480 entity_free_collision_spheres
void entity_update_collision_spheres(void *e);                        // 8C053FCC
// @sym 8C053FCC entity_update_collision_spheres
void entity_list_insert(void *e);                                     // 8C054178
// @sym 8C054178 entity_list_insert
unsigned short entity_list_remove(void *e);                           // 8C0542B0
// @sym 8C0542B0 entity_list_remove
void attack_probe_strike_at_point_listed(void *e, Vec3f *p, AttackDesc168 *d, void *list);// 8C05B694
// @sym 8C05B694 attack_probe_strike_at_point_listed
GryPlayer *get_player_by_id(long id);                                 // 8C021EF8
// @sym 8C021EF8 get_player_by_id
long radar_add_marker_scaled(Vec3f *p, long color, short kind, short flags, float scale);// 8C103200
// @sym 8C103200 radar_add_marker_scaled
long snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);         // 8C05FF54
// @sym 8C05FF54 snd_play_se_at_pos
long snd_play_se_for_owner(long id, void *owner, Vec3f *pos, long a, long b);// 8C0600D8
// @sym 8C0600D8 snd_play_se_for_owner
GryFloor *csnVecterUnder(Vec3f *p, long mask);                        // 8C011290
// @sym 8C011290 csnVecterUnder
void camera_set_mode(long m);                                         // 8C0A24A8
// @sym 8C0A24A8 camera_set_mode
void camera_restore_player_mode(void);                                // 8C0A2508
// @sym 8C0A2508 camera_restore_player_mode
DemoState *demo_camera_get_params(void);                              // 8C0A5748
// @sym 8C0A5748 demo_camera_get_params
void demo_camera_set_params(DemoCam168 *p, long fov);                 // 8C0A5764
// @sym 8C0A5764 demo_camera_set_params
float vec3_normalize_safe(Vec3f *v);                                  // 8C04209C (rend la longueur)
// @sym 8C04209C vec3_normalize_safe
float njSin(long a);                                                  // 8C38BA4C
// @sym 8C38BA4C njSin
float njCos(long a);                                                  // 8C399094
// @sym 8C399094 njCos

static const char shock_name[] = "TBoss5GryphonShockWave";
static const char snarl_name[] = "TBoss5GryphonSnarl";
static const char tornado_name[] = "TBoss5GryphonTornado";
static const char horn_name[] = "TBoss5GryphonLightningHorn";
static const char wing_name[] = "TBoss5GryphonLightningWing";
static const char bolt_name[] = "TBoss5GryphonLightningEff";
static const char colli_name[] = "TBoss5GryphonColli";
static const char colli_c_name[] = "TBoss5GryphonColli_C";
static const char demo_name[] = "TBoss5GryphonDemo";

enum { P_TORNADO1 = 0x203, P_TORNADO2 = 0x205, P_BALL = 0x208, P_BURST = 0x20B, P_WAVE = 0x209, P_WAVE2 = 0x21A,
       P_WAVE3 = 0x21C, P_SPARK = 0x215 };
static const short bolt_ptcl[4] = { 0x20C, 0x20E, 0x20F, 0x216 };     // deux au départ, deux à la pointe
#define SE_BURST (EXT168_SE + 17)
#define SE_BOLT (EXT168_SE + 18)
#define SE_TORNADO (EXT168_SE + 19)                 // entretenu
#define LOW_FLOOR 6.0f

static void *shock_vt[2 + 5], *snarl_vt[2 + 5], *tornado_vt[2 + 5], *horn_vt[2 + 5], *wing_vt[2 + 5], *colli_vt[2 + 5];
static void *demo_vt[2 + 5], *bolt_vt[2 + 5], *colli_c_vt[2 + 15];

static void nothing(void *o) {}

static void *new_object(unsigned long size, void *parent, void **vt, const char *name) {
    GryObj *o = (GryObj *)THeap_heap_alloc(obj_heap, size);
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
static void free_object(void *o, short del) {
    TObject_dtor(o, 0);
    if (del > 0)
        THeap_heap_free(obj_heap, o);
}

// ---- particules --------------------------------------------------------------------------------
// entrée GC embarquée ; sans disque GC, une entrée commune du DC (explosion de poussière)
void *gry_particle(Vec3f *p, const long *ang, long id, long mode) {
    static const long none[3] = { 0, 0, 0 };
    const unsigned long *t;
    if (ext168_ptcl_table)
        t = ext168_ptcl_table + (id - EXT168_PTCL_FIRST) * EXT168_PTCL_WORDS;
    else
        t = particle_entries + 0xD3 * EXT168_PTCL_WORDS;
    void *c = THeap_heap_alloc(obj_heap, 0x68);
    if (c)
        TParticleCtrl_ctor4(c, p, ang ? ang : none, t, mode, 0, 0, 0, 0x40);
    return c;
}

void gry_drop(void **o) {
    if (*o) {
        ((GryObj *)*o)->flags |= 1;
        *o = 0;
    }
}
static void drop_all(void **o, long n) {
    while (n > 0)
        gry_drop(&o[--n]);
}
static void hush_all(void **o, long n) {
    for (long i = 0; i < n; i++)
        if (o[i])
            TParticleCtrl_suppress_emission(o[i]);
}

// courbe de Bézier de n points (4 au plus)
void gry_bezier(float t, const GryPoint *p, long n, Vec3f *out) {
    Vec3f q[4];
    long i, k;
    for (i = 0; i < n; i++)
        q[i] = p[i].p;
    for (k = n - 1; k > 0; k--)
        for (i = 0; i < k; i++) {
            q[i].x += (q[i + 1].x - q[i].x) * t;
            q[i].y += (q[i + 1].y - q[i].y) * t;
            q[i].z += (q[i + 1].z - q[i].z) * t;
        }
    *out = q[0];
}

static void between(const Vec3f *a, const Vec3f *b, Vec3f *out) {
    out->x = b->x - a->x;
    out->y = b->y - a->y;
    out->z = b->z - a->z;
}

// hauteur du sol sous p, 6 au plus (6 sans sol)
static float low_floor(Vec3f *p) {
    GryFloor *f = gry_floor(p);
    return f ? f->poly->point.y : LOW_FLOOR;
}

// ---- éclair dessiné (LightningEff) --------------------------------------------------------------
static void *bolt_dtor(GryBolt *b, short del) {     // le destructeur DC ne fait que celui de TObject
    if (b) {
        b->o.vt = bolt_vt;
        free_object(b, del);
    }
    return b;
}
static void bolt_run_task(GryBolt *b) {
    b->texture_index = b->frames++ & 15;            // seize textures de la Zonde DC
    TTecZondeEff_run_task(b);
    if (gry_rand() > 0.95f)
        gry_particle(&b->cur[(long)((float)b->point_count * gry_rand())], 0, P_SPARK, 1);
}

// tronçon t0..t1 de la courbe
void gry_bolt(const GryPoint *curve, long n, float t0, float t1, float width) {
    Vec3f a, d, p;
    gry_bezier(t0, curve, n, &a);
    gry_bezier(t1, curve, n, &p);
    between(&a, &p, &d);
    float len = vec3_normalize_safe(&d);
    if (len < 0.5f)                                 // trop court : direction nulle, division par zéro
        return;
    GryBolt *b = (GryBolt *)THeap_heap_alloc(obj_heap, sizeof(GryBolt));
    if (b == 0)
        return;
    TTecZondeEff_ctor2(b, tl_07, &a, &d, 0x30000000, 4, len, width);
    b->o.vt = bolt_vt;
    b->o.name = bolt_name;
    b->o.size = sizeof(GryBolt);
    b->frames = 0;
    long k = (long)(len * 0.0625f) + 1, i;
    b->point_count = k = k < 2 ? 2 : k > 13 ? 13 : k;
    for (i = 0; i < k; i++) {
        gry_bezier(t0 + (t1 - t0) * (float)i / (float)(k - 1), curve, n, &b->base[i]);
        b->cur[i] = b->base[i];
    }
    b->offset[0] = 0.0f;
    b->offset[k - 1] = 0.0f;
}

// ---- éclairs porteurs de coups (Lightning) -------------------------------------------------------
static GryLightning *lightning_new(Gry *e, Vec3f *at, float width, long n, void **vt, const char *name) {
    GryLightning *l = (GryLightning *)new_object(sizeof(GryLightning), &e->child_root, vt, name);
    if (l == 0)
        return 0;
    long i;
    l->start = *at;
    l->end = *at;
    l->width = width;
    l->n = n;
    for (i = 0; i < 4; i++) {
        l->ptcl[i] = gry_particle(at, 0, bolt_ptcl[i], 0);
        l->curve[i].p = *at;
    }
    return l;
}
static void *lightning_dtor(GryLightning *l, short del) {
    if (l) {
        drop_all(l->ptcl, 4);
        free_object(l, del);
    }
    return l;
}
static void lightning_place(GryLightning *l) {
    gry_bezier(l->t0, l->curve, l->n, &l->start);
    gry_bezier(l->t1, l->curve, l->n, &l->end);
    for (long i = 0; i < 4; i++)
        if (l->ptcl[i])
            TParticleCtrl_set_position(l->ptcl[i], i < 2 ? &l->start : &l->end);
}
static void lightning_emit(GryLightning *l) {       // un éclair dessiné toutes les deux images
    if ((l->count++ & 1) == 0)
        gry_bolt(l->curve, l->n, l->t0, l->t1, l->width);
}

// corne : la pointe avance en ligne droite tant que le sol de l'arène continue
static void horn_run_task(GryLightning *l) {
    Gry *e = (Gry *)ext168_gryphon_get();
    Vec3f tip = l->end, d, p;
    long i;
    tip.x += l->dir.x;
    tip.z += l->dir.z;
    tip.y = 60.0f;
    GryFloor *f = gry_floor(&tip);
    if (f)
        tip.y = f->poly->point.y;
    else {
        tip = l->end;
        l->dir.x *= 0.5f;
        l->dir.z *= 0.5f;
    }
    between(&l->start, &tip, &d);
    float lift = gry_rand() * 25.0f + 10.0f;
    for (i = 0; i < l->n; i++) {
        float k = (float)i / (float)(l->n - 1);
        l->curve[i].p.x = l->start.x + d.x * k;
        l->curve[i].p.y = l->start.y + d.y * k;
        l->curve[i].p.z = l->start.z + d.z * k;
        if (i > 0 && i < l->n - 1)
            l->curve[i].p.y += lift;
    }
    lightning_place(l);
    if (e) {                                        // coup au point de la ligne le plus proche de chaque joueur
        between(&l->start, &l->end, &d);
        d.y = 0.0f;
        float len = vec3_normalize_safe(&d);
        for (i = 0; i < 4; i++) {
            GryPlayer *pl = get_player_by_id(i);
            if (pl) {
                float t = (pl->pos.x - l->start.x) * d.x + (pl->pos.z - l->start.z) * d.z;
                t = t < 0.0f ? 0.0f : t > len ? len : t;
                p.x = l->start.x + d.x * t;
                p.y = t > 0.0f ? pl->pos.y : l->start.y;
                p.z = l->start.z + d.z * t;
                gry_lightning_hit(e, &p, 6.0f);
            }
        }
    }
    lightning_emit(l);
}
GryLightning *gry_horn_create(Gry *e, Vec3f *at, long angle) {
    Vec3f p = *at;
    p.y = low_floor(&p) + 12.0f;
    GryLightning *l = lightning_new(e, &p, 10.0f, 4, horn_vt, horn_name);
    if (l) {
        l->t1 = 1.0f;
        l->dir.x = njSin(angle) * 5.0f;
        l->dir.z = njCos(angle) * 5.0f;
    }
    return l;
}

// aile : l'éclair pousse du départ vers le but, puis son début le rejoint
static void wing_run_task(GryLightning *l) {
    Gry *e = (Gry *)ext168_gryphon_get();
    long c = l->count;
    l->t0 = (float)c / (float)l->life;
    l->t1 = (float)c / (float)l->grow;
    if (l->t0 > 1.0f)
        l->t0 = 1.0f;
    if (l->t1 > 1.0f)
        l->t1 = 1.0f;
    lightning_place(l);
    if (e)
        gry_lightning_hit(e, &l->end, 10.0f);
    if (c == l->grow)
        snd_play_se_at_pos(SE_BOLT, &l->end, 0, 0);
    lightning_emit(l);
    if (c >= l->life)
        l->o.flags |= 1;
}
GryLightning *gry_wing_create(Gry *e, Vec3f *from, Vec3f *mid, Vec3f *to, long grow, long hold) {
    GryLightning *l = lightning_new(e, from, 20.0f, 3, wing_vt, wing_name);
    if (l) {
        l->grow = grow;
        l->life = grow + hold;
        l->curve[1].p = *mid;
        l->curve[2].p = *to;
        l->curve[2].p.y = low_floor(to);
    }
    return l;
}

// ---- tornade -----------------------------------------------------------------------------------
static void *tornado_dtor(GryTornado *t, short del) {
    if (t) {
        drop_all(t->ptcl, 2);
        free_object(t, del);
    }
    return t;
}
static void tornado_run_task(GryTornado *t) {
    AttackDesc168 d;
    Vec3f v;
    if (t->boss->boss_flags & GF_DEAD) {
        t->o.flags |= 1;
        return;
    }
    if (t->step == 1) {                             // s'éteint
        hush_all(t->ptcl, 2);
        if (t->count++ > 60)
            t->o.flags |= 1;
        return;
    }
    t->at.y = LOW_FLOOR;
    GryFloor *f = csnVecterUnder(&t->at, 0x16EF);
    if (f == 0) {                                   // sortie de l'arène
        t->o.flags |= 1;
        return;
    }
    if (f->poly->point.y <= LOW_FLOOR)
        t->at.y = f->poly->point.y;
    for (long i = 0; i < 2; i++)
        if (t->ptcl[i])
            TParticleCtrl_set_position(t->ptcl[i], &t->at);
        else
            t->ptcl[i] = gry_particle(&t->at, 0, i ? P_TORNADO2 : P_TORNADO1, 0);
    d.type = 0;
    d.power = gry_power()->tornado;
    d.radius = 15.0f;
    d.push = 10.0f;
    d.flags = 1;
    attack_probe_strike_at_point_listed(t->boss, &t->at, &d, 0);
    GryPlayer *p = t->target_id != 0xFFFF ? get_player_by_id(t->target_id) : 0;
    if (p) {                                        // dérive vers le joueur visé
        between(&t->at, &p->pos, &v);
        v.y = 0.0f;
        vec3_normalize_safe(&v);
        t->vel.x += v.x * 0.01f;
        t->vel.z += v.z * 0.01f;
    }
    t->vel.x *= 0.995f;
    t->vel.z *= 0.995f;
    t->at.x += t->vel.x;
    t->at.z += t->vel.z;
    radar_add_marker_scaled(&t->at, -0x5DB4, 1, 1, 1.5f);
    snd_play_se_for_owner(SE_TORNADO, t, &t->at, 0, 0);
    if (t->count++ > 360) {
        t->step = 1;
        t->count = 0;
    }
}
static void tornado_create(Gry *e, Vec3f *at, unsigned short target_id) {
    Vec3f p = *at;
    p.y = LOW_FLOOR;
    GryFloor *f = gry_floor(&p);
    if (f == 0)
        return;
    GryTornado *t = (GryTornado *)new_object(sizeof(GryTornado), &e->child_root, tornado_vt, tornado_name);
    if (t) {
        t->at = p;
        t->at.y = f->poly->point.y;
        t->target_id = target_id;
        t->boss = e;
    }
}

// ---- boule de la bouche (ShockWave) --------------------------------------------------------------
static void *shock_dtor(GryShock *s, short del) {
    if (s) {
        gry_drop(&s->ptcl);
        free_object(s, del);
    }
    return s;
}
static void shock_run_task(GryShock *s) {
    if (s->boss->boss_flags & GF_DEAD) {
        s->o.flags |= 1;
        return;
    }
    if (s->step == 0) {
        gry_bezier((float)s->count / (float)s->frames, s->curve, 3, &s->at);
        if (s->ptcl)
            TParticleCtrl_set_position(s->ptcl, &s->at);
        else
            s->ptcl = gry_particle(&s->at, 0, P_BALL, 0);
        if (s->count++ >= s->frames)
            s->step = 1;
        return;
    }
    AttackDesc168 d;                                // au sol : coup, puis tornade
    d.type = 0;
    d.power = gry_power()->shockwave;
    d.radius = 15.0f;
    d.push = 10.0f;
    d.flags = 1;
    gry_particle(&s->at, 0, P_BURST, 1);
    snd_play_se_at_pos(SE_BURST, &s->at, 0, 0);
    if (ext168_arena.push)
        ext168_arena.push(&s->at, &d);
    attack_probe_strike_at_point_listed(s->boss, &s->at, &d, 0);
    tornado_create(s->boss, &s->at, s->target_id);
    s->o.flags |= 1;
}
void gry_shock_create(Gry *e, Vec3f *mouth, Vec3f *dir, Vec3f *target, unsigned short target_id) {
    GryShock *s = (GryShock *)new_object(sizeof(GryShock), &e->child_root, shock_vt, shock_name);
    Vec3f d;
    if (s == 0)
        return;
    s->curve[0].p = *mouth;
    s->curve[1].p.x = mouth->x + dir->x;
    s->curve[1].p.y = mouth->y + dir->y;
    s->curve[1].p.z = mouth->z + dir->z;
    s->curve[2].p = *target;
    s->at = *mouth;
    s->target_id = target_id;
    s->boss = e;
    between(target, mouth, &d);
    s->frames = (long)(vec3_normalize_safe(&d) * 0.07f);
    if (s->frames < 30)
        s->frames = 30;
}

// ---- onde du rugissement (Snarl) -----------------------------------------------------------------
static void *snarl_dtor(GrySnarl *s, short del) {
    if (s) {
        drop_all(s->ptcl, 32);
        free_object(s, del);
    }
    return s;
}
static void snarl_run_task(GrySnarl *s) {
    long i;
    if (s->step == 0) {                             // cercle qui grandit de 7 par image
        AttackDesc168 d;
        Vec3f p;
        d.type = 0;
        d.power = gry_power()->snarl * ((float)(30 - s->count) / 30.0f + 1.0f);
        d.radius = (float)s->count * 7.0f;
        d.push = 10.0f;
        d.flags = 1;
        attack_probe_strike_at_point_listed(s->boss, &s->at, &d, 0);
        for (i = 0; i < 32; i++) {
            p.x = d.radius * njSin(i << 11) + s->at.x;
            p.y = 0.0f;
            p.z = d.radius * njCos(i << 11) + s->at.z;
            if (s->ptcl[i])
                TParticleCtrl_set_position(s->ptcl[i], &p);
            else
                s->ptcl[i] = gry_particle(&p, 0, P_WAVE, 0);
        }
    } else
        hush_all(s->ptcl, 32);
    if (++s->count > 30) {
        s->count = 0;
        if (s->step++)
            s->o.flags |= 1;
    }
}
void gry_snarl_create(Gry *e, Vec3f *at) {
    GrySnarl *s = (GrySnarl *)new_object(sizeof(GrySnarl), &e->child_root, snarl_vt, snarl_name);
    if (s) {
        s->at = *at;
        s->at.y = 2.0f;
        s->boss = e;
        gry_particle(&s->at, 0, P_WAVE2, 1);
        gry_particle(&s->at, 0, P_WAVE3, 1);
    }
}

// ---- collision avant (Colli, Colli_C) : sphère pleine de rayon 35 devant le boss accroupi ----------
static void *colli_c_dtor(GryColliC *c, short del) {
    if (c) {
        c->o.vt = colli_c_vt;
        entity_list_remove(c);
        entity_free_collision_spheres(c);
        TObjColli_dtor(c, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, c);
    }
    return c;
}
static void *colli_dtor(GryColli *c, short del) {
    if (c) {
        gry_drop((void **)&c->c);                   // enfant : détruit avec ce nœud
        free_object(c, del);
    }
    return c;
}
void gry_colli_off(GryColli *c) {
    if (c && c->c)
        c->c->spheres->flags &= ~1;
}
void gry_colli_place(GryColli *c, Vec3f *pos, long angle) {
    if (c == 0 || c->c == 0)
        return;
    GryColliC *p = c->c;
    p->pos = *pos;
    p->pos.x += njSin(angle) * p->offset.z;
    p->pos.z += njCos(angle) * p->offset.z;
    p->angle_y = angle;
    entity_update_collision_spheres(p);
    p->spheres->flags |= 1;
}
GryColli *gry_colli_create(void *parent) {
    GryColli *c = (GryColli *)new_object(sizeof(GryColli), parent, colli_vt, colli_name);
    if (c == 0)
        return 0;
    GryColliC *p = (GryColliC *)THeap_heap_alloc(obj_heap, sizeof(GryColliC));
    if (p) {
        GrySphere s;
        TObjColli_ctor(p, c);
        p->o.vt = colli_c_vt;
        p->o.name = colli_c_name;
        p->o.size = sizeof(GryColliC);
        p->entity_id = entity_reserve_object_ids(0);
        p->offset.x = 0.0f;
        p->offset.y = 0.0f;
        p->offset.z = 30.0f;
        s.local.x = 0.0f;
        s.local.y = 0.0f;
        s.local.z = 0.0f;
        s.r0 = 35.0f;
        s.r1 = 0.0f;
        s.shape = 0;
        s.flags = 0x20003;                          // GC 0x10003
        s.world = s.local;
        s.r2 = 0.0f;
        entity_alloc_collision_spheres(p, &s, 1);
        entity_update_collision_spheres(p);
        entity_list_insert(p);
        c->c = p;
        gry_colli_off(c);
    }
    return c;
}

// ---- démo d'entrée : caméra de mouvement, rendue à la fin du mouvement ou de la phase ----------------
static void *demo_dtor(GryDemo *d, short del) {
    if (d)
        free_object(d, del);
    return d;
}
static void demo_run_task(GryDemo *d) {
    DemoState *s = demo_camera_get_params();
    if ((s && (s->flags & 1)) || *d->watch == 0) {
        camera_restore_player_mode();
        d->o.flags |= 1;
    }
}
void gry_demo_create(long *watch) {
    DemoCam168 c;
    GryDemo *d = (GryDemo *)new_object(sizeof(GryDemo), tl_01, demo_vt, demo_name);
    if (d == 0)
        return;
    d->speed = 1.0f;
    d->watch = watch;
    c.kind = 1;                                     // jeu 1 de la caméra de démo de la zone
    c.flag = 0;
    c.f_02 = 0;
    c.f_04 = 0.0f;
    c.f_08 = d->speed;
    camera_set_mode(2);
    demo_camera_set_params(&c, 0x238E);
}

// ---- vtables -----------------------------------------------------------------------------------
static void make_vt(void **vt, void **base, long n, void *dtor, void *run) {
    for (long i = 0; i < 2 + n; i++)
        vt[i] = base[i];
    vt[2 + 0] = dtor;
    if (run)
        vt[2 + 1] = run;
}
void gry_fx_load(void) {
    void **o = TObject_vtable;
    make_vt(shock_vt, o, 5, (void *)shock_dtor, (void *)shock_run_task);
    make_vt(snarl_vt, o, 5, (void *)snarl_dtor, (void *)snarl_run_task);
    make_vt(tornado_vt, o, 5, (void *)tornado_dtor, (void *)tornado_run_task);
    make_vt(horn_vt, o, 5, (void *)lightning_dtor, (void *)horn_run_task);
    make_vt(wing_vt, o, 5, (void *)lightning_dtor, (void *)wing_run_task);
    make_vt(colli_vt, o, 5, (void *)colli_dtor, 0);
    make_vt(demo_vt, o, 5, (void *)demo_dtor, (void *)demo_run_task);
    make_vt(bolt_vt, TTecZondeEff_vtable, 5, (void *)bolt_dtor, (void *)bolt_run_task);
    make_vt(colli_c_vt, TObjColli_vtable, 15, (void *)colli_c_dtor, 0);
    colli_c_vt[2 + 2] = (void *)nothing;            // rien à dessiner
}

}
