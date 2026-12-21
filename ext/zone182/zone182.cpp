// Phase 182 (docs/dc/296-vaisseau.md) : le Vaisseau du GC (Alpha et Beta), variantes 13 à 16 de la zone 0x12.
//
//   - init et libération propres au Vaisseau : archive gsl_space.gsl (fichiers DC), ses ennemis, ses sons, sa lumière ;
//   - objets communs : ceux de la zone de duel 1, qui a les mêmes caisses, rayons et portes ;
//   - porte 0x01C0, fiches de combat de l'épisode II et déplacement des sons : ceux de la phase 175 ;
//   - musique de quête n° 7 : s_n.adx le temps de la visite, r_n.adx ailleurs.
// Réécriture d'après le comportement lu dans PsoV3.dol ; aucun code GC n'est recopié.
// @flags -O4

extern "C" {

struct AE175 { void (*load)(void); void (*release)(void); };
struct SeWord175 { unsigned long at, old, now; };

extern const AE175 versus1_object_assets[];              // 8C2F8B48 : objets de la zone de duel 1, finie par deux zéros
extern unsigned long use_ultimate_maps;                  // 8C45C920
extern unsigned long difficulty;                         // 8C480EC0
extern const char *quest_bgm_7;                          // 8C336860 : quest_bgm_name_table[7]
// @sym 8C2F8B48 versus1_object_assets
// @sym 8C336860 quest_bgm_7

int snd_load_se_bank_file(const char *name);             // 8C05FBD8
void area_load_shared_assets(void);                      // 8C122EC8
void area_create_common_objects(void);                   // 8C122F68
void area_apply_light_params(void);                      // 8C013FC8
void lights_setup_from_params(const void *entry);        // 8C0142D8
void call_init_table(const AE175 *t, long bytes);        // 8C013620
void call_release_table(const AE175 *t, long bytes);     // 8C01364C
void gsl_open_archive(const char *name);                 // 8C1A863C
void gsl_close_archive(void);                            // 8C1A8708
void snd_stop_bgm(void);                                 // 8C100894
void snd_stop_se_streams(void);                          // 8C100998
void area_release_shared_assets(void);                   // 8C122F18
void battle_param_load(void);                            // 8C179A10

long ext166_variant(void);
void ext175_area_init(void);
void ext175_area_release(void);
void ext175_battle_params(void);
void ext175_se_words_set(const SeWord175 *w, long on);
void ext175_space_door_load_assets(void);
void ext175_door_release_assets(void);
extern const unsigned long *const ext152_light;
extern const char ext175_bgm_name[];
extern const SeWord175 ext182_se_words[];                // généré par tools/dc/zone182.py (repli : se182.cpp), fini par un zéro

#define VAR_ALPHA 13             // 13, 14 : Vaisseau Alpha ; 15, 16 : Vaisseau Beta
#define VAR_LAST 16
#define VAR_02 25                // 25, 26 : Vaisseau Alpha et Beta _02 (phase 233)

static const char space_bgm[] = "s_n.adx";

void trap1_load182(void);
void trap1_release182(void);
// @sym 8C141914 trap1_load182
// @sym 8C141958 trap1_release182
void trap2_load182(void);
void trap2_release182(void);
// @sym 8C14D180 trap2_load182
// @sym 8C14D1E8 trap2_release182
void heal_load182(void);
void heal_release182(void);
// @sym 8C1A03E4 heal_load182
// @sym 8C1A0428 heal_release182
void key_load182(void);
void key_release182(void);
// @sym 8C081CFC key_load182
// @sym 8C081D90 key_release182
void ceiling_load182(void);
void ceiling_release182(void);
// @sym 8C129E74 ceiling_load182
// @sym 8C129F30 ceiling_release182
void warpboss_load182(void);
void warpboss_release182(void);
// @sym 8C1E7C88 warpboss_load182
// @sym 8C1E7DD8 warpboss_release182
void common_load182(void);
void common_release182(void);
// @sym 8C1083A0 common_load182
// @sym 8C1083EC common_release182
void probe_load182(void);
void probe_release182(void);
// @sym 8C059EB8 probe_load182
// @sym 8C059EF8 probe_release182
void wolf_load182(void);
void wolf_release182(void);
// @sym 8C060B80 wolf_load182
// @sym 8C060CCC wolf_release182
void saver_load182(void);
void saver_release182(void);
// @sym 8C0BCD04 saver_load182
// @sym 8C0BCF50 saver_release182
void sorcerer_load182(void);
void sorcerer_release182(void);
// @sym 8C0C8DDC sorcerer_load182
// @sym 8C0C8F28 sorcerer_release182
void dubchik_load182(void);
void dubchik_release182(void);
// @sym 8C0CE0CC dubchik_load182
// @sym 8C0CE41C dubchik_release182
void gyaranzo_load182(void);
void gyaranzo_release182(void);
// @sym 8C108DEC gyaranzo_load182
// @sym 8C108FA0 gyaranzo_release182
void panarms_load182(void);
void panarms_release182(void);
// @sym 8C11AE04 panarms_load182
// @sym 8C11AE8C panarms_release182
void ctrl_load182(void);
void ctrl_release182(void);
// @sym 8C1A0E00 ctrl_load182
// @sym 8C1A0E44 ctrl_release182
void lookat_load182(void);
void lookat_release182(void);
// @sym 8C0871E0 lookat_load182
// @sym 8C087448 lookat_release182

static const AE175 space_objects[] = {
    { trap1_load182, trap1_release182 }, { trap2_load182, trap2_release182 }, { heal_load182, heal_release182 },
    { key_load182, key_release182 }, { ceiling_load182, ceiling_release182 },
    { warpboss_load182, warpboss_release182 },
    { ext175_space_door_load_assets, ext175_door_release_assets },
};
static const AE175 space_enemies[] = {
    { common_load182, common_release182 }, { probe_load182, probe_release182 }, { wolf_load182, wolf_release182 },
    { saver_load182, saver_release182 }, { sorcerer_load182, sorcerer_release182 },
    { dubchik_load182, dubchik_release182 }, { gyaranzo_load182, gyaranzo_release182 },
    { panarms_load182, panarms_release182 }, { ctrl_load182, ctrl_release182 }, { lookat_load182, lookat_release182 },
};

static long versus1_bytes(void) {
    long n = 0;
    while (versus1_object_assets[n].load)
        n++;
    return n * sizeof(AE175);
}

static long space_on;

void ext182_area_init(void) {
    long v = ext166_variant();
    space_on = (v >= VAR_ALPHA && v <= VAR_LAST) || v == VAR_02 || v == VAR_02 + 1;
    if (!space_on) {
        ext175_area_init();
        return;
    }
    quest_bgm_7 = space_bgm;
    snd_load_se_bank_file("se_space.mlt");
    ext175_se_words_set(ext182_se_words, 1);
    area_load_shared_assets();
    gsl_open_archive("gsl_space.gsl");
    call_init_table(versus1_object_assets, versus1_bytes());
    call_init_table(space_objects, sizeof(space_objects));
    ext175_battle_params();                              // avant les ennemis, qui retiennent ou recopient leurs fiches
    call_init_table(space_enemies, sizeof(space_enemies));
    if (ext152_light)
        lights_setup_from_params(ext152_light + 34 * v + ((use_ultimate_maps || difficulty == 3) ? 17 : 0));
    else
        area_apply_light_params();
    area_create_common_objects();
    gsl_close_archive();
}

void ext182_area_release(void) {
    if (!space_on) {
        ext175_area_release();
        return;
    }
    space_on = 0;
    snd_stop_bgm();
    snd_stop_se_streams();
    call_release_table(space_enemies, sizeof(space_enemies));
    call_release_table(space_objects, sizeof(space_objects));
    call_release_table(versus1_object_assets, versus1_bytes());
    area_release_shared_assets();
    battle_param_load();
    ext175_se_words_set(ext182_se_words, 0);
    quest_bgm_7 = ext175_bgm_name;
}

}
