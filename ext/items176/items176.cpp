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
    unsigned short model, texture;   // entrées d'ItemModel.afs et d'ItemTexture.afs ; modèle à partir de 0xD1 (phase 187)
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

enum { WEAPONS = 71, SHOP_WEAPONS = 54, SHIELDS = 5, SHIELD_FIRST = 0x3A, WEAPON_LIST = 16, ARMOR_LIST = 21,
       WEAPON_SALE = 3, SHIELD_SALE = 2, UNITS = 6, UNIT_FIRST = 0x44 };

static const Weapon176 weapons[WEAPONS] = {
    { 0x0B, 7, 0xF4, 0xFB, -1, -1, -1, -1, -1, -1, 0 },   // DARK BRIDGE
    { 0x02, 8, 0xF5, 0xFC, 1, -1, 4, 3, -1, -1, 0 },   // FLOWEN'S SWORD
    { 0x02, 9, 0xF5, 0xFC, 1, -1, 4, 3, -1, -1, 0 },   // FLOWEN'S SWORD
    { 0x02, 10, 0xF5, 0xFC, 1, -1, 4, 3, -1, -1, 0 },   // FLOWEN'S SWORD
    { 0x02, 11, 0xF5, 0xFC, 1, -1, 4, 3, -1, -1, 0 },   // FLOWEN'S SWORD
    { 0x01, 8, 0xF6, 0xFD, 1, -1, 4, 3, -1, -1, 0 },   // DB's SWORD
    { 0x01, 9, 0xF6, 0xFD, 1, -1, 4, 3, -1, -1, 0 },   // DB's SWORD
    { 0x10, 7, 0xF7, 0xFE, -1, -1, -1, -1, -1, -1, 0 },   // YASHA
    { 0x10, 8, 0xF8, 0xFF, -1, -1, -1, -1, -1, -1, 0 },   // KAMUI
    { 0x03, 8, 0xF9, 0x100, 1, -1, 3, 2, 3, 2, 0 },   // YAMATO
    { 0x03, 9, 0xFA, 0x101, 1, -1, 3, 2, 3, 2, 0 },   // ASUKA
    { 0x07, 8, 0xFB, 0x102, -1, -1, -1, -1, -1, -1, 3 },   // RED SCORPIO
    { 0x05, 8, 0xFC, 0x103, -1, -1, -1, -1, -1, -1, 0 },   // MAHU
    { 0x07, 9, 0xFD, 0x104, -1, -1, -1, -1, -1, -1, 3 },   // GUILTY LIGHT
    { 0x01, 10, 0xF6, 0xFD, 1, -1, 4, 3, -1, -1, 0 },   // DB's SWORD
    { 0x05, 9, 0xFE, 0x105, 0, -1, -1, -1, -1, -1, 0 },   // GREENILL CARD
    { 0x05, 10, 0xFF, 0x106, 0, -1, -1, -1, -1, -1, 0 },   // REDRIA CARD
    { 0x05, 11, 0x100, 0x107, 0, -1, -1, -1, -1, -1, 0 },   // BLUEFULL CARD
    { 0x05, 12, 0x101, 0x108, 0, -1, -1, -1, -1, -1, 0 },   // PINKAL CARD
    { 0x05, 13, 0x102, 0x109, 0, -1, -1, -1, -1, -1, 0 },   // YELLOWBOZE CARD
    { 0x02, 12, 0xF5, 0xFC, 1, -1, 4, 3, -1, -1, 0 },   // FLOWEN'S SWORD
    { 0x01, 11, 0xF6, 0xFD, 1, -1, 4, 3, -1, -1, 0 },   // DB's SWORD
    { 0x03, 10, 0x103, 0x10A, 1, -1, 3, 2, 3, 2, 0 },   // MUSASHI
    { 0x10, 9, 0x104, 0x10B, -1, -1, -1, -1, -1, -1, 0 },   // SANGE
    { 0x02, 13, 0x105, 0x10C, -1, -1, -1, -1, -1, -1, 0 },   // ZANBA
    { 0x05, 14, 0x106, 0x10D, -1, -1, -1, -1, -1, -1, 0 },   // HITOGATA
    { 0x05, 15, 0x106, 0x10D, -1, -1, -1, -1, -1, -1, 0 },   // DANCING HITOGATA
    { 0x0E, 3, 0x107, 0x10E, -1, -1, 4, 3, 5, 6, 0 },   // PARTISAN of LIGHTNING
    { 0x0D, 3, 0x108, 0x10F, -1, -1, -1, -1, -1, -1, 0 },   // RIKA'S CLAW
    { 0x0D, 4, 0x109, 0x110, -1, -1, 5, 4, 7, 6, 0 },   // NEI'S CLAW
    { 0x07, 10, 0x10A, 0x111, 2, -1, -1, -1, -1, -1, 1 },   // ANGEL HARP
    { 0x03, 11, 0x10B, 0x112, -1, -1, 2, 1, 2, 1, 0 },   // SANGE & YASHA
    { 0x02, 14, 0xF5, 0xFC, 1, -1, 4, 3, -1, -1, 0 },   // FLOWEN'S SWORD
    { 0x02, 15, 0xF5, 0xFC, 1, -1, 4, 3, -1, -1, 0 },   // FLOWEN'S SWORD
    { 0x02, 16, 0xF5, 0xFC, 1, -1, 4, 3, -1, -1, 0 },   // FLOWEN'S SWORD
    { 0x05, 16, 0x10C, 0x113, 3, -1, 2, 1, -1, -1, 0 },   // RAINBOW BATON
    { 0x02, 17, 0xF5, 0xFC, 1, -1, 4, 3, -1, -1, 0 },   // FLOWEN'S SWORD
    { 0x01, 12, 0xF6, 0xFD, 1, -1, 4, 3, -1, -1, 0 },   // DB's SWORD
    { 0x01, 13, 0xF6, 0xFD, 1, -1, 4, 3, -1, -1, 0 },   // DB's SWORD
    { 0x01, 14, 0xF6, 0xFD, 1, -1, 4, 3, -1, -1, 0 },   // DB's SWORD
    { 0x01, 15, 0xF6, 0xFD, 1, -1, 4, 3, -1, -1, 0 },   // DB's SWORD
    { 0x01, 16, 0xF6, 0xFD, 1, -1, 4, 3, -1, -1, 0 },   // DB's SWORD
    { 0x05, 17, 0x10D, 0x114, -1, 1, -1, -1, -1, -1, 0 },   // TALIS
    { 0x05, 18, 0x10E, 0x115, 0, 1, -1, -1, -1, -1, 0 },   // GUARDIANNA
    { 0x05, 19, 0x10F, 0x116, 0, -1, -1, -1, -1, -1, 0 },   // VIRIDIA CARD
    { 0x05, 20, 0x110, 0x117, 0, -1, -1, -1, -1, -1, 0 },   // SKYLY CARD
    { 0x05, 21, 0x111, 0x118, 0, -1, -1, -1, -1, -1, 0 },   // PURPLENUM CARD
    { 0x05, 22, 0x112, 0x119, 0, -1, -1, -1, -1, -1, 0 },   // ORAN CARD
    { 0x05, 23, 0x113, 0x11A, 0, -1, -1, -1, -1, -1, 0 },   // WHITILL CARD
    { 0x07, 11, 0x114, 0x11B, -1, -1, -1, -1, -1, -1, 3 },   // PHOTON LAUNCHER
    { 0x07, 12, 0x115, 0x11C, -1, -1, -1, -1, -1, -1, 1 },   // NUG2000-BAZOOKA
    { 0x0D, 5, 0x116, 0x11D, -1, -1, 2, 1, 4, 3, 0 },   // MORNING GLORY
    { 0x0E, 4, 0x117, 0x11E, 1, 2, 6, 5, 7, 8, 0 },   // DEMOLITION COMET
    { 0x06, 8, 0x118, 0x11F, 1, -1, -1, -1, -1, -1, 2 },   // RUBY BULLET
    { 0x56, 1, 0x128, 0x12F, -1, -1, 2, 1, -1, -1, 0 },   // FATSIA (phase 210)
    { 0x02, 18, 0x129, 0x130, 1, -1, 4, 3, -1, -1, 0 },   // DARK FLOW (phase 212)
    { 0x09, 8, 0x12A, 0x131, -1, -1, -1, -1, -1, -1, 0 },   // DARK METEOR (phase 212)
    { 0x89, 0, 0xFA, 0x101, 1, -1, 3, 2, -1, -1, 0 },   // SWORDS (rang S, phase 277) : modèle de YAMATO/ASUKA
    { 0x8A, 0, 0x114, 0x11B, 2, -1, -1, -1, -1, -1, 3 },   // LAUNCHER : modèle du PHOTON LAUNCHER
    { 0x8B, 0, 0x10D, 0x114, 1, -1, -1, -1, -1, -1, 0 },   // CARDS : modèle de TALIS
    { 0x8D, 0, 0x12B, 0x132, 1, -1, 2, 3, -1, -1, 0 },   // AXE : modèle GC 31 ; KNUCKLE (0x8C) sans modèle : celui du genre
    { 0x07, 13, 0x12C, 0x133, -1, -1, -1, -1, -1, -1, 0 },   // GI GUE BAZOOKA (phase 327)
    { 0x03, 12, 0x12D, 0x134, -1, -1, -1, -1, -1, -1, 0 },   // S-BERILL'S HANDS #0 : objets distincts pour les deux mains (montague327.cpp) (phase 327)
    { 0x03, 13, 0x12E, 0x135, 3, -1, 5, 4, 5, 4, 0 },   // G-ASSASSIN'S SABERS (phase 327)
    { 0x0D, 6, 0x12F, 0x136, -1, -1, -1, -1, -1, -1, 0 },   // BOOMA'S CLAW (phase 327)
    { 0x0D, 7, 0x130, 0x137, -1, -1, -1, -1, -1, -1, 0 },   // GOBOOMA'S CLAW (phase 327)
    { 0x0D, 8, 0x131, 0x138, -1, -1, -1, -1, -1, -1, 0 },   // GIGOBOOMA'S CLAW (phase 327)
    { 0x05, 24, 0x132, 0x139, 1, -1, 2, 3, -1, -1, 0 },   // RAPPY'S FAN (phase 327)
    { 0x05, 25, 0x133, 0x13A, -1, -1, -1, -1, -1, -1, 0 },   // GAL WIND (phase 327)
    { 0x03, 14, 0x12D, 0x134, -1, -1, -1, -1, -1, -1, 0 },   // S-BERILL'S HANDS #1 : modèle de #0 (phase 409)
    { 0x05, 26, 0x134, 0x13B, -1, -1, -1, -1, -1, -1, 0 },   // AMORE ROSE (phase 412)
};

extern "C" const Weapon176 *ext176_find(long group, long variant) {
    long i;
    if (group >= 0x89 && group < 0x8E)
        variant = 0;                       // phase 277 : rang S, data1[2] = spécial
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
        const Weapon176 *w = &weapons[(n + i) * 5 % SHOP_WEAPONS];   // familles mélangées : 5 et 54 premiers entre eux ; FATSIA (rare) non vendue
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
