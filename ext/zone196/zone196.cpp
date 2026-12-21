// Phase 196 (docs/dc/316-ep2-en-ligne.md) : créer en ligne une partie de l'épisode 2, seul avec des PNJ (doc 22, lot 1).
//
//   - menu de version du comptoir (8C0170C8) : une troisième ligne « Ver.2 Episode 2 », valeur 2 ;
//   - la ligne 3 crée une partie V2 (valeur 1 pour le jeu) et note le choix ;
//   - à l'envoi de C1, l'octet `episode` (+0x2B du corps) vaut 2 si le choix est fait, sans bataille ni défi ; ext190_episode suit ;
//   - rejoindre une partie (liste, mot de passe) remet ext190_episode à 0.
// La partie elle-même (étages, placements) est dans ext/zone190 : mêmes fonctions qu'hors ligne, autres mots (lot 2).
// @flags -O4

extern "C" {

struct Menu196;
struct TProtocol196;

extern long ext190_episode;                              // ext/zone190 : 0 épisode 1, 1 épisode 2

Menu196 *TWindowMenu_create(void *pos, long n);          // 8C157008
void TWindowMenu_add_item(Menu196 *m, const char *text, long kind, long value);   // 8C157114
void TWindowMenu_fit_size(Menu196 *m);                   // 8C157334
long TWindowMenu_get_selected_value(Menu196 *m);         // 8C1575D8
void TProtocol_send_create_game(TProtocol196 *p, const char *name, const char *password, long difficulty,
                                long battle, long challenge, long episode);           // 8C02F374
void lobby_close_all_windows_await_join(void);           // 8C016A60
// @sym 8C157008 TWindowMenu_create
// @sym 8C157114 TWindowMenu_add_item
// @sym 8C157334 TWindowMenu_fit_size
// @sym 8C1575D8 TWindowMenu_get_selected_value
// @sym 8C02F374 TProtocol_send_create_game
// @sym 8C016A60 lobby_close_all_windows_await_join

#define EP2_VALUE 2

static long choice;                                      // ligne 3 choisie, en attente de C1

Menu196 *ext196_version_menu_create(void *pos, long n) {
    return TWindowMenu_create(pos, n + 1);
}

void ext196_version_menu_fit(Menu196 *m) {
    TWindowMenu_add_item(m, "Ver.2 Episode 2", 6, EP2_VALUE);
    TWindowMenu_fit_size(m);
}

long ext196_version_selected(Menu196 *m) {
    long v = TWindowMenu_get_selected_value(m);
    choice = v == EP2_VALUE;
    return choice ? 1 : v;                               // partie V2 (Ultime permis)
}

void ext196_send_create_game(TProtocol196 *p, const char *name, const char *password, long difficulty,
                             long battle, long challenge, long episode) {
    ext190_episode = choice && !battle && !challenge;
    choice = 0;
    TProtocol_send_create_game(p, name, password, difficulty, battle, challenge, ext190_episode ? 2 : episode);
}

void ext196_join_wait(void) {
    ext190_episode = 0;
    choice = 0;
    lobby_close_all_windows_await_join();
}

}
