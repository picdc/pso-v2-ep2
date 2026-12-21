// Phase 231 (scratch/p231/doc.md) : sans disque GC, pas de table de particules : morfos.cpp prend des entrées DC
// voisines. tools/dc/enemy231.py (--data) remplace ce fichier par gc_data231.cpp, tiré du disque GC (hors dépôt).
// @flags -O4
#include "include/enemy231.h"

extern "C" const unsigned long *const ext231_ptcl_table = 0;
