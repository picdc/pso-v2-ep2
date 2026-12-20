// Phase 171 (docs/dc/284-interface-combat-gc.md) : interface de combat de PSO Ep1&2 (plaques, palette, radar).
//
// Comportement GC (lu dans PsoV3.dol, noms par l'appariement) : mêmes fenêtres que sur DC. Changent la texture,
// la disposition des parties, et le coin d'écran dessiné derrière chaque fenêtre.
// Portage DC : définitions et rendus propres ; les tâches du jeu tournent telles quelles, puis les parties que
// le jeu place en dur sont remises à leur place. Le contenu et les touches ne changent pas.
// Le repère des parties est à (9, 13) de la position de la fenêtre, comme dans les rendus DC.
// @flags -O4
#include "include/ui171.h"

struct Quad { float x1, y1, x2, y2, u1, v1, u2, v2; };
struct WinState { char _pad_0000[0x20]; float cx, cy, sx, sy; long open; };

extern "C" {
void TWindowStatus_run_task(void *w);                    // 8C0E2B18
void TWindowStatus_draw_polygon(void *w, float *c, WinState *s, float dz, float r, unsigned long color,
                                long a, long end);       // 8C0E30D0
void TWindowActionPalette_run_task(void *w);             // 8C1038E4
void window_text_measure_number(void *p);                // 8C0E22A4
void window_parts_render(void *w, void *parts, WinState *s);   // 8C0E1FAC
void sprite_set_uv_from_pixels(void *p, float u, float v);     // 8C104FB4
long char_options_has_flag(long f);
void rect_scale_about_center(WinState *s, Quad *q);      // 8C0DEB38
void ext171_quad_start(long a);                          // 8C397DF4
void ext171_set_quad_texture(long n, unsigned long color);     // 8C397E62
void njSetTexture(void *texlist);                        // 8C38F718
void njDrawQuadTexture(Quad *q, float z);                // 8C397FDE
void njQuadTextureEnd(void);                             // 8C397E52
extern void *hud_texlist;                                // 8C480900
extern char ext171_hp[], ext171_slash[], ext171_tp[], ext171_lv[];
extern char ext171_open_offset[];
extern char ext171_party_offset[];
}
// @sym 8C397DF4 ext171_quad_start
// @sym 8C397E62 ext171_set_quad_texture
// @sym 8C480900 hud_texlist
// @sym 8C3131AA ext171_hp
// @sym 8C3131AD ext171_slash
// @sym 8C3131AF ext171_tp
// @sym 8C3131B2 ext171_lv
// @sym 8C312E64 ext171_open_offset
// @sym 8C312E4C ext171_party_offset

// ---- textures : celles du jeu (11), puis les deux de tools/dc/ui171.py ------------------------------
#define TEX_SHEET 11
#define TEX_PALETTE 12
struct TexName { void *file; unsigned long attr; unsigned long addr; };
struct TexList { TexName *names; unsigned long n; };

// ---- entrées de parties (docs/arch/37-menus.md §5.2) -------------------------------------------------
struct PartSprite { long type; float x, y, w, h, u, v, scale; unsigned long color; void **tex; long a, b; };
struct PartText { long type; float x, y, scale; unsigned long color; long a; const char *text; };
struct PartGauge { long type; float x, y, scale; unsigned long color; long flags; float length; long a, b;
                   unsigned long rise_color, fall_color; };
struct PartNumber { long type; float x, y, scale; unsigned long color; long a, b; };

// Ordre des parties du DC (la tâche du jeu les prend par leur rang), positions GC 804D1188.
struct StatusParts {
    long count, b;
    PartSprite chain;
    PartText name, hp_label;
    PartNumber hp;
    PartText hp_slash;
    PartNumber hp_max;
    PartGauge hp_bar;
    PartText tp_label;
    PartNumber tp;
    PartText tp_slash;
    PartNumber tp_max;
    PartGauge tp_bar;
    PartNumber photon;
    PartText lv;
    PartNumber level;
};
// Positions GC 804CE240 ; X, A, B gardent l'ordre des boutons de la manette DC, de gauche à droite.
struct PaletteParts {
    long count, b;
    PartSprite a;
    PartNumber a_count;
    PartSprite x;
    PartNumber x_count;
    PartSprite b_button;
    PartNumber b_count;
    PartSprite y, shift;
};

