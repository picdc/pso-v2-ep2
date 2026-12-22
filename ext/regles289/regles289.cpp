// @flags -O4
// Phase 289 (docs/dc/401-armes-rares-trouvees.md) : règles GC 23 et 24, arme rare trouvée.
//
//   23 : pas de grind. GC 80107650 (create_rare_item) : pour une arme, tirage des % (801067E8(10, 7), 801071B8) puis
//        non identifiée (801070C0) ; ni tirage ni appel de grind. Ver.2 8C219200 : grind tiré au sort d'abord
//        (item_drop_rand_int(5, 7), 8C21943C). Ici : sans la règle seulement, comme le Ver.2.
//   24 : toujours non identifiée. GC 801070C0 : une arme rare prend le bit 0x80 de data1[4] sans condition (hors défi).
//        Ver.2 8C219594 : seulement si le groupe dépasse 12 (data1[1] > 12). Ici : groupe > 12 ou la règle.
//   Les deux recompilées de leur preuve (tests/mwshc/units/TItemDrop.cpp). Les copies de l'extension (8C219B04,
//   8C21979C) les appellent par leur adresse : elles passent par les détours.
#include "include/regles.h"

extern "C" {

long ext289_rare_grind(void) {
    return !regle(23);
}

long ext289_rare_unidentified(void) {
    return regle(24);
}

}
