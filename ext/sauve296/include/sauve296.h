/* Phase 296 (docs/dc/411-sauvegarde-socle.md) : bloc d'extension du fichier PSO_V25__SYS.

   Fichier VMU : en-tête 0x280 | image d'origine 0x16FC (chiffrée comme avant) | bloc d'extension 0xE84 = 0x2800 octets,
   20 blocs. Le bloc a un CRC-32 seul (polynôme 0xEDB88320, champ à 0), sans chiffrement.

   En mémoire : ext296_ext() rend le bloc vivant (celui du personnage chargé). Les phases 297 (banque) et 298 (matériaux)
   y lisent et y écrivent ; ext296_image() le scelle (marque, version, taille, CRC) à chaque construction du fichier.

   Usage : #include "include/sauve296.h" (lien vers ce fichier dans le dossier include/ du module). */
#ifndef SAUVE296_H
#define SAUVE296_H

#define EXT296_IMAGE     0x16FC          /* image d'origine (CharFile) */
#define EXT296_TAILLE    0xE84           /* bloc d'extension */
#define EXT296_MARQUE    0x53353250      /* 'P' '2' '5' 'S' en mémoire */
#define EXT296_VERSION   1
#define EXT296_CONVERTI  1               /* drapeau : bloc refait à la conversion depuis PSO______SYS */
#define EXT296_REFAIT    2               /* drapeau : bloc absent ou faux dans PSO_V25__SYS, refait à la lecture */
#define EXT296_BANQUE    140             /* places 61 à 200 */
#define EXT296_COMPTEURS 16              /* compteurs de quête du GC */

struct Ext296 {
    unsigned long marque;                /* +0x000 'P25S' */
    unsigned short version;              /* +0x004 1 */
    unsigned short taille;               /* +0x006 0xE84 */
    unsigned long crc;                   /* +0x008 CRC-32 du bloc, champ à 0 */
    unsigned long drapeaux;              /* +0x00C EXT296_CONVERTI, EXT296_REFAIT */
    unsigned long banque_n;              /* +0x010 nombre d'objets en banque, 0..200 (phase 297) */
    unsigned char banque[EXT296_BANQUE][0x18];   /* +0x014 places 61 à 200, comme +0x24C de la partie 2 */
    unsigned char materiaux[8];          /* +0xD34 puissance, esprit, esquive, défense, chance, précision ; 2 réservés */
    unsigned long compteurs[EXT296_COMPTEURS];   /* +0xD3C compteurs de quête (phase 416) ; 0 dans les blocs d'avant */
    unsigned char reserve[0x108];        /* +0xD7C */
};

/* Index de materiaux[] */
#define MAT_PUISSANCE 0
#define MAT_ESPRIT    1
#define MAT_ESQUIVE   2
#define MAT_DEFENSE   3
#define MAT_CHANCE    4
#define MAT_PRECISION 5

extern "C" {
struct Ext296 *ext296_ext(void);
void ext296_estimer(const unsigned char *fiche, unsigned char *materiaux);
long ext296_limite(long classe);
}

#endif
