// Phase 167 : doublures des autres unités, pour tests/test_zone167.py seulement. Jamais dans une image.
// @flags -O4
extern "C" {
long ext167_test_variant = 99;
long ext167_test_calls[6] = { -1, -1, -1, -1, -1, -1 };   // gibbles, gi gue, mericarol : chargements puis libérations
long ext166_variant(void) { return ext167_test_variant; }
void ext154a_gibbles_load_assets(void) { ext167_test_calls[0]++; }
void ext167a_gigue_load_assets(void) { ext167_test_calls[1]++; }
void ext167b_mericarol_load_assets(void) { ext167_test_calls[2]++; }
void ext154a_gibbles_release_assets(void) { ext167_test_calls[3]++; }
void ext167a_gigue_release_assets(void) { ext167_test_calls[4]++; }
void ext167b_mericarol_release_assets(void) { ext167_test_calls[5]++; }
}
