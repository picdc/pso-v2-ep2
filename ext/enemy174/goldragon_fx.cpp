// Phase 174, lot A (docs/dc/288-gol-dragon.md) : objets du Gol Dragon : particules, souffle (TBoss8DragonEffBreath),
// boules (EffBullet), queue (EffTail), caméra de la démo d'entrée (TBoss8DragonDemo). Écrits d'après les sources DC
// du Dragon (decomp/tests/mwshc/units/TBoss1DragonEff*.cpp, TBoss1DragonDemo.cpp) et le comportement GC
// (802F210C..802F2204, 802FD30C..802FDFFF).
// @flags -O4
// Entrées de particleentrya33.dat, dans l'ordre de l'énumération ci-dessous ; lue par tools/dc/enemy174.py.
// @part174 200 201 203 204 206 207 208 209 20A 211 212 218 21A 21C 21D 220 221 223 224 226 229
#include "include/enemy174.h"
#include "include/goldragon.h"

extern "C" {

struct THeap;
struct DemoCam { char kind, flag; short f_02; float f_04, f_08; };
struct DemoState { char kind, flag; unsigned short flags; };
struct ProbeFlags { float push; unsigned long flags; };
typedef AttackDesc174 AttackDesc;
extern THeap *obj_heap;                                   // 8C4EA2E0
extern void *tl_01;                                       // 8C45C988
extern unsigned long *particle_entries;                   // 8C47FC00 (0x98 octets par entrée)
extern void *TObject_vtable[];                            // 8C26CAA4 (2 + 5 mots)
extern void *TObjEneDD_Damage_vtable[];                   // 8C273CF4 (2 + 18 mots)
// @sym 8C4EA2E0 obj_heap
// @sym 8C45C988 tl_01
// @sym 8C47FC00 particle_entries
// @sym 8C26CAA4 TObject_vtable
// @sym 8C273CF4 TObjEneDD_Damage_vtable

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
void *TObjEneDD_Damage_ctor4(void *d, void *parent, void *owner, GdSphere *s, long n);// 8C0F3820
// @sym 8C0F3820 TObjEneDD_Damage_ctor4
void *TObjEneDD_Damage_dtor(void *d, short del);                      // 8C0F3868
// @sym 8C0F3868 TObjEneDD_Damage_dtor
void *IntList_ctor(void *l, long n);                                  // 8C0F3734
// @sym 8C0F3734 IntList_ctor
void *IntList_dtor(void *l, short del);                               // 8C0F374C
// @sym 8C0F374C IntList_dtor
void int_list_clear(void *l);                                         // 8C073534
// @sym 8C073534 int_list_clear
void TObjEnemy_init_battle_params(void *e, void *s, void *a, void *r);// 8C05BCAC
// @sym 8C05BCAC TObjEnemy_init_battle_params
void TObjEnemy_reload_battle_params_keep_hp(void *e, void *s, void *a, void *r);// 8C05BCD8
// @sym 8C05BCD8 TObjEnemy_reload_battle_params_keep_hp
void collision_sphere_set_mask_by_height(GdSphere *s, float height);  // 8C05B558
// @sym 8C05B558 collision_sphere_set_mask_by_height
void attack_probe_strike_at_point_listed(void *e, Vec3f *p, AttackDesc *d, void *list);// 8C05B694
// @sym 8C05B694 attack_probe_strike_at_point_listed
long attack_probe_hit_targets2(void *d, const ProbeFlags *f, void *list);// 8C0F3A04
// @sym 8C0F3A04 attack_probe_hit_targets2
void *get_enemy_by_id(unsigned short id);                             // 8C012A14
// @sym 8C012A14 get_enemy_by_id
long snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);         // 8C05FF54
// @sym 8C05FF54 snd_play_se_at_pos
void camera_set_mode(long m);                                         // 8C0A24A8
// @sym 8C0A24A8 camera_set_mode
void camera_restore_player_mode(void);                                // 8C0A2508
// @sym 8C0A2508 camera_restore_player_mode
DemoState *demo_camera_get_params(void);                              // 8C0A5748
// @sym 8C0A5748 demo_camera_get_params
void demo_camera_set_params(DemoCam *p, long fov);                    // 8C0A5764
// @sym 8C0A5764 demo_camera_set_params
void *TParticleCtrl_ctor4(void *c, Vec3f *p, const long *ang, const void *entry, long mode, long delay, long limit, long own, unsigned short flags);// 8C0A74D4
// @sym 8C0A74D4 TParticleCtrl_ctor4
void TParticleCtrl_set_position(void *c, Vec3f *p);                   // 8C0A796C
// @sym 8C0A796C TParticleCtrl_set_position
long rand(void);                                                      // 8C12BD28
// @sym 8C12BD28 rand
float vec3_normalize_safe(Vec3f *v);                                  // 8C04209C
// @sym 8C04209C vec3_normalize_safe
float njSin(long a);                                                  // 8C38BA4C
// @sym 8C38BA4C njSin
float njCos(long a);                                                  // 8C399094
// @sym 8C399094 njCos
void njPushMatrixEx(void);                                            // 8C397DA8
// @sym 8C397DA8 njPushMatrixEx
void njPopMatrixEx(void);                                             // 8C397C50
// @sym 8C397C50 njPopMatrixEx
void njUnitMatrix(void *m);                                           // 8C388504
// @sym 8C388504 njUnitMatrix
void njRotateY(void *m, long a);                                      // 8C38AED0
// @sym 8C38AED0 njRotateY
void njTranslate(void *m, float x, float y, float z);                 // 8C38F8FC
// @sym 8C38F8FC njTranslate
void njCalcPoint(void *m, const Vec3f *v, Vec3f *out);                // 8C3CB1C0
// @sym 8C3CB1C0 njCalcPoint

