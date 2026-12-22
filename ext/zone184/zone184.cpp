// Phase 184 (docs/dc/298-tour.md) : la Tour du GC (map_jungle07), variante 17 de la zone 0x12.
//
//   - init et libération propres : sons se_tower.mlt, archive gsl_tower.gsl (fichiers DC des objets), objets de la jungle
//     (ext/zone163), monstres de la Tour seulement ;
//   - 0x02B9 téléporteur forcé (GC TObjMapForceWarp) : classe DC TObjMapWarp, sans modèle, qui emmène au contact et affiche
//     le numéro du niveau ;
//   - 0x020F scie à dégâts (GC TOTrapChainSawDamage) : sœur de la barrière 0x0210, dont elle partage le modèle ;
//   - 0x0223 aquarium et caisses de laboratoire (GC TObjSeabedSuiso_CH) : décor plein.
// Réécriture d'après le comportement lu dans PsoV3.dol ; aucun code GC n'est recopié.
// @flags -O4

extern "C" {

struct Vec3f { float x, y, z; };
struct NjObject;
struct NjMotion { void *mdata; unsigned long frames; };
struct BmlEntry { long flags, f_0004; NjObject *object; void *texlist; };
struct MotionEntry { long f_0000; NjMotion *motion; };
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
struct BmlDesc184 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
struct Sphere184 { float x, y, z, radius, height; long shape; unsigned long flags; long f_001C[4]; };   // 0x2C
struct Hit184 { long kind; float damage; };
struct AE184 { void (*load)(void); void (*release)(void); };
struct PE184 { unsigned long load, release; };

struct THeap;
extern THeap *obj_heap;                                  // 8C4EA2E0
extern void *tl_05;                                      // 8C45C998
extern void *tl_07;                                      // 8C45C9A0 : fenêtres et textes
extern unsigned long difficulty;                         // 8C480EC0
extern unsigned long use_ultimate_maps;                  // 8C45C920
extern unsigned long current_floor;                      // 8C45C904
extern unsigned long local_slot;                         // 8C428D48
extern void *TODecorBase_vtable[];                       // 8C2735A0
extern void *TObjMapWarp_vtable[];                       // 8C27068C
// @sym 8C45C998 tl_05
// @sym 8C45C9A0 tl_07
// @sym 8C2735A0 TODecorBase_vtable
// @sym 8C27068C TObjMapWarp_vtable

void *THeap_heap_alloc(THeap *h, unsigned long n);       // 8C122AC8
void THeap_heap_free(THeap *h, void *p);                 // 8C122B3C
void *syMalloc_wrap(unsigned long n);                    // 8C011ECC
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
void TBinModel_release(void *m, long a);                 // 8C03DF84
void *TObject_ctor(void *o, void *parent);               // 8C0330E4
void *TObject_dtor(void *o, short del);                  // 8C03311C
void *TODecorBase_ctor(void *o, void *parent);           // 8C0EEC38
void *TODecorBase_dtor(void *o, short del);              // 8C0EECC8
void *TObjMapWarp_ctor(void *o, void *parent, void *rec);   // 8C088B24
void *TObjMapWarp_dtor(void *o, short del);              // 8C088C44
void map_warp_check_player_interaction(void *w);         // 8C088D54
void entity_alloc_collision_spheres(void *e, Sphere184 *s, long n);   // 8C0523F4
void entity_free_collision_spheres(void *e);             // 8C052480
void entity_update_collision_spheres(void *e);           // 8C053FCC
void entity_register(void *e);                           // 8C054290
unsigned short entity_list_remove(void *e);              // 8C0542B0
unsigned char switch_flag_is_set_current_floor(unsigned short id);   // 8C03D3C4
void snd_play_se_for_owner(long se, void *owner, Vec3f *pos, long a, long b);   // 8C0600D8
void draw_text_at(const char *s, unsigned long color, float x, float y);   // 8C04B58C
unsigned long text_get_max_line_width(const char *s);    // 8C04BC38
void njSetTexture(void *t);                              // 8C38F718
void njPushMatrix(void *m);                              // 8C397D24
void njCalcVector(void *m, Vec3f *v, Vec3f *out);        // 8C3CB2CC
extern float _nj_unit_matrix_[16];                       // 8C411000
void njPushMatrixEx(void);                               // 8C397DA8
void njPopMatrixEx(void);                                // 8C397C50
void njTranslateEx(Vec3f *v);                            // 8C38F980
void njRotateY(void *m, long a);                         // 8C38AED0
void njCnkSimpleDrawObject(NjObject *o);                 // 8C3B7656
void njCnkSimpleDrawMotion(NjObject *o, void *motion, float frame);   // 8C3BAD2A
// @sym 8C0330E4 TObject_ctor
// @sym 8C03311C TObject_dtor
// @sym 8C0EEC38 TODecorBase_ctor
// @sym 8C0EECC8 TODecorBase_dtor
// @sym 8C088B24 TObjMapWarp_ctor
// @sym 8C088C44 TObjMapWarp_dtor
// @sym 8C088D54 map_warp_check_player_interaction
// @sym 8C0542B0 entity_list_remove
// @sym 8C04B58C draw_text_at
// @sym 8C04BC38 text_get_max_line_width
// @sym 8C38AED0 njRotateY
// @sym 8C3B7656 njCnkSimpleDrawObject
// @sym 8C3BAD2A njCnkSimpleDrawMotion

int snd_load_se_bank_file(const char *name);             // 8C05FBD8
void area_load_shared_assets(void);                      // 8C122EC8
void area_create_common_objects(void);                   // 8C122F68
void area_apply_light_params(void);                      // 8C013FC8
void lights_setup_from_params(const void *entry);        // 8C0142D8
void call_init_table(const void *t, long bytes);         // 8C013620
void call_release_table(const void *t, long bytes);      // 8C01364C
void gsl_open_archive(const char *name);                 // 8C1A863C
void gsl_close_archive(void);                            // 8C1A8708
void snd_stop_bgm(void);                                 // 8C100894
void snd_stop_se_streams(void);                          // 8C100998
void area_release_shared_assets(void);                   // 8C122F18
void battle_param_load(void);                            // 8C179A10
// @sym 8C013620 call_init_table
// @sym 8C01364C call_release_table
// @sym 8C1A863C gsl_open_archive
// @sym 8C100894 snd_stop_bgm
// @sym 8C100998 snd_stop_se_streams
// @sym 8C122F18 area_release_shared_assets
// @sym 8C179A10 battle_param_load

long ext166_variant(void);
void ext182_area_init(void);
void ext182_area_release(void);
void ext175_battle_params(void);
extern const unsigned long *const ext152_light;
extern const PE184 ext163_object_assets[];               // finie par deux zéros
extern BinModel *ext163_saw_model;
extern const AE184 ext184_enemy_assets[];                // monstres de la Tour, finie par deux zéros (enemies184.cpp)

#define VAR_TOWER 17
#define SE_SAW 0x30073                                   // GC 0x4C122 : déjà la barrière infrarouge

struct Obj184 {                      // TObject + TObjBase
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
    char _pad_0068[0x6C - 0x68];
    Vec3f scale;                     // +0x06C : param1..3
    char _pad_0078[0x88 - 0x78];
    long param4, param5, param6;     // +0x088
    char _pad_0094[0xDC - 0x94];
    Sphere184 *spheres;              // +0x0DC
    char _pad_00E0[0xE8 - 0xE0];
    Obj184 *prompt;                  // +0x0E8 : TObjMapWarp seulement
    char _pad_00EC[0x120 - 0xEC];
};
struct Player184 : Obj184 {
    char _pad_0120[0x37C - 0x120];
    unsigned long floor;             // +0x37C
};
Player184 *get_player_by_id(unsigned long id);           // 8C021EF8
typedef void (*FnRec184)(void *, void *);
typedef long (*FnView184)(void *, float, float);
typedef float (*FnHit184)(void *, void *, long, Hit184);
typedef float (*FnDmg184)(void *, void *, float);
#define VT184(o, n) ((o)->vt[2 + (n)])

static BinModel *load184(const BmlDesc184 *d) {
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m == 0)
        return 0;
    TBinModel_load_bml(m, 1, d, 0, 0, 0);
    long ok = m->entry != 0 && m->motion != 0;
    for (long i = 0; ok && i < d->model_count; i++)
        ok = m->entry[i].object != 0;
    for (long i = 0; ok && i < d->motion_count; i++)
        ok = m->motion[i].motion != 0;
    if (ok)
        return m;
    TBinModel_release(m, 1);                             // fichier absent ou illisible : pas d'objet de ce type
    return 0;
}

