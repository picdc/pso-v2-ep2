// @flags -O4
// Phase 253 (docs/dc/373-tekker.md) : règles GC 18 et 19, le tekker (jugement d'une arme non identifiée).
//
//   18 : plafond des trois % à 100 au lieu de 60. GC 802150E8 : « > 100 → 100 » ; Ver.2 8C19D2DC : « > 60 → 60 ».
//   19 : grind d'une arme rare gardé. GC 80215244 : si l'arme est rare (8010E14C, étoiles >= 9), rien : ni tirage, ni
//        grind, ni écart de jugement. Ver.2 8C19D198 : tirage pour toutes. Ici : même test, 8C1C8564 item_is_rare
//        (étoiles >= 9, prouvé).
//   Les deux fonctions sont recompilées de leur preuve (tests/mwshc/units/str_TJudgeItem.cpp) ; appelées par
//   8C19CFE4 tekker_judge_weapon seulement.
#include "include/regles.h"

extern "C" {

struct ItemData;
long item_is_rare(ItemData *d);                         // 8C1C8564
// @sym 8C1C8564 item_is_rare

long ext253_bonus_max(void) {
    return regle(18) ? 100 : 60;
}

long ext253_keep_grind(ItemData *item) {
    return regle(19) && item_is_rare(item);
}

}
