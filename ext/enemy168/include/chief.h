// Phase 366b (docs/dc/564 §8) : quelle console mène un boss en ligne. Même fichier dans les lots de chaque boss (essayé).
// Le jeu désigne le chef de la partie s'il est à l'étage. S'il revient en plein combat, son boss est neuf : le suivre soignerait celui
// des autres. Ici, celui qui mène garde son rôle tant qu'il est dans l'arène ; le jeu ne choisit que s'il n'y a personne.
// À inclure après get_player_by_id, dans extern "C".
#ifndef CHIEF_H
#define CHIEF_H

extern long local_slot;                                   // 8C428D48
extern long current_floor;                                // 8C45C904
long is_online_game(void);                                // 8C05BE44
long boss_is_floor_leader(void);                          // 8C05BE74

static long chief_slot;                                   // -1 : pas encore connu

static long chief_here(long id) {                         // en ligne, un joueur en ville garde sa place dans la liste
    char *p = (char *)get_player_by_id(id);
    return p && *(long *)(p + 0x37C) == current_floor;
}
// À appeler à chaque image, hors de la démo d'entrée : le rôle se prend dès que l'ancien chef sort.
static long leads(void) {
    if (!is_online_game())
        return 1;
    if (chief_slot < 0 || !chief_here(chief_slot))
        chief_slot = boss_is_floor_leader() ? local_slot : -1;
    return chief_slot == local_slot;
}
// Pendant la démo d'entrée : sans prendre le rôle, un autre mène peut-être déjà.
static long chief_free(void) {
    return !is_online_game() || ((chief_slot < 0 || !chief_here(chief_slot)) && boss_is_floor_leader());
}
// Paquet reçu : faux s'il faut l'ignorer (deux chefs à la fois : le plus petit numéro reste).
static long chief_heard(long from) {
    if (chief_slot == local_slot && from > local_slot)
        return 0;
    chief_slot = from;
    return 1;
}

#endif
