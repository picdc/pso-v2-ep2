// Phase 167, lot B (docs/dc/274-mericarol.md) : paramètres de combat de Mericarol, Merikle et Mericus.
// Avec la table générée par tools/dc/enemy167b.py (gc_data167b.cpp, hors dépôt) : entrées GC de
// BattleParamEntry_lab.dat, difficulté courante. Sans elle (gc_none.cpp) : entrées DC de mêmes indices.
// @flags -O4
#include "include/enemy167b.h"

extern "C" {

extern unsigned long difficulty;                          // 8C480EC0
void *battle_param_get_stats(long k);                     // 8C179860
void *battle_param_get_attack_data(long k);               // 8C179874
void *battle_param_get_resist_data(long k);               // 8C179888
void *battle_param_get_movement_data(long k);             // 8C17989C
// @sym 8C179860 battle_param_get_stats
// @sym 8C179874 battle_param_get_attack_data
// @sym 8C179888 battle_param_get_resist_data
// @sym 8C17989C battle_param_get_movement_data

// indices GC (80472020, 8047202C, 80472038, 80472044 : les quatre parties ont le même) ; ligne lue par
// tools/dc/enemy167b.py : garder le même ordre.
// @bp167b 3A 45 46
static const unsigned char bp_index[EXT167B_BP_N] = { 0x3A, 0x45, 0x46 };

#define BP_WORDS (9 + 12 + 8 + 12)

void ext167b_bp_get(long entry, Bp167b *out) {
    if (entry < 0 || entry >= EXT167B_BP_N)
        entry = 0;
    if (ext167b_bp_table) {
        unsigned long d = difficulty;
        if (d > 3)
            d = 0;
        const unsigned long *p = ext167b_bp_table + (d * EXT167B_BP_N + entry) * BP_WORDS;
        out->stats = (void *)p;
        out->attack = (void *)(p + 9);
        out->resist = (void *)(p + 9 + 12);
        out->move = (void *)(p + 9 + 12 + 8);
    } else {
        out->stats = battle_param_get_stats(bp_index[entry]);
        out->attack = battle_param_get_attack_data(bp_index[entry]);
        out->resist = battle_param_get_resist_data(bp_index[entry]);
        out->move = battle_param_get_movement_data(bp_index[entry]);
    }
}

}
