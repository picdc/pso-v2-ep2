// Phase 336 (docs/dc/496-portes-fonds-marins.md) : les deux portes à quatre lampes des Fonds marins.
//
//   GC 0x0221 TODoorFourLightSeabed (battants épais) et 0x0222 TODoorFourLightSeabedU (battants fins). Les placements du portage
//   les écrivent toutes deux 0x01AB, la porte du Temple : le type se retrouve par la distance au centre de la salle.
//   Mêmes verrous, mêmes distances et même mouvement que la porte du Temple ; modèles, textures, lampes et son du GC.
// Réécriture d'après le comportement lu dans PsoV3.dol ; aucun code GC n'est recopié.
// @flags -O4

extern "C" {

struct Vec3f { float x, y, z; };
struct NjModel { long *vlist; short *plist; };
struct NjObject { unsigned long flags; NjModel *model; Vec3f pos; char _pad_0014[0x2C - 0x14]; NjObject *child, *sibling; };
struct NjMotion { void *mdata; unsigned long frames; };
struct BmlEntry { long flags, f_0004; NjObject *object; void *texlist; };
struct MotionEntry { long f_0000; NjMotion *motion; };
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
struct BmlDesc336 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
struct Sphere336 { float x, y, z, radius, height; long shape; unsigned long flags; long f_001C[4]; };   // 0x2C
struct Camera336 { char _pad_0000[0x90]; Vec3f eye; };
struct Block336 { long id; Vec3f pos; };

struct THeap;
extern THeap *obj_heap;                                  // 8C4EA2E0
// @sym 8C4EA2E0 obj_heap
extern void *tl_05;                                      // 8C45C998
// @sym 8C45C998 tl_05
extern void *TODoorBase_vtable[];                        // 8C2735E8
// @sym 8C2735E8 TODoorBase_vtable
extern Camera336 *camera_ctrl;                           // 8C47F980
// @sym 8C47F980 camera_ctrl
float njSin(long a);                                     // 8C38BA4C
// @sym 8C38BA4C njSin
float njCos(long a);                                     // 8C399094
// @sym 8C399094 njCos
Block336 *find_map_block_by_id(long id);                 // 8C0329D8
// @sym 8C0329D8 find_map_block_by_id
void cnk_model_set_texture_id(short *plist, long id);    // 8C0345CC
// @sym 8C0345CC cnk_model_set_texture_id
void *THeap_heap_alloc(THeap *h, unsigned long n);       // 8C122AC8
// @sym 8C122AC8 THeap_heap_alloc
void THeap_heap_free(THeap *h, void *p);                 // 8C122B3C
// @sym 8C122B3C THeap_heap_free
void *syMalloc_wrap(unsigned long n);                    // 8C011ECC
// @sym 8C011ECC syMalloc_wrap
void syFree_wrap(void *p);                               // 8C011EC0
// @sym 8C011EC0 syFree_wrap
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
// @sym 8C03D954 TBinModel_load_bml
void TBinModel_release(void *m, long a);                 // 8C03DF84
// @sym 8C03DF84 TBinModel_release
void *LoadPvmFileTls(const char *name);                  // 8C1188F0
// @sym 8C1188F0 LoadPvmFileTls
void njReleaseTexture(void *texlist);                    // 8C38A474
// @sym 8C38A474 njReleaseTexture
void *TODoorBase_ctor(void *o, void *parent);            // 8C0EEF58
// @sym 8C0EEF58 TODoorBase_ctor
void *TODoorBase_dtor(void *o, short del);               // 8C0EEFAC
// @sym 8C0EEFAC TODoorBase_dtor
long any_player_within_dist_sq(void *o, float d);        // 8C0EEE44
// @sym 8C0EEE44 any_player_within_dist_sq
long object_is_in_draw_range(void *o, float d);          // 8C0EEEC8
// @sym 8C0EEEC8 object_is_in_draw_range
void door_play_open_se(void *o);                         // 8C0EF594
// @sym 8C0EF594 door_play_open_se
void entity_alloc_collision_spheres(void *e, Sphere336 *s, long n);   // 8C0523F4
// @sym 8C0523F4 entity_alloc_collision_spheres
void entity_free_collision_spheres(void *e);             // 8C052480
// @sym 8C052480 entity_free_collision_spheres
void entity_update_collision_spheres(void *e);           // 8C053FCC
// @sym 8C053FCC entity_update_collision_spheres
void entity_register(void *e);                           // 8C054290
// @sym 8C054290 entity_register
unsigned short entity_list_remove(void *e);              // 8C0542B0
// @sym 8C0542B0 entity_list_remove
void entity_set_collision_flags(void *e, long i, unsigned long f);     // 8C0545C8
// @sym 8C0545C8 entity_set_collision_flags
void entity_clear_collision_flags(void *e, long i, unsigned long f);   // 8C0545E8
// @sym 8C0545E8 entity_clear_collision_flags
unsigned char switch_flag_is_set_current_floor(unsigned short id);     // 8C03D3C4
// @sym 8C03D3C4 switch_flag_is_set_current_floor
void snd_play_se_at_pos(long se, Vec3f *pos, long a, long b);          // 8C05FF54
// @sym 8C05FF54 snd_play_se_at_pos
void njSetTexture(void *t);                              // 8C38F718
// @sym 8C38F718 njSetTexture
void njPushMatrixEx(void);                               // 8C397DA8
// @sym 8C397DA8 njPushMatrixEx
void njPopMatrixEx(void);                                // 8C397C50
// @sym 8C397C50 njPopMatrixEx
void njTranslateEx(Vec3f *v);                            // 8C38F980
// @sym 8C38F980 njTranslateEx
void njRotateY(void *m, long a);                         // 8C38AED0
// @sym 8C38AED0 njRotateY
void njCnkSimpleDrawModel(void *model);                  // 8C3B7642
// @sym 8C3B7642 njCnkSimpleDrawModel
void njCnkSimpleDrawObject(NjObject *o);                 // 8C3B7656
// @sym 8C3B7656 njCnkSimpleDrawObject
void njCnkSimpleDrawMotion(NjObject *o, void *motion, float frame);   // 8C3BAD2A
// @sym 8C3BAD2A njCnkSimpleDrawMotion
void njFadeDisable(void);                                // 8C39EBD4
// @sym 8C39EBD4 njFadeDisable
void njFadeEnable(void);                                 // 8C39EC04
// @sym 8C39EC04 njFadeEnable

long ext166_variant(void);       // copie de zone152.cpp
extern void *(*ext175_door_create_other)(void *rec);     // zone175.cpp

#define VAR_LOWER 21             // 19, 20 : haut ; 21, 22 : bas ; 28 : haut, carte _02 (phase 339) ; 29 : bas, carte _02 (phase 381)
#define VAR_LAST 22
#define VAR_LOWER_02 29
#define SE_DOOR 0x40028          // GC 0x4004A80C, banque 4 de se_tower.mlt, à l'ouverture et à la fermeture
#define TEX_LAMP 0               // nk_g064_doorligt_r, éteinte
#define TEX_LIT 6                // la même, allumée, ajoutée à la fin de la liste par tools/dc/doors336.py

struct Door336 {                 // TODoorBase (0x10C octets), puis le type
    const char *name;                // +0x000
    char _pad_0004[0x18 - 0x04];
    void **vt;                       // +0x018
    unsigned short f_001C;
    unsigned short size;             // +0x01E
    char _pad_0020[0x2C - 0x20];
    short room;                      // +0x02C
    char _pad_002E[0x3C - 0x2E];
    Vec3f pos;                       // +0x03C
    char _pad_0048[0x64 - 0x48];
    long angle_y;                    // +0x064
    char _pad_0068[0x88 - 0x68];
    long param4, param5, param6;     // +0x088
    char _pad_0094[0xE4 - 0x94];
    long state;                      // +0x0E4 : 0 fermée, 1 s'ouvre, 2 ouverte, 3 se ferme
    float frame, last, speed;        // +0x0E8
    NjMotion *motion;                // +0x0F4
    float cull_distance, cull_radius;    // +0x0F8
    long first, mode;                // +0x100
    unsigned long door_flags;        // +0x108 : bit 0 déverrouillée
    long thin;                       // +0x10C
};
typedef void (*FnRec336)(void *, void *);
typedef long (*FnView336)(void *, float, float);
#define VT336(o, n) ((o)->vt[2 + (n)])
enum { LOCKED = 0, FREE = 1, WHILE_SET = 2, STAYS = 3 };     // +0x104, valeurs de TODoorBase

static const char *const thick_m[] = { "fs_obj_doorx4_atui.nj" };
static const char *const thick_a[] = { "fs_obj_doorx4_atui.njm" };
static const char *const thin_m[] = { "fs_obj_doorx4_u.nj" };
static const char *const thin_a[] = { "fs_obj_doorx4_u.njm" };
static const BmlDesc336 door_bml[2] = { { "zone336_atui.bml", thick_m, thick_a, 1, 1 }, { "zone336_usui.bml", thin_m, thin_a, 1, 1 } };
static Sphere336 door_sphere = { 0.0f, 20.0f, 0.0f, 10.0f, 20.0f, 1, 0x20003 };

#define DOOR_SLOTS 22
#define LAMPS 4
#define NODES 15
// Rangs des lampes dans le modèle, recto puis verso (GC 80465CAC et 80465CE4).
extern const signed char ext336_lamps[2][2 * LAMPS] = { { 2, 4, 9, 11, 3, 5, 10, 12 }, { 2, 4, 7, 9, 3, 5, 8, 10 } };
static BinModel *door_model[2];
static void *door_texture;
static NjObject *lamp_node[2][2 * LAMPS];
#define TREES 4
static NjObject *side_tree[2][TREES];                    // devant (z > 0), derrière, puis les mêmes de loin ; sans les lampes
static void *door_vt[2 + DOOR_SLOTS];

// Écart de la porte au centre de sa salle, sur l'axe le plus long : 40, 125 et 245 pour les fines, 70, 115, 120, 200, 240 et 360
// pour les épaisses (toutes les portes de gsl_set_object.gsl, tests/test_doors336.py). Les salles tournent par quarts de tour.
long ext336_is_thin(float dx, float dz) {
    if (dx < 0.0f)
        dx = -dx;
    if (dz < 0.0f)
        dz = -dz;
    if (dx < dz)
        dx = dz;
    return (dx > 38.0f && dx < 42.0f) || (dx > 123.0f && dx < 127.0f) || (dx > 243.0f && dx < 247.0f);
}

static long lamp_on(Door336 *e, long i) {
    return i >= e->param5 || switch_flag_is_set_current_floor((unsigned short)(e->first + i)) == 1;
}

static void door_update_lock(Door336 *e) {
    if (e->mode == STAYS && (e->door_flags & 1))
        return;
    long open = e->mode == FREE;
    if (e->mode >= WHILE_SET) {
        open = 1;
        for (long i = 0; i < e->param5; i++)
            open &= lamp_on(e, i);
    }
    if (open) {
        door_play_open_se(e);
        e->door_flags |= 1;
    } else
        e->door_flags &= ~1;
}

static void door_update_closed(Door336 *e) {
    if ((e->door_flags & 1) && any_player_within_dist_sq(e, 4900.0f) == 1) {
        e->state = 1;
        entity_set_collision_flags(e, 0, 0x10);
        snd_play_se_at_pos(SE_DOOR, &e->pos, 0, 0);
    }
}

static void door_update_open(Door336 *e) {
    if ((e->door_flags & 1) == 0 || any_player_within_dist_sq(e, 10000.0f) == 0) {
        e->state = 3;
        entity_clear_collision_flags(e, 0, 0x10);
        snd_play_se_at_pos(SE_DOOR, &e->pos, 0, 0);
    }
}

// Porte fermée : seule la face tournée vers la caméra est dessinée. Les deux faces d'une porte épaisse font 888 sommets, et le
// volume rangé par le TA dépassait 0,9 là où plusieurs portes sont en vue. De loin, la face est une image (tools/dc/doors336.py,
// card) sur un octogone ; les lampes restent les vraies.
#define FAR_SQ 62500.0f          // 250 unités

static void door_render(Door336 *e) {
    if (((FnView336)VT336(e, 11))(e, e->cull_distance, e->cull_radius) != 1 || object_is_in_draw_range(e, 30.0f) != 1)
        return;
    long locks = e->state == 0 && e->mode >= WHILE_SET, i;
    float dx = camera_ctrl->eye.x - e->pos.x, dz = camera_ctrl->eye.z - e->pos.z;
    long back = dx * njSin(e->angle_y) + dz * njCos(e->angle_y) < 0.0f;
    NjObject **lamp = lamp_node[e->thin];
    for (i = 0; i < 2 * LAMPS; i++)
        cnk_model_set_texture_id(lamp[i]->model->plist, !locks || (e->door_flags & 1) || lamp_on(e, i & 3) ? TEX_LIT : TEX_LAMP);
    njSetTexture(door_texture);
    njPushMatrixEx();
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    if (e->state != 0)
        njCnkSimpleDrawMotion(door_model[e->thin]->entry[0].object, e->motion, e->frame);
    else {                                               // fermée : lampes à part, sans brouillard si elle a des verrous
        njCnkSimpleDrawObject(side_tree[e->thin][dx * dx + dz * dz > FAR_SQ ? 2 + back : back]);
        if (locks)
            njFadeDisable();
        for (i = 0; i < LAMPS; i++)
            njCnkSimpleDrawModel(lamp[back * LAMPS + i]->model);
        if (locks)
            njFadeEnable();
    }
    njPopMatrixEx();
}

static void *door_dtor(Door336 *e, short del) {
    if (e) {
        e->vt = door_vt;
        entity_list_remove(e);
        entity_free_collision_spheres(e);
        TODoorBase_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

// param4 = premier interrupteur (au-delà de 0x100 : toujours fermée ; négatif : libre), param5 = leur nombre ;
// param6 négatif : reste ouverte une fois ouverte. Comme la porte du Temple (ext/zone175).
static void *door_create(void *rec) {
    Door336 *e = (Door336 *)THeap_heap_alloc(obj_heap, sizeof(Door336));
    if (e == 0)
        return 0;
    TODoorBase_ctor(e, tl_05);
    e->vt = door_vt;
    e->size = sizeof(Door336);
    ((FnRec336)VT336(e, 6))(e, rec);
    Block336 *b = find_map_block_by_id(e->room);
    e->thin = b ? ext336_is_thin(e->pos.x - b->pos.x, e->pos.z - b->pos.z) : 0;
    e->name = e->thin ? "TODoorFourLightSeabedU" : "TODoorFourLightSeabed";
    if (e->param5 < 0)
        e->param5 = 0;
    if (e->param5 > LAMPS)
        e->param5 = LAMPS;
    e->first = e->param4;
    e->mode = e->first > 0x100 ? LOCKED : e->first < 0 ? FREE : e->param6 < 0 ? STAYS : WHILE_SET;
    e->motion = door_model[e->thin]->motion[0].motion;
    e->frame = 0.0f;
    e->last = (float)e->motion->frames - 1.0f;
    e->speed = 0.5f;
    entity_alloc_collision_spheres(e, &door_sphere, 1);
    entity_update_collision_spheres(e);
    entity_register(e);
    return e;
}

static long node_count;
static NjObject *node_list[NODES];
static void nodes(NjObject *o) {                         // fils avant frère, comme le GC (80131820)
    for (; o; o = o->sibling) {
        if (node_count < NODES)
            node_list[node_count] = o;
        node_count++;
        if (o->child)
            nodes(o->child);
    }
}

static long find_lamps(long k) {
    BinModel *m = door_model[k];
    if (m == 0 || m->entry == 0 || m->entry[0].object == 0 || m->motion == 0 || m->motion[0].motion == 0)
        return 0;
    NjObject *root = m->entry[0].object, *o = root;
    for (long t = 0; t < TREES; t++) {                   // les arbres sont frères de la racine : détachés ici
        NjObject *next = o->sibling;
        if (next == 0)
            return 0;
        o->sibling = 0;
        side_tree[k][t] = o = next;
    }
    o->sibling = 0;
    node_count = 0;
    nodes(root);
    for (long i = 0; i < 2 * LAMPS; i++) {
        long n = ext336_lamps[k][i];
        if (n >= node_count || node_list[n]->model == 0)
            return 0;
        lamp_node[k][i] = node_list[n];
    }
    return node_count <= NODES;
}

void ext336_doors_release_assets(void) {
    ext175_door_create_other = 0;
    if (door_texture) {
        njReleaseTexture(door_texture);
        syFree_wrap(door_texture);
    }
    door_texture = 0;
    for (long k = 0; k < 2; k++) {
        if (door_model[k])
            TBinModel_release(door_model[k], 1);
        door_model[k] = 0;
    }
}

static void *no_door(void *) { return 0; }

void ext336_doors_load_assets(void) {
    long k, i;
    for (k = 0; k < 2; k++) {
        door_model[k] = (BinModel *)syMalloc_wrap(0x440);
        if (door_model[k]) {
            door_model[k]->entry = 0;
            door_model[k]->motion = 0;
            TBinModel_load_bml(door_model[k], 5, &door_bml[k], 0, 0, 0);
        }
    }
    door_texture = LoadPvmFileTls((ext166_variant() >= VAR_LOWER && ext166_variant() <= VAR_LAST) || ext166_variant() == VAR_LOWER_02 ? "zone336_bas.pvm" : "zone336_haut.pvm");
    if (door_texture == 0 || !find_lamps(0) || !find_lamps(1)) {
        ext336_doors_release_assets();
        ext175_door_create_other = no_door;              // sans modèle, pas de porte : le passage reste ouvert
        return;
    }
    for (i = 0; i < 2 + DOOR_SLOTS; i++)
        door_vt[i] = TODoorBase_vtable[i];
    door_vt[2 + 0] = (void *)door_dtor;
    door_vt[2 + 2] = (void *)door_render;
    door_vt[2 + 16] = (void *)door_update_lock;
    door_vt[2 + 17] = (void *)door_update_closed;
    door_vt[2 + 19] = (void *)door_update_open;
    ext175_door_create_other = door_create;
}

}
