// Phase 174, lot A (docs/dc/288-gol-dragon.md) : doublure de l'arène (ext/arena174) : pas de piliers. Pour la liaison
// seule (ext.json) et l'essai.
// @flags -O4
#include "include/enemy174.h"

extern "C" {

long ext174_arena_calls;                            // lus par l'essai
float ext174_arena_last[3];
void ext174_arena_pillar_hit(Vec3f *pos, float radius, unsigned short id) {
    ext174_arena_calls++;
    ext174_arena_last[0] = pos->x;
    ext174_arena_last[1] = pos->z;
    ext174_arena_last[2] = radius;
}

void (*ext365_boss_net)(void *cmd);       // zone190.cpp
}
