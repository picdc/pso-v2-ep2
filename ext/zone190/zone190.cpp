// Phase 190 (docs/dc/310-choix-episode.md) : choisir l'épisode 1 ou 2 hors ligne.
//
//   - quest_floor_maps_active = 3 : jeu libre de l'épisode 2 (1 défi, 2 quête Ep2, phase 148). Chaque étage vise alors la zone
//     0x12 et une variante de carte ; les numéros d'étage sont ceux du GC ;
//   - placements : table setdatae2.rel, à la place de SetDataTableOff.rel ;
//   - téléporteur principal : zones prêtes, sous leur nom ; musique et zone de butin par étage ;
//   - écran d'épisode : classe DC TAdNetModeSelect (cadre, fond, curseur), avec d'autres textes.
// En défi, en bataille et en épisode 1, les fonctions du jeu sont appelées telles quelles. En ligne (phase 196, doc 316) : partie
// créée par la ligne « Ver.2 Episode 2 » du comptoir (ext/zone196), mêmes fonctions par les mots de online_floor_change_init_table.
// @flags -O4 -cw_inline noauto

extern "C" {

struct MapVariation { long a, b; };
struct QuestFloorMap { long area, a, b; };
struct THeap;
struct DropHandlers { long f_0000, f_0004; void (*resolve)(long *area); };
// item_dll_file : le mot +0 est le début du code d'ItemDLL, la table de fonctions est au mot +4 (lu ainsi en 8C1642D2 ; phase 487, doc 633)
struct DropContext { void *code; DropHandlers *handlers; };
struct SetArea190;

extern long quest_floor_maps_active;                     // 8C527F44
extern QuestFloorMap quest_floor_maps[18];               // 8C4F2450
extern MapVariation map_variations[18];                  // 8C4F23C0
extern MapVariation floor_change_packet[16];             // 8C43B9F0 : variantes de la dernière commande 64
extern short next_enemy_entity_id;                       // 8C42D682
extern short next_object_entity_id;                      // 8C42D684
extern unsigned long map_object_state_count;             // 8C47F814
extern unsigned long map_enemy_state_count;              // 8C47F818
extern unsigned long map_object_sets_state_count;        // 8C4EC688
extern unsigned long map_enemy_sets_state_count;         // 8C4EC68C
extern unsigned long map_object_sets_entity_count;       // 8C4EC690
extern unsigned long map_enemy_sets_entity_count;        // 8C4EC694
extern unsigned long current_floor;                      // 8C45C904
extern unsigned long main_warp_unlocked;                 // 8C4F3660
extern char ***language_text;                            // 8C477C80
extern long city_main_warp_text_ids[10];                 // 8C2944B0
extern DropContext *item_drop_ctx;                       // 8C4EBD5C
extern long is_in_quest;
extern long set_data_count_8C47F860;                     // 8C47F860
extern long set_data_count;                              // 8C47F864
extern long challenge_mode;                              // 8C527F48 : commande 64
extern long battle_mode;                                 // 8C42D820 : commande 64
extern long *set_data_table;                             // 8C47F868
extern void *set_data_table_buffer;                      // 8C47F86C
extern long frontend_next_screen;                        // 8C334B78
extern long frontend_screen_request;                     // 8C4F3940
extern void *frontend_screen;                            // 8C4F3944
extern char title_choice_flag;                           // 8C4F3920
extern THeap *obj_heap;                                  // 8C4EA2E0
extern void *net_mode_texlist_current;                   // 8C480EA0
// @sym 8C527F44 quest_floor_maps_active
// @sym 8C4F2450 quest_floor_maps
// @sym 8C4F23C0 map_variations
// @sym 8C43B9F0 floor_change_packet
// @sym 8C42D682 next_enemy_entity_id
// @sym 8C42D684 next_object_entity_id
// @sym 8C47F814 map_object_state_count
// @sym 8C47F818 map_enemy_state_count
// @sym 8C4EC688 map_object_sets_state_count
// @sym 8C4EC68C map_enemy_sets_state_count
// @sym 8C4EC690 map_object_sets_entity_count
// @sym 8C4EC694 map_enemy_sets_entity_count
// @sym 8C45C904 current_floor
// @sym 8C4F3660 main_warp_unlocked
// @sym 8C477C80 language_text
// @sym 8C2944B0 city_main_warp_text_ids
// @sym 8C4EBD5C item_drop_ctx
// @sym 8C47F860 set_data_count_8C47F860
// @sym 8C47F864 set_data_count
// @sym 8C47F868 set_data_table
// @sym 8C47F86C set_data_table_buffer
// @sym 8C334B78 frontend_next_screen
// @sym 8C4F3940 frontend_screen_request
// @sym 8C4F3944 frontend_screen
// @sym 8C4F3920 title_choice_flag
// @sym 8C480EA0 net_mode_texlist_current
// @sym 8C527F48 challenge_mode
// @sym 8C42D820 battle_mode

long get_current_sequence(void);                         // 8C01C25C
long rand(void);                                         // 8C12BD28
void srand(unsigned long seed);                          // 8C12B3C8
long *load_rel_file_into(const char *name, void *buf);   // 8C105748
void challenge_mode_area_init(void);                     // 8C242D34
void set_data_table_load(void);                          // 8C09F2B8
void set_data_table_reload(void);                        // 8C09F3C4
void map_variations_randomize(void);                     // 8C1A9FC0
void quest_floor_maps_reset(void);                       // 8C1A9EF0
void quest_floor_handlers_reset(void);                   // 8C1738E4
void main_warp_unlock_from_story_flags(void);            // 8C1BE398
long quest_flag_get(long flag);                          // 8C177D48 : difficulté courante, -1 hors bornes
void quest_flag_set_or_send(long flag);                  // 8C177B24
void TObjCityMainWarp_open_prompt(void *w);              // 8C1BE564
long area_transition_get_kind(long *t);                  // 8C0E7A38
void item_drop_resolve_area(long *area);                 // 8C1642C4
void title_screen_load_assets(void);                     // 8C03F490
void frontend_screen_create_requested(void);             // 8C1CC4D4
void frontend_goto_difficulty(void);                     // 8C1CCA78
void frontend_goto_net_mode(void);                       // 8C1CCA60
void snd_play_bgm(const char *name);                     // 8C100798
void snd_stop_bgm(void);                                 // 8C100894
void *THeap_heap_alloc(THeap *h, unsigned long n);       // 8C122AC8
long load_object_set_file(long floor, long map, long set);   // 8C186734
long load_enemy_set_file(long floor, long map, long set);    // 8C1868E8
void map_object_sets_assign_ids(long floor);                 // 8C186A9C
void map_enemy_sets_assign_ids(long floor);                  // 8C186B5C
void map_load_all_object_set_files(void);                    // 8C186614
void map_load_all_enemy_set_files(void);                     // 8C1866A4
void set_events_load_all_areas(void);                        // 8C1870A8
long set_events_load_area_file(long floor, long map, long set);   // 8C1870E0
void map_object_sets_clear_flags(void);                      // 8C1868C4
void map_enemy_sets_clear_flags(void);                       // 8C186A78
// @sym 8C1868C4 map_object_sets_clear_flags
// @sym 8C186A78 map_enemy_sets_clear_flags
// @sym 8C186734 load_object_set_file
// @sym 8C1868E8 load_enemy_set_file
// @sym 8C186A9C map_object_sets_assign_ids
// @sym 8C186B5C map_enemy_sets_assign_ids
// @sym 8C186614 map_load_all_object_set_files
// @sym 8C1866A4 map_load_all_enemy_set_files
// @sym 8C1870A8 set_events_load_all_areas
// @sym 8C1870E0 set_events_load_area_file
// @sym 8C01C25C get_current_sequence
// @sym 8C12BD28 rand
// @sym 8C12B3C8 srand
// @sym 8C105748 load_rel_file_into
// @sym 8C242D34 challenge_mode_area_init
// @sym 8C09F2B8 set_data_table_load
// @sym 8C09F3C4 set_data_table_reload
// @sym 8C1A9FC0 map_variations_randomize
// @sym 8C1A9EF0 quest_floor_maps_reset
// @sym 8C1738E4 quest_floor_handlers_reset
// @sym 8C1BE398 main_warp_unlock_from_story_flags
// @sym 8C177D48 quest_flag_get
// @sym 8C177B24 quest_flag_set_or_send
// @sym 8C1BE564 TObjCityMainWarp_open_prompt
// @sym 8C0E7A38 area_transition_get_kind
// @sym 8C1642C4 item_drop_resolve_area
// @sym 8C03F490 title_screen_load_assets
// @sym 8C1CC4D4 frontend_screen_create_requested
// @sym 8C1CCA78 frontend_goto_difficulty
// @sym 8C1CCA60 frontend_goto_net_mode
// @sym 8C100798 snd_play_bgm
// @sym 8C100894 snd_stop_bgm

long ext166_variant(void);
void ext184_area_init(void);
void ext184_area_release(void);
const char *ext175_area_name(long area);

#define ZONE_EP2 0x12
#define FREE_EP2 3
#define OFFLINE 15                                       // séquence du jeu hors ligne
#define ONLINE 16                                        // séquence du jeu en ligne (phase 196)
#define READY 0x1FF                                      // lignes du téléporteur : étages 1 à 9
#define SCREEN_EPISODE 24

// étage -> première variante, nombre de cartes, nombre de jeux de placements, zone de butin (1 à 10). Cartes à 0 : zone absente
// (étage 0 : variante de la ville, zone 0 ; cartes à 0 : celle du jeu)
struct Floor190 { unsigned char first, maps, sets, drop; };
extern const Floor190 ext190_floors[18] = {
    { 0, 0, 0, 1 },
    { 9, 2, 1, 1 }, { 11, 2, 1, 2 }, { 13, 2, 1, 3 }, { 15, 2, 1, 4 },                        // Temple, Vaisseau
    { 3, 1, 3, 8 }, { 2, 1, 3, 5 }, { 4, 1, 3, 6 }, { 0, 2, 2, 7 }, { 5, 1, 3, 8 },           // CCA, Jungles, Montagne, Côte
    { 0, 0, 0, 9 }, { 0, 0, 0, 10 },                                                          // fonds marins : absents
    { 6, 1, 1, 9 }, { 0, 0, 0, 10 }, { 7, 1, 1, 3 },                                          // Gryphon, (Olga), Barba Ray
    { 0, 0, 0, 10 },                                                                          // 15 : le salon du jeu, aucune attaque possible
    { 8, 1, 1, 5 }, { 0, 0, 0, 10 },                                                          // Gol Dragon (étage 15 du GC)
};

long ext190_episode;                                     // 0 : épisode 1 ; 1 : épisode 2

// Phase 347 (docs/dc/546) : notre serveur marque la partie dans la case du salon (étage 15, jamais joué) et met un nombre au hasard
// (0 à 0x7FFF, comme rand) dans les autres. Toutes les consoles de la partie en tirent les mêmes cartes.
// Le 2 seul ne suffit pas : en épisode 1, un serveur tire le décor du salon de 0 à 9, et met 0 à côté (phase 464, docs/dc/605).
#define MARK_EP2 2
#define MARK_FORMAT 1
static long shared(void) {
    return get_current_sequence() == ONLINE && floor_change_packet[15].a == MARK_EP2 && floor_change_packet[15].b == MARK_FORMAT;
}

// Jeu libre de l'épisode 2 : table des étages et tirage des cartes
static void floors_apply(void) {
    long same = shared();
    for (long i = 0; i < 18; i++) {
        const Floor190 *f = &ext190_floors[i];
        const MapVariation *s = same && i < 15 ? &floor_change_packet[i] : 0;    // 16 et 17 : une seule carte
        long v = f->maps ? f->first + (((s ? s->a : rand()) * f->maps) >> 15) : 0;
        map_variations[i].a = v;
        map_variations[i].b = f->maps ? ((s ? s->b : rand()) * f->sets) >> 15 : 0;
        quest_floor_maps[i].area = f->maps && i ? ZONE_EP2 : 0;          // étage 0 : la ville (zone 0), une de ses variantes
        quest_floor_maps[i].a = v;
        quest_floor_maps[i].b = 0;
    }
    quest_floor_maps_active = FREE_EP2;
}

static void sets_load(void) {
    if (set_data_table_buffer == 0)
        return;
    set_data_table = load_rel_file_into("setdatae2.rel", set_data_table_buffer);
    set_data_count = set_data_table ? *set_data_table : 0;
    set_data_count_8C47F860 = set_data_count;
}

static long free_ep2(void) { return quest_floor_maps_active == FREE_EP2; }

// ---- débuts et fins de partie ---------------------------------------------------------------------------------
// Premier mot de la table d'initialisation hors ligne ; en ligne, rang 0 de online_floor_change_init_table, joué à l'entrée depuis
// le salon, après la copie des variantes du serveur : nos étages les remplacent (phase 196)
void ext190_game_begin(void) {
    long seq = get_current_sequence();
    challenge_mode_area_init();
    if (shared())                                        // l'invité n'a rien choisi : la marque le lui dit
        ext190_episode = 1;
    if (ext190_episode && (seq == OFFLINE || (seq == ONLINE && !challenge_mode && !battle_mode)))
        floors_apply();
}

void ext190_set_table_load(void) {
    set_data_table_load();
    if (free_ep2())
        sets_load();
}

void ext190_set_table_reload(void) {                     // en ligne : rang 2 de online_floor_change_init_table
    set_data_table_reload();
    if (free_ep2())
        sets_load();
}

void ext190_lobby_return(void) {                         // en ligne : retour au salon (8C115DB8)
    ext190_episode = 0;
    quest_floor_maps_reset();
}

// Le jeu ne charge d'avance que les placements des étages 0 à 15 ; en jeu libre d'épisode 2, les 18. Ils sont rangés dans l'ordre des
// étages : pas d'ajout après coup. Mêmes comptes que 8C186614 et 8C1866A4
void ext190_object_sets(void) {
    if (!free_ep2()) {
        map_load_all_object_set_files();
        return;
    }
    for (long i = 0; i < 18; i++)
        if (load_object_set_file(i, map_variations[i].a, map_variations[i].b))
            map_object_sets_assign_ids(i);
    map_object_sets_clear_flags();
    next_object_entity_id += map_object_sets_entity_count;
    map_object_state_count = map_object_sets_state_count;
}

void ext190_enemy_sets(void) {
    if (!free_ep2()) {
        map_load_all_enemy_set_files();
        return;
    }
    for (long i = 0; i < 18; i++)
        if (load_enemy_set_file(i, map_variations[i].a, map_variations[i].b))
            map_enemy_sets_assign_ids(i);
    map_enemy_sets_clear_flags();
    next_enemy_entity_id += map_enemy_sets_entity_count;
    map_enemy_state_count = map_enemy_sets_state_count;
}

void ext190_events(void) {
    set_events_load_all_areas();
    if (free_ep2())
        for (long i = 16; i < 18; i++)
            set_events_load_area_file(i, map_variations[i].a, map_variations[i].b);
}

// Phase 232 : points d'appel pour d'autres phases (quêtes du Labo, Objets), nuls par défaut.
//   ext190_quest_hook(1) au début d'une quête, ext190_quest_hook(0) à sa fin (avant le retour à l'épisode choisi) ;
//   ext190_prompt_name_hook(ligne 1..10) : nom de la ligne du téléporteur principal, ou 0 pour garder celui du jeu.
void (*ext190_quest_hook)(long begin);
const char *(*ext190_prompt_name_hook)(long line);

void ext190_quest_begin(void) {                          // une quête retrouve les étages et les placements de l'épisode 1
    if (ext190_quest_hook)
        ext190_quest_hook(1);
    if (free_ep2()) {
        quest_floor_maps_active = 0;
        set_data_table_reload();
        if (shared())                                    // les étages que la quête ne fixe pas : les mêmes chez tous
            srand(floor_change_packet[0].a);
        map_variations_randomize();
    }
    quest_floor_handlers_reset();
}

void ext190_quest_end(void) {                            // retour au jeu libre : l'épisode choisi est rétabli
    if (ext190_quest_hook)
        ext190_quest_hook(0);
    quest_floor_maps_active = 0;                         // sinon une quête Ep2 laissait ses étages (docs/18, lot 5)
    map_variations_randomize();
    if (ext190_episode) {
        floors_apply();
        sets_load();
    }
}

void ext190_title(void) {
    ext190_episode = 0;
    title_screen_load_assets();
}

// ---- zones ----------------------------------------------------------------------------------------------------
// En épisode 2, seul le sens du passage compte
long ext190_transition_kind(long *t) {
    if (free_ep2())
        return t[1] >= t[0];
    return area_transition_get_kind(t);
}

static long music_on;

void ext190_area_init(void) {
    ext184_area_init();
    music_on = 0;
    if (free_ep2() && (current_floor == 2 || current_floor == 4 || current_floor == 5))  // « atteint », comme les init de zone du GC
        quest_flag_set_or_send(current_floor == 2 ? 0x4B : current_floor == 4 ? 0x4E : 0x51);
    long v = ext166_variant();
    if (v >= 6 && v <= 8)                                // arènes : la leur
        return;
    // Phase 505 (doc 651) : en quête aussi, comme les init de zone du GC ; le script peut ensuite lancer la sienne. 23 à 26 : cartes _02
    // du Temple et du Vaisseau, qui ne servent qu'en quête
    music_on = 1;
    snd_play_bgm((v >= 9 && v <= 12) || v == 23 || v == 24   ? "r_n.adx"
                 : (v >= 13 && v <= 16) || v == 25 || v == 26 ? "s_n.adx"
                                                              : "jungle.adx");
}

void ext190_area_release(void) {
    if (music_on)
        snd_stop_bgm();
    music_on = 0;
    ext184_area_release();
}

void ext190_drop_area(long *area) {
    if (free_ep2() && area) {
        *area = ext190_floors[current_floor < 18 ? current_floor : 0].drop;
        item_drop_ctx->handlers->resolve(area);
        return;
    }
    item_drop_resolve_area(area);
}

// ---- téléporteur principal ------------------------------------------------------------------------------------
// Phase 195 (docs/dc/315-progression.md) : zones ouvertes selon les drapeaux du GC, lus pour la difficulté courante
// (docs/dc/315a-progression-etude.md). Bit = étage - 1. Temple Alpha toujours ; Temple Beta une fois atteint (0x4B) ; Vaisseau
// après Barba Ray (0x4C) ou son compte rendu (0x4D) ; Vaisseau Beta atteint (0x4E) ; Centre de contrôle et zones à pied (étages 5
// à 9) après Gol Dragon (0x4F) ou son compte rendu (0x50). Les comptes rendus (PNJ du Labo) ne sont pas encore portés.
static long flag(long n) { return quest_flag_get(n) > 0; }

unsigned long ext190_ep2_mask(void) {
    unsigned long m = 1;
    if (flag(0x4B))
        m |= 1 << 1;
    if (flag(0x4C) || flag(0x4D))
        m |= 1 << 2;
    if (flag(0x4E))
        m |= 1 << 3;
    if (flag(0x4F) || flag(0x50))
        m |= 0x1F << 4;
    return m & READY;
}

void ext190_warps_unlock(void) {
    if (free_ep2())
        main_warp_unlocked = ext190_ep2_mask();
    else
        main_warp_unlock_from_story_flags();
}

// Le jeu lit les noms dans language_text[11] : une copie de la table, le temps de l'appel
static char *warp_names[64];
static char **text_tables[16];

void ext190_open_prompt(void *w) {
    char ***real = language_text;
    long ep2 = free_ep2();
    if (ep2 || ext190_prompt_name_hook) {
        long i;
        for (i = 0; i < 16; i++)
            text_tables[i] = real[i];
        for (i = 0; i < 64; i++)
            warp_names[i] = real[11][i];
        for (i = 0; i < 10; i++) {
            const char *n = ext190_prompt_name_hook ? ext190_prompt_name_hook(i + 1) : 0;   // phase 232
            if (n == 0 && ep2)
                n = ext175_area_name(i + 1);
            if (n)
                warp_names[city_main_warp_text_ids[i] & 63] = (char *)n;
        }
        text_tables[11] = warp_names;
        language_text = text_tables;
        if (ep2)
            main_warp_unlocked = ext190_ep2_mask();      // phase 195 : les drapeaux ont pu changer depuis l'arrivée en ville
    }
    TObjCityMainWarp_open_prompt(w);
    language_text = real;
}

// Phase 365 (docs/dc/563-gol-dragon-a-deux.md) : actions des boss de l'épisode 2 en ligne. Leur code n'est en mémoire que dans leur arène ; le
// boss pose ext365_boss_net à sa création et l'ôte à la fin. Sans lui, 6x19 reste au jeu (Dark Falz).
void (*ext365_boss_net)(void *cmd);
void sub6x19_handler(void *cmd);                         // 8C1AD904
// @sym 8C1AD904 sub6x19_handler

void ext365_6x19(void *cmd) {
    if (ext365_boss_net)
        ext365_boss_net(cmd);
    else
        sub6x19_handler(cmd);
}

// Phase 364 (docs/dc/562-telepipe-ep2.md) : l'appareil de la ville nomme l'étage du Telepipe. TObjLuker_run_task calcule son texte par
// language_text[11][luker_menu_text_ids[étage]] ; il lit ici deux tables où ce « texte » est le numéro de l'étage, et la fonction trouve le nom.
extern const long luker_menu_text_ids[16];               // 8C292C38
void TWindowMenu_add_item_color(void *menu, const char *text, long a, long b, unsigned long color);   // 8C15712C
// @sym 8C292C38 luker_menu_text_ids
// @sym 8C15712C TWindowMenu_add_item_color
extern const long ext364_floors[18] = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 };
static const long *const luker_tables[12] = { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, ext364_floors };
extern const long *const *const ext364_text = luker_tables;

