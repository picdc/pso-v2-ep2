// Phase 355 (docs/dc/465-rais-de-lumiere.md) : rais de lumière 0x85 (TKomorebi) dans les jungles de l'épisode 2.
//
// La classe est celle du DC, avec le modèle du GC. Deux différences lues dans PsoV3.dol :
//   - le GC met le rai à l'échelle : (z, y, z) du placement ; le DC ne le fait pas ;
//   - sur GC la texture glisse d'un pas par image pour tous les rais (partie entière de x) ; au DC, x est la vitesse de chacun.
// Le modèle n'est chargé que dans les cartes dont le d.dat a des rais (tools/dc/zone355.py).
// @flags -O4

extern "C" {

struct Vec3f { float x, y, z; };
struct CnkModel { unsigned long *vlist; short *plist; };
struct NjObject { long evalflags; CnkModel *model; };
struct BmlEntry { long flags, f_0004; NjObject *object; void *texlist; };
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; void *motion; };
struct BmlDesc355 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
struct Camera { char _pad_0000[0x90]; Vec3f pos; };
struct Shaft355 {                // TKomorebi du DC, 0x94 octets
    char _pad_0000[0x18];
    void **vt;                       // +0x18
    char _pad_001C[0x28 - 0x1C];
    void *texlist;                   // +0x28
    char _pad_002C[0x38 - 0x2C];
    NjObject *model;                 // +0x38
    Vec3f pos;                       // +0x3C
    char _pad_0048[0x60 - 0x48];
    long ang_x, ang_y, ang_z;        // +0x60
    Vec3f scale;                     // +0x6C
};
typedef long (*FnView355)(void *, float, float);

extern BinModel *komorebi_model_8C47A6E4;                // lu par le constructeur du DC
extern Camera *camera_ctrl;                              // 8C47F980
extern unsigned long frame_counter;                      // 8C428D44
extern void *TKomorebi_vtable[];                         // 8C26F9E8
// @sym 8C47A6E4 komorebi_model_8C47A6E4
// @sym 8C47F980 camera_ctrl
// @sym 8C428D44 frame_counter
// @sym 8C26F9E8 TKomorebi_vtable

void *syMalloc_wrap(unsigned long n);                    // 8C011ECC
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
void TBinModel_release(void *m, long a);                 // 8C03DF84
void *TKomorebi_create(void *rec);                       // 8C081AEC
float vec3_dist_sq_xz_8C03F3E4(Vec3f *a, Vec3f *b);      // 8C03F3E4
void FUN_8c39ebd4(void);                                 // 8C39EBD4 : sans brouillard
void FUN_8c39ec04(void);                                 // 8C39EC04
void njSetTexture(void *t);                              // 8C38F718
void njPushMatrixEx(void);                               // 8C397DA8
void njPopMatrixEx(void);                                // 8C397C50
void njTranslateEx(Vec3f *v);                            // 8C38F980
void njRotateZXY(void *m, long x, long y, long z);       // 8C38B008
void njScale(void *m, float x, float y, float z);        // 8C38B224
void njCnkEasyDrawObject(NjObject *o);                   // 8C3B638A
// @sym 8C081AEC TKomorebi_create
// @sym 8C03F3E4 vec3_dist_sq_xz_8C03F3E4
// @sym 8C39EBD4 FUN_8c39ebd4
// @sym 8C39EC04 FUN_8c39ec04
// @sym 8C38B008 njRotateZXY
// @sym 8C38B224 njScale
// @sym 8C3B638A njCnkEasyDrawObject

long ext166_variant(void);
extern unsigned long ext355_maps;                        // zone355.py : bit n, la variante n a des rais

static const char *const shaft_m[] = { "fe_obj_komo.nj" };
// @bml163 bm_fe_obj_komo.bml zone355_komo.bml
static const BmlDesc355 shaft_bml = { "zone355_komo.bml", shaft_m, 0, 1, 0 };
#define SLOTS 16
static void *shaft_vt[2 + SLOTS];
static BinModel *shaft_model;
static unsigned long uv_frame;
static long uv;

