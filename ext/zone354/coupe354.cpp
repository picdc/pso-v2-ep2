// Phase 354 (docs/dc/464-budget-ta.md) : zone 0x12, rien n'est dessiné au-delà de la distance de vue de la carte
// (800 ; 460 en Jungle Nord, 520 en Jungle Est, 650 sur la Côte), et un brouillard plein à cette distance cache la coupure. But : le volume rangé par le TA tient dans sa zone (0x10F700).
//
// Le jeu coupe une salle quand son centre est trop loin : une grande salle apparaît d'un coup, tout près du joueur. Ici une
// salle est gardée tant qu'un de ses bords peut être assez près, et chaque élément du décor est jugé seul, à la profondeur
// de son point le plus proche. Le brouillard du PVR suit aussi la profondeur : un élément coupé était déjà tout à fait noyé.
//   - TScene_update_section_visibility (8C031C98) : ext354_begin, puis ext354_section_far ;
//   - scene_draw_direct_objects (8C0319FC) : ext354_direct_visible (rayon rangé par tools/convert/cull.py en +4) ;
//   - éléments fixes et animés : ext169_in_view (ext/zone169/cull169.cpp) lit ext169_depth ;
//   - fog_area_load (8C1219E4) : ext354_fog_area.
// @flags -O4

extern "C" {

struct Fog354 {                         // entrée de FOGENTRY.DAT, 0x40 octets
    unsigned long mode, color;
    float far_z, link_speed;
    long _10;
    unsigned long count;
    float val[8];
    unsigned char key[8];
};
struct FogSlot354 { char _pad_0000[0x40]; long active_entry; };

long get_current_map_area(void);
void fog_entry_set(long n, Fog354 *e);
extern long current_map_variation;
extern FogSlot354 *fog_ctrl_slot_ptrs[4];
extern long fog_ctrl_current;
// @sym 8C032B10 get_current_map_area
// @sym 8C12285C fog_entry_set
// @sym 8C45C908 current_map_variation
// @sym 8C4E928C fog_ctrl_slot_ptrs
// @sym 8C4E929C fog_ctrl_current
extern float ext169_depth;              // cull169.cpp : profondeur au-delà de laquelle un élément n'est pas dessiné
long ext169_in_view(float *pos, float r);
extern unsigned long ext169_culled;

#define ZONE_EP2 0x12
#define NEVER 1.0e30f
#define SLOT 57                         // entrée jamais remplie dans FOGENTRY.DAT ni FOGENTRY_A.DAT
#define NO_FOG 47                       // noire, loin 4000, sans clé : densité nulle
#define VARIANTS 28

// Couleurs des brouillards du GC (fogentry.dat, entrées 27, 27, 25, 24, 26, 28 et 73). 0 : brouillard de la zone, inchangé.
static const unsigned long ext354_colors[VARIANTS] = {
    0x5F4F4F, 0x5F4F4F, 0x2D3F30, 0x3F5F5F, 0x80FFCF, 0x00CFFF, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0x001010,
};

static unsigned long color(void) {
    unsigned long v = current_map_variation;
    return get_current_map_area() == ZONE_EP2 && v < VARIANTS ? ext354_colors[v] : 0;
}

// Une fois par image, avant tout dessin de décor. Sans brouillard à nous (arènes, intérieurs), rien n'est coupé en plus.
void ext354_begin(float view) {
    ext169_depth = color() ? view : NEVER;
}

// dist et lim sont au carré. Dans la zone 0x12 : salle trop loin si son bord le plus proche l'est.
long ext354_section_far(float dist, float lim, float radius) {
    if (ext169_depth < NEVER) {
        lim = ext169_depth + radius;
        lim *= lim;
    }
    return dist > lim;
}

// Objet compilé : il commence par le centre de sa sphère. radius 0 (cartes d'origine) : toujours dessiné.
long ext354_direct_visible(float *obj, float radius) {
    if (ext169_in_view(obj, radius))
        return 1;
    ext169_culled++;
    return 0;
}

// Loin du brouillard, comme zone152.VIEW_MAX : cartes ordinaires, Jungle Nord, Jungle Est, Côte (de jour ; de nuit, phase 342). Phase 340 : trois cartes plus
// courtes ; leurs clés gardent à peu près la profondeur de chaque densité (d'après 800 pour la Côte, 600 pour les jungles) : le brouillard ne
// change pas de près, il se ferme plus vite à la fin.
static const float ext354_far[4] = { 800.0f, 460.0f, 520.0f, 650.0f };
static const unsigned char ext354_keys[4][5] = {
    { 100, 111, 118, 123, 127 },        // 237, 400, 512, 640, 800
    { 106, 118, 123, 126, 127 },        // 175, 294, 368, 433, 460
    { 103, 115, 121, 125, 127 },        // 173, 297, 378, 462, 520
    { 105, 117, 123, 126, 127 },        // 236, 400, 520, 612, 650
};
static const float ext354_vals[5] = { 0.0f, 0.12f, 0.40f, 0.72f, 1.0f };

// Numéro de l'entrée de brouillard de la zone ; entry : celui de la table 8C31D6C0. Elle a 18 entrées : pour la zone 0x12,
// le jeu lit le pointeur qui la suit. L'entrée folle ne refaisait pas la table de densité : celle de la carte d'avant restait.
long ext354_fog_area(long entry) {
    Fog354 f;
    long i;
    if (get_current_map_area() == ZONE_EP2 && !color())
        return NO_FOG;
    if (!color())
        return entry;
    f.mode = 1;
    f.color = color();
    unsigned long v = current_map_variation, k = v == 2 ? 1 : v == 4 ? 2 : v == 5 || v == 27 ? 3 : 0;
    f.far_z = ext354_far[k];
    f.link_speed = 0.01f;
    f._10 = 0;
    f.count = 5;
    // clé j : profondeur far_z / x (en marge : pour 800), x de 1 (j = 127) à 2 (111) puis 4 (95)
    for (i = 0; i < 5; i++) {
        f.key[i] = ext354_keys[k][i];
        f.val[i] = ext354_vals[i];
    }
    for (i = 5; i < 8; i++) {
        f.val[i] = 0.0f;
        f.key[i] = 0;
    }
    fog_entry_set(SLOT, &f);
    fog_ctrl_slot_ptrs[fog_ctrl_current]->active_entry = -1;    // deux cartes de suite avec la même entrée : la recharger
    return SLOT;
}
}
