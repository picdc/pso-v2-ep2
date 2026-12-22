// @flags -O4
// Phase 298 (docs/dc/413-limite-materiaux.md) : règle GC 28, limite des matériaux ; entrée lue par la copie de
// item_test_usage_flags (ext/items176/core.json, comme la règle 20).
//
//   Les compteurs sont dans le bloc d'extension de la sauvegarde (phase 296). Avec --sauvegarde v2, ce bloc n'existe pas :
//   compte298.cpp n'est pas lié, et le mot EXT298_PORTE reste nul (zone libre 8C2B7D34..8C2B7E74, après le bloc des
//   règles). Aucun matériau n'est alors refusé, comme au Ver.2. Avec v25, ext/regles298/compte.json y met ext298_plein.
#define EXT298_PORTE 0x8C2B7D60

extern "C" {

typedef long (*Plein298)(const void *player, long kind);

long ext298_refus(const void *player, long kind) {
    Plein298 f = *(Plein298 volatile *)EXT298_PORTE;
    return f ? f(player, kind) : 0;
}

}
