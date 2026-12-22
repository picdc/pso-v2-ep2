// Phase 299 (docs/dc/414-carte-curseur-gc.md) : carte en grand au style GC (titre, aide, boussole).
//
// Faits GC (PsoV3.dol, export Ghidra) :
// - titre : nom de zone du fichier de textes, collection 9 (« Mountain Area »), par la table 8043E650 ;
//   zone 0xB en Ultimate : celle de 0xE, comme sur DC ;
// - aide : textes 0x11B et 0x11C de la collection 10, deux lignes chacun, à (+487, +41) et (+487, +97) de la fenêtre ;
// - boussole : celle du radar (RaderMapFrame), base et aiguille ; aiguille droite (angle nul) en carte en grand ;
//   points (450, 383) + (16, 16) et (450, 373) + (16, 27).
// Les textes sont lus sur le disque GC à la construction (tools/dc/carte299.py) : ext299_text et ses index.
// Restent au DC : cadre de la fenêtre (TWindowBase_draw_frame), bordure de la carte, flèches, titre en mode défi.
// @flags -O4

struct NjsTexAnim { short sx, sy, cx, cy, u1, v1, u2, v2, texid, attr; };
struct NjsSprite { float x, y, z, sx, sy; long ang; void *tlist; NjsTexAnim *tanim; };
struct Quad { float x1, y1, x2, y2, u1, v1, u2, v2; };
struct WinState { char _pad_0000[0x30]; long open; float depth; };
struct MapAssignment { long area, variant, f_0008; };

extern "C" {
// tools/dc/carte299.py (fichier de travail carte299_gc.cpp)
extern const char ext299_text[];
extern const unsigned short ext299_title_at[5][36];
extern const unsigned short ext299_help_at[5][4];
extern const unsigned char ext299_variant_zone[];
extern const long ext299_variants;
// ext/ui171 : base et aiguille de la boussole GC (textures 2 et 3 de RaderMapFrame.PVM)
extern NjsTexAnim ext171_compass_anim[2];

void *TWindowSubAreaMapDisp_ctor(void *w);                               // 8C1D7EC0
void TWindowSubAreaMapDisp_draw_texture(void *w, WinState *s);           // 8C1D8200
void TWindowBase_draw_opening_outline(void *w);                          // 8C0DB880
void TWindowBase_draw_frame(void *w, WinState *s);                       // 8C0DB938
void text_label_draw_wrap(void *l, WinState *s);                         // 8C19A0E8
void *text_label_init(void *l, const char *text);                        // 8C19A088
void text_label_dtor(void *l, long flags);                               // 8C19A0A8
void *syMalloc_wrap(unsigned long n);                                    // 8C011ECC
void *ext299_new_array(unsigned long n);                                 // 8C18E3B4
void ext299_delete_array(void *p);                                       // 8C18E370
void text_draw_set_params(WinState *s, long a, long b, float z, float w);   // 8C19A8D8
void font_draw_string_clipped(float *pos, const char *s, unsigned long color, float z);   // 8C19A908
long get_current_map_area(void);                                         // 8C032B10
long floor_get_map_assignment(long floor, MapAssignment *out);           // 8C1A9F68
void camera_screen_save_disable_clip(void);                              // 8C0A3094
void camera_screen_restore(void);                                        // 8C0A30E4
void njSetTexture(void *texlist);                                        // 8C38F718
void ext299_quad_start(long trans);                                      // 8C397DF4
void ext299_set_quad_texture(long n, unsigned long color);               // 8C397E62
void njDrawQuadTexture(Quad *q, float z);                                // 8C397FDE
void njQuadTextureEnd(void);                                             // 8C397E52
void njDrawSprite2D(NjsSprite *s, long n, float pri, long attr);         // 8C38BA5C
extern long challenge_mode_ctrl;                                         // 8C527F40
extern long current_floor;                                               // 8C45C904
extern unsigned long difficulty;                                         // 8C480EC0
extern unsigned long language;                                           // 8C477C88
extern void *TRaderMapCore_frame_texlist;                                // 8C4E64E4
}
// @sym 8C18E3B4 ext299_new_array
// @sym 8C18E370 ext299_delete_array
// @sym 8C397DF4 ext299_quad_start
// @sym 8C397E62 ext299_set_quad_texture
// @sym 8C527F40 challenge_mode_ctrl
// @sym 8C45C904 current_floor
// @sym 8C480EC0 difficulty
// @sym 8C477C88 language
// @sym 8C4E64E4 TRaderMapCore_frame_texlist

#define ZONES 36
#define ZONE_EP2 0x12                // zone DC de l'épisode II ; variante -> zone GC : ext299_variant_zone
#define GC_LAB 0x12                  // le Labo : zone GC 0x12, variante 1 de la ville sur DC (phase 194)
#define TITLE_LABEL 0x78
#define TITLE_TEXT 0x7C
#define PAD_ON 0x74

static long lang(void) {
    return language < 5 ? (long)language : 1;
}

// Zone GC de la carte ouverte, ou -1 (titre du DC gardé).
static long gc_zone(void) {
    long area = get_current_map_area();
    MapAssignment m;
    long zone = area;
    if (area == ZONE_EP2) {
        if (!floor_get_map_assignment(current_floor, &m) || m.area != ZONE_EP2 || m.variant < 0 || m.variant >= ext299_variants)
            return -1;
        zone = ext299_variant_zone[m.variant];
    } else if (area == 0) {
        if (floor_get_map_assignment(0, &m) && m.area == 0 && m.variant == 1)
            zone = GC_LAB;
    } else if (area < 0 || area >= ZONE_EP2) {
        return -1;
    }
    if (zone == 0xB && difficulty >= 3)
        zone = 0xE;
    return zone < ZONES ? zone : -1;
}

