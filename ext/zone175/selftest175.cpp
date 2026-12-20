// Phase 175 : doublures des autres unités, pour tests/test_zone175.py seulement. Jamais dans une image.
// @flags -O4
extern "C" {
struct SeWord175 { unsigned long at, old, now; };
extern const SeWord175 ext175_se_words[];
// trois littéraux de son du jeu (Rappy, Dimenian), et un mot dont l'ancienne valeur est fausse
const SeWord175 ext175_se_words[5] = { { 0x8C0506DC, 0x30033, 0x3004C }, { 0x8C050C04, 0x3000B, 0x30044 },
                                       { 0x8C0E6E38, 0x30037, 0x30055 }, { 0x8C050FF0, 0x3FFFF, 0x30099 }, { 0, 0, 0 } };
long ext175_test_variant = 9;
long ext175_test_calls[2];                               // autre carte chargée, autre carte libérée
extern const unsigned long *const ext152_light = 0;
long ext166_variant(void) { return ext175_test_variant; }
void ext174_area_init(void) { ext175_test_calls[0]++; }
void ext174_area_release(void) { ext175_test_calls[1]++; }
}
