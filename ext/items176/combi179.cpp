// @unit combi179
// @flags -O4
// Phase 179 (docs/dc/295-combinaisons.md) : combinaisons d'objets du GC. Un outil remplace la pièce équipée qui va avec lui.
// La table est contrôlée contre l'ItemPMT du GC par tools/dc/items176.py.
struct ItemData {
    unsigned char type, group, b2, b3, b4, b5;
    unsigned char extra[6];
    unsigned long id;
    long data2;
};
struct Combi179 {
    unsigned char tool;                  // variante DC de l'outil (03 0E xx)
    unsigned char from[3], to[3];
    unsigned char grind, level;          // 0xFF : sans condition ; level compté à partir de 1
};
struct Object {                          // joueur ou objet : seuls les champs lus ici
    char _pad_0000[0x18];
    unsigned long *vtable;               // +0x18
    char _pad_001C[0x13C - 0x1C];
    struct Object *owner;                // +0x13C (objets)
    char _pad_0140[0xBCC - 0x140];
    void *equipped[13];                  // +0xBCC (joueurs) ; unités : 9 à 12
};
extern "C" {
void ItemData_clear(ItemData *it);                                      // 8C1C833C
Object *TItemObject_create(ItemData *d);                                // 8C0E74E0
Object *get_player_by_id(long id);                                      // 8C021EF8
long player_check_item_requirements(Object *p, ItemData *d, unsigned long *req);     // 8C16380C
void player_send_unequip_item(Object *p, unsigned long id);             // 8C022538
void player_send_delete_inventory_item(Object *p, unsigned long id, long n);         // 8C02330C
void player_create_inventory_item(Object *p, ItemData *d);              // 8C023BB4
void player_send_equip_item(Object *p, unsigned long id, long slot);    // 8C02231C
long ext185_usable(Object *p, ItemData *d);                             // gift185.cpp : AddSlot et cadeaux
void ext185_use(Object *self, ItemData *tool);
extern long local_slot;                                                 // 8C428D48
extern ItemData shop_tool_list[18];                                     // 8C4ECC20
extern long shop_tool_count;                                            // 8C4ECD88
}
// @sym 8C1C833C ItemData_clear
// @sym 8C0E74E0 TItemObject_create
// @sym 8C021EF8 get_player_by_id
// @sym 8C16380C player_check_item_requirements
// @sym 8C022538 player_send_unequip_item
// @sym 8C02330C player_send_delete_inventory_item
// @sym 8C023BB4 player_create_inventory_item
// @sym 8C02231C player_send_equip_item
// @sym 8C428D48 local_slot
// @sym 8C4ECC20 shop_tool_list
// @sym 8C4ECD88 shop_tool_count

enum { COMBIS = 50, TOOLS = 29, TOOL_FIRST = 0x25, GIFT_FIRST = 0x2A, GIFT_LAST = 0x2C, TOOL_LIST = 18, NONE = 0xFF, VTABLE = 45, USE = 44 };

