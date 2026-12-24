# 468 — Distance de vue réglée pour quatre joueurs (phase 358)

_2026-12-23. Suite des docs 464 et 466. Code : `zone152.VIEW_MAX`, `cull.VIEW_LIMITS`, `ext/zone354`. Tests : `tests/test_budget354.py`.
Brouillon : `../scratch/p358/`._

**Remplacé en partie par le [doc 520](520-mesures-variantes.md)** : les mesures d'ici pouvaient garder les placements d'une autre variante. Distances
actuelles : Jungle Nord 460, Jungle Est 520, Côte 650, Vaisseau 1200 et 1300, Fonds marins bas 480.

## 1. Ce qui change

| Carte | Avant | Après | Pire vue à quatre, après |
|---|---|---|---|
| Jungle Nord (6:2) | 700 | **590** | 0,888 |
| Jungle Est (7:4) | 700 | **600** | **0,961** : dépasse, voir §4 |
| Vaisseau (étages 3 et 4) | 1500 | **1400** | 0,873 |
| Fonds marins 10 (`map_seabed01`) | 600 | **520** | 0,896 |
| Fonds marins 11 (`map_seabed02`) | 600 | **540** | 0,886 |

- Jungles : le brouillard est plein à la distance de vue, comme la coupe. Fonds marins et Vaisseau n'ont pas de brouillard à nous.
- La construction refuse maintenant une carte au-delà de **sa** limite. Avant, elle ne refusait qu'au-delà de 800 (1500 au Vaisseau).
- La limite vient des mesures à quatre personnages. La construction ne calcule pas elle-même le volume.

## 2. Défauts des sondes précédentes

- **La caméra ne suivait pas l'angle demandé** (phases 316 à 355) : seul le joueur tournait. Les maxima des docs 436 et 464 sont donc
  trop bas. Remède : tenir aussi l'angle du mode « joueur » de la caméra (objet pointé par 8C30ED28, +0x34) à chaque image.
- **Des variantes demandées n'étaient pas chargées** en jeu libre. Quand `quest_floor_maps_active` (8C527F44) n'est pas nul, le jeu lit
  la variante dans `quest_floor_maps` (8C4F2450, 12 octets par étage : carte en +0, variante en +4) et non dans `map_variations`.
  Hors quête, la Tour (étage 17) n'est pas rattachée à la zone 0x12 : il faut écrire aussi la carte.
- **Points** : positions des monstres et objets de l'image, ramenées au monde et contrôlées sur le sol, plus le centre des salles. Tour :
  sols de sa collision.
- Doc 466, corrigé : le point (100, 0, −690) de la Jungle Nord est un vrai sol, à 0. Les images noires étaient les parois d'un passage.

## 3. Mesures

Jeu libre, joueur et trois équipiers tenus devant la caméra, 8 directions. Volume rangé à l'écran divisé par 0x10F700.

Cartes inchangées, équipe RAcaseal, FOnewm, HUnewearl, FOmarl, environ 28 points :

| Carte | Pire vue | Carte | Pire vue |
|---|---|---|---|
| Côte 9:5 | 0,75 | Temple 2:11 et 2:12 | 0,46 et 0,52 |
| Côte de nuit 16:27 | 0,73 | Arène du Gol Dragon 16:8 | 0,85 (entrée du boss) |
| Montagne 8:1 et 8:0 | 0,72 et 0,57 | Temple 1:9 et 1:10 | 0,42 et 0,38 |
| Arène 12:6 | 0,59 | Arène 13:18 | 0,33 |
| CCA 5:3 | 0,59 | Tour 17:17 | 0,30 |
| Arène 14:7 | 0,48 | | |

Balayage fin : points tous les 13 à 35 unités autour des pires vues, avec l'équipe la plus lourde, **deux Flowen et deux Elly** (doc 500).
Hors ligne, le test « en ligne » du jeu est forcé en mémoire, pour l'essai seulement.

