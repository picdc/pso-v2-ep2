// Phase 163 (docs/dc/266-montagne-objets.md) : objets de la Montagne GC (map_jungle04_00) sur le DC.
//
//   0x0202 porte à faisceau (GC TObjDoorJung)        sœur DC TODoorBase (vtable 8C2735E8)
//   0x0205 grand bouton     (GC TOKeyJungleMain)     sœur DC TOKey (8C27516C)
//   0x0228 piège suspendu   (GC TOTrapSeabed01)      sœur DC TOTrap / TOTrapAncient01 (8C279164)
//   0x0210 barrière infrarouge tournante (GC TOTrapChainSawKey)   sœur DC TODecorBase (8C2735A0)
//   0x0200 caisse, 0x0203 caisse à contenu fixé (GC TObjContainerJung, TObjContainerJungEx)
//                                                    sœur DC TObjContainerItem (8C2700D4)
//   0x02B0 nid fumant       (GC TContainerAncient01R) : la classe DC TContainerAncient01, avec le modèle GC.
//   0x0013 anneau de soin, 0x0167 piège à technique : classes DC telles quelles, ressources ajoutées à la zone.
//
// Réécriture d'après le comportement lu dans PsoV3.dol ; aucun code GC n'est recopié. Chaque vtable est la copie
// de celle de la sœur DC, faite au chargement, avec les slots propres remplacés. Drapeaux de collision : bits GC
// >= 3 décalés d'un rang sur le DC (GC 0x38003 = DC 0x70003, mesuré sur les sphères des classes communes).
// Différences voulues : voir docs/dc/266 (bouton, réfraction du piège caché, collision de la barrière).
// @flags -O4

