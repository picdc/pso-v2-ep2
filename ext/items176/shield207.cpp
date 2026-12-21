// @unit shield207
// @flags -O4
// Phase 207 (docs/dc/325-boucliers-modeles.md) : six boucliers du GC à modèle neuf, hors zone. Comme les MERGE (phase 183),
// le jeu crée un TItemProShieldModel ; sa méthode « activate » demande nos entrées d'archive. Pose du GC (801181C4) :
// RAGOL RING comme les anneaux (nœud 34, mélange additif), les autres nœud 36 sans mélange.
// La table est contrôlée contre l'ItemPMT du GC par tools/dc/items176.py.
struct Shield207 {
    unsigned char variant;
    unsigned short model, texture;   // entrées d'ItemModel.afs et d'ItemTexture.afs ; modèle à partir de 0xD1
    unsigned char node, additive;
};
struct Object {                      // seuls les champs lus ici (voir merge183.cpp)
    char _pad_0000[0x18];
    unsigned long *vtable;           // +0x18
    char _pad_001C[0x20 - 0x1C];
    unsigned short id;               // +0x20
    char _pad_0022[0x138 - 0x22];
    unsigned char variant;           // +0x138
    char _pad_0139[0x13C - 0x139];
    Object *owner;                   // +0x13C
    char _pad_0140[0x142 - 0x140];
    short node;                      // +0x142
    char _pad_0144[0x1C4 - 0x144];
    long texture;                    // +0x1C4
    char _pad_01C8[0x1E4 - 0x1C8];
    long additive;                   // +0x1E4
};
extern "C" {
long item_texture_request(short id, unsigned char a, unsigned char b, long c);  // 8C19373C
}

enum { SHIELDS = 6, MODEL_BASE = 0xD1, VTABLE = 50, ACTIVATE = 46 };

static const Shield207 shields[SHIELDS] = {
    { 0x7F, 0x119, 0x120, 36, 0 },   // WEAPONS GOLD SHIELD
    { 0x80, 0x11A, 0x121, 36, 0 },   // BLACK GEAR
    { 0x81, 0x11B, 0x122, 36, 0 },   // WORKS GUARD
    { 0x82, 0x11C, 0x123, 34, 1 },   // RAGOL RING
    { 0x83, 0x11D, 0x124, 36, 0 },   // WEAPONS SILVER SHIELD
    { 0x84, 0x11E, 0x125, 36, 0 },   // WEAPONS COPPER SHIELD
};

static unsigned long vtable[VTABLE];

static const Shield207 *find(long variant) {
    long i;
    for (i = 0; i < SHIELDS; i++) {
        if (shields[i].variant == (variant & 0xFF))
            return &shields[i];
    }
    return 0;
}

// variante DC de l'un de ces boucliers ?
extern "C" long ext207_is_modeled(long variant) { return find(variant) != 0; }

extern "C" void ext207_activate(Object *self) {
    const Shield207 *s = find(self->variant);
    if (s)
        self->texture = item_texture_request(self->owner->id, 1, s->model - MODEL_BASE, s->texture);
}

// Bouclier à modèle que le jeu vient de créer : notre « activate », la pose du GC.
extern "C" void ext207_setup(Object *o) {
    const Shield207 *s;
    long i;
    if (!o || !(s = find(o->variant)))
        return;
    for (i = 0; i < VTABLE; i++)
        vtable[i] = o->vtable[i];
    vtable[ACTIVATE] = (unsigned long)&ext207_activate;
    o->vtable = vtable;
    o->node = s->node;
    o->additive = s->additive;
}
