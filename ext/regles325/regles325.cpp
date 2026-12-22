// @flags -O4
// Phase 325 (docs/dc/444-reanimation.md) : règle GC 29, réanimation hors quête à la moitié des PV.
//
//   GC 801B4768 : hors quête, sur le terrain, hors bataille, sauf PNJ : PV = max / 2, PT inchangés, 4 difficultés.
//   Ver.2 8C02C998 : mêmes conditions, 1 PV en Ultimate ; tout ailleurs. Même code pour les appelants : seule la
//   difficulté et la valeur changent. Le rechargement (8C029A04) rend tout sur GC (801B3558) : même chose ici.
#include "include/regles.h"

extern "C" {

long ext325_half(void) {
    return regle(29);
}

}
