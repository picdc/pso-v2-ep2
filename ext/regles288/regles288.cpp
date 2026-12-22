// @flags -O4
// Phase 288 (docs/dc/400-soins-difficulte.md) : règle GC 22, soins des Monomate à Difluid selon la difficulté.
//
//   GC 8011680C (mates) : Trimate (sous-type 2) rend tous les PV ; sinon a + d * (a >> 1), a = quantité de la fiche
//   (octet), d = difficulté (805D1790, 0 à 3). GC 801174B0 (fluids) : Trifluid, tous les PT ; Monofluid a + 25 d
//   (8011747C) ; Difluid a + 50 d (80117448).
//   Ver.2 8C2584D8 et 8C258958 (v42 de TItemObjHpRecover et TItemObjTpRecover) : a, sauf en Ultimate (200 / 400 PV,
//   150 / 350 PT). Ici : les deux recompilées de leur preuve ; avec la règle, la formule du GC dans les 4 difficultés.
#include "include/regles.h"

extern "C" {

extern unsigned long difficulty;                         // 8C480EC0

// Soin des Monomate (k = 0) et Dimate (k = 1) ; -1 sans la règle (soin du Ver.2).
long ext288_hp(long k, long a) {
    if (!regle(22))
        return -1;
    return (short)(a + (short)difficulty * (short)(a >> 1));
}

// Soin des Monofluid (k = 0) et Difluid (k = 1) ; -1 sans la règle.
long ext288_tp(long k, long a) {
    if (!regle(22))
        return -1;
    return (short)(a + (short)difficulty * (k == 0 ? 25 : 50));
}

}
