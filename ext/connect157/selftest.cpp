// Phase 157 (docs/dc/259-connexion-rapide.md) : essai de connect157.cpp sous qemu-sh4, sur l'exécutable patché.
// tools/dc/connect157.py compile ce fichier avec mwshc, le lie à 0x10001000 et le lance sous qemu-sh4 avec
// l'exécutable (patché, ou lu dans le GDI) chargé en 8C010000 et son .bss à zéro. Le code essayé est celui de
// l'image : on l'appelle par les mots de pool des constructeurs. Les fonctions de réglage réseau du jeu
// (isp_config_*, memset, strncpy) et TAdTitle_begin_transition sont les vraies ; les quatre fonctions de
// création de fenêtre sont remplacées dans l'image par des trampolines vers les fonctions *_stub ci-dessous.
// Symboles absolus donnés par l'outil : conn157_word (adresse du mot de connexion), conn157_mask (écrans
// branchés : 1 frais, 2 avis, 4 FAI, 8 règles).
// @flags -O4

extern "C" {
extern char conn157_word[];
extern char conn157_mask[];
}

struct ScreenMsg {
    char _pad_0000[0x20];
    long state;
    long frames;
    void *message;
    void *menu;
    long choice;
    long extra;
};

typedef void *(*HookFn)(ScreenMsg *);

#define W(a) (*(unsigned long *)(a))
#define FEE_WORD     0x8C1E5E58
#define NOTICE_WORD  0x8C23D304
#define ISP_WORD     0x8C23DDB4
#define RULES_WORD   0x8C260FA0
#define DIALUP_PHONE ((char *)0x8C472B0C)     // [2][3][0x1D]
#define DIALUP_USER  ((char *)0x8C472BBA)     // [2][0x1D]
#define ISP_ENTRIES  ((char *)0x8C472704)     // [3][0x124] ; valid +0x120 ; user_id +0 ; password +0x1D
#define LAN_VALID    (*(long *)0x8C472AEC)    // lan_config + 0x7C
#define SELECTED     (*(long *)0x8C472B00)    // isp_config_selected_entry
#define LOGIN_PASS   ((char *)0x8C472CE9)
#define TITLE_PHASE  (*(unsigned char *)0x8C4ECF44)

