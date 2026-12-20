// Phase 184, lot A (docs/dc/298-tour.md) : paramètres de combat du Delbiter.
// Avec la table générée par tools/dc/enemy184a.py (gc_data184a.cpp, hors dépôt) : entrée GC de
// BattleParamEntry_lab.dat, difficulté courante. Sans elle (gc_none.cpp) : entrée DC de même indice.
// @flags -O4
#include "include/enemy184a.h"

extern "C" {

extern unsigned long difficulty;                          // 8C480EC0
void *battle_param_get_stats(long k);                     // 8C179860
void *battle_param_get_attack_data(long k);               // 8C179874
void *battle_param_get_resist_data(long k);               // 8C179888
void *battle_param_get_movement_data(long k);             // 8C17989C
// @sym 8C480EC0 difficulty
// @sym 8C179860 battle_param_get_stats
// @sym 8C179874 battle_param_get_attack_data
// @sym 8C179888 battle_param_get_resist_data
// @sym 8C17989C battle_param_get_movement_data

// indice GC (80305C30 : le même pour les quatre parties) ; ligne lue par tools/dc/enemy184a.py
// @bp184a 0D
#define BP_INDEX 0x0D
#define BP_WORDS (9 + 12 + 8 + 12)

void ext184a_bp_get(Bp184a *out) {
    if (ext184a_bp_table) {
        unsigned long d = difficulty;
        if (d > 3)
            d = 0;
        const unsigned long *p = ext184a_bp_table + d * BP_WORDS;
        out->stats = (void *)p;
        out->attack = (void *)(p + 9);
        out->resist = (void *)(p + 9 + 12);
        out->move = (void *)(p + 9 + 12 + 8);
    } else {
        out->stats = battle_param_get_stats(BP_INDEX);
        out->attack = battle_param_get_attack_data(BP_INDEX);
        out->resist = battle_param_get_resist_data(BP_INDEX);
        out->move = battle_param_get_movement_data(BP_INDEX);
    }
}

}
