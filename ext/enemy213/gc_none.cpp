// Phase 213 (docs/dc/331-sinow-zoa.md) : sans disque GC, pas de table de combat.
// tools/dc/enemy213.py (--data) remplace ce fichier par gc_data213.cpp, tiré du disque GC (hors dépôt).
// @flags -O4
#include "include/enemy213.h"

extern "C" const unsigned long *const ext213_bp_table = 0;
