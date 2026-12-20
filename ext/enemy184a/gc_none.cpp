// Phase 184, lot A (docs/dc/298-tour.md) : sans disque GC, pas de table de combat ni de particules.
// tools/dc/enemy184a.py (--data) remplace ce fichier par gc_data184a.cpp, tiré du disque GC (hors dépôt).
// @flags -O4
#include "include/enemy184a.h"

extern "C" const unsigned long *const ext184a_bp_table = 0;
extern "C" const unsigned long *const ext184a_ptcl_table = 0;
