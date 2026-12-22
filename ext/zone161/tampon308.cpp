// Phase 308 (docs/dc/428-tampon-sommets.md) : aucune bande ne sort de la liste translucide de Ninja.
//   1. ext308_end_vertex remplace njEndVertex : le pointeur de la liste translucide n'avance plus au-delà de la
//      limite. La bande de trop est écrasée par la suivante. Elle a pu dépasser la limite, d'où SPARE : la fin de
//      la liste n'est jamais remplie, elle reçoit ce dépassement.
//   2. ext308_direct* : décor compilé (njDirectDrawObject), qui écrit la liste sans njEndVertex. La taille du
//      modèle est lue avant d'écrire ; un modèle qui ne tient pas est sauté.
//   3. ext308_sections* : pendant le dessin du décor, la limite est plus basse. Le reste est gardé pour le ciel,
//      les personnages, les effets et l'interface, dessinés après.
// njEndVertex n'utilise que r0 à r4 : ext308_end_vertex aussi (vérifié par tests/test_tampon308.py).
// @flags -O4

extern "C" {
typedef unsigned long u32;
typedef u32 (*Emit)(void *model, u32 **src, u32 cursor, long strips);

void TScene_draw_sections(void *scene);
void TScene_draw_sections_with_lod(void *scene);
extern u32 *_nj_listtype_;                  // adresse du pointeur de la liste en cours
extern u32 _nj_sq_base_;
extern u32 *_nj_vertex_buffer_;             // -0x20 : début de la liste translucide ; -0x18 : début de la percée
extern u32 nj_km_list_trans;
// @sym 8C031790 TScene_draw_sections
// @sym 8C0318C0 TScene_draw_sections_with_lod
// @sym 8C5848A0 _nj_listtype_
// @sym 8C58489C _nj_sq_base_
// @sym 8C58CFFC _nj_vertex_buffer_
// @sym 8C58488C nj_km_list_trans

#define LOW 0x03FFFFFF
#define SPARE 0x14000                       // jamais rempli : une bande entière de 2 560 points y tient
#define SCENE_SPARE 0x24000                 // pendant le décor : 64 Kio de plus pour ce qui vient après

u32 ext308_limit = LOW;                     // sans effet avant le premier décor : le tampon n'existe pas encore
u32 ext308_dropped;                         // bandes sautées (relevé par les essais)
u32 ext308_direct_dropped;                  // modèles compilés sautés

void ext308_end_vertex(u32 cursor) {
    u32 *list = _nj_listtype_;
    cursor &= LOW;
    if (cursor > ext308_limit && list == &nj_km_list_trans) {
        ext308_dropped++;
        return;
    }
    *list = cursor | _nj_sq_base_;
}

// Octets d'un modèle compilé : bandes de « head » octets d'en-tête, nombre de points à +count, 32 octets par point.
static u32 direct_size(const u32 *src, long strips, u32 head, u32 count) {
    const char *p = (const char *)src, *start = p;
    while (strips-- > 0)
        p += head + *(const u32 *)(p + count) * 32;
    return p - start;
}

// Vrai si le modèle tient. grow : le découpage au plan proche ajoute, après la bande
// entière, un en-tête et au plus 4 points par triangle : moins de 6 fois la taille.
static int direct_fits(u32 **src, u32 cursor, long strips, u32 head, u32 count, int grow) {
    u32 *v = _nj_vertex_buffer_;
    u32 at = cursor & LOW, end = v[-6] & LOW, n;
    if (at < (v[-8] & LOW))                 // liste opaque : écrite dans le TA, sans tampon
        return 1;
    n = direct_size(*src, strips, head, count);
    if (at + n > ext308_limit || (grow && at + n * 6 > end)) {
        ext308_direct_dropped++;
        return 0;
    }
    return 1;
}

#define DIRECT(name, orig, head, count, grow)                                       \
u32 name(void *model, u32 **src, u32 cursor, long strips) {                         \
    if (!direct_fits(src, cursor, strips, head, count, grow))                       \
        return cursor;                                                              \
    return ((Emit)orig)(model, src, cursor, strips);                                \
}
DIRECT(ext308_direct, 0x8C39A068, 64, 56, 0)
DIRECT(ext308_direct_d8, 0x8C39A252, 32, 24, 0)
DIRECT(ext308_direct_clip, 0x8C39A2C0, 64, 56, 1)
DIRECT(ext308_direct_d8_clip, 0x8C39A522, 32, 24, 1)

static void set_limit(u32 spare) {
    ext308_limit = (_nj_vertex_buffer_[-6] & LOW) - spare;
}

void ext308_sections(void *scene) {
    set_limit(SCENE_SPARE);
    TScene_draw_sections(scene);
    set_limit(SPARE);
}

void ext308_sections_with_lod(void *scene) {
    set_limit(SCENE_SPARE);
    TScene_draw_sections_with_lod(scene);
    set_limit(SPARE);
}
}