| Carte | À l'ancienne distance, grille | À la nouvelle, balayage fin |
|---|---|---|
| Jungle Nord 6:2 | 0,99 | 0,888 |
| Jungle Est 7:4 | 1,00 | **0,958** (0,961 avec RAmarl, HUcaseal, FOmar, FOmarl) |
| Vaisseau 3:13 et 3:14 | 0,89 et 0,93 | 0,845 et 0,873 |
| Vaisseau 4:15 et 4:16 | 0,93 et 0,83 | 0,840 et 0,859 |
| Fonds marins 10:19 et 10:20 | 0,96 et 0,78 | 0,821 et 0,896 |
| Fonds marins 11:21 et 11:22 | 0,89 et 0,90 | 0,877 et 0,886 |
| Côte 9:5 (inchangée) | 0,75 | 0,782 |
| Côte de nuit 16:27 (inchangée) | 0,73 | 0,765 |
| Montagne 8:1 (inchangée) | 0,72 | 0,736 |

- **Non refaites avec cette équipe** : Montagne 8:0, CCA, Temple, Tour et les quatre arènes. Elles vont de 0,30 à 0,59 avec les autres
  équipes, et 0,85 dans la scène d'entrée du Gol Dragon.
- Le balayage fin monte jusqu'à 0,12 au-dessus de la grille : **une grille seule ne suffit pas à garantir la limite.**
- Fonds marins : le volume saute quand la salle derrière une porte fermée passe sous la distance de vue. La distance déplace ce saut.
- Arènes, 40 secondes à partir de l'arrivée, équipe RAmarl, HUcaseal, FOmar, FOmarl : Gol Dragon 0,85 dans la scène d'entrée (caméra haute), puis 0,63 au plus ;
  12:6 : 0,58 ; 14:7 : 0,47 ; 13:18 : 0,43. La grille seule, faite après la scène d'entrée, donnait 0,45 au Gol Dragon.
- Quête q494, un joueur, Jungle Nord à 600 : 0,77.
- Tas principal au plus bas : 256 Ko (Fonds marins 11:21). `obj_heap` : 194 Ko. Cadence de 15 à 32 images par seconde selon le relevé.

## 4. Jungle Est : le coin qui dépasse

- Autour de (700, 16, −500), vers la cascade : 0,961 à 600, 0,942 à 570, 0,933 à 550. La distance n'aide presque plus : le volume est
  tout près du joueur.
- Rien n'atteint 1 : pas de débordement attendu, mais 4 % de marge au lieu de 10.
- Balayage serré à 600 : 25 vues sur 296 au-dessus de 0,9, aucune à 1. **Seule exception**, acceptée par la coordination : on
  garde 600.
- Remède possible : alléger le décor de ce coin. À décider après l'essai sur console.

## 5. Vérifié

- Image sur master 4c7e9f5 : « contrôle : OK ». Fin de l'extension : 8CFF6740, limite 8CFFFC00.
- Aucun fichier de quête ne change, à l'octet, entre l'image d'avant et les images de cette phase.
- Brouillard des Jungles Nord et Est, photos à 700 et 600 à cinq endroits, et à 590 à deux endroits de la Jungle Nord : pas de coupure nette vue. Les ennemis et objets diffèrent d'une
  photo à l'autre, donc la comparaison reste à l'œil.
- Suite : 1150 tests, 0 échec, 17 sautés.

## 6. Mots du jeu et octets

- Aucun détour nouveau, aucun mot du jeu en plus. `ext/zone354` : une constante de plus et un test de variante.
- Données : le flottant +4 de la racine des n.rel (Jungles 02 et 03, Vaisseau, Fonds marins).

## 7. Pas vérifié

- **Console** : le volume vient du modèle de la phase 316. Le témoin `--temoin-ta` tranchera.
- **Fonds marins, aspect** : photos à 600 et 560 à six endroits seulement, sans différence visible, et une vue de 10:20 à 560, 440 et 300.
  Aucune comparaison de photos à 520 et 540. Les autres points de vue n'ont pas été regardés : une longue enfilade de salles pourrait
  montrer un bout manquant.
- Vaisseau à 1400 : aspect non comparé à 1500.
- Quatre personnages en combat, avec techniques et photons : non mesuré.
- Les quêtes à quatre : la sonde ne sait pas y entrer avec des équipiers.
