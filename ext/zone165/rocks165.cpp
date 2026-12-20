// Phase 165 (docs/dc/268-montagne-rochers.md) : rochers et herbe de la Montagne GC sur le DC.
//
//   0x0206 petit rocher, 0x0207 rocher moyen (GC TORockJungleS01, M01)   sœur DC TORockCaveBrakable (8C2821B4)
//   0x0208 grand rocher (GC TORockJungleL01)                             sœur DC TORockCave (8C28223C)
//   0x0209 herbe (GC TOGrassJungle)                                      sœur DC TODecorBase (8C2735A0)
//
// Petit et moyen : ils barrent un passage et se brisent quand l'interrupteur param4 est posé (fin d'une vague).
// Le grand ne bouge jamais. Chacun a une boîte de collision TObjMapCsn de 32 x 20 x 12.
// Réécriture d'après le comportement lu dans PsoV3.dol ; aucun code GC n'est recopié. TORockCaveBrakable::run_task
// (8C1CE65C) n'est pas réutilisable : elle prend ses éclats dans le modèle des Grottes, absent ici.
// Non repris : le fondu des rochers placés contre la caméra.
// @flags -O4

extern "C" {

struct Vec3f { float x, y, z; };
struct CnkModel { long *vlist; short *plist; Vec3f center; float r; };
struct NjObject { unsigned long evalflags; CnkModel *model; };
struct BmlEntry { long flags, f_0004; NjObject *object; void *texlist; };
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; void *motion; };
struct BmlDesc165 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
struct Sphere165 { float x, y, z, radius, height; long shape; unsigned long flags; long f_001C[4]; };   // 0x2C
struct Chip165 {                     // paramètres de TObjChip (0x4C octets)
    float spread_x, launch_y, spread_z;
    Vec3f start, size;
    long spin[3], count, life;
    float ground_y, f_003C;
    NjObject *object;
    void *texlist;
    long flags;
};

struct THeap;
extern THeap *obj_heap;                                  // 8C4EA2E0
extern void *tl_05;                                      // 8C45C998
extern void *TODecorBase_vtable[];                       // 8C2735A0
extern void *TORockCave_vtable[];                        // 8C28223C
// @sym 8C45C998 tl_05
// @sym 8C2735A0 TODecorBase_vtable
// @sym 8C28223C TORockCave_vtable
struct CsnCtrl165 { char _pad_0000[0x20]; void *entries[0x200]; };
extern CsnCtrl165 *map_csn_ctrl;                         // 8C4ED0E0
// @sym 8C4ED0E0 map_csn_ctrl

void *THeap_heap_alloc(THeap *h, unsigned long n);       // 8C122AC8
void THeap_heap_free(THeap *h, void *p);                 // 8C122B3C
void *syMalloc_wrap(unsigned long n);                    // 8C011ECC
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
void TBinModel_release(void *m, long a);                 // 8C03DF84
void *TODecorBase_ctor(void *o, void *parent);           // 8C0EEC38
void *TODecorBase_dtor(void *o, short del);              // 8C0EECC8
void *TObjColli_ctor165(void *o, void *parent);          // 8C052214
void *TObjMapCsn_create(void *rec);                      // 8C1A1968
void *TObjChip_ctor(void *o, void *parent, Chip165 *p);  // 8C0880F0
void entity_alloc_collision_spheres(void *e, Sphere165 *s, long n);   // 8C0523F4
void entity_free_collision_spheres(void *e);             // 8C052480
void entity_update_collision_spheres(void *e);           // 8C053FCC
void entity_register(void *e);                           // 8C054290
unsigned short entity_list_remove(void *e);              // 8C0542B0
void entity_mark_set_entry_cleared(void *e);             // 8C09EA18
unsigned char switch_flag_is_set_current_floor(unsigned short id);   // 8C03D3C4
void snd_play_se_at_pos(long se, Vec3f *pos, long a, long b);   // 8C05FF54
void njSetTexture(void *t);                              // 8C38F718
void njPushMatrixEx(void);                               // 8C397DA8
void njPopMatrixEx(void);                                // 8C397C50
void njTranslateEx(Vec3f *v);                            // 8C38F980
void njRotateY(void *m, long a);                         // 8C38AED0
void njCnkSimpleDrawObject(NjObject *o);                 // 8C3B7656
// @sym 8C0EEC38 TODecorBase_ctor
// @sym 8C0EECC8 TODecorBase_dtor
// @sym 8C052214 TObjColli_ctor165
// @sym 8C1A1968 TObjMapCsn_create
// @sym 8C0880F0 TObjChip_ctor
// @sym 8C0542B0 entity_list_remove
// @sym 8C3B7656 njCnkSimpleDrawObject
// @sym 8C38AED0 njRotateY

