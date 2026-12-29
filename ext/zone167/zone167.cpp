// Phase 167 (docs/dc/279-jungle-est-cote.md) : Jungle Est et Côte.
//
//   - ennemis chargés selon la carte : Gibbles sur la Montagne seulement, Mericarol dans la Jungle Est seulement,
//     Gi Gue et bois flotté sur la Côte seulement ; en quête, aussi là où l'étage en place (phase 381). Chaque paire retient ce qu'elle a chargé ;
//   - 0x0213 bois flotté (GC TOJungleDesign) : décor fixe, trois tailles (param4), une sphère de collision.
//     Réécriture d'après le comportement lu dans PsoV3.dol ; sœur DC TODecorBase (8C2735A0), comme l'herbe (phase 165).
// @flags -O4

extern "C" {

struct Vec3f { float x, y, z; };
struct NjObject;
struct BmlEntry { long flags, f_0004; NjObject *object; void *texlist; };
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; void *motion; };
struct BmlDesc167 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
struct Sphere167 { float x, y, z, radius, height; long shape; unsigned long flags; long f_001C[4]; };   // 0x2C

struct THeap;
extern THeap *obj_heap;                                  // 8C4EA2E0
extern void *tl_05;                                      // 8C45C998
extern void *TODecorBase_vtable[];                       // 8C2735A0
// @sym 8C45C998 tl_05
// @sym 8C2735A0 TODecorBase_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);       // 8C122AC8
void THeap_heap_free(THeap *h, void *p);                 // 8C122B3C
void *syMalloc_wrap(unsigned long n);                    // 8C011ECC
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
void TBinModel_release(void *m, long a);                 // 8C03DF84
void *TODecorBase_ctor(void *o, void *parent);           // 8C0EEC38
void *TODecorBase_dtor(void *o, short del);              // 8C0EECC8
void entity_alloc_collision_spheres(void *e, Sphere167 *s, long n);   // 8C0523F4
void entity_free_collision_spheres(void *e);             // 8C052480
void entity_update_collision_spheres(void *e);           // 8C053FCC
void entity_register(void *e);                           // 8C054290
unsigned short entity_list_remove(void *e);              // 8C0542B0
void njSetTexture(void *t);                              // 8C38F718
void njPushMatrixEx(void);                               // 8C397DA8
void njPopMatrixEx(void);                                // 8C397C50
void njTranslateEx(Vec3f *v);                            // 8C38F980
void njRotateY(void *m, long a);                         // 8C38AED0
void njCnkSimpleDrawObject(NjObject *o);                 // 8C3B7656
// @sym 8C0EEC38 TODecorBase_ctor
// @sym 8C0EECC8 TODecorBase_dtor
// @sym 8C0542B0 entity_list_remove
// @sym 8C38AED0 njRotateY
// @sym 8C3B7656 njCnkSimpleDrawObject

long ext166_variant(void);       // copie de zone152.cpp : 0, 1 Montagne, 2 Jungle Nord, 3 Centre de contrôle, puis :
#define VAR_EAST 4
#define VAR_COAST 5
#define VAR_NIGHT_COAST 27       // Côte de nuit (phase 249) : mêmes ressources que la Côte

// ---- bois flotté ------------------------------------------------------------------------------------------
struct Wood167 {                 // TObject + TObjBase, comme Obj165
    const char *name;                // +0x000
    char _pad_0004[0x18 - 0x04];
    void **vt;                       // +0x018
    unsigned short f_001C;
    unsigned short size;             // +0x01E
    char _pad_0020[0x3C - 0x20];
    Vec3f pos;                       // +0x03C
    char _pad_0048[0x64 - 0x48];
    long angle_y;                    // +0x064
    char _pad_0068[0x88 - 0x68];
    long param4;                     // +0x088
    char _pad_008C[0x104 - 0x8C];
    long kind;                       // +0x104
};
typedef void (*FnRec167)(void *, void *);
typedef long (*FnView167)(void *, float, float);
#define VT167(o, n) ((o)->vt[2 + (n)])

static const char *const wood_m[] = { "fe_obj_ryuuboku_01.nj", "fe_obj_ryuuboku_02.nj", "fe_obj_ryuuboku_03.nj" };
// @bml163 bm_obj_jungle_tree.bml zone167_wood.bml
static const BmlDesc167 wood_bml = { "zone167_wood.bml", wood_m, 0, 3, 0 };
// rayons et hauteur du GC ; drapeaux d'un obstacle DC (porte de la phase 163)
static Sphere167 wood_sphere[3] = {
    { 0.0f, 0.0f, 0.0f, 20.0f, 3.0f, 1, 0x20003 },
    { 0.0f, 0.0f, 0.0f, 10.0f, 3.0f, 1, 0x20003 },
    { 0.0f, 0.0f, 0.0f, 5.0f, 3.0f, 1, 0x20003 },
};
#define DECOR_SLOTS 16
static BinModel *wood_model;
static void *wood_vt[2 + DECOR_SLOTS];

