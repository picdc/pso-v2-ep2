// Phase 193, lot 193b (docs/dc/313b-olga-forme2.md) : doublure des aides communes (ext/enemy193/olga_common.cpp) dont
// se sert la forme 2, pour lier le lot seul. Pas dans core.json : l'intégration prend les vraies.
// @flags -O4
#include "include/olga193.h"
#include "include/net193.h"

extern "C" {

BinModel *ext193_bml(void) { return 0; }
long ext193_story_mode(void) { return 0; }
long ext193_normal(void) { return 1; }
long ext193_child_ids(void *plot, unsigned short *id, short *index) { return 0; }
long ext193_player_here(void *player) { return 0; }
long ext193_player_targetable(void *player) { return 0; }
long ext193_hit_player(unsigned short id, long amount) { return 0; }
long ext193_sort_players(void) { return 0; }
unsigned short ext193_sorted_player(long i) { return 0xFFFF; }
unsigned short ext193_random_player(void) { return 0xFFFF; }
void ext193_place_player(void *player, Vec3f *pos) {}
void ext193_vibrate(float radius, Vec3f *pos, short power, long freq) {}
long ext193_jitter(float k, long n) { return n; }
float ext193_room2_distance(Vec3f *p) { return 0.0f; }
float ext193_ease(float t) { return t; }

// en ligne (docs/dc/566) : seul
long ext193_online(void) { return 0; }
long ext193_leads(void) { return 1; }
long ext193_child_at(void *plot, long n) { return 0; }
void ext193_net_send(long kind, void *form, const NetBits *c) {}

}