#define SE_ROCK 0x30075          // GC 0x4BC19, après les cinq sons de la phase 163 (EXTRA_SE)

struct Obj165 {                  // TObject + TObjBase
    const char *name;                // +0x000
    unsigned short flags;            // +0x004
    char _pad_0006[0x18 - 0x06];
    void **vt;                       // +0x018
    unsigned short f_001C;
    unsigned short size;             // +0x01E
    char _pad_0020[0x28 - 0x20];
    void *texlist;                   // +0x028
    char _pad_002C[0x38 - 0x2C];
    NjObject *model;                 // +0x038
    Vec3f pos;                       // +0x03C
    char _pad_0048[0x64 - 0x48];
    long angle_y;                    // +0x064
    char _pad_0068[0x88 - 0x68];
    long param4;                     // +0x088
    char _pad_008C[0xE4 - 0x8C];
};
struct Rock165 : Obj165 {
    float view_far, view_radius;     // +0x0E4, comme TORockCave
    long broken, switch_id;          // +0x0EC, comme TORockCaveBrakable
    long kind;                       // +0x0F4, propres : 0 petit, 1 moyen, 2 grand
    Obj165 *wall;
};
struct Grass165 : Obj165 { char _pad_00E4[0x104 - 0xE4]; long kind; };
struct SetEntry165 { char head[0x24]; float scale[3]; long params[3]; };   // placement + 4, comme le jeu le passe aux fabriques

typedef void (*FnRec165)(void *, void *);
typedef long (*FnView165)(void *, float, float);
#define VT165(o, n) ((o)->vt[2 + (n)])
#define VIEW165(o, d, r) (((FnView165)VT165(o, 11))((o), (d), (r)))

static const char *const rock_m[] = { "fe_objiwa_gc11m.nj", "fe_objiwa_gc11mhahen.nj", "fe_objiwa_gc31m.nj",
                                      "fe_objiwa_gc31mhahen.nj", "fe_objiwa_gc52m.nj" };
static const char *const grass_m[] = { "fe_obj_kusa_hinata.nj", "fe_obj_kusa_kage.nj" };
// @bml163 bm_o_rock_jungle.bml zone165_rock.bml o_rock_jungle_04.GVM
// @bml163 bm_o_grass_jungle.bml zone165_gras.bml o_grass_jungle.gvm
static const BmlDesc165 rock_bml = { "zone165_rock.bml", rock_m, 0, 5, 0 };
static const BmlDesc165 grass_bml = { "zone165_gras.bml", grass_m, 0, 2, 0 };

#define ROCK_SLOTS 15
#define DECOR_SLOTS 16
static BinModel *rock_model, *grass_model;
static void *rock_vt[2 + ROCK_SLOTS], *grass_vt[2 + DECOR_SLOTS];

static BinModel *load165(const BmlDesc165 *d) {
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m == 0)
        return 0;
    TBinModel_load_bml(m, 1, d, 0, 0, 0);
    long ok = m->entry != 0;
    for (long i = 0; ok && i < d->model_count; i++)
        ok = m->entry[i].object != 0;
    if (ok)
        return m;
    TBinModel_release(m, 1);
    return 0;
}

static void release165(BinModel **m) {
    if (*m)
        TBinModel_release(*m, 1);
    *m = 0;
}

static void draw165(Obj165 *e, void *texlist, NjObject *o) {
    njSetTexture(texlist);
    njPushMatrixEx();
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    njCnkSimpleDrawObject(o);
    njPopMatrixEx();
}

// ---- rochers --------------------------------------------------------------------------------------
static Sphere165 rock_sphere[3] = { { 0.0f, 0.0f, 0.0f, 5.0f, 0.0f, 0, 0x20003 },
                                    { 0.0f, 0.0f, 0.0f, 8.0f, 12.0f, 1, 0x20003 },
                                    { 0.0f, 0.0f, 0.0f, 10.0f, 20.0f, 1, 0x20003 } };

// La boîte est un objet à part : à la sortie de la zone elle peut disparaître avant le rocher. Elle est encore là si
// son entrée (+0x30C) est dans la liste de map_csn_ctrl, d'où son destructeur la retire.
void ext165_drop_wall(Rock165 *e) {
    char *want = (char *)e->wall + 0x30C;
    if (e->wall && map_csn_ctrl)
        for (long i = 0; i < 0x200 && map_csn_ctrl->entries[i]; i++)
            if (map_csn_ctrl->entries[i] == want) {
                e->wall->flags |= 1;                   // détruite à la trame suivante
                break;
            }
    e->wall = 0;
}

