# 473 — Classes GC : modèles et textures (phase 373)

_2026-12-23. Suite du doc [472](472-classes-gc-tables.md). HUcaseal 9, FOmar 10, RAmarl 11._

Les trois classes ont leur vrai corps, avec les 18 costumes et les 25 peaux du GC. La création reste à faire (phase 374).

## 1. Fichiers

`tools/dc/modeles373.py`, appelé par `classes372.py` (même option, `--classes-gc`).

| GC | DC | Ligne de modèles |
|---|---|---|
| plJ (HUcaseal) | PLO | 14 |
| plK (FOmar) | PLP | 15 |
| plL (RAmarl) | PLQ | 16 |

- 59 fichiers neufs dans `/PSO/EP2` : corps, têtes, cheveux, coiffes, `NJ.BML`, `SMP.REL`, `TEX.AFS`.
- `PLZSMPNJ.AFS` : 70 petits modèles de plus (350). Entrées 210, 252 et 266 du fichier GC.
- Textures : 386, 321 et 333. Les 11 communes à toutes les classes sont celles du DC. Les autres ont un GBIX à nous (0x0C373000 et suite).
- `/PSO/EP2` passe de 384 à 448 places (409 prises).

## 2. Code

- Sept tables du jeu recopiées avec trois lignes de plus. Les lignes 0 à 13 sont celles d'avant, à l'octet.
- 8C034A70 : charge 17 archives de textures au lieu de 14.
- 8C034B20 : numéro de costume à deux chiffres dans le nom des textures.
- Cheveux mobiles : 14 lignes du GC ajoutées à la table 8C30A074.

## 3. FOmar dans la tranche

La mémoire des modèles d'un joueur fait 0x9500 octets (38 144). Le jeu écrit au-delà sans le voir.

- Au GC, trois coiffures dépassent, jusqu'à 39 168 octets.
- Les bandes de triangles sont refaites : mêmes triangles, moins d'octets. Cela suffit pour les coiffures 2 et 5.
- Coiffure 8 : 12 sommets retirés, écart de 0,17 unité au plus.
- Résultat : 38 080 octets au pire. **La tranche ne grandit pas.**

## 4. Pièges

- Le jeu mélange corps et petits modèles sommet par sommet, pour les proportions. Avec les mauvais petits modèles, le corps éclate.
  L'outil refuse maintenant des listes de sommets différentes.
- `smp.rel` : la première liste de sommets est à l'adresse 0, qu'un parcours prend pour un pointeur nul.
- Dolphin : le modèle du joueur n'est chargé qu'à l'entrée en partie. Il faut poser la tenue au menu.

## 5. Contrôles

- `plAsmp.rel` (HUmar) converti : égal au fichier du DC, à l'octet. Celui de RAcast diffère sur 103 mots ; trois regardés, tous du
  dernier chiffre ou presque.
- Chaque texture que le jeu peut demander existe, pour tout costume, peau et visage.
- Flycast contre Dolphin, huit tenues, de dos et de face : mêmes modèles, mêmes textures, mêmes coiffures.
- Image : « contrôle : OK ». 245 fichiers de quête identiques à l'octet à ceux de la phase 372.

## 6. Mesures

Jungle Nord, jeu libre, quatre joueurs (trois équipiers PNJ habillés, tenus devant la caméra), 72 vues :

| Équipe | Tas principal, au plus bas | `obj_heap` | TA (sur 0x10F700) | Images par seconde (un relevé) |
|---|---|---|---|---|
| 4 FOmar, coiffure 8 | 928 864 | 269 576 | **0,96** | 31 |
| RAcaseal, FOnewm, HUnewearl, FOmarl | 805 056 | 267 256 | **0,96** | 20 |

- **Le TA dépasse 0,9 à quatre joueurs, avec ou sans les classes GC.** Les classes GC n'ajoutent rien. C'est une estimation du
  volume rangé, comme aux docs précédents (0,79 à un joueur).
- Les écarts de tas viennent des armes et du tirage des équipiers.
- Extension : 33 632 octets de plus que la phase 372. Marge : 48 032.
- Disque : 8,8 Mo. Il reste 89 096 secteurs.

## 7. Pas vérifié

- Le tas dans la quête la plus lourde (q216). Les tranches n'ont pas changé, donc aucun changement attendu.
- Les cheveux en mouvement, côte à côte avec le GC.
- L'écran de création (`NJ.BML`, `SMP.REL`) : phase 374.
- Les tenues non photographiées : seule l'existence de leurs textures est contrôlée.