extern "C" {
static long g_calls;
static ScreenMsg *g_arg;
static unsigned long *res;
static long nres;

void *fee_stub(ScreenMsg *s) { g_calls++; g_arg = s; return (void *)0x1234; }
void *notice_stub(ScreenMsg *s) { g_calls++; g_arg = s; return (void *)0x2345; }
void *isp_stub(ScreenMsg *s) { g_calls++; g_arg = s; return 0; }
void *rules_stub(ScreenMsg *s) { g_calls++; g_arg = s; return (void *)0x3456; }

static void put(long id, long ok) {
    res[nres] = (unsigned long)(id << 1) | (ok ? 1 : 0);
    nres++;
}

static void zero(char *p, long n) {
    for (long i = 0; i < n; i++) p[i] = 0;
}

static void copy(char *d, const char *s) {
    while ((*d++ = *s++) != 0) {}
}

static long same(const char *a, const char *b) {
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

static void reset(ScreenMsg *s) {
    zero(DIALUP_PHONE, 2 * 3 * 0x1D);
    zero(DIALUP_USER, 2 * 0x1D);
    zero(ISP_ENTRIES, 3 * 0x124);
    zero(LOGIN_PASS, 17);
    LAN_VALID = 0;
    SELECTED = 0x55;
    TITLE_PHASE = 0;
    g_calls = 0;
    g_arg = 0;
    char *p = (char *)s;
    for (long i = 0; i < (long)sizeof(ScreenMsg); i++) p[i] = 0x77;
    s->state = 0;
    s->frames = 0;
    s->message = 0;
    s->menu = 0;
}

// Connexion e (0 ou 1) dans la flash : identifiant (si user), numéro dans la case slot (si slot >= 0).
static void set_isp(long e, long user, long slot) {
    if (user) copy(DIALUP_USER + e * 0x1D, e ? "user2" : "user1");
    if (slot >= 0) copy(DIALUP_PHONE + (e * 3 + slot) * 0x1D, "5551234");
    char *ent = ISP_ENTRIES + e * 0x124;
    copy(ent, e ? "id2" : "id1");
    copy(ent + 0x1D, e ? "pw2" : "pw1");
    *(long *)(ent + 0x120) = 1;
}

static HookFn hook(unsigned long word) { return (HookFn)W(word); }

// Écran normal : la fonction d'origine (le talon) est appelée une fois avec l'écran, rien d'autre ne change.
static long normal(ScreenMsg *s, void *r, void *want) {
    return g_calls == 1 && g_arg == s && r == want && s->state == 0 && s->frames == 0 && TITLE_PHASE == 0
        && SELECTED == 0x55;
}

// Écran validé : état 2, attente remise à zéro, pas d'appel à la fonction d'origine, rien rendu.
static long accepted(ScreenMsg *s, void *r, long title) {
    return g_calls == 0 && r == 0 && s->state == 2 && s->frames == 0 && TITLE_PHASE == (title ? 1 : 0);
}

static long isp_selected(ScreenMsg *s, long e) {
    char *ent = ISP_ENTRIES + 2 * 0x124;
    return accepted(s, 0, 1) && SELECTED == e && s->choice == (e ? 5 : 1) && s->extra == 1
        && same(ent, e ? "id2" : "id1") && same(LOGIN_PASS, e ? "pw2" : "pw1");
}

long selftest_main(unsigned long *buf) {
    res = buf;
    nres = 0;
    long mask = (long)conn157_mask;
    long *conn = (long *)conn157_word;
    long built = *conn;
    ScreenMsg s;
    void *r;

    if (mask & 1) {
        reset(&s);                                          // 1 : aucune connexion réglée -> écran normal
        r = hook(FEE_WORD)(&s);
        put(1, normal(&s, r, (void *)0x1234));
        reset(&s);                                          // 2 : FAI 1 réglé -> « Oui »
        set_isp(0, 1, 0);
        r = hook(FEE_WORD)(&s);
        put(2, accepted(&s, r, 1) && s.choice == 0);
        reset(&s);                                          // 3 : réglage LAN seul -> « Oui »
        LAN_VALID = 1;
        r = hook(FEE_WORD)(&s);
        put(3, accepted(&s, r, 1) && s.choice == 0);
        reset(&s);                                          // 4 : FAI 2 seul -> « Oui »
        set_isp(1, 1, 0);
        r = hook(FEE_WORD)(&s);
        put(4, accepted(&s, r, 1) && s.choice == 0);
    } else {
        reset(&s);                                          // 20 : non branché -> fonction d'origine
        set_isp(0, 1, 0);
        r = hook(FEE_WORD)(&s);
        put(20, normal(&s, r, (void *)0x1234));
    }

    if (mask & 2) {
        reset(&s);                                          // 5 : mode 1 (en ligne) -> bouton A
        s.choice = 1;
        r = hook(NOTICE_WORD)(&s);
        put(5, accepted(&s, r, 0) && s.choice == 1);
        reset(&s);                                          // 6 : mode 0 (menu titre) -> écran normal
        s.choice = 0;
        r = hook(NOTICE_WORD)(&s);
        put(6, normal(&s, r, (void *)0x2345));
    } else {
        reset(&s);                                          // 21
        s.choice = 1;
        r = hook(NOTICE_WORD)(&s);
        put(21, normal(&s, r, (void *)0x2345));
    }

    if (mask & 4) {
        *conn = 1;
        reset(&s);                                          // 7 : connexion 1, FAI 1 complet -> choisi
        set_isp(0, 1, 0);
        hook(ISP_WORD)(&s);
        r = 0;
        put(7, isp_selected(&s, 0));
        reset(&s);                                          // 8 : numéro dans la 3e case seulement -> choisi
        set_isp(0, 1, 2);
        hook(ISP_WORD)(&s);
        r = 0;
        put(8, isp_selected(&s, 0));
        reset(&s);                                          // 9 : identifiant vide -> écran normal
        set_isp(0, 0, 0);
        hook(ISP_WORD)(&s);
        r = 0;
        put(9, normal(&s, r, 0));
        reset(&s);                                          // 10 : pas de numéro -> écran normal
        set_isp(0, 1, -1);
        hook(ISP_WORD)(&s);
        r = 0;
        put(10, normal(&s, r, 0));
        reset(&s);                                          // 11 : FAI 1 absent, FAI 2 complet -> écran normal
        set_isp(1, 1, 0);
        hook(ISP_WORD)(&s);
        r = 0;
        put(11, normal(&s, r, 0));
        reset(&s);                                          // 12 : numéro 0xFF... (flash vierge) -> normal
        set_isp(0, 1, -1);
        DIALUP_PHONE[0] = (char)0xFF;
        hook(ISP_WORD)(&s);
        r = 0;
        put(12, normal(&s, r, 0));
        *conn = 2;
        reset(&s);                                          // 13 : connexion 2, les deux complets -> FAI 2
        set_isp(0, 1, 0);
        set_isp(1, 1, 1);
        hook(ISP_WORD)(&s);
        r = 0;
        put(13, isp_selected(&s, 1));
        reset(&s);                                          // 14 : connexion 2, FAI 2 absent -> écran normal
        set_isp(0, 1, 0);
        hook(ISP_WORD)(&s);
        r = 0;
        put(14, normal(&s, r, 0));
        *conn = 3;
        reset(&s);                                          // 15 : mot hors bornes (3) -> écran normal
        set_isp(0, 1, 0);
        set_isp(1, 1, 0);
        hook(ISP_WORD)(&s);
        r = 0;
        put(15, normal(&s, r, 0));
        *conn = 0;
        reset(&s);                                          // 16 : mot hors bornes (0) -> écran normal
        set_isp(0, 1, 0);
        set_isp(1, 1, 0);
        hook(ISP_WORD)(&s);
        r = 0;
        put(16, normal(&s, r, 0));
        *conn = built;
    } else {
        reset(&s);                                          // 22
        set_isp(0, 1, 0);
        hook(ISP_WORD)(&s);
        r = 0;
        put(22, normal(&s, r, 0));
    }

    if (mask & 8) {
        reset(&s);                                          // 17 : règles -> « Oui »
        s.choice = 5;
        r = hook(RULES_WORD)(&s);
        put(17, accepted(&s, r, 1) && s.choice == 0);
    } else {
        reset(&s);                                          // 23
        r = hook(RULES_WORD)(&s);
        put(23, normal(&s, r, (void *)0x3456));
    }
    put(30, *conn == built);                                // 30 : mot de connexion rendu
    return nres;
}
}
