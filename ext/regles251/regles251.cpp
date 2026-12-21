// @flags -O4
// Phase 251 (docs/dc/371-rares-en-quete.md) : règle GC 16, objets rares en quête hors ligne.
//
//   Ver.2 8C21A284 item_drop_rare_allowed : rare permis hors quête, hors défi, sans tricheur. Sa copie dépliée dans
//   8C21A2E8 item_drop_apply_mode_restrictions efface un rare tiré dans les mêmes cas. Les deux sont recompilées de leur
//   preuve (tests/mwshc/units/TItemDrop.cpp) avec « is_in_quest == 0 || ext251_rare_in_quest() ».
//   GC 80106344 : rare permis hors défi (1 joueur ou 4), sans tricheur ; la quête et le réseau n'y comptent pas.
//   Ici : en quête, permis seulement hors ligne (séquence 15). En ligne, l'interdit reste (butin du serveur). Défi et
//   tricheur : inchangés (interdits).
#include "include/regles.h"

extern "C" {

long is_offline_game(void);                              // 8C05BE5C : séquence courante == 15
// @sym 8C05BE5C is_offline_game

long ext251_rare_in_quest(void) {
    return regle(16) && is_offline_game();
}

}
