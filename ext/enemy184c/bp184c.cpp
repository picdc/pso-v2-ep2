// Phase 184, lot C : paramètres de combat de l'Epsilon et de ses gardes.
// Avec la table générée par tools/dc/enemy184c.py (gc_data184c.cpp, hors dépôt) : entrées GC de
// BattleParamEntry_lab.dat, difficulté courante. Sans elle (gc_none.cpp) : entrées DC de mêmes indices.
// @flags -O4
#include "include/enemy184c.h"

extern "C" {

extern unsigned long difficulty;                          // 8C480EC0
// @sym 8C480EC0 difficulty
void *battle_param_get_stats(long k);                     // 8C179860
void *battle_param_get_attack_data(long k);               // 8C179874
void *battle_param_get_resist_data(long k);               // 8C179888
// @sym 8C179860 battle_param_get_stats
// @sym 8C179874 battle_param_get_attack_data
// @sym 8C179888 battle_param_get_resist_data

// indices GC ; ligne lue par tools/dc/enemy184c.py : garder le même ordre.
// @bp184c 23 24
static const unsigned char bp_index[EXT184C_BP_N] = { 0x23, 0x24 };

#define BP_WORDS (9 + 12 + 8 + 12)

void ext184c_bp_get(long entry, Bp184c *out) {
    if (ext184c_bp_table) {
        unsigned long d = difficulty;
        if (d > 3)
            d = 0;
        const unsigned long *p = ext184c_bp_table + (d * EXT184C_BP_N + entry) * BP_WORDS;
        out->stats = (void *)p;
        out->attack = (void *)(p + 9);
        out->resist = (void *)(p + 9 + 12);
        out->move = (void *)(p + 9 + 12 + 8);
    } else {
        out->stats = battle_param_get_stats(bp_index[entry]);
        out->attack = battle_param_get_attack_data(bp_index[entry]);
        out->resist = battle_param_get_resist_data(bp_index[entry]);
        out->move = 0;                                    // le mouvement de ces indices est celui d'un autre monstre
    }
}

}
