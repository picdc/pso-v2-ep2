# 446 — Les huit armes de Montague (phase 327) : étude

_2026-12-22. Lot R6 du doc 450. Choix de l'utilisateur (transmis par la coordination) : porter les huit armes, puis ajouter les huit
recettes des quêtes 20 et 21 (phase 328, doc 447)._

## 1. Le manque

Montague échange un matériau de monstre contre une arme. Le GC a 20 recettes, le Ver.2 les 12 premières, avec les mêmes récompenses. Les huit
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
| GAL WIND | 18, cartes | Slicer | 000519 | 343 | 170 → 95 | MAHU |
| RAPPY'S FAN | 5 | Slicer | 000518 | 344 | 105 → 95 | genre natif |

Les trois griffes de Booma n'ont aucun code propre sur GC. Les cinq autres ont une classe propre ; ce que j'en ai lu :

- G-ASSASSIN'S SABERS : deux pièces du modèle tournent pendant l'attaque.
- GI GUE BAZOOKA : trois pièces tournent, et le tir a ses propres réglages.
- S-BERILL'S HANDS : une pièce tourne, l'arme se masque un moment.
- RAPPY'S FAN : l'éventail lancé est affiché deux fois plus grand.
- GAL WIND : la carte lancée a ses propres réglages.

Proposé : animations et tir du groupe DC, comme pour les armes déjà portées ; ces détails sont abandonnés et notés comme écarts.

## 3. Modèles et textures

Convertis à blanc avec l'outil actuel, sans erreur. Emplacement réservé par le jeu au modèle d'une arme : 0x2000.

| Arme | Modèle et texture GC | Place | Textures | Compressé, modèle + texture |
|---|---:|---:|---:|---:|
| GI GUE BAZOOKA | 174 | 0xF60 | 2 | 2 856 + 6 312 |
| S-BERILL'S HANDS #0 | 173 | 0x5C0 | 1 | 1 132 + 5 075 |
| G-ASSASSIN'S SABERS | 187 | 0xA40 | 1 | 1 880 + 5 971 |
| BOOMA'S CLAW | 184 | 0x680 | 1 | 1 184 + 5 437 |
| GOBOOMA'S CLAW | 185 | 0x680 | 1 | 1 187 + 5 513 |
| GIGOBOOMA'S CLAW | 186 | 0x660 | 1 | 1 178 + 5 399 |
| GAL WIND (lancé) | 194 | 0xA20 | 2 | 832 + 4 993 |
| RAPPY'S FAN (lancé) | 196 | 0x1300 | 3 | 1 708 + 4 740 |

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
- Proposé : code ajouté en fin de script, étiquette 426 dirigée vers lui, puis retour à 414. Aucune instruction d'origine ne bouge.
- Ordre des tests : les 12 du Ver.2, puis les 8. C'est l'ordre du GC.
- Textes : ceux des recettes du Ver.2 dans chaque langue ; seul le nom de l'arme change.

## 6. À vérifier pendant le portage

- S-BERILL'S HANDS : le modèle GC a un second objet, que le convertisseur ne garde pas. Peut-être l'autre main. À voir en jeu.
- Classes permises, nœud photon et traînées : à l'œil, comme pour MAHU (doc 294 §3).

## 7. Hors lot

- S-BERILL'S HANDS #1 (008E01) : il faut Berill Photon et une combinaison. Pas demandé.
- En ligne avec un Ver.2 d'origine : codes inconnus chez l'autre joueur, comme pour toutes les armes portées.