extern "C" {
TexName ext171_texnames[13];
TexList ext171_texlist = { ext171_texnames, 13 };

StatusParts ext171_status_parts = {
    15, 1,
    {6, 27.0f, 16.0f, 34.0f, 29.0f, 112.0f, 84.0f, 0.5f, 0xFFFFFFFF, &hud_texlist, 0, 4},
    {3, 124.0f, 67.0f, 0.5f, 0xFFFFFFFF, 4, 0},
    {3, 90.0f, 9.0f, 0.5f, 0xFFFFFFFF, 4, ext171_hp},
    {4, 210.0f, 9.0f, 0.5f, 0xFFFFFFFF, 4, 0},
    {3, 210.0f, 9.0f, 0.5f, 0xFFFFFFFF, 4, ext171_slash},
    {4, 210.0f, 9.0f, 0.5f, 0xFFFFFFFF, 4, 0},
    {2, 90.0f, 24.0f, 0.5f, 0xFF00FF15, 0x40, 120.0f, 0, 0, 0xFF00CA9E, 0xFFFF2924},
    {3, 90.0f, 33.0f, 0.5f, 0xFFFFFFFF, 4, ext171_tp},
    {4, 210.0f, 33.0f, 0.5f, 0xFFFFFFFF, 4, 0},
    {3, 210.0f, 33.0f, 0.5f, 0xFFFFFFFF, 4, ext171_slash},
    {4, 210.0f, 33.0f, 0.5f, 0xFFFFFFFF, 4, 0},
    {2, 90.0f, 48.0f, 0.5f, 0xFF00C3FA, 0x40, 120.0f, 0, 0, 0xFF008DEE, 0xFFFF2924},
    {5, 68.0f, 13.0f, 0.5f, 0xFFFFFFFF, 4, 0},
    {3, 30.0f, 59.0f, 0.5f, 0xFFFFFFFF, 4, ext171_lv},
    {4, 82.0f, 59.0f, 0.5f, 0xFFFFFFFF, 4, 1},
};
PaletteParts ext171_palette_parts = {
    8, 1,
    {6, 50.0f, 32.0f, 50.0f, 43.0f, 150.0f, 86.0f, 0.4f, 0xFFFFFFFF, &hud_texlist, 4, 6},
    {4, 75.0f, 60.0f, 0.5f, 0xFFFFFFFF, 6, 0},
    {6, 6.0f, 58.0f, 50.0f, 43.0f, 150.0f, 86.0f, 0.4f, 0xFFFFFFFF, &hud_texlist, 4, 6},
    {4, 31.0f, 86.0f, 0.5f, 0xFFFFFFFF, 6, 0},
    {6, 94.0f, 6.0f, 50.0f, 43.0f, 150.0f, 86.0f, 0.4f, 0xFFFFFFFF, &hud_texlist, 4, 6},
    {4, 119.0f, 34.0f, 0.5f, 0xFFFFFFFF, 6, 0},
    {6, 13.0f, 0.0f, 91.0f, 54.0f, 0.0f, 110.0f, 0.4f, 0xFFFFFFFF, &hud_texlist, TEX_PALETTE, 4},
    {6, 45.0f, 53.0f, 91.0f, 54.0f, 152.0f, 0.0f, 0.4f, 0xFF666666, &hud_texlist, TEX_PALETTE, 4},
};
// Plaque GC en (28, 37), palette en (471, 337) (table 8044FC00) ; drapeaux DC.
WinDef ext171_status_def = { 19.0f, 24.0f, 246.0f, 102.0f, 0.0f, &ext171_status_parts, ext171_open_offset, 0x328 };
WinDef ext171_palette_def = { 650.0f, 324.0f, 168.0f, 133.0f, 0.0f, &ext171_palette_parts, ext171_open_offset, 0x328 };
float ext171_condition_pos[4] = { 223.0f, 24.0f, 102.0f, 0.0f };      // icônes d'état : GC 217, plus 6 pour ne pas passer sous la plaque
unsigned long ext171_photon_color[7] = {                              // GC 8044F3EC
    0xFF3C3C3C, 0xFFD8CF00, 0xFFD88A00, 0xFFD84500, 0xFFD80000, 0xFFFFFFFF, 0xFFFFFFFF };
}

