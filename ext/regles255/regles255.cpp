// @flags -O4
// Phase 255 (docs/dc/375-scape-doll.md) : règle GC 21, Scape Doll : PV et PT pleins.
//
//   GC 801B19C8 : la poupée rend PV et PT pleins (801AFA6C, sans condition). Ver.2 8C02AD64 player_use_scape_doll
//   appelle 8C02C998 player_revive_restore_hp : 1 PV en Ultimate hors quête, sur le terrain, hors bataille. Ici :
//   8C02AD64 recompilée de sa preuve ; avec la règle, PV et PT pleins. Les autres réanimations : inchangées.
#include "include/regles.h"

extern "C" {

long ext255_full_restore(void) {
    return regle(21);
}

}
