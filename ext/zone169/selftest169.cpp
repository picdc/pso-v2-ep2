// Phase 169 : doublures de zone152.cpp et zone161.cpp, pour tests/test_zone169.py seulement. Jamais dans une image.
// @flags -O4
extern "C" {
long ext169_test_variant = 3;
long ext166_variant(void) { return ext169_test_variant; }
void njCnkEasyDrawMotion(void *object, void *motion, float frame);   // 8C3B947A
// @sym 8C3B947A njCnkEasyDrawMotion
long ext309_fits(void *) { return 1; }                   // phase 309 : tout tient
void ext161_draw_motion(void *object, void *motion, float frame) { njCnkEasyDrawMotion(object, motion, frame); }
long ext169_in_view(float *pos, float r);
long ext169_test_in_view(float *pos, float *r) { return ext169_in_view(pos, *r); }
}
