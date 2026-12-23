// Phase 334 (docs/dc/494-teleporteurs-jungle.md) : téléporteurs de la Jungle de l'épisode 2.
//
//   0x0002 TObjAreaWarpForest, posé à la place du GC 0x0201 (TObjWarpJung) : même objet, dessiné avec le modèle de la Jungle
//   0x020A téléporteur principal du Centre de contrôle (GC TObjWarpJungMain) : même modèle, menu de trois zones
//
// Réécriture d'après le comportement lu dans PsoV3.dol ; aucun code GC n'est recopié.
// Le dessin passe par la table virtuelle de TObjAreaWarpForest (un mot). Hors de la Jungle, ou sans modèle : dessin d'origine.
// @flags -O4

extern "C" {

struct Vec3f { float x, y, z; };
struct Size2f { float x, y; };
struct NjModel { long *vlist; short *plist; };
struct NjObject { unsigned long flags; NjModel *model; float pos[3]; long ang[3]; float scl[3]; NjObject *child, *sibling; };
struct NjMotion { void *mdata; unsigned long frames; };
struct BmlEntry { long flags, f_0004; NjObject *object; void *texlist; };
struct MotionEntry { long f_0000; NjMotion *motion; };
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; MotionEntry *motion; };
struct BmlDesc334 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
struct Menu334 { char _pad_0000[0x80]; unsigned short menu_flags; };
struct Warp334 {                     // TObjAreaWarpForest (0x10C octets)
    const char *name;                // +0x000
    char _pad_0004[0x18 - 0x04];
    void **vt;                       // +0x018
    char _pad_001C[0x3C - 0x1C];
    Vec3f pos;                       // +0x03C
    char _pad_0048[0x64 - 0x48];
    long angle_y;                    // +0x064
    char _pad_0068[0x90 - 0x68];
    long color;                      // +0x090 (plate_num, 6e paramètre du placement) : 0 rouge, 1 bleu
    char _pad_0094[0xE4 - 0x94];
    float radius;                    // +0x0E4
    Menu334 *menu;                   // +0x0E8
    char _pad_00EC[0xF0 - 0xEC];
    long floor;                      // +0x0F0 (area_num)
    float frame;                     // +0x0F4
    char _pad_00F8[0x104 - 0xF8];
    NjMotion *motion;                // +0x104, lu par run_task
};

extern void *TObjAreaWarpForest_vtable[];                // 8C270588
// @sym 8C270588 TObjAreaWarpForest_vtable
extern unsigned long _nj_vsync_count_;                   // 8C58C960
// @sym 8C58C960 _nj_vsync_count_

void *syMalloc_wrap(unsigned long n);                    // 8C011ECC
// @sym 8C011ECC syMalloc_wrap
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
// @sym 8C03D954 TBinModel_load_bml
void TBinModel_release(void *m, long a);                 // 8C03DF84
// @sym 8C03DF84 TBinModel_release
void *TObjAreaWarpForest_create(void *rec);              // 8C033FCC
// @sym 8C033FCC TObjAreaWarpForest_create
void TObjAreaWarpForest_render(Warp334 *w);              // 8C08996C
// @sym 8C08996C TObjAreaWarpForest_render
Menu334 *TWindowMenu_create(Size2f *pos, long n);        // 8C157008
// @sym 8C157008 TWindowMenu_create
void TWindowMenu_add_item(Menu334 *m, const char *text, long a, long b);   // 8C157114
// @sym 8C157114 TWindowMenu_add_item
void TWindowMenu_fit_size(Menu334 *m);                   // 8C157334
// @sym 8C157334 TWindowMenu_fit_size
void TWindowMenu_layout_items(Menu334 *m);               // 8C15751C
// @sym 8C15751C TWindowMenu_layout_items
long TWindowMenu_get_selected_value(Menu334 *m);         // 8C1575D8
// @sym 8C1575D8 TWindowMenu_get_selected_value
void cnk_model_set_texture_id(short *plist, long id);    // 8C0345CC
// @sym 8C0345CC cnk_model_set_texture_id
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
void njFadeEnable(void);                                 // 8C39EC04
// @sym 8C39EC04 njFadeEnable
void njFadeDisable(void);                                // 8C39EBD4
// @sym 8C39EBD4 njFadeDisable
void njCnkEasyDrawObject(NjObject *o);                   // 8C3B638A
// @sym 8C3B638A njCnkEasyDrawObject
void njCnkEasyDrawMotion(NjObject *o, NjMotion *m, float frame);   // 8C3B947A
// @sym 8C3B947A njCnkEasyDrawMotion

