// @flags -O4
// Phase 194 (docs/dc/314-labo.md) : le Labo du GC (carte map_labo00_00) est la variante 1 de la ville (zone 0). Le jeu libre
// de l'épisode 2 la choisit pour l'étage 0 (ext190_floors[0], copie faite par tools/dc/zone194.py) ; ailleurs, variante 0 : la
// ville du jeu. Les tables map_variations_normal et _ultimate (entrée 0) visent ces paires, à deux cartes au lieu d'une.
extern "C" {

extern const char map_city_pvm[];                         // 8C32FF48 "map_city00"
extern const char map_city_base[];                        // 8C32FF53 "map_city00_00"
extern const char map_acity_pvm[];                        // 8C330420 "map_acity00" (Ultimate)
extern const char map_acity_base[];                       // 8C33042C "map_acity00_00"
// @sym 8C32FF48 map_city_pvm
// @sym 8C32FF53 map_city_base
// @sym 8C330420 map_acity_pvm
// @sym 8C33042C map_acity_base

static const char labo_pvm[] = "map_labo00";
static const char labo_base[] = "map_labo00_00";
extern const char *const ext194_city_pairs[4] = { map_city_pvm, map_city_base, labo_pvm, labo_base };
extern const char *const ext194_city_pairs_ult[4] = { map_acity_pvm, map_acity_base, labo_pvm, labo_base };

// 8C0206C4 TObjPlayer_reset_spawn_position : hors ligne, un personnage sans le drapeau 11 (entretien du Principal) est posé
// en (0, 0, -2015), dans le bureau de la ville. Le Labo n'a rien là : le joueur tombe et revient en (0, 0, 0). Les quatre appels
// du test passent par un seul mot de la réserve (8C0208B0) : au Labo, le drapeau vaut 1 et le joueur prend un départ du Labo.
long quest_flag_get_for_difficulty(long diff, long flag);  // 8C177DDC
extern long current_floor, current_map_variation;
// @sym 8C177DDC quest_flag_get_for_difficulty
// @sym 8C45C904 current_floor
// @sym 8C45C908 current_map_variation

long ext194_intro_flag(long diff, long flag) {
    if (current_floor == 0 && current_map_variation == 1)
        return 1;
    return quest_flag_get_for_difficulty(diff, flag);
}


// Le code de la ville suppose sa géométrie à trois endroits (docs/dc/314a-labo-etude.md §5). area_city_init (8C122D80) construit
// TObjCityAirCar_Ctrl par un mot de sa réserve (8C122E5C) : notre fonction passe par là à chaque entrée en ville, choisit les
// points de retour de la variante et, au Labo, remplace les voitures volantes par un TObject vide (même bloc de 0x7C octets).
// Points de retour : mort (8C0215A4, au lieu de 8C2F2FE4 l'infirmerie de la ville) et télépipe (8C0B4E58 / 8C0B4E54, au lieu de
// 8C290AD8 / 8C290B08). Au Labo : 40 unités devant l'infirmière ((-12, 0, -215), angle 0x2500) et 20 unités devant les quatre
// TObjLuker (salle 30, origine (100, 0, -70)), dans leur direction.
struct V194 { float x, y, z; };
extern V194 city_return_point;                           // 8C2F2FE4 TObjPlayer_reset_vector_table[0]
extern V194 town_spawn_points[4];                        // 8C290AD8
extern long town_spawn_angles[4];                        // 8C290B08
void *TObjCityAirCar_Ctrl_ctor(void *self, void *parent); // 8C1C1328
void *TObject_ctor(void *self, void *parent);            // 8C0330E4
// @sym 8C2F2FE4 city_return_point
// @sym 8C290AD8 town_spawn_points
// @sym 8C290B08 town_spawn_angles
// @sym 8C1C1328 TObjCityAirCar_Ctrl_ctor
// @sym 8C0330E4 TObject_ctor

static const V194 labo_return = { 19.5f, 0.0f, -190.4f };
static const V194 labo_pipes[4] = { { 255.9f, -30.0f, -205.9f }, { 285.9f, -30.0f, -205.9f },
                                    { 311.5f, -30.0f, -207.3f }, { 341.5f, -30.0f, -177.3f } };
static const long labo_pipe_angles[4] = { 0xE000, 0xE000, 0xD000, 0xD000 };
V194 ext194_return_point;
V194 ext194_pipe_points[4];
long ext194_pipe_angles[4];

// Phase 337 (docs/dc/497-guichet-labo.md) : vues des comptoirs. TCameraTalkView_run_task (8C0A4CC8) lit l'œil et la cible dans une
// table (8C290628) calée sur la ville. Le GC en a une deuxième pour le Labo (80222DA4 : lignes 10 à 16 de 80437480).
struct View194 { V194 eye, target; };
#define VIEWS 10                 // vues demandées par le jeu : 0 à 9 (7 à 9 : bureau du Principal)
#define COUNTERS 7               // 0 armes, 1 objets, 2 protections, 3 tekker, 4 banque, 5 guilde, 6 soins
extern View194 talk_views[VIEWS];                        // 8C290628 camera_talk_view_preset_table
// @sym 8C290628 talk_views
extern const View194 ext337_labo_views[COUNTERS] = {
    { { -158.8f, 13.5f, -125.4f }, { -189.3f, 19.8f, -150.5f } },
    { { -144.6f, 13.0f, -187.0f }, { -170.4f, 19.9f, -214.1f } },
    { { -93.0f, 14.6f, -197.7f }, { -99.8f, 20.0f, -236.8f } },
    { { -91.5f, 13.1f, -110.0f }, { -62.0f, 20.0f, -110.0f } },
    { { -122.0f, 12.7f, -73.8f }, { -164.3f, 21.9f, -26.6f } },
    { { -1.0f, 13.0f, 209.9f }, { -56.0f, 20.0f, 202.8f } },
    { { -0.58f, 12.0f, -210.3f }, { -32.26f, 16.64f, -221.77f } }
};
View194 ext337_talk_views[VIEWS];

void *ext194_air_cars(void *self, void *parent) {
    int labo = current_map_variation == 1;
    for (int v = 0; v < VIEWS; v++)
        ext337_talk_views[v] = labo && v < COUNTERS ? ext337_labo_views[v] : talk_views[v];
    ext194_return_point = labo ? labo_return : city_return_point;
    for (int i = 0; i < 4; i++) {
        ext194_pipe_points[i] = labo ? labo_pipes[i] : town_spawn_points[i];
        ext194_pipe_angles[i] = labo ? labo_pipe_angles[i] : town_spawn_angles[i];
    }
    return labo ? TObject_ctor(self, parent) : TObjCityAirCar_Ctrl_ctor(self, parent);
}

// area_city_init appelle bgm_col_ctrl_create (8C1AA55C) par un mot de sa réserve (8C122E4C) : 12 zones de musique posées aux
// places de la ville (bgm_col_places 8C294358). Au Labo, on les crée de rayon nul : aucune ne se déclenche, et le contrôleur
// joue la musique de la ville quand rien ne joue.
struct Bgm194 { float x, y, z, range; long bgm; };
extern Bgm194 bgm_col_places[12];                        // 8C294358
void bgm_col_ctrl_create(void);                          // 8C1AA55C
// @sym 8C294358 bgm_col_places
// @sym 8C1AA55C bgm_col_ctrl_create

void ext194_bgm_cols(void) {
    float r[12];
    int labo = current_map_variation == 1;
    for (int i = 0; labo && i < 12; i++) {
        r[i] = bgm_col_places[i].range;
        bgm_col_places[i].range = 0.0f;
    }
    bgm_col_ctrl_create();
    for (int i = 0; labo && i < 12; i++)
        bgm_col_places[i].range = r[i];
}

// Phase 490 (docs/dc/636-dialogues-labo.md) : script de zone du Labo. quest_data_create_for_area (8C173658) crée le script de la zone par
// un mot de sa réserve (8C173790). Au Labo, le nom map_city_<on|off>_<langue>.bin devient map_labo_off_<langue>.bin : le script du
// GC, traduit par tools/dc/zone194.py (au GC, les fichiers « on » et « off » sont les mêmes). Les autres zones gardent leur nom.
// Elly n'est là qu'après Gol Dragon (drapeau 0x4F) : au GC, un déclencheur 0x2BA la crée (vague 1) ; ici, elle est toujours créée, et
// le jeu l'affiche si le registre 9 de ce script n'est pas nul (param2 = 1009). Le script y met lui-même ce drapeau (étiquette 500).
#define GOL_DRAGON_DEAD 0x4F
#define REG_ELLY 9
extern void *quest_data_slot1;                           // 8C4EC024
void *quest_data_ctor(void *self, void *parent, const char *name, long slot);   // 8C173104
void quest_set_register(void *q, long reg, long value);  // 8C173850
extern long difficulty;                                  // 8C480EC0
// @sym 8C4EC024 quest_data_slot1
// @sym 8C173104 quest_data_ctor
// @sym 8C173850 quest_set_register
// @sym 8C480EC0 difficulty

static char labo_script[] = "map_labo_off_e.bin";
#define LANGUAGE_AT 13

void *ext490_zone_script(void *self, void *parent, const char *name, long slot) {
    if (current_map_variation != 1 || name[4] != 'c' || name[5] != 'i')      // « map_city… »
        return quest_data_ctor(self, parent, name, slot);
    long n = 0;
    while (name[n] != '.')
        n++;
    labo_script[LANGUAGE_AT] = name[n - 1];
    void *q = quest_data_ctor(self, parent, labo_script, slot);
    quest_set_register(quest_data_slot1, REG_ELLY, quest_flag_get_for_difficulty(difficulty, GOL_DRAGON_DEAD) > 0);
    return q;
}
}
