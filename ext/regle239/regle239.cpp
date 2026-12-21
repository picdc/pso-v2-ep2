// Phase 239 (docs/dc/356-regles-lieux.md) : Anti de groupe dès le niveau 2, comme sur GC.
//
// GC (TTecAnti::run_task, 8022A9E8) : niveau interne 0 (niveau 1) sur le lanceur seul, sinon sur le groupe. DC (8C0AC89C) :
// seul jusqu'au niveau interne 1 (niveaux 1 et 2). TTecAnti::run_task est recompilée depuis sa preuve
// (tests/mwshc/units/TTecAnti.cpp) : le seuil vient de ext239_seuil (ext.json).
// @flags -O4
#include "include/regles.h"

extern "C" {


long ext239_seuil(void) { return regle(3) ? 0 : 1; }     // dernier niveau interne sur le lanceur seul

}
