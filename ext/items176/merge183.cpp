// @unit merge183
// @flags -O4
// Phase 183 (docs/dc/297-merge.md) : les MERGE, boucliers GC à modèle qui renforcent une technique de leur porteur.
// La table est contrôlée contre l'ItemPMT du GC par tools/dc/items176.py.
struct Merge183 {
    unsigned short model, texture;   // entrées d'ItemModel.afs et d'ItemTexture.afs ; modèle à partir de 0xD1
    unsigned char tech, count;       // première technique renforcée, nombre de techniques qui se suivent
    float gain;
};
struct Stats { short atp, mst; };
struct Object {                      // joueur ou objet : seuls les champs lus ici
    char _pad_0000[0x18];
    unsigned long *vtable;           // +0x18
    char _pad_001C[0x20 - 0x1C];
    unsigned short id;               // +0x20
    char _pad_0022[0x138 - 0x22];
    unsigned char variant;           // +0x138 (objets)
    char _pad_0139[0x13C - 0x139];
    Object *owner;                   // +0x13C (objets)
    char _pad_0140[0x142 - 0x140];
    short node;                      // +0x142 (objets)
    char _pad_0144[0x184 - 0x144];
    Stats *stats;                    // +0x184 (joueurs)
    char _pad_0188[0x1C4 - 0x188];
    long texture;                    // +0x1C4 (objets)
    char _pad_01C8[0x1E4 - 0x1C8];
    long additive;                   // +0x1E4 (boucliers à modèle)
    char _pad_01E8[0xBCC - 0x1E8];
    Object *equipped[13];            // +0xBCC (joueurs)
};
struct LockOnEntry {
    char _pad_0000[0x2C];
    float range;                     // +0x2C : portée de l'action + recul
    char _pad_0030[0x40 - 0x30];
    float back;                      // +0x40
    char _pad_0044[0xFC - 0x44];
};
struct LockOnCursor {
    char _pad_0000[0x40];
    LockOnEntry entries[4];          // +0x40
};
extern "C" {
void LockOn_configure_entry_for_action(LockOnCursor *c, Object *p, long k, short type, short id);   // 8C0D98CC
Object *get_player_by_id(long id);                                              // 8C021EF8
long item_texture_request(short id, unsigned char a, unsigned char b, long c);  // 8C19373C
}
// @sym 8C0D98CC LockOn_configure_entry_for_action
// @sym 8C021EF8 get_player_by_id
// @sym 8C19373C item_texture_request

enum { MERGES = 16, MERGE_FIRST = 0x3F, MODEL_BASE = 0xD1, VTABLE = 50, ACTIVATE = 46, NODE = 36 };

static const Merge183 merges[MERGES] = {
    { 0xE4, 0xEB, 15, 1, 1.0f },     // RESTA MERGE
    { 0xE5, 0xEC, 3, 1, 0.3f },     // BARTA MERGE
    { 0xE6, 0xED, 6, 1, 0.3f },     // ZONDE MERGE
    { 0xE7, 0xEE, 16, 1, 1.0f },     // ANTI MERGE
    { 0xE8, 0xEF, 13, 1, 1.0f },     // SHIFTA MERGE
    { 0xE9, 0xF0, 0, 1, 0.3f },     // FOIE MERGE
    { 0xEA, 0xF1, 4, 1, 0.3f },     // GIBARTA MERGE
    { 0xEB, 0xF2, 10, 1, 1.0f },     // DEBAND MERGE
    { 0xEC, 0xF3, 1, 1, 0.3f },     // GIFOIE MERGE
    { 0xED, 0xF4, 2, 1, 0.3f },     // RAFOIE MERGE
    { 0xEE, 0xF5, 0, 3, 0.2f },     // RED MERGE
    { 0xEF, 0xF6, 5, 1, 0.3f },     // RABARTA MERGE
    { 0xF0, 0xF7, 3, 3, 0.2f },     // BLUE MERGE
    { 0xF1, 0xF8, 7, 1, 0.3f },     // GIZONDE MERGE
    { 0xF2, 0xF9, 8, 1, 0.3f },     // RAZONDE MERGE
    { 0xF3, 0xFA, 6, 3, 0.2f },     // YELLOW MERGE
};

static unsigned long vtable[VTABLE];

// Méthode « activate » : le modèle et la texture viennent de la table, pas de la suite de boucliers du jeu.
extern "C" void ext183_activate(Object *self) {
    const Merge183 *m = &merges[self->variant - MERGE_FIRST];
    self->texture = item_texture_request(self->owner->id, 1, m->model - MODEL_BASE, m->texture);
}

// Bouclier à modèle que le jeu vient de créer : posé comme sur GC, nœud 36, sans mélange additif.
extern "C" void ext183_setup(Object *o) {
    long i;
    if (!o)
        return;
    for (i = 0; i < VTABLE; i++)
        vtable[i] = o->vtable[i];
    vtable[ACTIVATE] = (unsigned long)&ext183_activate;
    o->vtable = vtable;
    o->node = NODE;
    o->additive = 0;
}

// Gain du porteur pour cette technique ; 0 pour un monstre, ou sans le bon MERGE.
extern "C" float ext183_gain(Object *p, long tech) {
    long i;
    if (!p || p->id >= 4 || get_player_by_id(p->id) != p)
        return 0.0f;
    for (i = 0; i < 13; i++) {
        Object *o = p->equipped[i];
        if (o && o->vtable == vtable) {
            const Merge183 *m = &merges[o->variant - MERGE_FIRST];
            if (tech >= m->tech && tech < m->tech + m->count)
                return m->gain;
        }
    }
    return 0.0f;
}

// Sur GC les dégâts sont (puissance + MST) x (1 + gain). La Ver.2 ajoute MST x 0,5 à la puissance quand la cible est
// touchée : la part du gain sur la MST se met donc dans la puissance.
extern "C" float ext183_power(Object *p, long tech, float power) {
    float gain = ext183_gain(p, tech), mst;
    if (gain == 0.0f)
        return power;
    mst = p->stats->mst;
    if (mst < 0.0f)
        mst = 0.0f;
    return power + (power + mst * 0.5f) * gain;
}

// Réglage d'une entrée du curseur de visée : le jeu d'abord, puis la portée de Deband, Shifta, Resta et Anti. Recompiler la fonction du jeu ne
// marcherait pas : son « switch » saute par une table qui ramène dans le code d'origine.
extern "C" void ext183_lockon_configure(LockOnCursor *c, Object *p, long k, short type, short id) {
    LockOn_configure_entry_for_action(c, p, k, type, id);
    if (p && type == 3 && (id == 10 || id == 13 || id == 15 || id == 16)) {
        LockOnEntry *e = &c->entries[k];
        e->range += (e->range - e->back) * ext183_gain(p, id);
    }
}
