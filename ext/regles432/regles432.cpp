// @flags -O4
// Phase 432 (docs/dc/552-soins-gc.md) : règles GC 38 et 40, soins. Hors ligne seulement : en ligne, chaque console refait le calcul.
//
// 38 : Resta soigne puissance + MST / 2 du lanceur (GC 80013194, cas 6 ; Ver.2 8C047E80 : puissance + MST).
// 40 : Anti ne soigne que les états permis par son niveau (GC 8001065C ; Ver.2 8C0470C8 : tous).
#include "include/regles.h"

extern "C" {

long is_sequence_online(void);                           // 8C034CE4
void TTecResta_on_hit_target(void *t, void *p);          // 8C0B965C
void TTecAnti_on_hit_target(void *t, void *p);           // 8C0ACA28

#define FIELD(p, t, off) (*(t *)((char *)(p) + (off)))

// La MST du lanceur (+0x20 de la technique, stats en +0x184) est mise à moitié le temps du soin.
void ext432_resta_hit(void *t, void *p) {
    short *mst, v;
    if (!regle(38) || is_sequence_online()) {
        TTecResta_on_hit_target(t, p);
        return;
    }
    mst = &FIELD(FIELD(FIELD(t, void *, 0x20), void *, 0x184), short, 2);
    v = *mst;
    if (v > 0) *mst = v >> 1;
    TTecResta_on_hit_target(t, p);
    *mst = v;
}

// Quatre états d'un joueur, +0x2C0 : poison ou paralysie ; gel, choc, confusion, lenteur ; Jellen ; Zalure.
struct Etat { long type; float k; long frames; };

// Niveau d'Anti (à partir de 0) qu'il faut pour chaque type d'état.
static const unsigned char ext432_need[19] = { 0, 0, 6, 1, 0, 0, 0, 0, 0, 0, 0, 5, 5, 0, 0, 0, 2, 4, 3 };

// Le soin du jeu ne regarde que les types : un état caché (type 0) reste intact, sauf les deux premiers, qu'il remet à zéro et
// dont il efface les drapeaux (+0x34 : bits 0 et 1, bits 2 à 5). On les rend après. +0x34C : copie des drapeaux déjà envoyée.
void ext432_anti_hit(void *t, void *p) {
    Etat *e = &FIELD(p, Etat, 0x2C0), old[2];
    long keep[4], n, back = 0, lv = FIELD(t, unsigned short, 0xBE);
    unsigned long f = FIELD(p, unsigned long, 0x34);
    if (!regle(40) || is_sequence_online()) {
        TTecAnti_on_hit_target(t, p);
        return;
    }
    old[0] = e[0];
    old[1] = e[1];
    for (n = 0; n < 4; n++) {
        keep[n] = 0;
        if ((unsigned long)e[n].type < 19 && ext432_need[e[n].type] > lv) {
            keep[n] = e[n].type;
            e[n].type = 0;
        }
    }
    TTecAnti_on_hit_target(t, p);
    if (keep[0]) { e[0] = old[0]; back = f & 3; }
    if (keep[1]) { e[1] = old[1]; back |= f & 0x3C; }
    if (keep[2]) e[2].type = keep[2];
    if (keep[3]) e[3].type = keep[3];
    if (back) {
        FIELD(p, unsigned long, 0x34) |= back;
        FIELD(p, unsigned long, 0x34C) |= back;
    }
}

}