extern "C" const char *ext299_map_title(void) {
    long z = gc_zone();
    return z < 0 ? 0 : ext299_text + ext299_title_at[lang()][z];
}

// Remplace le titre posé par le constructeur du jeu : même tampon (new[]) et même libellé (0x24 octets).
extern "C" void *ext299_map_disp_ctor(void *w) {
    TWindowSubAreaMapDisp_ctor(w);
    const char *t = challenge_mode_ctrl ? 0 : ext299_map_title();
    if (!t)
        return w;
    unsigned long n = 0;
    while (t[n])
        n++;
    char *s = (char *)ext299_new_array(n + 1);
    if (!s)
        return w;
    for (unsigned long i = 0; i <= n; i++)
        s[i] = t[i];
    void *l = syMalloc_wrap(0x24);
    if (!l) {
        ext299_delete_array(s);
        return w;
    }
    text_label_init(l, s);
    char *p = (char *)w;
    text_label_dtor(*(void **)(p + TITLE_LABEL), 1);
    ext299_delete_array(*(char **)(p + TITLE_TEXT));
    *(void **)(p + TITLE_LABEL) = l;
    *(char **)(p + TITLE_TEXT) = s;
    return w;
}

// Aide du zoom : quatre lignes, places du GC rapportées à la fenêtre DC (8, 256) ; interligne 20, comme le DC.
#define HELP_X (8.0f + 487.0f)
#define HELP_Y1 (256.0f + 41.0f)
#define HELP_Y2 (256.0f + 97.0f)
#define LINE 20.0f

extern "C" void ext299_zoom_help(WinState *st) {
    float z = -1.0f / (st->depth + 0.1794f);
    unsigned long color = 0xFFFFFFFF;
    if (st->open < 6)
        color = (long)((float)(st->open * 0xFF) * 0.16666667f) << 24 | 0xFFFFFF;
    text_draw_set_params(st, 0, 0, z, 100000.0f);
    const unsigned short *at = ext299_help_at[lang()];
    float pos[2];
    pos[0] = HELP_X;
    for (long i = 0; i < 4; i++) {
        pos[1] = (i < 2 ? HELP_Y1 : HELP_Y2) + (i & 1) * LINE;
        font_draw_string_clipped(pos, ext299_text + at[i], color, 1000000.0f);
    }
}

// Rendu de TWindowSubAreaMapDisp (vtable 8C2823F8, emplacement 2) : celui du DC, l'aide du GC en plus.
extern "C" void ext299_map_render(void *w) {
    void **vt = *(void ***)((char *)w + 0x18);
    WinState *s = ((WinState *(*)(void *))vt[2 + 5])(w);
    TWindowBase_draw_opening_outline(w);
    TWindowBase_draw_frame(w, s);
    text_label_draw_wrap(*(void **)((char *)w + TITLE_LABEL), s);
    if (*(long *)((char *)w + PAD_ON)) {
        ext299_zoom_help(s);
        TWindowSubAreaMapDisp_draw_texture(w, s);
    }
}

// Cadre de la carte en grand (détour de rader_map_draw_full_frame 8C102810) : la bordure du DC, puis la boussole GC
// à la place de l'hexagone.
static void edge(Quad *q, float x1, float y1, float x2, float y2, float u2, float v2) {
    q->x1 = x1;
    q->y1 = y1;
    q->x2 = x2;
    q->y2 = y2;
    q->u1 = 0.0f;
    q->v1 = 0.0f;
    q->u2 = u2;
    q->v2 = v2;
    njDrawQuadTexture(q, 0.8f);
}

extern "C" void ext299_full_frame(char *core) {
    Quad q;
    camera_screen_save_disable_clip();
    if (TRaderMapCore_frame_texlist)
        njSetTexture(TRaderMapCore_frame_texlist);
    ext299_quad_start(1);
    ext299_set_quad_texture(0, 0xFFFFFFFF);
    edge(&q, 30.0f, 286.0f, 482.0f, 288.0f, 0.75f, 0.0625f);
    edge(&q, 30.0f, 416.0f, 482.0f, 418.0f, 0.75f, 0.0625f);
    edge(&q, 30.0f, 286.0f, 32.0f, 418.0f, 0.0625f, 0.75f);
    edge(&q, 480.0f, 286.0f, 482.0f, 418.0f, 0.0625f, 0.75f);
    njQuadTextureEnd();
    NjsSprite s = *(NjsSprite *)(core + 0x16C);
    if (s.tlist) {
        s.tanim = ext171_compass_anim;
        s.x = 466.0f;
        s.y = 399.0f;
        s.ang = 0;
        njDrawSprite2D(&s, 0, -1.1f, 0x21);
        s.y = 400.0f;
        njDrawSprite2D(&s, 1, -1.05f, 0x21);
    }
    camera_screen_restore();
}

// ---- curseur de verrouillage : le liseré noir du GC (ext299_black_object, carte299_gc.cpp) est dessiné avant le modèle
// du DC (identique au modèle principal du GC) par les copies modifiées de LockOn_draw_action_marker et
// TMainCursor_draw_target_marker (ext/carte299/core.json, fonctions de preuve). Couleurs : celles du DC ; le noir en plus.
extern "C" const float ext299_black[4] = { 1.0f, 0.0f, 0.0f, 0.0f };
