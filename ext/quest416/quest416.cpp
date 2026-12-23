// @flags -O4
// Phase 416 (docs/dc/516-compteurs-east-tower.md) : les 16 compteurs de quête du personnage (GC F925 read_counter, F926
// write_counter). Au GC ils sont dans la sauvegarde ; ici dans le bloc d'extension de PSO_V25__SYS (Ext296.compteurs).
//   F8E1 counter_get i o : R[o] = compteur R[i] ;  F8E2 counter_set i v : compteur R[i] = R[v].
// Numéro hors de 0..15 : lecture 0, écriture ignorée.
#include "include/sauve296.h"

extern "C" {

extern unsigned long *quest_registers;                   // 8C4EBF08
// @sym 8C4EBF08 quest_registers

void ext416_op_get(unsigned char i, unsigned char o) {
    unsigned long n = quest_registers[i];
    quest_registers[o] = n < EXT296_COMPTEURS ? ext296_ext()->compteurs[n] : 0;
}

void ext416_op_set(unsigned char i, unsigned char v) {
    unsigned long n = quest_registers[i];
    if (n < EXT296_COMPTEURS)
        ext296_ext()->compteurs[n] = quest_registers[v];
}

}