static void *rock_dtor(Rock165 *e, short del) {
    if (e) {
        e->vt = rock_vt;
        ext165_drop_wall(e);
        entity_list_remove(e);
        entity_free_collision_spheres(e);
        ((void *(*)(void *, short))TORockCave_vtable[2 + 0])(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

void ext165_rock_run_task(Rock165 *e) {
    if (e->broken) {
        entity_mark_set_entry_cleared(e);
        e->flags |= 1;
        return;
    }
    if (e->switch_id < 0 || switch_flag_is_set_current_floor((unsigned short)e->switch_id) != 1)
        return;
    e->broken = 1;
    snd_play_se_at_pos(SE_ROCK, &e->pos, 0, 0);
    Chip165 c = { 0.25f, 0.07f, 0.26f, { 0.0f, 0.0f, 0.0f }, { 5.0f, 7.5f, 5.0f }, { 0x400, 0x100, 0x400 }, 1, 30,
                  0.0f, 0.6f, 0, 0, 14 };
    c.start = e->pos;
    c.ground_y = e->pos.y;
    c.object = rock_model->entry[2 * e->kind + 1].object;
    c.texlist = rock_model->entry[0].texlist;
    void *o = THeap_heap_alloc(obj_heap, 0x78);
    if (o)
        TObjChip_ctor(o, tl_05, &c);
}

static void rock_render(Rock165 *e) {
    if (VIEW165(e, e->view_far, e->view_radius))
        draw165(e, e->texlist, e->model);
}

static void *rock_create(SetEntry165 *rec, long kind) {
    Rock165 *e = rock_model ? (Rock165 *)THeap_heap_alloc(obj_heap, sizeof(Rock165)) : 0;
    if (e == 0)
        return 0;
    TObjColli_ctor165(e, tl_05);
    e->vt = rock_vt;
    e->name = kind == 0 ? "TORockJungleS01" : kind == 1 ? "TORockJungleM01" : "TORockJungleL01";
    e->size = sizeof(Rock165);
    e->kind = kind;
    e->broken = 0;
    ((FnRec165)VT165(e, 6))(e, rec);
    e->switch_id = kind == 2 || e->param4 < 0 || e->param4 > 0xFF ? -1 : e->param4;
    e->model = rock_model->entry[2 * kind].object;
    e->texlist = rock_model->entry[0].texlist;
    e->view_far = 500.0f;
    e->view_radius = e->model->model->r + 50.0f;
    entity_alloc_collision_spheres(e, &rock_sphere[kind], 1);
    entity_update_collision_spheres(e);
    entity_register(e);
    SetEntry165 wall = *rec;
    wall.scale[0] = 32.0f;
    wall.scale[1] = 20.0f;
    wall.scale[2] = 12.0f;
    wall.params[0] = 1;                                // sorte de mur ordinaire (GC : n° d'interrupteur borné à 1)
    e->wall = (Obj165 *)TObjMapCsn_create(&wall);
    return e;
}

void *ext165_rock_s_create(SetEntry165 *rec) { return rock_create(rec, 0); }
void *ext165_rock_m_create(SetEntry165 *rec) { return rock_create(rec, 1); }
void *ext165_rock_l_create(SetEntry165 *rec) { return rock_create(rec, 2); }

void ext165_rock_load_assets(void) {
    rock_model = load165(&rock_bml);
    for (long i = 0; i < 2 + ROCK_SLOTS; i++)
        rock_vt[i] = TORockCave_vtable[i];
    rock_vt[2 + 0] = (void *)rock_dtor;
    rock_vt[2 + 1] = (void *)ext165_rock_run_task;
    rock_vt[2 + 2] = (void *)rock_render;
}
void ext165_rock_release_assets(void) { release165(&rock_model); }

// ---- herbe : param4 = 0 au soleil, 1 à l'ombre -----------------------------------------------------------
static void *grass_dtor(Grass165 *e, short del) {
    if (e) {
        e->vt = grass_vt;
        TODecorBase_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

static void grass_render(Grass165 *e) {
    if (VIEW165(e, 400.0f, 20.0f))
        draw165(e, grass_model->entry[0].texlist, grass_model->entry[e->kind].object);
}

void *ext165_grass_create(void *rec) {
    Grass165 *e = grass_model ? (Grass165 *)THeap_heap_alloc(obj_heap, sizeof(Grass165)) : 0;
    if (e == 0)
        return 0;
    TODecorBase_ctor(e, tl_05);
    e->vt = grass_vt;
    e->name = "TOGrassJungle";
    e->size = sizeof(Grass165);
    ((FnRec165)VT165(e, 6))(e, rec);
    e->kind = e->param4 > 0;
    return e;
}

void ext165_grass_load_assets(void) {
    grass_model = load165(&grass_bml);
    for (long i = 0; i < 2 + DECOR_SLOTS; i++)
        grass_vt[i] = TODecorBase_vtable[i];
    grass_vt[2 + 0] = (void *)grass_dtor;
    grass_vt[2 + 2] = (void *)grass_render;
}
void ext165_grass_release_assets(void) { release165(&grass_model); }

// ---- ressources des objets de la zone : celles de la phase 163 (objects163.cpp), puis les deux d'ici --------------
void ext163_door_load_assets(void);
void ext163_door_release_assets(void);
void ext163_key_load_assets(void);
void ext163_key_release_assets(void);
void ext163_trap_load_assets(void);
void ext163_trap_release_assets(void);
void ext163_saw_load_assets(void);
void ext163_saw_release_assets(void);
void ext163_box_load_assets(void);
void ext163_box_release_assets(void);
void ext163_nest_load_assets(void);
void ext163_nest_release_assets(void);
struct AE165 { unsigned long load; unsigned long release; };
#define OBJ_ASSETS_TEMPLE 20    // paires recopiées de 8C2F8C00 (area_object_asset_lists[0x11]), relues par zone163.py
AE165 ext165_object_assets[OBJ_ASSETS_TEMPLE + 11] = {
    { 0x8C0FD258, 0x8C0FD29C },                  // TOMine
    { 0x8C256B90, 0x8C256C0C },                  // TODoorVS2Door01
    { 0x8C2574DC, 0x8C257520 },                  // TOVS2
    { 0x8C080D74, 0x8C080DD4 },                  // TObjLazerFence
    { 0x8C11DB9C, 0x8C11DBFC },                  // TObjLazerFence4
    { 0x8C113C84, 0x8C113D64 },                  // TLazerFenceSw
    { 0x8C1E42A0, 0x8C1E444C },                  // TOContainerAncient
    { 0x8C0888CC, 0x8C08892C },                  // obj_warp
    { 0x8C1309F0, 0x8C130AA4 },                  // TOKeyGenericSw
    { 0x8C13548C, 0x8C135508 },                  // TOKeyCave01
    { 0x8C162B7C, 0x8C162BF8 },                  // TOKeyMachine01
    { 0x8C11A870, 0x8C11A8B8 },                  // TObjHashiVersus1
    { 0x8C11AA98, 0x8C11AAE0 },                  // TObjHashiVersus2
    { 0x8C261448, 0x8C26144C },                  // switch_item_stub
    { 0x8C261830, 0x8C26189C },                  // TOSymbolchatColli
    { 0x8C263640, 0x8C263644 },                  // dummy_key_cave01_stub
    { 0x8C263DD0, 0x8C263DD4 },                  // switch_attack_stub
    { 0x8C086184, 0x8C0861E0 },                  // TObjComputer
    { 0x8C2664FC, 0x8C266500 },                  // switch_timer_stub
    { 0x8C268D98, 0x8C268DB8 },                  // chat_sensor_data_load
    { 0x8C1A03E4, 0x8C1A0428 },                  // TOHealGeneral
    { 0x8C14D180, 0x8C14D1E8 },                  // TOTrapAncient02 (et 02R)
    { (unsigned long)ext163_door_load_assets, (unsigned long)ext163_door_release_assets },
    { (unsigned long)ext163_key_load_assets, (unsigned long)ext163_key_release_assets },
    { (unsigned long)ext163_trap_load_assets, (unsigned long)ext163_trap_release_assets },
    { (unsigned long)ext163_saw_load_assets, (unsigned long)ext163_saw_release_assets },
    { (unsigned long)ext163_box_load_assets, (unsigned long)ext163_box_release_assets },
    { (unsigned long)ext163_nest_load_assets, (unsigned long)ext163_nest_release_assets },
    { (unsigned long)ext165_rock_load_assets, (unsigned long)ext165_rock_release_assets },
    { (unsigned long)ext165_grass_load_assets, (unsigned long)ext165_grass_release_assets },
    { 0, 0 },
};

}
