// Phase 422 (docs/dc/532-ecrans-titre-creation.md) : écran de titre et menus d'avant-partie du GC.
//
// Faits GC (PsoV3.dol, export Ghidra) :
// - titre (80336150) : fond, éclair (80335CB8 : images 150 à 170 sur 300), le même fond percé d'hexagones, puis les cercles
//   magiques (80335EB0 : un tour en 900 images, les trois petits deux fois plus vite, à l'envers ; éclat blanc de 150 à 180) ;
//   logo par-dessus (803352C0) ;
// - menus : quadrillage (80299F44) et cercles de code additifs, cinq images de trois temps (8029B25C) ;
// - titre des menus (802A02E0) : huit copies au huitième de la lumière, qui se rejoignent en dix images (802A0418).
// Les images viennent de tools/dc/ecrans422.py, sur le disque ; les filets aussi (ADDRAWLINETASK.PRS, jeu 3).
// @flags -O4

struct TexName { const char *name; unsigned long attr; void *addr; };
struct TexList { TexName *t; unsigned long n; };
struct Quad { float x1, y1, x2, y2, u1, v1, u2, v2; };
struct QuadEx { float x, y, z, vx1, vy1, vx2, vy2, _1C, u, v, vu1, vv1, vu2, vv2, _38, _3C; };
struct AdTitle {
    long _00;
    unsigned short flags;            // +0x04 : 1 = à détruire
    char _06[0x94 - 0x06];
    float step;                      // +0x94 : 1 à la création (échelle x du DC), puis une unité par image
    float row;                       // +0x98 : 1 à la création ; EPISODE_ROW, choix de l'épisode (phase 466)
    unsigned char mode;              // +0x9C
    long alpha;                      // +0xA0
    float x, y;                      // +0xA4 : aide, à droite
};

extern "C" {
void blend_mode_set_additive(void);                                      // 8C0C5674
void blend_mode_set_alpha(void);                                         // 8C0C5690
void njSetTexture(TexList *l);                                           // 8C38F718
void ext422_quad_start(long trans);                                      // 8C397DF4
void ext422_set_quad_texture(long n, unsigned long color);               // 8C397E62
void njDrawQuadTexture(Quad *q, float z);                                // 8C397FDE
void njDrawQuadTextureEx(QuadEx *q);                                     // 8C398090
void njQuadTextureEnd(void);                                             // 8C397E52
float njSin(long a);                                                     // 8C38BA4C
float njCos(long a);                                                     // 8C399094
unsigned long text_get_max_line_width(const char *s);                    // 8C04BC38
void draw_text_at(float x, float y, const char *s, unsigned long color); // 8C04B58C
void *TAdDrawLineCtrl_create(void *parent, long n, float z);             // 8C227FC8
extern TexList ext422_title_list, ext422_back_list;                      // 8C2FAF90, 8C328114
extern TexList *ad_title_texlist_ptr;                                    // 8C4ECF40
extern unsigned char ad_title_phase;                                     // 8C4ECF44
extern const char ***language_text;                                      // 8C477C80
extern long frontend_next_screen;                                        // 8C334B78
}
// @sym 8C334B78 frontend_next_screen
// @sym 8C397DF4 ext422_quad_start
// @sym 8C397E62 ext422_set_quad_texture
// @sym 8C2FAF90 ext422_title_list
// @sym 8C328114 ext422_back_list
// @sym 8C477C80 language_text
// @sym 8C4ECF40 ad_title_texlist_ptr
// @sym 8C4ECF44 ad_title_phase

// Planches : fond 0 à 7, logo 8 et 10, mots 9, fond percé 11 à 18, grand cercle 19, petits cercles et halo 20.
// Le jeu recopie dans ce tampon le nom de chaque texture lue (28 octets dans le PVM) : pas une chaîne constante, qu'il
// déborderait (phase 449, docs/dc/532-ecrans-titre-creation.md).
static char tex_name[32] = "ext422";
#define T { tex_name, 0, 0 }
extern "C" {
TexName ext422_title_names[21] = { T, T, T, T, T, T, T, T, T, T, T, T, T, T, T, T, T, T, T, T, T };
TexName ext422_back_names[13] = { T, T, T, T, T, T, T, T, T, T, T, T, T };
}

