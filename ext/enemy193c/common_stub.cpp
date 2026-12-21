// Phase 193, lot 193c (docs/dc/313c-olga-demos.md) : doublure des aides communes (ext/enemy193/olga_common.cpp) et des
// aides qui manquent à olga193.h (demo193c.h), pour lier le lot seul. Pas dans core.json : l'intégration prend les vraies.
// @flags -O4
#include "include/olga193.h"
#include "include/demo193c.h"

extern "C" {

long ext193_state(void) { return -1; }
BinModel *ext193_bml(void) { return 0; }
long ext193_player_here(void *player) { return 0; }
long ext193_player_targetable(void *player) { return 0; }
void ext193_darken(float a) {}
void ext193_darken_off(void) {}
void ext193_uv_build(UvScroll193 *s, const UvDesc193 *d, long n) { s->count = 0; s->tables = 0; }
void ext193_uv_scroll(UvScroll193 *s, long du, long dv) {}
void ext193_uv_free(UvScroll193 *s) {}
void ext193_mag_reequip(void) {}
void *ext193_zanzo_create(void *parent, long points, long length) { return 0; }
void ext193_zanzo_set(void *z, const Vec3f *pts, const unsigned long *colors) {}

}
