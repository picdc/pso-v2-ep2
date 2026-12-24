# 533 — Code froid compilé sans recopie en ligne (phase 423)

_2026-12-24. Spec : `specs/423-inline-selectif/spec.md`. Banc : `tests/jeu/cadence423.py`._

## 1. Résultat

- Le compilateur recopie les petites fonctions à chaque appel. `-cw_inline noauto` l'en empêche : moins de code, quelques appels
  de plus.
- Posée sur 15 sources froides, l'option rend **5 440 octets** : marge 2 816 -> **8 256** sur 523 264 (master avec 341, 420 et 421).
- Seules les options de compilation changent.
- La cadence ne bouge pas. Le code chaud est identique au bit près.

## 2. Classement

Froid : menus, sauvegarde, quêtes, objets, chargement. Dans le doute, chaud. Tailles et gains en octets, mesurés source par source,
avant l'arrivée de la phase 341.
La colonne « À chaque image ? » vient du rôle de chaque source et de ses points d'appel ; elle n'a pas été mesurée.
73 autres sources de l'extension ne changent pas de taille : elles restent comme elles sont. `cadre421` a l'option depuis la
phase 421.

### Froid (option posée)

| Source | Taille | Gain | Rôle |
|---|---|---|---|
| `guichet406` | 4284 | 1416 | menu du guichet |
| `zone190_193` | 3876 | 976 | choix de l’épisode, début de partie |
| `sauve296` | 3356 | 620 | sauvegarde |
| `banque297` | 2490 | 616 | banque |
| `quest323` | 1766 | 260 | opcodes de quête |
| `compte298` | 652 | 256 | limite des matériaux |
| `quest248` | 1064 | 236 | opcodes de quête |
| `combi179` | 3082 | 228 | combinaisons d’objets |
| `combi189` | 1052 | 208 | combinaisons d’armes |
| `zone197` | 923 | 200 | chargement des ennemis d’un étage |
| `zone216` | 597 | 128 | quêtes du Labo |
| `files191` | 400 | 120 | recherche de fichier |
| `creation374` | 662 | 92 | création de personnage |
| `quest320` | 1350 | 40 | opcodes de quête |
| `gift185` | 550 | 40 | objet offert |
| **Total** | | **5436** | |

### Chaud (option non posée)

| Source | Taille | Gain possible | À chaque image ? | Rôle |
|---|---|---|---|---|
| `gee` | 20452 | 5100 | oui, par ennemi | Gee : IA, tirs, dessin |
| `epsilon` | 19892 | 4968 | oui, par ennemi | Epsilon : IA, satellites, dessin |
| `gigue` | 20277 | 4412 | oui, par ennemi | Gi Gue : IA, tirs, dessin |
| `gibbles` | 18358 | 4264 | oui, par ennemi | Gibbles : IA, dessin |
| `delbiter` | 16600 | 3912 | oui, par ennemi | Delbiter : IA, dessin |
| `mericarol` | 16185 | 3192 | oui, par ennemi | Mericarol et variantes : IA, dessin |
| `gibbon` | 22335 | 3028 | oui, par ennemi | Ul Gibbon, Zol Gibbon : IA, dessin |
| `recobox` | 17602 | 2760 | oui, par ennemi | Recobox et Recon : IA, dessin |
| `armes420` | 12908 | 2608 | oui, pendant une attaque | projectiles et effets des armes du GC |
| `berill` | 17921 | 2148 | oui, par ennemi | Sinow Berill, Spigell : IA, dessin |
| `merillia` | 9364 | 1448 | oui, par ennemi | Merillia, Meriltas : IA, dessin |
| `objects163` | 10531 | 1344 | oui, par objet visible | objets de la Montagne |
| `arena172` | 4936 | 1298 | oui, dans l’arène | décor du Gal Gryphon |
| `arena174` | 4142 | 1084 | oui, dans l’arène | écrans et colonnes du Gol Dragon |
| `arena173` | 5876 | 916 | oui, dans l’arène | tunnel du Barba Ray |
| `zone184` | 4895 | 588 | en partie | la Tour : chargement et objets |
| `objects169` | 3023 | 568 | oui, par objet visible | objets GC divers |
| `rocks165` | 3043 | 476 | oui, par objet visible | rochers et herbe |
| `tampon308` | 1874 | 428 | oui, à chaque bande dessinée | garde du tampon de sommets : le plus sensible |
| `cull169` | 1296 | 412 | oui, à chaque salle | décor hors écran non dessiné |
| `npc170` | 1648 | 408 | oui, par PNJ équipier | soins et atomiseurs des PNJ |
| `units177` | 700 | 384 | non : quand un état est infligé | unités Cure |
| `combat171` | 3108 | 340 | oui | plaques, palette, radar |
| `carte299` | 1300 | 296 | oui, carte ouverte | titre, aide, boussole |
| `doors336` | 2932 | 220 | oui, par porte | portes des Fonds marins |
| `regles353` | 608 | 148 | non : quand un état est infligé | gel et choc |
| `zone175` | 3801 | 140 | en partie | Temple : chargement et boucle |
| `coupe354` | 772 | 132 | oui | distance de vue |
| `descelle419` | 764 | 124 | non : à chaque victime | compteur de SEALED J-SWORD |
| `regles352` | 788 | 100 | non : par coup | règles de combat |
| `eq273` | 1092 | 88 | non : par technique | bonus de technique |
| `shield207` | 416 | 84 | non : par coup | boucliers |
| `zone168` | 710 | 80 | en partie | arène du Gal Gryphon |
| `regle238` | 410 | 80 | non : au rechargement | pièges d’androïde |
| `zone161` | 336 | 76 | en partie | corrections de la Montagne |
| `zone195` | 208 | 72 | non : au changement d’étage | garde de l’arène d’Olga |
| `terminal335` | 714 | 68 | oui, par terminal | écran vert des terminaux |
| `warp334` | 1646 | 64 | oui, par téléporteur | téléporteurs de la Jungle |
| `zone230` | 489 | 56 | en partie | Dolmolm des Fonds marins |
| `zone215` | 413 | 52 | en partie | Sinow Zoa et Deldepth : chargement |
| `regle237` | 280 | 48 | oui | repos du Newman et de l’androïde |
| `npc313` | 228 | 48 | en partie | Rappy de quête |
| `arena193` | 725 | 48 | oui, dans l’arène | arène d’Olga Flow |
| `items176` | 1490 | 40 | en partie | objets : table et usage |
| `zone152` | 2478 | 28 | en partie | Montagne : chargement et boucle |
| `komorebi` | 884 | 24 | oui, par rai visible | rais de lumière |
| `zone199` | 594 | 16 | en partie | Fonds marins : chargement |
| `zone182` | 703 | 16 | en partie | Vaisseau : chargement |
| `loot202` | 120 | 12 | non : par butin | butin |
| `regle236` | 196 | 4 | non : par bonus | bonus d’attaque et de défense |
| **Total** | | **48250** | | |

