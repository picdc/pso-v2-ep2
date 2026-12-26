// Phase 193, lot 193a (docs/dc/313a-olga-forme1.md) : doublure des aides communes (ext/enemy193/olga_common.cpp) dont
// se sert la forme 1, pour lier le lot seul. Pas dans core.json : l'intégration prend les vraies.
// @flags -O4
#include "include/olga193.h"
#include "include/net193.h"

extern "C" {

BinModel *ext193_bml(void) { return 0; }
long ext193_form1_alive(void) { return 0; }
long ext193_story_mode(void) { return 0; }
long ext193_normal(void) { return 1; }
long ext193_child_ids(void *plot, unsigned short *id, short *index) { return 0; }
long ext193_child_ids_left(void *plot) { return 0; }
void ext193_quake_on(void *plot) {}
void ext193_quake_off(void *plot) {}
void ext193_tube_start(void *plot) {}
void ext193_tube_stop(void *plot) {}
long ext193_player_targetable(void *player) { return 0; }
void ext193_place_player(void *player, Vec3f *pos) {}
void ext193_vibrate(float radius, Vec3f *pos, short power, long freq) {}
long ext193_jitter(float k, long n) { return n; }
float ext193_ease(float t) { return t; }
float ext193_rand(unsigned long *seed) { return 0.0f; }
void ext193_tint_red(float a, float t) {}
void ext193_tint_off(void) {}
void ext193_uv_build(UvScroll193 *s, const UvDesc193 *d, long n) { s->count = 0; s->tables = 0; }
void ext193_uv_scroll(UvScroll193 *s, long du, long dv) {}
void ext193_uv_free(UvScroll193 *s) {}

// en ligne (docs/dc/566) : seul
long ext193_online(void) { return 0; }
long ext193_leads(void) { return 1; }
long ext193_child_at(void *plot, long n) { return 0; }
void ext193_net_send(long kind, void *form, const NetBits *c) {}

}
