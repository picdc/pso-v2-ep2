// Phase 193, lot 193a (docs/dc/313a-olga-forme1.md) : sans disque GC, pas de table de combat ni de particules. Sert à
// la liaison et à l'essai. tools/dc/enemy193a.py (gc_data) écrit gc_data193a.cpp (hors dépôt), qui le remplace.
// @flags -O4
#include "include/olga1.h"

extern "C" {

extern const unsigned long *const ext193a_bp_table = 0;
extern const unsigned long *const ext193a_ptcl_table = 0;

}
