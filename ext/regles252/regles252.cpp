// @flags -O4
// Phase 252 (docs/dc/372-mesetas-mort.md) : règle GC 17, mesetas perdus à la mort en bataille seulement.
//
//   GC 801B8B08 : le tas de mesetas ne tombe qu'en mode bataille (dc_is_battle_mode). Ver.2 8C023950
//   player_drop_items_on_death : il tombe toujours. Ici : 8C023950 recompilée de sa preuve
//   (tests/mwshc/units/TObjPlayer_8C01E5C0.cpp), le tas seulement si ext252_drop_meseta(). Les armes : inchangées.
//
// Phase 293 : 8C1EF6B8 player_mark_dead mettait en plus le compte de mésètes à 0, sans condition (au Ver.2, le tas les
//   rendait). GC 801CA8A0 n'y touche pas. Ici : à 0 seulement quand le tas tombe.
#include "include/regles.h"

extern "C" {

long is_battle_mode(void);                              // 8C02B2A4
// @sym 8C02B2A4 is_battle_mode

long ext252_drop_meseta(void) {
    return !regle(17) || is_battle_mode();
}

}
