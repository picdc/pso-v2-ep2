// Phase 173, lot A (docs/dc/286-barba-ray.md) : sans disque GC, pas de table de combat ni de particules, et un script
// de repli écrit ici (nage en boucle). Sert à la liaison et à l'essai.
// tools/dc/enemy173.py (convert) remplace ce fichier par gc_data173.cpp, tiré du disque GC (hors dépôt).
// @flags -O4
#include "include/enemy173.h"

extern "C" {

extern const unsigned long *const ext173_bp_table = 0;
extern const unsigned long *const ext173_ptcl_table = 0;

static const Script173 fallback[6] = { { 0x01, 0 }, { 0x03, 0 }, { 0x06, 0 }, { 0x0A, 0 }, { 0x45, 0 }, { 0x45, 0 } };
extern const Script173 *const ext173_scripts = fallback;
extern const unsigned short ext173_script_first[5] = { 0, 0, 0, 0, 5 };
extern const unsigned char ext173_craw_forms[EXT173_FORMS][9] = { { 0, 0, 0, 0, 1, 0, 0, 0, 0 } };
extern const float ext173_craw_places[4][9][2] = { { { 0.0f, 0.0f } } };

}
