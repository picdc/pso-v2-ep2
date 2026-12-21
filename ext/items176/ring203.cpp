// @unit ring203
// @flags -O4
// Phase 203 (docs/dc/321-anneaux.md) : les 48 anneaux de couleur du GC (010253 à 010282 ; DC 01024F à 01027E), 8 codes par
// couleur. Ils montrent le modèle de l'anneau DC de même couleur (boucliers 0x33 à 0x39). La table est contrôlée contre les
// fiches GC par tools/dc/items176.py.
enum { RING_FIRST = 0x4F, RINGS = 48, RING_COLOURS = 6 };
static const unsigned char ring_look[RING_COLOURS] = { 51, 55, 52, 54, 57, 56 };   // BLUE, GREEN, YELLOW, PURPLE, WHITE, BLACK

extern "C" {
// variante de bouclier -> variante dont le jeu prend le modèle et la façon de le dessiner
long ext203_shield_look(long t) {
    t &= 0xFF;
    if (t >= RING_FIRST && t < RING_FIRST + RINGS)
        return ring_look[(t - RING_FIRST) / 8];
    return t;
}
}
