// @unit eq273
// @flags -O4
// Phase 273 (docs/dc/393-bonus-techniques.md) : bonus de technique des armes GC.
//
//   GC : l'arme et le bouclier inscrivent leurs trois (technique, gain) (ItemPMT, racine +0x4C) dans une table par
//   joueur (8010AA8C -> 8022BF18) ; 8022BE64 somme les gains de la technique. TObjAction_receive_attack (80013194) :
//   dégâts (puissance + MST) x (1 + somme) pour un lanceur joueur ; tech_get_level_params (8022D45C) : portée de
//   Deband, Shifta, Resta, Anti x (1 + somme). Les soins et Megid (puissance seule) n'en tiennent pas compte.
//   Ver.2 : les MERGE (phase 183, ext/items176/merge183.cpp, ext183_gain) le font déjà pour le bouclier. Ici, le gain
//   de l'arme tenue s'y ajoute : ext/items176 appelle ext273_power au lieu de ext183_power (copie de travail du
//   manifeste, tools/dc/equilibrage271.py), Grants (8C0B3C58) aussi ; le curseur de visée passe par
//   ext273_lockon_configure. La table est contrôlée contre l'ItemPMT du GC par tools/dc/equilibrage271.py (check).
struct Boost273 {
    unsigned char group, variant;    // code DC de l'arme (00 groupe variante)
    unsigned char tech[3];           // 255 : case vide
    float gain[3];
};
struct ItemData273 {
    unsigned char type, group, variant, b3, b4, b5;
    unsigned char extra[6];
    unsigned long id;
    long data2;
};
struct Stats273 { short atp, mst; };
struct Object273 {                   // joueur ou objet : seuls les champs lus ici
    char _pad_0000[0x18];
    unsigned long *vtable;           // +0x18
    char _pad_001C[0x20 - 0x1C];
    unsigned short id;               // +0x20
    char _pad_0022[0x184 - 0x22];
    Stats273 *stats;                 // +0x184 (joueurs)
    char _pad_0188[0xBCC - 0x188];
    Object273 *equipped[13];         // +0xBCC (joueurs) ; 6 : l'arme
};
struct LockOnEntry273 {
    char _pad_0000[0x2C];
    float range;                     // +0x2C
    char _pad_0030[0x40 - 0x30];
    float back;                      // +0x40
    char _pad_0044[0xFC - 0x44];
};
struct LockOnCursor273 {
    char _pad_0000[0x40];
    LockOnEntry273 entries[4];       // +0x40
};
extern "C" {
void LockOn_configure_entry_for_action(LockOnCursor273 *c, Object273 *p, long k, short type, short id);   // 8C0D98CC
Object273 *get_player_by_id(long id);                                   // 8C021EF8
void ItemData_clear(ItemData273 *it);                                   // 8C1C833C
float ext183_gain(Object273 *p, long tech);                             // ext/items176/merge183.cpp
float ext326_class_gain(Object273 *p, long tech);                       // eq326.cpp
float ext433_range(Object273 *p, long tech, float range, float back, float gain);   // eq433.cpp
}
// @sym 8C0D98CC LockOn_configure_entry_for_action
// @sym 8C021EF8 get_player_by_id
// @sym 8C1C833C ItemData_clear

enum { WEAPONS = 24, WEAPON_SLOT = 6, NONE = 255 };

