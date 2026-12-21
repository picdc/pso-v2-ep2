// Phase 193, lot 193a (docs/dc/313a-olga-forme1.md) : paramètres de combat de la première forme d'Olga Flow et de ses
// mines. Avec gc_data193a.cpp (tools/dc/enemy193a.py, hors dépôt) : entrées GC de BattleParamEntry_lab.dat, difficulté
// courante. Sans elle (bp_dc.cpp) : entrées DC de mêmes indices, pour la liaison et l'essai seulement.
// @flags -O4
#include "include/olga1.h"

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

// indices GC : stats, attaques, résistances, mouvements ; ligne lue par tools/dc/enemy193a.py
// @bp193a 2B,2D 2B,2D 2B,2D 2B,2D,2F
static const unsigned char ids[2] = { 0x2B, 0x2D };
static const unsigned char ids_move[3] = { 0x2B, 0x2D, 0x2F };

void ext193a_bp_get(Bp193a *out) {
    long i;
    const unsigned long *p = 0;
    if (ext193a_bp_table)
        p = ext193a_bp_table + (difficulty > 3 ? 0 : difficulty) * EXT193A_BP_WORDS;
    for (i = 0; i < 2; i++) {
        out->stats[i] = p ? (void *)(p + i * 9) : battle_param_get_stats(ids[i]);
        out->attack[i] = p ? (void *)(p + 18 + i * 12) : battle_param_get_attack_data(ids[i]);
        out->resist[i] = p ? (void *)(p + 42 + i * 8) : battle_param_get_resist_data(ids[i]);
    }
    for (i = 0; i < 3; i++)
        out->move[i] = (Move193a *)(p ? (void *)(p + 58 + i * 12) : battle_param_get_movement_data(ids_move[i]));
}

}
