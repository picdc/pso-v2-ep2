// Phase 447 : doublures des autres unités, pour tests/test_zone231.py seulement. Jamais dans une image.
// @flags -O4
extern "C" {
long ext231_test_calls[4] = { -1, -1, -1, -1 };           // Morfos chargé, libéré ; init, libération de la 215
void ext231_morfos_load_assets(void) { ext231_test_calls[0]++; }
void ext231_morfos_release_assets(void) { ext231_test_calls[1]++; }
void ext215_area_init(void) { ext231_test_calls[2]++; }
void ext215_area_release(void) { ext231_test_calls[3]++; }
}
