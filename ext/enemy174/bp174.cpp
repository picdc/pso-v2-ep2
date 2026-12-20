// Phase 174, lot A (docs/dc/288-gol-dragon.md) : paramètres de combat du Gol Dragon.
// Avec gc_data174.cpp (tools/dc/enemy174.py, hors dépôt) : entrées GC de BattleParamEntry_lab.dat, difficulté
// courante. Sans elle (bp_dc.cpp) : entrées DC de mêmes indices, pour la liaison et l'essai seulement.
// @flags -O4
#include "include/enemy174.h"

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

// indices GC : stats, attaques, résistances, mouvements ; ligne lue par tools/dc/enemy174.py
// @bp174 12 12,14,15,16,17 12 11,12,13
static const unsigned char ids_attack[AT_KINDS] = { 0x12, 0x14, 0x15, 0x16, 0x17 };
#define ID_STATS 0x12
#define ID_MOVE 0x11

void ext174_bp_get(Bp174 *out) {
    long i;
    const unsigned long *p = 0;
    if (ext174_bp_table)
        p = ext174_bp_table + (difficulty > 3 ? 0 : difficulty) * EXT174_BP_WORDS;
    out->stats = p ? (void *)p : battle_param_get_stats(ID_STATS);
    out->resist = p ? (void *)(p + 9 + 60) : battle_param_get_resist_data(ID_STATS);
    for (i = 0; i < AT_KINDS; i++)
        out->attack[i] = p ? (void *)(p + 9 + i * 12) : battle_param_get_attack_data(ids_attack[i]);
    for (i = 0; i < MV_KINDS; i++)
        out->move[i] = (Move174 *)(p ? (void *)(p + 9 + 60 + 8 + i * 12) : battle_param_get_movement_data(ID_MOVE + i));
}

}
