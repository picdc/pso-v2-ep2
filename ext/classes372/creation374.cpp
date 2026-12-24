// @flags -O4 -cw_inline noauto
// Phase 374 (docs/dc/474-classes-gc-creation.md) : douze classes à l'écran de choix.
//
// Le curseur et la première classe montrée sont maintenant des rangs (0 à 11) dans l'ordre du GC, quatre classes par type.
// Tables et images : tools/dc/creation374.py (tables374.cpp du dossier de travail). Les autres fonctions de l'écran sont
// recompilées depuis leur preuve (core.json) ; le panneau d'information (8C196CA4), sans preuve exacte, est gardé tel quel et
// appelé avec des valeurs qui lui font lire nos tables.
extern "C" {

struct Vec2f { float x, y; };
struct CharSel { char _00[0x20]; long state, shown_class, class_index; };

void chara_making_draw_sprite(long id, struct Vec2f *pos, struct Vec2f *size, float z, float alpha);   // 8C195F18
// @sym 8C195F18 chara_making_draw_sprite
void TObjCMSprCharSelBG_draw_polygon_8C196CA4(struct CharSel *o);                                      // 8C196CA4
// @sym 8C196CA4 TObjCMSprCharSelBG_draw_polygon_8C196CA4
extern char ***language_text;                                                                          // 8C477C80
// @sym 8C477C80 language_text

char *ext374_noms[3] = { "HUcaseal", "FOmar", "RAmarl" };   // fenêtre de confirmation
extern long ext374_ordre[12];                            // tables374.cpp : rang -> classe
char *ext374_lignes[43 + 4 * 12];
char **ext374_sections[12];
char ***ext374_textes = ext374_sections;                 // lu par 8C196CA4 à la place de language_text

long ext374_classe(long rang) {
    return ext374_ordre[rang >= 0 && rang < 12 ? rang : 0];
}

long ext374_portrait(long rang) {                        // le bas du portrait suit
    long c = ext374_classe(rang);
    return c < 9 ? 45 + 2 * c : 148 + 3 * (c - 9);
}

long ext374_nom(long rang) {
    long c = ext374_classe(rang);
    return c < 9 ? 64 + c : 150 + 3 * (c - 9);
}

// 8C196CA4 dessine le nom de la classe n par l'image n + 64 : 73 à 75 (les fonds de type) sont ici nos trois noms.
void ext374_image_panneau(long id, struct Vec2f *pos, struct Vec2f *size, float z, float alpha) {
    if (id >= 73 && id <= 75)
        id = 150 + 3 * (id - 73);
    chara_making_draw_sprite(id, pos, size, z, alpha);
}

// 8C196CA4 calcule la classe du centre par k = montrée + 2, moins 9 si k >= 9 : montrée = classe + 7 donne la classe, 0 à 11.
void ext374_panneau(struct CharSel *o) {
    long rang = o->shown_class, i;
    char **t = language_text[11];
    for (i = 0; i < 36; i++)
        ext374_lignes[43 + i] = t[43 + i];
    for (i = 0; i < 12; i++)
        ext374_lignes[43 + 36 + i] = t[347 + i];         // NB_LIGNES de creation374.py
    ext374_sections[11] = ext374_lignes;
    o->shown_class = ext374_classe(rang + 2 >= 12 ? rang - 10 : rang + 2) + 7;
    TObjCMSprCharSelBG_draw_polygon_8C196CA4(o);
    o->shown_class = rang;
}

// Menus de costume et de peau : le cadre du DC tient dix choix. Au-delà (18 costumes, 25 peaux), la dizaine du choix courant.
void draw_sprite_unit_scale(long id, float z, struct Vec2f *pos, float alpha);   // 8C195EF8
// @sym 8C195EF8 draw_sprite_unit_scale

long ext374_visible(long i, long choix) {
    long d = choix / 10 * 10;
    return i >= d && i < d + 10;
}

void ext374_nombre(long v, struct Vec2f *pos, float alpha) {   // images 95 à 105 : 0 à 10
    struct Vec2f p = *pos;
    if (v <= 10) {
        draw_sprite_unit_scale(95 + v, -3.4f, &p, alpha);
        return;
    }
    p.x -= 7.0f;
    draw_sprite_unit_scale(95 + v / 10, -3.4f, &p, alpha);
    p.x += 10.0f;
    draw_sprite_unit_scale(95 + v % 10, -3.4f, &p, alpha);
}

}