long ext169_in_view(float *pos, float r);                // ext/zone169/cull169.cpp
#define WARP_MID 17.0f           // milieu et rayon de la sphère qui contient le téléporteur (tests/test_warp334.py)
#define WARP_RADIUS 32.0f
long ext166_variant(void);       // copie de zone152.cpp : variante de carte de la zone 0x12
const char *ext175_area_name(long area);
#define VAR_JUNGLE_LAST 5        // 0, 1 Montagne ; 2 Jungle Nord ; 3 Centre de contrôle ; 4 Jungle Est ; 5 Côte

static const char *const warp_m[] = { "fe_obj_warp_dodai.nj", "fe_obj_warp_jogo_light.nj" };
static const char *const warp_a[] = { "fe_obj_warp_jogo_light.njm" };
// @bml163 bm_obj_warp_jung.bml zone334_warp.bml
static const BmlDesc334 warp_bml = { "zone334_warp.bml", warp_m, warp_a, 2, 1 };
// Rangs dans la liste de textures du modèle (vérifiés par tests/test_warp334.py).
#define TEX_GLOW 7               // ts032_warp_nakalight
#define TEX_RED 8                // ts064_beam_aka
#define TEX_BLUE 9               // ts064_beam_ao

#define BEAMS 6
static BinModel *warp_model;
static short *beam_plist[BEAMS], *glow_plist;
static unsigned long glow_frame;

static short *plist_of(NjObject *o) { return o && o->model ? o->model->plist : 0; }

// Faisceau : cinq modèles frères sous le premier fils, puis son frère ; la lueur intérieure est deux frères plus loin.
static long find_parts(NjObject *root) {
    NjObject *a = root ? root->child : 0, *o;
    long n = 0;
    if (a == 0)
        return 0;
    for (o = a->child; o && n < BEAMS - 1; o = o->sibling)
        beam_plist[n++] = plist_of(o);
    o = a->sibling;
    beam_plist[n++] = plist_of(o);
    o = o ? o->sibling : 0;
    glow_plist = plist_of(o ? o->sibling : 0);
    if (n != BEAMS || glow_plist == 0)
        return 0;
    for (long i = 0; i < BEAMS; i++)
        if (beam_plist[i] == 0)
            return 0;
    return 1;
}

// Fait défiler v des bandes qui suivent la texture `id`. cnk_scroll_uv_by_texture_id du jeu ne va pas : il attend la bande
// juste après la texture, le convertisseur met le matériau entre les deux.
void ext334_scroll_v(short *p, long id, long dv) {
    long on = 0;
    for (;;) {
        long type = *p & 0xFF;
        if (type == 0xFF)
            return;
        if (type < 8) {
            p++;
        } else if (type < 16) {
            on = (p[1] & 0x1FFF) == id;
            if (on)
                *p = (short)(*p & ~0x3000);              // sans blocage au bord : la texture se répète
            p += 2;
        } else {
            short *next = p + 2 + (unsigned short)p[1];
            if (on && type >= 0x41 && type <= 0x42 && (p[2] & 0xC000) == 0) {
                long strips = p[2] & 0x3FFF;
                for (p += 3; strips > 0; strips--) {
                    long n = *p++;
                    if (n < 0)
                        n = -n;
                    for (; n > 0; n--, p += 3)
                        p[2] = (short)(p[2] + dv);
                }
            }
            p = next;
        }
    }
}

