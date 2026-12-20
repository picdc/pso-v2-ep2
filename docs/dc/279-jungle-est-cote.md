# 279 — Jungle Est et Côte (phase 167)

_2026-12-20. Suite de `269-jungle-nord-cca.md`, `277-gi-gue.md` et `278-mericarol.md`. Image :
`pso/scratch/p167/gdi/disc.gdi`, piste 3 `ced3a4d4…`. Outil : `tools/dc/zone167.py`. Essai console à faire._

## 1. Ce qui est ajouté

La première quête ne change pas. Il n'y restait que deux étages : les six parcours nouveaux ont leur propre quête,
« Ep.II eastern jungle ». Même guide en ville : Jungle East (3), Seaside (3).

| Parcours | Étage DC | Placements GC | Ennemis | Atteignables | Sortie |
|---|---|---|---:|---:|---|
| Jungle Est 1 | 0x11 | `map_jungle03_00_off` | 38 | 38 | (10, -54, -995) |
| Jungle Est 2 | 0x10 | `map_jungle03_01_off` | 39 | 39 | (870, -46, -590) |
| Jungle Est 3 | 0x0A | `map_jungle03_02_off` | 39 | 39 | (10, -54, -1010) |
| Côte 1 | 0x09 | `map_jungle05_00_off` | 57 | 49 | (-2070, 10, -90) |
| Côte 2 | 0x08 | `map_jungle05_01_off` | 60 | 58 | (-1920, 10, -140) |
| Côte 3 | 0x07 | `map_jungle05_02_off` | 61 | 61 | (-1672, 10, -578) |

- Un Mericarol par parcours de la Jungle Est, un Gi Gue par parcours de la Côte.
- Objet nouveau : 0x0213, bois flotté (GC `TOJungleDesign`), trois tailles. `ext/zone167/zone167.cpp`.
- **Ennemis inatteignables de la Côte** : ils le sont aussi sur GC. `set_event_trigger` (DC 8C187390, GC 80208674) lance
  le premier événement du numéro demandé, puis s'arrête.
  - Côte 1 : 3121 et 3122 existent en double, chacun n'est demandé qu'une fois (6 Gee) ; personne ne demande 712 (2 Gee).
  - Côte 2 : aucun événement pour la vague 7 de la salle 3 (2 Gee).

## 2. Menu de la guilde

`QTOFFTITLELIST_*.REL` : table de 25 entrées, nombre lu dans le fichier, liste de 64 lignes au plus (8C1A0080). L'outil
insère une 26e entrée après celle de la première quête. « Download Quest » reste la dernière.

## 3. Ressources selon la carte

Tous les ennemis d'une zone étaient chargés sur toutes ses cartes. Avec deux de plus, la Jungle Est n'aurait pas tenu.

| Chargé seulement sur | Quoi | Tas |
|---|---|---:|
| Montagne | Gibbles | 209 Ko |
| Jungle Est | Mericarol | 155 Ko |
| Côte | Gi Gue, bois flotté | 108 + 12 Ko |

Chaque paire retient ce qu'elle a chargé : la libération reste juste si la carte change entre-temps.

Sons : ceux du Gi Gue remplissent la banque 3 (0x30076 à 0x3007F). Ceux du Mericarol vont dans la banque 4 (0x40017 à
0x40021), car `sdShotPlay` ignore les numéros au-delà de 0x7F.

## 4. Contrôles

- `tests/test_zone167.py` : menu du guide, entrée de menu, réglages rendus, ressources par carte sous qemu-sh4.
- Suite complète : 0 échec (302 tests, 16 sautés). `test_maps.py` : pas d'échec.
- Image 166 refaite avec les outils modifiés : piste 3 `9b2094ca…`, identique.

Flycast, écran virtuel, joueur déplacé par le pilote et ennemis achevés par lui :

| Contrôle | Résultat |
|---|---|
| quête et guide | la ligne s'affiche, les six parcours s'ouvrent |
| ennemis | tous ceux de la colonne « Atteignables », jusqu'au dernier événement |
| Mericarol | apparaît, attaque aux griffes, gaz de mort subite ; nom et attribut affichés |
| Gi Gue | vole, tire ; nom et attribut affichés |
| sorties | Jungle Est 2 et Côte 1 ramènent en ville ; les quatre autres non essayées |
| tas libre | Jungle Est **133 Ko**, Côte 354 Ko, Jungle Nord 512 Ko (301 avant), Montagne 572 640 octets (inchangé) |
| ville | 2,1 Mo libres avant et après chaque zone |
| Montagne 1 | 69 ennemis sur 69, Gibbles compris |

Le modèle de mémoire de l'outil (`docs/11`) annonce un manque de 255 Ko : il additionne tous les ennemis sur la même
carte. Il n'est plus valable ici, la mesure l'emporte.

## 5. Pas fait, pas vu

- Console, sons, vitesse d'affichage, combat normal de bout en bout, autres difficultés en jeu.
- Merikle et Mericus ; malédiction et bombe du Mericarol ; barrière et confusion du Gi Gue en jeu.
- Objets lâchés de substitution pour les deux ennemis (docs 277 et 278).
- Laissés de côté : téléporteur de boss (0x19, remplacé par une sortie), brouillard (0x18), icônes radar (0x27),
  capsule (0x229).
- Cinq objets de ces parcours n'ont pas de sol dans la carte GC : retirés.
