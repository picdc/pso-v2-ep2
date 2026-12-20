// Phase 172 : doublures des autres unités, pour tests/test_arena172.py seulement. Jamais dans une image.
// @flags -O4
#include "include/arena172.h"
extern "C" {
long ext172_test_variant = 6;
long ext172_test_view = 1;
Arena168 ext168_arena;
static unsigned long entries[38 * 38];
extern const unsigned long *const ext168_ptcl_table = entries;
const unsigned long *ext168_ptcl(void) { return ext168_ptcl_table; }
long ext166_variant(void) { return ext172_test_variant; }
long ext169_in_view(Vec3f *pos, float r) { return ext172_test_view; }
void ext168_area_init(void) {}
void ext168_area_release(void) {}
}
