// Textes d'essai (tests/test_carte299.py) : mêmes symboles que carte299_gc.cpp, sans rien du disque.
// Titre de la zone z en langue l : « T<l><z en hexa> » ; aide : « H<l><ligne> ».
// @flags -O4
extern "C" {
extern const char ext299_text[] = "T100\000T11a\000T11b\000T10e\000T112\000T41a\000H10\000H11\000H12\000H13\000T01a\000";
extern const unsigned short ext299_title_at[5][36] = {
    { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 50, 0, 0, 0, 0, 0, 0, 0, 0, 0 },
    { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 0, 0, 15, 0, 0, 0, 20, 0, 0, 0, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0, 0, 0, 0, 0 },
    { 0 }, { 0 },
    { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 25, 0, 0, 0, 0, 0, 0, 0, 0, 0 },
};
extern const unsigned short ext299_help_at[5][4] = { { 30, 34, 38, 42 }, { 30, 34, 38, 42 }, { 30, 34, 38, 42 },
                                                     { 30, 34, 38, 42 }, { 30, 34, 38, 42 } };
extern const unsigned char ext299_variant_zone[2] = { 0x1A, 0x1A };
extern const long ext299_variants = 2;
extern const char ext299_black_object[0x34] = { 0x17 };
void *ext421_test_ptr = 0;             // tests/test_cadre421.py : état de fenêtre rendu par une fausse vtable
void *ext421_test_state(void) { return ext421_test_ptr; }
long ext299_selftest(void) { return 299; }
}
