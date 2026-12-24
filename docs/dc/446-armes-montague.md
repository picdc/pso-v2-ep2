# 446 — Les huit armes de Montague (phase 327)

_2026-12-22. Lot R6 du doc 450. Choix de l'utilisateur (transmis par la coordination) : porter les huit armes, puis ajouter les huit
recettes des quêtes 20 et 21 (phase 328, doc 447)._

## 1. Le manque

Montague échange un matériau de monstre contre une arme. Le GC a 20 recettes. Le Ver.2 anglais a les 12 premières, avec les mêmes
récompenses ; les scripts français, allemand, japonais et espagnol du Ver.2 n'ont que les six premières (030D00 à 030D05). Les huit
autres matériaux sont déjà portés (phase 200, « sans usage ») ; leurs armes ne le sont pas.

| Matériau DC | Matériau | Arme | Code GC |
|---|---|---|---|
| 030D09 | Gi Gue's body | GI GUE BAZOOKA | 009100 |
| 030D0A | Sinow Berill's Arms | S-BERILL'S HANDS #0 | 008E00 |
| 030D0B | Grass Assassin's Arms | G-ASSASSIN'S SABERS | 00A000 |
| 030D0C | Booma's Right Arm | BOOMA'S CLAW | 00A200 |
| 030D0D | Gobooma's Right Arm | GOBOOMA'S CLAW | 00A201 |
| 030D0E | Gigobooma's Right Arm | GIGOBOOMA'S CLAW | 00A202 |
| 030D0F | Gal Gryphon's Wing | GAL WIND | 009600 |
| 030D10 | Rappy's Wing | RAPPY'S FAN | 00A100 |

## 2. Où elles entrent

Ids à la suite : le dernier d'aujourd'hui est 0x33C. Aucun id existant ne bouge. Genre et portée : ItemPMT du GC.

| Arme | Genre GC | Groupe DC | Code DC | Id | Portée GC → DC | Précédent |
|---|---:|---|---|---|---|---|
| GI GUE BAZOOKA | 17, lanceur | Rifle | 00070D | 33D | 170 → 210 | NUG2000-BAZOOKA |
| S-BERILL'S HANDS #0 | 3 | Dagger | 00030C | 33E | 14 → 14 | genre natif |
| G-ASSASSIN'S SABERS | 15, double sabre | Dagger | 00030D | 33F | 18 → 14 | YAMATO |
| BOOMA'S CLAW | 13 | Claw | 000D06 | 340 | 14 → 14 | RIKA'S CLAW |
| GOBOOMA'S CLAW | 13 | Claw | 000D07 | 341 | 14 → 14 | RIKA'S CLAW |
| GIGOBOOMA'S CLAW | 13 | Claw | 000D08 | 342 | 14 → 14 | RIKA'S CLAW |
| RAPPY'S FAN | 5 | Slicer | 000518 | 343 | 105 → 95 | genre natif |
| GAL WIND | 18, cartes | Slicer | 000519 | 344 | 170 → 95 | MAHU |

Les trois griffes de Booma n'ont aucun code propre sur GC. Les cinq autres ont une classe propre ; ce que j'en ai lu :

- G-ASSASSIN'S SABERS : deux pièces du modèle tournent pendant l'attaque.
- GI GUE BAZOOKA : trois pièces tournent, et le tir a ses propres réglages.
- S-BERILL'S HANDS : une pièce tourne, l'arme se masque un moment.
- RAPPY'S FAN : l'éventail lancé est affiché deux fois plus grand.
- GAL WIND : la carte lancée a ses propres réglages.

Choix (validé par la coordination) : animations et tir du groupe DC, comme pour les armes déjà portées. Les pièces mobiles, l'arme masquée
et la taille double de l'éventail ne sont pas reprises.

**Phase 420 (doc 530)** : pièces mobiles, projectiles, taille de l'éventail et portées du GC sont repris. Ce qui suit date de la phase 327.

**Quatre écarts de portée**, GC → DC : GI GUE BAZOOKA 170 → 210 ; G-ASSASSIN'S SABERS 18 → 14 ; GAL WIND 170 → 95 ; RAPPY'S FAN 105 → 95.

## 3. Modèles et textures

Mesures de l'étude, convertisseur d'avant la phase. Emplacement réservé par le jeu au modèle d'une arme : 0x2000.

| Arme | Modèle et texture GC | Place | Textures | Compressé, modèle + texture |
|---|---:|---:|---:|---:|
| GI GUE BAZOOKA | 174 | 0xF60 | 2 | 2 856 + 6 312 |
| S-BERILL'S HANDS #0 | 173 | 0x5C0 | 1 | 1 132 + 5 075 |
| G-ASSASSIN'S SABERS | 187 | 0xA40 | 1 | 1 880 + 5 971 |
| BOOMA'S CLAW | 184 | 0x680 | 1 | 1 184 + 5 437 |
| GOBOOMA'S CLAW | 185 | 0x680 | 1 | 1 187 + 5 513 |
| GIGOBOOMA'S CLAW | 186 | 0x660 | 1 | 1 178 + 5 399 |
| GAL WIND | 194 | 0x540, plus l'objet lancé | 2 | voir ci-dessous |
| RAPPY'S FAN | 196 | 0x9C0, plus l'objet lancé | 3 | voir ci-dessous |

