/* Phase 415 (docs/dc/515-pile-99.md) : pile de 99 des photons du GC (groupe d'outils 0x10) et conversion des sauvegardes.

   Codes d'avant (phase 206) : 030E42, 030E43, 030E44, un objet par place. Codes du GC : 031000 (Photon Drop), 031001 (Photon
   Sphere), 031002 (Photon Crystal), en piles. La conversion est à sens unique ; la refaire ne change rien.
   En-tête partagé (lien vers ce fichier dans le dossier include/ de chaque module) : aucun symbole commun, donc aucun module
   n'en demande un autre. */
#ifndef PILE415_H
#define PILE415_H

#define PILE415_GROUPE  0x10             /* groupe d'outils du GC */
#define PILE415_N       3                /* Drop, Sphere, Crystal */
#define PILE415_ANCIEN  0x42             /* 030E42 : premier ancien code */
#define PILE415_MAX     99
#define PILE415_AUTRES  10               /* pile des autres outils, comme à l'origine */

/* Pile la plus haute d'un outil de ce groupe. */
static inline long pile415_limite(long groupe) {
    return groupe == PILE415_GROUPE ? PILE415_MAX : PILE415_AUTRES;
}

/* data1 d'un objet (12 octets) : ancien code -> code du GC, une unité au moins. Rend 1 si l'objet a changé. */
static inline long pile415_code(unsigned char *d) {
    unsigned long k = (unsigned long)d[2] - PILE415_ANCIEN;
    if (d[0] != 3 || d[1] != 0x0E || k >= PILE415_N)
        return 0;
    d[1] = PILE415_GROUPE;
    d[2] = (unsigned char)k;
    if (d[5] == 0)
        d[5] = 1;
    return 1;
}

#endif
