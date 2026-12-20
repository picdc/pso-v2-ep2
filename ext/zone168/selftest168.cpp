// Phase 168 : doublures des autres unités, pour tests/test_zone168.py seulement. Jamais dans une image.
// @flags -O4
extern "C" {
long ext168_test_variant = 99;
long ext168_test_calls[3] = { -1, -1, -1 };               // zone 0x12 ordinaire, boss chargé, boss libéré
long ext166_variant(void) { return ext168_test_variant; }
void ext152_area_init(void) { ext168_test_calls[0]++; }
void ext168_gryphon_load_assets(void) { ext168_test_calls[1]++; }
void ext168_gryphon_release_assets(void) { ext168_test_calls[2]++; }
extern const unsigned long *const ext152_light = 0;
}
