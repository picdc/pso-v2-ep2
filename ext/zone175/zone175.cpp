// Phase 175 (docs/dc/291-temple.md) : le Temple du GC (Alpha et Beta), variantes 9 à 12 de la zone 0x12.
//
//   - init et libération propres au Temple : archive gsl_temple.gsl (fichiers DC), ses ennemis, ses sons, sa lumière ;
//   - paramètres de combat de l'épisode II (BattleParamEntry_lab.dat) pour les classes DC, le temps de la visite ;
//   - sons de quatre ennemis : leurs numéros sont des constantes de l'épisode I, déplacées dans se_temple.mlt ;
//   - 0x01AB porte à quatre lampes (GC TODoorFourLightRuins)         sœur DC TODoorBase (8C2735E8) ;
//   - 0x0019 téléporteur du boss : classe DC, étage d'arrivée pris dans param4.
// Réécriture d'après le comportement lu dans PsoV3.dol ; aucun code GC n'est recopié.
// @flags -O4

extern "C" {

struct Vec3f { float x, y, z; };
struct NjObject { unsigned long flags; void *model; Vec3f pos; char _pad_0014[0x2C - 0x14]; NjObject *child, *sibling; };
struct NjMotion { void *mdata; unsigned long frames; };
struct BmlEntry { long flags, f_0004; NjObject *object; void *texlist; };
struct MotionEntry { long f_0000; NjMotion *motion; };
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
struct BmlDesc175 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
struct Sphere175 { float x, y, z, radius, height; long shape; unsigned long flags; long f_001C[4]; };   // 0x2C
struct AE175 { void (*load)(void); void (*release)(void); };
struct SeWord175 { unsigned long at, old, now; };

struct THeap;
extern THeap *obj_heap;                                  // 8C4EA2E0
extern void *tl_05;                                      // 8C45C998
extern void *TODoorBase_vtable[];                        // 8C2735E8
extern const AE175 versus2_object_assets[];              // 8C2F8C00 : objets de la zone 0x11, finie par deux zéros
extern unsigned long use_ultimate_maps;                  // 8C45C920
extern unsigned long difficulty;                         // 8C480EC0
extern char *battle_params;                              // 8C4EC440 : fiches de la difficulté en cours
extern long battle_param_difficulty;                     // 8C4EC454
// @sym 8C45C998 tl_05
// @sym 8C2735E8 TODoorBase_vtable
// @sym 8C2F8C00 versus2_object_assets
// @sym 8C4EC440 battle_params
// @sym 8C4EC454 battle_param_difficulty

void *THeap_heap_alloc(THeap *h, unsigned long n);       // 8C122AC8
void THeap_heap_free(THeap *h, void *p);                 // 8C122B3C
void *syMalloc_wrap(unsigned long n);                    // 8C011ECC
void syFree_wrap(void *p);                               // 8C011EC0
long load_file(const char *name, void *buf);             // 8C1050C8
void njMemCopy(void *d, const void *s, long n);          // 8C3958E4
void battle_param_load(void);                            // 8C179A10
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
void TBinModel_release(void *m, long a);                 // 8C03DF84
void *LoadPvmFileTls(const char *name);                  // 8C1188F0
void njReleaseTexture(void *texlist);                    // 8C38A474
void *TODoorBase_ctor(void *o, void *parent);            // 8C0EEF58
void *TODoorBase_dtor(void *o, short del);               // 8C0EEFAC
long any_player_within_dist_sq(void *o, float d);        // 8C0EEE44
long object_is_in_draw_range(void *o, float d);          // 8C0EEEC8
void door_play_open_se(void *o);                         // 8C0EF594
void entity_alloc_collision_spheres(void *e, Sphere175 *s, long n);   // 8C0523F4
void entity_free_collision_spheres(void *e);             // 8C052480
void entity_update_collision_spheres(void *e);           // 8C053FCC
void entity_register(void *e);                           // 8C054290
unsigned short entity_list_remove(void *e);              // 8C0542B0
void entity_set_collision_flags(void *e, long i, unsigned long f);     // 8C0545C8
void entity_clear_collision_flags(void *e, long i, unsigned long f);   // 8C0545E8
unsigned char switch_flag_is_set_current_floor(unsigned short id);     // 8C03D3C4
void snd_play_se_at_pos(long se, Vec3f *pos, long a, long b);          // 8C05FF54
void njSetTexture(void *t);                              // 8C38F718
void njPushMatrixEx(void);                               // 8C397DA8
void njPopMatrixEx(void);                                // 8C397C50
void njTranslateEx(Vec3f *v);                            // 8C38F980
void njRotateY(void *m, long a);                         // 8C38AED0
void njCnkSimpleDrawModel(void *model);                  // 8C3B7642
void njCnkSimpleDrawObject(NjObject *o);                 // 8C3B7656
void njCnkSimpleDrawMotion(NjObject *o, void *motion, float frame);   // 8C3BAD2A
void njFadeDisable(void);                                // 8C39EBD4
void njFadeEnable(void);                                 // 8C39EC04
// @sym 8C011EC0 syFree_wrap
// @sym 8C1050C8 load_file
// @sym 8C3958E4 njMemCopy
// @sym 8C179A10 battle_param_load
// @sym 8C1188F0 LoadPvmFileTls
// @sym 8C38A474 njReleaseTexture
// @sym 8C0EEF58 TODoorBase_ctor
// @sym 8C0EEFAC TODoorBase_dtor
// @sym 8C0EEE44 any_player_within_dist_sq
// @sym 8C0EEEC8 object_is_in_draw_range
// @sym 8C0EF594 door_play_open_se
// @sym 8C0542B0 entity_list_remove
// @sym 8C38AED0 njRotateY
// @sym 8C3B7642 njCnkSimpleDrawModel
// @sym 8C3B7656 njCnkSimpleDrawObject
// @sym 8C3BAD2A njCnkSimpleDrawMotion
// @sym 8C39EBD4 njFadeDisable
// @sym 8C39EC04 njFadeEnable

struct MapAssignment175 { long area, variant, f_0008; };
long floor_get_map_assignment(long floor, MapAssignment175 *out);     // 8C1A9F68
const char *get_area_name_text(long area);               // 8C04C9D4
extern long current_floor;                               // 8C45C904
// @sym 8C1A9F68 floor_get_map_assignment
// @sym 8C04C9D4 get_area_name_text
// @sym 8C45C904 current_floor

int snd_load_se_bank_file(const char *name);             // 8C05FBD8
void area_load_shared_assets(void);                      // 8C122EC8
void area_create_common_objects(void);                   // 8C122F68
void area_apply_light_params(void);                      // 8C013FC8
void lights_setup_from_params(const void *entry);        // 8C0142D8
void call_init_table(const AE175 *t, long bytes);        // 8C013620
void call_release_table(const AE175 *t, long bytes);     // 8C01364C
void gsl_open_archive(const char *name);                 // 8C1A863C
void gsl_close_archive(void);                            // 8C1A8708
void snd_stop_bgm(void);                                 // 8C100894
void snd_stop_se_streams(void);                          // 8C100998
void area_release_shared_assets(void);                   // 8C122F18
// @sym 8C013620 call_init_table
// @sym 8C01364C call_release_table
// @sym 8C1A863C gsl_open_archive
// @sym 8C100894 snd_stop_bgm
// @sym 8C100998 snd_stop_se_streams
// @sym 8C122F18 area_release_shared_assets

long ext166_variant(void);       // copie de zone152.cpp
void ext174_area_init(void);
void ext174_area_release(void);
extern const unsigned long *const ext152_light;
extern const SeWord175 ext175_se_words[];        // généré par tools/dc/zone175.py (repli : se175.cpp), fini par un zéro

#define VAR_ALPHA 9              // 9, 10 : Temple Alpha ; 11, 12 : Temple Beta
#define VAR_LAST 12
#define VAR_02 23                // 23, 24 : Temple Alpha et Beta _02 (phase 233)
#define VAR_NAMES 30             // 13 à 16 : Vaisseau (phase 182, ext/zone182) ; 17 : Tour (184) ; 18 : Olga ; 19 à 22 : Fonds marins (199) ; 23 à 26 : _02 (233) ; 27 : Côte de nuit (249) ; 28 : Fonds marins haut _02 (339) ; 29 : bas _02 (381)
#define SE_DOOR 0x4001B          // GC 0x4BF0B, banque 4 de se_temple.mlt
#define SE_SPACE_DOOR 0x4001D    // GC 0x4004AA0B, banque 4 de se_space.mlt

extern const char ext175_bgm_name[] = "r_n.adx";   // musique de quête n° 7 (mot 8C336860)

// ---- porte à quatre lampes --------------------------------------------------------------------------------
struct Door175 {                 // TODoorBase (0x10C octets)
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
    char _pad_0094[0xE4 - 0x94];
    long state;                      // +0x0E4 : 0 fermée, 1 s'ouvre, 2 ouverte, 3 se ferme
    float frame, last, speed;        // +0x0E8
    NjMotion *motion;                // +0x0F4
    float cull_distance, cull_radius;    // +0x0F8
    long first, mode;                // +0x100
    unsigned long door_flags;        // +0x108 : bit 0 déverrouillée
};
typedef void (*FnRec175)(void *, void *);
typedef long (*FnView175)(void *, float, float);
#define VT175(o, n) ((o)->vt[2 + (n)])
enum { LOCKED = 0, FREE = 1, WHILE_SET = 2, STAYS = 3 };     // +0x104, valeurs de TODoorBase

static const char *const door_m[] = { "obj_o_vs2door02l.nj" };
static const char *const door_a[] = { "obj_o_vs2door02l.njm" };
static const BmlDesc175 door_bml = { "zone175_door.bml", door_m, door_a, 1, 1 };
static Sphere175 door_sphere = { 0.0f, 20.0f, 0.0f, 10.0f, 20.0f, 1, 0x20003 };
static const char *const space_door_m[] = { "fs_obj_ex_doa02.nj" };
static const char *const space_door_a[] = { "fs_obj_ex_doa02.njm" };
static const BmlDesc175 space_door_bml = { "zone182_door.bml", space_door_m, space_door_a, 1, 1 };
static Sphere175 space_door_sphere = { 0.0f, 20.0f, 0.0f, 10.0f, 20.0f, 1, 0x10003 };

#define DOOR_SLOTS 22
#define LAMPS 4
static long door_space;          // porte du Vaisseau (0x01C0, phase 182), sinon celle du Temple : jamais les deux dans une carte
static BinModel *door_model;
static void *door_texture;       // la même porte, lampes allumées
static void *door_vt[2 + DOOR_SLOTS];

static long door_switches_set(Door175 *e) {
    for (long i = 0; i < e->param5; i++)
        if (switch_flag_is_set_current_floor((unsigned short)(e->first + i)) == 0)
            return 0;
    return 1;
}

void ext175_door_update_lock(Door175 *e) {
    if (e->mode == STAYS && (e->door_flags & 1))
        return;
    if (e->mode == FREE || (e->mode != LOCKED && door_switches_set(e))) {
        door_play_open_se(e);
        e->door_flags |= 1;
    } else
        e->door_flags &= ~1;
}

void ext175_door_update_closed(Door175 *e) {
    if ((e->door_flags & 1) && any_player_within_dist_sq(e, 4900.0f) == 1) {
        e->state = 1;
        entity_set_collision_flags(e, 0, 0x10);
        snd_play_se_at_pos(door_space ? SE_SPACE_DOOR : SE_DOOR, &e->pos, 0, 0);
    }
}

void ext175_door_update_open(Door175 *e) {
    if ((e->door_flags & 1) == 0 || any_player_within_dist_sq(e, 10000.0f) == 0) {
        e->state = 3;
        entity_clear_collision_flags(e, 0, 0x10);
        if (!door_space)                                 // celle du Vaisseau se ferme sans bruit (GC 8015DC74)
            snd_play_se_at_pos(SE_DOOR, &e->pos, 0, 0);
    }
}

static void lamp_draw(NjObject *o) {
    njPushMatrixEx();
    njTranslateEx(&o->pos);
    njCnkSimpleDrawModel(o->model);
    njPopMatrixEx();
}

// Battants puis lampes, une texture par lampe. Nœuds dans l'ordre du modèle : battants 0 et 1 ; lampes, recto et verso,
// (2, 3), (4, 5) sous le battant 1, (6, 7), (8, 9) à côté.
static void door_draw_closed(Door175 *e) {
    NjObject *o = door_model->entry[0].object, *side = o->child, *lamp = side->child;
    njSetTexture(door_model->entry[0].texlist);
    if (door_space) {                                    // racine vide ; cadre, puis deux pièces emboîtées ; huit lampes
        lamp_draw(side);
        side = side->sibling;
        njTranslateEx(&side->pos);
        njCnkSimpleDrawModel(side->model);
        side = side->child;
        njTranslateEx(&side->pos);
        lamp = side->child;
    } else
        njCnkSimpleDrawModel(o->model);
    njCnkSimpleDrawModel(side->model);
    njFadeDisable();
    for (long i = 0; i < LAMPS; i++) {
        if (i == 2 && !door_space)
            lamp = side->sibling;
        long on = i >= e->param5 || switch_flag_is_set_current_floor((unsigned short)(e->first + i)) == 1;
        njSetTexture(on ? door_texture : door_model->entry[0].texlist);
        for (long k = 0; k < 2 && lamp; k++, lamp = lamp->sibling)
            lamp_draw(lamp);
    }
    njFadeEnable();
}

void ext175_door_render(Door175 *e) {
    if (((FnView175)VT175(e, 11))(e, e->cull_distance, e->cull_radius) != 1 || object_is_in_draw_range(e, 30.0f) != 1)
        return;
    njPushMatrixEx();
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    if (e->state == 0 && e->mode >= WHILE_SET && (e->door_flags & 1) == 0)
        door_draw_closed(e);
    else {
        njSetTexture(door_texture);
        if (e->state == 0)
            njCnkSimpleDrawObject(door_model->entry[0].object);
        else
            njCnkSimpleDrawMotion(door_model->entry[0].object, e->motion, e->frame);
    }
    njPopMatrixEx();
}

static void *door_dtor(Door175 *e, short del) {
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
// param6 négatif : reste ouverte une fois ouverte (sur GC, seulement en quête : c'est toujours le cas ici).
void *(*ext175_door_create_other)(void *rec);            // phase 336 : portes des Fonds marins, posées par ext/doors336 le temps d'y être
void *ext175_door_create(void *rec) {
    if (ext175_door_create_other)
        return ext175_door_create_other(rec);
    Door175 *e = door_model ? (Door175 *)THeap_heap_alloc(obj_heap, sizeof(Door175)) : 0;
    if (e == 0)
        return 0;
    TODoorBase_ctor(e, tl_05);
    e->vt = door_vt;
    e->name = door_space ? "TODoorFourLightSpace" : "TODoorFourLightRuins";
    e->size = sizeof(Door175);
    ((FnRec175)VT175(e, 6))(e, rec);
    if (e->param5 < 0)
        e->param5 = 0;
    if (e->param5 > LAMPS)
        e->param5 = LAMPS;
    e->first = e->param4;
    e->mode = e->first > 0x100 ? LOCKED : e->first < 0 ? FREE : e->param6 < 0 ? STAYS : WHILE_SET;
    e->motion = door_model->motion[0].motion;
    e->frame = 0.0f;
    e->last = (float)e->motion->frames - 1.0f;
    e->speed = 0.5f;
    entity_alloc_collision_spheres(e, door_space ? &space_door_sphere : &door_sphere, 1);
    entity_update_collision_spheres(e);
    entity_register(e);
    return e;
}

static void door_load(long space) {
    door_space = space;
    door_model = 0;
    door_texture = 0;
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m == 0)
        return;
    TBinModel_load_bml(m, 1, door_space ? &space_door_bml : &door_bml, 0, 0, 0);
    NjObject *o = m->entry && m->motion && m->motion[0].motion ? m->entry[0].object : 0;
    if (o && (o = o->child) && o->sibling
        && (door_space ? o->sibling->child && o->sibling->child->child : o->child != 0))
        door_texture = LoadPvmFileTls(door_space ? "zone182_green.pvm" : "zone175_green.pvm");
    if (door_texture == 0) {
        TBinModel_release(m, 1);
        return;
    }
    door_model = m;
    for (long i = 0; i < 2 + DOOR_SLOTS; i++)
        door_vt[i] = TODoorBase_vtable[i];
    door_vt[2 + 0] = (void *)door_dtor;
    door_vt[2 + 2] = (void *)ext175_door_render;
    door_vt[2 + 16] = (void *)ext175_door_update_lock;
    door_vt[2 + 17] = (void *)ext175_door_update_closed;
    door_vt[2 + 19] = (void *)ext175_door_update_open;
}

static void door_load_assets(void) { door_load(0); }
void ext175_space_door_load_assets(void) { door_load(1); }

void ext175_door_release_assets(void) {
    if (door_texture) {
        njReleaseTexture(door_texture);
        syFree_wrap(door_texture);
    }
    if (door_model)
        TBinModel_release(door_model, 1);
    door_texture = 0;
    door_model = 0;
}

// ---- téléporteur du boss : la classe DC choisit l'étage d'après la zone, ici inconnue d'elle --------------
struct Warp175 { char _pad_0000[0x88]; long param4; char _pad_008C[0xF0 - 0x8C]; long floor; };
void *TObjWarpBoss_create(void *rec);                    // 8C034054
// @sym 8C034054 TObjWarpBoss_create
void *ext175_warpboss_create(void *rec) {
    Warp175 *e = (Warp175 *)TObjWarpBoss_create(rec);
    if (e)
        e->floor = e->param4;
    return e;
}

// ---- ressources -------------------------------------------------------------------------------------------
#define PAIR175(n) void n##_load175(void); void n##_release175(void);
PAIR175(heal) PAIR175(trap) PAIR175(key) PAIR175(ceiling) PAIR175(warpboss)
PAIR175(common) PAIR175(probe) PAIR175(moja) PAIR175(grass) PAIR175(cgrass) PAIR175(lappy) PAIR175(nest) PAIR175(flower)
PAIR175(berura) PAIR175(dimedian) PAIR175(lookat)
// @sym 8C1A03E4 heal_load175
// @sym 8C1A0428 heal_release175
// @sym 8C14D180 trap_load175
// @sym 8C14D1E8 trap_release175
// @sym 8C081CFC key_load175
// @sym 8C081D90 key_release175
// @sym 8C129E74 ceiling_load175
// @sym 8C129F30 ceiling_release175
// @sym 8C1E7C88 warpboss_load175
// @sym 8C1E7DD8 warpboss_release175
// @sym 8C1083A0 common_load175
// @sym 8C1083EC common_release175
// @sym 8C059EB8 probe_load175
// @sym 8C059EF8 probe_release175
// @sym 8C0387FC moja_load175
// @sym 8C0389FC moja_release175
// @sym 8C04CE34 grass_load175
// @sym 8C04CFF8 grass_release175
// @sym 8C0548A8 cgrass_load175
// @sym 8C054910 cgrass_release175
// @sym 8C05028C lappy_load175
// @sym 8C0503DC lappy_release175
// @sym 8C057E38 nest_load175
// @sym 8C057FA0 nest_release175
// @sym 8C05CC54 flower_load175
// @sym 8C05CD14 flower_release175
// @sym 8C0D1594 berura_load175
// @sym 8C0D1984 berura_release175
// @sym 8C0E660C dimedian_load175
// @sym 8C0E6860 dimedian_release175
// @sym 8C0871E0 lookat_load175
// @sym 8C087448 lookat_release175

static const AE175 temple_objects[] = {
    { heal_load175, heal_release175 }, { trap_load175, trap_release175 }, { key_load175, key_release175 },
    { ceiling_load175, ceiling_release175 }, { warpboss_load175, warpboss_release175 },
    { door_load_assets, ext175_door_release_assets },
};
static const AE175 temple_enemies[] = {
    { common_load175, common_release175 }, { probe_load175, probe_release175 }, { moja_load175, moja_release175 },
    { grass_load175, grass_release175 }, { cgrass_load175, cgrass_release175 }, { lappy_load175, lappy_release175 },
    { nest_load175, nest_release175 }, { flower_load175, flower_release175 }, { dimedian_load175, dimedian_release175 },
    { berura_load175, berura_release175 }, { lookat_load175, lookat_release175 },
};

static long versus2_bytes(void) {
    long n = 0;
    while (versus2_object_assets[n].load)
        n++;
    return n * sizeof(AE175);
}

// Numéros de sons des classes DC : littéraux du code du jeu, lus comme des données. Un mot inattendu n'est pas touché.
void ext175_se_words_set(const SeWord175 *w, long on) {
    for (; w->at; w++) {
        unsigned long *p = (unsigned long *)w->at;
        if (*p == (on ? w->old : w->now))
            *p = on ? w->now : w->old;
    }
}

// Comme battle_param_load (8C179A10), avec le fichier de l'épisode II. Illisible : les fiches de l'épisode I restent.
#define BP_FILE_SIZE 0xF600
void ext175_battle_params(void) {
    static const long size[4] = { 0xD80, 0x1200, 0xC00, 0x1200 };
    char *buf = (char *)syMalloc_wrap(BP_FILE_SIZE);
    if (buf == 0)
        return;
    *(long *)buf = -1;
    load_file("zone175_bp.dat", buf);
    if (*(long *)buf != -1) {
        char *src = buf, *dst = battle_params;
        for (long i = 0; i < 4; i++) {
            njMemCopy(dst, src + battle_param_difficulty * size[i], size[i]);
            src += 4 * size[i];
            dst += size[i];
        }
    }
    syFree_wrap(buf);
}

// ---- noms des zones -----------------------------------------------------------------------------------------
// Invite des téléporteurs (elle donne un étage) et carte en grand (elle donne la zone courante) : le jeu y lirait le nom
// de l'étage de l'épisode I, ou après la fin de sa table.
#define ZONE_EP2 0x12
static const char *const area_names[VAR_NAMES] = {
    "Mountain", "Mountain", "Jungle North", "Control Center", "Jungle East", "Seaside", "Gal Gryphon", "Barba Ray", "Gol Dragon",
    "Temple Alpha", "Temple Alpha", "Temple Beta", "Temple Beta", "Spaceship Alpha", "Spaceship Alpha",
    "Spaceship Beta", "Spaceship Beta", "Tower", "Olga Flow",
    "Seabed Upper", "Seabed Upper", "Seabed Lower", "Seabed Lower",          // phase 199
    "Temple Alpha", "Temple Beta", "Spaceship Alpha", "Spaceship Beta",      // phase 233 : cartes _02
    "Seaside at Night",                                                      // phase 249
    "Seabed Upper",                                                          // phase 339 : carte _02
    "Seabed Lower",                                                          // phase 381 : carte _02
};

const char *ext175_area_name(long area) {
    MapAssignment175 m;
    long floor = area == ZONE_EP2 ? current_floor : area;
    if (floor_get_map_assignment(floor, &m) && m.area == ZONE_EP2 && (unsigned long)m.variant < VAR_NAMES)
        return area_names[m.variant];
    return get_area_name_text(area);
}

static long temple_on;

void ext175_area_init(void) {
    long v = ext166_variant();
    temple_on = (v >= VAR_ALPHA && v <= VAR_LAST) || v == VAR_02 || v == VAR_02 + 1;
    if (!temple_on) {
        ext174_area_init();
        return;
    }
    snd_load_se_bank_file("se_temple.mlt");
    ext175_se_words_set(ext175_se_words, 1);
    area_load_shared_assets();
    gsl_open_archive("gsl_temple.gsl");
    call_init_table(versus2_object_assets, versus2_bytes());
    call_init_table(temple_objects, sizeof(temple_objects));
    ext175_battle_params();                              // avant les ennemis, qui retiennent ou recopient leurs fiches
    call_init_table(temple_enemies, sizeof(temple_enemies));
    if (ext152_light)
        lights_setup_from_params(ext152_light + 34 * v + ((use_ultimate_maps || difficulty == 3) ? 17 : 0));
    else
        area_apply_light_params();
    area_create_common_objects();
    gsl_close_archive();
}

void ext175_area_release(void) {
    if (!temple_on) {
        ext174_area_release();
        return;
    }
    temple_on = 0;
    snd_stop_bgm();
    snd_stop_se_streams();
    call_release_table(temple_enemies, sizeof(temple_enemies));
    call_release_table(temple_objects, sizeof(temple_objects));
    call_release_table(versus2_object_assets, versus2_bytes());
    area_release_shared_assets();
    battle_param_load();
    ext175_se_words_set(ext175_se_words, 0);
}

}
