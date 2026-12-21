// Phase 193 : doublure de la traîne TBoss6Zanzo (aucune traîne), tant que les lots des formes ne la fournissent pas.
// @flags -O4
#include "include/olga193.h"

extern "C" {
void *ext193_zanzo_create(void *parent, long points, long length) { return 0; }
void ext193_zanzo_set(void *z, const Vec3f *pts, const unsigned long *colors) {}
}
