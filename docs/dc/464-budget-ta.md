# 464 — Les cartes de l'épisode 2 tiennent dans la zone du TA (phase 354)

_2026-12-22. Remède au doc 436. Code : `ext/zone354`, `ext/zone169/cull169.cpp`, `tools/convert/`. Tests : `tests/test_budget354.py`.
Brouillon : `../scratch/p354/`. Sonde : celle de la phase 316._

_**Phase 358 (doc 468)** : distances revues pour quatre joueurs. Les mesures du §2 sont trop basses : la caméra ne suivait pas l'angle
demandé._

## 1. Ce qui change

| Moyen | Où | Effet |
|---|---|---|
| Distance de vue 800 au plus ; 700 aux Jungles Nord et Est | `zone152.VIEW_MAX`, `cli.py map --view-max` | flottant +4 de la racine du n.rel |
| Coupe élément par élément | `ext/zone354` | une salle reste tant que son bord est assez près ; ses éléments sont jugés un par un |
| Brouillard court, couleurs du GC | `ext354_fog_area` | plein à la distance de vue : ce qui est coupé était déjà noyé |
| Bandes recousues | `gj2nj._restitch` | −3 à −6 % de sommets, mêmes triangles, même sens |
| Sol de l'arène du Gol Dragon recoupé à 120 au lieu de 60 | `zone174.SPLIT` | arène de 1,14 à 0,85 |
| Refus à la construction | `cull.check_view`, appelé par `zone169.cull` | une carte qui voit trop loin arrête la chaîne |

- La coupe et le brouillard ne valent que pour les cartes à ciel ouvert : Montagne, Jungles, CCA, Côte, Côte de nuit. Arènes, Temple,
  Vaisseau, Fonds marins et Tour n'ont ni l'un ni l'autre.
- **Exception : Vaisseau à 1500.** C'est la distance de ces cartes dans le jeu d'origine, et le budget est tenu. Écrite dans
  `cull.VIEW_ORIGINAL`.
- L'arène dépassait surtout à cause de nous : le recoupage du sol (phase 174) ajoutait 8 162 triangles.

## 2. Mesures

Pire vue de chaque carte, volume rangé à l'écran divisé par 0x10F700. « Avant » : doc 436.

| Carte | Avant, libre | Après, libre | Avant, quêtes | Après, quêtes |
|---|---|---|---|---|
| Jungle Nord (2) | 1,33 à 1,52 | **0,90** | 1,10 | 0,85 (q494) |
| Jungle Est (4) | 1,40 à 1,43 | 0,88 | 1,41 | 0,82 (q494), 0,81 (q216) |
| Arène du Gol Dragon (8) | 1,14 | 0,85 | 1,15 | 0,86 (q222) |
| Vaisseau (13 à 16) | 0,83 | 0,80 | 0,87 | 0,84 (q494) |
| Fonds marins (19, 21) | 0,79 | 0,76 | 0,78 | 0,73 (q494) |
| Côte de nuit (27) | — | — | 1,19 à 1,38 | 0,66 (q201), 0,62 (q222), 0,61 (q216) |
| Côte (5) | 1,21 | 0,65 | 1,20 | 0,62 (q494, q201), 0,61 (q216) |
| Montagne (0, 1) | 0,97 | 0,53 | 0,89 | 0,48 (q494), 0,43 (q239) |
| Arène v6 | 0,50 | 0,49 | | |
| Temple (9 à 12) | 0,45 | 0,42 | 0,34 | 0,32 (q222) |
| Arène v7 | 0,41 | 0,41 | | |
| Fonds marins v18 | 0,39 | 0,39 | | |
| CCA (3) | 0,66 | 0,29 | 0,66 | 0,32 (q222) |
| Tour (17) | — | — | 0,30 | 0,31 (q222), 0,20 (q494) |

