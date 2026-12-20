// Phase 184, lot B (scratch/p184/b/doc.md) : sans disque GC, pas de table de combat ni de particules.
// tools/dc/enemy184b.py (--data) remplace ce fichier par gc_data184b.cpp, tiré du disque GC (hors dépôt).
// @flags -O4
#include "include/enemy184b.h"

extern "C" const unsigned long *const ext184b_bp_table = 0;
extern "C" const unsigned long *const ext184b_ptcl_table = 0;
