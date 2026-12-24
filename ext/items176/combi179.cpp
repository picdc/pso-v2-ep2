// @unit combi179
// @flags -O4 -cw_inline noauto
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
    unsigned char grind, level;          // 0xFF : sans condition ; level compté à partir de 1 ; pour un mag, grind est son niveau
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

enum { COMBIS = 172, TOOLS = 29, TOOL_FIRST = 0x25, GIFT_FIRST = 0x2A, GIFT_LAST = 0x2C,
       TOOLS2_FIRST = 0x5C, TOOLS2 = 15, XMAS = 0x67, SOLD2 = 2, SOLD2_FIRST = 0x69, TOOL_LIST = 18, NONE = 0xFF, VTABLE = 45, USE = 44 };

static const Combi179 combis[COMBIS] = {
    { 0x69, { 0x00, 0x03, 0x0C }, { 0x00, 0x03, 0x0E }, 255, 255 },   // Berill Photon : S-BERILL'S HANDS #0 -> #1 (phase 409)
    { 0x68, { 0x00, 0x02, 0x00 }, { 0x00, 0x02, 0x12 }, 46, 100 },    // Parasitic gene "Flow" : Sword -> DARK FLOW
    { 0x68, { 0x00, 0x02, 0x01 }, { 0x00, 0x02, 0x12 }, 32, 110 },    // Parasitic gene "Flow" : Gigush -> DARK FLOW
    { 0x68, { 0x00, 0x02, 0x02 }, { 0x00, 0x02, 0x12 }, 18, 120 },    // Parasitic gene "Flow" : Breaker -> DARK FLOW
    { 0x68, { 0x00, 0x02, 0x03 }, { 0x00, 0x02, 0x12 }, 16, 130 },    // Parasitic gene "Flow" : Claymore -> DARK FLOW
    { 0x68, { 0x00, 0x02, 0x04 }, { 0x00, 0x02, 0x12 }, 10, 140 },    // Parasitic gene "Flow" : Calibur -> DARK FLOW
    { 0x68, { 0x00, 0x09, 0x00 }, { 0x00, 0x09, 0x08 }, 20, 100 },    // Parasitic gene "Flow" : Shot -> DARK METEOR
    { 0x68, { 0x00, 0x09, 0x01 }, { 0x00, 0x09, 0x08 }, 20, 110 },    // Parasitic gene "Flow" : Spread -> DARK METEOR
    { 0x68, { 0x00, 0x09, 0x02 }, { 0x00, 0x09, 0x08 }, 15, 120 },    // Parasitic gene "Flow" : Cannon -> DARK METEOR
    { 0x68, { 0x00, 0x09, 0x03 }, { 0x00, 0x09, 0x08 }, 15, 130 },    // Parasitic gene "Flow" : Launcher -> DARK METEOR
    { 0x68, { 0x00, 0x09, 0x04 }, { 0x00, 0x09, 0x08 }, 10, 140 },    // Parasitic gene "Flow" : Arms -> DARK METEOR
    { 0x68, { 0x00, 0x0B, 0x00 }, { 0x00, 0x0B, 0x07 }, 75, 100 },    // Parasitic gene "Flow" : Rod -> DARK BRIDGE
    { 0x68, { 0x00, 0x0B, 0x01 }, { 0x00, 0x0B, 0x07 }, 50, 110 },    // Parasitic gene "Flow" : Pole -> DARK BRIDGE
    { 0x68, { 0x00, 0x0B, 0x02 }, { 0x00, 0x0B, 0x07 }, 30, 120 },    // Parasitic gene "Flow" : Pillar -> DARK BRIDGE
    { 0x68, { 0x00, 0x0B, 0x03 }, { 0x00, 0x0B, 0x07 }, 20, 130 },    // Parasitic gene "Flow" : Striker -> DARK BRIDGE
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
    { 0x40, { 0x00, 0x56, 0x01 }, { 0x00, 0x63, 0x00 }, 255, 100 },   // Magic Water : FATSIA -> PLANTAIN HUGE FAN
    { 0x41, { 0x01, 0x01, 0x1D }, { 0x01, 0x01, 0x20 }, 255, 255 },   // Parasitic cell Type D : STINK FRAME -> PARASITE WEAR:De Rol
    { 0x41, { 0x01, 0x01, 0x20 }, { 0x01, 0x01, 0x21 }, 255, 255 },   // Parasitic cell Type D : PARASITE WEAR:De Rol -> PARASITE WEAR:Nelgal
    { 0x41, { 0x01, 0x01, 0x21 }, { 0x01, 0x01, 0x22 }, 255, 255 },   // Parasitic cell Type D : PARASITE WEAR:Nelgal -> PARASITE WEAR:Vajulla
    { 0x41, { 0x01, 0x01, 0x22 }, { 0x01, 0x01, 0x2F }, 255, 255 },   // Parasitic cell Type D : PARASITE WEAR:Vajulla -> VIRUS ARMOR:Lafuteria
    { 0x6A, { 0x00, 0x0C, 0x00 }, { 0x00, 0x24, 0x00 }, 15, 100 },   // Heart Key : Wand -> MAGICAL PIECE (phase 412)
    { 0x6A, { 0x00, 0x0C, 0x01 }, { 0x00, 0x24, 0x00 }, 15, 110 },   // Heart Key : Staff -> MAGICAL PIECE (phase 412)
    { 0x6A, { 0x00, 0x0C, 0x02 }, { 0x00, 0x24, 0x00 }, 10, 120 },   // Heart Key : Baton -> MAGICAL PIECE (phase 412)
    { 0x6A, { 0x00, 0x0C, 0x03 }, { 0x00, 0x24, 0x00 }, 10, 130 },   // Heart Key : Scepter -> MAGICAL PIECE (phase 412)
    { 0x6A, { 0x01, 0x01, 0x1C }, { 0x01, 0x01, 0x2D }, 255, 255 },   // Heart Key : SPIRIT GARMENT -> LOVE HEART (phase 412)
    { 0x6A, { 0x01, 0x02, 0x15 }, { 0x01, 0x02, 0x2A }, 255, 255 },   // Heart Key : INVISIBLE GUARD -> SAFETY HEART (phase 412)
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
    { 0x5C, { 0x02, 0x05, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Varaha -> CHU CHU
    { 0x5C, { 0x02, 0x0C, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Bhirava -> CHU CHU
    { 0x5C, { 0x02, 0x17, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Ila -> CHU CHU
    { 0x5C, { 0x02, 0x13, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Nandin -> CHU CHU
    { 0x5C, { 0x02, 0x1E, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Kabanda -> CHU CHU
    { 0x5C, { 0x02, 0x07, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Ushasu -> CHU CHU
    { 0x5C, { 0x02, 0x06, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Kama -> CHU CHU
    { 0x5C, { 0x02, 0x08, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Apsaras -> CHU CHU
    { 0x5C, { 0x02, 0x12, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Garuda -> CHU CHU
    { 0x5C, { 0x02, 0x10, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Yaksa -> CHU CHU
    { 0x5C, { 0x02, 0x24, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Bana -> CHU CHU
    { 0x5C, { 0x02, 0x16, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Soma -> CHU CHU
    { 0x5C, { 0x02, 0x26, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Madhu -> CHU CHU
    { 0x5C, { 0x02, 0x0A, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Kaitabha -> CHU CHU
    { 0x5C, { 0x02, 0x18, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Durga -> CHU CHU
    { 0x5C, { 0x02, 0x25, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Naraka -> CHU CHU
    { 0x5C, { 0x02, 0x1F, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Ravana -> CHU CHU
    { 0x5C, { 0x02, 0x15, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Ribhava -> CHU CHU
    { 0x5C, { 0x02, 0x11, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Sita -> CHU CHU
    { 0x5C, { 0x02, 0x1C, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Naga -> CHU CHU
    { 0x5C, { 0x02, 0x20, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Marica -> CHU CHU
    { 0x5C, { 0x02, 0x09, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Kumara -> CHU CHU
    { 0x5C, { 0x02, 0x23, 0xFF }, { 0x02, 0x2C, 0x00 }, 50, 255 },    // Heart of Chu Chu : Andhaka -> CHU CHU
    { 0x26, { 0x00, 0x06, 0x00 }, { 0x00, 0x1C, 0x00 }, 255, 50 },      // Parts of EGG BLASTER : Handgun -> EGG BLASTER
    { 0x26, { 0x00, 0x06, 0x01 }, { 0x00, 0x1C, 0x00 }, 255, 60 },      // Parts of EGG BLASTER : Autogun -> EGG BLASTER
    { 0x26, { 0x00, 0x06, 0x02 }, { 0x00, 0x1C, 0x00 }, 255, 70 },      // Parts of EGG BLASTER : Lockgun -> EGG BLASTER
    { 0x26, { 0x00, 0x06, 0x03 }, { 0x00, 0x1C, 0x00 }, 255, 80 },      // Parts of EGG BLASTER : Railgun -> EGG BLASTER
    { 0x26, { 0x00, 0x06, 0x04 }, { 0x00, 0x1C, 0x00 }, 255, 90 },      // Parts of EGG BLASTER : Raygun -> EGG BLASTER
    { 0x5D, { 0x02, 0x05, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Varaha -> ANGEL'S WING
    { 0x5D, { 0x02, 0x0C, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Bhirava -> ANGEL'S WING
    { 0x5D, { 0x02, 0x17, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Ila -> ANGEL'S WING
    { 0x5D, { 0x02, 0x13, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Nandin -> ANGEL'S WING
    { 0x5D, { 0x02, 0x1E, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Kabanda -> ANGEL'S WING
    { 0x5D, { 0x02, 0x07, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Ushasu -> ANGEL'S WING
    { 0x5D, { 0x02, 0x06, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Kama -> ANGEL'S WING
    { 0x5D, { 0x02, 0x08, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Apsaras -> ANGEL'S WING
    { 0x5D, { 0x02, 0x12, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Garuda -> ANGEL'S WING
    { 0x5D, { 0x02, 0x10, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Yaksa -> ANGEL'S WING
    { 0x5D, { 0x02, 0x24, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Bana -> ANGEL'S WING
    { 0x5D, { 0x02, 0x16, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Soma -> ANGEL'S WING
    { 0x5D, { 0x02, 0x26, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Madhu -> ANGEL'S WING
    { 0x5D, { 0x02, 0x0A, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Kaitabha -> ANGEL'S WING
    { 0x5D, { 0x02, 0x18, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Durga -> ANGEL'S WING
    { 0x5D, { 0x02, 0x25, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Naraka -> ANGEL'S WING
    { 0x5D, { 0x02, 0x1F, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Ravana -> ANGEL'S WING
    { 0x5D, { 0x02, 0x15, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Ribhava -> ANGEL'S WING
    { 0x5D, { 0x02, 0x11, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Sita -> ANGEL'S WING
    { 0x5D, { 0x02, 0x1C, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Naga -> ANGEL'S WING
    { 0x5D, { 0x02, 0x20, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Marica -> ANGEL'S WING
    { 0x5D, { 0x02, 0x09, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Kumara -> ANGEL'S WING
    { 0x5D, { 0x02, 0x23, 0xFF }, { 0x02, 0x2E, 0x00 }, 100, 255 },   // Heart of Angel : Andhaka -> ANGEL'S WING
    { 0x5E, { 0x02, 0x05, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Varaha -> DEVIL'S WING
    { 0x5E, { 0x02, 0x0C, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Bhirava -> DEVIL'S WING
    { 0x5E, { 0x02, 0x17, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Ila -> DEVIL'S WING
    { 0x5E, { 0x02, 0x13, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Nandin -> DEVIL'S WING
    { 0x5E, { 0x02, 0x1E, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Kabanda -> DEVIL'S WING
    { 0x5E, { 0x02, 0x07, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Ushasu -> DEVIL'S WING
    { 0x5E, { 0x02, 0x06, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Kama -> DEVIL'S WING
    { 0x5E, { 0x02, 0x08, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Apsaras -> DEVIL'S WING
    { 0x5E, { 0x02, 0x12, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Garuda -> DEVIL'S WING
    { 0x5E, { 0x02, 0x10, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Yaksa -> DEVIL'S WING
    { 0x5E, { 0x02, 0x24, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Bana -> DEVIL'S WING
    { 0x5E, { 0x02, 0x16, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Soma -> DEVIL'S WING
    { 0x5E, { 0x02, 0x26, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Madhu -> DEVIL'S WING
    { 0x5E, { 0x02, 0x0A, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Kaitabha -> DEVIL'S WING
    { 0x5E, { 0x02, 0x18, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Durga -> DEVIL'S WING
    { 0x5E, { 0x02, 0x25, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Naraka -> DEVIL'S WING
    { 0x5E, { 0x02, 0x1F, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Ravana -> DEVIL'S WING
    { 0x5E, { 0x02, 0x15, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Ribhava -> DEVIL'S WING
    { 0x5E, { 0x02, 0x11, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Sita -> DEVIL'S WING
    { 0x5E, { 0x02, 0x1C, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Naga -> DEVIL'S WING
    { 0x5E, { 0x02, 0x20, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Marica -> DEVIL'S WING
    { 0x5E, { 0x02, 0x09, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Kumara -> DEVIL'S WING
    { 0x5E, { 0x02, 0x23, 0xFF }, { 0x02, 0x2F, 0x00 }, 100, 255 },   // Heart of Devil : Andhaka -> DEVIL'S WING
    { 0x5E, { 0x02, 0x2F, 0xFF }, { 0x02, 0x38, 0x00 }, 100, 255 },   // Heart of Devil : DEVIL'S WING -> DAVIL'S TAIL
    { 0x5F, { 0x02, 0x0A, 0xFF }, { 0x02, 0x36, 0x00 }, 50, 255 },    // Kit of Hamburger : Kaitabha -> HAMBURGER
    { 0x60, { 0x02, 0x1C, 0xFF }, { 0x02, 0x37, 0x00 }, 50, 255 },    // Panther's Spirit : Naga -> PANZER'S TAIL
    { 0x61, { 0x02, 0x00, 0xFF }, { 0x02, 0x31, 0x00 }, 255, 60 },    // Kit of MARK3 : Mag -> MARK3
    { 0x62, { 0x02, 0x31, 0xFF }, { 0x02, 0x32, 0x00 }, 60, 70 },     // Kit of MASTER SYSTEM : MARK3 -> MASTER SYSTEM
    { 0x63, { 0x02, 0x32, 0xFF }, { 0x02, 0x33, 0x00 }, 70, 80 },     // Kit of GENESIS : MASTER SYSTEM -> GENESIS
    { 0x64, { 0x02, 0x33, 0xFF }, { 0x02, 0x34, 0x00 }, 90, 90 },     // Kit of SEGA SATURN : GENESIS -> SEGA SATURN
    { 0x65, { 0x02, 0x34, 0xFF }, { 0x02, 0x35, 0x00 }, 100, 100 },   // Kit of DREAMCAST : SEGA SATURN -> DREAMCAST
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
    { 0x66, { 0x02, 0x05, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Varaha -> KAPU KAPU
    { 0x66, { 0x02, 0x0C, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Bhirava -> KAPU KAPU
    { 0x66, { 0x02, 0x17, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Ila -> KAPU KAPU
    { 0x66, { 0x02, 0x13, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Nandin -> KAPU KAPU
    { 0x66, { 0x02, 0x1E, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Kabanda -> KAPU KAPU
    { 0x66, { 0x02, 0x07, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Ushasu -> KAPU KAPU
    { 0x66, { 0x02, 0x06, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Kama -> KAPU KAPU
    { 0x66, { 0x02, 0x08, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Apsaras -> KAPU KAPU
    { 0x66, { 0x02, 0x12, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Garuda -> KAPU KAPU
    { 0x66, { 0x02, 0x10, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Yaksa -> KAPU KAPU
    { 0x66, { 0x02, 0x24, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Bana -> KAPU KAPU
    { 0x66, { 0x02, 0x16, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Soma -> KAPU KAPU
    { 0x66, { 0x02, 0x26, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Madhu -> KAPU KAPU
    { 0x66, { 0x02, 0x0A, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Kaitabha -> KAPU KAPU
    { 0x66, { 0x02, 0x18, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Durga -> KAPU KAPU
    { 0x66, { 0x02, 0x25, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Naraka -> KAPU KAPU
    { 0x66, { 0x02, 0x1F, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Ravana -> KAPU KAPU
    { 0x66, { 0x02, 0x15, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Ribhava -> KAPU KAPU
    { 0x66, { 0x02, 0x11, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Sita -> KAPU KAPU
    { 0x66, { 0x02, 0x1C, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Naga -> KAPU KAPU
    { 0x66, { 0x02, 0x20, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Marica -> KAPU KAPU
    { 0x66, { 0x02, 0x09, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Kumara -> KAPU KAPU
    { 0x66, { 0x02, 0x23, 0xFF }, { 0x02, 0x2D, 0x00 }, 50, 255 },    // Heart of KAPU KAPU : Andhaka -> KAPU KAPU
    { 0x3E, { 0x00, 0x15, 0x00 }, { 0x00, 0x15, 0x01 }, 9, 255 },     // Photon Booster : FLAME VISIT -> BURNING VISIT
    { 0x3E, { 0x00, 0x4E, 0x00 }, { 0x00, 0x4E, 0x01 }, 9, 255 },     // Photon Booster : PANZER FAUST -> IRON FAUST
    { 0x3E, { 0x00, 0x45, 0x00 }, { 0x00, 0x45, 0x01 }, 9, 255 },     // Photon Booster : FROZEN SHOOTER -> SNOW QUEEN
    { 0x3E, { 0x00, 0x6D, 0x00 }, { 0x00, 0x6D, 0x01 }, 20, 255 },    // Photon Booster : MASER BEAM -> POWER MASER
};

static void read_item(void *it, ItemData *d) {
    ItemData_clear(d);
    ((long (*)(void *, ItemData *))((Object *)it)->vtable[0x84 / 4])(it, d);
}

static long is_gift(ItemData *d) { return (d->b2 >= GIFT_FIRST && d->b2 <= GIFT_LAST) || d->b2 == XMAS; }

static long is_tool(ItemData *d) {
    return d->type == 3 && d->group == 0x0E && ((d->b2 >= TOOL_FIRST && d->b2 < TOOL_FIRST + TOOLS) ||
                                                (d->b2 >= TOOLS2_FIRST && d->b2 < TOOLS2_FIRST + TOOLS2));   // cellules de mag, Christmas Present (208), gène Flow (211), Berill Photon (409), Heart Key (412)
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
            if (c->tool == tool->b2 && c->from[0] == d.type && c->from[1] == d.group &&
                (c->from[2] == d.b2 || (d.type == 2 && c->from[2] == NONE))) {      // mag : tout niveau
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
    if (found->grind != NONE && (piece->type == 2 ? piece->b2 : piece->b3) < found->grind)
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
    if (piece.type == 2) {                                              // mag : seul le type change (niveau, stats, blasts gardés)
        d = piece;
        d.group = c->to[1];
    }
    d.id = 0xFFFFFFFF;
    armor = piece.type == 1;
    if (armor) {
        d.b5 = piece.b5;                                                // emplacements d'unités
    } else if (piece.type == 0) {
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
    unsigned long k = arrivals++ % (TOOLS + SOLD2);
    if (shop_tool_count > TOOL_LIST - 1)
        shop_tool_count = TOOL_LIST - 1;
    d = &shop_tool_list[shop_tool_count++];
    ItemData_clear(d);
    d->type = 3;
    d->group = 0x0E;
    d->b2 = k < TOOLS ? TOOL_FIRST + k : SOLD2_FIRST + k - TOOLS;           // Berill Photon, Heart Key
}