static const Boost273 weapons[WEAPONS] = {
    { 0x0A, 0x04, { 0, 255, 255 }, { 0.4f, 0.0f, 0.0f } },     // CLUB OF LACONIUM
    { 0x0A, 0x05, { 3, 255, 255 }, { 0.4f, 0.0f, 0.0f } },     // MACE OF ADAMAN
    { 0x0A, 0x06, { 6, 255, 255 }, { 0.4f, 0.0f, 0.0f } },     // CLUB OF ZUMIURAN
    { 0x0B, 0x07, { 9, 18, 255 }, { 0.2f, 1.0f, 0.0f } },      // DARK BRIDGE (Megid : perçant, déjà le cas en Ver.2)
    { 0x0C, 0x04, { 0, 1, 2 }, { 0.2f, 0.2f, 0.2f } },         // FIRE SCEPTER:AGNI
    { 0x0C, 0x05, { 3, 4, 5 }, { 0.2f, 0.2f, 0.2f } },         // ICE STAFF:DAGON
    { 0x0C, 0x06, { 6, 7, 8 }, { 0.2f, 0.2f, 0.2f } },         // STORM WAND:INDRA
    { 0x0D, 0x03, { 1, 4, 7 }, { 0.2f, 0.2f, 0.2f } },         // RIKA'S CLAW
    { 0x0D, 0x04, { 0, 3, 6 }, { 0.2f, 0.2f, 0.2f } },         // NEI'S CLAW
    { 0x17, 0x00, { 1, 4, 7 }, { 0.2f, 0.2f, 0.2f } },         // SORCERER'S CANE
    { 0x1D, 0x00, { 2, 5, 8 }, { 0.3f, 0.3f, 0.3f } },         // PSYCHO WAND
    { 0x22, 0x00, { 9, 255, 255 }, { 0.2f, 0.0f, 0.0f } },     // CADUCEUS
    { 0x24, 0x00, { 1, 4, 7 }, { 0.3f, 0.3f, 0.3f } },         // MAGICAL PIECE
    { 0x3A, 0x00, { 15, 16, 255 }, { 1.0f, 1.0f, 0.0f } },     // MADAM'S PARASOL
    { 0x3B, 0x00, { 13, 10, 255 }, { 1.0f, 1.0f, 0.0f } },     // MADAM'S UMBRELLA
    { 0x4F, 0x00, { 0, 3, 6 }, { 0.3f, 0.3f, 0.3f } },         // SUMMIT MOON
    { 0x53, 0x00, { 0, 255, 255 }, { 0.3f, 0.0f, 0.0f } },     // HILDEBEAR'S CANE
    { 0x54, 0x00, { 3, 255, 255 }, { 0.3f, 0.0f, 0.0f } },     // HILDEBLUE'S CANE
    { 0x57, 0x00, { 18, 255, 255 }, { 1.0f, 0.0f, 0.0f } },    // DEMONIC FORK (Megid : perçant, déjà le cas en Ver.2)
    { 0x58, 0x00, { 13, 10, 255 }, { 1.0f, 1.0f, 0.0f } },     // STRIKER OF CHAO
    { 0x5A, 0x00, { 2, 5, 8 }, { 0.2f, 0.2f, 0.2f } },         // PROPHETS OF MOTAV
    { 0x5B, 0x00, { 6, 255, 255 }, { 0.3f, 0.0f, 0.0f } },     // THE SIGH OF A GOD
    { 0x5C, 0x00, { 0, 3, 6 }, { 0.2f, 0.2f, 0.2f } },         // TWINKLE STAR
    { 0x5F, 0x00, { 15, 16, 255 }, { 1.0f, 1.0f, 0.0f } },     // MARINA'S BAG
};

// Gain de l'arme tenue pour cette technique : somme des cases de cette technique, comme GC 8022BE64. 0 pour un monstre.
extern "C" float ext273_weapon_gain(Object273 *p, long tech) {
    Object273 *w;
    ItemData273 d;
    float g = 0.0f;
    long i, j;
    if (!p || p->id >= 4 || get_player_by_id(p->id) != p)
        return 0.0f;
    w = p->equipped[WEAPON_SLOT];
    if (!w)
        return 0.0f;
    ItemData_clear(&d);
    ((long (*)(Object273 *, ItemData273 *))w->vtable[0x84 / 4])(w, &d);
    if (d.type != 0)
        return 0.0f;
    for (i = 0; i < WEAPONS; i++) {
        if (weapons[i].group == d.group && weapons[i].variant == d.variant) {
            for (j = 0; j < 3; j++)
                if (weapons[i].tech[j] == tech)
                    g += weapons[i].gain[j];
            break;
        }
    }
    return g;
}

static float gain(Object273 *p, long tech) {
    return ext183_gain(p, tech) + ext273_weapon_gain(p, tech) + ext326_class_gain(p, tech);
}

// Comme ext183_power (merge183.cpp), avec le gain du bouclier, celui de l'arme et celui de la classe (phase 326) : sur GC,
// (puissance + MST) x (1 + gain) ; la MST d'un joueur est ajoutée entière quand la cible est touchée (eq326.cpp).
extern "C" float ext273_power(Object273 *p, long tech, float power) {
    float g = gain(p, tech), mst;
    if (g == 0.0f)
        return power;
    mst = p->stats->mst;
    if (mst < 0.0f)
        mst = 0.0f;
    return power + (power + mst) * g;
}

// Comme ext183_lockon_configure : portée de Deband, Shifta, Resta et Anti, gain du bouclier et de l'arme.
extern "C" void ext273_lockon_configure(LockOnCursor273 *c, Object273 *p, long k, short type, short id) {
    LockOn_configure_entry_for_action(c, p, k, type, id);
    if (p && type == 3 && (id == 10 || id == 13 || id == 15 || id == 16)) {
        LockOnEntry273 *e = &c->entries[k];
        e->range = ext433_range(p, id, e->range, e->back, gain(p, id));   // phase 433 : rayon de 60
    }
}
