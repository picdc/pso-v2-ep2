// @flags -O4
// Phase 351 (docs/dc/461-plafonds-stats.md) : plafonds de stats du GC, sans marquer ni réduire une fiche existante.
//
// player_max_stats (8C2933C8, 9 x 36 octets) : +0x00 plafonds de jeu (GC), +0x14 plafonds de la fiche = le plus haut des
// plafonds du Ver.2 et du GC, écrits par tools/dc/ply243.py. Zéro en +0x14 : table d'origine, rien ne change.
extern "C" {

short *ext351_save_caps(short *max) { return max[10] ? max + 10 : max; }

}
