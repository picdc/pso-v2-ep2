// Essai de ext/zone354 seul (tests/test_budget354.py) : ce que fournit ext/zone169/cull169.cpp dans l'image.
extern "C" {
float ext169_depth = 1.0e30f;
unsigned long ext169_culled;
long ext169_in_view(float *pos, float r) { return r <= 0.0f || pos[2] - r <= ext169_depth; }
}
