// Phase 239 (docs/dc/356-regles-lieux.md) : Anti de groupe dès le niveau 2, comme sur GC.
//
// GC (TTecAnti::run_task, 8022A9E8) : niveau interne 0 (niveau 1) sur le lanceur seul, sinon sur le groupe. DC (8C0AC89C) :
// seul jusqu'au niveau interne 1 (niveaux 1 et 2). TTecAnti::run_task est recompilée depuis sa preuve
// (tests/mwshc/units/TTecAnti.cpp) : le seuil vient de ext239_seuil (ext.json).
// @flags -O4
#include "include/regles.h"

extern "C" {


long ext239_seuil(void) { return regle(3) ? 0 : 1; }     // dernier niveau interne sur le lanceur seul

// Phase 304 : second seuil, au verrouillage. tech_get_level_params (DC 8C0ADF80, cas 16) donne portée et cibles nulles jusqu'au
// niveau interne 1 : la liste de cibles du lancer restait vide au niveau 2. GC (8022D45C, cas 0x10) : cibles nulles au niveau
// interne 0 seulement, portée 60 à tous les niveaux. Ici : au moins 60 dès le niveau 2 ; la portée du DC, plus grande à partir
// du niveau 6 (15 par niveau), est gardée.
struct TechLevelParams239 {
    char _pad_00[8];
    float range;                     // +0x08
    char _pad_0C[0x3C - 0x0C];
    long max_targets;                // +0x3C
};

TechLevelParams239 *ext239_params(long tech, long level, TechLevelParams239 *t) {
    if (tech == 16 && level >= 1 && regle(3)) {
        if (t->range < 60.0f)
            t->range = 60.0f;
        if (t->max_targets == 0)
            t->max_targets = 10;     // valeur de la table, DC et GC
    }
    return t;
}

}
