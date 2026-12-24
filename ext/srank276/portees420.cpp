// Phase 420 (docs/dc/530-armes-gc.md) : portées de visée du GC pour les armes portées. Au DC, la portée suit le groupe ;
// au GC, chaque genre a la sienne. Lignes ajoutées à la table de l'ItemPMT après les 148 (srank276.py, items176.py : aims).
// @flags -O4
// groupe, première et dernière variante, ligne : tools/dc/items176.py contrôle cette table.
static const unsigned char aims[][4] = {
    { 1, 8, 16, 0 }, { 2, 8, 17, 1 }, { 2, 18, 18, 13 }, { 3, 8, 11, 3 }, { 3, 12, 12, 16 }, { 3, 13, 13, 3 }, { 3, 14, 14, 16 },
    { 5, 8, 15, 5 }, { 5, 16, 16, 9 }, { 5, 17, 17, 5 }, { 5, 18, 18, 10 }, { 5, 19, 23, 5 }, { 5, 24, 24, 17 }, { 5, 25, 25, 10 },
    { 5, 26, 26, 5 }, { 6, 8, 8, 12 }, { 7, 8, 9, 4 }, { 7, 10, 10, 8 }, { 7, 11, 11, 4 }, { 7, 12, 12, 11 }, { 7, 13, 13, 15 },
    { 9, 8, 8, 14 }, { 11, 7, 7, 0 }, { 13, 3, 4, 7 }, { 13, 5, 5, 0 }, { 13, 6, 8, 7 }, { 14, 3, 4, 6 }, { 16, 7, 9, 2 },
};
enum { FIRST_ROW = 148, SPECIAL_ROW = 137, GAL_WIND_GROUP = 5, GAL_WIND = 25 };

struct Item420 {
    char _pad[0x18];
    void **vt;
    char _pad_1C[0x136 - 0x1C];
    unsigned char group, _137, variant;
};

// Ligne de la table des portées, ou -1 : celle du jeu
extern "C" long ext420_aim(void *p, long mode) {
    Item420 *w = (Item420 *)p;
    if (mode == 2 && w->group == GAL_WIND_GROUP && w->variant == GAL_WIND && ((long (*)(Item420 *))w->vt[2 + 33])(w))
        return SPECIAL_ROW;                                        // seule arme portée à portée spéciale au GC
    for (unsigned long i = 0; i < sizeof(aims) / sizeof(aims[0]); i++)
        if (aims[i][0] == w->group && aims[i][1] <= w->variant && w->variant <= aims[i][2])
            return FIRST_ROW + aims[i][3];
    return -1;
}
