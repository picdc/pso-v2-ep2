// @unit combi189
// @flags -O4 -cw_inline noauto
// Phase 189 (docs/dc/307-use-armes.md) : « Use » sur une arme, comme sur GC. L'arme utilisée et l'arme équipée donnent une
// troisième arme : SANGE & YASHA, GULD MILLA. La table est contrôlée contre l'ItemPMT du GC par tools/dc/items176.py.
struct ItemData {
    unsigned char type, group, b2, b3, b4, b5;
    unsigned char extra[6];
    unsigned long id;
    long data2;
};
struct Combi189 {
    unsigned char used[2], from[2], to[2];   // groupe et variante DC des armes (type 0)
    unsigned char grind, level;              // 0xFF : sans condition ; level compté à partir de 1
};
struct Object {                              // joueur ou objet : seuls les champs lus ici
    char _pad_0000[0x18];
    unsigned long *vtable;                   // +0x18
    char _pad_001C[0xBCC - 0x1C];
    void *equipped[13];                      // +0xBCC (joueurs)
};
extern "C" {
void ItemData_clear(ItemData *it);                                      // 8C1C833C
void *get_item_by_id(unsigned long id);                                 // 8C074838
long player_check_item_requirements(Object *p, ItemData *d, unsigned long *req);     // 8C16380C
void player_send_unequip_item(Object *p, unsigned long id);             // 8C022538
void player_send_delete_inventory_item(Object *p, unsigned long id, long n);         // 8C02330C
void player_create_inventory_item(Object *p, ItemData *d);              // 8C023BB4
void player_send_equip_item(Object *p, unsigned long id, long slot);    // 8C02231C
}
extern "C" long ext419_prete(const ItemData *d);                        // descelle419.cpp : SEALED J-SWORD
extern "C" void ext419_use(Object *p, const ItemData *used);
// @sym 8C1C833C ItemData_clear
// @sym 8C074838 get_item_by_id
// @sym 8C16380C player_check_item_requirements
// @sym 8C022538 player_send_unequip_item
// @sym 8C02330C player_send_delete_inventory_item
// @sym 8C023BB4 player_create_inventory_item
// @sym 8C02231C player_send_equip_item

enum { COMBIS = 4, NONE = 0xFF };

static const Combi189 combis[COMBIS] = {
    { { 0x10, 0x09 }, { 0x10, 0x07 }, { 0x03, 0x0B }, 255, 100 },      // SANGE : YASHA -> SANGE & YASHA
    { { 0x10, 0x07 }, { 0x10, 0x09 }, { 0x03, 0x0B }, 255, 100 },      // YASHA : SANGE -> SANGE & YASHA
    { { 0x42, 0x00 }, { 0x43, 0x00 }, { 0x4B, 0x00 }, 9, 100 },        // HANDGUN:GULD : HANDGUN:MILLA -> GULD MILLA
    { { 0x43, 0x00 }, { 0x42, 0x00 }, { 0x4B, 0x00 }, 9, 100 },        // HANDGUN:MILLA : HANDGUN:GULD -> GULD MILLA
};

static void read_item(void *it, ItemData *d) {
    ItemData_clear(d);
    ((long (*)(void *, ItemData *))((Object *)it)->vtable[0x84 / 4])(it, d);
}

static long used_by(const Combi189 *c, ItemData *d) {
    return d->type == 0 && c->used[0] == d->group && c->used[1] == d->b2;
}

// Une arme de la table, ou une arme prête à être descellée ?
extern "C" long ext189_has_use(ItemData *d) {
    long k;
    if (ext419_prete(d))
        return 1;
    for (k = 0; k < COMBIS; k++) {
        if (used_by(&combis[k], d))
            return 1;
    }
    return 0;
}

// L'entrée qui s'applique, et la pièce équipée dans « piece ». Comme sur GC : une seule pièce équipée doit aller avec l'arme.
static const Combi189 *find(Object *p, ItemData *used, ItemData *piece) {
    const Combi189 *found = 0;
    ItemData d;
    long i, k;
    for (i = 0; i < 13; i++) {
        if (!p->equipped[i])
            continue;
        read_item(p->equipped[i], &d);
        if (d.id == used->id)
            continue;
        for (k = 0; k < COMBIS; k++) {
            const Combi189 *c = &combis[k];
            if (used_by(c, used) && d.type == 0 && c->from[0] == d.group && c->from[1] == d.b2) {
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
    d.group = found->to[0];
    d.b2 = found->to[1];
    return player_check_item_requirements(p, &d, 0) ? found : 0;
}

// Appelée par item_test_usage_flags pour une arme de la table : faux si « Use » doit être grisé.
extern "C" long ext189_usable(Object *p, ItemData *d) {
    ItemData piece;
    return ext419_prete(d) || find(p, d, &piece) != 0;
}

// Appelée par player_send_use_item_6x27 au début : vrai si l'objet est une arme de la table (rien d'autre n'est envoyé).
// Le joueur local fait le remplacement avec les sous-commandes du jeu, comme pour les outils (phase 179).
extern "C" long ext189_use(Object *p, unsigned long id) {
    void *it = get_item_by_id(id);
    ItemData used, piece, d;
    const Combi189 *c;
    long k;
    if (!it || !p)
        return 0;
    read_item(it, &used);
    if (ext419_prete(&used)) {
        ext419_use(p, &used);
        return 1;
    }
    if (!ext189_has_use(&used))
        return 0;
    c = find(p, &used, &piece);
    if (!c)
        return 1;
    ItemData_clear(&d);
    d.group = c->to[0];
    d.b2 = c->to[1];
    d.id = 0xFFFFFFFF;
    for (k = 0; k < 6; k++)
        d.extra[k] = piece.extra[k];                                    // attributs de l'arme équipée ; le grind est perdu
    player_send_unequip_item(p, piece.id);
    player_send_delete_inventory_item(p, piece.id, 1);
    player_send_delete_inventory_item(p, used.id, 1);
    player_create_inventory_item(p, &d);
    player_send_equip_item(p, d.id, 0);
    return 1;
}