static void *wood_dtor(Wood167 *e, short del) {
    if (e) {
        e->vt = wood_vt;
        entity_list_remove(e);
        entity_free_collision_spheres(e);
        TODecorBase_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

static void wood_render(Wood167 *e) {
    if (((FnView167)VT167(e, 11))(e, 400.0f, 40.0f) != 1 || wood_model == 0)
        return;
    njSetTexture(wood_model->entry[0].texlist);
    njPushMatrixEx();
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    njCnkSimpleDrawObject(wood_model->entry[e->kind].object);
    njPopMatrixEx();
}

void *ext167_wood_create(void *rec) {
    Wood167 *e = wood_model ? (Wood167 *)THeap_heap_alloc(obj_heap, sizeof(Wood167)) : 0;
    if (e == 0)
        return 0;
    TODecorBase_ctor(e, tl_05);
    e->vt = wood_vt;
    e->name = "TOJungleDesign";
    e->size = sizeof(Wood167);
    ((FnRec167)VT167(e, 6))(e, rec);
    e->kind = e->param4 < 0 ? 0 : e->param4 > 2 ? 2 : e->param4;
    entity_alloc_collision_spheres(e, &wood_sphere[e->kind], 1);
    entity_update_collision_spheres(e);
    entity_register(e);
    return e;
}

static void wood_load(void) {
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    wood_model = 0;
    if (m == 0)
        return;
    TBinModel_load_bml(m, 1, &wood_bml, 0, 0, 0);
    if (m->entry && m->entry[0].object && m->entry[1].object && m->entry[2].object)
        wood_model = m;
    else
        TBinModel_release(m, 1);
    for (long i = 0; i < 2 + DECOR_SLOTS; i++)
        wood_vt[i] = TODecorBase_vtable[i];
    wood_vt[2 + 0] = (void *)wood_dtor;
    wood_vt[2 + 2] = (void *)wood_render;
}

// ---- ressources selon la carte ----------------------------------------------------------------------------
void ext154a_gibbles_load_assets(void);
void ext154a_gibbles_release_assets(void);
void ext167a_gigue_load_assets(void);
void ext167a_gigue_release_assets(void);
void ext167b_mericarol_load_assets(void);
void ext167b_mericarol_release_assets(void);

static long gibbles_on, mericarol_on, coast_on, gigue_on;

// Phase 381 (docs/dc/608 §4) : une quête place ces espèces ailleurs (CCA, Jungle Nord). Sans modèle, la création rend 0 sans rien
// dire, et une quête qui compte tous ses monstres ne finit pas. En quête, on charge donc aussi ce que les placements de l'étage
// emploient (même lecture que ext197_keep). Jeu libre : rien ne change.
struct EnemySet167 { unsigned short type; char _pad[0x46]; };
extern EnemySet167 *map_enemy_sets;                      // 8C47F754
extern unsigned long map_enemy_set_counts[18];           // 8C47F7A0
extern long quest_floor_maps_active;                     // 8C527F44
extern unsigned long current_floor;                      // 8C45C904
// @sym 8C47F754 map_enemy_sets
// @sym 8C47F7A0 map_enemy_set_counts
// @sym 8C527F44 quest_floor_maps_active
// @sym 8C45C904 current_floor
#define QUEST_EP2 2

long ext167_quest_uses(unsigned long type) {
    if (quest_floor_maps_active != QUEST_EP2 || map_enemy_sets == 0 || current_floor >= 18)
        return 0;
    EnemySet167 *s = map_enemy_sets;
    for (unsigned long f = 0; f < current_floor; f++)
        s += map_enemy_set_counts[f];
    for (unsigned long n = map_enemy_set_counts[current_floor]; n; n--, s++)
        if (s->type == type)
            return 1;
    return 0;
}

void ext167_gibbles_load_assets(void) {
    gibbles_on = ext166_variant() < 2 || ext167_quest_uses(0xD8);
    if (gibbles_on)
        ext154a_gibbles_load_assets();
}
void ext167_gibbles_release_assets(void) {
    if (gibbles_on)
        ext154a_gibbles_release_assets();
    gibbles_on = 0;
}
void ext167_mericarol_load_assets(void) {
    mericarol_on = ext166_variant() == VAR_EAST || ext167_quest_uses(0xD6);
    if (mericarol_on)
        ext167b_mericarol_load_assets();
}
void ext167_mericarol_release_assets(void) {
    if (mericarol_on)
        ext167b_mericarol_release_assets();
    mericarol_on = 0;
}
void ext167_coast_load_assets(void) {
    coast_on = ext166_variant() == VAR_COAST || ext166_variant() == VAR_NIGHT_COAST;
    gigue_on = coast_on || ext167_quest_uses(0xDA);
    if (gigue_on)
        ext167a_gigue_load_assets();
    if (coast_on)
        wood_load();
}
void ext167_coast_release_assets(void) {
    if (gigue_on)
        ext167a_gigue_release_assets();
    gigue_on = 0;
    if (coast_on) {
        if (wood_model)
            TBinModel_release(wood_model, 1);
        wood_model = 0;
    }
    coast_on = 0;
}

}
