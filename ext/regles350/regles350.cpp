// @flags -O4
// Phase 350 (docs/dc/460-regles-monstres-pieges.md) : règles GC 7 à 9, monstres et pièges. Hors ligne seulement.
//
// 7 : Megid de Falz (3e forme) lancé à distance dans toutes les difficultés (GC 800588C0 ; Ver.2 : en Ultimate seulement).
// 8 : monstres rares à 1 sur 500 (GC 0,002 en 800ACABC, 800C1CC8, 800C411C, 800EB1A8 ; Ver.2 : 0,001).
// 9 : pièges de carte et plafonds des Cavernes x 1, 2, 3, 6 (GC 8017903C et 80168694).
// En ligne, le Ver.2 est gardé : chaque console refait les tirages, tous les joueurs doivent avoir la même règle.
#include "include/regles.h"

extern "C" {

long is_sequence_online(void);    // 8C034CE4
extern long difficulty;           // 8C480EC0

static const float ext350_factor[4] = { 1.0f, 2.0f, 3.0f, 6.0f };   // GC 80442B28, 80441644

long ext350_megid_far(void) {
    if (regle(7) && !is_sequence_online()) return 1;
    return difficulty == 3;
}

float ext350_rare(void) {
    if (regle(8) && !is_sequence_online()) return 0.002f;
    return 0.001f;
}

float ext350_damage(float base, float dc) {      // base : dégâts avant difficulté ; dc : résultat du Ver.2
    if (regle(9) && !is_sequence_online()) return base * ext350_factor[difficulty & 3];
    return dc;
}

}