static void shaft_run_task(void *) {}

// cnk_scroll_uv_by_texture_id (8C0344F0) ne convient pas : il attend la bande juste après le bloc de texture, et le modèle
// converti a un bloc de matière entre les deux.
static void scroll_v(short *p, long d) {
    for (;;) {
        long t = *p & 0xFF;
        if (t == 0xFF)
            return;
        if (t < 8) {
            p++;
        } else if (t < 16) {                             // texture
            p += 2;
        } else {                                         // matière, ou bandes (0x40 à 0x4B) ; ici 0x41 : indice, u, v
            short *next = p + 2 + (unsigned short)p[1];
            if (t == 0x41) {
                long n = p[2] & 0x3FFF, k;
                for (p += 3; n > 0; n--) {
                    k = *p++;
                    for (k = k < 0 ? -k : k; k > 0; k--, p += 3)
                        p[2] += d;
                }
            }
            p = next;
        }
    }
}

void ext355_shaft_render(Shaft355 *e) {
    if (((FnView355)e->vt[2 + 11])(e, 400.0f, 20.0f) == 0 || vec3_dist_sq_xz_8C03F3E4(&e->pos, &camera_ctrl->pos) < 1600.0f)
        return;
    FUN_8c39ebd4();
    if (uv_frame != frame_counter) {                     // une fois par image, comme le GC ; reste dans 0..255
        long d = (long)e->scale.x;
        uv_frame = frame_counter;
        uv += d;
        if (uv >= 256) {
            uv -= 256;
            d -= 256;
        }
        scroll_v(e->model->model->plist, d);
    }
    njPushMatrixEx();
    njSetTexture(e->texlist);
    njTranslateEx(&e->pos);
    njRotateZXY(0, e->ang_x, e->ang_y, e->ang_z);
    njScale(0, e->scale.z, e->scale.y, e->scale.z);
    njCnkEasyDrawObject(e->model);
    njPopMatrixEx();
    FUN_8c39ec04();
}

// Sur GC, l'éclairage de zone assombrit les rais ; au DC il les laisse blancs. Teinte mesurée au même point, même caméra (doc 465).
#define SHAFT_GREY 0x505050
#define SHAFT_GREY_NORTH 0x202020
#define VAR_NORTH 2             // Jungle Nord
void ext355_shaft_tint(CnkModel *m, unsigned long grey) {
    unsigned long *v = m->vlist, n = v[1] >> 16;         // bloc 0x2A : x, y, z, normale, couleur
    for (v += 8; n > 0; n--, v += 7)
        *v = *v & 0xFF000000 | grey;
}

void *ext355_shaft_create(void *rec) {
    Shaft355 *e = shaft_model ? (Shaft355 *)TKomorebi_create(rec) : 0;
    if (e)
        e->vt = shaft_vt;
    return e;
}

void ext355_shaft_load_assets(void) {
    long v = ext166_variant(), i;
    BinModel *m;
    shaft_model = 0;
    if (v < 0 || v > 31 || !(ext355_maps >> v & 1))
        return;
    m = (BinModel *)syMalloc_wrap(0x440);
    if (m == 0)
        return;
    TBinModel_load_bml(m, 1, &shaft_bml, 0, 0, 0);
    if (m->entry == 0 || m->entry[0].object == 0) {
        TBinModel_release(m, 1);
        return;
    }
    for (i = 0; i < 2 + SLOTS; i++)
        shaft_vt[i] = TKomorebi_vtable[i];
    shaft_vt[2 + 1] = (void *)shaft_run_task;
    shaft_vt[2 + 2] = (void *)ext355_shaft_render;
    ext355_shaft_tint(m->entry[0].object->model, v == VAR_NORTH ? SHAFT_GREY_NORTH : SHAFT_GREY);
    uv = 0;
    shaft_model = komorebi_model_8C47A6E4 = m;
}

void ext355_shaft_release_assets(void) {
    if (shaft_model) {
        TBinModel_release(shaft_model, 1);
        shaft_model = komorebi_model_8C47A6E4 = 0;
    }
}

}
