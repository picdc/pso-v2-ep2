// @flags -O4
// Phase 303 (docs/dc/423-invincibilite-coup.md) : règle GC 6, invincibilité après un coup léger.
//
// Compteur +0x5C8 du joueur, posé à l'entrée de la phase 0xD (8C1EEA7C ; GC 801CB580, +0x644). En pas du jeu.
// Ver.2 : 30 en bataille ou en Ultimate, sinon 60. GC hors ligne (801D9048) : 60 partout ; PNJ alliés 120, 150, 180, 210.
// Écart au GC, voulu : en ligne et en bataille, la durée du Ver.2 est gardée.
#include "include/regles.h"

extern "C" {

long is_battle_mode(void);        // 8C02B2A4
long is_sequence_online(void);    // 8C034CE4
extern long difficulty;           // 8C480EC0

static const short ext303_npc[4] = { 120, 150, 180, 210 };   // GC 804490C4

long ext303_invincible(void *p, long dc) {
    if (!regle(6) || is_battle_mode() || is_sequence_online()) return dc;
    if (*(short *)((char *)p + 0x308) == 3) return ext303_npc[difficulty & 3];
    return 60;
}

}
