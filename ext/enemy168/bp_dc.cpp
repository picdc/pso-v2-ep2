// Phase 168, lot A (docs/dc/280-gal-gryphon.md) : sans disque GC, pas de table de combat ni de particules, et deux
// scripts de repli écrits ici (marche, puis mort). Sert à la liaison et à l'essai.
// tools/dc/enemy168.py (convert) remplace ce fichier par gc_data168.cpp, tiré du disque GC (hors dépôt).
// @flags -O4
#include "include/enemy168.h"

extern "C" {

extern const unsigned long *const ext168_bp_table = 0;
extern const unsigned long *const ext168_ptcl_table = 0;
void (*ext365_boss_net)(void *cmd);                 // zone190.cpp

#define NONE { { 0, 0 }, { 0, 0 }, { 0, 0 }, { 0, 0 } }
#define NONE_F { { 0.0f, 0.0f }, { 0.0f, 0.0f }, { 0.0f, 0.0f }, { 0.0f, 0.0f } }
static const ScriptEntry fallback[6] = {
    { 0x10, -1, 0, NONE, NONE_F },                  // 0 : remontée, pose, marche
    { 0x0B, -1, 0, NONE, NONE_F },
    { 0x02, 240, 120, NONE, NONE_F },
    { 0x21, -1, 0, { { 7, 0 }, { 0, 0 }, { 0, 0 }, { 0, 0 } }, NONE_F },
    { 0x05, -1, 0, NONE, NONE_F },                  // 4 : mort
    { 0x22, -1, 0, NONE, NONE_F },
};
extern const ScriptEntry *const ext168_scripts = fallback;
extern const unsigned short ext168_script_first[EXT168_SCRIPTS] = {
    1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 0, 1, 4, 4, 4, 4 };

}