- Tout est sous 0x10F700, avec 10 % de marge. Jungle Nord est juste à la limite de cette marge (0xF418C).
- Les passes varient de quelques centièmes : ennemis, caméra, effets.
- **Côte de nuit de q239** : la sonde pose le joueur sous le sol, comme en 316. Sa valeur (0,13) ne compte pas. Même carte, mesurée dans
  trois autres quêtes.

## 3. Défaut trouvé : le numéro de brouillard de la zone 0x12

- La table du jeu (8C31D6C0) a 18 entrées. Pour la zone 0x12, le jeu lit le mot suivant, un pointeur (0x8C31D710), et le prend pour un
  numéro d'entrée. Défaut présent depuis la première carte de l'épisode 2.
- L'entrée lue à cette adresse folle est vide : la table de densité n'est pas refaite, celle de la carte d'avant reste.
- Sans effet visible jusqu'ici. Avec le nouveau brouillard, l'arène du Gol Dragon devenait **noire** si l'on y entrait après une jungle.
- Corrigé : les cartes de l'épisode 2 sans brouillard à nous prennent l'entrée 47 (noire, loin 4000, densité nulle).

## 4. Sol de l'arène : plaques noires dans Flycast seulement

- Le sol empile cinq couches translucides. Flycast les trie par triangle dans son réglage par défaut, et se trompe parfois : des plaques
  noires apparaissent. Elles existaient avant ; elles sont plus fréquentes avec un sol recoupé à 120 (60 vues au hasard : 10 vues
  sombres contre 5).
- Avec le tri par pixel (`pvr.rend = 3`), qui est celui de la console, le sol est entier sur les deux images (3 vues contre 6, le reste
  étant des ombres du boss).
- Pour jouer dans Flycast : choisir « Per Pixel » dans les réglages vidéo.

_Phase 357 : cause prouvée, doc 467. Phase 356 : Jungle Nord remesurée posée au sol, **0,92** et non 0,90 (doc 466)._

## 5. Pistes écartées

- **UV16** : gain estimé −7 à −9 %. Les sommets du TA sont écrits par Ninja avec des UV de 32 bits ; il faudrait changer la
  bibliothèque, pas la conversion. Non fait, le budget est tenu sans.
- **Bandes idéales** (−18 à −24 % au doc 436) : borne hors d'atteinte. Recoudre donne −3 à −6 %.
- **Découpe des grosses salles** : inutile, la coupe par élément fait ce travail.

## 6. Mots du jeu et octets

- Trois détours : 8C031C98 (salles visibles), 8C0319FC (objets compilés), 8C1219E4 (brouillard de zone).
- Entrée 57 de la table des brouillards, vide sur le disque : réécrite à l'entrée d'une carte.
- Extension, avec tout master 49dad6c : charge jusqu'à 8CFDC1E0, bss jusqu'à 8CFE8200.

## 7. Vérifié

- Triangles identiques avant et après la recouture (valeurs et sens) sur quatre cartes : arène, Jungles Nord et Est, Temple.
- qemu-sh4 : coupe des salles, brouillard des 28 variantes.
- Flycast, image sur master 49dad6c : arène atteinte après la Jungle Nord, éclairée ; jungles et arène remesurées (0,82 à 0,86), cadence normale.
  Les autres cartes du tableau ont été mesurées juste avant le correctif du §3, qui ne change que le numéro de brouillard.
- Suite : 1089 tests, 0 échec, 17 sautés.

## 8. Reste à voir

- Une position choisie au hasard peut tomber hors du chemin : les vues du balayage ne sont pas toutes atteignables en jeu.
- **Rien n'est mesuré sur console.** Le volume vient du modèle de la phase 316. Le témoin `--temoin-ta` tranchera.
- Le brouillard court change l'aspect : on voit moins loin que sur GameCube (fin à 700 ou 800, contre 1000 à 3000).
- La phase 317 (PNJ dans l'image commune) a été faite en parallèle. Elle ne touche que `image260.py` ; aucun conflit au rebase de la 307.
