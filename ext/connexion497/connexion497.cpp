// Phase 497 (docs/dc/643-connexion-fai-auto.md) : la connexion rapide prend le premier réglage FAI complet.
// Pose la connexion de la phase 157 (1, sinon 2), puis lui laisse la main. Aucun complet : 1, donc écran normal.
// @flags -O4

struct ScreenIsp;

extern "C" {
extern long conn157_connexion;                  // ext/connect157/connect157.cpp
long conn157_entry_ok(long e);
void conn157_isp_select(ScreenIsp *s);
}

extern "C" void conn497_isp_select(ScreenIsp *s) {
    conn157_connexion = !conn157_entry_ok(0) && conn157_entry_ok(1) ? 2 : 1;
    conn157_isp_select(s);
}
