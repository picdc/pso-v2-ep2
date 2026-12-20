// Phase 174 : doublures des autres unités, pour tests/test_zone174.py seulement. Jamais dans une image.
// @flags -O4
#include "include/arena174.h"
extern "C" {
long ext174_test_variant = 8;
long ext174_test_intro;
long ext174_test_calls[5];                               // boss chargé, boss libéré, autre carte chargée, autre libérée, coups
Vec3f ext174_test_at[64];                                // points frappés
extern const unsigned long *const ext152_light = 0;
static const BmlDesc174 other = { "autre.bml", 0, 0, 0, 1 };
extern DemoEntry174 ext173_demo_entries[3];
DemoEntry174 ext173_demo_entries[3] = { { &other, 0x0C }, { &other, 0x0C }, { &other, 0x0D } };
long ext166_variant(void) { return ext174_test_variant; }
void ext174_dragon_load_assets(void) { ext174_test_calls[0]++; }
void ext174_dragon_release_assets(void) { ext174_test_calls[1]++; }
void ext173_area_init(void) { ext174_test_calls[2]++; }
void ext173_area_release(void) { ext174_test_calls[3]++; }
long ext174_dragon_intro_over(void) { return ext174_test_intro; }
void ext174_dragon_pillar_strike(void *enemy, Vec3f *pos, float radius) {
    ext174_test_at[ext174_test_calls[4]++ & 63] = *pos;
}
}
