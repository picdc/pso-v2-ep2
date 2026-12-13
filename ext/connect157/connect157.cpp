// Phase 157 (docs/dc/259-connexion-rapide.md) : connexion rapide. Après « en ligne » (TAdNetModeSelect), les
// écrans d'accord sont validés tout de suite et la connexion (FAI 1 ou 2 des réglages réseau de la Dreamcast)
// est choisie d'office.
//
// Parcours d'origine (code DC, prouvé par decomp/tests/mwshc/units/) :
//   TAdNetModeSelect (en ligne) -> TAdOnlineFeeNotice (texte + Oui/Non) -> TAdLoginPassword -> TAdIspPassword
//   (passent dans leur constructeur) -> TAdServerNotice mode 1 (texte, bouton A) -> TAdHunLicence ->
//   TAdSerialEntry (passent si le numéro de série est sauvé) -> TAdIspSelect (choix FAI 1 ou 2, puis
//   « Is this ISP OK? » Oui/Non ; sauté par le jeu avec l'adaptateur haut débit) -> TAdServerRules
//   (texte + Oui/Non) -> change_sequence(31), numérotation.
//
// Branchements : le mot du pool de chaque constructeur qui donne l'adresse de sa fonction de création
// (message ou menu) est remplacé par l'adresse d'une fonction ci-dessous (tools/dc/connect157.py). Chaque
// fonction met l'écran dans l'état où le jeu le met après la validation (mêmes champs, même attente de quelques
// images, même transition du titre), ou appelle la fonction d'origine (écran normal).
// @flags -O4

struct ScreenMsg {               // TAdOnlineFeeNotice, TAdServerRules, TAdServerNotice
    char _pad_0000[0x20];
    long state;                  // +0x20
    long frames;                 // +0x24
    void *message;               // +0x28
    void *menu;                  // +0x2C
    long choice;                 // +0x30 (TAdServerNotice : mode)
};

struct ScreenIsp {               // TAdIspSelect
    char _pad_0000[0x20];
    long state;                  // +0x20
    long frames;                 // +0x24
    void *isp_menu;              // +0x28
    void *confirm_menu;          // +0x2C
    long isp_choice;             // +0x30 (ligne du menu : 1 = FAI 1, 5 = FAI 2)
    long confirm_choice;         // +0x34 (1 = Oui)
};

extern "C" {
long isp_config_any_enabled(void);                 // 8C0363DC
char *isp_config_get_user_name(long entry);        // 8C0369AC
long isp_config_has_phone_number(long entry);      // 8C0369D8
void isp_config_select_entry(long entry);          // 8C03648C
void TAdTitle_begin_transition(void);              // 8C19A07C
void *online_fee_notice_create_message(ScreenMsg *s);   // 8C1E600C
void *server_notice_create_message(ScreenMsg *s);       // 8C23D49C
void isp_select_create_isp_menu(ScreenIsp *s);          // 8C23E120
void *server_rules_create_message(ScreenMsg *s);        // 8C26112C
}
// @sym 8C0363DC isp_config_any_enabled
// @sym 8C0369AC isp_config_get_user_name
// @sym 8C0369D8 isp_config_has_phone_number
// @sym 8C03648C isp_config_select_entry
// @sym 8C19A07C TAdTitle_begin_transition
// @sym 8C1E600C online_fee_notice_create_message
// @sym 8C23D49C server_notice_create_message
// @sym 8C23E120 isp_select_create_isp_menu
// @sym 8C26112C server_rules_create_message

// Connexion choisie : 1 = FAI 1, 2 = FAI 2 (valeur de --connexion, mot écrit par l'outil à la construction ;
// non nul, donc en .data et pas en .bss).
extern "C" long conn157_connexion = 1;

// Même test que TAdIspSelect::run_task à la validation d'une ligne : identifiant non vide et un numéro.
extern "C" long conn157_entry_ok(long e) {
    if (e < 0 || e > 1) return 0;
    if (*isp_config_get_user_name(e) == 0) return 0;
    if (isp_config_has_phone_number(e) != 1) return 0;
    return 1;
}

// TAdOnlineFeeNotice : « Oui » (choix 0), comme online_fee_notice_close. Sans aucune connexion réglée,
// écran normal (le jeu irait sinon à TAdIspNotFound après « Oui »).
extern "C" void *conn157_fee_notice(ScreenMsg *s) {
    if (!isp_config_any_enabled()) return online_fee_notice_create_message(s);
    s->choice = 0;
    s->frames = 0;
    s->state = 2;
    TAdTitle_begin_transition();
    return 0;
}

// TAdServerNotice, mode 1 seulement (parcours en ligne) : bouton A. Mode 0 (menu titre) : écran normal.
extern "C" void *conn157_server_notice(ScreenMsg *s) {
    if (s->choice != 1) return server_notice_create_message(s);
    s->frames = 0;
    s->state = 2;
    return 0;
}

// TAdIspSelect : ligne de la connexion choisie, puis « Oui ». Connexion absente ou incomplète : écran normal.
extern "C" void conn157_isp_select(ScreenIsp *s) {
    long e = conn157_connexion - 1;
    if (!conn157_entry_ok(e)) {
        isp_select_create_isp_menu(s);
        return;
    }
    isp_config_select_entry(e);
    s->isp_choice = e ? 5 : 1;
    s->confirm_choice = 1;
    s->frames = 0;
    s->state = 2;
    TAdTitle_begin_transition();
}

// TAdServerRules (option) : « Oui » (choix 0), comme sa fermeture.
extern "C" void *conn157_server_rules(ScreenMsg *s) {
    s->choice = 0;
    s->frames = 0;
    s->state = 2;
    TAdTitle_begin_transition();
    return 0;
}
