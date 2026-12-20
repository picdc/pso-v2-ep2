// Phase 182 : doublures des autres unités, pour tests/test_zone182.py seulement (avec celles de la phase 175). Jamais dans une image.
// @flags -O4
extern "C" {
struct SeWord175 { unsigned long at, old, now; };
extern const SeWord175 ext182_se_words[];
// deux littéraux de son du jeu (loup, Dubchic), et un mot dont l'ancienne valeur est fausse
const SeWord175 ext182_se_words[4] = { { 0x8C061D98, 0x30020, 0x3004A }, { 0x8C0CED70, 0x30005, 0x30055 },
                                       { 0x8C061DA4, 0x3FFFF, 0x30099 }, { 0, 0, 0 } };
}
