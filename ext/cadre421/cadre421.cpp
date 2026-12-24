// Phase 421 (docs/dc/531-cadres-gc.md) : cadre des menus, bordure de la carte et flèche du salon au style GC.
//
// Faits GC (PsoV3.dol, export Ghidra) :
// - fond de menu (8024C6B0) : carreau rayé de 16 x 16 étiré à gauche et sous la vue 3D, coin arrondi, deux filets cyan ;
//   il apparaît et s'efface de 0,09 par image (8024C524) ;
// - menu Start (802AD6B4) : une seule plaque de 116 points, une ligne tous les 16 points, barre orange (ligne choisie) ou
//   cyan (menu parent) ; la hauteur suit le nombre de lignes en huit images ;
// - reflet (8024540C, 80245258, rythme 80245B94) : une ligne sur quatre, additive, passe sur tous les cadres ;
// - carte en grand (801FADFC, mode 1) : rectangle noir à 25 %, sans bordure ;
// - flèche du salon : le GC (801C70C4) y dessine le grand chevron obj_f_blackcarsol dans la couleur du joueur : un mot dans core.json.
// Toutes les images sont dans b256_mainmenu, déjà ajoutée par ext/ui171 (texture 11).
// @flags -O4 -cw_inline noauto

struct Quad { float x1, y1, x2, y2, u1, v1, u2, v2; };
struct WinState {
    float x, y, w, h;
    char _pad_0010[0x10];
    float cx, cy, sx, sy;            // +0x20
    long open;                       // +0x30
    float depth;                     // +0x34
    long _pad_0038[2];
};
struct Window {
    char _pad_0000[0x18];
    void **vt;                       // +0x18
    char _pad_001C[0x48 - 0x1C];
    float x, y, w, h;                // +0x48
};
struct Label { const char *text; float x, y, w, text_w; unsigned long color; signed char state; unsigned char flags; short _pad; float reveal; };
struct Command { Window win; char _pad_0058[0x6C - 0x58]; Label *label; };
struct Menu {
    char _pad_0000[0x20];
    unsigned long flags;             // +0x20 : 1 ouvert, 2 vue réduite
    char _pad_0024[0x50 - 0x24];
    signed char step_x, step_y;      // +0x50
    char _pad_0052[6];
    Command *commands[6];            // +0x58
};
struct Point2 { float x, y; };
struct Point2Col { Point2 *p; unsigned long *col; void *tex; long num; };

extern "C" {
void TWindowBase_draw_frame_row(Window *w, void *q, WinState *s);        // 8C0DBB64
void rect_scale_about_center(WinState *s, Quad *q);                      // 8C0DEB38
void text_draw_set_params(WinState *s, long a, long b, float z, float w);   // 8C19A8D8
void font_draw_string_clipped(float *pos, const char *s, unsigned long color, float z);   // 8C19A908
void camera_screen_save_disable_clip(void);                              // 8C0A3094
void camera_screen_restore(void);                                        // 8C0A30E4
void blend_mode_set_additive(void);                                      // 8C0C5674
void blend_mode_set_alpha(void);                                         // 8C0C5690
void njSetTexture(void *texlist);                                        // 8C38F718
void ext421_quad_start(long trans);                                      // 8C397DF4
void ext421_set_quad_texture(long n, unsigned long color);               // 8C397E62
void njDrawQuadTexture(Quad *q, float z);                                // 8C397FDE
void njQuadTextureEnd(void);                                             // 8C397E52
void njDrawPolygon2D(Point2Col *p, long n, float pri, long attr);        // 8C39BE6C : contour, n sommets
extern void *hud_texlist;                                                // 8C480900
}
// @sym 8C397DF4 ext421_quad_start
// @sym 8C397E62 ext421_set_quad_texture
// @sym 8C480900 hud_texlist

#define SHEET 11
extern "C" {
float ext421_fade = 0.0f;            // fond de menu, 0 à 1
long ext421_shine = -90;             // reflet : attente si négatif, sinon images depuis son départ
}
#define fade ext421_fade
#define shine ext421_shine
static long rows_h = 0;              // hauteur des lignes, en points
static float plate_z = 1.0f;
static unsigned long shine_wait = 0x2F;
static Window *frame_win = 0;
static WinState *frame_state = 0;

// Un morceau de la planche : place à l'écran, puis place dans la planche, en points.
struct Piece { short r[8]; };
static const Piece TILE = { { 0, 0, 640, 16, 19, 239, 35, 255 } };
static const Piece EDGE[3] = {       // coin arrondi, filet vertical, filet horizontal (décalés au coin de la vue)
    { { 0, -16, 16, 0, 1, 239, 17, 255 } }, { { -1, -480, 1, -16, 236, 62, 240, 66 } }, { { 16, -1, 640, 1, 236, 62, 240, 66 } } };
static const Piece PLATE[4] = {      // attache, haut, une ligne, bas
    { { 29, 84, 47, 112, 230, 0, 248, 28 } }, { { 29, 112, 145, 135, 0, 80, 116, 103 } },
    { { 29, 0, 145, 16, 0, 103, 116, 119 } }, { { 29, 0, 145, 39, 0, 135, 116, 174 } } };
static const Piece BAR[2] = { { { 39, 0, 135, 16, 236, 44, 240, 48 } }, { { 39, 0, 135, 16, 236, 62, 240, 66 } } };

static void put(const Piece *c, float z, float dx, float dy, WinState *s) {
    float f[8];
    for (long i = 0; i < 8; i++)
        f[i] = i < 4 ? c->r[i] + (i & 1 ? dy : dx) : c->r[i] * (1.0f / 256.0f);
    if (s)
        rect_scale_about_center(s, (Quad *)f);
    njDrawQuadTexture((Quad *)f, z);
}

