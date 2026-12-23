// @flags -O4
// Phase 403 (docs/dc/503-monuments.md) : règle GC 31, monuments de la Forêt 2, des Grottes 2 et des Mines 2 actifs d'emblée.
//
//   GC 80172EF8 : l'état 0 passe à 1 sans condition. Ver.2 8C0F213C TOMonumentAncient02_run_task : seulement si le drapeau
//   42 (Vol Opt vaincu) est posé. Ici : le mot 8C0F21B0, adresse de quest_flag_get dans cette fonction (un seul appel),
//   mène à ext403_monument_ready. Hors ligne seulement. Ce que le monument pose (44 à 47) ne change pas.
#include "include/regles.h"

extern "C" {

long quest_flag_get(long flag);                         // 8C177D48
// @sym 8C177D48 quest_flag_get
long is_sequence_online(void);                          // 8C034CE4
// @sym 8C034CE4 is_sequence_online

long ext403_monument_ready(long flag) {
    if (regle(31) && !is_sequence_online())
        return 1;
    return quest_flag_get(flag);
}

}
