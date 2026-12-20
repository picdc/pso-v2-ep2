// Phase 172 (docs/dc/285-decor-arene-gryphon.md) : décor de l'arène du Gal Gryphon (GC TObjBoss5Ctrl 80067334, FloorGrass
// 8028A290, FloorStone 80289040, Pillar 8028ADE4, PillarDemo 8028A3D8, PillarSmoke 8028A744).
//
// Herbe, dalles et piliers autour de l'arène. Les pas et les coups du boss les emportent par les crochets ext168_arena.
// Réécriture d'après le comportement lu dans PsoV3.dol ; aucun code GC n'est recopié.
// Omis : le reflet mouvant des dalles (effet propre au GC) et les roches des particules à modèle 0x210 et 0x211.
// @flags -O4
#include "include/arena172.h"

extern "C" {

struct THeap;
extern THeap *obj_heap;                                  // 8C4EA2E0
extern void *tl_01;                                      // 8C45C988
extern void *tl_02;                                      // 8C45C98C
extern unsigned long current_floor;                      // 8C45C904
extern void *TObject_vtable[];                           // 8C26CAA4 (2 + 5 mots)
// @sym 8C45C98C tl_02

void *THeap_heap_alloc(THeap *h, unsigned long n);       // 8C122AC8
void THeap_heap_free(THeap *h, void *p);                 // 8C122B3C
void *TObject_ctor(void *o, void *parent);               // 8C0330E4
void *TObject_dtor(void *o, short del);                  // 8C03311C
void *syMalloc_wrap(unsigned long n);                    // 8C011ECC
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
void TBinModel_release(void *m, long a);                 // 8C03DF84
long is_room_cleared(long floor, short room);            // 8C09EB18
long any_player_in_photon_chain(void);                   // 8C1696A4
long rand(void);                                         // 8C12BD28
long snd_play_se_at_pos(long id, Vec3f *pos, long a, long b);   // 8C05FF54
void *TParticleCtrl_ctor4(void *c, Vec3f *p, const long *ang, const void *entry, long mode, long delay, long limit, long own, unsigned short flags);   // 8C0A74D4
void TParticleCtrl_set_position(void *c, Vec3f *p);      // 8C0A796C
void camera_view_calc_point(Vec3f *p, Vec3f *out);       // 8C0A303C
void njSetTexture(void *t);                              // 8C38F718
void njPushMatrixEx(void);                               // 8C397DA8
void njPopMatrixEx(void);                                // 8C397C50
void njTranslateEx(Vec3f *v);                            // 8C38F980
void njCnkSetMotionCallback(void (*f)(void));             // 8C3BC52E
void njCnkSimpleDrawObject(CnkObject *o);                // 8C3B7656
void njCnkSimpleDrawMotion(CnkObject *o, void *motion, float frame);   // 8C3BAD2A
// @sym 8C09EB18 is_room_cleared
// @sym 8C3BC52E njCnkSetMotionCallback
// @sym 8C3B7656 njCnkSimpleDrawObject
// @sym 8C3BAD2A njCnkSimpleDrawMotion
// @sym 8C26CAA4 TObject_vtable
// @sym 8C45C988 tl_01
// @sym 8C0330E4 TObject_ctor
// @sym 8C03311C TObject_dtor
// @sym 8C0A74D4 TParticleCtrl_ctor4
// @sym 8C0A796C TParticleCtrl_set_position
// @sym 8C03DF84 TBinModel_release
// @sym 8C1696A4 any_player_in_photon_chain
// @sym 8C12BD28 rand
// @sym 8C0A303C camera_view_calc_point

long ext169_in_view(Vec3f *pos, float r);                // cull169.cpp
void ext168_area_init(void);
void ext168_area_release(void);
long ext166_variant(void);

#define VAR_BOSS 6
#define ROOM 1
// sons ajoutés à la banque 3 de SE_BOSS05.MLT, après ceux du boss (SE de tools/dc/zone172.py)
#define SE_WIND 0x30054          // GC 0x40033215
#define SE_FALL 0x30055          // GC 0x4003A819
#define P_STONE 0x222            // poussière d'un pas ; GC : roches 0x210 et 0x211
#define P_SMOKE 0x213            // et 0x214
#define PILLARS 12
#define PILLAR_RADIUS 700.0f     // tout un pilier, débris compris

enum { TOP, BASE, PLACES, DEMO_TOP, DEMO_BASE, STONES, GRASS, TUFTS };
static const char *const model_names[] = {
    "fe_obj001_hasira_kuzure.nj", "fe_obj001_hasira_sita.nj", "obj001_hasira_null_matome.nj",
    "fe_obj001_hasira_kuzure_gri.nj", "fe_obj001_hasira_sita_gri.nj", "fe_obj001_yuka_ware.nj", "fe_obj001_kusa.nj",
    "obj001_kusa_null_matome.nj",
};
static const char *const motion_names[] = {
    "fe_obj001_hasira_kuzure.njm", "fe_obj001_hasira_sita.njm", "fe_obj001_hasira_kuzure02.njm",
    "fe_obj001_hasira_sita02.njm",
};
static const BmlDesc172 arena_bml = { "zone172_arena.bml", model_names, motion_names, 8, 4 };

static const char ctrl_name[] = "TObjBoss5Ctrl";
static const char floor_name[] = "TObjBoss5Floor";
static const char pillar_name[] = "TObjBoss5Pillar";

static BinModel *model;
static void *ctrl_vt[2 + 5], *floor_vt[2 + 5], *pillar_vt[2 + 5];
static Obj172 *ctrl, *ground;
static Pillar172 *pillars[PILLARS + 1];                  // le dernier est celui de la démo
static long wind;

static Vec3f hidden = { 0.0f, -1000.0f, 0.0f };

static CnkObject *object(long i) { return model->entry[i].object; }

static void *new_object(unsigned long size, void *parent, void **vt, const char *name) {
    Obj172 *o = (Obj172 *)THeap_heap_alloc(obj_heap, size);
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
static void drop(void *o) {
    if (o)
        ((Obj172 *)o)->flags |= 1;
}

static void *particle(Vec3f *p, long id, long mode) {
    static const long none[3] = { 0, 0, 0 };
    const unsigned long *t = ext168_ptcl();
    if (!t)
        return 0;
    void *c = THeap_heap_alloc(obj_heap, 0x68);
    if (c)
        TParticleCtrl_ctor4(c, p, none, t + (id - 0x200) * 38, mode, 0, 0, 0, 0x40);
    return c;
}

// ---- herbe et dalles ----------------------------------------------------------------------------
// Chaque touffe est un nœud vide dont l'enfant est l'unique modèle d'herbe. Marque d'un nœud emporté, comme sur GC : bit 4
// (enfants non parcourus) pour une touffe, bit 3 (caché) pour une dalle. Le bit 3 d'une touffe reste mis : elle n'a pas de
// modèle, et njCnkSimpleDrawObject lirait un pointeur nul.
#define NO_CHILD 0x10
#define HIDDEN 8
static void prepare_tufts(CnkObject *tuft) {
    for (CnkObject *c = object(TUFTS)->child; c; c = c->sibling) {
        c->evalflags &= ~NO_CHILD;
        c->child = tuft;
    }
}

static void blow(CnkObject *root, Vec3f *at, float r, unsigned long gone) {
    r = r * r;
    for (CnkObject *c = root->child; c; c = c->sibling) {
        float dx = at->x - c->pos.x, dz = at->z - c->pos.z;
        if ((c->evalflags & gone) || dx * dx + dz * dz >= r)
            continue;
        c->evalflags |= gone;
        if (gone == HIDDEN) {
            Vec3f p = c->pos;
            particle(&p, P_STONE, 1);
        }
    }
}
void ext172_push(Vec3f *at, AttackDesc168 *d) {
    if (!ground || !model)
        return;
    blow(object(TUFTS), at, d->radius + 15.0f, NO_CHILD);
    blow(object(STONES), at, d->radius + 50.0f, HIDDEN);
}

// Un nœud à la fois : ceux qui sont hors de l'écran ne sont pas envoyés (docs/dc/283).
static void draw_nodes(CnkObject *root, CnkModel *shape) {
    for (CnkObject *c = root->child; c; c = c->sibling) {
        if (c->evalflags & (shape ? NO_CHILD : HIDDEN))
            continue;
        CnkModel *m = shape ? shape : c->model;
        if (m) {
            Vec3f p = c->pos;
            if (!shape) {                                // dalles : ni rotation ni échelle
                p.x += m->center.x;
                p.y += m->center.y;
                p.z += m->center.z;
            }
            if (!ext169_in_view(&p, shape ? m->radius * 2.0f : m->radius))
                continue;
        }
        CnkObject *next = c->sibling;
        c->sibling = 0;
        njCnkSimpleDrawObject(c);
        c->sibling = next;
    }
}
static void ground_render(Obj172 *o) {
    if (!model || any_player_in_photon_chain())
        return;
    njSetTexture(model->entry[0].texlist);
    draw_nodes(object(TUFTS), object(GRASS)->model);
    draw_nodes(object(STONES), 0);
}
static void *ground_dtor(Obj172 *o, short del) {
    if (o) {
        ground = 0;
        free_object(o, del);
    }
    return o;
}

// ---- piliers ------------------------------------------------------------------------------------
static Pillar172 *drawn;
static long node;

static void smoke_callback(void) {                       // après chaque nœud ; le premier est la racine
    static Vec3f zero;
    Vec3f at;
    long i = node++ - 1;
    if (i < 0 || i >= drawn->pieces)
        return;
    camera_view_calc_point(&zero, &at);
    for (long k = 0; k < 2; k++)
        if (drawn->smoke[k][i])
            TParticleCtrl_set_position(drawn->smoke[k][i], &at);
}
static void smoke_stop(Pillar172 *p) {
    for (long k = 0; k < 2; k++)
        for (long i = 0; i < PIECES; i++) {
            drop(p->smoke[k][i]);
            p->smoke[k][i] = 0;
        }
}

static void pillar_fall(Pillar172 *p) {
    if (p && p->state == 0) {
        snd_play_se_at_pos(SE_FALL, 0, 0, 0);
        p->state = 1;
    }
}
void ext172_pillar_run_task(Pillar172 *p) {
    long i, k;
    if (p->state == 1) {
        if (!p->pieces) {
            for (CnkObject *c = p->top->child; c && p->pieces < PIECES; c = c->sibling)
                p->pieces++;
            for (i = 0; i < p->pieces; i++)
                for (k = 0; k < 2; k++)
                    p->smoke[k][i] = particle(&hidden, P_SMOKE + k, 0);
        }
        p->frame += p->speed;
        float last = (float)(p->top_motion->nb_frame - 1);
        if (p->frame >= last) {
            p->frame = last;
            p->state = 2;
        }
    } else if (p->state == 2) {                          // les fumées déjà émises finissent loin des débris
        for (i = 0; i < p->pieces; i++)
            for (k = 0; k < 2; k++)
                if (p->smoke[k][i])
                    TParticleCtrl_set_position(p->smoke[k][i], &hidden);
        if (p->wait++ > 30) {
            smoke_stop(p);
            p->state = 3;
        }
    }
}
static void pillar_render(Pillar172 *p) {
    if (!model || any_player_in_photon_chain())
        return;
    // pendant la chute, le dessin place aussi les fumées
    if (p->state != 1 && !ext169_in_view(&p->pos, PILLAR_RADIUS))
        return;
    njSetTexture(model->entry[0].texlist);
    njPushMatrixEx();
    njTranslateEx(&p->pos);
    if (p->state != 3) {
        if (p->state == 1) {
            drawn = p;
            node = 0;
            njCnkSetMotionCallback(smoke_callback);
        }
        njCnkSimpleDrawMotion(p->top, p->top_motion, p->frame);
        njCnkSetMotionCallback(0);
    }
    njCnkSimpleDrawMotion(p->base, p->base_motion, p->frame);
    njPopMatrixEx();
}
static void *pillar_dtor(Pillar172 *p, short del) {
    if (p) {
        pillars[p->slot] = 0;
        smoke_stop(p);
        free_object(p, del);
    }
    return p;
}
static void pillar_create(long slot, Vec3f *at, long demo) {
    Pillar172 *p = (Pillar172 *)new_object(sizeof(Pillar172), tl_02, pillar_vt, pillar_name);
    if (!p)
        return;
    pillars[slot] = p;
    p->slot = slot;
    p->pos = *at;
    p->speed = demo ? 0.5f : 1.0f;
    p->top = object(demo ? DEMO_TOP : TOP);
    p->base = object(demo ? DEMO_BASE : BASE);
    p->top_motion = model->motion[demo ? 0 : 2].motion;
    p->base_motion = model->motion[demo ? 1 : 3].motion;
}
static void hit_pillars(Vec3f *at, AttackDesc168 *d) {
    float r = d->radius + 50.0f;
    for (long i = 0; i < PILLARS; i++) {
        Pillar172 *p = pillars[i];
        if (p) {
            float dx = at->x - p->pos.x, dz = at->z - p->pos.z;
            if (dx * dx + dz * dz < r * r)
                pillar_fall(p);
        }
    }
}
void ext172_demo_fall(void) { pillar_fall(pillars[PILLARS]); }

// ---- contrôle -----------------------------------------------------------------------------------
static short wind_delay(void) { return (short)((float)rand() * (60.0f / 32768.0f) + 90.0f); }

// La création attend la première image : les placements, donc l'état de la salle, ne sont pas lus avant.
static void build_scene(void) {
    if (is_room_cleared(current_floor, ROOM))
        return;                                          // boss déjà vaincu : l'arène reste nue
    ground = (Obj172 *)new_object(sizeof(Obj172), tl_02, floor_vt, floor_name);
    long i = 0;
    for (CnkObject *c = object(PLACES)->child; c && i < PILLARS; c = c->sibling)
        pillar_create(i++, &c->pos, 0);
    pillar_create(PILLARS, &object(DEMO_TOP)->pos, 1);
    ext168_arena.push = ext172_push;
    ext168_arena.pillars = hit_pillars;
    ext168_arena.pillar_demo = ext172_demo_fall;
}
void ext172_ctrl_run_task(Obj172 *o) {
    if (wind < 0)
        build_scene();
    else if (wind-- > 0)
        return;
    else
        snd_play_se_at_pos(SE_WIND, 0, 0, 0);
    wind = wind_delay();
}
static void *ctrl_dtor(Obj172 *o, short del) {
    if (o) {
        ctrl = 0;
        free_object(o, del);
    }
    return o;
}

static void make_vt(void **vt, void *dtor, void *run, void *render) {
    for (long i = 0; i < 2 + 5; i++)
        vt[i] = TObject_vtable[i];
    vt[2 + 0] = dtor;
    if (run)
        vt[2 + 1] = run;
    if (render)
        vt[2 + 2] = render;
}

void ext172_scene_ready(void);
void ext172_area_init(void) {
    long i;
    model = 0;
    ctrl = ground = 0;
    for (i = 0; i <= PILLARS; i++)
        pillars[i] = 0;
    ext168_arena.push = 0;
    ext168_arena.pillars = 0;
    ext168_arena.pillar_demo = 0;
    ext168_area_init();
    if (ext166_variant() != VAR_BOSS)
        return;
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (!m)
        return;
    m->entry = 0;
    m->motion = 0;
    TBinModel_load_bml(m, 1, &arena_bml, 0, 0, 0);
    model = m;
    ext172_scene_ready();
}

// Fichier absent : arène nue, comme en phase 168.
void ext172_scene_ready(void) {
    if (!model->entry || !model->motion || !object(TUFTS))
        return;
    prepare_tufts(object(GRASS));
    make_vt(ctrl_vt, (void *)ctrl_dtor, (void *)ext172_ctrl_run_task, 0);
    make_vt(floor_vt, (void *)ground_dtor, 0, (void *)ground_render);
    make_vt(pillar_vt, (void *)pillar_dtor, (void *)ext172_pillar_run_task, (void *)pillar_render);
    wind = -1;
    ctrl = (Obj172 *)new_object(sizeof(Obj172), tl_01, ctrl_vt, ctrl_name);
}

void ext172_area_release(void) {
    ext168_arena.push = 0;
    ext168_arena.pillars = 0;
    ext168_arena.pillar_demo = 0;
    drop(ctrl);
    drop(ground);
    for (long i = 0; i <= PILLARS; i++)
        drop(pillars[i]);
    if (model) {
        for (CnkObject *c = model->entry && object(TUFTS) ? object(TUFTS)->child : 0; c; c = c->sibling)
            c->child = 0;                                // l'herbe partagée n'est libérée qu'une fois
        TBinModel_release(model, 1);
        model = 0;
    }
    ext168_area_release();
}

}