static inline long &number(WPart *p) { return *(long *)((char *)p + 0x20); }

// Le coin d'écran suit l'ouverture de la fenêtre (0 fermée, 1 ouverte).
static inline float opening(WinState *s) {
    return s->sx < 0.0f ? 0.0f : s->sx > 1.0f ? 1.0f : s->sx;
}

static void quad(Quad *q, float x, float y, float w, float h, float u, float v) {
    q->x1 = x;
    q->y1 = y;
    q->x2 = x + w;
    q->y2 = y + h;
    q->u1 = u * (1.0f / 256.0f);
    q->v1 = v * (1.0f / 256.0f);
    q->u2 = (u + w) * (1.0f / 256.0f);
    q->v2 = (v + h) * (1.0f / 256.0f);
}

// « PV / max » aligné à droite, en 210 (le jeu DC part de la gauche).
static void align_values(TWin *w, long cur) {
    WPart *c = w->parts[cur], *slash = w->parts[cur + 1], *max = w->parts[cur + 2];
    max->x = 210.0f;
    c->x = 210.0f - max->width - 12.0f;
    slash->x = c->x;
}

extern "C" void ext171_status_run_task(TWin *w) {
    TWindowStatus_run_task(w);
    align_values(w, 3);
    align_values(w, 8);
}

extern "C" void ext171_status_render(TWin *w) {
    WPart *n = w->parts[12];
    window_text_measure_number(n);
    n->x = n->width * 0.5f + 68.0f;
    WinState *s = ((WinState *(*)(void *))VSLOT(w, 5))(w);
    if (s->open >= 0) {
        long v = number(n);
        if (v > 500) v = 500;
        if (v < 0) v = 0;
        long step = v / 100, rest = v - step * 100;
        float c[2];
        c[0] = w->rect_x + 9.0f + 44.0f;
        c[1] = w->rect_y + 13.0f + 30.5f;
        TWindowStatus_draw_polygon(w, c, s, 0.0f, 26.0f, ext171_photon_color[step], 0, 0xD700);
        if (rest)
            TWindowStatus_draw_polygon(w, c, s, 0.1f, 26.0f, ext171_photon_color[step + 1],
                                       0xD700 - rest * 0xD700 / 100, 0xD700);
        float z = -1.0f / (w->depth + 0.0598f), f = 1.0f - opening(s);
        Quad q;
        ext171_quad_start(1);
        njSetTexture(hud_texlist);
        ext171_set_quad_texture(TEX_SHEET, 0xFFFFFFFF);
        quad(&q, -69.0f * f, -80.0f * f, 69.0f, 80.0f, 118.0f, 80.0f);
        njDrawQuadTexture(&q, z);
        quad(&q, w->rect_x + 9.0f, w->rect_y + 13.0f, 228.0f, 76.0f, 0.0f, 0.0f);
        rect_scale_about_center(s, &q);
        njDrawQuadTexture(&q, z);
        njQuadTextureEnd();
    }
    window_parts_render(w, &w->part_count, s);
}

extern "C" void ext171_palette_run_task(TWin *w) {
    TWindowActionPalette_run_task(w);
    WPart *y = w->parts[6], *shift = w->parts[7];
    // action de Y, choisie par le jeu : 0 parler, 8 page de la palette, 7 se joindre au Photon Blast
    long id = ((unsigned char *)w)[0x68 + 3 * 4 + 1];
    y->flags &= ~2;
    *(long *)((char *)y + 0x34) = TEX_PALETTE;
    if (id == 7)
        sprite_set_uv_from_pixels(y, 0.0f, 165.0f);
    else
        sprite_set_uv_from_pixels(y, id ? 92.0f : 0.0f, 110.0f);
    shift->x = 45.0f;
    shift->y = 53.0f;
    sprite_set_uv_from_pixels(shift, 152.0f, char_options_has_flag(2) ? 55.0f : 0.0f);
}