void ext364_add_floor(void *menu, long floor, long a, long b, unsigned long color) {
    const char *n = ext190_prompt_name_hook ? ext190_prompt_name_hook(floor) : 0;
    if (n == 0 && free_ep2())
        n = ext175_area_name(floor);
    if (n == 0)
        n = language_text[11][luker_menu_text_ids[floor & 15]];
    TWindowMenu_add_item_color(menu, n, a, b, color);
}

// Textes de l'écran, par langue : sous-titre, tête du cadre, épisode 1, épisode 2. tools/dc/episode466.py remplace la table, dans la copie de
// travail, par les textes du disque GC en cinq langues (phase 466, docs/dc/610).
extern unsigned long language;                           // 8C477C88
// @sym 8C477C88 language
static const char *const episode_text[][4] = {
    { "Select an episode.", "Please select an episode.", "Forest, Caves, Mines and Ruins", "VR areas and Gal Da Val Island" },
};

static const char *const *episode_texts(void) {
    unsigned long n = sizeof(episode_text) / sizeof(episode_text[0]);
    return episode_text[language < n ? language : n > 1];     // langue inconnue : anglais
}

// ---- écran « Episode Select » ---------------------------------------------------------------------------------
struct QuadTex { float x1, y1, x2, y2, u1, v1, u2, v2; };
struct Window190 { char _pad_0000[0x5C]; float height; };
struct Screen190 {                   // TAdNetModeSelect
    const char *name;
    char _pad_0004[0x18 - 0x04];
    const void *const *vt;           // +0x018
    char _pad_001C[0x20 - 0x1C];
    long leave_timer;                // +0x020
    long cursor, result;             // +0x024
    char _pad_002C[0x13C - 0x2C];
    unsigned char alpha;             // +0x13C
    char _pad_013D[0x151 - 0x13D];
    char decided;                    // +0x151
    Window190 *window;               // +0x154
};
void *TAdNetModeSelect_ctor(void *s);                    // 8C0EBABC
long net_mode_select_read_input(Screen190 *s);           // 8C0EBFC8
void net_mode_select_layout_cursor(Screen190 *s);        // 8C0EC32C
void net_mode_select_close_guide(Screen190 *s);          // 8C0EC4B0
void net_mode_select_draw_frame(Screen190 *s, char decided);   // 8C0EC4E8
void frontend_camera_set_default(void);                  // 8C1CCC10
void snd_play_se_at_pos(long id, void *pos, long a, long b);   // 8C05FF54
void guide_button_set_depth(float depth);                // 8C1B0898
void njColorBlendingMode(long target, long mode);        // 8C38D9F8
void njSetTexture(void *t);                              // 8C38F718
void njQuadTextureStart(long trans);                     // 8C397DF4
void njQuadTextureEnd(void);                             // 8C397E52
unsigned long text_get_max_line_width(const char *s);    // 8C04BC38
void draw_text_at_depth(float x, float y, const char *s, long color, float z);   // 8C04B5A0
extern char TAdNetModeSelect_dtor[], TObject_slot5[], TObject_slot6[];
extern float net_mode_msg_pos[2], net_mode_msg_size[2];  // 8C3143A0, 8C3143A8 : cadre du bas
// @sym 8C3143A0 net_mode_msg_pos
// @sym 8C3143A8 net_mode_msg_size
// @sym 8C0EBABC TAdNetModeSelect_ctor
// @sym 8C0EBF68 TAdNetModeSelect_dtor
// @sym 8C0111CC TObject_slot5
// @sym 8C033470 TObject_slot6
// @sym 8C0EBFC8 net_mode_select_read_input
// @sym 8C0EC32C net_mode_select_layout_cursor
// @sym 8C0EC4B0 net_mode_select_close_guide
// @sym 8C0EC4E8 net_mode_select_draw_frame
// @sym 8C1CCC10 frontend_camera_set_default
// @sym 8C05FF54 snd_play_se_at_pos
// @sym 8C1B0898 guide_button_set_depth
// @sym 8C38D9F8 njColorBlendingMode
// @sym 8C397DF4 njQuadTextureStart
// @sym 8C397E52 njQuadTextureEnd
// @sym 8C04BC38 text_get_max_line_width
// @sym 8C04B5A0 draw_text_at_depth

