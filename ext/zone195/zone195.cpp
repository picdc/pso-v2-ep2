// @flags -O4
// Phase 195 (docs/dc/315-progression.md) : garde de l'arène d'Olga Flow. La fin de la Côte (étage 9) mène à l'étage 0xD (phase
// 193). Comme le GC, elle ne s'ouvre qu'après Gal Gryphon (drapeau 0x52, difficulté courante) ; avant, elle ramène au Centre de
// contrôle (étage 5). Slot do_warp (+0x54) des vtables de TObjAreaWarp (8C2705E0, mot 8C270634) et de TObjAreaWarpForest
// (8C270588, mot 8C2705DC ; c'est elle qu'emploient les zones de la jungle, Côte comprise).
extern "C" {

struct Warp195 { char _pad[0xF0]; long area; };          // +0xF0 étage visé (preuve TObjAreaWarpEnding.cpp, WarpObj)
void TObjAreaWarp_do_warp(Warp195 *o, void *player);     // 8C0895A4
void TObjAreaWarpForest_do_warp(Warp195 *o, void *player); // 8C089904
long quest_flag_get(long flag);                          // 8C177D48
extern unsigned long quest_floor_maps_active;            // 8C527F44
// @sym 8C0895A4 TObjAreaWarp_do_warp
// @sym 8C089904 TObjAreaWarpForest_do_warp
// @sym 8C177D48 quest_flag_get
// @sym 8C527F44 quest_floor_maps_active

#define FREE_EP2 3                                       // ext/zone190 : jeu libre de l'épisode 2
#define OLGA 0x0D
#define CCA 5

static void guard(Warp195 *o) {
    if (quest_floor_maps_active == FREE_EP2 && o->area == OLGA && quest_flag_get(0x52) <= 0)
        o->area = CCA;
}

void ext195_do_warp(Warp195 *o, void *player) {
    guard(o);
    TObjAreaWarp_do_warp(o, player);
}

void ext195_do_warp_forest(Warp195 *o, void *player) {
    guard(o);
    TObjAreaWarpForest_do_warp(o, player);
}

}
