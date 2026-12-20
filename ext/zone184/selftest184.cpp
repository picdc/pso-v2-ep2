// Phase 184 : doublures des autres unités, pour tests/test_zone184.py seulement. Jamais dans une image.
// @flags -O4
extern "C" {
struct Pair184 { unsigned long load, release; };
long ext184_test_variant = 17;
long ext184_test_calls[6];                               // init et libération d'avant, objets, monstres, fiches
void *ext163_saw_model;
extern const unsigned long *const ext152_light = 0;
long ext166_variant(void) { return ext184_test_variant; }
void ext182_area_init(void) { ext184_test_calls[0]++; }
void ext182_area_release(void) { ext184_test_calls[1]++; }
void ext175_battle_params(void) { ext184_test_calls[2]++; }
static void obj_load(void) { ext184_test_calls[3]++; }
static void obj_release(void) { ext184_test_calls[4]++; }
static void ene_load(void) { ext184_test_calls[5]++; }
static void ene_release(void) { ext184_test_calls[5] += 0x100; }
extern const Pair184 ext163_object_assets[];
const Pair184 ext163_object_assets[2] = { { (unsigned long)obj_load, (unsigned long)obj_release }, { 0, 0 } };
extern const Pair184 ext184_enemy_assets[];
const Pair184 ext184_enemy_assets[2] = { { (unsigned long)ene_load, (unsigned long)ene_release }, { 0, 0 } };
// relais : un rayon fixe (le banc d'essai ne passe que des entiers), et la case 2 de la vtable
long ext184_saw_touches(void *e, float *p, float radius);
long ext184_test_touches(void *e, float *p) { return ext184_saw_touches(e, p, 8.0f); }
void ext184_test_render(void *e) { ((void (*)(void *))(*(void ***)((char *)e + 0x18))[2 + 2])(e); }
}
