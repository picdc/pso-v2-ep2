// Phase 278 (docs/dc/399) : spéciaux de rang S du GC (data1[2] = 1 à 16).
// Faits du GC (constructeur de la base des armes de rang S, 8012AA5C) : spécial courant posé selon data1[2].
// Jellen et Zalure gardent l'effet propre de l'arme (drapeau 0x20 du DC) ; HP- et TP-Revival : pas de spécial.

// spécial ordinaire du Ver.2 pour chaque spécial de rang S : 0 = inchangé (HP-, TP-Revival)
extern "C" const unsigned char ext278_specials[17] = {
    0,
    0x1A, 0x1A,             // Jellen, Zalure (effet propre en plus : 11 et 12 sur la cible)
    0, 0,                   // HP-Revival, TP-Revival (minuteries de regain, slot 54)
    0x1A, 0x1E, 0x12, 0x16, // Burning, Tempest, Blizzard, Arrest
    0x26, 0x22, 0x0D, 0x0E, // Chaos, Hell, Spirit, Berserk
    0x28, 0x04, 0x08, 0x0B  // Demon's, Gush, Geist, King's
};