static const char breath_name[] = "TBoss8DragonEffBreath";
static const char bullet_name[] = "TBoss8DragonEffBullet";
static const char tail_name[] = "TBoss8DragonEffTail";
static const char demo_name[] = "TBoss8DragonDemo";

// numéros GC des genres gardés, dans l'ordre de « @part174 »
enum { P_200 = 0x200, P_201, P_203, P_204, P_206, P_207, P_208, P_209, P_20A, P_211, P_212, P_218, P_21A, P_21C, P_21D,
       P_220, P_221, P_223, P_224, P_226, P_229, P_END };
#define P_FALLBACK 0x121

// { genre de coup, { -, poussière, choc au sol (2), pied, souffle (3) }, boule { vol, impact, étincelles } }
const GdElement gd_elements[3] = {
    { 1, { 0x41, 0x4C, P_223, -1, 0xF0, P_220, -1, P_221 }, { P_224, P_226, P_229 } },
    { 2, { P_200, P_211, P_212, P_212, 0x94, P_21D, -1, P_21C }, { P_21A, P_218, P_229 } },
    { 3, { 0x41, 0x4C, P_208, P_203, 0xF0, P_207, P_200, P_201 }, { P_20A, P_206, P_209 } } };

static void *breath_vt[2 + 5], *bullet_vt[2 + 5], *demo_vt[2 + 5], *tail_vt[2 + 18];

static void nothing(void *o) {}

