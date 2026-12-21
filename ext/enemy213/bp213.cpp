// Phase 213 (docs/dc/331-sinow-zoa.md) : paramètres de combat de Sinow Zoa et Sinow Zele.
// Avec la table générée par tools/dc/enemy213.py (gc_data213.cpp, hors dépôt) : entrées GC de
// BattleParamEntry_lab.dat, difficulté courante. Sans elle (gc_none.cpp) : entrées DC de Sinow Beat et Sinow Gold
// (indices de 8C290D74..8C290D90, lus dans pso-ram.bin), de même forme.
// @flags -O4
#include "include/enemy213.h"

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

// indices GC (8031A59C : tables 80475B44..80475B5C, les mêmes pour les quatre parties) ; ligne lue par
// tools/dc/enemy213.py
// @bp213 43 44
#define BP_ZOA 0x43
#define BP_ZELE 0x44
#define BP_WORDS (9 + 12 + 8 + 12)
// repli DC : Sinow Beat (6) et Sinow Gold (stats 0x13, attaque 0x47, résistance 0x13, mouvement 0x10)
static const long dc_stats[2] = { 0x06, 0x13 };
static const long dc_attack[2] = { 0x06, 0x47 };
static const long dc_resist[2] = { 0x06, 0x13 };
static const long dc_move[2] = { 0x06, 0x10 };

void ext213_bp_get(long v, Bp213 *out) {
    v = v ? 1 : 0;
    if (ext213_bp_table) {
        unsigned long d = difficulty;
        if (d > 3)
            d = 0;
        const unsigned long *p = ext213_bp_table + (d * 2 + v) * BP_WORDS;
        out->stats = (void *)p;
        out->attack = (void *)(p + 9);
        out->resist = (void *)(p + 9 + 12);
        out->move = (void *)(p + 9 + 12 + 8);
    } else {
        out->stats = battle_param_get_stats(dc_stats[v]);
        out->attack = battle_param_get_attack_data(dc_attack[v]);
        out->resist = battle_param_get_resist_data(dc_resist[v]);
        out->move = battle_param_get_movement_data(dc_move[v]);
    }
}

}
