// Phase 161 (docs/dc/264-montagne-corrigee.md) : corrections de la Montagne (zone 0x12) après l'essai de la
// phase 154 dans Flycast (docs/dc/256-ennemis-ep2-2.md §8).
//   1. caisses : TOContainerAncient_load_assets (8C1E42A0) ne connaît que les zones 0x10 et 0x11 ; son pointeur vers
//      get_current_map_area rend ici 0x11 pour les zones nouvelles (la zone 0x11 garde son modèle) ;
//   2. tampon de sommets translucides : agrandi par core.json (0xB0000 -> 0xF0000 octets) ; garde-fou : un élément
//      animé du décor (feuillage) n'est plus dessiné si la liste dépasse TRANS_LIMIT, le reste revient aux ennemis,
//      aux effets et à l'interface ;
//   3. étage : les trois fonctions d'étage du joueur rendent la zone hors mode défi, alors que tout le jeu compare
//      le champ +0x37C à current_floor. Pour une zone nouvelle (> 0x11) elles rendent current_floor ; sinon la règle
//      d'origine est gardée ;
//   4. nom sous le viseur : voir core.json (TWindowLockOn::build_enemy appelle get_name, slot 13).
// @flags -O4

extern "C" {
long get_current_map_area(void);                                        // 8C032B10
void njCnkEasyDrawMotion(void *object, void *motion, float frame);      // 8C3B947A
extern long ver2_features_enabled;                                      // 8C2EE530
extern void *challenge_mode_ctrl;                                       // 8C527F40
extern long current_floor;                                              // 8C45C904
extern unsigned long *_nj_vertex_buffer_;                               // 8C58CFFC
// @sym 8C032B10 get_current_map_area
// @sym 8C3B947A njCnkEasyDrawMotion
// @sym 8C2EE530 ver2_features_enabled
// @sym 8C527F40 challenge_mode_ctrl
// @sym 8C45C904 current_floor
// @sym 8C58CFFC _nj_vertex_buffer_

#define LAST_AREA 0x11                  // dernière zone du jeu d'origine
#define TRANS_LIMIT 0xD0000             // 208 Kio sous la fin de la liste translucide (0x104000, phase 308)

long ext161_asset_area(void) {
    long a = get_current_map_area();
    return a > LAST_AREA ? LAST_AREA : a;
}

long ext161_player_floor(void) {
    long a = get_current_map_area();
    if (a > LAST_AREA || (ver2_features_enabled && challenge_mode_ctrl))
        return current_floor;
    return a;
}

void ext161_player_update_floor(char *p) {
    *(long *)(p + 0x37C) = ext161_player_floor();
}

long ext161_player_is_in_current_area(char *p) {
    return ext161_player_floor() == *(long *)(p + 0x37C);
}

// Octets déjà écrits dans la liste translucide : pointeur d'écriture (+8) moins début de la liste (-0x20).
unsigned long ext161_trans_used(void) {
    unsigned long *v = _nj_vertex_buffer_;
    return (v[2] & 0x1FFFFFFF) - (v[-8] & 0x1FFFFFFF);
}

unsigned long ext161_skipped;           // éléments non dessinés depuis le démarrage (relevé par les essais)

void ext161_draw_motion(void *object, void *motion, float frame) {
    if (ext161_trans_used() < TRANS_LIMIT)
        njCnkEasyDrawMotion(object, motion, frame);
    else
        ext161_skipped++;
}
}
