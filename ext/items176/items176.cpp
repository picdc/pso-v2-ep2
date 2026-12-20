// @unit items176
// @flags -O4
// Phase 176 (docs/dc/292-objets-temple.md) : armes et boucliers GC ajoutés à des groupes du DC.
//
// Le jeu choisit le modèle, la texture et les nœuds photon d'après le groupe de l'arme. Pour les variantes de cette table,
// les fonctions recompilées (core.json) les prennent ici. tools/dc/items176.py compare la table aux fiches du GC.
struct ItemData {
    unsigned char type, group, b2, b3, b4, b5;
    unsigned char extra[6];
    long id;
    long data2;
};
struct Weapon176 {
    unsigned char group, variant;
    unsigned char model;             // entrée d'ItemModel.afs + 1 (item_texture_request retire 1)
    unsigned char texture;           // entrée d'ItemTexture.afs
    signed char photon, photon2;     // nœuds dessinés en photon, -1 = aucun
    signed char trail_base, trail_tip;
    signed char alt_base, alt_tip;   // traînée de la main gauche, -1 = aucune
    signed char shot_node;           // nœud du canon, 0 = celui de la classe
};
extern "C" {
void ItemData_clear(ItemData *it);               // 8C1C833C
extern ItemData shop_equipment_list[16];         // 8C4EC784
extern long shop_equipment_count;                // 8C4EC8C8
extern ItemData shop_armor_items[21];            // 8C4ECA68
extern long shop_armor_count;                    // 8C4ECA60
}
// @sym 8C1C833C ItemData_clear
// @sym 8C4EC784 shop_equipment_list
// @sym 8C4EC8C8 shop_equipment_count
// @sym 8C4ECA68 shop_armor_items
// @sym 8C4ECA60 shop_armor_count

enum { WEAPONS = 17, SHIELDS = 5, SHIELD_FIRST = 0x3A, WEAPON_LIST = 16, ARMOR_LIST = 21,
       WEAPON_SALE = 3, SHIELD_SALE = 2, UNITS = 6, UNIT_FIRST = 0x44 };

static const Weapon176 weapons[WEAPONS] = {
    { 0x0B, 7, 0xE5, 0xEB, -1, -1, -1, -1, -1, -1, 0 },     // DARK BRIDGE
    { 0x02, 8, 0xE6, 0xEC, 1, -1, 4, 3, -1, -1, 0 },        // FLOWEN'S SWORD 3060
    { 0x02, 9, 0xE6, 0xEC, 1, -1, 4, 3, -1, -1, 0 },        // FLOWEN'S SWORD 3067
    { 0x02, 10, 0xE6, 0xEC, 1, -1, 4, 3, -1, -1, 0 },       // FLOWEN'S SWORD 3082
    { 0x02, 11, 0xE6, 0xEC, 1, -1, 4, 3, -1, -1, 0 },       // FLOWEN'S SWORD 3084
    { 0x01, 8, 0xE7, 0xED, 1, -1, 4, 3, -1, -1, 0 },        // DB's SWORD 3067
    { 0x01, 9, 0xE7, 0xED, 1, -1, 4, 3, -1, -1, 0 },        // DB's SWORD 3077
    { 0x10, 7, 0xE8, 0xEE, -1, -1, -1, -1, -1, -1, 0 },     // YASHA
    { 0x10, 8, 0xE9, 0xEF, -1, -1, -1, -1, -1, -1, 0 },     // KAMUI
    { 0x03, 8, 0xEA, 0xF0, 1, -1, 3, 2, 3, 2, 0 },        // YAMATO (phase 178)
    { 0x03, 9, 0xEB, 0xF1, 1, -1, 3, 2, 3, 2, 0 },        // ASUKA
    { 0x07, 8, 0xEC, 0xF2, -1, -1, -1, -1, -1, -1, 3 },    // RED SCORPIO
    { 0x05, 8, 0xED, 0xF3, -1, -1, -1, -1, -1, -1, 0 },    // MAHU
    { 0x07, 9, 0xEE, 0xF4, -1, -1, -1, -1, -1, -1, 3 },    // GUILTY LIGHT (phase 186)
    { 0x01, 10, 0xE7, 0xED, 1, -1, 4, 3, -1, -1, 0 },      // DB's SWORD 3070
    { 0x05, 9, 0xEF, 0xF5, 0, -1, -1, -1, -1, -1, 0 },     // GREENILL CARD
    { 0x05, 10, 0xF0, 0xF6, 0, -1, -1, -1, -1, -1, 0 },    // REDRIA CARD
};

extern "C" const Weapon176 *ext176_find(long group, long variant) {
    long i;
    for (i = 0; i < WEAPONS; i++) {
        if (weapons[i].group == group && weapons[i].variant == variant)
            return &weapons[i];
    }
    return 0;
}

static void put(ItemData *it, long type, long group, long b2) {
    ItemData_clear(it);
    it->type = type;
    it->group = group;
    it->b2 = b2;
}

// Boutiques : à chaque arrivage, quelques objets neufs à tour de rôle, à la place des derniers articles tirés. Au niveau
// 200 les deux listes sont déjà pleines (16 et 21 places) : les vendre tous d'un coup viderait la boutique du reste.
static unsigned long arrivals[2];

extern "C" void ext176_sell_weapons(void) {
    long i, n = arrivals[0]++ * WEAPON_SALE;
    if (shop_equipment_count > WEAPON_LIST - WEAPON_SALE)
        shop_equipment_count = WEAPON_LIST - WEAPON_SALE;
    for (i = 0; i < WEAPON_SALE; i++) {
        const Weapon176 *w = &weapons[(n + i) * 4 % WEAPONS];        // familles mélangées : 4 et 17 sont premiers entre eux
        put(&shop_equipment_list[shop_equipment_count++], 0, w->group, w->variant);
    }
}

extern "C" void ext176_sell_shields(void) {
    long i, n = arrivals[1]++ * SHIELD_SALE;
    if (shop_armor_count > ARMOR_LIST - SHIELD_SALE - 1)
        shop_armor_count = ARMOR_LIST - SHIELD_SALE - 1;
    for (i = 0; i < SHIELD_SALE; i++)
        put(&shop_armor_items[shop_armor_count++], 1, 2, SHIELD_FIRST + (n + i) % SHIELDS);
    put(&shop_armor_items[shop_armor_count++], 1, 3, UNIT_FIRST + (arrivals[1] - 1) % UNITS);     // phase 177
}
