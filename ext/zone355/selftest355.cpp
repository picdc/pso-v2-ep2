// Essai de ext/zone355 seul (tests/test_rais355.py) : variante de carte et liste de cartes factices.
extern "C" {
long ext355_test_variant = 2;
unsigned long ext355_maps = 1 << 2 | 1 << 4;
long ext166_variant(void) { return ext355_test_variant; }
}
