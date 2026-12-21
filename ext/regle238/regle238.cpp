// Phase 238 (docs/dc/356-regles-lieux.md) : pièges d'androïde rechargés dans toutes les difficultés, nombre selon la classe et le
// niveau, comme sur GC.
//
// GC : le soin (dc_player_get_healing_need, 801AFC4C) recharge les pièges de tout androïde hors mode bataille ; le nombre par
// emplacement vient de 801C5A14 : (niveau + 1) / d + 2, borné à 20, d selon la classe et l'emplacement (le 2 n'a pas de
// piège). DC (player_refill_traps 8C02C820, player_get_trap_refill_state 8C02C8A0) : seulement en bataille, ou pour un
// androïde en Ultimate, et 10 / 15 / 20 selon le niveau (8C03C428). Ici, hors bataille, un androïde prend la règle GC ; en
// bataille, le DC reste. Les deux fonctions sont recompilées depuis leur preuve avec un appel à ext238_traps (ext.json).
// @flags -O4
#include "include/regles.h"

extern "C" {


extern unsigned long ver2_features_enabled;              // 8C2EE530
// @sym 8C2EE530 ver2_features_enabled
extern unsigned char battle_rules[];                     // 8C42D95C
// @sym 8C42D95C battle_rules
signed char battle_rules_get_enabled(unsigned char *r);  // 8C244718
// @sym 8C244718 battle_rules_get_enabled

#define CHAR_CLASS 0x815                                 // TObjPlayer : classe (u8)
#define CLASS_FLAGS 0x818                                // 0x10 : androïde

// diviseurs GC par classe (HUcast 2, RAcast 4, RAcaseal 5, HUcaseal 9) et emplacement 0, 1, 3 ; 0 : pas de piège
static const unsigned char div238[10][3] = {
    { 0, 0, 0 }, { 0, 0, 0 }, { 11, 7, 7 }, { 0, 0, 0 }, { 7, 9, 11 }, { 7, 11, 9 }, { 0, 0, 0 }, { 0, 0, 0 }, { 0, 0, 0 },
    { 9, 10, 10 },
};

long ext238_count(long cls, long level, long slot) {
    if (slot == 2 || slot < 0 || slot > 3 || cls < 0 || cls > 9)
        return 0;
    long d = div238[cls][slot == 3 ? 2 : slot];
    if (d == 0)
        return 0;
    long n = (level + 1) / d + 2;
    return n > 20 ? 20 : n;
}

// -1 : règle du DC ; sinon check = 0 : recharge (rend 0), check = 1 : 2 si pleins, 1 sinon
long ext238_traps(char *p, signed char *t, long level, long check) {
    if (!regle(2) || !ver2_features_enabled || battle_rules_get_enabled(battle_rules) == 1
        || !(*(unsigned long *)(p + CLASS_FLAGS) & 0x10))
        return -1;
    long cls = *(unsigned char *)(p + CHAR_CLASS), full = 1;
    for (long k = 0; k < 4; k++) {
        if (k == 2)
            continue;
        long n = ext238_count(cls, level, k);
        if (check) {
            if (t[k] < n)
                full = 0;
        } else
            t[k] = (signed char)n;
    }
    return check ? (full ? 2 : 1) : 0;
}

}
