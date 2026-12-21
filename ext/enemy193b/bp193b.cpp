// Phase 193, lot 193b (docs/dc/313b-olga-forme2.md) : paramètres de combat de la seconde forme d'Olga Flow, de ses mags
// et de leurs mines. Avec gc_data193b.cpp (tools/dc/enemy193b.py, hors dépôt) : entrées GC de BattleParamEntry_lab.dat,
// difficulté courante. Sans elle (bp_dc.cpp) : entrées DC de mêmes indices, pour la liaison et l'essai seulement.
// @flags -O4
#include "include/olga193.h"
#include "include/olga193b.h"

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

// indices GC : stats, attaques, résistances (forme, mag, mine), mouvements ; ligne lue par tools/dc/enemy193b.py
// @bp193b 2C,2E,2D 2C,2E,2D 2C,2E,2D 2C,2D,2E,2F
static const unsigned char ids[BP_KINDS] = { 0x2C, 0x2E, 0x2D };
static const unsigned char ids_move[MV_KINDS] = { 0x2C, 0x2D, 0x2E, 0x2F };

void ext193b_bp_get(ObBp *out) {
    long i;
    const unsigned long *p = 0;
    if (ext193b_bp_table)
        p = ext193b_bp_table + (difficulty > 3 ? 0 : difficulty) * EXT193B_BP_WORDS;
    for (i = 0; i < BP_KINDS; i++) {
        out->stats[i] = p ? (void *)(p + i * 9) : battle_param_get_stats(ids[i]);
        out->attack[i] = p ? (void *)(p + 27 + i * 12) : battle_param_get_attack_data(ids[i]);
        out->resist[i] = p ? (void *)(p + 63 + i * 8) : battle_param_get_resist_data(ids[i]);
    }
    for (i = 0; i < MV_KINDS; i++)
        out->move[i] = (ObMove *)(p ? (void *)(p + 87 + i * 12) : battle_param_get_movement_data(ids_move[i]));
}

}
