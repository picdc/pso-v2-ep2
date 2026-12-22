// @flags -O4
// Phase 301 (docs/dc/421-recul-joueur.md) : règle GC 5, recul du joueur touché.
//
// GC (801CB524 coup léger, 801CAFB4 coup fort) : vitesse / 2 ; vitesse annulée si le recul va vers l'objet touché
// (801B6298 : produit scalaire < 0) ; test de passage (801B6360) ; position += vitesse s'il est libre (800105C8).
// Ver.2 (8C1EEB58, 8C1EF000) : vitesse / 2, mais composante négative mise à 0 (8C0259F8) ; player_displace_with_collision (8C025C50) annule la vitesse à tout
// contact (8C052F94) et ne déplace jamais le joueur.
// Ici : 8C025C50 et 8C052F94 recompilées de leur preuve en copies (ext.json). Les deux mises à jour appellent la copie
// (mots de leur réserve de constantes) ; les autres appelants de 8C025C50 ne changent pas.
#include "include/regles.h"

extern "C" {

long entity_spheres_hit_nearby_object_at(void *unused, void *e, float *pos);   // 8C052F94
long ext301_nearby_object_toward(void *v, void *e, float *pos);                 // copie (ext.json)

// Contact au point visé. Règle 5 : seulement si le recul va vers la sphère touchée.
long ext301_contact(void *p, float *v, float *np) {
    if (!regle(5)) return entity_spheres_hit_nearby_object_at(p, p, np);
    return ext301_nearby_object_toward(v, p, np);
}

// Première sphère touchée (rendue par collision_sphere_list_test, 8C052AAC) : vrai si (point visé - centre) . vitesse < 0
// en XZ (801B6298). Une sphère au drapeau 0x200 ne bloque pas (GC : 0x100 ; les drapeaux du GC à partir du bit 3 sont ceux
// du DC décalés d'un bit).
long ext301_toward(void *v, float *np, float *world, unsigned long flags) {
    float *w = (float *)v;
    if (flags & 0x200) return 0;
    return (np[0] - world[0]) * w[0] + (np[2] - world[2]) * w[2] < 0.0f;
}

// Vitesse / 2 (801B646C) : zéro seulement si |v| < 1e-05. Ver.2 (8C0259F8) : zéro si v < 1e-07, donc toute composante
// négative est perdue.
void entity_halve_xz_velocity(void *p);   // 8C0259F8
void ext301_halve(void *p) {
    if (!regle(5)) { entity_halve_xz_velocity(p); return; }
    float *v = (float *)((char *)p + 0x318);
    v[0] = (v[0] < 1e-05f && v[0] > -1e-05f) ? 0.0f : v[0] * 0.5f;
    v[2] = (v[2] < 1e-05f && v[2] > -1e-05f) ? 0.0f : v[2] * 0.5f;
}

// Passage libre : la règle 5 applique la vitesse (800105C8).
void ext301_move(void *p, float *v) {
    if (!regle(5)) return;
    float *pos = (float *)((char *)p + 0x3C);
    pos[0] += v[0];
    pos[1] += v[1];
    pos[2] += v[2];
}

}
