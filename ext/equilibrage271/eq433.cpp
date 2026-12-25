// @unit eq433
// @flags -O4
// Phase 433 (docs/dc/553-rayon-techniques.md) : règles GC 39 et 42, portée de Deband, Shifta, Resta et Anti. Hors ligne seulement.
//
//   39 : rayon de 60 à tous les niveaux (GC 804CC5BC, lignes 10, 13, 15, 16 ; Ver.2 : jusqu'à 476 ou 420 au niveau 30),
//        x (1 + gains de l'arme et du bouclier), comme GC 8022D45C.
//   42 : bonus de classe x 2 (GC 804C4EA0), avec la règle 39 seulement.
//   Le curseur de visée choisit les cibles d'un joueur (ext273_lockon_configure) ; le rayon de la technique (+0x80) sert aux
//   lancers sans liste de cibles et à sa sphère de contact : les init_params des quatre techniques passent par ici.
#include "include/regles.h"

struct Object433 {
    char _pad_0000[0x20];
    unsigned short id;               // +0x20
};
struct Tech433 {
    char _pad_0000[0x20];
    Object433 *owner;                // +0x20
    char _pad_0024[0x80 - 0x24];
    float scope;                     // +0x80
};
extern "C" {
long is_sequence_online(void);
signed char TObjPlayer_get_class(Object433 *p);          // 8C02C320
Object433 *get_player_by_id(long id);                    // 8C021EF8
float ext183_gain(Object433 *p, long tech);              // ext/items176/merge183.cpp
float ext273_weapon_gain(Object433 *p, long tech);       // eq273.cpp
void TTecResta_init_params(Tech433 *t);                  // 8C0B99C0
void TTecDeband_init_params(Tech433 *t);                 // 8C0B0AC8
void TTecSifta_init_params(Tech433 *t);                  // 8C0BAEFC
float ext433_radius(Object433 *p, long tech);
void ext433_scope(Tech433 *t, long tech);
}
// @sym 8C02C320 TObjPlayer_get_class
// @sym 8C021EF8 get_player_by_id

// Bits : 1 Deband et Shifta, 2 Resta et Anti, 4 Megid (perçant : règle 41).
static const unsigned char class_bonus[12] = { 0, 0, 0, 0, 0, 0, 3, 0, 6, 0, 1, 0 };   // 6 FOmarl, 8 FOnewearl, 10 FOmar

extern "C" long ext433_class_bonus(Object433 *p, long tech) {
    long c;
    if (!p || p->id >= 4 || get_player_by_id(p->id) != p)
        return 0;
    c = TObjPlayer_get_class(p);
    if (c < 0 || c >= 12)
        return 0;
    return (class_bonus[c] & (tech == 18 ? 4 : tech >= 15 ? 2 : 1)) != 0;
}

// Portée d'une entrée du curseur. range : celle du jeu, back comprise ; gain : arme et bouclier.
extern "C" float ext433_range(Object433 *p, long tech, float range, float back, float gain) {
    if (regle(39) && !is_sequence_online())
        return back + ext433_radius(p, tech);
    return range + (range - back) * gain;
}

extern "C" void ext433_resta_init(Tech433 *t) {
    TTecResta_init_params(t);
    ext433_scope(t, 15);
}
extern "C" void ext433_deband_init(Tech433 *t) {
    TTecDeband_init_params(t);
    ext433_scope(t, 10);
}
extern "C" void ext433_shifta_init(Tech433 *t) {
    TTecSifta_init_params(t);
    ext433_scope(t, 13);
}
extern "C" void ext433_anti_init(Tech433 *t) {           // 8C0ACC90 est vide
    ext433_scope(t, 16);
}

extern "C" void ext433_scope(Tech433 *t, long tech) {
    if (regle(39) && !is_sequence_online())
        t->scope = ext433_radius(t->owner, tech);
}

extern "C" float ext433_radius(Object433 *p, long tech) {
    float g = 1.0f + ext183_gain(p, tech) + ext273_weapon_gain(p, tech);
    if (regle(42) && ext433_class_bonus(p, tech))
        g += 1.0f;
    return 60.0f * g;
}