static long title_frame = 0, back_frame = 0;

// Le mélange est lu à l'ouverture de la série : 0 opaque, 1 transparent, 2 additif.
static void begin(long mode) {
    if (mode == 2)
        blend_mode_set_additive();
    else
        blend_mode_set_alpha();
    ext422_quad_start(mode != 0);
}

// Une série se ferme avant d'en ouvrir une autre : sinon seule la dernière se voit.
static void next(long mode) {
    njQuadTextureEnd();
    begin(mode);
}

static void finish(void) {
    njQuadTextureEnd();
    blend_mode_set_alpha();
}

static void quad(long tex, unsigned long color, float z, float x, float y, float w, float h, float u1, float v1, float u2, float v2) {
    Quad q;
    q.x1 = x;
    q.y1 = y;
    q.x2 = x + w;
    q.y2 = y + h;
    q.u1 = u1;
    q.v1 = v1;
    q.u2 = u2;
    q.v2 = v2;
    ext422_set_quad_texture(tex, color);
    njDrawQuadTexture(&q, z);
}

static void whole(long tex, float z, float x, float y, float size) {
    quad(tex, 0xFFFFFFFF, z, x, y, size, size, 0.0f, 0.0f, 1.0f, 1.0f);
}

// Un fond de 640 x 480 en huit morceaux.
static void layer(long tex, float z) {
    for (long i = 0; i < 8; i++)
        if (i < 4)
            whole(tex + i, z, (i >> 1) * 256.0f, (i & 1) * 256.0f, 256.0f);
        else
            whole(tex + i, z, 512.0f, (i - 4) * 128.0f, 128.0f);
}

// Un cercle : carré de côté size, centré en (x, y), tourné ; ses points sont (u, u + s) x (0, s) de la planche.
static void ring(long tex, unsigned long color, float z, float size, float x, float y, long angle, float u, float s) {
    QuadEx q;
    float c = njCos(angle) * size, n = njSin(angle) * size;
    q.x = x + (n - c) * 0.5f;
    q.y = y - (n + c) * 0.5f;
    q.z = z;
    q.vx1 = c;
    q.vy1 = n;
    q.vx2 = -n;
    q.vy2 = c;
    q.u = u;
    q.v = 0.0f;
    q.vu1 = s;
    q.vv1 = 0.0f;
    q.vu2 = 0.0f;
    q.vv2 = s;
    ext422_set_quad_texture(tex, color);
    njDrawQuadTextureEx(&q);
}

extern "C" void ext422_title_background(void) {
    static const float SMALL[3][2] = { { -137.0f, -79.0f }, { 137.0f, -79.0f }, { 0.0f, 156.0f } };
    long f = title_frame, k = f % 300 - 150, i;
    title_frame = f >= 899 ? 0 : f + 1;
    njSetTexture(&ext422_title_list);
    begin(0);
    layer(0, 1.0f / 150.0f);
    if (k >= 0 && k < 21) {
        float r = k * 13.44f;
        i = 255 - k * 12;
        next(2);
        quad(20, 0xFF000000 | i << 16 | i << 8 | i, 1.0f / 140.0f, 320.0f - r, 200.0f - r, r + r, r + r, 0.57421875f, 0.0f, 0.82421875f, 0.25f);
    }
    next(1);
    layer(11, 1.0f / 130.0f);
    whole(8, 0.1f, 64.0f, 61.0f, 256.0f);
    whole(10, 0.1f, 320.0f, 61.0f, 256.0f);
    next(2);
    quad(9, 0xFFFFFFFF, 0.1f, 344.0f, 428.0f, 256.0f, 22.0f, 0.0f, 160.0f / 256.0f, 1.0f, 182.0f / 256.0f);
    quad(9, 0xFFFFFFFF, 0.1f, 600.0f, 428.0f, 24.0f, 22.0f, 0.0f, 182.0f / 256.0f, 24.0f / 256.0f, 204.0f / 256.0f);
    k = k < 0 || k > 30 ? 0 : k < 15 ? k : 30 - k;                       // éclat, 0 à 15
    unsigned long color = 0xFF000000 | k * 17 << 16 | 0x58 + k * 167 / 15 << 8 | 0x73 + k * 140 / 15;
    long a = (f << 16) / 900;
    float c = njCos(a), s = njSin(a);
    ring(19, color, 1.0f / 120.0f, 430.0f, 320.0f, 220.0f, -a, 0.0f, 0.83984375f);
    ring(20, color, 1.0f / 119.0f, 178.0f, 320.0f, 220.0f, a, 0.0f, 0.34765625f);
    for (i = 0; i < 3; i++)
        ring(20, color, 1.0f / 118.0f, 104.0f, 320.0f - (SMALL[i][0] * c - SMALL[i][1] * s), 220.0f + (SMALL[i][0] * s + SMALL[i][1] * c),
             a * -2, 0.349609375f, 0.203125f);
    finish();
}

