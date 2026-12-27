// @unit loot462
// @flags -O4
// Phase 462 (docs/dc/602-plusieurs-rares-etude.md) : plusieurs rares par monstre. La table des rares garde un rare par monstre ; les autres
// sont des lignes de la liste des caisses dont la zone vaut 0x80 + monstre (jamais une zone : le code des caisses les ignore).
// Un seul nombre au sort pour toute la liste, chances mises bout à bout, comme newserv (ItemCreator).
extern "C" {
struct TItemDrop;
struct RareTable { unsigned char *enemy_items; long count; unsigned char *areas; unsigned char *items; };
extern RareTable *item_drop_rare_table;
unsigned long item_drop_rand_int(TItemDrop *d, unsigned long n, long stream);
long item_drop_create_rare_item(TItemDrop *d, unsigned char *rare, unsigned char *item);
void item_drop_generate_weapon_grind(TItemDrop *d, unsigned char *item, long grind);
void item_drop_generate_weapon_bonuses(TItemDrop *d, unsigned char *item, long area);
void item_drop_set_unidentified_flag(TItemDrop *d, unsigned char *item);
void item_drop_generate_armor_slots_and_bonuses(TItemDrop *d, unsigned char *item);
void item_drop_generate_mag_variances(TItemDrop *d, unsigned char *item);
void item_drop_clear_tool_if_invalid(TItemDrop *d, unsigned char *item);
void item_drop_set_tool_amount_to_1(TItemDrop *d, unsigned char *item);
}
// @sym 8C516410 item_drop_rare_table
// @sym 8C219CC8 item_drop_rand_int
// @sym 8C219200 item_drop_create_rare_item
// @sym 8C21943C item_drop_generate_weapon_grind
// @sym 8C219488 item_drop_generate_weapon_bonuses
// @sym 8C219594 item_drop_set_unidentified_flag
// @sym 8C219680 item_drop_generate_armor_slots_and_bonuses
// @sym 8C219718 item_drop_generate_mag_variances
// @sym 8C21976C item_drop_clear_tool_if_invalid
// @sym 8C21974C item_drop_set_tool_amount_to_1

#define EN_PLUS 0x80

extern "C" long ext462_rare(TItemDrop *d, long type, unsigned char *item) {
    RareTable *t = item_drop_rare_table;
    unsigned char *row = t->enemy_items + type * 4;
    long zone = EN_PLUS + type, k = 0;
    unsigned long r, w;
    while (k < t->count && t->areas[k] != zone)
        k++;
    if (k >= t->count)
        return item_drop_create_rare_item(d, row, item);        // un seul rare : le tirage du jeu
    r = item_drop_rand_int(d, 0xFFFFFFFF, 6);
    for (;;) {
        if (row[0]) {
            long shift = (row[0] >> 3) - 4;
            w = (2 << (shift < 0 ? 0 : shift)) * ((row[0] & 7) + 7);
            if (r < w)
                break;
            r -= w;
        }
        while (k < t->count && t->areas[k] != zone)
            k++;
        if (k >= t->count)
            return 0;
        row = t->items + 4 * k++;
    }
    item[0] = row[1];                                           // la suite : celle de item_drop_create_rare_item
    item[1] = row[2];
    item[2] = row[3];
    switch (item[0]) {
    case 0:
        item_drop_generate_weapon_grind(d, item, item_drop_rand_int(d, 5, 7));
        item_drop_generate_weapon_bonuses(d, item, item_drop_rand_int(d, 10, 7));
        item_drop_set_unidentified_flag(d, item);
        break;
    case 1:
        item_drop_generate_armor_slots_and_bonuses(d, item);
        break;
    case 2:
        item_drop_generate_mag_variances(d, item);
        break;
    case 3:
        item_drop_clear_tool_if_invalid(d, item);
        item_drop_set_tool_amount_to_1(d, item);
        break;
    }
    return 1;
}
