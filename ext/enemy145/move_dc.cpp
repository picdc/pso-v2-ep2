// Phase 145 (docs/250-ennemi-ep2-1.md) : sans table de mouvement générée, le Dolmolm prend les entrées de
// mouvement DC du Gobooma et du Gigobooma (rayon de danse nul : pas de danse). tools/enemy145.py remplace
// ce fichier par une table tirée de BattleParamEntry_lab.dat du disque GC (hors dépôt).
// @flags -O4
extern "C" const unsigned long *const ext145_move_table = 0;
