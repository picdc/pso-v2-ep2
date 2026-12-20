// Phase 184, lot C : sans disque GC, pas de table de combat ni de particules.
// tools/dc/enemy184c.py (--data) remplace ce fichier par gc_data184c.cpp, tiré du disque GC (hors dépôt).
// @flags -O4
#include "include/enemy184c.h"

extern "C" const unsigned long *const ext184c_bp_table = 0;
extern "C" const unsigned long *const ext184c_ptcl_table = 0;
