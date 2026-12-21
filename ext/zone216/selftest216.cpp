// Phase 216 : doublures pour les essais de zone216.cpp (tests/test_zone216.py). Jamais dans une image.
// @flags -O4
extern "C" {
const char *ext216t_name = "AREA";
const char *ext175_area_name(long area) { return area == 1 ? ext216t_name : 0; }
}
