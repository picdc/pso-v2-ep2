// Phase 199 (docs/dc/319-fonds-marins.md) : les Fonds marins du GC (haut et bas), variantes 19 à 22 de la zone 0x12, étages 10
// et 11 du jeu libre de l'épisode 2.
//
//   - init et libération propres aux Fonds marins : archive gsl_seabed.gsl (objets de la jungle, portes de la phase 336, aquarium de
//     la Tour), sons de la Tour, fiches de combat de l'épisode II, lumière des zones GC 0x1C et 0x1D ;
//   - ennemis déjà portés dans la zone 0x12 : Delbiter, Recobox ; musique W_N.adx ; drapeaux « atteint » du GC (0x54, 0x55).
// Ailleurs : l'init de la phase 193 (et, sous elle, celles des phases précédentes).
// @flags -O4

extern "C" {

struct AE199 { void (*load)(void); void (*release)(void); };

extern unsigned long use_ultimate_maps;                  // 8C45C920
extern unsigned long difficulty;                         // 8C480EC0
extern long quest_floor_maps_active;                     // 8C527F44

int snd_load_se_bank_file(const char *name);             // 8C05FBD8
void snd_play_bgm(const char *name);                     // 8C100798
void snd_stop_bgm(void);                                 // 8C100894
void snd_stop_se_streams(void);                          // 8C100998
void area_load_shared_assets(void);                      // 8C122EC8
void area_release_shared_assets(void);                   // 8C122F18
void area_create_common_objects(void);                   // 8C122F68
void area_apply_light_params(void);                      // 8C013FC8
void lights_setup_from_params(const void *entry);        // 8C0142D8
void call_init_table(const AE199 *t, long bytes);        // 8C013620
void call_release_table(const AE199 *t, long bytes);     // 8C01364C
void gsl_open_archive(const char *name);                 // 8C1A863C
void gsl_close_archive(void);                            // 8C1A8708
void battle_param_load(void);                            // 8C179A10
void quest_flag_set_or_send(long n);                     // 8C177B24

long ext166_variant(void);
void ext193_area_init(void);
void ext193_area_release(void);
void ext175_battle_params(void);
void ext336_doors_load_assets(void);
void ext336_doors_release_assets(void);
void ext184_tank_load_assets(void);
void ext184_tank_release_assets(void);
extern const unsigned long *const ext152_light;
extern const AE199 ext163_object_assets[];               // objets de la jungle (zone de duel 2), finie par deux zéros

#define PAIR199(n) void n##_load_assets(void); void n##_release_assets(void);
PAIR199(ext184a_delbiter) PAIR199(ext184b_recobox) PAIR199(common199) PAIR199(probe199) PAIR199(lookat199)
// @sym 8C1083A0 common199_load_assets
// @sym 8C1083EC common199_release_assets
// @sym 8C059EB8 probe199_load_assets
// @sym 8C059EF8 probe199_release_assets
// @sym 8C0871E0 lookat199_load_assets
// @sym 8C087448 lookat199_release_assets

#define VAR_UPPER 19             // 19, 20 : haut ; 21, 22 : bas
#define VAR_LAST 22
#define VAR_UPPER_02 28          // haut, carte _02 (phase 339) : quêtes seulement
#define VAR_LOWER_02 29          // bas, carte _02 (phase 381) : quêtes seulement
#define FREE_EP2 3

#define ROW199(n) { n##_load_assets, n##_release_assets }
static const AE199 seabed_objects[] = {
    { ext336_doors_load_assets, ext336_doors_release_assets }, { ext184_tank_load_assets, ext184_tank_release_assets },
};
static const AE199 seabed_enemies[] = {
    ROW199(common199), ROW199(probe199), ROW199(ext184a_delbiter), ROW199(ext184b_recobox),
    ROW199(lookat199),
};

static long bytes_of(const AE199 *t) {
    long n = 0;
    while (t[n].load)
        n++;
    return n * sizeof(AE199);
}

static long seabed_on;

void ext199_area_init(void) {
    long v = ext166_variant();
    seabed_on = (v >= VAR_UPPER && v <= VAR_LAST) || v == VAR_UPPER_02 || v == VAR_LOWER_02;
    if (!seabed_on) {
        ext193_area_init();
        return;
    }
    snd_load_se_bank_file("se_tower.mlt");
    area_load_shared_assets();
    gsl_open_archive("gsl_seabed.gsl");
    call_init_table(ext163_object_assets, bytes_of(ext163_object_assets));
    call_init_table(seabed_objects, sizeof(seabed_objects));
    ext175_battle_params();                              // avant les ennemis, qui retiennent ou recopient leurs fiches
    call_init_table(seabed_enemies, sizeof(seabed_enemies));
    if (ext152_light)
        lights_setup_from_params(ext152_light + 34 * v + ((use_ultimate_maps || difficulty == 3) ? 17 : 0));
    else
        area_apply_light_params();
    area_create_common_objects();
    gsl_close_archive();
    if (quest_floor_maps_active == FREE_EP2)
        quest_flag_set_or_send(v < VAR_UPPER + 2 ? 0x54 : 0x55);
    snd_play_bgm("w_n.adx");                             // en quête aussi, comme au GC (phase 505, doc 651)
}

void ext199_area_release(void) {
    if (!seabed_on) {
        ext193_area_release();
        return;
    }
    seabed_on = 0;
    snd_stop_bgm();
    snd_stop_se_streams();
    call_release_table(seabed_enemies, sizeof(seabed_enemies));
    call_release_table(seabed_objects, sizeof(seabed_objects));
    call_release_table(ext163_object_assets, bytes_of(ext163_object_assets));
    area_release_shared_assets();
    battle_param_load();
}

}
