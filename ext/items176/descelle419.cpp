// @unit descelle419
// @flags -O4
// Phase 419 (docs/dc/519-descellement.md) : SEALED J-SWORD (003300) devient TSUMIKIRI J-SWORD (003200), règle du GC.
// Le compteur prend la place du troisième attribut, comme au GC : octets 10 et 11 de l'objet, bit 0x80 du premier posé,
// poids fort d'abord. Il suit donc l'objet partout (sac, banque, carte mémoire, serveur) sans rien changer aux formats.
struct ItemData {
    unsigned char type, group, b2, b3, b4, b5;
    unsigned char extra[6];
    unsigned long id;
    long data2;
};
struct Object {                              // joueur ou arme : seuls les champs lus ici
    char _pad_0000[0xE6];
    unsigned short owner_id;                 // +0xE6 (arme)
    char _pad_00E8[0x13C - 0xE8];
    Object *owner;                           // +0x13C (arme)
    char _pad_0140[0x1A0 - 0x140];
    short num_kills;                         // +0x1A0 (joueur)
    char _pad_01A2[0x1E8 - 0x1A2];
    unsigned char extra[6];                  // +0x1E8 (arme) : trois attributs, genre et valeur
    char _pad_01EE[0xBCC - 0x1EE];
    void *equipped[13];                      // +0xBCC (joueur)
};
extern "C" {
void ItemData_clear(ItemData *it);                                              // 8C1C833C
void sealed_start_equip_effect(Object *arme);                                   // 8C24B418 : la malédiction d'origine
void *get_item_by_id(unsigned long id);                                         // 8C074838
void player_send_unequip_item(Object *p, unsigned long id);                     // 8C022538
void player_send_delete_inventory_item(Object *p, unsigned long id, long n);    // 8C02330C
void player_create_inventory_item(Object *p, ItemData *d);                      // 8C023BB4
void *TItemDropFromPlayer_ctor(void *self, void *parent, char *file, Object *p, float *pos, long place);    // 8C16BD4C
}
// @sym 8C1C833C ItemData_clear
// @sym 8C24B418 sealed_start_equip_effect
// @sym 8C074838 get_item_by_id
// @sym 8C022538 player_send_unequip_item
// @sym 8C02330C player_send_delete_inventory_item
// @sym 8C023BB4 player_create_inventory_item
// @sym 8C16BD4C TItemDropFromPlayer_ctor

enum { SCELLEE = 0x33, DESCELLEE = 0x32, SEUIL = 23000, PLEIN = 0x7FFF, JOUEURS = 12 };

static short vues[JOUEURS];                  // victimes du porteur déjà comptées

static long compteur(const unsigned char *e) {
    return e[4] & 0x80 ? (e[4] & 0x7F) << 8 | e[5] : -1;
}

// Le compteur prend la troisième place ; un attribut qui s'y trouve va dans une place vide. Sans place vide, l'arme garde ses
// trois attributs et ne compte pas (arme trouvée avant cette phase : le butin n'en donne plus que deux).
static long preparer(unsigned char *e) {
    long k;
    if (e[4] & 0x80)
        return 1;
    if (e[4]) {
        for (k = 0; k < 4 && e[k]; k += 2)
            ;
        if (k == 4)
            return 0;
        e[k] = e[4];
        e[k + 1] = e[5];
    }
    e[4] = 0x80;
    e[5] = 0;
    return 1;
}

extern "C" {

// Vtable de TItemWpnSealNodachi, place 54 : à l'équipement
void ext419_equipe(Object *arme) {
    sealed_start_equip_effect(arme);
    preparer(arme->extra);
    if (arme->owner && arme->owner_id < JOUEURS)
        vues[arme->owner_id] = arme->owner->num_kills;
}

// Place 53 : à chaque image, arme portée. Une victime de plus pour le porteur, une de plus pour l'arme.
void ext419_compte(Object *arme) {
    long n;
    short k;
    if (!arme->owner || arme->owner_id >= JOUEURS)
        return;
    k = arme->owner->num_kills;
    n = compteur(arme->extra);
    if (k > vues[arme->owner_id] && n >= 0 && n < PLEIN) {
        n++;
        arme->extra[4] = (unsigned char)(n >> 8 | 0x80);
        arme->extra[5] = (unsigned char)n;
    }
    vues[arme->owner_id] = k;                // suit aussi la remise à zéro du compteur du joueur
}

// Fin du tirage des attributs (8C219488) : la troisième place reste vide, comme au GC
void ext419_butin(unsigned char *d) {
    if (d[0] == 0 && d[1] == SCELLEE && d[2] == 0)
        d[10] = d[11] = 0;
}

// Prête à être descellée ? « Use » n'est proposé que dans ce cas.
long ext419_prete(const ItemData *d) {
    return d->type == 0 && d->group == SCELLEE && d->b2 == 0 && compteur(d->extra) >= SEUIL;
}

// « Use » : la nouvelle arme reprend les attributs ; elle n'est pas équipée, et le grind est perdu, comme au GC.
void ext419_use(Object *p, const ItemData *used) {
    ItemData d;
    void *it = get_item_by_id(used->id);
    long k;
    ItemData_clear(&d);
    d.group = DESCELLEE;
    d.id = 0xFFFFFFFF;
    for (k = 0; k < 6; k++)
        d.extra[k] = used->extra[k];
    for (k = 0; k < 13; k++) {
        if (p->equipped[k] == it) {
            player_send_unequip_item(p, used->id);
            break;
        }
    }
    player_send_delete_inventory_item(p, used->id, 1);
    player_create_inventory_item(p, &d);
}

// Phase 429 (docs/dc/539) : pose au sol, par le menu ou à la mort. Le jeu n'envoie que le numéro de l'objet (6x2A) ; les autres
// gardent le compteur du début de partie. Sans numéro dans la file, il envoie l'objet entier (6x5D) puis retire l'ancien
// (6x29) : son chemin pour une partie de pile. L'arme au sol a donc un numéro neuf et le bon compteur.
void *ext429_pose(void *self, void *parent, char *file, Object *p, float *pos, long place) {
    ItemData *d = (ItemData *)(file + 0xB0 + place * 0x1C);
    if (d->type == 0 && d->group == SCELLEE && d->b2 == 0 && d->extra[4] & 0x80)
        d->id = 0xFFFFFFFF;
    return TItemDropFromPlayer_ctor(self, parent, file, p, pos, place);
}

}