extern "C" {

struct Vec3f { float x, y, z; };
struct CnkModel { long *vlist; short *plist; };
struct NjObject {
    unsigned long evalflags; CnkModel *model; Vec3f pos; long ang[3]; float scl[3];
    NjObject *child; NjObject *sibling;
};
struct NjMotion { void *mdata; unsigned long frames; };
struct BmlEntry { long flags, f_0004; NjObject *object; void *texlist; };
struct MotionEntry { long f_0000; NjMotion *motion; };
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
struct BmlDesc163 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
struct Sphere163 { float x, y, z, radius, height; long shape; unsigned long flags; long f_001C[4]; };   // 0x2C
struct Chip163 {                     // paramètres de TObjChip (0x4C octets)
    float spread_x, launch_y, spread_z;
    Vec3f start, size;
    long spin[3], count, life;
    float ground_y, f_003C;
    NjObject *object;
    void *texlist;
    long flags;
};
struct Hit163 { long kind; float damage; };
struct Msg6x05 { unsigned char cmd, size; unsigned short client, f_0004, f_0006; short id; signed char floor, mode; };

// ---- jeu DC ----------------------------------------------------------------------------------
struct THeap;
extern THeap *obj_heap;                                  // 8C4EA2E0
extern void *tl_05;                                      // 8C45C998
extern void *tl_06;                                      // 8C45C99C
extern unsigned long current_floor;                      // 8C45C904
extern unsigned long difficulty;                         // 8C480EC0
extern unsigned long local_slot;                         // 8C428D48
extern unsigned long frame_counter;                      // 8C428D44
extern long door_force_closed;                           // 8C480F80
extern float _nj_unit_matrix_[16];                       // 8C411000
extern unsigned long _nj_control_3d_flag_;               // 8C58C910
extern unsigned long _nj_constant_attr_and_;             // 8C58C944
extern unsigned long _nj_constant_attr_or_;              // 8C58C948
extern void *collision_hit_list[16];                     // 8C478380
extern void *TODecorBase_vtable[];                       // 8C2735A0
extern void *TODoorBase_vtable[];                        // 8C2735E8
extern void *TOKey_vtable[];                             // 8C27516C
extern void *TOTrap_vtable[];                            // 8C279164
extern void *TObjContainerItem_vtable[];                 // 8C2700D4
extern Sphere163 container_spheres[];                    // 8C30AFB4
extern BinModel *TContainerAncient01_model;              // 8C4EA460
extern void *TContainerAncient01_vtable[];               // 8C277800
extern unsigned long num_players;                        // 8C478374
#define NEST_SLOTS 86
// @sym 8C45C998 tl_05
// @sym 8C45C99C tl_06
// @sym 8C428D44 frame_counter
// @sym 8C480F80 door_force_closed
// @sym 8C58C910 _nj_control_3d_flag_
// @sym 8C58C944 _nj_constant_attr_and_
// @sym 8C58C948 _nj_constant_attr_or_
// @sym 8C478380 collision_hit_list
// @sym 8C2735A0 TODecorBase_vtable
// @sym 8C2735E8 TODoorBase_vtable
// @sym 8C27516C TOKey_vtable
// @sym 8C279164 TOTrap_vtable
// @sym 8C2700D4 TObjContainerItem_vtable
// @sym 8C30AFB4 container_spheres
// @sym 8C4EA460 TContainerAncient01_model
// @sym 8C277800 TContainerAncient01_vtable
// @sym 8C478374 num_players

void *THeap_heap_alloc(THeap *h, unsigned long n);       // 8C122AC8
void THeap_heap_free(THeap *h, void *p);                 // 8C122B3C
void *syMalloc_wrap(unsigned long n);                    // 8C011ECC
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
void TBinModel_release(void *m, long a);                 // 8C03DF84
void *TODecorBase_ctor(void *o, void *parent);           // 8C0EEC38
void *TODecorBase_dtor(void *o, short del);              // 8C0EECC8
void *TODoorBase_ctor(void *o, void *parent);            // 8C0EEF58
void *TODoorBase_dtor(void *o, short del);               // 8C0EEFAC
void *TOKey_ctor(void *o, void *parent);                 // 8C11323C
void *TOKey_dtor(void *o, short del);                    // 8C1132C4
void TOKey_init_switch_id(void *o);                      // 8C113340
void TOKey_offer_lock_on_target(void *o);                // 8C113794
void *TOTrap_ctor(void *o, void *parent);                // 8C140F0C
void *TOTrap_dtor(void *o, short del);                   // 8C140F70
float trap01_take_physical_damage(void *o, void *src, float d);   // 8C141F3C
void trap01_set_state(void *o, short *st, long effects); // 8C14219C
void *TObjContainerBase_ctor(void *o, void *parent, void *rec);   // 8C084208
void *TContainerAncient01_create(void *rec);             // 8C1294E4
void *TObjChip_ctor(void *o, void *parent, Chip163 *p);  // 8C0880F0
void box_request_item_drop(void *o, Vec3f *pos, long n); // 8C163278
void entity_alloc_collision_spheres(void *e, Sphere163 *s, long n);   // 8C0523F4
void entity_free_collision_spheres(void *e);             // 8C052480
void entity_update_collision_spheres(void *e);           // 8C053FCC
void entity_register(void *e);                           // 8C054290
unsigned short entity_list_remove(void *e);              // 8C0542B0
void entity_set_collision_flags(void *e, long i, unsigned long f);     // 8C0545C8
void entity_clear_collision_flags(void *e, long i, unsigned long f);   // 8C0545E8
void entity_mark_set_entry_cleared(void *e);             // 8C09EA18
void entity_compute_center_point(void *e);               // 8C043CAC
void entity_collide_with_players(void *e);               // 8C0524FC
void collision_hit_list_clear(void);                     // 8C0540C0
unsigned short entity_find_nearest_player_in_view(void *e, void *a, float r);   // 8C04A888
void player_send_impose_hold(void *p, Vec3f *pos, long a, float r);   // 8C02671C
float vec3_dist_sq_xz(Vec3f *a, Vec3f *b);               // 8C0C57C4
unsigned char switch_flag_is_set_current_floor(unsigned short id);   // 8C03D3C4
void send_subcommand(void *p);                           // 8C036BEC
void LockOn_offer_object_as_target(void *e);             // 8C027090
void snd_play_se_at_pos(long se, Vec3f *pos, long a, long b);   // 8C05FF54
void snd_play_se_for_owner(long se, void *owner, Vec3f *pos, long a, long b);   // 8C0600D8
void radar_add_marker_with_angle(Vec3f *pos, unsigned long color, long angle, long a, long b);   // 8C103148
void TParticleCtrl_spawn_once(Vec3f *pos, long type);    // 8C0A7AE0
void TParticleCtrl_spawn_once_flags(Vec3f *p, long type, long flags);   // 8C0A7B4C
void cnk_model_set_texture_id(short *p, unsigned short id);   // 8C0345CC
void FUN_8c39ebd4(void);                                 // 8C39EBD4
void FUN_8c39ec04(void);                                 // 8C39EC04
void njSetTexture(void *t);                              // 8C38F718
void njPushMatrix(void *m);                              // 8C397D24
void njPushMatrixEx(void);                               // 8C397DA8
void njPopMatrixEx(void);                                // 8C397C50
void njTranslateEx(Vec3f *v);                            // 8C38F980
void njRotateY(void *m, long a);                         // 8C38AED0
void njScale(void *m, float x, float y, float z);        // 8C38B224
void njCalcVector(void *m, Vec3f *v, Vec3f *out);        // 8C3CB2CC
void njCnkSimpleDrawObject(NjObject *o);                 // 8C3B7656
void njCnkSimpleDrawMotion(NjObject *o, void *motion, float frame);   // 8C3BAD2A
void njSetConstantMaterial(float *argb);                 // 8C399030
void njSetConstantAttr(unsigned long a, unsigned long o);   // 8C399026
// @sym 8C0EEC38 TODecorBase_ctor
// @sym 8C0EECC8 TODecorBase_dtor
// @sym 8C0EEF58 TODoorBase_ctor
// @sym 8C0EEFAC TODoorBase_dtor
// @sym 8C11323C TOKey_ctor
// @sym 8C1132C4 TOKey_dtor
// @sym 8C113340 TOKey_init_switch_id
// @sym 8C113794 TOKey_offer_lock_on_target
// @sym 8C140F0C TOTrap_ctor
// @sym 8C140F70 TOTrap_dtor
// @sym 8C141F3C trap01_take_physical_damage
// @sym 8C14219C trap01_set_state
// @sym 8C084208 TObjContainerBase_ctor
// @sym 8C1294E4 TContainerAncient01_create
// @sym 8C0880F0 TObjChip_ctor
// @sym 8C0542B0 entity_list_remove
// @sym 8C043CAC entity_compute_center_point
// @sym 8C0524FC entity_collide_with_players
// @sym 8C0540C0 collision_hit_list_clear
// @sym 8C0345CC cnk_model_set_texture_id
// @sym 8C3BAD2A njCnkSimpleDrawMotion
// @sym 8C3B7656 njCnkSimpleDrawObject
// @sym 8C38B224 njScale
// @sym 8C38AED0 njRotateY
// @sym 8C39EC04 FUN_8c39ec04
// @sym 8C39EBD4 FUN_8c39ebd4

// ---- sons : banque 3 de se_jungle.mlt, dans l'ordre de EXTRA_SE (tools/dc/zone163.py) ------------------
#define SE_BREAK 0x30070        // GC 0x4BC16 : caisse ou piège brisé
#define SE_TRAP_OPEN 0x30071    // GC 0x4B71E
#define SE_KEY_ON 0x30072       // GC 0x4C611
#define SE_ALARM 0x30073        // GC 0x4C122
#define SE_HUM 0x30074          // GC 0x4BC21

// ---- objets ------------------------------------------------------------------------------------
struct Obj163 {                  // TObject + TObjBase (mêmes champs pour les bases TODecorBase et TObjAction)
    const char *name;                // +0x000
    unsigned short flags;            // +0x004
    char _pad_0006[0x18 - 0x06];
    void **vt;                       // +0x018
    unsigned short f_001C;
    unsigned short size;             // +0x01E
    unsigned short entity_id;        // +0x020
    char _pad_0022[0x28 - 0x22];
    void *texlist;                   // +0x028
    char _pad_002C[0x34 - 0x2C];
    unsigned long game_flags;        // +0x034
    NjObject *model;                 // +0x038
    Vec3f pos;                       // +0x03C
    char _pad_0048[0x64 - 0x48];
    long angle_y;                    // +0x064
    char _pad_0068[0x6C - 0x68];
    Vec3f scale;                     // +0x06C : param1..3
    Vec3f effect_pos;                // +0x078
    void *set_entry;                 // +0x084
    long param4, param5, param6;     // +0x088
    char _pad_0094[0xDC - 0x94];
    Sphere163 *spheres;              // +0x0DC
    char _pad_00E0[0x100 - 0xE0];
};
struct Door163 : Obj163 {
    long lock_switch_id, lock_mode;  // +0x100
    unsigned long door_flags;        // +0x108
    long switch_count;               // +0x10C, propre
};
struct Key163 : Obj163 {
    long switch_id;                  // +0x100
    float range;
    long switch_state, switch_on, delay, countdown, pending;
    float press_frame, light_frame;  // +0x11C, propres
};
struct Saw163 : Obj163 {
    char _pad_0100[0x104 - 0x100];
    long swing, swing_max, swing_step, pause, switch_id, alarm, k, cooldown;   // +0x104, propres
    float frame, light_frame;
};
struct Act163 : Obj163 {         // TObjAction (0x330 octets)
    char _pad_0100[0x30A - 0x100];
    short phase;                     // +0x30A
    char _pad_030C[0x324 - 0x30C];
    Vec3f center;                    // +0x324
};
struct Trap163 : Act163 {
    char _pad_0330[0x334 - 0x330];
    Act163 *target;                  // +0x334
    char _pad_0338[0x350 - 0x338];
    float detect_radius, hold_radius;   // +0x350
    unsigned short player_id;        // +0x358
    long is_visible;                 // +0x35C
    Hit163 hit;                      // +0x360, propres
    float frame, speed;
    long fuse, hidden;
};
struct Box163 : Act163 {
    char _pad_0330[0x37C - 0x330];
    long random_item;                // +0x37C
    long in_draw_range;              // +0x380
    long kind;                       // +0x384, propre : 0 TObjContainerJung, 1 TObjContainerJungEx
};
struct Nest163 : Act163 {        // TContainerAncient01
    char _pad_0330[0x35C - 0x330];
    float smoke_range;               // +0x35C : distance au carré
    char _pad_0360[0x378 - 0x360];
    long is_broken;                  // +0x378
};
struct Player163 : Act163 {
    char _pad_0330[0x37C - 0x330];
    unsigned long floor;             // +0x37C
};
Player163 *get_player_by_id(unsigned long id);           // 8C021EF8

typedef void (*Fn163)(void *);
typedef void (*FnRec163)(void *, void *);
typedef long (*FnView163)(void *, float, float);
typedef float (*FnHit163)(void *, void *, long, Hit163);
typedef float (*FnDmg163)(void *, void *, float);
#define VT163(o, n) ((o)->vt[2 + (n)])
#define VIEW163(o, d, r) (((FnView163)VT163(o, 11))((o), (d), (r)))

static BinModel *door_model, *key_model, *trap_model, *box_model[2];
extern BinModel *ext163_saw_model;                       // lu aussi par la scie de la Tour (ext/zone184)
BinModel *ext163_saw_model;
#define saw_model ext163_saw_model
static void *door_vt[2 + 22], *key_vt[2 + 25], *trap_vt[2 + 94], *saw_vt[2 + 16], *box_vt[2 + 89];

// ---- fichiers ------------------------------------------------------------------------------------
static const char *const door_m[] = { "fe_obj_beamdoa.nj", "fe_obj_beamdoa_singo.nj" };
static const char *const key_m[] = { "fe_obj_start_sw_naka.nj", "fe_obj_start_switch.nj" };
static const char *const key_a[] = { "fe_obj_start_sw_naka.njm", "fe_obj_start_switch.njm" };
static const char *const trap_m[] = { "obj_o_seaturigane2.nj", "obj_o_seaturigane2_hahen01.nj", "obj_o_seaturigane2_hahen02.nj" };
static const char *const trap_a[] = { "obj_o_seaturigane2.njm" };
static const char *const saw_m[] = { "fe_obj_nokogiri_2m.nj", "fe_obj_nokogiri_4m.nj", "fe_obj_sekigai_light_moto.nj",
                                     "fe_obj_sekigai2m_moto.nj", "fe_obj_sekigai4m_moto.nj" };
static const char *const saw_a[] = { "fe_obj_nokogiri_2m.njm", "fe_obj_nokogiri_4m.njm", "fe_obj_sekigai_light_moto.njm",
                                     "fe_obj_sekigai2m_moto.njm", "fe_obj_sekigai4m_moto.njm" };
static const char *const box0_m[] = { "fe_obj_hako01.nj", "fe_obj_hako01_hahen1.nj", "fe_obj_hako01_hahen2.nj", "fe_obj_hako01_light.nj" };
static const char *const box1_m[] = { "fe_obj_hako02.nj", "fe_obj_hako02_hahen1.nj", "fe_obj_hako02_hahen2.nj", "fe_obj_hako02_light.nj" };
static const char *const nest_m[] = { "obj_o_geenest01.nj", "obj_o_geenest02.nj" };
static const char *const nest_a[] = { "obj_o_geenest01.njm", "obj_o_geenest02.njm" };
// @bml163 bm_obj_beamdoa.bml zone163_door.bml
// @bml163 bm_obj_jungle_mkey.bml zone163_key.bml
// @bml163 bm_obj_seabed_turigane.bml zone163_trap.bml obj_seabed_turigane.gvm
// @bml163 bm_obj_jungle_nokogiri.bml zone163_saw.bml
// @bml163 bm_obj_hako01.bml zone163_box0.bml
// @bml163 fe_obj_hako02.bml zone163_box1.bml
// @bml163 bm_obj_geenest.bml zone163_nest.bml
static const BmlDesc163 door_bml = { "zone163_door.bml", door_m, 0, 2, 0 };
static const BmlDesc163 key_bml = { "zone163_key.bml", key_m, key_a, 2, 2 };
static const BmlDesc163 trap_bml = { "zone163_trap.bml", trap_m, trap_a, 3, 1 };
static const BmlDesc163 saw_bml = { "zone163_saw.bml", saw_m, saw_a, 5, 5 };
static const BmlDesc163 box_bml[2] = { { "zone163_box0.bml", box0_m, 0, 4, 0 }, { "zone163_box1.bml", box1_m, 0, 4, 0 } };
static const BmlDesc163 nest_bml = { "zone163_nest.bml", nest_m, nest_a, 2, 2 };

static BinModel *load163(const BmlDesc163 *d) {
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m == 0)
        return 0;
    TBinModel_load_bml(m, 1, d, 0, 0, 0);
    long ok = m->entry != 0 && (d->motion_count == 0 || m->motion != 0);
    for (long i = 0; ok && i < d->model_count; i++)
        ok = m->entry[i].object != 0;
    for (long i = 0; ok && i < d->motion_count; i++)
        ok = m->motion[i].motion != 0;
    if (ok)
        return m;
    TBinModel_release(m, 1);              // fichier absent ou illisible : pas d'objet de ce type
    return 0;
}

