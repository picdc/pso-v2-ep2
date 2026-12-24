// @unit montague327
// @flags -O4
// Phase 327 (docs/dc/446-armes-montague.md) : armes de Montague dont le dessin diffère de celui de leur groupe.
//
// S-BERILL'S HANDS (Dagger, variantes 12 et 14 : #0, #1) : le modèle a deux objets, un par main (GC 803069F0). La classe Blade dessine deux
// fois le même ; ici la main gauche prend le second, que le chargeur range en +0x1D4.
// S-BERILL'S HANDS #1 (phase 409, docs/dc/509) : camouflage. Au GC, hors attaque, elle déforme le décor derrière elle ; elle se montre
// pendant l'attaque et trois images après (803069C4, 80306A38, 80306AD0). Ici : très transparente, par le fondu d'arme du jeu.
// SANGE & YASHA (Dagger, variante 11 ; 802D489C) : même règle, le fichier du GC a les deux épées (phase 420).
// MORNING GLORY (Claw, variante 5 ; 80325F00) et griffes de Booma (Claw, variantes 6 à 8) : le GC les dessine au nœud de la main ; la classe Claw prend le nœud 49.
struct TObjPlayer {
    char _pad_0000[0x20];
    long id;                     // +0x20
    char _pad_0024[0x34 - 0x24];
    unsigned long entity_flags;  // +0x34
};
struct Weapon327 {
    char _pad_0000[0x38];
    void *model;                 // +0x38
    char _pad_003C[0x138 - 0x3C];
    unsigned char variant;       // +0x138
    char _pad_0139[0x13C - 0x139];
    TObjPlayer *owner;           // +0x13C
    char _pad_0140[0x1D4 - 0x140];
    void *second;                // +0x1D4
    char _pad_01D8[0x1FC - 0x1D8];
    unsigned long weapon_flags;  // +0x1FC : 0x10 = le porteur attaque (update_equipped)
};
enum { RIGHT_HAND = 48, LEFT_HAND = 35, CLAW_NODE = 49, SANGE_YASHA = 11, BERILL_HANDS = 12, BERILL_HANDS_1 = 14, MORNING_GLORY = 5, BOOMA_CLAW = 6, GIGOBOOMA_CLAW = 8,
       ATTACKING = 0x10, SHOWN = 4 };
extern "C" {
long weapon_draw_at_owner_node(Weapon327 *w, TObjPlayer *o, long node);   // 8C075A8C
void weapon_update_swing_trail(Weapon327 *w, long alt);                   // 8C077324
void weapon_apply_fade_alpha(float a);                                    // 8C0755D0
extern unsigned long _nj_control_3d_flag_;
}
// @sym 8C075A8C weapon_draw_at_owner_node
// @sym 8C077324 weapon_update_swing_trail
// @sym 8C0755D0 weapon_apply_fade_alpha
// @sym 8C58C910 _nj_control_3d_flag_

static unsigned char shown[16];                                           // par joueur : images où l'arme reste visible
static long camouflaged;

// Fondu d'une arme au dessin (weapon_draw_at_owner_node)
extern "C" void ext409_fade(float a) {
    if (!camouflaged) {
        weapon_apply_fade_alpha(a);
        return;
    }
    weapon_apply_fade_alpha(a * 0.2f);
    _nj_control_3d_flag_ |= 0x800;                                        // CNK_CONSTANT_ATTR : le jeu ne pose que celui des modèles « basic »
}

// Place 54 (draw_parts) de la vtable de TItemWpnBlade
extern "C" void ext327_blade_draw_parts(Weapon327 *w) {
    void *first = w->model;
    if (w->variant == BERILL_HANDS_1 && w->owner) {
        unsigned char *n = &shown[w->owner->id & 15];
        if ((w->weapon_flags & ATTACKING) || (w->owner->entity_flags & 0x100000))
            *n = SHOWN;
        else if (*n)
            --*n;
        camouflaged = !*n;
    }
    weapon_draw_at_owner_node(w, w->owner, RIGHT_HAND);
    weapon_update_swing_trail(w, 1);
    if ((w->variant == BERILL_HANDS || w->variant == BERILL_HANDS_1 || w->variant == SANGE_YASHA) && w->second)
        w->model = w->second;
    weapon_draw_at_owner_node(w, w->owner, LEFT_HAND);
    w->model = first;
    camouflaged = 0;
    weapon_update_swing_trail(w, 0);
}

// Place 54 (draw_parts) de la vtable de TItemWpnClaw
extern "C" void ext327_claw_draw_parts(Weapon327 *w) {
    long booma = w->variant == MORNING_GLORY || w->variant >= BOOMA_CLAW && w->variant <= GIGOBOOMA_CLAW;
    weapon_draw_at_owner_node(w, w->owner, booma ? RIGHT_HAND : CLAW_NODE);
    weapon_update_swing_trail(w, 1);
    weapon_update_swing_trail(w, 0);
}