- Huit entrées de plus dans `ItemModel.afs` et `ItemTexture.afs`, à la fin : les 72 d'aujourd'hui ne bougent pas.
- Tampon de lecture 0x3000 : le plus gros fichier fait 6 312 octets.
- Noms et descriptions : `TextEnglish` et les autres langues du GC, par le même chemin que les armes précédentes.

## 4. Place

| Où | Besoin | Libre |
|---|---|---|
| ItemPMT | 8 fiches de 24 octets, au plus 192 + quelques bonus | 7 776 octets dans le tampon de 0x9800 |
| Extension | huit lignes de table | 105 024 octets (image de la 326) |
| Spéciaux | 0, 21, 22, 37 | déjà employés par des armes portées |
| Bonus de stat | GAL WIND : 15 EVP de moins (type 11) | type géré par le Ver.2 (8C1C85FC) |

## 5. Les recettes (phase 328)

- Dix scripts : quêtes 20 et 21, en cinq langues (E, F, G, J, S).
- Dans les dix, l'étiquette 426 est la fin de la chaîne de tests : un simple saut vers « apportez-moi des matériaux » (414).
- Fait en phase 328, doc [447](447-recettes-montague.md) : code ajouté en fin de script, étiquette 426 dirigée vers lui, puis retour à 414. Aucune instruction d'origine ne bouge.
- Ordre des tests : ceux du Ver.2 (12 en anglais, 6 ailleurs), puis les nouveaux.
- Textes : dialogues du Ver.2 dans chaque langue ; la fenêtre « arme reçue » vient du GC, même langue.

## 6. Ce qui a été fait

- `tools/dc/items176.py` : liste `MONTAGUE`, ids et archives à la fin. `ext/items176/items176.cpp` : huit lignes de table.
- **Second objet gardé** pour trois modèles (`SECOND`). Le chargeur le range en +0x1D4 de l'arme.
  - S-BERILL'S HANDS : c'est l'autre main, le miroir exact de la première. Le GC la dessine au nœud 35 (803069F0).
  - RAPPY'S FAN et GAL WIND : c'est l'objet lancé. La classe Slicer le prend déjà là.
- **Dessin** (`montague327.cpp`, deux mots de vtable) :
  - classe Blade (8C26E798) : S-BERILL'S HANDS prend son second objet pour la main gauche ; les autres dagues, comme avant ;
  - classe Claw (8C27BA9C) : griffes de Booma au nœud 48, relevé dans Dolphin ; les autres griffes restent au nœud 49.
- **Traînées** : une arme sans traînée au GC n'en a plus à la main gauche. Avant, la classe Blade ou Claw y gardait la sienne.
  Cela touche aussi RIKA'S CLAW (000D03), portée en phase 188. Vérifié dans Dolphin (2026-12-22) : aucun objet de traînée,
  ni à droite ni à gauche (+18C et +190 à 0).
- GI GUE BAZOOKA : le second objet du modèle (projectile du GC) est repris depuis la phase 420, comme pour RED SCORPIO.

## 7. Dolphin contre Flycast

Même fiche des deux côtés (stats de départ, classe), arme équipée au chargement. « Table » : ATP mini et maxi de l'arme avec le bonus de
classe, et le troisième mot que le jeu garde à côté.

| Arme | Classe | Table GC | Table DC |
|---|---|---|---|
| S-BERILL'S HANDS #0 | HUmar | 163, 207, 950 | 163, 207, 950 |
| G-ASSASSIN'S SABERS | HUmar | 355, 370, 1000 | 355, 370, 1000 |
| BOOMA'S CLAW | HUmar | 305, 325, 1130 | 305, 325, 1130 |
| RAPPY'S FAN | HUmar | 145, 156, 1000 | 145, 156, 1000 |
| GI GUE BAZOOKA | RAcast | 521, 625, 1110 | 521, 625, 1110 |
| GAL WIND | FOmarl | 271, 313, 1020 | 271, 313, 1020 |

L'ATP, l'ATA et l'EVP du personnage ne se comparent pas directement : le Ver.2 a chargé la fiche au niveau 200, le GC au niveau 1.
GOBOOMA'S et GIGOBOOMA'S CLAW : pas relevées dans Dolphin ; leur fiche est comparée au GC par l'outil.

## 8. Essais dans Flycast

Forêt 1, armes écrites dans la fiche. Image construite avant le rebase sur 7bad2d5.

- Les huit armes en main : vues, à la bonne place. S-BERILL'S HANDS a bien une main gauche et une main droite.
- Six armes frappent un Booma (toutes sauf GOBOOMA'S et GIGOBOOMA'S CLAW). Objet lancé vert de GAL WIND : vu.
- Pas vu : l'objet lancé de RAPPY'S FAN de près, les noms et descriptions au menu, la console, le jeu en ligne.

Tests : `tests/test_montague327.py`, `tests/test_items176.py`.

## 9. Hors lot

- S-BERILL'S HANDS #1 (008E01) et Berill Photon : faits en phase 410, [doc 509](509-berill-photon.md).
- En ligne avec un Ver.2 d'origine : codes inconnus chez l'autre joueur, comme pour toutes les armes portées.
