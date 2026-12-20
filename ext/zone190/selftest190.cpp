// Phase 190 : doublures des autres unités, pour tests/test_zone190.py seulement. Jamais dans une image.
// @flags -O4
extern "C" {
long ext190_test_variant;
long ext190_test_calls[2];                               // init et libération de la zone d'avant
long ext166_variant(void) { return ext190_test_variant; }
void ext184_area_init(void) { ext190_test_calls[0]++; }
void ext184_area_release(void) { ext190_test_calls[1]++; }
static const char *const names[10] = { "City", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A9" };
const char *ext175_area_name(long area) { return area < 10 ? names[area] : "?"; }
}
