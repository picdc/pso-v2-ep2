// Phase 192 : partie résidente de l'essai du chargeur (tests/test_zone192.py). Jamais dans une image.
// @flags -O4
extern "C" {
long ext192t_counter;
long ext192t_mod_a(long x);                              // dans le module TEST192 : appelées par leurs relais
long ext192t_mod_b(void);
void *const ext192t_table[2] = { (void *)ext192t_mod_a, (void *)ext192t_mod_b };
}
