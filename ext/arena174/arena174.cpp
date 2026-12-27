// Phase 174 (docs/dc/289-arene-gol-dragon.md) : arène du Gol Dragon, carte GC map_boss08, variante VAR_GOL de la zone 0x12.
// GC : zone 802992E0, créations 802FDD3C, écrans 8030A938 à 8030A844, colonnes 8035B430 et 8030A224, salle de démo 8036A950.
//
// Écrans du mur (un grand, cinq petits), colonnes hexagonales qui jaillissent du sol sous les chocs du dragon, et décor de la démo
// d'entrée, retiré dès qu'elle finit. Réécriture d'après le comportement lu dans PsoV3.dol ; aucun code GC n'est recopié.
// Écart voulu : sur GC, un écran sur cinq ou plus montre le combat filmé en direct (TObjLiveCamera). Ici, les écrans gardent
// leurs images propres, comme le GC en écran partagé.
// @flags -O4
#include "include/arena174.h"

extern "C" {

struct THeap;
extern THeap *obj_heap;                                  // 8C4EA2E0
extern void *tl_05;                                      // 8C45C998
extern unsigned long current_floor;                      // 8C45C904
extern unsigned long use_ultimate_maps;                  // 8C45C920
extern unsigned long difficulty;                         // 8C480EC0
extern void *demo_camera_models[8];                      // 8C47FBC8, libérés par area_release_demo_camera_models
extern void *TObject_vtable[];                           // 8C26CAA4 (2 + 5 mots)
// @sym 8C45C998 tl_05
// @sym 8C47FBC8 demo_camera_models
// @sym 8C26CAA4 TObject_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);       // 8C122AC8
void THeap_heap_free(THeap *h, void *p);                 // 8C122B3C
void *TObject_ctor(void *o, void *parent);               // 8C0330E4
void *TObject_dtor(void *o, short del);                  // 8C03311C
void *syMalloc_wrap(unsigned long n);                    // 8C011ECC
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
void TBinModel_release(void *m, long a);                 // 8C03DF84
long is_room_cleared(long floor, short room);            // 8C09EB18
long any_player_in_photon_chain(void);                   // 8C1696A4
void *get_enemy_by_id(short id);                         // 8C012A14
long rand(void);                                         // 8C12BD28
void njSetTexture(void *t);                              // 8C38F718
void njPushMatrixEx(void);                               // 8C397DA8
void njPopMatrixEx(void);                                // 8C397C50
void njTranslateEx(Vec3f *v);                            // 8C38F980
void njFadeEnable(void);                                 // 8C39EC04
void njFadeDisable(void);                                // 8C39EBD4
void njCnkSimpleDrawModel(CnkModel *m);                  // 8C3B7642
void njCnkSimpleDrawObject(CnkObject *o);                // 8C3B7656
void njCnkSimpleDrawMotion(CnkObject *o, void *motion, float frame);   // 8C3BAD2A
void cnk_scroll_uv_by_texture_id(void *plist, long du, long dv, unsigned short id);   // 8C0344F0
void cnk_model_set_texture_id(void *plist, unsigned short id);   // 8C0345CC
int snd_load_se_bank_file(const char *name);             // 8C05FBD8
void snd_play_bgm(const char *name);                     // 8C100798
void snd_stop_bgm(void);                                 // 8C100894
void snd_stop_se_streams(void);                          // 8C100998
void area_load_shared_assets(void);                      // 8C122EC8
void area_release_shared_assets(void);                   // 8C122F18
void area_create_common_objects(void);                   // 8C122F68
void call_init_table(const AE174 *t, long bytes);        // 8C013620
void call_release_table(const AE174 *t, long bytes);     // 8C01364C
void lights_setup_from_params(const void *entry);        // 8C0142D8
void area_apply_light_params(void);                      // 8C013FC8
// @sym 8C0330E4 TObject_ctor
// @sym 8C03311C TObject_dtor
// @sym 8C03DF84 TBinModel_release
// @sym 8C09EB18 is_room_cleared
// @sym 8C1696A4 any_player_in_photon_chain
// @sym 8C012A14 get_enemy_by_id
// @sym 8C12BD28 rand
// @sym 8C39EC04 njFadeEnable
// @sym 8C39EBD4 njFadeDisable
// @sym 8C3B7642 njCnkSimpleDrawModel
// @sym 8C3B7656 njCnkSimpleDrawObject
// @sym 8C3BAD2A njCnkSimpleDrawMotion
// @sym 8C0344F0 cnk_scroll_uv_by_texture_id
// @sym 8C0345CC cnk_model_set_texture_id
// @sym 8C100798 snd_play_bgm
// @sym 8C100894 snd_stop_bgm
// @sym 8C100998 snd_stop_se_streams
// @sym 8C122F18 area_release_shared_assets
// @sym 8C013620 call_init_table
// @sym 8C01364C call_release_table

// chargeurs DC communs aux boss, les mêmes que dans zone168.cpp
void enemy_common_load_assets(void);                     // 8C1083A0
void enemy_common_release_assets(void);                  // 8C1083EC
void attack_probe_create(void);                          // 8C059EB8
void attack_probe_release168(void);                      // 8C059EF8
void enemy_lookat_camera_init(void);                     // 8C0871E0
void enemy_lookat_camera_release168(void);               // 8C087448
void TObjComputer_load_assets(void);                      // 8C086184
// @sym 8C086184 TObjComputer_load_assets
void TObjComputer_release_assets(void);                   // 8C0861E0
// @sym 8C0861E0 TObjComputer_release_assets
void obj_warp_load_assets(void);                         // 8C0888CC
void obj_warp_release_assets168(void);                   // 8C08892C
// @sym 8C1083A0 enemy_common_load_assets
// @sym 8C1083EC enemy_common_release_assets
// @sym 8C059EB8 attack_probe_create
// @sym 8C059EF8 attack_probe_release168
// @sym 8C0871E0 enemy_lookat_camera_init
// @sym 8C087448 enemy_lookat_camera_release168
// @sym 8C0888CC obj_warp_load_assets
// @sym 8C08892C obj_warp_release_assets168

void ext173_area_init(void);
void ext173_area_release(void);
long ext166_variant(void);
extern const unsigned long *const ext152_light;
extern DemoEntry174 ext173_demo_entries[3];

#define VAR_GOL 8
#define ROOM 1
#define PILLAR_RADIUS 25.0f
#define PILLAR_LIMIT 373.0f         // au-delà, la colonne sortirait du sol (rayon 390)

enum { SMALL, BIG, PILLAR, DEMO_ROOM, MODELS };
static const char *const model_names[MODELS] = {
    "fe_obj_monitor_sho.nj", "fe_obj_monitor_dai.nj", "fe_obj_gol_hasira5m.nj", "fe_obj_cyl_soto.nj",
};
static const char *const motion_names[1] = { "fe_obj_gol_hasira5m.njm" };
static const BmlDesc174 arena_bml = { "zone174_arena.bml", model_names, motion_names, MODELS, 1 };

// Anneaux de colonnes, en cases de la trame hexagonale (x, z) autour du point frappé ; un anneau tous les cinq pas.
static const signed char ring[][2] = {
    { 0, 0 },
    { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 1, 1 }, { -1, 1 },
    { 0, 2 }, { 0, -2 }, { 1, -1 }, { -1, -1 }, { 1, 2 }, { -1, 2 }, { 2, -1 }, { -2, -1 }, { 2, 0 }, { -2, 0 }, { 2, 1 }, { -2, 1 },
    { 0, 3 }, { 0, -3 }, { 1, -2 }, { -1, -2 }, { 1, 3 }, { -1, 3 }, { 2, 2 }, { -2, 2 }, { 2, -2 }, { -2, -2 }, { 3, -1 }, { -3, -1 },
    { 3, 0 }, { -3, 0 }, { 3, 1 }, { -3, 1 }, { 3, 2 }, { -3, 2 },
};
static const signed char ring_end[4] = { 1, 7, 19, 37 };

extern BinModel *ext174_arena_model;
BinModel *ext174_arena_model;
#define arena ext174_arena_model
static void *object_vt[4][2 + 5];
enum { VT_MONITOR, VT_PILLAR, VT_RING, VT_DEMO };
static const char monitor_name[] = "TObjLiveMonitor";
static const char pillar_name[] = "TObjBoss8Piller";
static const char ring_name[] = "TObjBoss8PillerCtrl";
static const char demo_name[] = "TObjBoss8DemoRoom";

static float random1(void) { return (float)rand() * (1.0f / 32768.0f); }
static void drop(Obj174 *o) { o->flags |= 1; }

static void *object_dtor(Obj174 *o, short del) {
    if (o) {
        TObject_dtor(o, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, o);
    }
    return o;
}
static void *new_object(long size, long kind, const char *name) {
    char *c = (char *)THeap_heap_alloc(obj_heap, size);
    if (!c)
        return 0;
    for (long i = 0; i < size; i++)
        c[i] = 0;
    Obj174 *o = (Obj174 *)c;
    TObject_ctor(o, tl_05);
    o->vt = object_vt[kind];
    o->name = name;
    o->size = size;
    return o;
}

// ---- écrans -------------------------------------------------------------------------------------
void ext174_monitor_run_task(Monitor174 *m) {
    if (--m->timer > 0)
        return;
    m->image = (long)(random1() * 3.0f) + 1;
    m->timer = (long)(random1() * 300.0f) + 300;
}
long ext174_monitor_texture(Monitor174 *m) {
    switch (m->image) {
    case 1:
        return 2 - (m->timer / 3) % 3;
    case 2:
        return 5 - (m->timer / 90) % 3;
    default:
        return 10 - (m->timer / 3) % 5;
    }
}
static void monitor_render(Monitor174 *m) {
    if (!arena)
        return;
    CnkModel *c = m->object->model;
    cnk_model_set_texture_id(c->plist, ext174_monitor_texture(m));
    njSetTexture(arena->entry[SMALL].texlist);
    njPushMatrixEx();
    njCnkSimpleDrawModel(c);                             // les nœuds n'ont ni position ni rotation
    njPopMatrixEx();
}
static void monitor_create(CnkObject *o) {
    if (!o || !o->model)
        return;
    Monitor174 *m = (Monitor174 *)new_object(sizeof(Monitor174), VT_MONITOR, monitor_name);
    if (m) {
        m->object = o;
        ext174_monitor_run_task(m);
    }
}

// ---- colonnes -----------------------------------------------------------------------------------
void ext174_pillar_run_task(Pillar174 *p) {
    if (!arena) {
        drop(&p->o);
        return;
    }
    p->frame += 1.0f;
    void *e = get_enemy_by_id(p->id);
    if (e)
        ext174_dragon_pillar_strike(e, &p->pos, PILLAR_RADIUS);
    float last = (float)(arena->motion[0].motion->nb_frame - 1);
    if (p->frame >= last) {
        p->frame = last;
        drop(&p->o);
    }
}
static void pillar_render(Pillar174 *p) {
    if (!arena || any_player_in_photon_chain())
        return;
    njSetTexture(arena->entry[PILLAR].texlist);
    njPushMatrixEx();
    njTranslateEx(&p->pos);
    njCnkSimpleDrawMotion(arena->entry[PILLAR].object, arena->motion[0].motion, p->frame);
    njPopMatrixEx();
}
long ext174_ring_points(const Vec3f *center, long n, Vec3f *out) {   // points de l'anneau n restés sur le sol
    long count = 0;
    for (long i = n ? ring_end[n - 1] : 0; i < ring_end[n]; i++) {
        Vec3f at = *center;
        at.x += (float)ring[i][0] * 37.5f;
        at.z += (float)ring[i][1] * 43.3f;
        if (ring[i][0] & 1)
            at.z -= 21.65f;
        if (at.x * at.x + at.z * at.z <= PILLAR_LIMIT * PILLAR_LIMIT)
            out[count++] = at;
    }
    return count;
}
void ext174_ring_run_task(Ring174 *r) {
    Vec3f at[18];
    if (r->step % 5 == 0 && r->step <= 15) {
        long count = ext174_ring_points(&r->pos, r->step / 5, at);
        for (long i = 0; i < count; i++) {
            Pillar174 *p = (Pillar174 *)new_object(sizeof(Pillar174), VT_PILLAR, pillar_name);
            if (p) {
                p->pos = at[i];
                p->frame = random1() * 3.0f;
                p->id = r->id;
            }
        }
    }
    if (++r->step > 15)
        drop(&r->o);
}
static void nothing(Obj174 *o) {}
void ext174_arena_pillar_hit(Vec3f *pos, float radius, unsigned short id) {
    if (!arena)
        return;
    Ring174 *r = (Ring174 *)new_object(sizeof(Ring174), VT_RING, ring_name);
    if (r) {
        r->pos.x = pos->x;
        r->pos.z = pos->z;
        r->id = id;
    }
}

// ---- décor de la démo d'entrée ------------------------------------------------------------------
void ext174_demo_run_task(Obj174 *o) {
    if (!arena) {
        drop(o);
        return;
    }
    CnkObject *c = arena->entry[DEMO_ROOM].object->child;
    cnk_scroll_uv_by_texture_id(c->model->plist, 0, 1, 3);
    cnk_scroll_uv_by_texture_id(c->sibling->model->plist, 0, 0x14, 1);
    if (ext174_dragon_intro_over())
        drop(o);
}
static void demo_render(Obj174 *o) {
    if (!arena)
        return;
    njSetTexture(arena->entry[DEMO_ROOM].texlist);
    njFadeDisable();
    njPushMatrixEx();
    njCnkSimpleDrawObject(arena->entry[DEMO_ROOM].object);
    njPopMatrixEx();
    njFadeEnable();
}

static void make_vt(void) {
    static void *const run[4] = { (void *)ext174_monitor_run_task, (void *)ext174_pillar_run_task, (void *)ext174_ring_run_task,
                                  (void *)ext174_demo_run_task };
    static void *const draw[4] = { (void *)monitor_render, (void *)pillar_render, (void *)nothing, (void *)demo_render };
    for (long k = 0; k < 4; k++) {
        for (long i = 0; i < 2 + 5; i++)
            object_vt[k][i] = TObject_vtable[i];
        object_vt[k][2 + 0] = (void *)object_dtor;
        object_vt[k][2 + 1] = run[k];
        object_vt[k][2 + 2] = draw[k];
    }
}
void ext174_arena_create(void) {
    make_vt();
    if (!arena)
        return;
    monitor_create(arena->entry[BIG].object);
    for (CnkObject *o = arena->entry[SMALL].object->child; o; o = o->sibling)
        monitor_create(o);
    if (!is_room_cleared(current_floor, ROOM))
        new_object(sizeof(Obj174), VT_DEMO, demo_name);
}

// ---- zone ---------------------------------------------------------------------------------------
static const AE174 boss_assets[6] = {
    { obj_warp_load_assets, obj_warp_release_assets168 },
    { enemy_common_load_assets, enemy_common_release_assets },
    { attack_probe_create, attack_probe_release168 },
    { ext174_dragon_load_assets, ext174_dragon_release_assets },
    { enemy_lookat_camera_init, enemy_lookat_camera_release168 },
    { TObjComputer_load_assets, TObjComputer_release_assets },     // terminal des quêtes du Labo (phase 379)
};
static const char *const op_motions[] = { "bo08opcam.njm" };
static const char *const en_motions[] = { "bo08encam.njm" };
static const BmlDesc174 op_cam = { "zone174_opcam.bml", 0, op_motions, 0, 1 };
static const BmlDesc174 en_cam = { "zone174_encam.bml", 0, en_motions, 0, 1 };
// Caméras GC du Gol Dragon (80488F60) : entrée absolue, mort relative au boss.
static const DemoEntry174 gol_demo[3] = { { &op_cam, 0x0C }, { &op_cam, 0x0C }, { &en_cam, 0x48 } };
extern DemoEntry174 ext174_demo_entries[3];
DemoEntry174 ext174_demo_entries[3];
static long boss_on;

static void demo_load(long i) {
    void *m = syMalloc_wrap(0x440);
    if (m)
        TBinModel_load_bml(m, 1, ext174_demo_entries[i].files, 0, 0, 0);
    demo_camera_models[i] = m;
}
static void arena_load(void) {
    arena = 0;
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (!m)
        return;
    m->entry = 0;
    m->motion = 0;
    TBinModel_load_bml(m, 1, &arena_bml, 0, 0, 0);
    if (!m->entry || !m->motion || !m->entry[DEMO_ROOM].object || !m->motion[0].motion) {   // fichier absent
        TBinModel_release(m, 1);
        return;
    }
    arena = m;
}
void ext174_area_init(void) {
    long i;
    boss_on = ext166_variant() == VAR_GOL;
    if (!boss_on) {
        ext173_area_init();
        for (i = 0; i < 3; i++)
            ext174_demo_entries[i] = ext173_demo_entries[i];
        return;
    }
    for (i = 0; i < 3; i++)
        ext174_demo_entries[i] = gol_demo[i];
    arena_load();
    snd_load_se_bank_file("se_boss08.mlt");
    area_load_shared_assets();
    demo_load(1);
    demo_load(2);
    call_init_table(boss_assets, sizeof(boss_assets));
    if (ext152_light)
        lights_setup_from_params(ext152_light + 34 * VAR_GOL + ((use_ultimate_maps || difficulty == 3) ? 17 : 0));
    else
        area_apply_light_params();
    area_create_common_objects();
    ext174_arena_create();
    snd_play_bgm("dragon2.adx");
}
void ext174_area_release(void) {
    if (!boss_on) {
        ext173_area_release();
        return;
    }
    boss_on = 0;
    snd_stop_bgm();
    snd_stop_se_streams();
    call_release_table(boss_assets, sizeof(boss_assets));
    if (arena) {
        TBinModel_release(arena, 1);
        arena = 0;
    }
    area_release_shared_assets();
}

}
