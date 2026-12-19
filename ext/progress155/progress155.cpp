// Phase 155 (docs/dc/257-progression-1.md) : la progression gagnée en ligne vaut aussi hors ligne.
//
// Cause (code DC) : les drapeaux de quête vivent dans quest_flags (8C4EC1E0, 4 difficultés x 0x80 octets) et
// sont sauvés dans char_file_part2 + 0x44. 8C177E6C quest_flags_save_to_char_file ne recopie rien en ligne
// (séquence 16), et la sauvegarde en ligne (8C18055C) écrit part2 tel quel. 8C115DB8 lobby_enter_from_game
// recharge quest_flags depuis part2 : ce qui est gagné en partie en ligne est perdu au retour au salon.
//
// Branchement : entrée 0x75 de la table des sous-commandes (mot 8C2F91F0, valeur d'origine 8C1A75E4
// sub6x75_handler). En ligne, toute pose de drapeau passe par là : 8C036BEC send_subcommand rejoue la
// commande localement (dispatching_local_subcommand = 1), les poses venues du réseau arrivent par le même
// gestionnaire (dispatching_local_subcommand = 0). La fonction appelle le gestionnaire d'origine, puis, en
// ligne, hors bataille et hors défi, pour une pose faite par CE client seulement, recopie dans part2 les
// drapeaux de progression de la liste ci-dessous, pour la difficulté de la partie. Ne sont donc pas recopiés :
// les drapeaux du meneur reçus par 6x6F à l'arrivée dans une partie, les 6x75 de synchronisation qu'un
// serveur envoie à l'arrivée, les poses des autres joueurs et celles qu'un serveur envoie ($qset de newserv).
// Le hors-ligne lit d'autres drapeaux pour le téléporteur principal (8C1BE398 : 0x18, 0x21, 0x30 au lieu de
// 0x17, 0x20, 0x2A en ligne) : chaque boss vaincu en ligne pose aussi son équivalent hors ligne.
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
long get_current_sequence(void);        // 8C01C25C
long is_battle_mode(void);              // 8C02B2A4
extern long challenge_mode_ctrl;        // 8C527F40
extern long difficulty;                 // 8C480EC0
extern unsigned char *char_file_part2;  // 8C4EC4E4
extern long dispatching_local_subcommand;   // 8C4732C8
}
// @sym 8C1A75E4 sub6x75_handler
// @sym 8C01C25C get_current_sequence
// @sym 8C02B2A4 is_battle_mode
// @sym 8C527F40 challenge_mode_ctrl
// @sym 8C480EC0 difficulty
// @sym 8C4EC4E4 char_file_part2
// @sym 8C4732C8 dispatching_local_subcommand

// Drapeaux de progression posés par le code du jeu (pas par les scripts) :
//   0x14 Forêt atteinte (area_forest01_init), 0x16/0x17 Dragon rencontré/vaincu, 0x1E Grottes atteintes,
//   0x20 De Rol Le vaincu, 0x28 Mines atteintes (area_machine1_init), 0x29/0x2A Vol Opt
//   rencontré/vaincu, 0x2C..0x2E monuments, 0x2F les trois,
//   0x30 Ruines atteintes (mainwarp_unlock(8)), 0x32..0x37 phases de Dark Falz (0x35 Normal, 0x37 au-delà).
extern "C" long ext155_is_progress_flag(long f) {
    if (f == 0x14 || f == 0x16 || f == 0x17 || f == 0x1E || f == 0x20) return 1;
    if (f >= 0x28 && f <= 0x2A) return 1;
    if (f >= 0x2C && f <= 0x30) return 1;
    if (f >= 0x32 && f <= 0x37) return 1;
    return 0;
}

// Équivalent hors ligne (téléporteur principal 8C1BE398, règles des quêtes hors ligne 8C22F250).
extern "C" long ext155_offline_flag(long f) {
    if (f == 0x17) return 0x18;          // Grottes
    if (f == 0x20) return 0x21;          // Mines
    if (f == 0x2A) return 0x30;          // Ruines
    return -1;
}

// Même bit que 8C177C24 quest_flag_set_for_difficulty, sur la copie sauvegardée (part2 + 0x44). Le jeu divise
// par __l_divs/__l_mods ; ici flag >= 0, donc décalage et masque (même résultat, pas d'appel au jeu).
extern "C" void ext155_set_saved(long d, long flag) {
    unsigned char *f;
    long q, r;
    if (flag < 0 || flag > 0x3FF) return;
    if (d < 0 || d >= 4) return;
    f = char_file_part2;
    if (!f) return;
    f += 0x44 + d * 0x80;
    q = (flag + 1) >> 3;
    r = (flag + 1) & 7;
    if (r > 0) f[q] |= 1 << (8 - r);
    else f[q - 1] |= 1;
}

extern "C" void ext155_record(long flag) {
    long d;
    if (!dispatching_local_subcommand) return;        // pose venue du réseau
    if (get_current_sequence() != 16) return;        // en ligne seulement
    if (challenge_mode_ctrl) return;                  // défi : progression à part
    if (is_battle_mode()) return;                     // bataille
    if (!ext155_is_progress_flag(flag)) return;
    d = difficulty;
    ext155_set_saved(d, flag);
    ext155_set_saved(d, ext155_offline_flag(flag));
}

extern "C" void ext155_sub6x75(Sub6x75 *cmd) {
    sub6x75_handler(cmd);
    if (cmd->action == 0) ext155_record(cmd->flag);
}