void ext334_warp_render(Warp334 *w) {
    if (warp_model == 0) {
        TObjAreaWarpForest_render(w);
        return;
    }
    w->motion = warp_model->motion[0].motion;            // run_task compte les images sur ce mouvement
    if (((long (*)(void *, float, float))w->vt[2 + 11])(w, 400.0f, 40.0f) == 0)     // 400 comme le dessin d'origine du DC (GC : 550) : budget TA
        return;
    float mid[3] = { w->pos.x, w->pos.y + WARP_MID, w->pos.z };
    if (!ext169_in_view(mid, WARP_RADIUS))
        return;                                          // hors écran : 44 Ko de moins à la puce graphique
    if (_nj_vsync_count_ != glow_frame) {
        glow_frame = _nj_vsync_count_;
        ext334_scroll_v(glow_plist, TEX_GLOW, 5);
    }
    for (long i = 0; i < BEAMS; i++)
        cnk_model_set_texture_id(beam_plist[i], w->color == 1 ? TEX_BLUE : TEX_RED);
    njSetTexture(warp_model->entry[0].texlist);
    njPushMatrixEx();
    njTranslateEx(&w->pos);
    njRotateY(0, w->angle_y);
    njCnkEasyDrawObject(warp_model->entry[0].object);
    njFadeDisable();
    njCnkEasyDrawMotion(warp_model->entry[1].object, w->motion, w->frame);
    njFadeEnable();
    njPopMatrixEx();
}

// ---- téléporteur principal : menu des trois zones (GC 804B9ACC) ------------------------------------------------------
#define DESTS 3
static const long dest_floor[DESTS] = { 6, 8, 9 };       // Jungle Nord, Montagne, Côte
#define SLOT_OPEN 16
#define SLOT_CONFIRMED 18
static void *main_vt[2 + 20];

void ext334_main_open(Warp334 *w) {
    if (w->menu)
        return;
    Size2f at = { 450.0f, 150.0f };
    w->menu = TWindowMenu_create(&at, DESTS);
    if (w->menu == 0)
        return;
    for (long i = 0; i < DESTS; i++)
        TWindowMenu_add_item(w->menu, ext175_area_name(dest_floor[i]), 14, i);
    w->menu->menu_flags |= 0x10 | 0x200;
    TWindowMenu_fit_size(w->menu);
    TWindowMenu_layout_items(w->menu);
}
long ext334_main_confirmed(Warp334 *w) {
    if (w->menu == 0 || (w->menu->menu_flags & 2) == 0)
        return 0;
    long i = TWindowMenu_get_selected_value(w->menu);
    if (i < 0 || i >= DESTS)
        return 0;
    w->floor = dest_floor[i];
    return 1;
}
void *ext334_main_create(void *rec) {
    Warp334 *w = warp_model ? (Warp334 *)TObjAreaWarpForest_create(rec) : 0;
    if (w == 0)
        return 0;
    for (long i = 0; i < 2 + 20; i++)
        main_vt[i] = TObjAreaWarpForest_vtable[i];
    main_vt[2 + SLOT_OPEN] = (void *)ext334_main_open;
    main_vt[2 + SLOT_CONFIRMED] = (void *)ext334_main_confirmed;
    w->vt = main_vt;
    w->name = "TObjWarpJungMain";
    w->radius = 15.0f;
    return w;
}

// ---- ressources --------------------------------------------------------------------------------------------------------
void ext334_warp_load_assets(void) {
    warp_model = 0;
    if ((unsigned long)ext166_variant() > VAR_JUNGLE_LAST)
        return;
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m == 0)
        return;
    m->entry = 0;
    m->motion = 0;
    TBinModel_load_bml(m, 1, &warp_bml, 0, 0, 0);
    if (m->entry && m->entry[0].object && m->entry[0].texlist && m->motion && m->motion[0].motion && find_parts(m->entry[1].object))
        warp_model = m;
    else
        TBinModel_release(m, 1);
}
void ext334_warp_release_assets(void) {
    if (warp_model)
        TBinModel_release(warp_model, 1);
    warp_model = 0;
}

}
