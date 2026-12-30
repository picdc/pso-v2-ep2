// Phase 193 (docs/dc/313-olga-flow.md) : doublure du lot 193b, pour la liaison seule
// (ext.json) et l'essai du contrôleur. Une forme doublée finit dès sa création.
// @flags -O4
#include "include/olga193.h"
#include "include/net193.h"

extern "C" {

long ext193b_stub_calls[16];                      // lus par l'essai
void *ext193b_create(const OlgaSpawn193 *s) { ext193b_stub_calls[3]++; return 0; }
long ext193b_finished(void *o) { return 1; }
void ext193b_position(void *o, Vec3f *out) { out->x = OLGA193_ROOM2_X; out->y = out->z = 0.0f; }
void ext193b_rewards(void *o, short *a, short *b, short out[4]) { out[0] = out[1] = out[2] = out[3] = 0; }
void ext193b_stats(void *e) { ext193b_stub_calls[6]++; }
void ext193b_load_assets(void) { ext193b_stub_calls[4]++; }
void ext193b_release_assets(void) { ext193b_stub_calls[5]++; }

void ext193b_net(void *form, long kind, NetBits *c) {}
void ext193b_joined(void *form) {}

}
