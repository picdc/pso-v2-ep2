/* Phase 250 (docs/dc/370-regles-gc.md) : bloc d'options des règles GC, commun à Lieux et Objets.

   48 octets en EXT_REGLES (8C2B7D40, zone libre de l'exécutable : zéros dans l'image et dans les 23 vidages).
   Un octet par règle : 1 = règle GC (défaut), 0 = comportement Ver.2 d'origine.
   Numéros 0 à 15 : Lieux ; 16 à 31 et 36 à 47 (phase 431) : Objets. 32 à 35 : pas des règles, le mot 8C2B7D60 est
   EXT298_PORTE (doc 413). Tableau des règles : docs/dc/370.
   Le talon de l'extension écrit le bloc au démarrage (onze mots de ext/regles250/core.json) ;
   tools/dc/regles250.py --regle-off N met l'octet N à 0 à la construction.

   Usage : #include "include/regles.h" (lien vers ce fichier dans le dossier include/ du module),
           puis if (regle(16)) { ... }   -- le numéro en chiffres, pour le test du doc 370. */
#ifndef REGLES250_H
#define REGLES250_H

#define EXT_REGLES   0x8C2B7D40
#define EXT_REGLES_N 48
#define regle(n)     (((volatile unsigned char *)EXT_REGLES)[n])

#endif
