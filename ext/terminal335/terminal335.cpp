// Phase 335 (docs/dc/495-terminaux.md) : terminal 0x008B (TObjComputer) de la Jungle, des Fonds marins, de la Côte de nuit et
// de la Tour. Le GC y charge un autre modèle, à écran vert (choix lu en 8018881C de PsoV3.dol) ; le portage gardait celui de
// l'épisode 1. Même objet : seuls les fichiers changent, plus le défilement de l'écran.
// Réécriture d'après le comportement ; aucun code GC n'est recopié.
// @flags -O4

extern "C" {

struct NjModel { long *vlist; short *plist; };
struct NjObject { unsigned long flags; NjModel *model; float pos[3]; long ang[3]; float scl[3]; NjObject *child, *sibling; };
struct BmlEntry { long flags, f_0004; NjObject *object; void *texlist; };
struct BinModel { char _pad_0000[0x42C]; BmlEntry *entry; void *motion; };
struct BmlDesc335 { const char *file; const char *const *models; const char *const *motions; short model_count, motion_count; };
struct Computer335 { char _pad_0000[0x3C]; float pos[3]; };

extern BinModel *TObjComputer_model;                     // 8C47A7A0
// @sym 8C47A7A0 TObjComputer_model
extern void *TObjComputer_texlist;                       // 8C47A7A4
// @sym 8C47A7A4 TObjComputer_texlist
extern unsigned long _nj_vsync_count_;                   // 8C58C960
// @sym 8C58C960 _nj_vsync_count_

void *syMalloc_wrap(unsigned long n);                    // 8C011ECC
// @sym 8C011ECC syMalloc_wrap
void TBinModel_load_bml(void *m, long flags, const void *desc, long a, long b, long c);   // 8C03D954
// @sym 8C03D954 TBinModel_load_bml
void *LoadPvmFileTls(const char *name);                  // 8C1188F0
// @sym 8C1188F0 LoadPvmFileTls
void TObjComputer_release_assets(void);                  // 8C0861E0
// @sym 8C0861E0 TObjComputer_release_assets
void TObjComputer_render(Computer335 *c);                // 8C086288
// @sym 8C086288 TObjComputer_render

long ext166_variant(void);                               // copie de zone152.cpp : variante de carte de la zone 0x12
long ext169_in_view(float *pos, float r);                // ext/zone169/cull169.cpp
void ext334_scroll_v(short *plist, long id, long dv);    // ext/warp334/warp334.cpp

static const char *const term_m[] = { "fe_obj_tanmatu02.nj", "fs_obj_tanmatu01.nj" };
// @bml163 fs_obj_tanmatu02.bml zone335_term.bml
static const BmlDesc335 term_bml = { "zone335_term.bml", term_m, 0, 2, 0 };

#define TEX_SCREEN 0             // ts128_gamen01, seule texture du fils du second modèle (tests/test_terminal335.py)
#define SCROLL_EVERY 5           // le GC avance v de 0,2 par image
#define TERM_MID 9.0f            // milieu et rayon de la sphère qui contient le terminal (même test)
#define TERM_RADIUS 15.0f

static BinModel *term_model;     // notre modèle, tant qu'il est dans TObjComputer_model
static short *screen_plist;
static unsigned long screen_frame, screen_count;

// Zones 0x17 à 0x1D, 0x22 et 0x23 du GC.
long ext335_green_zone(long v) {
    return (v >= 0 && v <= 5) || v == 17 || (v >= 19 && v <= 22) || v == 27 || v == 28 || v == 29;
}

// Après la ressource d'origine dans la liste : remplace ce qu'elle vient de charger. La libération reste la sienne.
void ext335_terminal_load_assets(void) {
    term_model = 0;
    screen_plist = 0;
    if (TObjComputer_model == 0 || !ext335_green_zone(ext166_variant()))
        return;
    TObjComputer_release_assets();
    BinModel *m = (BinModel *)syMalloc_wrap(0x440);
    if (m)
        TBinModel_load_bml(m, 5, &term_bml, 0, 0, 0);
    TObjComputer_model = m;                              // nul : l'objet se retire, comme avec la ressource d'origine
    TObjComputer_texlist = LoadPvmFileTls("zone335_term.pvm");
    if (m == 0 || m->entry == 0)
        return;
    term_model = m;
    NjObject *o = m->entry[1].object;
    o = o ? o->child : 0;
    screen_plist = o && o->model ? o->model->plist : 0;
}
void ext335_terminal_release_assets(void) {
    term_model = 0;
    screen_plist = 0;
}

void ext335_terminal_render(Computer335 *c) {
    if (term_model && term_model == TObjComputer_model) {
        float mid[3] = { c->pos[0], c->pos[1] + TERM_MID, c->pos[2] };
        if (!ext169_in_view(mid, TERM_RADIUS))
            return;
        if (screen_plist && screen_frame != _nj_vsync_count_) {
            screen_frame = _nj_vsync_count_;
            if (++screen_count >= SCROLL_EVERY) {
                screen_count = 0;
                ext334_scroll_v(screen_plist, TEX_SCREEN, 1);
            }
        }
    }
    TObjComputer_render(c);
}

}