static const Combi179 combis[COMBIS] = {
    { 0x3B, { 0x00, 0x05, 0x00 }, { 0x00, 0x05, 0x10 }, 20, 100 },      // Magic Stone "Iritista" : Slicer -> RAINBOW BATON
    { 0x3B, { 0x00, 0x05, 0x01 }, { 0x00, 0x05, 0x10 }, 20, 110 },      // Magic Stone "Iritista" : Spinner -> RAINBOW BATON
    { 0x3B, { 0x00, 0x05, 0x02 }, { 0x00, 0x05, 0x10 }, 15, 120 },      // Magic Stone "Iritista" : Cutter -> RAINBOW BATON
    { 0x3B, { 0x00, 0x05, 0x03 }, { 0x00, 0x05, 0x10 }, 15, 130 },      // Magic Stone "Iritista" : Sawcer -> RAINBOW BATON
    { 0x3B, { 0x00, 0x05, 0x04 }, { 0x00, 0x05, 0x10 }, 10, 140 },      // Magic Stone "Iritista" : Diska -> RAINBOW BATON
    { 0x3F, { 0x00, 0x2F, 0x00 }, { 0x00, 0x2F, 0x01 }, 25, 100 },    // Blue-black stone : MONKEY KING BAR -> BLACK KING BAR
    { 0x3C, { 0x00, 0x38, 0x00 }, { 0x00, 0x30, 0x00 }, 255, 100 },      // Syncesta : LAVIS BLADE -> DOUBLE CANNON
    { 0x3C, { 0x00, 0x30, 0x00 }, { 0x00, 0x1F, 0x00 }, 255, 100 },      // Syncesta : DOUBLE CANNON -> LAVIS CANNON
    { 0x3C, { 0x00, 0x1F, 0x00 }, { 0x00, 0x38, 0x00 }, 255, 100 },      // Syncesta : LAVIS CANNON -> LAVIS BLADE
    { 0x40, { 0x00, 0x56, 0x00 }, { 0x00, 0x5D, 0x00 }, 255, 100 },   // Magic Water : PLANTAIN LEAF -> PLANTAIN FAN
    { 0x41, { 0x01, 0x01, 0x1D }, { 0x01, 0x01, 0x20 }, 255, 255 },   // Parasitic cell Type D : STINK FRAME -> PARASITE WEAR:De Rol
    { 0x41, { 0x01, 0x01, 0x20 }, { 0x01, 0x01, 0x21 }, 255, 255 },   // Parasitic cell Type D : PARASITE WEAR:De Rol -> PARASITE WEAR:Nelgal
    { 0x41, { 0x01, 0x01, 0x21 }, { 0x01, 0x01, 0x22 }, 255, 255 },   // Parasitic cell Type D : PARASITE WEAR:Nelgal -> PARASITE WEAR:Vajulla
    { 0x41, { 0x01, 0x01, 0x22 }, { 0x01, 0x01, 0x2F }, 255, 255 },   // Parasitic cell Type D : PARASITE WEAR:Vajulla -> VIRUS ARMOR:Lafuteria
    { 0x25, { 0x00, 0x0A, 0x00 }, { 0x00, 0x4F, 0x00 }, 55, 100 },      // magic rock "Moola" : Cane -> SUMMIT MOON
    { 0x25, { 0x00, 0x0A, 0x01 }, { 0x00, 0x4F, 0x00 }, 40, 110 },      // magic rock "Moola" : Stick -> SUMMIT MOON
    { 0x25, { 0x00, 0x0A, 0x02 }, { 0x00, 0x4F, 0x00 }, 25, 120 },      // magic rock "Moola" : Mace -> SUMMIT MOON
    { 0x25, { 0x00, 0x0A, 0x03 }, { 0x00, 0x4F, 0x00 }, 10, 130 },      // magic rock "Moola" : Club -> SUMMIT MOON
    { 0x25, { 0x01, 0x01, 0x1C }, { 0x01, 0x01, 0x31 }, 255, 255 },      // magic rock "Moola" : SPIRIT GARMENT -> AURA FIELD
    { 0x3D, { 0x00, 0x0C, 0x00 }, { 0x00, 0x5C, 0x00 }, 15, 100 },      // Star Amplifier : Wand -> TWINKLE STAR
    { 0x3D, { 0x00, 0x0C, 0x01 }, { 0x00, 0x5C, 0x00 }, 15, 110 },      // Star Amplifier : Staff -> TWINKLE STAR
    { 0x3D, { 0x00, 0x0C, 0x02 }, { 0x00, 0x5C, 0x00 }, 10, 120 },      // Star Amplifier : Baton -> TWINKLE STAR
    { 0x3D, { 0x00, 0x0C, 0x03 }, { 0x00, 0x5C, 0x00 }, 10, 130 },      // Star Amplifier : Scepter -> TWINKLE STAR
    { 0x3D, { 0x01, 0x01, 0x1C }, { 0x01, 0x01, 0x30 }, 255, 255 },      // Star Amplifier : SPIRIT GARMENT -> BRIGHTNESS CIRCLE
    { 0x3A, { 0x00, 0x05, 0x0E }, { 0x00, 0x05, 0x0F }, 9, 100 },      // Book of HITOGATA : HITOGATA -> DANCING HITOGATA
    { 0x26, { 0x00, 0x06, 0x00 }, { 0x00, 0x1C, 0x00 }, 255, 50 },      // Parts of EGG BLASTER : Handgun -> EGG BLASTER
    { 0x26, { 0x00, 0x06, 0x01 }, { 0x00, 0x1C, 0x00 }, 255, 60 },      // Parts of EGG BLASTER : Autogun -> EGG BLASTER
    { 0x26, { 0x00, 0x06, 0x02 }, { 0x00, 0x1C, 0x00 }, 255, 70 },      // Parts of EGG BLASTER : Lockgun -> EGG BLASTER
    { 0x26, { 0x00, 0x06, 0x03 }, { 0x00, 0x1C, 0x00 }, 255, 80 },      // Parts of EGG BLASTER : Railgun -> EGG BLASTER
    { 0x26, { 0x00, 0x06, 0x04 }, { 0x00, 0x1C, 0x00 }, 255, 90 },      // Parts of EGG BLASTER : Raygun -> EGG BLASTER
    { 0x27, { 0x01, 0x02, 0x3A }, { 0x01, 0x02, 0x3F }, 255, 255 },      // Amplifier of Resta : RECOVERY BARRIER -> RESTA MERGE
    { 0x2D, { 0x01, 0x02, 0x3A }, { 0x01, 0x02, 0x42 }, 255, 255 },      // Amplifier of Anti : RECOVERY BARRIER -> ANTI MERGE
    { 0x2E, { 0x01, 0x02, 0x3B }, { 0x01, 0x02, 0x43 }, 255, 255 },      // Amplifier of Shifta : ASSIST BARRIER -> SHIFTA MERGE
    { 0x31, { 0x01, 0x02, 0x3B }, { 0x01, 0x02, 0x46 }, 255, 255 },      // Amplifier of Deband : ASSIST BARRIER -> DEBAND MERGE
    { 0x2F, { 0x01, 0x02, 0x3C }, { 0x01, 0x02, 0x44 }, 255, 255 },      // Amplifier of Foie : RED BARRIER -> FOIE MERGE
    { 0x32, { 0x01, 0x02, 0x3C }, { 0x01, 0x02, 0x47 }, 255, 255 },      // Amplifier of Gifoie : RED BARRIER -> GIFOIE MERGE
    { 0x33, { 0x01, 0x02, 0x3C }, { 0x01, 0x02, 0x48 }, 255, 255 },      // Amplifier of Rafoie : RED BARRIER -> RAFOIE MERGE
    { 0x28, { 0x01, 0x02, 0x3D }, { 0x01, 0x02, 0x40 }, 255, 255 },      // Amplifier of Barta : BLUE BARRIER -> BARTA MERGE
    { 0x30, { 0x01, 0x02, 0x3D }, { 0x01, 0x02, 0x45 }, 255, 255 },      // Amplifier of Gibarta : BLUE BARRIER -> GIBARTA MERGE
    { 0x35, { 0x01, 0x02, 0x3D }, { 0x01, 0x02, 0x4A }, 255, 255 },      // Amplifier of Rabarta : BLUE BARRIER -> RABARTA MERGE
    { 0x29, { 0x01, 0x02, 0x3E }, { 0x01, 0x02, 0x41 }, 255, 255 },      // Amplifier of Zonde : YELLOW BARRIER -> ZONDE MERGE
    { 0x37, { 0x01, 0x02, 0x3E }, { 0x01, 0x02, 0x4C }, 255, 255 },      // Amplifier of Gizonde : YELLOW BARRIER -> GIZONDE MERGE
    { 0x38, { 0x01, 0x02, 0x3E }, { 0x01, 0x02, 0x4D }, 255, 255 },      // Amplifier of Razonde : YELLOW BARRIER -> RAZONDE MERGE
    { 0x34, { 0x01, 0x02, 0x3C }, { 0x01, 0x02, 0x49 }, 255, 255 },      // Amplifier of Red : RED BARRIER -> RED MERGE
    { 0x36, { 0x01, 0x02, 0x3D }, { 0x01, 0x02, 0x4B }, 255, 255 },      // Amplifier of Blue : BLUE BARRIER -> BLUE MERGE
    { 0x39, { 0x01, 0x02, 0x3E }, { 0x01, 0x02, 0x4E }, 255, 255 },      // Amplifier of Yellow : YELLOW BARRIER -> YELLOW MERGE
    { 0x3E, { 0x00, 0x15, 0x00 }, { 0x00, 0x15, 0x01 }, 9, 255 },     // Photon Booster : FLAME VISIT -> BURNING VISIT
    { 0x3E, { 0x00, 0x4E, 0x00 }, { 0x00, 0x4E, 0x01 }, 9, 255 },     // Photon Booster : PANZER FAUST -> IRON FAUST
    { 0x3E, { 0x00, 0x45, 0x00 }, { 0x00, 0x45, 0x01 }, 9, 255 },     // Photon Booster : FROZEN SHOOTER -> SNOW QUEEN
    { 0x3E, { 0x00, 0x6D, 0x00 }, { 0x00, 0x6D, 0x01 }, 20, 255 },    // Photon Booster : MASER BEAM -> POWER MASER
};

