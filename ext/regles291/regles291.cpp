// @flags -O4
// Phase 291 (docs/dc/403-mags.md) : règles GC 26 et 27, mags.
//
//   26 : invincibilité du mag bornée à 900 images. GC 8011318C : ((synchro + QI) / 3 + 40) * 30, puis « > 900 → 900 ».
//        Ver.2 8C07DD04 : même formule, sans borne (jusqu'à 4 380 images).
//   27 : déclencheur « PV bas ». GC 80112904 : PV * 10 < PV max, et PV max <= 5 * coup, le coup étant la baisse des PV
//        depuis l'image précédente (gardée dans le mag, +0x1DC). Ver.2 8C07E398 : PV max / PV > 10 seulement.
//        Le mag du Ver.2 n'a pas de champ pour les PV précédents : petite table ici, une case par mag (8 au plus).
//   Les deux recompilées de leur preuve (tests/mwshc/units/TItemMag.cpp).
//   Phase 440 (docs/dc/572) : déclencheur « boss » du mag. Tous les étages de l'épisode 2 sont en zone 0x12 : le mag n'y voyait
//        jamais de changement. Il garde maintenant l'étage quand la zone dépasse 0x11, et demande au jeu si c'est un boss (GC 80112904).
#include "include/regles.h"

extern "C" {

long get_current_map_area(void);                                                // 8C032B10
extern unsigned long current_floor;                                             // 8C45C904
// @sym 8C032B10 get_current_map_area
// @sym 8C45C904 current_floor

long ext291_mag_area(void) {
    long a = get_current_map_area();
    return a > 0x11 ? current_floor : a;
}

long ext291_frames_cap(void) {
    return regle(26) ? 900 : 0x7FFFFFFF;
}

struct Last291 { const void *mag; long hp; };
static Last291 last291[8];
static unsigned long next291;

// PV bas, appelée à chaque passage (les PV précédents suivent même sans la règle) ; hp > 0 testé par l'appelant.
long ext291_low_hp(const void *mag, long hp, long max_hp) {
    Last291 *s = 0;
    long i, hit = 0;
    for (i = 0; i < 8; i++) {
        if (last291[i].mag == mag) {
            s = &last291[i];
            break;
        }
    }
    if (!s) {
        s = &last291[next291++ & 7];
        s->mag = mag;
        s->hp = hp;
    }
    if (hp < s->hp)
        hit = s->hp - hp;
    s->hp = hp;
    if (hp <= 0)
        return 0;
    if (!regle(27))
        return max_hp / hp > 10;
    return hp * 10 < max_hp && max_hp <= hit * 5;
}

}
