# 541 — Mesures du TA : boss, Tour, Côte de nuit, cartes de quête ; Letter from Lionel jouée en entier (phase 342)

Suite des docs 520 et 540. Outils : `tests/jeu/ta340.py` (options `--quete` et `--combat`), `tests/jeu/lionel342.py`.

## 1. Mesures

Flycast, quatre personnages, équipe la plus lourde. Limite : 0,9 ; Jungle Est : 0,961.

Dans une quête, l'outil prend la quête au Labo, va à l'étage et vérifie que les objets chargés sont bien ceux de la quête.
Pour un boss, le volume dépend du combat plus que de la place. L'outil baisse donc les PV de tour en tour et mesure huit directions à chaque tour.

| Plan | Carte | Pire vue | Tas |
|---|---|---|---|
| Tour (zone184, étages 17 et 16 ; q494, étage 17) | `map_jungle07_00` | 0,355 | 1075 Ko |
| Labo 423, étage 1 | `map_ruins01_02` | 0,446 | 1190 Ko |
| Labo 423, étage 2 | `map_ruins02_02` | 0,507 | 1155 Ko |
| Labo 428, étage 3 | `map_space01_02` | 0,570 | 770 Ko |
| Labo 428, étage 4 | `map_space02_02` | 0,712 | 650 Ko |
| Côte de nuit, q201 | `map_jungle06_00` | **0,909 → 0,809** | 526 Ko |
| Côte de nuit, q216 | `map_jungle06_00` | 0,869 → 0,821 | 516 Ko |
| Côte de nuit, q239 (à 800 seulement) | `map_jungle06_00` | 0,758 | 545 Ko |
| Barba Ray | arène 14:7 | 0,491 | 1259 Ko |
| Gol Dragon | arène 16:8 | 0,624 | 1206 Ko |
| Gal Gryphon | arène 12:6 | 0,708 | 449 Ko |
| Olga Flow, formes 1 et 2 | arène 13:18 | 0,664 et 0,686 | 459 Ko |
| q494, étages 6, 7, 9 | Jungle Nord, Jungle Est, Côte | 0,795, 0,823, 0,823 | 213 Ko (étage 7) |
| Labo 435, étages 6, 7, 9 | Jungle Nord, Jungle Est, Côte | 0,839, 0,872, 0,800 | **126 Ko** (étage 7) |
| Labo 431, étage 7 | Jungle Est | 0,916 (exception de la carte) | **127 Ko** |
| Labo 432, étage 7 | Jungle Est | 0,847 | **130 Ko** |

La carte `map_seabed01_02` (q224) était déjà mesurée au doc 499 : 0,704.

## 2. Ce qui change

**Côte de nuit : vue de 800 à 650**, comme la Côte de jour. C'est la seule carte au-dessus de 0,9. Le brouillard suit (`coupe354.cpp`,
variante 27). Photos avant et après, quatre directions par endroit : même aspect.

- Extension : +32 octets (`__ext_end` 8CFFA740 → 8CFFA760). Mots du jeu modifiés : aucun.
- Image comparée à celle de la 341 : 723 fichiers identiques. Changent : le programme, `MAP_JUNGLE06_00N.REL` et trois `ZONE*_CODE.BIN`,
  ces quatre-là à taille égale.

## 3. À régler : le tas de trois quêtes du Labo, en Jungle Est

Les quêtes 431, 432 et 435 laissent 126 à 130 Ko libres à l'étage 7, sous le minimum de 150 Ko. Ce n'est pas dû à l'équipe : la 435 donne
129 Ko à un seul joueur. Ce n'est pas dû à cette phase non plus : elle n'ajoute que 32 octets. Aucun plantage vu.

Cause probable : chacune place **un seul Sinow Berill** à cet étage. Il garde en mémoire toutes les ressources de Sinow Beat (doc 435). La q494, sans
Sinow Berill à cet étage, laisse 213 Ko. Les autres quêtes de l'image n'en placent pas à l'étage 7, sauf l'essai `ZONE154`, non mesuré.

**Réglé en phase 343 (doc 542).** Rien n'est changé ici. Piste : ne charger que ce que Sinow Berill emploie vraiment des ressources de Sinow Beat.

## 4. Letter from Lionel, du début à la fin

Quête 16 jouée hors ligne en Normal, à un joueur. L'essai lit les registres de la quête et n'en écrit aucun.

| Étape | Vu |
|---|---|
| Introduction, voleur de pièces (Forêt 2) | dialogues, registres 0 et 1 |
| Tête de Lionel, puis Lionel au tableau de quête | registres 104 et 2, questions avec réponse au choix |
| Hildebear, bras droit | salle vidée reconnue, bras au sol (3 et 105) |
| Jambes (Forêt 1, Cavernes 2) | 101 et 102, puis le tableau de quête (8 et 9) |
| Corps chez le voleur, Lionel réparé | 254, puis 255 |
| Guichet | « You've been awarded 4500 Meseta. », drapeau 0x83 passé de 0 à 1, quête quittée |

Ce que l'essai fait à la place du joueur :
- il pose les conditions d'ouverture en mémoire ;
- il déplace le personnage d'un lieu à l'autre et change d'étage directement ;
- **il abat lui-même le Hildebear** : ses coups d'épée tombaient dans le vide. Le jeu a ensuite reconnu seul la salle vidée.

## 5. Limites

- Une vue varie d'environ 0,04 d'un passage à l'autre.
- Olga Flow : une première mesure à points fixes donnait 0,926, avec l'équipe posée en salle 2 pendant la forme 1. Le jeu ne permet pas cette
  situation. Le combat suivi, avec la vraie forme 2, ne dépasse pas 0,686.
- Boss : les démos d'entrée et de fin n'ont pas été balayées. Le doc 468 donnait 0,85 à l'entrée du Gol Dragon.
- q222 à la Tour (0,218) a été mesurée à un seul joueur : elle ne compte pas.
- Les quêtes 15, 19 et 22 restent à jouer en entier.
- Mesures sur Flycast. Rien sur console.
