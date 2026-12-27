# 568 — Les zones de l'épisode 2 à trois et quatre en ligne (phase 370)

_2026-12-27. Bancs : `tests/jeu/quatre370.py`, `tests/jeu/dubwitch370.py`, `tests/jeu/sonde370.py`. Mesures sur l'image de la phase 369. **Aucun changement
du jeu dans cette phase.**_

## 1. Résultat

Quatre consoles Flycast, équipe lourde (RAcaseal, FOnewm, RAcaseal, FOmar), partie « Ver.2 Episode 2 » en Hard. A crée la partie. B, C et D rejoignent
l'un après l'autre **pendant que les autres se battent**. À 70 % des monstres, le chef s'éteint et les autres finissent. Les consoles sont comparées à
chaque étape : monstres, points de vie, objets, interrupteurs.

| Étage | Vidé | Écarts | Creux du tas | Plus grand bloc | Tampon au plus |
|---|---|---|---:|---:|---:|
| 1 | 81 sur 81 | 0 (§2) | 627 456 | 471 104 | 17 888 |
| 2 | 79 sur 79 | 0 | 595 968 | 476 864 | 17 992 |
| 3 | 78 sur 78 | 0 | 348 160 | 226 016 | 18 112 |
| 4 | 83 sur 83, 82 chez D | Dubwitch (§3), points de vie (§4) | 338 720 | 251 680 | 18 272 |
| 5 | 19 sur 19 | 0 | 1 108 960 | 906 176 | 17 820 |
| 6 | 37 sur 37 | 0 | 738 336 | 651 616 | 17 628 |
| 7, Jungle Est | 39 sur 39, deux passages | 0 | 287 488 | 166 112 | 18 208 |
| 8 | 69 sur 69 | 0 | 776 384 | 655 104 | 18 236 |
| 9 | 58 sur 58 | 0 | 575 008 | 488 992 | 18 064 |
| 10 | 74 sur 74 | points de vie (§4) | 178 688 | 63 584 | 17 648 |
| 11, carte 22 | 85 sur 85 | 0 | 146 432 | 63 808 | 17 832 |
| **11, carte 21** | 78 sur 78, quatre passages | points de vie (§4), deux passages | **62 464** | **26 272** | 18 436 |

- 0 refus de mémoire et 0 « Ignored error » partout.
- **Carte 21 : sous la règle** du doc [542](542-charge-memoire.md) (65 536 et 32 768). Voir §5.
- Trois consoles, le chef passe en ville puis revient : étages 2 (84 sur 84), 7 (39 sur 39) et 10 (77 sur 77), 0 écart.

## 2. Un écart du banc

Étage 1, premier passage : un Rappy existait chez A et pas chez C. L'arrivant était resté au point de départ, loin des autres. Le banc l'amène maintenant près
d'eux avant de comparer. Second passage : 0 écart. La cause exacte n'a pas été cherchée plus loin.

## 3. Le Dubwitch reste debout chez l'absent : défaut du jeu d'origine

Un Dubwitch détruit pendant qu'un joueur n'est pas sur l'étage est encore debout quand ce joueur arrive, avec tous ses points de vie.

- Mesuré par `dubwitch370.py`, B en ville : épisode 2, étage 4, **et épisode 1, Mines, étage 7**. La destruction est provoquée (bit « mort » posé) ; le jeu fait
  le reste.
- `TOCtrlDubchik::on_destroyed` (8C1A1548) note l'état 1, et non 0x800, et marque sa fiche « vaincue » sur place seulement, sans message 6x76. Celui qui n'est pas là
  garde une fiche à créer.
- Le code du GameCube (8015xxxx, `dc_TOCtrlDubchik_on_destroyed`) note la même valeur.
- L'étage 4 a pu être vidé malgré lui. **Non corrigé.**

## 4. Points de vie différents après une arrivée

Un ou deux monstres blessés, de 3 à 184 points d'écart, juste après une arrivée. L'écart n'apparaît plus à la comparaison suivante. Deux formes :

- **Coups croisés** (étage 11) : deux joueurs frappent le même monstre au même moment. Le message 6x0A porte le total des dégâts, pas le coup. Chacun garde le total reçu en
  dernier. Le coup suivant remet tout le monde d'accord.
- **Arrivant en retard** (étages 4 et 10) : le monstre a tous ses points de vie chez l'arrivant. À l'étage 4, le tableau des dégâts est juste mais le monstre ne les
  a pas ; à l'étage 10, le tableau est à zéro. **Cause pas établie.** Pas comparé avec l'épisode 1.

## 5. Mémoire à quatre, carte 21

| Passage | Creux du tas | Plus grand bloc | Tampon au plus |
|---|---:|---:|---:|
| 1 | 64 544 | 26 272 | 18 436 |
| 2 | 63 936 | 30 752 | 18 084 |
| 3 | 64 544 | 32 448 | 17 956 |
| 4, avec la sonde du TA | 62 464 | 28 352 | 18 380 |

- Le plus bas vient à l'arrivée de D, ou chez D pendant son chargement. À l'arrivée de C : 70 272 au moins, dans la règle.
- Le tampon des paquets (56 Ko) ne déborde pas : 18 436 octets au plus, marge de 38 908. Mesuré en réseau local. Un modem, plus lent, peut le remplir davantage.

**Essai d'un tampon de 40 Ko** (quatre mots changés en mémoire, pas dans l'image), deux passages :

| Passage | Creux du tas | Plus grand bloc | Tampon au plus |
|---|---:|---:|---:|
| 1 | 80 736 | 31 712 | 17 936 |
| 2 | 80 928 | 28 672 | 18 036 |

Le creux revient dans la règle, avec 15 200 octets de marge. **Le plus grand bloc reste dessous** : la mémoire est morcelée, et le tampon n'y change rien. 0 refus dans
les six passages. **Suite** : 40 Ko depuis la phase 372, et le bloc accepté pour ce cas (doc [577](577-tampon-40-ko.md)).

## 6. Volume du TA

Quatre vrais joueurs au même endroit, devant le monstre le plus proche, caméra derrière le joueur, huit directions, sur les quatre consoles.

| Étage | Endroits mesurés | TA au plus | Limite |
|---|---:|---:|---:|
| 7, Jungle Est | 2 | 0,683 | 0,961 |
| 11, carte 21 | 2 | 0,606 (14 monstres) | 0,9 |

Deux endroits par étage seulement : les pires vues restent celles des docs [520](520-mesures-variantes.md) et [542](542-charge-memoire.md), à quatre personnages hors ligne.

## 7. Pas vérifié

- Les boss à quatre sont dans le doc [569](569-boss-a-quatre.md).
- Autres étages à trois consoles ; TA à quatre humains ailleurs qu'aux étages 7 et 11. q494 en ligne : doc [578](578-q494-en-ligne.md).
- Une vraie console et un vrai modem.
