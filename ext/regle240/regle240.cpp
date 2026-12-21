// Phase 240 (docs/dc/356-regles-lieux.md) : Rabarta au niveau 16 et plus, formule haute comme sur GC.
//
// GC (80237094) : niveau de la technique >= 15 (niveau 16 et plus) hors bataille -> puissance = base + pas × niveau. DC
// (TTecRaBarta::init_params, 8C0B7AF0) : le test lit effect_level, qui n'atteint jamais 15 : la formule haute n'est jamais
// prise (bogue). init_params est recompilée depuis sa preuve (tests/mwshc/units/TTecRaBarta.cpp) : le champ testé vient de
// ext240_niveau (ext.json).
// @flags -O4
#include "include/regles.h"

extern "C" {


long ext240_niveau(long level, long effect_level) { return regle(4) ? level : effect_level; }

}
