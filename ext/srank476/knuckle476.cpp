// @unit knuckle476
// @flags -O4
// Phase 476 (docs/dc/623-rang-s-menu-knuckle.md) : KNUCKLE de rang S (groupe 0x8C), à mains nues comme au GC.
// Faits du GC (fabrique 8036212C, constructeur 803620F0) : une arme de rang S sans modèle, dont trois méthodes changent.
//   80362048 (slot 57, DC 56) : à l'équipement, vitesse d'attaque x 1,2 ; pas de minuterie de regain, quel que soit le spécial ;
//   8036201C (slot 58, DC 57) : au retrait, vitesse x 1 ;
//   80362074 (slot 62, DC 61) : à chaque coup, étincelle 0x1D0 au poing ou au pied qui frappe (table 8C3250F8, comme TItemWpnHand).
// La vtable est celle de TItemWpnOriginalName, copiée au premier emploi, avec ces trois places et le dessin remplacés.
struct TObjPlayer {
    char _pad_0000[0x18];
    void **vt;                       // +0x18
    char _pad_001C[0x754 - 0x1C];
    char attack[8];                  // +0x754
    float attack_scale;              // +0x75C
};
struct Weapon476 {
    char _pad_0000[0x18];
    void **vt;                       // +0x18
    char _pad_001C[0x13C - 0x1C];
    TObjPlayer *owner;               // +0x13C
    char _pad_0140[0x1FC - 0x140];
    unsigned long weapon_flags;      // +0x1FC
};
struct Vec3 { float x, y, z; };
enum { SLOTS = 62, DRAW = 54, EQUIP = 56, UNEQUIP = 57, STRIKE = 61, NODE_POINT = 78, SPARK = 0x1D0, SIZE = 0x234, NO_BASE_DRAW = 1 };
extern "C" {
void *THeap_heap_alloc(void *heap, unsigned long size);                   // 8C122AC8
Weapon476 *TItemWpnOriginalName_ctor(Weapon476 *w, void *parent, void *item); // 8C24C67C
long player_get_body_kind(TObjPlayer *o);                                 // 8C026554
short player_attack_get_combo_step(void *attack);                         // 8C1AB064
void TParticleCtrl_spawn_once(Vec3 *p, long id);                          // 8C0A7AE0
extern void *obj_heap;
extern void *item_object_parent;
extern void *vt_original_name[SLOTS];
extern const long hand_nodes[];
}
// @sym 8C122AC8 THeap_heap_alloc
// @sym 8C24C67C TItemWpnOriginalName_ctor
// @sym 8C026554 player_get_body_kind
// @sym 8C1AB064 player_attack_get_combo_step
// @sym 8C0A7AE0 TParticleCtrl_spawn_once
// @sym 8C4EA2E0 obj_heap
// @sym 8C4794E0 item_object_parent
// @sym 8C288070 vt_original_name
// @sym 8C3250F8 hand_nodes

static void *vtable[SLOTS];

static void no_draw(Weapon476 *) {}

static void equip(Weapon476 *w) {
    if (w->owner)
        w->owner->attack_scale = 1.2f;
}

static void unequip(Weapon476 *w) {
    if (w->owner)
        w->owner->attack_scale = 1.0f;
}

static void strike(Weapon476 *w) {
    Vec3 p;
    TObjPlayer *o = w->owner;
    long n = hand_nodes[player_attack_get_combo_step(o->attack) + player_get_body_kind(o) * 3];
    ((void (*)(TObjPlayer *, long, Vec3 *))o->vt[NODE_POINT])(o, n, &p);
    TParticleCtrl_spawn_once(&p, SPARK);
}

// Entrée 0x8C de weapon_create_funcs
extern "C" Weapon476 *ext476_knuckle_create(void *item) {
    if (!item)
        return 0;
    Weapon476 *w = (Weapon476 *)THeap_heap_alloc(obj_heap, SIZE);
    if (w) {
        TItemWpnOriginalName_ctor(w, item_object_parent, item);
        if (!vtable[DRAW]) {
            for (long i = SLOTS - 1; i >= 0; i--)
                vtable[i] = vt_original_name[i];
            vtable[DRAW] = (void *)no_draw;
            vtable[EQUIP] = (void *)equip;
            vtable[UNEQUIP] = (void *)unequip;
            vtable[STRIKE] = (void *)strike;
        }
        w->vt = vtable;
        w->weapon_flags |= NO_BASE_DRAW;
    }
    return w;
}
