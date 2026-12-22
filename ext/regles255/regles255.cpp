// @flags -O4
// Phase 255 (docs/dc/375-scape-doll.md) : règle GC 21, Scape Doll : PV et PT pleins.
//
//   GC 801B19C8 : la poupée rend PV et PT pleins (801AFA6C, sans condition). Ver.2 8C02AD64 player_use_scape_doll
//   appelle 8C02C998 player_revive_restore_hp : 1 PV en Ultimate hors quête, sur le terrain, hors bataille. Ici :
//   8C02AD64 recompilée de sa preuve ; avec la règle, PV et PT pleins. Les autres réanimations : inchangées.
//
// Phase 293 : après la poupée, la phase 18 envoie 6x31, traité aussi en local par 8C027910 Player_revive, qui remettait
//   1 PV. GC : 801B19C8 pose le drapeau 4 en +0x858, et 801CA1F8 envoie alors 6x31 (toujours plein), au lieu de 6xA1.
//   Ici : la poupée note son joueur, et la réanimation qui suit rend tout, une seule fois.
#include "include/regles.h"

extern "C" {

long ext255_full_restore(void) {
    return regle(21);
}

static void *ext293_doll;                                 // joueur ranimé par la poupée, 0 sinon

void ext293_doll_used(void *p) {
    ext293_doll = p;
}

long ext293_doll_take(void *p) {
    if (!p || ext293_doll != p) return 0;
    ext293_doll = 0;
    return regle(21);
}

}
