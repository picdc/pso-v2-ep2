// @flags -O4 -cw_inline noauto
// Phase 216 (docs/dc/334-quetes-labo-1.md) : quêtes du Labo traduites du GC.
//
//   - opcode neuf F8BC get_player_room (L id, B r) : R[r] = étage courant, R[r+1] = salle du joueur (8C032A2C
//     player_find_room_id, -1 sans joueur). Entrée F8BC de la table 8C3235C8 (mots 8C3243A8 décodeur « L B » 8C16C928,
//     8C3243AC gestionnaire) ;
//   - garde des drapeaux de progression 0x42..0x63 (4 difficultés) : les quêtes du Labo en effacent au départ (0x4B, 0x4C,
//     0x4F, 0x58…), que lisent le téléporteur principal et la garde d'Olga (phases 190, 195). Instantané au début de la
//     quête ; à la fin, « ancien OU actuel » dans quest_flags ; pendant la quête, chaque sauvegarde de la fiche
//     (8C177E6C) écrit « instantané OU sauvé » dans la copie sauvée seulement (char_file_part2 + 0x44). Un seul mot : la
//     copie de 8C177E6C passe par le mot 8C177EBC de son pool (memcpy 8C12BB60), qu'on vise. La quête garde ses drapeaux
//     effacés ; la fiche garde la progression.
//   - ext216_quest_hook(begin) : début (1) et fin (0) de quête, appelé en premier par ext190 (phase 232,
//     ext190_quest_hook) ou par les relais de relais216.cpp (sans la 232) ; ext216_prompt_name(ligne 1..10) : noms Ep2
//     des lignes du téléporteur principal en quête Ep2 (232, ext190_prompt_name_hook).
// Hors ligne seulement : en ligne, 8C177E6C ne sauve rien (séquence 16) et aucune quête du comptoir ne démarre.
extern "C" {

extern unsigned char quest_flags[0x200];                 // 8C4EC1E0 : 4 difficultés de 0x80 octets
extern unsigned char *char_file_part2;                   // 8C4EC4E4 : drapeaux sauvés en +0x44
extern long is_in_quest;                                 // 8C4ED300
extern long *quest_registers;                            // 8C4EBF08
extern unsigned long current_floor;                      // 8C45C904
extern long quest_floor_maps_active;                     // 8C527F44
void *lib_memcpy(void *d, const void *s, unsigned long n);   // 8C12BB60, appelée par 8C177E6C quest_flags_save_to_char_file
long get_current_sequence(void);                         // 8C01C25C
long player_find_room_id(unsigned short id);             // 8C032A2C
const char *ext175_area_name(long area);
// @sym 8C4EC1E0 quest_flags
// @sym 8C4EC4E4 char_file_part2
// @sym 8C4ED300 is_in_quest
// @sym 8C4EBF08 quest_registers
// @sym 8C45C904 current_floor
// @sym 8C527F44 quest_floor_maps_active
// @sym 8C12BB60 lib_memcpy
// @sym 8C01C25C get_current_sequence
// @sym 8C032A2C player_find_room_id

#define ONLINE 16                // séquence du jeu en ligne (8C177E6C n'y sauve rien ; ext/progress155 y écrit la fiche)
#define FREE_EP2 3               // ext/zone190 : jeu libre de l'épisode 2 (il tourne en mode quête)
#define QUEST_EP2 2              // phase 148 : quête dont un étage vise la zone 0x12
#define FIRST 8                  // octet du drapeau 0x40 ; bit 0x80 >> (n & 7) (8C177C24)
#define BYTES 5                  // 0x40..0x67
#define SAVED 0x44               // drapeaux dans la fiche

static const unsigned char mask[BYTES] = { 0x3F, 0xFF, 0xFF, 0xFF, 0xF0 };   // 0x42..0x63
unsigned char ext216_snap[4 * BYTES];
long ext216_snap_on;

static void merge(unsigned char *f) {
    for (long d = 0; d < 4; d++)
        for (long i = 0; i < BYTES; i++)
            f[d * 0x80 + FIRST + i] |= ext216_snap[d * BYTES + i];
}

void ext216_quest_hook(long begin) {
    if (begin) {
        for (long d = 0; d < 4; d++)
            for (long i = 0; i < BYTES; i++)
                ext216_snap[d * BYTES + i] = quest_flags[d * 0x80 + FIRST + i] & mask[i];
        ext216_snap_on = 1;
    } else if (ext216_snap_on) {
        merge(quest_flags);
        ext216_snap_on = 0;
    }
}

// Mot 8C177EBC (pool de 8C177E6C) : la copie d'origine (quest_flags -> fiche), puis la progression d'avant la quête remise
// dans la copie sauvée. Hors d'une quête (jeu libre de l'Ep2 compris, mode 3) ou en ligne, rien de plus : un instantané
// laissé par une quête quittée sans fin ne touche ni la fiche d'un autre personnage, ni ce qu'écrit progress155.
void *ext216_save_copy(unsigned char *dst, const unsigned char *src, unsigned long n) {
    void *r = lib_memcpy(dst, src, n);
    if (ext216_snap_on && is_in_quest && quest_floor_maps_active != FREE_EP2 && char_file_part2
        && dst == char_file_part2 + SAVED && get_current_sequence() != ONLINE)
        merge(dst);
    return r;
}

void ext216_op_get_player_room(long id, unsigned char r) {
    long *R = quest_registers;
    R[r] = current_floor;
    R[(unsigned char)(r + 1)] = player_find_room_id((unsigned short)id);
}

// Phase 232 : noms des lignes 1..10 du téléporteur principal (zones Ep2) pendant une quête Ep2 ; 0 : noms du jeu.
const char *ext216_prompt_name(long line) {
    if (quest_floor_maps_active == QUEST_EP2 && line > 0 && line <= 10)
        return ext175_area_name(line);
    return 0;
}

}
