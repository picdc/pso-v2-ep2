// Phase 184, lot B (scratch/p184/b/doc.md) : paramètres de combat de la Recobox et du Recon.
// Avec la table générée par tools/dc/enemy184b.py (gc_data184b.cpp, hors dépôt) : entrées GC de
// BattleParamEntry_lab.dat, difficulté courante. Sans elle (gc_none.cpp) : entrées DC de mêmes indices.
// @flags -O4
#include "include/enemy184b.h"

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

// indices GC (mêmes indices pour les quatre parties) ; ligne lue par
// tools/dc/enemy184b.py : garder le même ordre.
// @bp184b 41 42
static const unsigned char bp_index[EXT184B_BP_N] = { 0x41, 0x42 };

#define BP_WORDS (9 + 12 + 8 + 12)

void ext184b_bp_get(long entry, Bp184b *out) {
    if (entry < 0 || entry >= EXT184B_BP_N)
        entry = 0;
    if (ext184b_bp_table) {
        unsigned long d = difficulty;
        if (d > 3)
            d = 0;
        const unsigned long *p = ext184b_bp_table + (d * EXT184B_BP_N + entry) * BP_WORDS;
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
