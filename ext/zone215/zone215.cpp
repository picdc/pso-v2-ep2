// @flags -O4
// Phase 215 (docs/dc/333-fonds-marins-ennemis.md) : Sinow Zoa / Zele (0xE0, phase 213) et Deldepth (0xDB, phase 214) dans les
// Fonds marins (variantes 19 à 22 de la zone 0x12, étages 10 et 11 du jeu libre de l'épisode 2).
//
//   - leur code est un module (ZONE215_CODE.BIN, mécanisme de la phase 192) : chargé à l'entrée des Fonds marins, libéré à la
//     sortie, après la destruction des objets et la libération des modèles ; ailleurs, les relais rendent 0 ;
//   - leurs modèles ne sont chargés qu'aux Fonds marins : zone213_zoa.bml aux deux étages, zone214_deld.bml en haut seulement
//     (variantes 19 et 20 : le bas n'a pas de Deldepth au GC, vérifié par tools/dc/zone215.py) ;
//   - 0xE0 est l'Epsilon dans la Tour (variante 17) et Sinow Zoa aux Fonds marins : la table de création, commune à la zone,
//     vise ext215_e0_create, qui choisit par la variante courante (comme ext184_flower_create pour 0x61).
// Enfants réservés : la colonne de la table (4, pour l'Epsilon) ne sert pas aux Fonds marins. Le jeu libre réserve d'après
// enemy_create_tables[étage] (10 et 11 : pas de 0xE0) et la fiche porte 0 (tools/dc/zone215.py) ; les quêtes de la Tour
// portent 4 dans la fiche (zone154.children).
extern "C" {

long ext166_variant(void);
long ext192_load(const char *name);
void ext192_unload(void);
void ext230_area_init(void);
void ext230_area_release(void);
void *ext184c_epsilon_create(void *rec);

// module ZONE215_CODE (relais de tools/dc/extension.py : rendent 0 sans le module)
void *ext213_zoa_create(void *rec);
void ext213_zoa_load_assets(void);
void ext213_zoa_release_assets(void);
void *ext214_deldepth_create(void *rec);
void ext214_deldepth_load_assets(void);
void ext214_deldepth_release_assets(void);

#define VAR_UPPER 19             // 19, 20 : haut ; 21, 22 : bas
#define VAR_LOWER 21
#define VAR_LAST 22
#define VAR_UPPER_02 28          // haut, carte _02 (phase 339)
#define VAR_LOWER_02 29          // bas, carte _02 (phase 381)

static long in_seabed(void) {
    long v = ext166_variant();
    return (v >= VAR_UPPER && v <= VAR_LAST) || v == VAR_UPPER_02 || v == VAR_LOWER_02;
}

void *ext215_e0_create(void *rec) {
    return in_seabed() ? ext213_zoa_create(rec) : ext184c_epsilon_create(rec);
}

long ext215_on;                                          // 1 entre l'init et la libération des Fonds marins
long ext215_deld;                                        // 1 si le modèle de Deldepth est chargé (haut, et bas carte _02 : q497 à q500 en ont, et elle est plus légère)

void ext215_area_init(void) {
    ext215_on = in_seabed();
    ext215_deld = ext215_on && (ext166_variant() < VAR_LOWER || ext166_variant() == VAR_UPPER_02 || ext166_variant() == VAR_LOWER_02);
    if (ext215_on)
        ext192_load("ZONE215_CODE.BIN");
    ext230_area_init();                                  // phase 230 (Dolmolm), qui appelle la 199 (son, GSL, objets, Delbiter, Recobox)
    if (ext215_on) {
        ext213_zoa_load_assets();
        if (ext215_deld)
            ext214_deldepth_load_assets();
    }
}

void ext215_area_release(void) {
    if (ext215_deld)
        ext214_deldepth_release_assets();
    if (ext215_on)
        ext213_zoa_release_assets();
    ext230_area_release();
    if (ext215_on)
        ext192_unload();
    ext215_on = ext215_deld = 0;
}

}
