// Phase 231 (docs/dc/351-morfos.md) : le Morfos (type 0xDE) dans les Fonds marins bas.
//
// La classe est dans ext/enemy231. Ici, seulement le chargement : après l'init de la phase 215 (Fonds marins, Dolmolm, Sinow Zoa, Deldepth),
// sur les cartes du bas (21, 22, 29), les seules où le jeu libre du GC place des Morfos ; libération avant la leur.
// Phase 447 (doc 614) : q087, q235, q494 et q502 en placent aussi en haut. Sans modèle, la création rend 0 sans rien dire. En quête, on
// charge donc le Morfos dès qu'un placement de l'étage l'emploie (règle de la phase 381, ext/zone167).
// @flags -O4

extern "C" {

void ext231_morfos_load_assets(void);
void ext231_morfos_release_assets(void);
void ext215_area_init(void);
void ext215_area_release(void);
long ext166_variant(void);
long ext167_quest_uses(unsigned long type);              // phase 447 : l'étage de la quête place-t-il cette espèce ?

#define VAR_FIRST 21                                     // Fonds marins bas : variantes 21 et 22 (phase 199)
#define VAR_LAST 22
#define VAR_LOWER_02 29                                  // bas, carte _02 (phase 381)

static long morfos_on;

void ext231_area_init(void) {
    long v = ext166_variant();
    ext215_area_init();
    morfos_on = (v >= VAR_FIRST && v <= VAR_LAST) || v == VAR_LOWER_02 || ext167_quest_uses(0xDE);
    if (morfos_on)
        ext231_morfos_load_assets();
}

void ext231_area_release(void) {
    if (morfos_on) {
        ext231_morfos_release_assets();
        morfos_on = 0;
    }
    ext215_area_release();
}

}
