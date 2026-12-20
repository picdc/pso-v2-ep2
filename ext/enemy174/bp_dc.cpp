// Phase 174, lot A (docs/dc/288-gol-dragon.md) : sans disque GC, pas de table de combat ni de particules. Sert à la
// liaison et à l'essai. tools/dc/enemy174.py (convert) remplace ce fichier par gc_data174.cpp (hors dépôt).
// @flags -O4
#include "include/enemy174.h"

extern "C" {

extern const unsigned long *const ext174_bp_table = 0;
extern const unsigned long *const ext174_ptcl_table = 0;

}