Les 39 sources des modules de zone (boss, Fonds marins) ne comptent pas dans l'extension. Elles restent chaudes. Gain possible :
75 088 octets de tas dans leurs zones.

## 3. Cadence

Trois étages de l'épisode 2, équipe de quatre, sept points par étage, 600 trames par point. À 30 images par seconde, on aurait 300
images par point. Le jeu ralentit donc vraiment dans ces combats, avec ou sans la phase.

| Image | Fonds marins bas (15 monstres) | Montagne (13) | Vaisseau (9) | Total | Marge |
|---|---|---|---|---|---|
| Avant | 1777 | 1752 | 1901 | 5430 | 2 816 |
| Avant, second passage | 1777 | 1750 | 1905 | 5432 | 2 816 |
| **Après (cette phase)** | 1775 | 1752 | 1903 | 5430 | **8 256** |
| Tout froid (essai) | 1772 | 1747 | 1903 | 5422 | 56 544 |

- Le même jeu mesuré deux fois varie de 3 images au plus par point.
- **Tout froid** : image d'essai hors dépôt, avec l'option sur toutes les sources, modules compris. Elle perd 8 images sur 5 430 (0,15 %) ;
  l'écart le plus grand est de 7 images sur un point des Fonds marins.
- Limite : Flycast compte les instructions, mais pas les défauts de cache. Sur console, un appel de plus coûte un peu plus, et
  un code plus court tient mieux dans le cache. Seul un essai sur console tranchera.

## 4. À décider

Passer d'autres sources en froid. Du moins risqué au plus risqué :

| Lot | Sources | Gain |
|---|---|---|
| A. Pas à chaque image | `units177`, `regles353`, `descelle419`, `regles352`, `eq273`, `shield207`, `regle238`, `zone195`, `loot202`, `regle236` | 1096 |
| B. Ennemis | les dix sources d'ennemis | 35232 |
| C. Arènes et objets du décor | `arena*`, `objects*`, `rocks165`, `zone184`, `doors336` | 6542 |
| D. Tout le reste, rendu compris | | 5380 |

## 5. Vérifié

- Objets compilés avant et après : 178 sources, 15 différentes, celles du tableau.
- Images avant et après : contrôle OK, 291 quêtes identiques.
- Suite complète, qemu compris.

## 6. Pas vérifié

- La console.
- L'image « tout froid » : seulement construite et mesurée sur ces trois étages. Ni suite, ni boss, ni épisode 1.
