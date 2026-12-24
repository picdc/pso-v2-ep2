// @unit gift185
// @flags -O4 -cw_inline noauto
// Phase 185 (docs/dc/299-addslot-cadeaux.md) : AddSlot et deux cadeaux du GC, dans la suite des outils de la phase 179.
// La table est contrôlée contre l'ItemPMT du GC par tools/dc/items176.py.
struct ItemData {
    unsigned char type, group, b2, b3, b4, b5;
    unsigned char extra[6];
    unsigned long id;
    long data2;
};
struct Gift185 { unsigned char gift, type, group, b2, weight; };
struct PlyItem {
    char _pad_0000[0x20];
    long item_count;                     // +0x20
};
struct Object {                          // joueur ou objet : seuls les champs lus ici
    char _pad_0000[0x13C];
    struct Object *owner;                // +0x13C (objets)
    char _pad_0140[0x1D8 - 0x140];
    unsigned char slot_count;            // +0x1D8 (armures), écrit dans l'octet 5 des données
    char _pad_01D9[0xBC8 - 0x1D9];
    PlyItem *ply_item;                   // +0xBC8 (joueurs)
    Object *equipped[13];                // +0xBCC
};
extern "C" {
void ItemData_clear(ItemData *it);                                      // 8C1C833C
Object *get_player_by_id(long id);                                      // 8C021EF8
void player_create_inventory_item(Object *p, ItemData *d);              // 8C023BB4
long rand(void);                                                        // 8C12BD28
extern long local_slot;                                                 // 8C428D48
}
// @sym 8C1C833C ItemData_clear
// @sym 8C021EF8 get_player_by_id
// @sym 8C023BB4 player_create_inventory_item
// @sym 8C12BD28 rand
// @sym 8C428D48 local_slot

enum { GIFTS = 26, ADDSLOT = 0x2A, ARMOR = 2, MAX_SLOTS = 4, BAG = 30 };

// 2B : Easter Egg (avec AMORE ROSE, 00 05 1A, depuis la phase 412) ; 2C : Jack-O'-Lantern ; 67 : Christmas Present
static const Gift185 gifts[GIFTS] = {
    { 0x2B, 0x00, 0x0F, 0x03, 14 },
    { 0x2B, 0x00, 0x37, 0x00, 13 },
    { 0x2B, 0x00, 0x47, 0x00, 11 },
    { 0x2B, 0x00, 0x31, 0x00, 11 },
    { 0x2B, 0x00, 0x05, 0x1A, 7 },
    { 0x2B, 0x00, 0x55, 0x00, 11 },
    { 0x2B, 0x00, 0x4A, 0x00, 11 },
    { 0x2B, 0x00, 0x5F, 0x00, 11 },
    { 0x2B, 0x00, 0x61, 0x00, 11 },
    { 0x2C, 0x03, 0x0C, 0x00, 13 },
    { 0x2C, 0x03, 0x0C, 0x01, 13 },
    { 0x2C, 0x03, 0x0C, 0x02, 12 },
    { 0x2C, 0x03, 0x0C, 0x03, 12 },
    { 0x2C, 0x03, 0x0C, 0x04, 12 },
    { 0x2C, 0x03, 0x0C, 0x05, 12 },
    { 0x2C, 0x03, 0x0E, 0x5C, 13 },
    { 0x2C, 0x03, 0x0E, 0x66, 13 },
    { 0x67, 0x03, 0x0E, 0x5D, 15 },
    { 0x67, 0x03, 0x0E, 0x5E, 15 },
    { 0x67, 0x03, 0x0E, 0x60, 15 },
    { 0x67, 0x03, 0x0E, 0x61, 15 },
    { 0x67, 0x03, 0x0E, 0x62, 10 },
    { 0x67, 0x03, 0x0E, 0x63, 7 },
    { 0x67, 0x03, 0x0E, 0x64, 5 },
    { 0x67, 0x03, 0x0E, 0x65, 3 },
    { 0x67, 0x03, 0x0E, 0x5F, 15 },
};

// « Use » grisé : pas d'armure ou quatre emplacements ; pour un cadeau, sac plein (l'objet est créé avant que le cadeau parte).
extern "C" long ext185_usable(Object *p, ItemData *d) {
    if (d->b2 == ADDSLOT)
        return p->equipped[ARMOR] && p->equipped[ARMOR]->slot_count < MAX_SLOTS;
    return p->ply_item->item_count < BAG;
}

// AddSlot agit chez tous les joueurs, chacun sur sa copie de l'armure. Un cadeau est tiré chez celui qui l'ouvre.
extern "C" void ext185_use(Object *self, ItemData *tool) {
    Object *p = self->owner;
    ItemData d;
    long i, r, sum = 0;
    if (tool->b2 == ADDSLOT) {
        if (ext185_usable(p, tool))
            p->equipped[ARMOR]->slot_count++;
        return;
    }
    if (p != get_player_by_id(local_slot))
        return;
    for (i = 0; i < GIFTS; i++) {
        if (gifts[i].gift == tool->b2)
            sum += gifts[i].weight;
    }
    if (!sum)
        return;
    r = rand() % sum;
    for (i = 0; i < GIFTS; i++) {
        if (gifts[i].gift != tool->b2)
            continue;
        r -= gifts[i].weight;
        if (r < 0)
            break;
    }
    ItemData_clear(&d);
    d.type = gifts[i].type;
    d.group = gifts[i].group;
    d.b2 = gifts[i].b2;
    d.id = 0xFFFFFFFF;
    player_create_inventory_item(p, &d);
}
