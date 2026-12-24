// Phase 338 (docs/dc/498-olga-restes.md) : quatre images de particules du GC, absentes de la liste « effect_nt » du DC.
//
//   Une particule cherche son image par identifiant (effect_nt_find_index, 8C0A0630) ; un identifiant absent rend le rang 0, une
//   icône de clavier : les carrés blancs du combat. Dans l'arène, quatre places de la liste sont prêtées aux images du GC, puis
//   rendues à la sortie : l'effet de chargement de quête, deux icônes de clavier logiciel et l'étincelle du feu d'artifice.
// @flags -O4
extern "C" {

struct TexName338 { void *filename; unsigned long attr, texaddr; };
struct TexList338 { TexName338 *textures; unsigned long count; };
extern TexList338 effect_texlist;                        // 8C30DEF4
// @sym 8C30DEF4 effect_texlist
extern unsigned long effect_nt_ids[];                    // 8C47F8A4
// @sym 8C47F8A4 effect_nt_ids
// Un genre de sprite par place. Seule la demi-taille se prête : la file de dessin de la place est créée au démarrage pour son
// nombre de vignettes (frames : 16 pour une planche, sinon 1) et sa sorte (turns : 3 droit, 4 tournant). Une planche dans une
// place d'une vignette écrit hors des tableaux et bloque le jeu : chaque image va donc dans une place pareille.
struct Sprite338 { TexList338 *list; long number, frames; void *uv; float w, h; unsigned long color; long f_1C, turns, f_24; };   // 0x28
extern Sprite338 sprite_kinds[];                         // 8C2FB91C
// @sym 8C2FB91C sprite_kinds
TexList338 *LoadPvmFileTls(const char *name);            // 8C1188F0
void njReleaseTexture(void *texlist);                    // 8C38A474
void syFree_wrap(void *p);                               // 8C011EC0
// @sym 8C1188F0 LoadPvmFileTls
// @sym 8C38A474 njReleaseTexture
// @sym 8C011EC0 syFree_wrap

#define LIST 55
#define N 4
// Identifiants DC prêtés : f256_questload (planche ; particules 0x8 et 0xF), icônes du clavier logiciel (0x66, aussi l'eau de De Rol
// Le, et 0x9A) et feu d'artifice (0x86, tournant).
extern const unsigned long ext338_lent[N] = { 752401, 752703, 752704, 799704 };
// Dans l'ordre du fichier : éclairs (granz, planche), brume, halo, megido.
extern const struct Look338 { long frames, turns; float half; } ext338_look[N] = {
    { 16, 3, 16.0f }, { 1, 3, 16.0f }, { 1, 3, 32.0f }, { 1, 4, 32.0f }
};
static float kept_half[N];
static TexList338 *images;
static short place[N];                                   // rang prêté, -1 : aucun
static TexName338 kept[N];

void ext338_effects_release(void) {
    for (long k = 0; k < N; k++) {
        if (images && place[k] >= 0) {
            effect_texlist.textures[place[k]] = kept[k];
            effect_nt_ids[place[k]] = ext338_lent[k];
            sprite_kinds[place[k]].w = sprite_kinds[place[k]].h = kept_half[k];
        }
        place[k] = -1;
    }
    if (images) {
        njReleaseTexture(images);
        syFree_wrap(images);
    }
    images = 0;
}

void ext338_effects_load(void) {
    long k, i;
    for (k = 0; k < N; k++)
        place[k] = -1;
    images = LoadPvmFileTls("zone338_fx.pvm");
    if (images == 0)
        return;
    for (k = 0; k < N && k < (long)images->count; k++) {
        if (images->textures[k].texaddr == 0)
            continue;
        for (i = 0; i < LIST; i++)
            if (effect_nt_ids[i] == ext338_lent[k]) {
                Sprite338 *q = &sprite_kinds[i];
                if (q->frames != ext338_look[k].frames || q->turns != ext338_look[k].turns)
                    break;
                place[k] = (short)i;
                kept[k] = effect_texlist.textures[i];
                effect_texlist.textures[i].attr = images->textures[k].attr;
                effect_texlist.textures[i].texaddr = images->textures[k].texaddr;
                effect_nt_ids[i] = *(unsigned long *)images->textures[k].texaddr;     // identifiant de l'image, comme effect_nt_load
                kept_half[k] = q->w;
                q->w = q->h = ext338_look[k].half;
                break;
            }
    }
}

}
