// @flags -O4
// Phase 352 (docs/dc/462-regles-combat.md) : règles GC 10 et 12 à 14, combat. Hors ligne seulement. La règle 11 est dans
// ext/regle236 (mêmes fonctions). En ligne, le Ver.2 est gardé : chaque console refait les calculs.
//
// 10 : bonus % sur l'ATP minimale de l'arme seule (GC 80014180), que Shifta et Jellen n'augmentent plus (GC 80018A08).
// 12 : poison, PV / 150 + 0, 2, 5, 10 selon la difficulté (GC 80017218 ; Ver.2 : PV / 450).
// 13 : précision à distance, -distance / 300, Rangers exemptés (GC 80015E60 ; Ver.2 : -distance / 500 pour tous).
// 36 : critique d'un joueur sur 500 dans les quatre difficultés, celui d'un monstre sur 200 (GC 80014180 ; Ver.2 : 500 en
//      Ultimate seulement ; phase 431, doc 551).
// 14 : piège d'androïde, dégâts selon le niveau et la zone (GC 8017035C, table 80441F90 ; Ver.2 : selon la difficulté).
#include "include/regles.h"

extern "C" {

long is_sequence_online(void);          // 8C034CE4
long get_current_map_area(void);
extern long difficulty;                 // 8C480EC0
extern long current_map_variation;
// @sym 8C032B10 get_current_map_area
// @sym 8C45C908 current_map_variation

#define FIELD(p, t, off) (*(t *)((char *)(p) + (off)))
static long offline(unsigned char rule) { return rule && !is_sequence_online(); }

static const short ext352_poison_add[4] = { 0, 2, 5, 10 };                      // GC 8043330C
static const float ext352_trap_zone[11] = { 0.0f, 1.0f, 1.0f, 1.15f, 1.15f, 1.15f, 1.3f, 1.3f, 1.45f, 1.45f, 1.45f };

// Règle 10. Part de l'attaque (déjà x 0,2) qui ne prend pas le bonus %.
float ext352_plain_part(float atk, long atp_lo) {
    if (offline(regle(10))) return atk - (float)atp_lo * 0.2f;
    return 0.0f;
}

// Règle 10. ATP sur laquelle Shifta et Jellen agissent.
short ext352_boosted_atp(long own, long atp_lo) {
    if (offline(regle(10))) return own;
    return own + atp_lo;
}

// Règle 36. Le tirage du critique porte-t-il sur 500 ? dc : réponse du Ver.2.
long ext352_critical_500(void *attacker, long dc) {
    if (!offline(regle(36))) return dc;
    return FIELD(attacker, unsigned short, 0x20) < 0x1000;
}

// Règle 12.
long ext352_poison(long hp) {
    long n;
    if (!offline(regle(12))) {
        n = (short)((float)hp * 0.0022222223f);
        return n < 1 ? 1 : n;
    }
    n = (short)((float)hp * 0.0066666668f);
    if (n < 1) n = 1;
    return n + ext352_poison_add[difficulty & 3];
}

// Règle 13. +0x20 : identifiant (joueur < 0x1000) ; +0x818 : classe, 0x40 = Ranger.
float ext352_distance_loss(void *attacker) {
    if (!offline(regle(13))) return 0.002f;
    if (FIELD(attacker, unsigned short, 0x20) < 0x1000 && (FIELD(attacker, unsigned long, 0x818) & 0x40)) return 0.0f;
    return 0.0033333334f;
}

// Zones de l'épisode 2 : une seule zone (0x12) ici, 18 sur GC (0x12 à 0x23). Facteur selon la variante de carte.
static float ext352_trap_ep2(long v) {
    if (v <= 5) return 1.3f;                        // Montagne, Jungle, Côte
    if (v >= 9 && v <= 12 || v == 23 || v == 24) return 1.0f;       // Temple ; 23, 24 : cartes _02 (quêtes)
    if (v >= 13 && v <= 16 || v == 25 || v == 26) return 1.15f;     // Vaisseau ; 25, 26 : cartes _02
    if (v == 17 || v >= 19 && v <= 22 || v == 27 || v == 28 || v == 29) return 1.45f;   // Tour, Fonds marins, Côte de nuit
    return 0.0f;                                    // arènes, Labo
}

// Règle 14. p : poseur du piège ; +0x184 : stats, niveau (à partir de 0) en +0x18.
float ext352_trap(void *p, float dc) {
    float zone;
    long area;
    area = get_current_map_area();
    if (!offline(regle(14))) {
        if (area != 0x12) return dc;                // le Ver.2 n'a pas de facteur pour cette zone : dégâts nuls (phase 369)
        return ((float)difficulty * 2.0f + 1.0f) * (ext352_trap_ep2(current_map_variation) * 700.0f);
    }
    if (area == 0x12) zone = ext352_trap_ep2(current_map_variation);
    else if (area >= 0 && area <= 10) zone = ext352_trap_zone[area];
    else zone = 0.0f;
    return 700.0f * zone * 2.0f * ((float)FIELD(FIELD(p, void *, 0x184), long, 0x18) * 0.01f + 0.1f);
}

}
