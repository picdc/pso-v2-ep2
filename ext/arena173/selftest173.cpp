// Phase 173 : doublures des autres unités, pour tests/test_zone173.py seulement. Jamais dans une image.
// @flags -O4
#include "include/arena173.h"
extern "C" {
long ext173_test_variant = 7;
long ext173_test_calls[4];                               // boss chargé, boss libéré, autre carte chargée, autre carte libérée
extern const unsigned long *const ext152_light = 0;
static const BmlDesc173 other = { "autre.bml", 0, 0, 0, 1 };
extern const DemoEntry173 ext168_demo_entries[3] = { { &other, 0x0C }, { &other, 0x0C }, { &other, 0x48 } };
long ext166_variant(void) { return ext173_test_variant; }
long ext169_in_view(Vec3f *pos, float r) { return 1; }
void ext173_barba_load_assets(void) { ext173_test_calls[0]++; }
void ext173_barba_release_assets(void) { ext173_test_calls[1]++; }
void ext172_area_init(void) { ext173_test_calls[2]++; }
void ext172_area_release(void) { ext173_test_calls[3]++; }
void ext173_tunnel_setup(Tunnel173 *t, long cleared);
void ext173_tunnel_run_task(Tunnel173 *t);
void ext173_test_run(Tunnel173 *t, long n) {
    while (n-- > 0)
        ext173_tunnel_run_task(t);
}
}
