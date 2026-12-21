// Phase 214 (docs/dc/332-deldepth.md) : sans disque GC, pas de table de combat (repli : Pofuilly Slime DC).
// tools/dc/enemy214.py (--data) remplace ce fichier par gc_data214.cpp, tiré du disque GC (hors dépôt).
// @flags -O4
#include "include/enemy214.h"

extern "C" const unsigned long *const ext214_bp_table = 0;
