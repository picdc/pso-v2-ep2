// Phase 143, I2 (docs/248-interface-gc-1.md §3.4) : TWindowCost dans la boutique d'outils du DC.
//
// GC : les listes d'achat (outils, équipement) et de vente créent une TWindowCost à côté de la meseta et y
// posent le prix de l'article sous le curseur, seulement à partir de trois joueurs en écran partagé (la
// liste est alors trop étroite pour le prix). Le DC n'a qu'un joueur par console : la règle GC n'y crée
// jamais la fenêtre. Ce branchement l'active pour un joueur, dans la liste d'achat d'outils seulement
// (TShopItemListWindow, vtable 8C27D6B8) : écart assumé, documenté, activable à part (cost.json).
//
// Branchements : slot 0 (destructeur, 8C188B08) et slot 5 (update_state, 8C188BA8) de la vtable.
// Champs DC (preuve tests/mwshc/units/TShopItemListWindow.cpp) : état +0x24, liste +0x2C, articles de
// 0x14 octets en +0x58, prix en +0x10 de l'article (-1 : absent de la liste).
// @flags -O4
#include "include/ui143.h"

extern "C" {
void TShopItemListWindow_update_state(void *w);          // 8C188BA8
void *TShopItemListWindow_dtor(void *w, short del);      // 8C188B08
long TWindowMenuIconLine_get_cursor_value(void *m);      // 8C1CE200

struct TCost;
TCost *TWindowCost_create(float x, float y, const char *label, TCost **owner_ref);
void TWindowCost_set(TCost *c, unsigned long v);
}

static TCost *shop_cost;             // la fenêtre de prix, ou 0
static void *shop_cost_owner;        // la liste d'achat qui l'a créée
static long shop_cost_index;         // article montré

static const char cost_label[] = "Price";

static inline long shop_state(void *w) { return *(long *)((char *)w + 0x24); }
static inline void *shop_list(void *w) { return *(void **)((char *)w + 0x2C); }
static inline long shop_price(void *w, long i) { return *(long *)((char *)w + 0x58 + i * 0x14 + 0x10); }

extern "C" void ext_shop_item_list_update_state(void *w) {
    TShopItemListWindow_update_state(w);
    void *list = shop_list(w);
    long st = shop_state(w);
    if (list == 0 || st == 3 || st == 8)
        return;
    if (shop_cost && shop_cost_owner != w) {
        TWindowBase_close_and_destroy(shop_cost);
        shop_cost = 0;
    }
    if (shop_cost == 0) {
        // sous la fenêtre de meseta des boutiques (26, 308, hauteur 53)
        shop_cost = TWindowCost_create(26.0f, 361.0f, cost_label, &shop_cost);
        shop_cost_owner = w;
        shop_cost_index = -1;
        if (shop_cost == 0)
            return;
    }
    long v = TWindowMenuIconLine_get_cursor_value(list);
    if (v != shop_cost_index && v >= 0 && v < 18) {
        shop_cost_index = v;
        long price = shop_price(w, v);
        if (price > 0)
            TWindowCost_set(shop_cost, price);
    }
}

extern "C" void *ext_shop_item_list_dtor(void *w, short del) {
    if (shop_cost && shop_cost_owner == w) {
        TWindowBase_close_and_destroy(shop_cost);
        shop_cost = 0;
        shop_cost_owner = 0;
    }
    return TShopItemListWindow_dtor(w, del);
}