static void begin(unsigned long color) {
    ext421_quad_start(1);
    njSetTexture(hud_texlist);
    ext421_set_quad_texture(SHEET, color);
}

static WinState *state_of(Window *w) {
    return ((WinState *(*)(Window *))w->vt[2 + 5])(w);
}

// ---- fond des menus et plaque du menu Start (vtable de TWindowMainMenu, render : vide sur DC) --------
extern "C" void ext421_menu_render(Menu *m) {
    fade += m->flags & 1 ? 0.09f : -0.09f;
    if (fade > 1.0f)
        fade = 1.0f;
    if (fade < 0.0f)
        fade = 0.0f;
    if (++shine >= 192)
        shine = -60 - (long)((shine_wait = shine_wait * 109 + 57) >> 3 & 63);
    if (!(m->flags & 2) || fade <= 0.0f)
        return;
    float x = m->step_x * 53.333332f, y = 480.0f - m->step_y * 74.666664f, t;
    camera_screen_save_disable_clip();
    begin((unsigned long)(long)(fade * 255.0f) << 24 | 0xFFFFFF);
    for (t = y - 16.0f; t > -16.0f; t -= 16.0f)
        put(&TILE, 0.1f, x - 640.0f, t, 0);
    for (t = y; t < 480.0f; t += 16.0f)
        put(&TILE, 0.1f, 0.0f, t, 0);
    long i, n = 0;
    for (i = 0; i < 3; i++)
        put(&EDGE[i], 0.1001f, x, y, 0);
    plate_z = 1.0f;
    for (i = 0; i < 6; i++)
        if (m->commands[i]) {
            n += 16;
            t = -1.0f / state_of(&m->commands[i]->win)->depth;
            if (t < plate_z)         // la plus lointaine : la plaque passe sous toutes les lignes
                plate_z = t;
        }
    if (n) {
        rows_h += rows_h < n ? 8 : rows_h > n ? -8 : 0;
        put(&PLATE[0], plate_z, 0.0f, 0.0f, 0);
        put(&PLATE[1], plate_z, 0.0f, 0.0f, 0);
        for (i = rows_h; i > 0; i -= 16)
            put(&PLATE[2], plate_z, 0.0f, 119.0f + i, 0);
        put(&PLATE[3], plate_z, 0.0f, 135.0f + rows_h, 0);
    }
    njQuadTextureEnd();
    camera_screen_restore();
}

// Une ligne du menu Start : le jeu garde ses fenêtres (30 points par ligne, à partir de 99) ; ici, 16 points sur la plaque.
extern "C" void ext421_command_render(Command *c) {
    WinState *g = state_of(&c->win);
    Label *l = c->label;
    if (g->open < 0)
        return;
    WinState s = *g;
    s.cx = 87.0f;                    // milieu de la plaque
    s.cy = 135.0f + (c->win.y - 99.0f) * (16.0f / 30.0f);
    if (l->state) {
        begin(0xFFFFFFFF);
        put(&BAR[l->state - 1], plate_z + 0.0001f, 0.0f, s.cy, &s);
        njQuadTextureEnd();
    }
    s.sx *= l->text_w > 110.0f ? 88.0f / l->text_w : 0.8f;
    s.sy *= 0.8f;
    float pos[2];
    pos[0] = 87.0f - l->text_w * 0.5f;
    pos[1] = s.cy;
    text_draw_set_params(&s, 0, 1, plate_z + 0.0002f, 100000.0f);
    font_draw_string_clipped(pos, l->text, l->color, l->reveal);
}

static unsigned long dark[4] = { 0, 0, 0, 0 };        // couleurs des quatre sommets
static void box(float x0, float y0, float x1, float y1, float x2, float y2, float x3, float y3, float pri) {
    Point2 p[4] = { { x0, y0 }, { x1, y1 }, { x2, y2 }, { x3, y3 } };
    Point2Col pc = { p, dark, 0, 4 };
    njDrawPolygon2D(&pc, 4, pri, 0x60);
}

// ---- reflet : passe sur chaque cadre, juste après son tracé -----------------------------------------
extern "C" void ext421_frame_row(Window *w, void *q, WinState *s) {
    frame_win = w;
    frame_state = s;
    TWindowBase_draw_frame_row(w, q, s);
}

extern "C" void ext421_frame_end(void) {
    Window *w = frame_win;
    WinState *s = frame_state;
    njQuadTextureEnd();
    if (shine < 0)
        return;
    dark[0] = dark[2] = 0x00282828;
    float in = w->w - 24.0f, x = w->x + 12.0f, y = w->y + 12.0f, end = w->y + w->h - 12.0f;
    float head = (shine - (long)(y * 0.25f) * 0.2f) * 5.0f - 100.0f - x;
    blend_mode_set_additive();
    for (; y < end; y += 4.0f, head -= 1.0f)
        if (head > 0.0f && head < in) {
            float f = head / in;
            dark[1] = dark[3] = (unsigned long)(long)((f <= 0.5f ? f : 1.0f - f) * 510.0f) << 24 | 0x282828;
            box(x, y, x + head, y - 0.5f, x + in, y, x + head, y + 1.5f, s->depth + 0.01f);   // losange fin : vide aux bouts
        }
    blend_mode_set_alpha();
}

// ---- carte en grand : rectangle noir à 25 % sous la carte (mode 1 de 801FADFC) -----------------------
extern "C" void ext421_map_shade(void) {
    dark[0] = dark[1] = dark[2] = dark[3] = 0x40000000;
    box(32.0f, 288.0f, 480.0f, 288.0f, 480.0f, 416.0f, 32.0f, 416.0f, -1.6f);
}
