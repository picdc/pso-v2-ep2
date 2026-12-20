// Phase 169 (docs/dc/282-objets-169.md) : objets GC laissés de côté par les phases 166 et 167.
//
//   0x0204 grande porte du Centre de contrôle (GC TODoorJungleMain)   sœur DC TODoorBase (8C2735E8)
//   0x0027 repère du radar (GC TObjRaderIcon)                         sœur DC TObjBase (8C26C7FC)
//
// Réécriture d'après le comportement lu dans PsoV3.dol ; aucun code GC n'est recopié.
// Sur GC, la grande porte attend trois drapeaux de quête de la sauvegarde, posés par les grands boutons de trois autres
// zones. Ici ses verrous sont des interrupteurs d'étage : param5 = leur nombre (0 à 3), param4 = le premier. Les
// placements du GC ont 0 partout : sans verrou, la porte s'ouvre quand un joueur approche.
// @flags -O4

extern "C" {

struct Vec3f { float x, y, z; };
struct NjObject;
struct NjMotion { void *mdata; unsigned long frames; };
struct BmlEntry { long flags, f_0004; NjObject *object; void *texlist; };
struct MotionEntry { long f_0000; NjMotion *motion; };
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
struct BmlDesc169 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
struct Sphere169 { float x, y, z, radius, height; long shape; unsigned long flags; long f_001C[4]; };   // 0x2C
// Une fabrique reçoit l'adresse du deuxième mot du placement (object_set_entry_create, 8C09E168) : tout est décalé de 4.
struct SetEntry169 { char head[0x24]; float scale[3]; long params[3]; };   // 0x3C

struct THeap;
extern THeap *obj_heap;                                  // 8C4EA2E0
extern void *tl_05;                                      // 8C45C998
extern unsigned long current_floor;                      // 8C45C904
extern long door_force_closed;                           // 8C480F80
extern float _nj_unit_matrix_[16];                       // 8C411000
extern void *TObjBase_vtable[];                          // 8C26C7FC
extern void *TODoorBase_vtable[];                        // 8C2735E8
struct CsnCtrl169 { char _pad_0000[0x20]; void *entries[0x200]; };
extern CsnCtrl169 *map_csn_ctrl;                         // 8C4ED0E0
// @sym 8C45C998 tl_05
// @sym 8C480F80 door_force_closed
// @sym 8C26C7FC TObjBase_vtable
// @sym 8C2735E8 TODoorBase_vtable
// @sym 8C4ED0E0 map_csn_ctrl

void *THeap_heap_alloc(THeap *h, unsigned long n);       // 8C122AC8
void THeap_heap_free(THeap *h, void *p);                 // 8C122B3C
void *syMalloc_wrap(unsigned long n);                    // 8C011ECC
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
void TBinModel_release(void *m, long a);                 // 8C03DF84
void *TObjBase_ctor(void *o, void *parent);              // 8C01D1EC
void *TODoorBase_ctor(void *o, void *parent);            // 8C0EEF58
void *TODoorBase_dtor(void *o, short del);               // 8C0EEFAC
void *TObjMapCsn_create(void *rec);                      // 8C1A1968
void entity_alloc_collision_spheres(void *e, Sphere169 *s, long n);   // 8C0523F4
void entity_free_collision_spheres(void *e);             // 8C052480
void entity_update_collision_spheres(void *e);           // 8C053FCC
void entity_register(void *e);                           // 8C054290
unsigned short entity_list_remove(void *e);              // 8C0542B0
void entity_set_collision_flags(void *e, long i, unsigned long f);     // 8C0545C8
void entity_clear_collision_flags(void *e, long i, unsigned long f);   // 8C0545E8
float vec3_dist_sq_xz(Vec3f *a, Vec3f *b);               // 8C0C57C4
unsigned char switch_flag_is_set_current_floor(unsigned short id);   // 8C03D3C4
void snd_play_se_at_pos(long se, Vec3f *pos, long a, long b);   // 8C05FF54
void snd_play_se_for_owner(long se, void *owner, Vec3f *pos, long a, long b);   // 8C0600D8
void radar_add_marker_with_angle(Vec3f *pos, unsigned long color, long angle, long a, long b);   // 8C103148
void TParticleCtrl_spawn_once(Vec3f *pos, long type);    // 8C0A7AE0
void njSetTexture(void *t);                              // 8C38F718
void njPushMatrix(void *m);                              // 8C397D24
void njPushMatrixEx(void);                               // 8C397DA8
void njPopMatrixEx(void);                                // 8C397C50
void njTranslateEx(Vec3f *v);                            // 8C38F980
void njRotateY(void *m, long a);                         // 8C38AED0
void njCalcVector(void *m, Vec3f *v, Vec3f *out);        // 8C3CB2CC
void njCnkSimpleDrawObject(NjObject *o);                 // 8C3B7656
void njCnkSimpleDrawMotion(NjObject *o, void *motion, float frame);   // 8C3BAD2A
// @sym 8C01D1EC TObjBase_ctor
// @sym 8C0EEF58 TODoorBase_ctor
// @sym 8C0EEFAC TODoorBase_dtor
// @sym 8C1A1968 TObjMapCsn_create
// @sym 8C0542B0 entity_list_remove
// @sym 8C38AED0 njRotateY
// @sym 8C3B7656 njCnkSimpleDrawObject
// @sym 8C3BAD2A njCnkSimpleDrawMotion

long ext166_variant(void);       // copie de zone152.cpp : 3 = Centre de contrôle
#define VAR_CONTROL 3

// sons ajoutés à la banque 4 de se_jungle.mlt, après ceux du Mericarol (SE de tools/dc/zone169.py)
#define SE_OPENING 0x40022       // GC 0x43220
#define SE_UNLOCK 0x40023        // GC 0x4C123
#define PART_DUST 0xF0           // fumée DC « eall_smoke » ; GC : 0x229 « h_doa_hokori », absente de la table DC

#define GREEN 0xFF00FF00
#define RED 0xFFFF0000

struct Obj169 {                  // TObject + TObjBase
    const char *name;                // +0x000
    unsigned short flags;            // +0x004
    char _pad_0006[0x18 - 0x06];
    void **vt;                       // +0x018
    unsigned short f_001C;
    unsigned short size;             // +0x01E
    char _pad_0020[0x3C - 0x20];
    Vec3f pos;                       // +0x03C
    char _pad_0048[0x64 - 0x48];
    long angle_y;                    // +0x064
    char _pad_0068[0x88 - 0x68];
    long param4, param5, param6;     // +0x088
};
struct Icon169 : Obj169 {
    long fixed, first, count;        // +0x094, propres
};
struct Door169 : Obj169 {        // TODoorBase (0x10C octets)
    char _pad_0094[0xE8 - 0x94];
    float frame;                     // +0x0E8
    char _pad_00EC[0x108 - 0xEC];
    unsigned long door_flags;        // +0x108 : bit 0 ouverte
    long first, locks, freed, dust;  // +0x10C, propres
    Obj169 *wall;                    // +0x11C
};
struct Player169 { char _pad_0000[0x3C]; Vec3f pos; char _pad_0048[0x37C - 0x48]; unsigned long floor; };
Player169 *get_player_by_id(unsigned long id);           // 8C021EF8

typedef void (*FnRec169)(void *, void *);
typedef long (*FnView169)(void *, float, float);
#define VT169(o, n) ((o)->vt[2 + (n)])

static long clamp169(long v, long lo, long hi) { return v < lo ? lo : v > hi ? hi : v; }

// Nombre d'interrupteurs posés parmi first .. first + n - 1.
static long count_on(long first, long n) {
    long on = 0;
    for (long i = 0; i < n; i++)
        on += switch_flag_is_set_current_floor((unsigned short)(first + i)) == 1;
    return on;
}

// ---- repère du radar : param4 = 1 couleur fixe param6 ; sinon vert quand tous les interrupteurs sont posés, rouge avant.
// param5 = nombre << 16 | premier. param1 (échelle) vaut 1 dans tous les placements : il n'est pas lu.
#define ICON_SLOTS 14
static void *icon_vt[2 + ICON_SLOTS];

void ext169_icon_run_task(Icon169 *e) {
    unsigned long color = e->fixed ? (unsigned long)e->param6 : count_on(e->first, e->count) == e->count ? GREEN : RED;
    radar_add_marker_with_angle(&e->pos, color, e->angle_y, 0, 0);
}

void *ext169_icon_create(void *rec) {
    Icon169 *e = (Icon169 *)THeap_heap_alloc(obj_heap, sizeof(Icon169));
    if (e == 0)
        return 0;
    for (long i = 0; i < 2 + ICON_SLOTS; i++)              // destructeur et rendu vide : ceux de TObjBase
        icon_vt[i] = TObjBase_vtable[i];
    icon_vt[2 + 1] = (void *)ext169_icon_run_task;
    TObjBase_ctor(e, tl_05);
    e->vt = icon_vt;
    e->name = "TObjRaderIcon";
    e->size = sizeof(Icon169);
    ((FnRec169)VT169(e, 6))(e, rec);
    e->fixed = e->param4 > 0;
    e->count = clamp169((unsigned long)e->param5 >> 16, 0, 12);
    e->first = clamp169(e->param5 & 0xFFFF, 0, 0xFF - e->count);
    return e;
}

// ---- grande porte -----------------------------------------------------------------------------------------
static const char *const door_m[] = { "map_jungle01_light1.nj", "map_jungle01_light2.nj", "map_jungle01_light3.nj",
                                      "map_jungle01_tobira.nj" };
static const char *const door_a[] = { "tobira.njm" };
// @bml163 bm_o_jungle_doormain.bml zone169_door.bml o_jungle_doormain.gvm
static const BmlDesc169 door_bml = { "zone169_door.bml", door_m, door_a, 4, 1 };
static Sphere169 door_sphere = { 0.0f, 0.0f, 0.0f, 20.0f, 80.0f, 1, 0x20003 };

#define DOOR_SLOTS 22
static BinModel *door_model;
static void *door_vt[2 + DOOR_SLOTS];

// Comme les rochers (phase 165) : à la sortie de la zone, la boîte peut disparaître avant la porte. Elle est encore là
// si son entrée (+0x30C) est dans la liste de map_csn_ctrl.
static void drop_wall(Door169 *e) {
    char *want = (char *)e->wall + 0x30C;
    if (e->wall && map_csn_ctrl)
        for (long i = 0; i < 0x200 && map_csn_ctrl->entries[i]; i++)
            if (map_csn_ctrl->entries[i] == want) {
                e->wall->flags |= 1;                   // détruite à la trame suivante
                break;
            }
    e->wall = 0;
}

static void *door_dtor(Door169 *e, short del) {
    if (e) {
        e->vt = door_vt;
        drop_wall(e);
        entity_list_remove(e);
        entity_free_collision_spheres(e);
        TODoorBase_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

static long player_near(Door169 *e) {
    for (unsigned long i = 0; i < 4; i++) {
        Player169 *p = get_player_by_id(i);
        if (p && p->floor == current_floor && vec3_dist_sq_xz(&p->pos, &e->pos) < 2500.0f)
            return 1;
    }
    return 0;
}

static void spawn_dust(Door169 *e, float x) {
    Vec3f d;
    d.x = x;
    d.y = 0.0f;
    d.z = 0.0f;
    njPushMatrix(_nj_unit_matrix_);
    njRotateY(0, e->angle_y);
    njCalcVector(0, &d, &d);
    njPopMatrixEx();
    d.x += e->pos.x;
    d.y += e->pos.y;
    d.z += e->pos.z;
    TParticleCtrl_spawn_once(&d, PART_DUST);
}

void ext169_door_run_task(Door169 *e) {
    if ((e->door_flags & 1) == 0) {
        long before = e->freed;
        e->freed = count_on(e->first, e->locks);
        if (e->freed > 0 && e->freed != before)
            snd_play_se_at_pos(SE_UNLOCK, &e->pos, 0, 0);
        if (e->freed == e->locks && !door_force_closed && player_near(e))
            e->door_flags |= 1;
    }
    if ((e->door_flags & 1) == 0) {
        entity_clear_collision_flags(e, 0, 0x10);
        radar_add_marker_with_angle(&e->pos, RED, e->angle_y, 0, 0);
        return;
    }
    float last = (float)(door_model->motion[0].motion->frames - 1);
    if (e->frame < last) {
        e->frame += 1.0f;
        if (e->frame > last - 70.0f) {                 // battants assez écartés : le passage est libre
            entity_set_collision_flags(e, 0, 0x10);
            drop_wall(e);
        } else if (++e->dust % 30 == 0) {
            spawn_dust(e, 40.0f);
            spawn_dust(e, -40.0f);
        }
        snd_play_se_for_owner(SE_OPENING, e, &e->pos, 0, 0);
    }
    radar_add_marker_with_angle(&e->pos, GREEN, e->angle_y, 0, 0);
}

void ext169_door_render(Door169 *e) {
    if (((FnView169)VT169(e, 11))(e, 800.0f, 120.0f) != 1)
        return;
    njSetTexture(door_model->entry[0].texlist);
    njPushMatrixEx();
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    if (e->door_flags & 1)
        njCnkSimpleDrawMotion(door_model->entry[3].object, door_model->motion[0].motion, e->frame);
    else {
        njCnkSimpleDrawObject(door_model->entry[3].object);
        for (long i = 0; i < e->locks - e->freed; i++)     // un voyant par verrou restant
            njCnkSimpleDrawObject(door_model->entry[2 - i].object);
    }
    njPopMatrixEx();
}

void *ext169_door_create(SetEntry169 *rec) {
    Door169 *e = door_model ? (Door169 *)THeap_heap_alloc(obj_heap, sizeof(Door169)) : 0;
    if (e == 0)
        return 0;
    TODoorBase_ctor(e, tl_05);
    e->vt = door_vt;
    e->name = "TODoorJungleMain";
    e->size = sizeof(Door169);
    ((FnRec169)VT169(e, 6))(e, rec);
    e->frame = 0.0f;
    e->locks = clamp169(e->param5, 0, 3);
    e->first = clamp169(e->param4, 0, 0xFF - e->locks);
    e->freed = 0;
    e->dust = 0;
    entity_alloc_collision_spheres(e, &door_sphere, 1);
    entity_update_collision_spheres(e);
    entity_register(e);
    SetEntry169 wall = *rec;
    wall.scale[0] = 160.0f;
    wall.scale[1] = 100.0f;
    wall.scale[2] = 40.0f;
    wall.params[0] = 2;
    e->wall = (Obj169 *)TObjMapCsn_create(&wall);
    return e;
}

// Chargée au Centre de contrôle seulement, comme les ennemis propres à une carte (phase 167).
void ext169_main_door_load_assets(void) {
    door_model = 0;
    if (ext166_variant() != VAR_CONTROL)
        return;
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m == 0)
        return;
    TBinModel_load_bml(m, 1, &door_bml, 0, 0, 0);
    long ok = m->entry != 0 && m->motion != 0 && m->motion[0].motion != 0;
    for (long i = 0; ok && i < 4; i++)
        ok = m->entry[i].object != 0;
    if (!ok) {
        TBinModel_release(m, 1);
        return;
    }
    door_model = m;
    for (long i = 0; i < 2 + DOOR_SLOTS; i++)
        door_vt[i] = TODoorBase_vtable[i];
    door_vt[2 + 0] = (void *)door_dtor;
    door_vt[2 + 1] = (void *)ext169_door_run_task;
    door_vt[2 + 2] = (void *)ext169_door_render;
}
void ext169_main_door_release_assets(void) {
    if (door_model)
        TBinModel_release(door_model, 1);
    door_model = 0;
}

}
