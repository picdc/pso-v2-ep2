// Phase 236 (docs/dc/356-regles-lieux.md) : règle GC « un bonus plus faible n'écrase pas un plus fort ».
//
// Sur GC (80014EEC, 80014CF0), apply_attack_status et apply_defense_status calculent d'abord le nouveau multiplicateur, et ne
// font rien (ni effet, ni durée, ni éclair) si sa valeur absolue est plus petite que celle de l'effet en cours. Sur DC
// (8C047288, 8C0473EC), le dernier remplace toujours. Les deux fonctions DC sont recompilées depuis leur preuve
// (tests/mwshc/units/TObjAction_8C043774.cpp, ext.json « proof_functions ») avec un appel à ext236_garde en tête.
// Le multiplicateur comparé est celui que le DC posera (Jellen et Zalure : règle 11).
// @flags -O4
#include "include/regles.h"

extern "C" {

struct Attack236 { long type; float power; };


long is_sequence_online(void);          // 8C034CE4

// Règle 11 (phase 352, docs/dc/462-regles-combat.md) : Jellen et Zalure à 1,3 x niveau + 10, comme Shifta (GC 80014EEC,
// 80014CF0 ; Ver.2 : niveau + 10). Hors ligne seulement.
float ext236_down_factor(void) {
    if (regle(11) && !is_sequence_online())
        return 1.3f;
    return 1.0f;
}

static float abs236(float x) { return x < 0.0f ? -x : x; }

// 1 : garder l'effet en cours (le nouveau est plus faible) ; 0 : appliquer. down : type qui baisse (11 Jellen, 12 Zalure).
long ext236_garde(const float *cur, const Attack236 *a, long down) {
    if (!regle(0))
        return 0;
    float p = a->power;
    float m = a->type == down ? (p * ext236_down_factor() + 10.0f) * -0.01f : (p * 1.3f + 10.0f) * 0.01f;
    return abs236(m) < abs236(*cur);
}

}
