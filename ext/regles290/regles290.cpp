// @flags -O4
// Phase 290 (docs/dc/402-prix-rares.md) : règle GC 25, objets rares vendus 10 mésètes.
//
//   GC 8010E180 (item_compute_price) : arme non identifiée, 8 ; arme rare, 80 ; armure, bouclier ou unité rare, 80
//   (8010E14C : étoiles >= 9). La boutique paie le huitième : 1 et 10 mésètes.
//   Ver.2 8C1C8370 : arme non identifiée, 1 ; rares : formule complète.
//   8C1C8370 sert aussi au prix d'achat : nos boutiques vendent des armes rares du GC (phase 176). On ne touche donc que
//   le prix de vente : 8C164128 entity_item_get_price, appelée par la seule liste de vente (8C106E34, prix / 8).
#include "include/regles.h"

extern "C" {

struct ItemData { unsigned char data1[12]; long id; long data2; };
long item_compute_price(ItemData *d);                  // 8C1C8370
long item_is_rare(ItemData *d);                        // 8C1C8564
// @sym 8C1C8370 item_compute_price
// @sym 8C1C8564 item_is_rare

long ext290_sale_price(ItemData *d) {
    if (regle(25)) {
        if (d->data1[0] == 0 && (d->data1[4] & 0x80))
            return 8;
        if (d->data1[0] <= 1 && item_is_rare(d))
            return 80;
    }
    return item_compute_price(d);
}

}
