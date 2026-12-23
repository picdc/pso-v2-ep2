// Phase 336 : doublures de zone152.cpp et zone175.cpp, pour tests/test_doors336.py seulement. Jamais dans une image.
// @flags -O4
extern "C" {
long ext166_variant(void) { return 19; }
void *(*ext175_door_create_other)(void *rec) = 0;
long ext336_is_thin(float dx, float dz);
long ext336_test_thin(const float *d) { return ext336_is_thin(d[0], d[1]); }
}
