// Phase 193 (docs/dc/313-olga-flow.md) : doublure du lot 193c, pour la liaison seule
// (ext.json) et l'essai du contrôleur. Une forme doublée finit dès sa création.
// @flags -O4
#include "include/olga193.h"

extern "C" {

long ext193c_stub_calls[16];                      // lus par l'essai
void ext193c_demo10(void *plot) { ext193c_stub_calls[6]++; }
void ext193c_demo11(void *plot, Vec3f *pos) { ext193c_stub_calls[7]++; }
void *ext193c_demo15(void *plot) { ext193c_stub_calls[8]++; return 0; }
void ext193c_demo15_at(void *d, long t) {}
long ext193c_demo15_done(void *d) { return 1; }
void ext193c_demo20(void *plot) { ext193c_stub_calls[9]++; }
void ext193c_demo21(void *plot, Vec3f *pos) { ext193c_stub_calls[10]++; }
void ext193c_load_assets(void) { ext193c_stub_calls[11]++; }
void ext193c_release_assets(void) { ext193c_stub_calls[12]++; }

}
