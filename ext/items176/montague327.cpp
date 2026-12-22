// @unit montague327
// @flags -O4
// Phase 327 (docs/dc/446-armes-montague.md) : armes de Montague dont le dessin diffère de celui de leur groupe.
//
// S-BERILL'S HANDS (Dagger, variante 12) : le modèle a deux objets, un par main (GC 803069F0). La classe Blade dessine deux
// fois le même ; ici la main gauche prend le second, que le chargeur range en +0x1D4.
// Griffes de Booma (Claw, variantes 6 à 8) : le GC les dessine au nœud de la main ; la classe Claw prend le nœud 49.
struct TObjPlayer;
struct Weapon327 {
    char _pad_0000[0x38];
    void *model;                 // +0x38
    char _pad_003C[0x138 - 0x3C];
    unsigned char variant;       // +0x138
    char _pad_0139[0x13C - 0x139];
    TObjPlayer *owner;           // +0x13C
    char _pad_0140[0x1D4 - 0x140];
    void *second;                // +0x1D4
};
enum { RIGHT_HAND = 48, LEFT_HAND = 35, CLAW_NODE = 49, BERILL_HANDS = 12, BOOMA_CLAW = 6, GIGOBOOMA_CLAW = 8 };
extern "C" {
long weapon_draw_at_owner_node(Weapon327 *w, TObjPlayer *o, long node);   // 8C075A8C
void weapon_update_swing_trail(Weapon327 *w, long alt);                   // 8C077324
}
// @sym 8C075A8C weapon_draw_at_owner_node
// @sym 8C077324 weapon_update_swing_trail

// Place 54 (draw_parts) de la vtable de TItemWpnBlade
extern "C" void ext327_blade_draw_parts(Weapon327 *w) {
    void *first = w->model;
    weapon_draw_at_owner_node(w, w->owner, RIGHT_HAND);
    weapon_update_swing_trail(w, 1);
    if (w->variant == BERILL_HANDS && w->second)
        w->model = w->second;
    weapon_draw_at_owner_node(w, w->owner, LEFT_HAND);
    w->model = first;
    weapon_update_swing_trail(w, 0);
}

// Place 54 (draw_parts) de la vtable de TItemWpnClaw
extern "C" void ext327_claw_draw_parts(Weapon327 *w) {
    long booma = w->variant >= BOOMA_CLAW && w->variant <= GIGOBOOMA_CLAW;
    weapon_draw_at_owner_node(w, w->owner, booma ? RIGHT_HAND : CLAW_NODE);
    weapon_update_swing_trail(w, 1);
    weapon_update_swing_trail(w, 0);
}
