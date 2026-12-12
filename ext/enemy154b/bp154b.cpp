// Phase 154, lot B (docs/dc/256b-merillia-gee-berill.md) : paramètres de combat des ennemis du lot.
// Avec la table générée par tools/dc/enemy154b.py (gc_bp154b.cpp, hors dépôt) : entrées GC de
// BattleParamEntry_lab.dat (épisode II hors ligne), difficulté courante, recopiées telles quelles (même
// disposition que le DC). Sans elle (bp_dc.cpp) : entrées DC de mêmes indices (6 = Sinow Beat,
// 7 = Canadine, 0x4A..0x4F = famille du Booma), pour que l'extension se lie et tourne sans disque GC.
// @flags -O4
#include "include/enemy154b.h"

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

// [EXT154B_BP_N][4] : indices GC (stats, attaque, résistances, mouvement), lus dans PsoV3.dol
// (TObjEneMerillLia 800D6D2C, TObjEneMe1Gee 800CC918 / 8043AFF8, TObjEneMe3Stelth 800F53B0 / 8043C79C).
// La ligne suivante est lue par tools/dc/enemy154b.py : garder le même ordre.
// @bp154b 4B,4E,4A,4A 4C,4F,4B,4B 07,07,07,07 06,06,06,06 13,47,13,10
static const unsigned char bp_index[EXT154B_BP_N][4] = {
    { 0x4B, 0x4E, 0x4A, 0x4A }, { 0x4C, 0x4F, 0x4B, 0x4B }, { 0x07, 0x07, 0x07, 0x07 },
    { 0x06, 0x06, 0x06, 0x06 }, { 0x13, 0x47, 0x13, 0x10 },
};

// table générée : [4][EXT154B_BP_N][9 + 12 + 8 + 12 mots] ; 0 sans données GC (bp_dc.cpp)
extern const unsigned long *const ext154b_bp_table;
#define BP_WORDS (9 + 12 + 8 + 12)

void ext154b_bp_get(long entry, Bp154b *out) {
    if (entry < 0 || entry >= EXT154B_BP_N)
        entry = 0;
    if (ext154b_bp_table) {
        unsigned long d = difficulty;
        if (d > 3)
            d = 0;
        const unsigned long *p = ext154b_bp_table + (d * EXT154B_BP_N + entry) * BP_WORDS;
        out->stats = (void *)p;
        out->attack = (void *)(p + 9);
        out->resist = (void *)(p + 9 + 12);
        out->move = (void *)(p + 9 + 12 + 8);
    } else {
        out->stats = battle_param_get_stats(bp_index[entry][0]);
        out->attack = battle_param_get_attack_data(bp_index[entry][1]);
        out->resist = battle_param_get_resist_data(bp_index[entry][2]);
        out->move = battle_param_get_movement_data(bp_index[entry][3]);
    }
}

}