static void read_item(void *it, ItemData *d) {
    ItemData_clear(d);
    ((long (*)(void *, ItemData *))((Object *)it)->vtable[0x84 / 4])(it, d);
}

static long is_gift(ItemData *d) { return d->b2 >= GIFT_FIRST && d->b2 <= GIFT_LAST; }

static long is_tool(ItemData *d) {
    return d->type == 3 && d->group == 0x0E && d->b2 >= TOOL_FIRST && d->b2 < TOOL_FIRST + TOOLS;
}

// L'entrée qui s'applique, et la pièce équipée dans « piece ». Comme sur GC : une seule pièce équipée doit aller avec l'outil.
static const Combi179 *find(Object *p, ItemData *tool, ItemData *piece) {
    const Combi179 *found = 0;
    ItemData d;
    long i, k;
    for (i = 0; i < 13; i++) {
        if (!p->equipped[i])
            continue;
        read_item(p->equipped[i], &d);
        for (k = 0; k < COMBIS; k++) {
            const Combi179 *c = &combis[k];
            if (c->tool == tool->b2 && c->from[0] == d.type && c->from[1] == d.group && c->from[2] == d.b2) {
                if (found)
                    return 0;
                found = c;
                *piece = d;
                break;
            }
        }
    }
    if (!found)
        return 0;
    if (found->grind != NONE && piece->b3 < found->grind)
        return 0;
    if (found->level != NONE && ((long (*)(Object *))p->vtable[0x4C / 4])(p) < found->level - 1)
        return 0;
    ItemData_clear(&d);
    d.type = found->to[0];
    d.group = found->to[1];
    d.b2 = found->to[2];
    return player_check_item_requirements(p, &d, 0) ? found : 0;
}