static void screen_run_task(Screen190 *s) {
    frontend_camera_set_default();
    if (s->decided == 0) {
        s->result = net_mode_select_read_input(s) & 3;
        if (s->result) {
            if (s->result & 1)
                s->result = 1;
            snd_play_se_at_pos(s->result == 1 ? 0x50001 : 0x50016, 0, 0, 0);
            s->decided = 1;
            net_mode_select_close_guide(s);
        }
    } else if (++s->leave_timer > 5) {
        if (s->result == 1) {
            ext190_episode = s->cursor;
            frontend_goto_difficulty();
        } else
            frontend_goto_net_mode();
    }
    net_mode_select_layout_cursor(s);
}

static void centered(const char *s, float y, float z) {
    draw_text_at_depth((640.0f - (float)text_get_max_line_width(s)) / 2.0f, y, s, -1, z);
}

static void screen_render(Screen190 *s) {
    float z = -1.0f;
    if (s->window) {
        z = -1.0f / (s->window->height + 0.1495f);
        guide_button_set_depth(z);
    }
    njColorBlendingMode(0, 8);
    njColorBlendingMode(1, 10);
    njSetTexture(net_mode_texlist_current);
    njQuadTextureStart(1);
    net_mode_select_draw_frame(s, s->decided);
    njQuadTextureEnd();
    njColorBlendingMode(0, 8);
    njColorBlendingMode(1, 6);
    centered("Episode 1", 184.0f, z);
    centered("Episode 2", 277.0f, z);
    if (s->decided == 0) {
        const char *const *t = episode_texts();
        centered(t[1], 375.0f, z);
        centered(t[2 + (s->cursor != 0)], 395.0f, z);
    }
}

