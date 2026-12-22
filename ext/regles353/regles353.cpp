// @flags -O4
// Phase 353 (docs/dc/463-gel-choc.md) : règles GC 15 (gel) et 30 (choc) reçus d'un ennemi. Hors ligne seulement.
//
// receive_attack (8C047E80) n'est ni recompilée ni détournée : seuls deux mots de son code changent, l'adresse de
// entity_rand_float lue pour le tirage du gel (8C048540) et pour celui du choc (8C048728). Le jeu compare ensuite le nombre
// rendu à sa propre chance (0 à 0,4) : on rend -1 (touché) ou 2 (raté) quand la règle décide.
//   Gel  (GC 800103C0) : monstre (0x1000 à 0x3FFF) contre joueur : 0,75 - EIC / 100. Sinon : Ver.2.
//   Choc (GC 800104D4) : attaquant à partir de 0x1000 contre joueur : 0,75 - ETH / 100. Sinon : Ver.2.
//   Choc (GC 800153F8) : tous les joueurs, pas les seuls androïdes ; 300 images au lieu de 210.
#include "include/regles.h"

extern "C" {

long is_sequence_online(void);          // 8C034CE4
float entity_rand_float(void *e);
// @sym 8C04ADF8 entity_rand_float

#define FIELD(p, t, off) (*(t *)((char *)(p) + (off)))
#define IS_PLAYER(e) (FIELD(e, unsigned short, 0x20) < 0x1000)

static long offline(unsigned char rule) { return rule && !is_sequence_online(); }

static float ext353_verdict(float r, long resist) { return r < 0.75f - (float)resist * 0.01f ? -1.0f : 2.0f; }

// Un seul tirage, comme l'original. +0x1B6 : dernier attaquant, écrit au début de receive_attack.
float ext353_freeze_roll(void *e) {
    float r = entity_rand_float(e);
    unsigned short from = FIELD(e, unsigned short, 0x1B6);
    if (!offline(regle(15)) || !IS_PLAYER(e) || from < 0x1000 || from >= 0x4000) return r;
    return ext353_verdict(r, FIELD(e, short, 0x1CE));
}

float ext353_shock_roll(void *e) {
    float r = entity_rand_float(e);
    if (!offline(regle(30)) || !IS_PLAYER(e) || FIELD(e, unsigned short, 0x1B6) < 0x1000) return r;
    return ext353_verdict(r, FIELD(e, short, 0x1CC));
}

long ext353_can_shock(void *e) {
    if (IS_PLAYER(e) && offline(regle(30))) return 1;
    return (FIELD(e, unsigned long, 0x2BC) & 4) && !(FIELD(e, unsigned long, 0x34) & 0x1000000);
}

long ext353_shock_frames(void) { return offline(regle(30)) ? 300 : 210; }

}
