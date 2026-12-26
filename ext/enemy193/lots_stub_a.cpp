// Phase 193 (docs/dc/313-olga-flow.md) : doublure du lot 193a, pour la liaison seule
// (ext.json) et l'essai du contrôleur. Une forme doublée finit dès sa création.
// @flags -O4
#include "include/olga193.h"
#include "include/net193.h"

extern "C" {

long ext193a_stub_calls[16];                       // lus par l'essai
void *ext193a_create(const OlgaSpawn193 *s) { ext193a_stub_calls[0]++; return 0; }
long ext193a_finished(void *o) { return 1; }
void ext193a_position(void *o, Vec3f *out) { out->x = out->y = out->z = 0.0f; }
void ext193a_load_assets(void) { ext193a_stub_calls[1]++; }
void ext193a_release_assets(void) { ext193a_stub_calls[2]++; }

void ext193a_net(void *form, NetBits *c) {}
void ext193a_repeat(void *form) {}
void ext193a_joined(void *form) {}
void (*ext365_boss_net)(void *cmd);                 // zone190.cpp

}
