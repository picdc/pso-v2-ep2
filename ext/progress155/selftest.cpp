// Phase 155 (docs/dc/257-progression-1.md) : essai de progress155.cpp sous qemu-sh4, sans le jeu.
// tools/dc/progress155.py --selftest compile ce fichier et progress155.cpp avec mwshc, les lie à 0x10001000 et
// lance le tout sous qemu-sh4 (mode utilisateur). Les fonctions et globales du jeu sont définies ici.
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
void ext155_sub6x75(Sub6x75 *cmd);
long ext155_is_progress_flag(long f);
void ext155_set_saved(long d, long flag);

long challenge_mode_ctrl;
long difficulty;
unsigned char *char_file_part2;
long dispatching_local_subcommand;

static long g_seq, g_battle, g_calls, g_last_flag, g_last_action;
static unsigned char part2[0x300];
static unsigned long *res;
static long nres;

void sub6x75_handler(Sub6x75 *cmd) {
    g_calls++;
    g_last_flag = cmd->flag;
    g_last_action = cmd->action;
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
    dispatching_local_subcommand = 1;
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
    ext155_sub6x75(&c);
}

long selftest_main(unsigned long *out) {
    res = out;
    nres = 0;

    // 0. en ligne, Normal, Dragon vaincu : 0x17 et 0x18 (Grottes hors ligne), gestionnaire appelé une fois
    clear();
    send(0x17, 0);
    put(g_calls == 1 && g_last_flag == 0x17 && g_last_action == 0 && saved(0, 0x17) && saved(0, 0x18)
        && count_bits() == 2);
    // 1. Hard, De Rol Le : 0x20 et 0x21 en difficulté 1 seulement
    clear();
    difficulty = 1;
    send(0x20, 0);
    put(saved(1, 0x20) && saved(1, 0x21) && !saved(0, 0x20) && count_bits() == 2);
    // 2. Very Hard, Vol Opt : 0x2A et 0x30 (Ruines)
    clear();
    difficulty = 2;
    send(0x2A, 0);
    put(saved(2, 0x2A) && saved(2, 0x30) && count_bits() == 2);
    // 3. Ultime, Dark Falz : 0x37 seul
    clear();
    difficulty = 3;
    send(0x37, 0);
    put(saved(3, 0x37) && count_bits() == 1);
    // 4. drapeau hors liste (quête hors ligne 0x65) : rien de recopié, gestionnaire appelé
    clear();
    send(0x65, 0);
    put(g_calls == 1 && count_bits() == 0);
    // 5. effacement : jamais recopié
    clear();
    send(0x17, 1);
    put(g_calls == 1 && g_last_action == 1 && count_bits() == 0);
    // 6. hors ligne (séquence 0xF) : rien
    clear();
    g_seq = 0xF;
    send(0x17, 0);
    put(g_calls == 1 && count_bits() == 0);
    // 7. défi : rien
    clear();
    challenge_mode_ctrl = 0x8C700000;
    send(0x17, 0);
    put(count_bits() == 0);
    // 8. bataille : rien
    clear();
    g_battle = 1;
    send(0x35, 0);
    put(count_bits() == 0);
    // 9. pas de fiche : pas d'écriture, gestionnaire appelé
    clear();
    char_file_part2 = 0;
    send(0x17, 0);
    put(g_calls == 1 && count_bits() == 0);
    // 10. difficulté hors bornes : rien
    clear();
    difficulty = 5;
    send(0x17, 0);
    put(count_bits() == 0);
    // 11. pose venue du réseau (autre joueur, synchronisation d'arrivée, serveur) : rien
    clear();
    dispatching_local_subcommand = 0;
    send(0x17, 0);
    put(g_calls == 1 && count_bits() == 0);
    // 12. liste exacte : 19 drapeaux de 0 à 0x3FF, bornes 0x27, 0x2B, 0x31, 0x38 exclues
    {
        long n = 0;
        for (long f = 0; f < 0x400; f++) n += ext155_is_progress_flag(f) ? 1 : 0;
        put(n == 19 && ext155_is_progress_flag(0x28) && !ext155_is_progress_flag(0x27) && !ext155_is_progress_flag(0x2B) && !ext155_is_progress_flag(0x31)
            && !ext155_is_progress_flag(0x38) && ext155_is_progress_flag(0x2C) && ext155_is_progress_flag(0x30)
            && ext155_is_progress_flag(0x32) && ext155_is_progress_flag(0x37) && ext155_is_progress_flag(0x14));
    }
    // 13. calcul du bit, les 1024 drapeaux en difficulté 2 : un seul bit, au bon endroit
    {
        long ok = 1;
        for (long f = 0; f < 0x400 && ok; f++) {
            clear();
            ext155_set_saved(2, f);
            ok = saved(2, f) && count_bits() == 1;
        }
        clear();
        ext155_set_saved(2, -1);
        ext155_set_saved(2, 0x400);
        ext155_set_saved(4, 3);
        put(ok && count_bits() == 0);
    }
    // 14. tous les drapeaux de 0 à 0x3FF en Normal : les 19 de la liste + 0x18 et 0x21 (0x30 en fait partie)
    clear();
    for (long f = 0; f < 0x400; f++) send(f, 0);
    put(g_calls == 0x400 && count_bits() == 19 + 2 && saved(0, 0x18) && saved(0, 0x21) && saved(0, 0x30));
    return nres;
}
}
