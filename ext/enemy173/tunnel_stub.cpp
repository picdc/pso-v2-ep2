// Phase 173, lot A (docs/dc/286-barba-ray.md) : doublures des fonctions du tunnel (ext/arena173), pour lier et
// mesurer la classe seule (ext.json) et pour l'essai. À ne pas lier avec l'arène.
// @flags -O4
#include "include/barba173.h"

extern "C" {
long ext173_tunnel_calls[4];                        // arrêt du défilement, arrêt de la rotation, sens +, sens -
void ext173_tunnel_stop_scroll(void) { ext173_tunnel_calls[0]++; }
void ext173_tunnel_stop_spin(void) { ext173_tunnel_calls[1]++; }
void ext173_tunnel_spin_positive(void) { ext173_tunnel_calls[2]++; }
void ext173_tunnel_spin_negative(void) { ext173_tunnel_calls[3]++; }

void (*ext365_boss_net)(void *cmd);                 // zone190.cpp
}
