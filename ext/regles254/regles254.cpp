// @flags -O4
// Phase 254 (docs/dc/374-antidote.md) : règle GC 20, antidote et antiparalysie refusés hors maladie.
//
//   GC 8010D218 item_test_usage_flags, outil 03 06 xx : Antidote (00) refusé si l'état 0 du joueur n'est pas 15
//   (poison), Antiparalysis (01) si ce n'est pas 16 (paralysie). Ver.2 8C1C93B8 : pas de cas 6, l'objet est gaspillé.
//   Ver.2 : bloc d'état 0 en +0x2C0 du joueur (type 15 poison, 16 paralysie : TObjAction_cure_poison 8C047510,
//   TObjAction_cure_paralysis 8C047558, prouvés). Le cas 6 est ajouté à la copie de la phase 179
//   (ext/items176/core.json, ext179_item_test_usage_flags).
#include "include/regles.h"

extern "C" {

long ext254_cure_refused(const char *player, long kind) {
    long state;
    if (!regle(20) || kind > 1)
        return 0;
    state = *(const long *)(player + 0x2C0);
    return state != (kind == 0 ? 15 : 16);
}

}