// ---- fond des menus (vtable de TAdBack, render) ----------------------------------------------------------------------
extern "C" void ext422_back_render(void) {
    back_frame = back_frame >= 14 ? 0 : back_frame + 1;
    njSetTexture(&ext422_back_list);
    begin(0);
    layer(0, 1.0f / 150.0f);
    next(2);
    quad(8 + back_frame / 3, 0xFFFFFFFF, 1.0f / 149.0f, 0.0f, 0.0f, 640.0f, 480.0f, 0.0f, 0.0f, 1.0f, 1.0f);
    finish();
}

// ---- titre des menus (vtable de TAdTitle, run_task et render) ----------------------------------------------------------
// Phase 466 (docs/dc/610) : le choix de l'épisode (ext/zone190, écran 24) crée le titre du choix du mode ; il prend la rangée d'après.
#define SCREEN_EPISODE 24
#define EPISODE_ROW 4.0f

extern "C" void ext422_ad_title_run(AdTitle *t) {
    if (ad_title_phase) {                                                // sortie : fondu, à la durée du DC
        t->alpha -= 63;
        if (t->alpha < 0) {
            t->alpha = 0;
            t->flags |= 1;
        }
    } else {
        if (t->step == 1.0f) {
            TAdDrawLineCtrl_create(t, 3, 0.0f);
            if (t->mode == 1 && frontend_next_screen == SCREEN_EPISODE)
                t->row = EPISODE_ROW;
        }
        if (t->step < 12.0f)
            t->step += 1.0f;
        t->alpha = t->alpha > 243 ? 255 : t->alpha + 12;
    }
    t->x = 620.0f - text_get_max_line_width(language_text[18][t->mode]);
    t->y = 86.0f;
}

extern "C" void ext422_ad_title_render(AdTitle *t) {
    float d = 12.0f - t->step, v = (t->row == EPISODE_ROW ? EPISODE_ROW : (float)t->mode) * (40.0f / 256.0f);
    d = d * d * 0.2f;
    unsigned long color = (ad_title_phase ? t->alpha >> 3 : 0x1F) << 24 | 0xFFFFFF;
    njSetTexture(ad_title_texlist_ptr);
    begin(2);
    for (long i = 0; i < 8; i++) {
        float x = 64.0f - d * (i < 4 ? 5 - i : i - 9);
        quad(0, color, 1.0f / 113.0f, x, 43.0f, 256.0f, 40.0f, 0.0f, v, 1.0f, v + 40.0f / 256.0f);
        quad(1, color, 1.0f / 113.0f, x + 256.0f, 43.0f, 256.0f, 40.0f, 0.0f, v, 1.0f, v + 40.0f / 256.0f);
    }
    finish();
    draw_text_at(t->x, t->y, language_text[18][t->mode], t->alpha << 24 | 0xFFFFFF);
}
