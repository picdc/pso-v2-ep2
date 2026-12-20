// Phase 167, lot B (docs/dc/274-mericarol.md) : sans disque GC, pas de table de combat ni de particules.
// tools/dc/enemy167b.py (--data) remplace ce fichier par gc_data167b.cpp, tiré du disque GC (hors dépôt).
// @flags -O4
#include "include/enemy167b.h"

extern "C" const unsigned long *const ext167b_bp_table = 0;
extern "C" const unsigned long *const ext167b_ptcl_table = 0;
