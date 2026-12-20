// @flags -O4
// Phase 192 (docs/dc/312-modules.md) : le code des trois boss de l'épisode II est chargé à l'entrée de son arène
// (variantes 6, 7, 8 de la zone 0x12) et libéré à la sortie, après la destruction des objets et la libération des modèles.
extern "C" {
long ext166_variant(void);
long ext192_load(const char *name);
void ext192_unload(void);
void ext190_area_init(void);
void ext190_area_release(void);

static const char *const names[3] = { "ZONE168_CODE.BIN", "ZONE173_CODE.BIN", "ZONE174_CODE.BIN" };
#define FIRST 6                                          // Gal Gryphon, Barba Ray, Gol Dragon

void ext192_area_init(void) {
    unsigned long v = ext166_variant() - FIRST;
    if (v < 3)
        ext192_load(names[v]);
    ext190_area_init();
}

void ext192_area_release(void) {
    ext190_area_release();
    ext192_unload();
}
}
