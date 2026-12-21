// Phase 214 (docs/dc/332-deldepth.md) : paramètres de combat de Deldepth.
// Avec la table générée par tools/dc/enemy214.py (gc_data214.cpp, hors dépôt) : entrée GC 0x30 de
// BattleParamEntry_lab.dat, difficulté courante. Sans elle (gc_none.cpp) : l'indice 0x30 du DC est celui du
// Pofuilly Slime (stats, attaque, résistance) ; son mouvement DC est la puissance de la bombe d'eau, inutilisable
// ici : on prend les constantes du Slime DC (0,25 ; 2,5 ; 0x400) et le niveau de technique GC (3, 6, 9, 12).
// @flags -O4
#include "include/enemy214.h"

extern "C" {

extern unsigned long difficulty;                          // 8C480EC0
void *battle_param_get_stats(long k);                     // 8C179860
void *battle_param_get_attack_data(long k);               // 8C179874
void *battle_param_get_resist_data(long k);               // 8C179888
// @sym 8C480EC0 difficulty
// @sym 8C179860 battle_param_get_stats
// @sym 8C179874 battle_param_get_attack_data
// @sym 8C179888 battle_param_get_resist_data

// indice GC (80314C0C et 80314E6C : le même pour les quatre parties) ; ligne lue par tools/dc/enemy214.py
// @bp214 30
#define BP_INDEX 0x30
#define BP_WORDS (9 + 12 + 8 + 12)

static Bp214Move dd_slime_move = { 0.25f, 2.5f, { 0.0f, 0.0f, 0.0f, 0.0f }, 3, 0x400, { 0, 0, 0, 0 } };

void ext214_bp_get(Bp214 *out) {
    unsigned long d = difficulty;
    if (d > 3)
        d = 0;
    if (ext214_bp_table) {
        const unsigned long *p = ext214_bp_table + d * BP_WORDS;
        out->stats = (void *)p;
        out->attack = (void *)(p + 9);
        out->resist = (void *)(p + 9 + 12);
        out->move = (Bp214Move *)(p + 9 + 12 + 8);
    } else {
        out->stats = battle_param_get_stats(BP_INDEX);
        out->attack = battle_param_get_attack_data(BP_INDEX);
        out->resist = battle_param_get_resist_data(BP_INDEX);
        dd_slime_move.tech_level = 3 + 3 * (long)d;
        out->move = &dd_slime_move;
    }
}

}