extern "C" void ext171_palette_render(TWin *w) {
    WinState *s = ((WinState *(*)(void *))VSLOT(w, 5))(w);
    if (s->open >= 0) {
        float z = -1.0f / w->depth, f = opening(s);
        Quad q;
        ext171_quad_start(1);
        njSetTexture(hud_texlist);
        ext171_set_quad_texture(TEX_PALETTE, 0xFFFFFFFF);
        quad(&q, 640.0f - 71.0f * f, 480.0f - 76.0f * f, 71.0f, 83.0f, 184.0f, 110.0f);
        njDrawQuadTexture(&q, z);
        quad(&q, w->rect_x + 9.0f, w->rect_y + 13.0f, 150.0f, 107.0f, 0.0f, 0.0f);
        rect_scale_about_center(s, &q);
        njDrawQuadTexture(&q, z);
        njQuadTextureEnd();
    }
    window_parts_render(w, &w->part_count, s);
}

// ---- coéquipiers : contenu et disposition de la phase 143 (ext/ui143/party.cpp), avec la plaque GC ----
extern "C" {
extern char ext_party_parts[];
WinDef ext171_party_def = { 21.0f, 103.0f, 132.0f, 72.0f, 100.0f, ext_party_parts, ext171_party_offset, 0x328 };
}

extern "C" void ext171_party_render(TWin *w) {
    WinState *s = ((WinState *(*)(void *))VSLOT(w, 5))(w);
    if (s->open >= 0) {
        Quad q;
        ext171_quad_start(1);
        njSetTexture(hud_texlist);
        ext171_set_quad_texture(TEX_SHEET, 0xFFFFFFFF);
        quad(&q, w->rect_x + 9.0f, w->rect_y + 13.0f, 114.0f, 46.0f, 0.0f, 180.0f);
        rect_scale_about_center(s, &q);
        njDrawQuadTexture(&q, -1.0f / w->depth);
        njQuadTextureEnd();
    }
    window_parts_render(w, &w->part_count, s);
}

// ---- radar : sur GC, pas de cadre ; carré assombri sous la carte, boussole dans son coin -------------
struct NjsTexAnim { short sx, sy, cx, cy, u1, v1, u2, v2, texid, attr; };
struct NjsSprite { float x, y, z, sx, sy; long ang; void *tlist; NjsTexAnim *tanim; };
struct Point2 { float x, y; };
struct Point2Col { Point2 *p; unsigned long *col; void *tex; long num; };
extern "C" {
void njDrawTriangle2D(Point2Col *p, long n, long attr, float z);        // 8C39EB20
void njDrawSprite2D(NjsSprite *s, long n, float pri, long attr);        // 8C38BA5C
// textures 2 et 3 de RaderMapFrame.PVM, ajoutées par tools/dc/ui171.py
NjsTexAnim ext171_compass_anim[2] = {
    { 32, 32, 16, 16, 0, 0, 255, 255, 2, 0 },
    { 32, 32, 16, 27, 0, 0, 255, 255, 3, 0 },
};
}

extern "C" void ext171_radar_frame(char *core) {
    Point2 p[3];
    unsigned long col[3];
    Point2Col pc;
    col[0] = col[1] = col[2] = 0x40000000;
    pc.p = p;
    pc.col = col;
    pc.tex = 0;
    pc.num = 1;
    p[0].x = 480.0f;
    p[0].y = 64.0f;
    p[1].x = 608.0f;
    p[1].y = 64.0f;
    p[2].x = 480.0f;
    p[2].y = 192.0f;
    njDrawTriangle2D(&pc, 1, 0x60, -1.6f);      // carte à partir de 0,7 (1 / profondeur) : dessous
    p[0].x = 608.0f;
    p[0].y = 192.0f;
    njDrawTriangle2D(&pc, 1, 0x60, -1.6f);

    NjsSprite s = *(NjsSprite *)(core + 0x16C);
    if (!s.tlist)
        return;
    s.tanim = ext171_compass_anim;
    s.x = 591.0f;
    s.y = 175.0f;
    s.ang = 0;
    njDrawSprite2D(&s, 0, -1.1f, 0x21);         // au-dessus de la carte et des repères
    s.y = 176.0f;
    s.ang = *(long *)(core + 0x15C);
    njDrawSprite2D(&s, 1, -1.05f, 0x21);
}
