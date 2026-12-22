// Phase 307 (docs/dc/427-decors.md) : décors des cartes de l'épisode 2 (objets créés près de la caméra).
//
// Le jeu lit <carte>d.dat, avec le nom de la table des placements, à la zone et à la carte de l'étage. Cette table a 18 zones :
// pour la zone 0x12, il lisait plus loin. Ici le nom vient de la variante de carte ; les fichiers sont ceux du GC, triés par
// tools/dc/zone307.py. En Ultimate, les mêmes : le GC n'a pas d'autre fichier pour l'épisode 2.
// @flags -O4

extern "C" {
long scene_get_file_size(char *name);                    // 8C105118
void load_file(char *name, void *buf);                   // 8C1050C8
// @sym 8C105118 scene_get_file_size
// @sym 8C1050C8 load_file
extern void *map_d_dat_sets;                             // 8C47F840 : libéré par le jeu (map_d_dat_sets_release)
extern long map_d_dat_set_count;                         // 8C47F844
// @sym 8C47F840 map_d_dat_sets
// @sym 8C47F844 map_d_dat_set_count
extern char *ext307_names[];                             // zone307.py : un nom par variante, 0 : pas de décor
extern long ext307_variants;

#define ENTRY 0x44

long ext307_load(long variant) {
    char *name;
    long size;
    if (variant < 0 || variant >= ext307_variants)
        return 0;
    name = ext307_names[variant];
    if (name == 0)
        return 0;
    size = scene_get_file_size(name);
    if (size < ENTRY)
        return 0;
    map_d_dat_sets = new char[size];
    if (map_d_dat_sets == 0)
        return 0;
    map_d_dat_set_count = size / ENTRY;
    load_file(name, map_d_dat_sets);
    return 1;
}
}
