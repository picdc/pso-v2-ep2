// Phase 237 (docs/dc/356-regles-lieux.md) : repos du Newman et de l'androïde, comme sur GC.
//
// GC (801D09D4, appelé à chaque image de l'état « debout » du joueur ; période 801AF7AC) : hors salon, un compteur par joueur
// avance ; à la période, le Newman gagne 1 PT, l'androïde 1 PV, et le compteur repart de 0. Période (niveau borné à 99) :
// Newman 90 - 0,8 × niveau (90 à 11 images) ; androïde 60 - 0,55 × niveau (60 à 6 images). Le DC n'a rien de tel.
// Ici : player_phase_stand_update (8C1E99FC) est recompilée depuis sa preuve avec un appel à ext237_repos (ext.json).
// @flags -O4
#include "include/regles.h"

extern "C" {


long is_current_area_lobby(void);                        // 8C02C194
// @sym 8C02C194 is_current_area_lobby
long entity_add_hp(void *e, long n);                     // 8C04AAFC
// @sym 8C04AAFC entity_add_hp
long entity_add_tp(void *e, long n);                     // 8C04AC08
// @sym 8C04AC08 entity_add_tp

#define RACE 0x378                                       // TObjPlayer : 0 humain, 1 Newman, 2 androïde
#define STATS 0x184                                      // ActStats * ; niveau (base 0) en +0x18
#define ENTITY_ID 0x20

long ext237_count[4];                                    // un compteur par joueur (GC : TObjPlayer +0x370)

long ext237_period(long race, long level) {
    if (level > 99)
        level = 99;
    return race == 1 ? 90 - (long)((float)level * 0.8f) : 60 - (long)((float)level * 0.55f);
}

void ext237_repos(char *p) {
    if (!regle(1) || is_current_area_lobby())
        return;
    long race = *(long *)(p + RACE);
    if (race != 1 && race != 2)
        return;
    char *st = *(char **)(p + STATS);
    if (st == 0)
        return;
    long *c = &ext237_count[*(unsigned short *)(p + ENTITY_ID) & 3];
    long n = *c + 1;
    if (n >= ext237_period(race, *(long *)(st + 0x18))) {
        n = 0;
        if (race == 1)
            entity_add_tp(p, 1);
        else
            entity_add_hp(p, 1);
    }
    *c = n;
}

}
