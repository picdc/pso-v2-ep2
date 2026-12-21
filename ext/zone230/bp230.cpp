// Phase 230, isolé en phase 234 (docs/dc/354-module-fonds-marins.md) : fiches de combat GC du Dolmolm et du Dolmdarl.
// Les tables ext145_bp_* sont des données de ext/enemy145/dolmolm.cpp : cette fonction va dans le même module qu'elle (le
// résident ne doit pas lire une donnée de module).
// @flags -O4
extern "C" {

extern long ext145_bp_stats[2], ext145_bp_attack[2], ext145_bp_resist[2], ext145_bp_move[2];

// BattleParamEntry_lab.dat (GC) : Dolmolm, Dolmdarl ; mouvement : la même fiche que la résistance
static const long gc_stats[2] = { 0x4F, 0x50 }, gc_attack[2] = { 0x54, 0x55 }, gc_resist[2] = { 0x4E, 0x4F };

void ext230_dolm_bp(void) {
    for (long k = 0; k < 2; k++) {
        ext145_bp_stats[k] = gc_stats[k];
        ext145_bp_attack[k] = gc_attack[k];
        ext145_bp_resist[k] = ext145_bp_move[k] = gc_resist[k];
    }
}

}
