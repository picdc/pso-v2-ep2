// Phase 483 (docs/dc/629-chaines-en-ligne.md) : essai de progress483.cpp sous qemu-sh4, sans le jeu.
// tools/dc/progress483.py --selftest compile ce fichier et progress483.cpp avec mwshc, les lie à 0x10001000 et
// lance le tout sous qemu-sh4 (mode utilisateur), comme la 155. Les fonctions et globales du jeu sont définies ici.
// Pas dans le manifeste : ce n'est pas une source de l'extension.
// @flags -O4

struct Sub6x75 {
    unsigned char subcommand;
    unsigned char size;
    unsigned short unused;
    unsigned short flag;
    unsigned short action;
};

extern "C" {
void ext483_sub6x75(Sub6x75 *cmd);
void ext483_clear(long flag);
void ext483_set_saved(long d, long flag);
void ext483_clear_saved(long d, long flag);

long challenge_mode_ctrl;
long difficulty;
unsigned char *char_file_part2;
long dispatching_local_subcommand;

static long g_seq, g_battle, g_calls, g_clears, g_sends, g_last_flag, g_last_action, g_last_clear;
static unsigned char part2[0x300];
static unsigned long *res;
static long nres;

void sub6x75_handler(Sub6x75 *cmd) {
    g_calls++;
    g_last_flag = cmd->flag;
    g_last_action = cmd->action;
}
void quest_flag_clear(long flag) {
    g_clears++;
    g_last_clear = flag;
}
// Comme 8C036BEC send_subcommand : la sous-commande est rejouée ici, par l'entrée 0x75 (notre gestionnaire), en local.
void send_quest_flag_6x75(long flag, long value) {
    Sub6x75 c;
    long was = dispatching_local_subcommand;
    g_sends++;
    c.subcommand = 0x75;
    c.size = 2;
    c.unused = 0;
    c.flag = (unsigned short)flag;
    c.action = (unsigned short)value;
    dispatching_local_subcommand = 1;
    ext483_sub6x75(&c);
    dispatching_local_subcommand = was;
}
long get_current_sequence(void) { return g_seq; }
long is_battle_mode(void) { return g_battle; }
void stub_generic(void) {}

static void put(long ok) {
    res[nres] = (unsigned long)(nres << 1) | (ok ? 1 : 0);
    nres++;
}

static void clear(void) {
    for (long i = 0; i < 0x300; i++) part2[i] = 0;
    char_file_part2 = part2;
    g_seq = 16;
    g_battle = 0;
    challenge_mode_ctrl = 0;
    difficulty = 0;
    g_calls = 0;
    g_clears = 0;
    g_sends = 0;
    g_last_clear = -1;
    dispatching_local_subcommand = 1;
}

static void fill(void) {
    for (long i = 0; i < 0x300; i++) part2[i] = 0xFF;
}

// Indépendant du code essayé : le drapeau n est le bit (7 - n % 8) de l'octet n / 8 (drapeau 0 = bit 7).
static long saved(long d, long n) {
    return (part2[0x44 + d * 0x80 + (n >> 3)] >> (7 - (n & 7))) & 1;
}

static long count_bits(void) {
    long c = 0;
    for (long i = 0; i < 0x300; i++)
        for (long b = 0; b < 8; b++) c += (part2[i] >> b) & 1;
    return c;
}

static void send(long flag, long action) {
    Sub6x75 c;
    c.subcommand = 0x75;
    c.size = 2;
    c.unused = 0;
    c.flag = (unsigned short)flag;
    c.action = (unsigned short)action;
    ext483_sub6x75(&c);
}

long selftest_main(unsigned long *out) {
    res = out;
    nres = 0;
    // 0. en ligne, Normal, Dragon vaincu : 0x17 et 0x18 (Grottes hors ligne), gestionnaire appelé une fois (comme la 155)
    clear();
    send(0x17, 0);
    put(g_calls == 1 && g_last_flag == 0x17 && g_last_action == 0 && saved(0, 0x17) && saved(0, 0x18) && count_bits() == 2);
    // 1. Hard, fin de 5-1 (0x213) : recopiée, difficulté 1 seulement
    clear();
    difficulty = 1;
    send(0x213, 0);
    put(saved(1, 0x213) && !saved(0, 0x213) && count_bits() == 1);
    // 2. quête hors ligne 0x65 et fin du Gouvernement Ep1 0x1F5 : recopiées (la 155 ne les prenait pas)
    clear();
    send(0x65, 0);
    send(0x1F5, 0);
    put(g_calls == 2 && saved(0, 0x65) && saved(0, 0x1F5) && count_bits() == 2);
    // 3. 6x75 « efface » de ce client (0x213) : bit effacé de la fiche ; venue du réseau, ou sous 0x64 : fiche intacte
    clear();
    fill();
    send(0x213, 1);
    {
        long ok = g_calls == 1 && g_last_action == 1 && !saved(0, 0x213) && count_bits() == 0x300 * 8 - 1;
        fill();
        dispatching_local_subcommand = 0;
        send(0x214, 1);
        dispatching_local_subcommand = 1;
        send(0x4B, 1);
        put(ok && count_bits() == 0x300 * 8);
    }
    // 4. hors ligne (séquence 0xF) : rien
    clear();
    g_seq = 0xF;
    send(0x213, 0);
    put(g_calls == 1 && count_bits() == 0);
    // 5. défi : rien
    clear();
    challenge_mode_ctrl = 0x8C700000;
    send(0x213, 0);
    put(count_bits() == 0);
    // 6. bataille : rien
    clear();
    g_battle = 1;
    send(0x213, 0);
    put(count_bits() == 0);
    // 7. pose venue du réseau : rien
    clear();
    dispatching_local_subcommand = 0;
    send(0x213, 0);
    put(g_calls == 1 && count_bits() == 0);
    // 8. pas de fiche, difficulté hors bornes : rien, gestionnaire appelé
    clear();
    char_file_part2 = 0;
    send(0x213, 0);
    char_file_part2 = part2;
    difficulty = 5;
    send(0x213, 0);
    put(g_calls == 2 && count_bits() == 0);
    // 9. tous les drapeaux en Normal : 1024 bits de la difficulté 0, rien ailleurs
    clear();
    for (long f = 0; f < 0x400; f++) send(f, 0);
    put(g_calls == 0x400 && count_bits() == 0x400 && saved(0, 0) && saved(0, 0x3FF) && !saved(1, 0));
    // 10. effacement en ligne d'un drapeau de série (0x191, q421) : 6x75 « efface » envoyée et rejouée, bit effacé de la fiche
    clear();
    fill();
    ext483_clear(0x191);
    put(g_sends == 1 && g_calls == 1 && g_last_flag == 0x191 && g_last_action == 1 && g_clears == 0 && !saved(0, 0x191)
        && count_bits() == 0x300 * 8 - 1);
    // 11. effacement sous 0x64 (0x4B, Ep2 ; 0x2A, Vol Opt ; 0) : effacement d'origine, la fiche garde le bit
    clear();
    fill();
    ext483_clear(0x4B);
    ext483_clear(0x2A);
    ext483_clear(0);
    ext483_clear(0x63);
    put(g_clears == 4 && g_sends == 0 && count_bits() == 0x300 * 8);
    // 12. effacement 0x64 (premier pris), en Very Hard : seule la difficulté 2
    clear();
    fill();
    difficulty = 2;
    ext483_clear(0x64);
    put(g_sends == 1 && !saved(2, 0x64) && saved(0, 0x64) && count_bits() == 0x300 * 8 - 1);
    // 13. effacement hors ligne, en défi, en bataille : effacement d'origine seul, fiche intacte
    clear();
    fill();
    g_seq = 0xF;
    ext483_clear(0x191);
    g_seq = 16;
    challenge_mode_ctrl = 1;
    ext483_clear(0x191);
    challenge_mode_ctrl = 0;
    g_battle = 1;
    ext483_clear(0x191);
    put(g_clears == 3 && g_sends == 0 && count_bits() == 0x300 * 8);
    // 14. effacement : pas de fiche, difficulté hors bornes (envoyés, fiche intacte) ; drapeau hors bornes (effacement d'origine)
    clear();
    fill();
    char_file_part2 = 0;
    ext483_clear(0x191);
    char_file_part2 = part2;
    difficulty = 4;
    ext483_clear(0x191);
    difficulty = 0;
    ext483_clear(0x400);
    ext483_clear(-1);
    put(g_sends == 2 && g_clears == 2 && count_bits() == 0x300 * 8);
    // 15. calcul du bit, pose puis effacement des 1024 drapeaux en difficulté 3 : un seul bit, au bon endroit
    {
        long ok = 1;
        for (long f = 0; f < 0x400 && ok; f++) {
            clear();
            ext483_set_saved(3, f);
            ok = saved(3, f) && count_bits() == 1;
            fill();
            ext483_clear_saved(3, f);
            ok = ok && !saved(3, f) && count_bits() == 0x300 * 8 - 1;
        }
        put(ok);
    }
    // 16. pose puis effacement en ligne d'un temporaire : la fiche revient à son état
    clear();
    send(0x191, 0);
    send(0x213, 0);
    ext483_clear(0x191);
    put(!saved(0, 0x191) && saved(0, 0x213) && count_bits() == 1);
    return nres;
}
}