static void release163(BinModel **m) {
    if (*m)
        TBinModel_release(*m, 1);
    *m = 0;
}

static void copy_vt(void **to, void **from, long n) {
    for (long i = 0; i < n; i++)
        to[i] = from[i];
}

static void *dtor163(Obj163 *e, void **vt, void *(*base)(void *, short), short del) {
    if (e) {
        e->vt = vt;
        entity_list_remove(e);
        entity_free_collision_spheres(e);
        base(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

static void register163(Obj163 *e, Sphere163 *s) {
    entity_alloc_collision_spheres(e, s, 1);
    entity_update_collision_spheres(e);
    entity_register(e);
}

static void advance163(float *f, const NjMotion *m, long loop) {
    float last = (float)(m->frames - 1);
    *f += 1.0f;
    if (*f > last)
        *f = loop ? 0.0f : last;
}

// Défilement en v des bandes d'une texture. cnk_scroll_uv_by_texture_id (8C0344F0) ne convient pas : elle attend la bande
// juste après le morceau de texture ; dans les modèles convertis un morceau de couleur les sépare, et elle sort du modèle.
// *phase reste dans 0..255 : les coordonnées ne débordent jamais.
void ext163_scroll_v(short *p, unsigned short id, long speed, long *phase) {
    long next = (*phase + speed) & 0xFF, dv = next - *phase, on = 0;
    *phase = next;
    for (;;) {
        long c = *p & 0xFF;
        if (c == 0xFF)
            return;
        if (c < 8) {                                   // réglage seul
            p++;
            continue;
        }
        if (c < 16) {                                  // texture
            on = (p[1] & 0x1FFF) == id;
            p += 2;
            continue;
        }
        if (on && (c == 0x41 || c == 0x42)) {          // bandes {n° de sommet, u, v}
            short *q = p + 3;
            for (long n = p[2] & 0x3FFF; n; n--) {
                long k = *q++;
                for (k = k < 0 ? -k : k; k; k--, q += 3)
                    q[2] += (short)dv;
            }
        }
        p += 2 + (unsigned short)p[1];
    }
}

static void begin163(Obj163 *e, void *texlist) {
    njSetTexture(texlist);
    njPushMatrixEx();
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
}

// ---- porte : ouverte quand les interrupteurs param4 .. param4 + param5 - 1 sont posés ------------------------
// Textures du PVM (ordre contrôlé par tools/dc/zone163.py) : voyant rouge 1, bleu 2 ; faisceau rouge 7, bleu 8.
static Sphere163 door_sphere = { 0.0f, 20.0f, 0.0f, 10.0f, 30.0f, 1, 0x20003 };
static unsigned long door_frame;
static long door_scroll;

static void *door_dtor(Door163 *e, short del) { return dtor163(e, door_vt, TODoorBase_dtor, del); }

void ext163_door_update_lock(Door163 *e) {
    long open = 1;
    for (long i = 0; i < e->switch_count; i++)
        if (switch_flag_is_set_current_floor((unsigned short)(e->lock_switch_id + i)) != 1)
            open = 0;
    if (door_force_closed)
        open = 0;
    if (open) {
        e->door_flags |= 1;
        entity_set_collision_flags(e, 0, 0x10);
    } else {
        e->door_flags &= ~1;
        entity_clear_collision_flags(e, 0, 0x10);
    }
}

static void door_run_task(Door163 *e) {
    ext163_door_update_lock(e);
    radar_add_marker_with_angle(&e->pos, (e->door_flags & 1) ? 0xFF00FF00 : 0xFFFF0000, e->angle_y, 0, 0);
}

static void door_render(Door163 *e) {
    if (!VIEW163(e, 650.0f, 30.0f))
        return;
    NjObject *lamp = door_model->entry[1].object->child;
    short *beam = lamp->sibling->model->plist;
    unsigned short tex = (e->door_flags & 1) ? 8 : 7;
    cnk_model_set_texture_id(beam, tex);
    if (door_frame != frame_counter) {
        door_frame = frame_counter;
        ext163_scroll_v(beam, tex, -10, &door_scroll);
    }
    for (long i = 0; i < 4 && lamp; i++, lamp = lamp->child) {
        long on = i >= e->switch_count || switch_flag_is_set_current_floor((unsigned short)(e->lock_switch_id + i)) == 1;
        cnk_model_set_texture_id(lamp->model->plist, on ? 2 : 1);
    }
    begin163(e, door_model->entry[0].texlist);
    njCnkSimpleDrawObject(door_model->entry[0].object);
    FUN_8c39ebd4();
    njCnkSimpleDrawObject(door_model->entry[1].object);
    FUN_8c39ec04();
    njPopMatrixEx();
}

void *ext163_door_create(void *rec) {
    Door163 *e = door_model ? (Door163 *)THeap_heap_alloc(obj_heap, sizeof(Door163)) : 0;
    if (e == 0)
        return 0;
    TODoorBase_ctor(e, tl_05);
    e->vt = door_vt;
    e->name = "TObjDoorJung";
    e->size = sizeof(Door163);
    ((FnRec163)VT163(e, 6))(e, rec);
    register163(e, &door_sphere);
    e->lock_switch_id = e->param4;
    e->switch_count = e->param5 < 0 ? 0 : e->param5 > 4 ? 4 : e->param5;
    return e;
}

void ext163_door_load_assets(void) {
    door_model = load163(&door_bml);
    door_frame = 0;
    door_scroll = 0;
    copy_vt(door_vt, TODoorBase_vtable, 2 + 22);
    door_vt[2 + 0] = (void *)door_dtor;
    door_vt[2 + 1] = (void *)door_run_task;
    door_vt[2 + 2] = (void *)door_render;
}
void ext163_door_release_assets(void) { release163(&door_model); }

// ---- grand bouton ---------------------------------------------------------------------------------
// GC : pose un drapeau de quête de la sauvegarde (0x46..0x48, porte principale du Centre de contrôle, absente ici).
// DC : un interrupteur d'étage (param4, choisi par zone163.py), pour ne rien écrire dans la sauvegarde.
static Sphere163 key_sphere = { 0.0f, 10.0f, 0.0f, 5.0f, 5.0f, 0, 0x60003 };

static void *key_dtor(Key163 *e, short del) { return dtor163(e, key_vt, TOKey_dtor, del); }
static void key_on_switch_on(Key163 *e) { snd_play_se_at_pos(SE_KEY_ON, &e->pos, 0, 0); }
static void key_on_switch_off(Key163 *e) {}
static void key_update_on(Key163 *e) {
    advance163(&e->press_frame, key_model->motion[1].motion, 0);
    advance163(&e->light_frame, key_model->motion[0].motion, 1);
}

static void key_render(Key163 *e) {
    if (!VIEW163(e, 400.0f, 20.0f))
        return;
    begin163(e, key_model->entry[1].texlist);
    if (e->switch_on == 1) {
        njCnkSimpleDrawMotion(key_model->entry[1].object, key_model->motion[1].motion, e->press_frame);
        FUN_8c39ebd4();
        njCnkSimpleDrawMotion(key_model->entry[0].object, key_model->motion[0].motion, e->light_frame);
        FUN_8c39ec04();
    } else
        njCnkSimpleDrawObject(key_model->entry[1].object);
    njPopMatrixEx();
}

void *ext163_key_create(void *rec) {
    Key163 *e = key_model ? (Key163 *)THeap_heap_alloc(obj_heap, sizeof(Key163)) : 0;
    if (e == 0)
        return 0;
    TOKey_ctor(e, tl_05);
    e->vt = key_vt;
    e->name = "TOKeyJungleMain";
    e->size = sizeof(Key163);
    e->press_frame = 0.0f;
    e->light_frame = 0.0f;
    ((FnRec163)VT163(e, 6))(e, rec);
    TOKey_init_switch_id(e);
    register163(e, &key_sphere);
    return e;
}

void ext163_key_load_assets(void) {
    key_model = load163(&key_bml);
    copy_vt(key_vt, TOKey_vtable, 2 + 25);
    key_vt[2 + 0] = (void *)key_dtor;
    key_vt[2 + 2] = (void *)key_render;
    key_vt[2 + 17] = (void *)key_update_on;
    key_vt[2 + 18] = (void *)TOKey_offer_lock_on_target;      // update_off
    key_vt[2 + 19] = (void *)key_on_switch_on;
    key_vt[2 + 20] = (void *)key_on_switch_off;
}
void ext163_key_release_assets(void) { release163(&key_model); }

// ---- piège suspendu : se referme, retient le joueur, puis explose ------------------------------------------
static Sphere163 trap_sphere = { 0.0f, 20.0f, 0.0f, 14.0f, 0.0f, 0, 0x10023E04 };
static unsigned long trap_frame;
static long trap_scroll;

static void *trap_dtor(Trap163 *e, short del) { return dtor163(e, trap_vt, TOTrap_dtor, del); }

static void trap_update_tracking(Trap163 *e) {                 // fermeture
    float last = (float)(trap_model->motion[0].motion->frames - 1);
    e->frame += e->speed;
    if (e->frame <= last)
        return;
    e->frame = last;
    e->phase = 3;
    entity_compute_center_point(e);
    entity_clear_collision_flags(e, 0, 0x10003E04);
    entity_set_collision_flags(e, 0, 0x10003);
    e->game_flags &= ~0x40000;
    e->target = 0;
    e->player_id = entity_find_nearest_player_in_view(e, 0, e->detect_radius);
    if (e->player_id == 0xFFFF)
        return;
    Player163 *p = get_player_by_id(e->player_id);
    if (p) {
        e->hold_radius -= p->spheres->radius;
        if (vec3_dist_sq_xz(&p->pos, &e->pos) < e->hold_radius * e->hold_radius) {
            e->target = p;
            if (e->player_id == local_slot) {
                player_send_impose_hold(p, &e->pos, -1, e->hold_radius);
                p->game_flags |= 0x20000;                      // comme TOTrapAncient01, qui l'efface à la libération
            }
            snd_play_se_at_pos(SE_TRAP_OPEN, &e->pos, 0, 0);
            return;
        }
    }
    e->player_id = 0xFFFF;
}

static void trap_update_holding(Trap163 *e) {                  // mèche, puis explosion
    if (--e->fuse < 0) {
        e->spheres->radius = 15.0f;
        entity_set_collision_flags(e, 0, 0x200);
        collision_hit_list_clear();
        entity_collide_with_players(e);
        for (long i = 0; i < 16 && collision_hit_list[i]; i++) {
            Act163 *o = (Act163 *)collision_hit_list[i];
            ((FnHit163)VT163(o, 25))(o, e, 0, e->hit);
            if (e->hit.kind < 5)
                ((FnDmg163)VT163(o, 27))(o, e, 0.0f);
        }
        trap01_take_physical_damage(e, e->target, 1.0f);
    }
    LockOn_offer_object_as_target(e);
}

static void trap_spawn_break_effects(Trap163 *e) {
    static const float at[6][3] = { { 9.0f, 21.0f, 9.0f }, { 9.0f, 21.0f, -9.0f }, { -9.0f, 21.0f, 9.0f },
                                    { -9.0f, 21.0f, -9.0f }, { -4.0f, 0.0f, -4.0f }, { 4.0f, 0.0f, 4.0f } };
    for (long i = 0; i < 6; i++) {
        Vec3f d;
        d.x = at[i][0];
        d.y = 0.0f;
        d.z = at[i][2];
        njPushMatrix(_nj_unit_matrix_);
        njRotateY(0, e->angle_y);
        njCalcVector(0, &d, &d);
        njPopMatrixEx();
        Vec3f p = e->pos;
        p.x += d.x;
        p.z += d.z;
        TParticleCtrl_spawn_once(&p, 0x8B);
        p.y += at[i][1];
        Chip163 c = { 0.54f, 0.07f, 0.54f, { 0.0f, 0.0f, 0.0f }, { 2.5f, 6.5f, 2.5f }, { 0x300, 0x250, 0x300 }, 1, 60,
                      0.0f, 1.0f, 0, 0, 14 };
        c.start = p;
        c.ground_y = e->pos.y;
        c.object = trap_model->entry[i < 4 ? 2 : 1].object;
        c.texlist = trap_model->entry[0].texlist;
        void *o = THeap_heap_alloc(obj_heap, 0x78);
        if (o)
            TObjChip_ctor(o, tl_06, &c);
    }
    snd_play_se_at_pos(SE_BREAK, &e->pos, 0, 0);
}

static void trap_render(Trap163 *e) {
    e->is_visible = VIEW163(e, 400.0f, 20.0f);
    if (e->is_visible != 1 || e->phase > 3)
        return;
    NjObject *o = trap_model->entry[0].object;
    unsigned long s3d = _nj_control_3d_flag_, sand = _nj_constant_attr_and_, sor = _nj_constant_attr_or_;
    long ghost = e->hidden && e->phase < 2;                   // GC : réfraction ; ici un voile translucide
    if (ghost) {
        float mat[4] = { -0.8f, 0.0f, 0.0f, 0.0f };
        _nj_control_3d_flag_ |= 0x820;
        njSetConstantMaterial(mat);
        njSetConstantAttr(0xFF00, 0x800);
    }
    if (trap_frame != frame_counter) {
        trap_frame = frame_counter;
        NjObject *light = o->child;
        while (light->sibling)
            light = light->sibling;
        ext163_scroll_v(light->model->plist, 0, -20, &trap_scroll);
    }
    begin163(e, trap_model->entry[0].texlist);
    if (e->phase < 2)
        njCnkSimpleDrawObject(o);
    else
        njCnkSimpleDrawMotion(o, trap_model->motion[0].motion, e->frame);
    njPopMatrixEx();
    if (ghost) {
        _nj_constant_attr_and_ = sand;
        _nj_constant_attr_or_ = sor;
        _nj_control_3d_flag_ = s3d;
    }
}

static long clamp163(long v, long lo, long hi) { return v < lo ? lo : v > hi ? hi : v; }

void *ext163_trap_create(void *rec) {
    static const float by_difficulty[4] = { 1.0f, 2.0f, 3.0f, 6.0f };     // GC 8017903C
    Trap163 *e = trap_model ? (Trap163 *)THeap_heap_alloc(obj_heap, sizeof(Trap163)) : 0;
    if (e == 0)
        return 0;
    TOTrap_ctor(e, tl_05);
    e->vt = trap_vt;
    e->name = "TOTrapSeabed01";
    e->size = sizeof(Trap163);
    e->target = 0;
    ((FnRec163)VT163(e, 6))(e, rec);
    e->model = trap_model->entry[0].object;
    e->texlist = trap_model->entry[0].texlist;
    e->phase = 0;
    e->detect_radius = 15.0f;
    e->hold_radius = 15.0f;
    e->frame = 0.0f;
    e->speed = e->scale.x < 0.1f ? 0.1f : e->scale.x > 10.0f ? 10.0f : e->scale.x;
    e->fuse = clamp163(e->param4, 1, 60) * 30;
    e->hidden = e->param5 > 0;
    e->hit.kind = clamp163(e->param6, 0, 5);
    e->hit.damage = (e->scale.y < 0.0f ? 0.0f : e->scale.y) * by_difficulty[difficulty & 3];
    register163(e, &trap_sphere);
    e->game_flags |= 0x60040000;
    return e;
}

void ext163_trap_load_assets(void) {
    trap_model = load163(&trap_bml);
    trap_frame = 0;
    trap_scroll = 0;
    copy_vt(trap_vt, TOTrap_vtable, 2 + 94);
    trap_vt[2 + 0] = (void *)trap_dtor;
    trap_vt[2 + 2] = (void *)trap_render;
    trap_vt[2 + 5] = (void *)trap01_set_state;
    trap_vt[2 + 24] = (void *)trap01_take_physical_damage;
    trap_vt[2 + 88] = (void *)trap_update_tracking;
    trap_vt[2 + 89] = (void *)trap_update_holding;
    trap_vt[2 + 92] = (void *)trap_spawn_break_effects;
}
void ext163_trap_release_assets(void) { release163(&trap_model); }

// ---- barrière infrarouge tournante : touchée, elle pose l'interrupteur param4 (param5 des pièges 0x0167) -----
static Sphere163 saw_sphere = { 0.0f, 0.0f, 0.0f, 3.0f, 0.0f, 0, 0x20803 };

static void *saw_dtor(Saw163 *e, short del) { return dtor163(e, saw_vt, TODecorBase_dtor, del); }

// Le faisceau va du pied vers -X dans le repère de la barrière (2 à 18 ou 2 à 38 unités, rayon 2 comme sur GC).
long ext163_saw_touches(Saw163 *e, Vec3f *p, float radius) {
    Vec3f d;
    d.x = -1.0f;
    d.y = 0.0f;
    d.z = 0.0f;
    njPushMatrix(_nj_unit_matrix_);
    njRotateY(0, e->angle_y + e->swing);
    njCalcVector(0, &d, &d);
    njPopMatrixEx();
    float dx = p->x - e->pos.x, dy = p->y - e->pos.y, dz = p->z - e->pos.z;
    float along = dx * d.x + dz * d.z, side = dx * d.z - dz * d.x, reach = radius + 2.0f;
    return along > 2.0f && along < (e->k ? 38.0f : 18.0f) && side < reach && side > -reach && dy < 30.0f && dy > -30.0f;
}

void ext163_saw_swing(Saw163 *e) {
    if (e->alarm) {                                            // revient au repos et y reste
        long s = e->swing_step < 0 ? -e->swing_step : e->swing_step;
        e->swing_step = s;
        e->swing = e->swing - s < 0 ? 0 : e->swing - s;
        return;
    }
    if (e->pause > 0) {
        e->pause--;
        return;
    }
    e->swing += e->swing_step;
    if (e->swing < 0) {
        e->swing = 0;
        e->swing_step = -e->swing_step;
        e->pause = (e->param6 & 0xFFFF) * 30;
    }
    if (e->swing > e->swing_max) {
        e->swing = e->swing_max;
        e->swing_step = -e->swing_step;
    }
}

static void saw_run_task(Saw163 *e) {
    advance163(&e->frame, saw_model->motion[3 + e->k].motion, 1);
    advance163(&e->light_frame, saw_model->motion[2].motion, 1);
    ext163_saw_swing(e);
    snd_play_se_for_owner(SE_HUM, e, &e->pos, 0, 0);
    e->alarm = switch_flag_is_set_current_floor((unsigned short)e->switch_id) == 1;
    if (e->alarm) {
        snd_play_se_for_owner(SE_ALARM, e, &e->pos, 0, 0);
        return;
    }
    if (e->cooldown > 0) {
        e->cooldown--;
        return;
    }
    Player163 *p = get_player_by_id(local_slot);
    if (p && p->floor == current_floor && p->spheres && ext163_saw_touches(e, &p->pos, p->spheres->radius)) {
        Msg6x05 m;
        m.cmd = 5;
        m.size = 3;
        m.client = 0xFFFF;
        m.f_0004 = 0;
        m.f_0006 = 0;
        m.id = (short)e->switch_id;
        m.floor = (signed char)current_floor;
        m.mode = 1;
        send_subcommand(&m);
        e->cooldown = 150;
    }
}

static void saw_render(Saw163 *e) {
    if (!VIEW163(e, 400.0f, 50.0f))
        return;
    begin163(e, saw_model->entry[3].texlist);
    njRotateY(0, e->swing);
    FUN_8c39ebd4();
    njCnkSimpleDrawMotion(saw_model->entry[3 + e->k].object, saw_model->motion[3 + e->k].motion, e->frame);
    if (e->alarm)
        njCnkSimpleDrawMotion(saw_model->entry[2].object, saw_model->motion[2].motion, e->light_frame);
    FUN_8c39ec04();
    njPopMatrixEx();
}

void *ext163_saw_create(void *rec) {
    Saw163 *e = saw_model ? (Saw163 *)THeap_heap_alloc(obj_heap, sizeof(Saw163)) : 0;
    if (e == 0)
        return 0;
    TODecorBase_ctor(e, tl_05);
    e->vt = saw_vt;
    e->name = "TOTrapChainSawKey";
    e->size = sizeof(Saw163);
    ((FnRec163)VT163(e, 6))(e, rec);
    e->swing = 0;
    e->pause = 0;
    e->cooldown = 0;
    e->frame = 0.0f;
    e->light_frame = 0.0f;
    e->switch_id = clamp163(e->param4 & 0xFFFF, 0, 0xFF);
    e->alarm = switch_flag_is_set_current_floor((unsigned short)e->switch_id) == 1;
    e->swing_max = (unsigned long)e->param5 >> 16;
    e->swing_step = e->param5 & 0xFFFF;
    e->k = clamp163((long)e->scale.z, 0, 1);
    register163(e, &saw_sphere);
    return e;
}

void ext163_saw_load_assets(void) {
    saw_model = load163(&saw_bml);
    copy_vt(saw_vt, TODecorBase_vtable, 2 + 16);
    saw_vt[2 + 0] = (void *)saw_dtor;
    saw_vt[2 + 1] = (void *)saw_run_task;
    saw_vt[2 + 2] = (void *)saw_render;
}
void ext163_saw_release_assets(void) { release163(&saw_model); }

// ---- caisses ------------------------------------------------------------------------------------
static void box_set_state(Box163 *e, short *msg, long effects) {
    if (*msg != 1)
        return;
    if (effects) {
        ((Fn163)VT163(e, 86))(e);
        box_request_item_drop(e, &e->pos, e->kind ? e->random_item : 1);
    }
    entity_clear_collision_flags(e, 0, 1);
    entity_mark_set_entry_cleared(e);
    e->flags |= 1;
    e->phase = 1;
}

static void box_open(Box163 *e) {
    if (e->phase == 1)
        return;
    static const Chip163 chips[2][2] = {
        { { 0.5f, 0.03f, 0.3f, { 0.0f, 0.0f, 0.0f }, { 3.0f, 6.0f, 3.0f }, { 0x800, 0x100, 0x800 }, 4, 50, 0.0f, 0.8f, 0, 0, 6 },
          { 0.5f, 0.03f, 0.2f, { 0.0f, 0.0f, 0.0f }, { 3.5f, 6.0f, 3.5f }, { 0x400, 0x100, 0x400 }, 4, 50, 0.0f, 0.7f, 0, 0, 6 } },
        { { 0.5f, 0.07f, 0.26f, { 0.0f, 0.0f, 0.0f }, { 5.0f, 5.0f, 5.0f }, { 0x400, 0x100, 0x400 }, 5, 50, 0.0f, 0.6f, 0, 0, 6 },
          { 0.5f, 0.07f, 0.26f, { 0.0f, 0.0f, 0.0f }, { 4.0f, 4.5f, 4.0f }, { 0x200, 0x100, 0x200 }, 6, 50, 0.0f, 0.5f, 0, 0, 6 } } };
    BinModel *m = box_model[e->kind];
    TParticleCtrl_spawn_once_flags(&e->pos, 0x45, 0x40);
    TParticleCtrl_spawn_once_flags(&e->pos, 0x46, 0x40);
    for (long i = 0; i < 2; i++) {
        Chip163 c = chips[e->kind][i];
        c.start = e->pos;
        c.ground_y = e->pos.y;
        c.object = m->entry[1 + i].object;
        c.texlist = m->entry[0].texlist;
        void *o = THeap_heap_alloc(obj_heap, 0x78);
        if (o)
            TObjChip_ctor(o, tl_05, &c);
    }
    snd_play_se_at_pos(SE_BREAK, &e->pos, 0, 0);
}

static void box_draw(Box163 *e) {
    if (e->phase != 0)
        return;
    BinModel *m = box_model[e->kind];
    begin163(e, m->entry[0].texlist);
    njScale(0, 0.85f, 0.85f, 0.85f);
    njCnkSimpleDrawObject(m->entry[0].object);
    FUN_8c39ebd4();
    njCnkSimpleDrawObject(m->entry[3].object);
    FUN_8c39ec04();
    njPopMatrixEx();
}

static void *box_create(void *rec, long kind) {
    Box163 *e = box_model[kind] ? (Box163 *)THeap_heap_alloc(obj_heap, sizeof(Box163)) : 0;
    if (e == 0)
        return 0;
    TObjContainerBase_ctor(e, tl_05, rec);
    e->vt = box_vt;
    e->name = kind ? "TObjContainerJungEx" : "TObjContainerJung";
    e->size = sizeof(Box163);
    e->kind = kind;
    e->phase = 0;
    e->game_flags |= 0x60000000;
    entity_alloc_collision_spheres(e, container_spheres, 1);
    entity_register(e);
    e->effect_pos = e->pos;
    e->center = e->pos;
    e->effect_pos.y += container_spheres[0].y;
    return e;
}

void *ext163_box_create(void *rec) { return box_create(rec, 0); }
void *ext163_box_ex_create(void *rec) { return box_create(rec, 1); }

void ext163_box_load_assets(void) {
    box_model[0] = load163(&box_bml[0]);
    box_model[1] = load163(&box_bml[1]);
    copy_vt(box_vt, TObjContainerItem_vtable, 2 + 89);       // destructeur : celui de TObjContainerItem
    box_vt[2 + 5] = (void *)box_set_state;
    box_vt[2 + 86] = (void *)box_open;
    box_vt[2 + 88] = (void *)box_draw;
}
void ext163_box_release_assets(void) {
    release163(&box_model[0]);
    release163(&box_model[1]);
}

// ---- nid fumant : classe DC TContainerAncient01, modèle GC ----------------------------------------------------
// Sa fumée (TContainerAncient01::push_players, 8C129D20) ne vise que les joueurs dont l'étage égale le numéro de zone :
// ici l'étage est 0x11 et la zone 0x12, donc personne. ext163_nest_smoke la refait avec le bon étage.
static void *nest_vt[2 + NEST_SLOTS];

void ext163_nest_smoke(Nest163 *e) {
    for (unsigned long i = 0; i < num_players; i++) {
        Player163 *p = get_player_by_id(i);
        if (p && p->floor == current_floor && !(p->game_flags & 1) && vec3_dist_sq_xz(&e->pos, &p->pos) < e->smoke_range) {
            Hit163 h;
            h.kind = 15;
            h.damage = 100.0f;
            ((FnHit163)VT163(p, 25))(p, e, 0, h);
        }
    }
}

static void nest_run_task(Nest163 *e) {
    long smoking = !e->is_broken && e->phase == 2;
    ((Fn163)TContainerAncient01_vtable[2 + 1])(e);
    if (smoking)
        ext163_nest_smoke(e);
}

void ext163_nest_load_assets(void) {
    TContainerAncient01_model = load163(&nest_bml);
    copy_vt(nest_vt, TContainerAncient01_vtable, 2 + NEST_SLOTS);
    nest_vt[2 + 1] = (void *)nest_run_task;
}
void ext163_nest_release_assets(void) { release163(&TContainerAncient01_model); }

void *ext163_nest_create(void *rec) {
    Nest163 *e = TContainerAncient01_model ? (Nest163 *)TContainerAncient01_create(rec) : 0;
    if (e)
        e->vt = nest_vt;
    return e;
}

// ---- ressources des objets de la zone ----------------------------------------------------------------------
struct AE163 { unsigned long load; unsigned long release; };
#define OBJ_ASSETS_TEMPLE 20    // paires recopiées de 8C2F8C00 (area_object_asset_lists[0x11]), relues par zone163.py
AE163 ext163_object_assets[OBJ_ASSETS_TEMPLE + 9] = {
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
    { 0, 0 },
};

}
