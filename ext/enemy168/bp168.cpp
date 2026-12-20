// Phase 168, lot A (docs/dc/280-gal-gryphon.md) : paramètres de combat de Gal Gryphon.
// Avec gc_data168.cpp (tools/dc/enemy168.py, hors dépôt) : entrées GC de BattleParamEntry_lab.dat, difficulté
// courante. Sans elle (bp_dc.cpp) : entrées DC de mêmes indices, pour la liaison et l'essai seulement.
// @flags -O4
#include "include/enemy168.h"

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

// indices GC : stats et résistances, cinq attaques, trois mouvements ; ligne lue par tools/dc/enemy168.py
// @bp168 1E 1E,1F,20,21,22 1E 1E,1F,20
#define BP_FIRST 0x1E

void ext168_bp_get(Bp168 *out) {
    long i;
    if (ext168_bp_table) {
        unsigned long d = difficulty;
        if (d > 3)
            d = 0;
        const unsigned long *p = ext168_bp_table + d * EXT168_BP_WORDS;
        out->stats = (void *)p;
        p += 9;
        for (i = 0; i < EXT168_ATTACKS; i++, p += 12)
            out->attack[i] = (void *)p;
        out->resist = (void *)p;
        p += 8;
        for (i = 0; i < EXT168_MOVES; i++, p += 12)
            out->move[i] = (void *)p;
        return;
    }
    out->stats = battle_param_get_stats(BP_FIRST);
    out->resist = battle_param_get_resist_data(BP_FIRST);
    for (i = 0; i < EXT168_ATTACKS; i++)
        out->attack[i] = battle_param_get_attack_data(BP_FIRST + i);
    for (i = 0; i < EXT168_MOVES; i++)
        out->move[i] = battle_param_get_movement_data(BP_FIRST + i);
}

}