// Appelée par item_test_usage_flags : faux si « Use » doit être grisé.
extern "C" long ext179_usable(Object *p, ItemData *d) {
    ItemData piece;
    if (!is_tool(d))
        return 1;
    return is_gift(d) ? ext185_usable(p, d) : find(p, d, &piece) != 0;
}

// Méthode « use » (+0xB0) de ces outils. Seul le joueur qui s'en sert agit : les autres reçoivent ses sous-commandes.
extern "C" void ext179_use(Object *self) {
    Object *p = self->owner;
    ItemData tool, piece, d;
    const Combi179 *c;
    unsigned long units[4];
    long i, k, armor;
    if (!p)
        return;
    read_item(self, &tool);
    if (is_gift(&tool)) {
        ext185_use(self, &tool);
        return;
    }
    if (p != get_player_by_id(local_slot))
        return;
    c = find(p, &tool, &piece);
    if (!c)
        return;
    ItemData_clear(&d);
    d.type = c->to[0];
    d.group = c->to[1];
    d.b2 = c->to[2];
    d.id = 0xFFFFFFFF;
    armor = piece.type == 1;
    if (armor) {
        d.b5 = piece.b5;                                                // emplacements d'unités
    } else {
        for (k = 0; k < 6; k++)
            d.extra[k] = piece.extra[k];                                // attributs ; le grind est perdu
    }
    for (i = 0; i < 4; i++) {                                           // ôter une armure ôte ses unités
        units[i] = 0xFFFFFFFF;
        if (armor && p->equipped[9 + i]) {
            ItemData u;
            read_item(p->equipped[9 + i], &u);
            units[i] = u.id;
        }
    }
    player_send_unequip_item(p, piece.id);
    player_send_delete_inventory_item(p, piece.id, 1);
    player_create_inventory_item(p, &d);
    player_send_equip_item(p, d.id, 0);
    for (i = 0; i < 4; i++) {
        if (units[i] != 0xFFFFFFFF)
            player_send_equip_item(p, units[i], 9 + i);
    }
}

// Création des outils 03 0E xx : les nôtres reçoivent une vtable où seule la méthode « use » change.
static unsigned long vtable[VTABLE];

extern "C" Object *ext179_create(ItemData *d) {
    Object *o = TItemObject_create(d);
    long i;
    if (o && is_tool(d)) {
        for (i = 0; i < VTABLE; i++)
            vtable[i] = o->vtable[i];
        vtable[USE] = (unsigned long)&ext179_use;
        o->vtable = vtable;
    }
    return o;
}

// Boutique d'outils : un de ces outils par arrivage, à la place du dernier article si la liste est pleine.
static unsigned long arrivals;

extern "C" void ext179_sell_tool(void) {
    ItemData *d;
    if (shop_tool_count > TOOL_LIST - 1)
        shop_tool_count = TOOL_LIST - 1;
    d = &shop_tool_list[shop_tool_count++];
    ItemData_clear(d);
    d->type = 3;
    d->group = 0x0E;
    d->b2 = TOOL_FIRST + arrivals++ % TOOLS;
}
