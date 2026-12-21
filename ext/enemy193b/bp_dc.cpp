// Phase 193, lot 193b (docs/dc/313b-olga-forme2.md) : sans disque GC, pas de table de combat ni de particules. Sert à
// la liaison et à l'essai. tools/dc/enemy193b.py (gc_data) écrit gc_data193b.cpp (hors dépôt), qui le remplace.
// @flags -O4
#include "include/olga193.h"
#include "include/olga193b.h"

extern "C" {

extern const unsigned long *const ext193b_bp_table = 0;
extern const unsigned long *const ext193b_ptcl_table = 0;

}
