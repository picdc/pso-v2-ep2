// Phase 167, lot A (docs/dc/277-gi-gue.md) : paramètres de combat du Gi Gue, difficulté courante.
// Avec la table générée par tools/dc/enemy167a.py : entrées GC ; sans elle (bp_dc.cpp) : entrées DC de même
// indice (0x1A = Nano Dragon), pour que l'extension se lie et tourne sans disque GC.
// @flags -O4
#include "include/enemy167a.h"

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

// Indices GC (stats, attaque, résistances, mouvement), lus dans PsoV3.dol (802CCDC0) et par l'outil :
// @bp167a 1A,1A,1A,1A
#define BP_INDEX 0x1A
#define BP_WORDS (9 + 12 + 8 + 12)

void ext167a_bp_get(Bp167a *out) {
    if (ext167a_bp_table) {
        unsigned long d = difficulty;
        if (d > 3)
            d = 0;
        const unsigned long *p = ext167a_bp_table + d * BP_WORDS;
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
