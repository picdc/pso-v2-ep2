// Phase 173, lot A (docs/dc/286-barba-ray.md) : paramètres de combat de Barba Ray.
// Avec gc_data173.cpp (tools/dc/enemy173.py, hors dépôt) : entrées GC de BattleParamEntry_lab.dat, difficulté
// courante. Sans elle (bp_dc.cpp) : entrées DC de mêmes indices, pour la liaison et l'essai seulement.
// @flags -O4
#include "include/enemy173.h"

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

// indices GC : stats, attaques, résistances, mouvements ; ligne lue par tools/dc/enemy173.py
// @bp173 F,10,8,9 F,10,11,8,9 F,10,8,9 F,8,9
static const unsigned char ids_stats[BP_KINDS] = { 0xF, 0x10, 8, 9 };
static const unsigned char ids_attack[AT_KINDS] = { 0xF, 0x10, 0x11, 8, 9 };
static const unsigned char ids_move[MV_KINDS] = { 0xF, 8, 9 };

void ext173_bp_get(Bp173 *out) {
    long i;
    const unsigned long *p = 0;
    if (ext173_bp_table)
        p = ext173_bp_table + (difficulty > 3 ? 0 : difficulty) * EXT173_BP_WORDS;
    for (i = 0; i < BP_KINDS; i++) {
        out->stats[i] = p ? (void *)(p + i * 9) : battle_param_get_stats(ids_stats[i]);
        out->resist[i] = p ? (void *)(p + 36 + 60 + i * 8) : battle_param_get_resist_data(ids_stats[i]);
    }
    for (i = 0; i < AT_KINDS; i++)
        out->attack[i] = p ? (void *)(p + 36 + i * 12) : battle_param_get_attack_data(ids_attack[i]);
    for (i = 0; i < MV_KINDS; i++)
        out->move[i] = p ? (void *)(p + 36 + 60 + 32 + i * 12) : battle_param_get_movement_data(ids_move[i]);
}

}