static void copy_vt(void **to, void **from, long n) {
    for (long i = 0; i < n; i++)
        to[i] = from[i];
}

static void *decor_dtor(Obj184 *e, void **vt, short del) {
    if (e) {
        e->vt = vt;
        entity_list_remove(e);
        entity_free_collision_spheres(e);
        TODecorBase_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}

// ---- numéro du niveau : attend 25 images, paraît, reste 91 images, s'efface (GC TObjWarpString) -----------------
struct Text184 {                     // TObject
    const char *name;
    unsigned short flags;            // +0x004
    char _pad_0006[0x18 - 0x06];
    void **vt;                       // +0x018
    unsigned short f_001C;
    unsigned short size;             // +0x01E
    long state, wait;                // +0x020
    float alpha;
    char text[12];
};
static void *text_vt[2 + 8], *warp_vt[2 + 24];

static void *text_dtor(Text184 *t, short del) {
    if (t) {
        t->vt = text_vt;
        TObject_dtor(t, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, t);
    }
    return t;
}

void ext184_text_run_task(Text184 *t) {
    if (t->state == 0 || t->state == 2) {
        if (--t->wait < 0)
            t->state++;
    } else if (t->state == 1) {
        t->alpha += 10.0f;
        if (t->alpha > 255.0f) {
            t->alpha = 255.0f;
            t->state = 2;
            t->wait = 90;
        }
    } else {
        t->alpha -= 10.0f;
        if (t->alpha < 0.0f) {
            t->alpha = 0.0f;
            t->flags |= 1;                               // à détruire
        }
    }
}

static void text_render(Text184 *t) {
    unsigned long a = (unsigned long)(long)t->alpha << 24;
    float x = 320.0f - (float)(text_get_max_line_width(t->text) >> 1), y = 200.0f;
    if (a == 0)
        return;
    for (long i = -2; i <= 2; i += 2)
        for (long j = -2; j <= 2; j += 2)
            if (i || j)
                draw_text_at(t->text, a, x + (float)i, y + (float)j);
    draw_text_at(t->text, a | 0xFFFFFF, x, y);
}

void ext184_show_floor(long n) {
    Text184 *t = (Text184 *)THeap_heap_alloc(obj_heap, sizeof(Text184));
    if (t == 0)
        return;
    TObject_ctor(t, tl_07);
    t->vt = text_vt;
    t->name = "TObjWarpString";
    t->size = sizeof(Text184);
    t->state = 0;
    t->wait = 24;
    t->alpha = 0.0f;
    char *p = t->text;                                   // en base 16, comme le GC : 0x22 s'écrit « 22F »
    long on = 0;
    for (long s = 28; s >= 0; s -= 4) {
        long d = (n >> s) & 15;
        if (d || on || s == 0) {
            *p++ = (char)(d < 10 ? '0' + d : 'A' + d - 10);
            on = 1;
        }
    }
    *p++ = 'F';
    *p = 0;
}

// ---- téléporteur forcé : param1..3 arrivée, param4 angle, param5 numéro du niveau, param6 > 0 : sans texte ------------
static void *warp_dtor(Obj184 *e, short del) {
    if (e) {
        e->vt = warp_vt;
        TObjMapWarp_dtor(e, 0);
        if (del > 0)
            THeap_heap_free(obj_heap, e);
    }
    return e;
}
static void warp_run_task(Obj184 *e) { map_warp_check_player_interaction(e); }
static void warp_nothing(Obj184 *) { }
static long warp_go(Obj184 *e) {                         // slot 18 : le joueur a confirmé ; ici, toujours
    if (e->param6 <= 0)
        ext184_show_floor(e->param5);
    return 1;
}

void *ext184_warp_create(void *rec) {
    Obj184 *e = (Obj184 *)THeap_heap_alloc(obj_heap, sizeof(Obj184));
    if (e == 0)
        return 0;
    TObjMapWarp_ctor(e, tl_05, rec);
    e->vt = warp_vt;
    e->name = "TObjMapForceWarp";
    e->size = sizeof(Obj184);
    return e;
}

static void warp_load(void) {
    copy_vt(warp_vt, TObjMapWarp_vtable, 2 + 19);
    warp_vt[2 + 0] = (void *)warp_dtor;
    warp_vt[2 + 1] = (void *)warp_run_task;
    warp_vt[2 + 2] = (void *)warp_nothing;
    warp_vt[2 + 16] = (void *)warp_nothing;              // pas de fenêtre « se téléporter »
    warp_vt[2 + 18] = (void *)warp_go;
    for (long i = 0; i < 2 + 6; i++)
        text_vt[i] = TObjMapWarp_vtable[i];
    text_vt[2 + 0] = (void *)text_dtor;
    text_vt[2 + 1] = (void *)ext184_text_run_task;
    text_vt[2 + 2] = (void *)text_render;
}
static void nothing(void) { }

// ---- scie : param2 dégâts, param3 taille (0, 1), param4 interrupteur qui l'arrête, param5 amplitude << 16 | pas,
//      param6 pause en secondes au repos (16 bits du bas) --------------------------------------------------------------
struct Saw184 : Obj184 { long swing, swing_max, swing_step, pause, switch_id, off, k, cooldown; float frame, damage; };
static void *saw_vt[2 + 16];
static Sphere184 saw_sphere = { 0.0f, 0.0f, 0.0f, 3.0f, 0.0f, 0, 0x20803 };       // pied, comme la barrière 0x0210

static void *saw_dtor(Obj184 *e, short del) { return decor_dtor(e, saw_vt, del); }

// Lame de 2 à 22 (petite) ou 2 à 38 (grande) unités du pied vers -X, rayon 2 (GC : cylindre couché de 16 ou 32 centré à 12 ou 20).
long ext184_saw_touches(Saw184 *e, Vec3f *p, float radius) {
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
    return along > 2.0f && along < (e->k ? 38.0f : 22.0f) && side < reach && side > -reach && dy < 30.0f && dy > -30.0f;
}

void ext184_saw_swing(Saw184 *e) {
    if (e->off) {                                              // rentre au repos et y reste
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

static void saw_run_task(Saw184 *e) {
    float last = (float)(ext163_saw_model->motion[e->k].motion->frames - 1);
    e->frame += 1.0f;
    if (e->frame > last)
        e->frame = 0.0f;
    ext184_saw_swing(e);
    e->off = switch_flag_is_set_current_floor((unsigned short)e->switch_id) == 1;
    if (e->cooldown > 0) {
        e->cooldown--;
        return;
    }
    if (e->off)
        return;
    snd_play_se_for_owner(SE_SAW, e, &e->pos, 0, 0);
    Player184 *p = get_player_by_id(local_slot);
    if (p && p->floor == current_floor && p->spheres && ext184_saw_touches(e, &p->pos, p->spheres->radius)) {
        Hit184 h = { 0, 0.0f };
        h.damage = e->damage;
        ((FnHit184)VT184(p, 25))(p, e, 0, h);
        ((FnDmg184)VT184(p, 27))(p, e, 0.0f);
        e->cooldown = 150;                                     // GC : cinq secondes de répit pour ce joueur
    }
}

static void saw_render(Saw184 *e) {
    if (((FnView184)VT184(e, 11))(e, 400.0f, 50.0f) != 1 || ext163_saw_model == 0)
        return;
    njSetTexture(ext163_saw_model->entry[0].texlist);
    njPushMatrixEx();
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    njRotateY(0, e->swing);
    njCnkSimpleDrawMotion(ext163_saw_model->entry[e->k].object, ext163_saw_model->motion[e->k].motion, e->frame);
    njPopMatrixEx();
}

static void saw_load(void);

void *ext184_saw_create(void *rec) {
    static const float by_difficulty[4] = { 1.0f, 2.0f, 3.0f, 6.0f };     // GC 802C878C
    Saw184 *e = ext163_saw_model ? (Saw184 *)THeap_heap_alloc(obj_heap, sizeof(Saw184)) : 0;
    if (e == 0)
        return 0;
    if (saw_vt[2 + 1] == 0)                   // phase 314 : hors de la Tour (CCA de q494), la table n'est pas encore remplie
        saw_load();
    TODecorBase_ctor(e, tl_05);
    e->vt = saw_vt;
    e->name = "TOTrapChainSawDamage";
    e->size = sizeof(Saw184);
    ((FnRec184)VT184(e, 6))(e, rec);
    e->swing = 0;
    e->pause = 0;
    e->cooldown = 0;
    e->frame = 0.0f;
    e->switch_id = e->param4 & 0xFFFF;
    if (e->switch_id > 0xFF)
        e->switch_id = 0xFF;
    e->off = switch_flag_is_set_current_floor((unsigned short)e->switch_id) == 1;
    e->swing_max = (unsigned long)e->param5 >> 16;
    e->swing_step = e->param5 & 0xFFFF;
    e->k = (long)e->scale.z > 0;
    e->damage = e->scale.y * by_difficulty[difficulty & 3];
    entity_alloc_collision_spheres(e, &saw_sphere, 1);
    entity_update_collision_spheres(e);
    entity_register(e);
    e->pos.y += 5.0f;
    return e;
}

static void saw_load(void) {
    copy_vt(saw_vt, TODecorBase_vtable, 2 + 16);
    saw_vt[2 + 0] = (void *)saw_dtor;
    saw_vt[2 + 1] = (void *)saw_run_task;
    saw_vt[2 + 2] = (void *)saw_render;
}

// ---- laboratoire : param4 = 0 aquarium animé, 1 caisse, 3 cuve (2, l'écran, n'est jamais placé dans la Tour) -----------
struct Tank184 : Obj184 { long kind; float frame; };
static const char *const tank_m[] = { "suisou_h_obj1.nj", "contena01_obj2.nj", "obj_o_orga.nj" };
static const char *const tank_a[] = { "suisou_h_obj1.njm" };
static const BmlDesc184 tank_bml = { "zone184_tank.bml", tank_m, tank_a, 3, 1 };
static Sphere184 tank_sphere[3] = {                            // mesures du GC (804DE228) ; drapeaux d'un obstacle DC
    { 0.0f, 0.0f, 0.0f, 10.0f, 10.0f, 1, 0x20003 },
    { 0.0f, 0.0f, 0.0f, 20.0f, 10.0f, 1, 0x20003 },
    { 0.0f, 0.0f, 0.0f, 18.0f, 18.0f, 1, 0x20003 },
};
static BinModel *tank_model;
static void *tank_vt[2 + 16];

static void *tank_dtor(Obj184 *e, short del) { return decor_dtor(e, tank_vt, del); }

static void tank_run_task(Tank184 *e) {
    if (e->kind)
        return;
    e->frame += 0.1f;
    if (e->frame > (float)(tank_model->motion[0].motion->frames - 1))
        e->frame = 0.0f;
}

static void tank_render(Tank184 *e) {
    if (((FnView184)VT184(e, 11))(e, 300.0f, 60.0f) != 1 || tank_model == 0)
        return;
    njSetTexture(tank_model->entry[0].texlist);
    njPushMatrixEx();
    njTranslateEx(&e->pos);
    njRotateY(0, e->angle_y);
    if (e->kind == 0)
        njCnkSimpleDrawMotion(tank_model->entry[0].object, tank_model->motion[0].motion, e->frame);
    else
        njCnkSimpleDrawObject(tank_model->entry[e->kind].object);
    njPopMatrixEx();
}

void *ext184_tank_create(void *rec) {
    Tank184 *e = tank_model ? (Tank184 *)THeap_heap_alloc(obj_heap, sizeof(Tank184)) : 0;
    if (e == 0)
        return 0;
    TODecorBase_ctor(e, tl_05);
    e->vt = tank_vt;
    e->name = "TObjSeabedSuiso_CH";
    e->size = sizeof(Tank184);
    ((FnRec184)VT184(e, 6))(e, rec);
    e->kind = e->param4 == 0 ? 0 : e->param4 >= 3 ? 2 : 1;
    e->frame = 0.0f;
    entity_alloc_collision_spheres(e, &tank_sphere[e->kind], 1);
    entity_update_collision_spheres(e);
    entity_register(e);
    return e;
}

static void tank_load(void) {
    tank_model = load184(&tank_bml);
    copy_vt(tank_vt, TODecorBase_vtable, 2 + 16);
    tank_vt[2 + 0] = (void *)tank_dtor;
    tank_vt[2 + 1] = (void *)tank_run_task;
    tank_vt[2 + 2] = (void *)tank_render;
}
static void tank_release(void) {
    if (tank_model)
        TBinModel_release(tank_model, 1);
    tank_model = 0;
}
void ext184_tank_load_assets(void) { tank_load(); }         // phase 199 : aussi dans les Fonds marins
void ext184_tank_release_assets(void) { tank_release(); }

// ---- ressources ---------------------------------------------------------------------------------------------------
#define PAIR184(n) void n##_load184(void); void n##_release184(void);
PAIR184(capsule) PAIR184(monitor) PAIR184(shield) PAIR184(bigshield)
// @sym 8C1BF540 capsule_load184
// @sym 8C1BF5AC capsule_release184
// @sym 8C1C0000 monitor_load184
// @sym 8C1C007C monitor_release184
// @sym 8C255CA8 shield_load184
// @sym 8C255CEC shield_release184
// @sym 8C255FE8 bigshield_load184
// @sym 8C25602C bigshield_release184

static const AE184 tower_objects[] = {
    { capsule_load184, capsule_release184 }, { monitor_load184, monitor_release184 }, { shield_load184, shield_release184 },
    { bigshield_load184, bigshield_release184 }, { warp_load, nothing }, { saw_load, nothing }, { tank_load, tank_release },
};

static long bytes_of(const PE184 *t) {
    long n = 0;
    while (t[n].load)
        n++;
    return n * sizeof(PE184);
}

static long tower_on;

void ext184_area_init(void) {
    long v = ext166_variant();
    tower_on = v == VAR_TOWER;
    if (!tower_on) {
        ext182_area_init();
        return;
    }
    snd_load_se_bank_file("se_tower.mlt");
    area_load_shared_assets();
    gsl_open_archive("gsl_tower.gsl");
    call_init_table(ext163_object_assets, bytes_of(ext163_object_assets));
    call_init_table(tower_objects, sizeof(tower_objects));
    ext175_battle_params();
    call_init_table(ext184_enemy_assets, bytes_of((const PE184 *)ext184_enemy_assets));
    if (ext152_light)
        lights_setup_from_params(ext152_light + 34 * v + ((use_ultimate_maps || difficulty == 3) ? 17 : 0));
    else
        area_apply_light_params();
    area_create_common_objects();
    gsl_close_archive();
}

void ext184_area_release(void) {
    if (!tower_on) {
        ext182_area_release();
        return;
    }
    tower_on = 0;
    snd_stop_bgm();
    snd_stop_se_streams();
    call_release_table(ext184_enemy_assets, bytes_of((const PE184 *)ext184_enemy_assets));
    call_release_table(tower_objects, sizeof(tower_objects));
    call_release_table(ext163_object_assets, bytes_of(ext163_object_assets));
    area_release_shared_assets();
    battle_param_load();
}

}
