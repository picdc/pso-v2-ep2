# 311 — Place dans l'extension : nos fichiers dans `/PSO/EP2` (phase 191)

_2026-12-20. Demande : `docs/21-coordination.md` §2, « Lieux », point 2. Code `ext/zone191/`, outil `tools/dc/zone154.py` (`OURS`),
branché par `zone168.configure`. Toutes les images à partir de la phase 168 en profitent._

## 1. Le problème

Le jeu garde en mémoire la liste des fichiers du dossier courant : 712 places. `/PSO` en a 681 et `/PSO/SCENE` 704 sur le disque
d'origine. Nos 200 fichiers débordaient. La phase 168 avait mis une table de 1 024 places dans l'extension : 45 088 octets.

## 2. La solution

- Nos fichiers ajoutés à `/PSO` et `/PSO/SCENE` vont dans un dossier à part, `/PSO/EP2`. Ceux de `/PSO/SET` et `/PSO/QUEST` ne bougent pas.
- Ce dossier a sa propre table : 256 places, 202 prises. Elle est lue une fois, à l'entrée dans `/PSO` (`game_system_init`).
- Le jeu retrouve sa table d'origine (8C43BA80, 712 places).
- À chaque ouverture, le nom est d'abord cherché chez nous, quel que soit le dossier courant. Le code des zones garde donc les mêmes noms.
- Un de nos fichiers ne doit pas porter le nom d'un fichier du jeu. L'outil s'arrête si c'est le cas, ou si un dossier déborde.
- Pour ajouter un fichier : rien à changer, donner `/PSO/NOM` ou `/PSO/SCENE/NOM` comme avant.

Toutes les ouvertures (chargements, musiques en flux, modèles, textures) passent par la table de fonctions de gdFs, en 8C403C8C.

## 3. Mots du jeu modifiés

| Mot | Avant | Rôle |
|---|---|---|
| 8C01BF28 | 8C376DF8 | entrée dans `/PSO` : lit aussi notre dossier |
| 8C403CA8, 8C403CAC | 8C375FA2, 8C37601A | ouverture |
| 8C403C98 | 8C375EFC | position et taille d'un fichier |

Rendus au jeu : 8C030844 et 8C030848 (table et nombre de places).

## 4. Place

| | Phase 190 | Phase 191 |
|---|---:|---:|
| Chargé | 442 368 | 442 784 |
| bss | 61 824 | 28 000 |
| **Libre sur 523 264** | **19 072** | **52 480** |

La réserve de 512 Ko ne change pas : le tas des zones non plus (144 Ko libres au plus bas, en Jungle Est, jeu de placements 0).

## 5. La suite : le code par zone

Pas fait ici. Tailles mesurées (code, données et bss, à 5 % près) :

| Famille | Octets |
|---|---:|
| Barba Ray et son tunnel | 60 000 |
| Gal Gryphon, données comprises | 56 000 |
| Gol Dragon et son arène | 49 000 |
| Gros monstres, chacun | 10 000 à 23 000 |

_Fait autrement en phase 192 (doc 312) : le module va dans le tas, sans emplacement fixe._ **Proposition pour la phase 192** : commencer par les boss seuls. Deux boss ne sont jamais chargés ensemble. Un emplacement de 64 Ko,
rempli à l'entrée de l'arène, rendrait environ 100 Ko, et Olga Flow s'y logerait. Les monstres des zones, qui se mélangent
davantage, peuvent attendre.

## 6. Essais

- Tests : `tests/test_zone191.py`, avec la vraie recherche de nom du jeu. Cinq cas, refus de l'outil compris.
- Image complète relue : 200 fichiers dans `/PSO/EP2`, au plus 706 entrées dans un dossier du jeu.
- Flycast, sur cette image :
  - les zones de l'épisode 2 et les trois arènes se chargent ; la Jungle Est, par le téléporteur principal : 144 Ko libres ;
  - Gol Dragon tué, sortie, ville, tas rendu ;
  - quête Ep1, puis quête Ep2, depuis l'épisode 2 ; retour au titre ; six zones de l'épisode 1.

**Non vérifié** : console, musiques et sons (jamais écoutés), couvercle ouvert puis refermé en jeu.