static const void *const screen_vt[] = { 0, 0, TAdNetModeSelect_dtor, (void *)screen_run_task, (void *)screen_render,
                                         TObject_slot5, TObject_slot6 };

// Sous-titre du bandeau (TAdTitle, genre 1) : le nôtre jusqu'à la création de l'écran suivant
#define TITLE_TEXT language_text[18][1]
static char *title_text;

void ext190_screen_create(void) {
    if (title_text) {
        TITLE_TEXT = title_text;
        title_text = 0;
    }
    if (frontend_next_screen != SCREEN_EPISODE) {
        frontend_screen_create_requested();
        return;
    }
    Screen190 *s = (Screen190 *)THeap_heap_alloc(obj_heap, 0x158);
    if (s) {
        char keep = title_choice_flag;
        title_choice_flag = 1;                           // la musique du menu continue
        // Le GC n'a pas de cadre ici : le nôtre s'élargit si une ligne n'y tient pas (français, phase 466).
        const char *const *t = episode_texts();
        float x = net_mode_msg_pos[0], w = net_mode_msg_size[0], more = 0.0f;
        for (long i = 1; i < 4; i++) {
            float d = (float)text_get_max_line_width(t[i]) + 24.0f - w;
            if (d > more)
                more = d;
        }
        net_mode_msg_pos[0] = x - more / 2.0f;
        net_mode_msg_size[0] = w + more;
        TAdNetModeSelect_ctor(s);
        net_mode_msg_pos[0] = x;
        net_mode_msg_size[0] = w;
        title_choice_flag = keep;
        title_text = TITLE_TEXT;
        TITLE_TEXT = (char *)t[0];
        s->vt = screen_vt;
        s->cursor = ext190_episode;
    }
    frontend_screen = s;
}

void ext190_goto_episode(void) {
    frontend_next_screen = SCREEN_EPISODE;
    frontend_screen_request = 1;
}

}
