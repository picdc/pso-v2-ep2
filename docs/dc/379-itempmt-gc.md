# 379 — ItemPMT : lignes communes du GC (phase 259)

_2026-12-21. Étude : doc 376 §4, §5. Option : doc 377 (`gc_any()`)._

## Ce qui change

`tools/dc/items176.py` :
- `common_codes` : un code est commun s'il est des deux côtés pour le même objet (même nom anglais, « - » et « ° »
  confondus, YASMINKOV gardé). 565 codes des deux côtés ; 501 communs ; 64 de même code et d'autre nom gardés du DC.
- `gc_common_lines` (dans `build_pmt`, avant les ajouts des phases 176+) : recopie les champs d'équilibrage du GC.

| Famille | Champs repris | Champs gardés du DC |
|---|---|---|
| Armes | usabilité, ATP min et max, besoins (ATP, MST, ATA), grind max, spécial, ATA, bonus de stats | photon, champs V2 propres |
| Armures, boucliers | DFP, EVP, usabilité, niveau, résistances, plages DFP et EVP, bonus de stats | effets de garde, tech_boost |
| Unités | valeur, modificateur | statistique (sens propre au V3 sur 2 lignes) |
| Mags | table de repas, Photon Blast, déclencheurs, usabilité | |
| Outils | quantité, prix | technique, drapeaux (bit « Use » du Ver.2) |

- Bonus de stats : réindexés par contenu (`boost`), un ajout en fin de table s'il manque.
- MST d'une arme GC (champ V3) : un bonus de stat 5, comme pour les armes ajoutées, si l'arme n'a pas d'autre bonus.
  7 armes ont les deux : 002300, 004F00, 005000, 005100, 005300, 005400, 005800. Depuis la phase 271 (doc 391), leur MST
  va dans la seconde case de l'entrée, lue par `ext271_mst`.
- Fiche DC partagée par plusieurs codes, avec des valeurs GC différentes : gardée. Un seul cas, 001000.
- `check_pmt` relit tout : les lignes communes sont conformes au GC, les autres objets du DC identiques.

## Chiffres (`--equilibrage gc`)

500 codes repris, 320 fiches changées. Tampon : **30 656 octets sur 38 912** (0x9800 depuis la phase 204) ; 64 octets de
plus qu'en `ep`. Pas trop juste.

## Hors de la 259

- Bonus de techniques, niveaux max de technique par classe, MST des armes à deux bonus : du code (271 à 273).
- Étoiles des objets communs : gardées du DC.
- 64 codes communs de nom différent : gardés du DC.

## Tests

`tests/test_pmt259.py` (5) :
- `ep` inchangé ;
- chaque champ repris est égal au GC, et plus de cent ATP max changent ;
- bonus de stats et MST conformes ;
- tampon ;
- branchement sur `gc_any()`.

## Essai dans Flycast (2026-12-21)

Même image en `gc`. Dans l'ItemPMT chargée en RAM (autour de `item_pmt_root` 8C4EB5A4), l'ATP de SILENCE CLAW se lit
`4F 01 59 01` (335–345), suivie d'une ATA de 0x32 (50) : les valeurs du GC. Les valeurs de l'EP (565–585) et du v2 (265–285)
n'y sont plus.

Pas vu : la fiche de l'arme dans l'inventaire ou au magasin.
