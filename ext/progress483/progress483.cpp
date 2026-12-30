// Phase 483 (docs/dc/629-chaines-en-ligne.md) : tous les drapeaux de quête posés en ligne vont dans la fiche sauvée.
//
// Reprend la phase 155 (ext/progress155, docs/dc/257) et l'étend (option B du doc 628 §3) :
//   - pose : entrée 0x75 de la table des sous-commandes (mot 8C2F91F0, 8C1A75E4 sub6x75_handler), comme la 155. Après le
//     gestionnaire d'origine, une pose faite par CE client (dispatching_local_subcommand), en ligne, hors défi et hors
//     bataille, est recopiée dans char_file_part2 + 0x44 pour la difficulté de la partie. Tous les drapeaux, plus la
//     liste des 19 : les fins de quête (Gouvernement 0x1F5.., 0x213..) gardées sur la VMU. Équivalent hors ligne des
//     boss (0x17 -> 0x18, 0x20 -> 0x21, 0x2A -> 0x30) comme la 155.
//   - effacement : les scripts effacent par 8C177CB0 quest_flag_clear, appelée par les opcodes 0x14 gclear, 0x15 grev et
//     0x16 glet (un mot de pool chacun : 8C16CF2C, 8C16CF5C, 8C16CF94). Le DC n'envoie rien pour un effacement (newserv,
//     QuestScript.cc) : le serveur ne le voyait pas, et son chargement automatique (en OU) le reposait. En ligne, hors défi et
//     hors bataille, notre fonction envoie donc la 6x75 « efface » (action 1, comme le BB) : le jeu la rejoue ici (efface en
//     mémoire, puis notre gestionnaire efface le bit de la fiche sauvée), le serveur efface sa fiche, les autres consoles
//     l'effacent comme le fait leur propre script. Sauf sous 0x64 : la progression du jeu (zones, boss, Dark Falz, Ep2
//     0x42..0x63 que les quêtes du Labo effacent au départ, ext/zone216) reste effacée en mémoire seulement, comme à l'origine,
//     et n'est jamais effacée de la fiche ; au retour au salon, le jeu la recharge depuis la fiche.
// Hors ligne, rien ne change : le jeu sauve quest_flags entier (8C177E6C) et n'envoie pas de 6x75.
// @flags -O4

struct Sub6x75 {                 // G_UpdateQuestFlag_DC_PC_6x75 (send_quest_flag_6x75 8C1A7614)
    unsigned char subcommand;    // 0x75
    unsigned char size;          // 2
    unsigned short unused;
    unsigned short flag;         // +4
    unsigned short action;       // +6 : 0 pose, 1 efface
};

extern "C" {
void sub6x75_handler(Sub6x75 *cmd);     // 8C1A75E4
void quest_flag_clear(long flag);       // 8C177CB0
void send_quest_flag_6x75(long flag, long value);  // 8C1A7614
long get_current_sequence(void);        // 8C01C25C
long is_battle_mode(void);              // 8C02B2A4
extern long challenge_mode_ctrl;        // 8C527F40
extern long difficulty;                 // 8C480EC0
extern unsigned char *char_file_part2;  // 8C4EC4E4
extern long dispatching_local_subcommand;   // 8C4732C8
}
// @sym 8C1A75E4 sub6x75_handler
// @sym 8C177CB0 quest_flag_clear
// @sym 8C1A7614 send_quest_flag_6x75
// @sym 8C01C25C get_current_sequence
// @sym 8C02B2A4 is_battle_mode
// @sym 8C527F40 challenge_mode_ctrl
// @sym 8C480EC0 difficulty
// @sym 8C4EC4E4 char_file_part2
// @sym 8C4732C8 dispatching_local_subcommand

#define ONLINE 16                // séquence du jeu en ligne
#define KEEP_BELOW 0x64          // progression du jeu : jamais effacée de la fiche

// Équivalent hors ligne (téléporteur principal 8C1BE398, règles des quêtes hors ligne 8C22F250), comme la 155.
extern "C" long ext483_offline_flag(long f) {
    if (f == 0x17) return 0x18;          // Grottes
    if (f == 0x20) return 0x21;          // Mines
    if (f == 0x2A) return 0x30;          // Ruines
    return -1;
}

// Octet et masque du drapeau dans la copie sauvée (part2 + 0x44), même bit que 8C177B58 quest_flag_set ; 0 hors bornes.
static unsigned char *saved_byte(long d, long flag, long *bit) {
    unsigned char *f;
    long q, r;
    if (flag < 0 || flag > 0x3FF) return 0;
    if (d < 0 || d >= 4) return 0;
    f = char_file_part2;
    if (!f) return 0;
    f += 0x44 + d * 0x80;
    q = (flag + 1) >> 3;
    r = (flag + 1) & 7;
    if (r > 0) { *bit = 1 << (8 - r); return f + q; }
    *bit = 1;
    return f + q - 1;
}

extern "C" void ext483_set_saved(long d, long flag) {
    long bit;
    unsigned char *p = saved_byte(d, flag, &bit);
    if (p) *p |= bit;
}

extern "C" void ext483_clear_saved(long d, long flag) {
    long bit;
    unsigned char *p = saved_byte(d, flag, &bit);
    if (p) *p &= ~bit;
}

// En ligne, hors défi (progression à part) et hors bataille.
static long online_play(void) {
    if (get_current_sequence() != ONLINE) return 0;
    if (challenge_mode_ctrl) return 0;
    if (is_battle_mode()) return 0;
    return 1;
}

extern "C" void ext483_sub6x75(Sub6x75 *cmd) {
    long d;
    sub6x75_handler(cmd);
    if (!dispatching_local_subcommand) return;        // venue du réseau
    if (!online_play()) return;
    d = difficulty;
    if (cmd->action == 0) {
        ext483_set_saved(d, cmd->flag);
        ext483_set_saved(d, ext483_offline_flag(cmd->flag));
    } else if (cmd->action == 1 && cmd->flag >= KEEP_BELOW) {
        ext483_clear_saved(d, cmd->flag);                // effacement envoyé par ext483_clear
    }
}

// Mots de pool de gclear, grev et glet : à la place de 8C177CB0.
extern "C" void ext483_clear(long flag) {
    if (flag >= KEEP_BELOW && flag <= 0x3FF && online_play()) send_quest_flag_6x75(flag, 1);
    else quest_flag_clear(flag);
}