void *gd_new(unsigned long size, void *parent, void **vt, const char *name) {
    GdObj *o = (GdObj *)THeap_heap_alloc(obj_heap, size);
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
void gd_free(void *o, short del) {
    TObject_dtor(o, 0);
    if (del > 0)
        THeap_heap_free(obj_heap, o);
}
float gd_rand(void) { return (float)rand() / 32768.0f; }

void *gd_list_new(void) {
    void *l = syMalloc_wrap(0x10);
    return l ? IntList_ctor(l, 4) : 0;
}
void gd_list_delete(void **list) {
    if (*list)
        IntList_dtor(*list, 1);
    *list = 0;
}

// entrée GC embarquée ; sans disque GC, une entrée du DC. Genres sous 0x200 : table DC.
void *gd_particle(Vec3f *p, const long *ang, long id, long mode) {
    static const long none[3] = { 0, 0, 0 };
    const unsigned long *t = particle_entries;
    if (id < 0)
        return 0;
    if (id < 0x200)
        t += id * EXT174_PTCL_WORDS;
    else if (ext174_ptcl_table)
        t = ext174_ptcl_table + (id - 0x200) * EXT174_PTCL_WORDS;
    else
        t += P_FALLBACK * EXT174_PTCL_WORDS;
    void *c = THeap_heap_alloc(obj_heap, 0x68);
    if (c)
        TParticleCtrl_ctor4(c, p, ang ? ang : none, t, mode, 0, 0, 0, 0x40);
    return c;
}
void gd_drop(void *pp) {
    GdObj **o = (GdObj **)pp;
    if (*o) {
        (*o)->flags |= 1;
        *o = 0;
    }
}

// point parti de `from` selon `dir`, de `k`
static void step_along(Vec3f *p, const Vec3f *dir, float k) {
    p->x += dir->x * k;
    p->y += dir->y * k;
    p->z += dir->z * k;
}

static void strike(unsigned short owner, Vec3f *p, long type, float power, float radius, void *list) {
    AttackDesc d = { 0, 0.0f, 0.0f, 10.0f, 1 };
    void *e = get_enemy_by_id(owner);
    if (e) {
        d.type = type;
        d.power = power;
        d.radius = radius;
        attack_probe_strike_at_point_listed(e, p, &d, list);
    }
}

// ---- souffle : un point qui file de la gueule au sol ------------------------------------------------
void gd_breath_create(Gol *b) {
    GdBreath *s = (GdBreath *)gd_new(sizeof(GdBreath), &b->child_root, breath_vt, breath_name);
    if (s == 0)
        return;
    s->at = b->mouth;
    step_along(&s->vel, &b->mouth_dir, 5.0f);
    s->type = b->element->type;
    s->owner = b->e.entity_id;
    s->hit_list = gd_list_new();
}
static void *breath_dtor(GdBreath *s, short del) {
    if (s) {
        gd_list_delete(&s->hit_list);
        gd_free(s, del);
    }
    return s;
}
static void breath_run_task(GdBreath *s) {
    step_along(&s->at, &s->vel, 1.0f);
    if (s->at.y < -10.0f)
        s->o.flags |= 1;
    else if (s->at.y < 30.0f)
        strike(s->owner, &s->at, s->type, gd_bp.move[MV_MAIN]->f[0], 10.0f, s->hit_list);
}

// ---- boule ---------------------------------------------------------------------------------------
enum { BALL_FLY, BALL_HIT, BALL_END };
void gd_bullet_create(Gol *b, Vec3f *to) {
    GdBullet *s = (GdBullet *)gd_new(sizeof(GdBullet), &b->child_root, bullet_vt, bullet_name);
    if (s == 0)
        return;
    s->at = b->mouth;
    s->dir = *to;
    step_along(&s->dir, &s->at, -1.0f);
    s->length = vec3_normalize_safe(&s->dir);
    s->element = b->element;
    s->owner = b->e.entity_id;
    snd_play_se_at_pos(SE_SHOT, &s->at, 0, 0);
}
static void bullet_drop(GdBullet *s) {
    gd_drop(&s->ptcl[0]);
    gd_drop(&s->ptcl[1]);
}
static void *bullet_dtor(GdBullet *s, short del) {
    if (s) {
        bullet_drop(s);
        gd_free(s, del);
    }
    return s;
}
static void bullet_run_task(GdBullet *s) {
    const GdElement *e = s->element;
    float v = 25.0f;
    long i;
    switch (s->state) {
    case BALL_FLY:
        s->done += v;
        if (s->done > s->length) {
            v = s->length - (s->done - v);
            s->state = BALL_HIT;
        }
        step_along(&s->at, &s->dir, v);
        if (s->ptcl[0] == 0)
            s->ptcl[0] = gd_particle(&s->at, 0, e->bullet[0], 0);
        if (s->ptcl[1] == 0 && e->type == 3)
            s->ptcl[1] = gd_particle(&s->at, 0, P_204, 0);
        for (i = 0; i < 2; i++)
            if (s->ptcl[i])
                TParticleCtrl_set_position(s->ptcl[i], &s->at);
        break;
    case BALL_HIT:
        if (++s->count == 1) {
            gd_particle(&s->at, 0, e->bullet[1], 1);
            bullet_drop(s);
            snd_play_se_at_pos(SE_IMPACT, &s->at, 0, 0);
            strike(s->owner, &s->at, e->type, gd_bp.move[MV_MAIN]->f[1], 30.0f, 0);
        }
        if (s->count < 3)
            gd_particle(&s->at, 0, e->bullet[2], 1);
        else
            s->state = BALL_END;
        break;
    default:
        if (++s->count > 100)
            s->o.flags |= 1;
        break;
    }
}

// ---- queue ---------------------------------------------------------------------------------------
// Sonde de coup à 17 sphères posées sur la queue ; sans parent, lancée par la phase de la queue seulement.
static GdSphere tail_spheres[GD_TAIL_SPHERES];

GdTail *gd_tail_create(Gol *b) {
    GdTail *t = (GdTail *)THeap_heap_alloc(obj_heap, sizeof(GdTail));
    if (t == 0)
        return 0;
    TObjEneDD_Damage_ctor4(t, 0, b, tail_spheres, GD_TAIL_SPHERES);
    t->o.vt = tail_vt;
    t->o.name = tail_name;
    t->o.size = sizeof(GdTail);
    t->boss = b;
    t->hit_list = gd_list_new();
    t->sweep = 0;
    t->vel.x = t->vel.y = t->vel.z = 0.0f;
    return t;
}
static void *tail_dtor(GdTail *t, short del) {
    if (t) {
        gd_list_delete(&t->hit_list);
        TObjEneDD_Damage_dtor(t, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, t);
    }
    return t;
}
void gd_tail_delete(GdTail *t) { tail_dtor(t, 1); }
void gd_tail_sweep(GdTail *t, long sense) {
    if (t) {
        t->sweep = sense;
        int_list_clear(t->hit_list);
    }
}
static void tail_push_target(GdTail *t, GdEnemy *e) { step_along(&e->push, &t->vel, 1.0f); }
static void tail_hit_target(GdTail *t, GdEnemy *e, void *probe) {
    ((void (*)(void *, void *, float))VT174(e, 24))(e, t->owner, 1.0f);
}
void gd_tail_run(GdTail *t) {
    static const ProbeFlags probe = { 3.0f, 1 };
    if (t == 0)
        return;
    Gol *b = t->boss;
    Vec3f *n = &b->nodes[15];
    float k = t->sweep == 1 ? 5.0f : -5.0f;
    long a = b->e.angle_y;
    if (t->spheres == 0)
        return;
    t->pos.x = (n[3].x + n[10].x) * 0.5f;
    t->pos.y = b->e.pos.y;
    t->pos.z = (n[3].z + n[10].z) * 0.5f;
    t->angle_y = a;
    njPushMatrixEx();
    njUnitMatrix(0);
    njRotateY(0, -a);
    njTranslate(0, -t->pos.x, -t->pos.y, -t->pos.z);
    for (long i = 0; i < GD_TAIL_SPHERES; i++) {
        njCalcPoint(0, &n[i], &t->spheres[i].local);
        collision_sphere_set_mask_by_height(&t->spheres[i], 30.0f);
    }
    njPopMatrixEx();
    t->vel.x = njCos(a) * k;
    t->vel.y = 0.0f;
    t->vel.z = -njSin(a) * k;
    TObjEnemy_init_battle_params(b, 0, gd_bp.attack[AT_TAIL], 0);
    attack_probe_hit_targets2(t, &probe, t->hit_list);
    TObjEnemy_reload_battle_params_keep_hp(b, gd_bp.stats, gd_bp.attack[AT_BODY], gd_bp.resist);
}

// ---- démo d'entrée ---------------------------------------------------------------------------------
GdDemo *gd_demo_create(Gol *b) {
    DemoCam c = { 1, 0, 0, 0.0f, 0.5f };
    GdDemo *d = (GdDemo *)gd_new(sizeof(GdDemo), tl_01, demo_vt, demo_name);
    if (d == 0)
        return 0;
    d->boss = b;
    camera_set_mode(2);
    demo_camera_set_params(&c, 0x3333);
    return d;
}
static void *demo_dtor(GdDemo *d, short del) {
    if (d) {
        if (d->boss)
            d->boss->demo = 0;
        gd_free(d, del);
    }
    return d;
}
static void demo_run_task(GdDemo *d) {              // caméra rendue à la fin du jeu, ou quand le boss se libère
    if (d->boss == 0 || (demo_camera_get_params()->flags & 1)) {
        camera_restore_player_mode();
        d->o.flags |= 1;
    }
}

// ---- chargement ----------------------------------------------------------------------------------
static void table(void **vt, void **from, long n, void *dtor, void *run) {
    for (long i = 0; i < 2 + n; i++)
        vt[i] = from[i];
    vt[2] = dtor;
    vt[3] = run;
    vt[4] = (void *)nothing;
}
void gd_fx_load(void) {
    table(breath_vt, TObject_vtable, 5, (void *)breath_dtor, (void *)breath_run_task);
    table(bullet_vt, TObject_vtable, 5, (void *)bullet_dtor, (void *)bullet_run_task);
    table(demo_vt, TObject_vtable, 5, (void *)demo_dtor, (void *)demo_run_task);
    table(tail_vt, TObjEneDD_Damage_vtable, 18, (void *)tail_dtor, (void *)gd_tail_run);
    tail_vt[2 + 15] = (void *)tail_push_target;
    tail_vt[2 + 17] = (void *)tail_hit_target;
    for (long i = 0; i < GD_TAIL_SPHERES; i++) {
        tail_spheres[i].r0 = 10.0f;
        tail_spheres[i].flags = 0x10003;
    }
}

}
