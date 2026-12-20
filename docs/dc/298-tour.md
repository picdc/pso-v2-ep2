# 298 — La Tour (phase 184)

_2026-12-20. Suite de `296-vaisseau.md`. Spec : `specs/184-tour/`. Outil : `tools/dc/zone184.py`, code `ext/zone184/` et
`ext/enemy184a` à `d`._

## 1. En jeu

Guilde, cinquième quête « Ep.II Control Tower », garde en ville. Deux choix :

| Parcours | Étage | Ennemis | Objets | Événements |
|---|---|---:|---:|---:|
| East Tower | 0x11 | 52 | 237 | 22 |
| West Tower | 0x10 | 66 | 294 | 43 |

Carte GC `map_jungle07_00`, variante 17 de la zone 0x12. Ses cinq variantes GC sont identiques à l'octet. Dix niveaux, à 10 000 unités
l'un de l'autre : 1, 2, 20, 10, 3, 4, 21, 5, 22, 30. On passe de l'un à l'autre par des téléporteurs (0x2B9). Les portes s'ouvrent quand
les vagues sont finies. Au sommet, l'Epsilon. Sa mort fait apparaître le téléporteur de sortie : retour en ville, quête réussie.

## 2. D'où viennent les placements

Le disque GC n'en a **aucun** pour cette carte. Ils viennent des quêtes officielles 223 « The East Tower » et 224 « The West Tower »,
lues dans la copie locale de newserv (`decomp/tools/external/pso-solo-enhancement/newserv/system/quests/tower/`). Rien n'est commité :
sans cette copie, `zone184.py` ne peut pas construire la Tour. Scénario et dialogues ne sont pas repris.

Un événement est modifié (`with_exit`) : à la fin du dernier niveau, il fait apparaître la sortie, puis ferme l'interrupteur 10.

## 3. Monstres

| Type | Monstre | Origine | Détails |
|---|---|---|---|
| 0xDC | Delbiter | porté | [298-tour-delbiter](298-tour-delbiter.md) |
| 0xDF | Recobox et Recons | porté | [298-tour-recobox](298-tour-recobox.md) |
| 0xE0 | Epsilon et quatre gardes | porté | [298-tour-epsilon](298-tour-epsilon.md) |
| 0xE1 | Ill Gill | porté | [298-tour-illgill-dellily](298-tour-illgill-dellily.md) |
| 0x61 | Del Lily | variante de la fleur du DC | même page |
| 0xD6, 0xD8, 0xDA | Mericarol, Gibbles, Gi Gue | phases 154 et 167 | — |

Le type 0x61 est la Poison Lily partout ailleurs. `ext184_flower_create` choisit d'après la variante de la carte.

## 4. Objets

- Portés : téléporteur forcé 0x2B9, scie 0x20F, aquarium 0x223. Le modèle de la scie vient de la jungle (`ext163_saw_model`).
- Ajoutés à la table de création : 0x103 et 0x105, qui existent sur le DC.
- Brouillard GC 0x51 (nuit des niveaux 3 et 5 de la West Tower) : absent du DC. Remplacé par l'entrée 42, le noir le plus proche.

## 5. Sons et musique

Musique de la jungle. `SE_TOWER.MLT` part de la banque de la jungle.

| Monstre | Numéros (banque 3) |
|---|---|
| Ill Gill | 0x01 à 0x0C |
| Del Lily | 0x0D à 0x15 |
| Delbiter | 0x16 à 0x1E |
| Epsilon | 0x1F à 0x28 |
| Recobox | 0x29 à 0x32 |

Fin en mémoire son : 0x1C6FA0, sous la limite 0x1EBEC0.

## 6. Écarts avec le GC

- Butin rare des quatre monstres et du Del Lily : celui d'un monstre voisin. La table du DC s'arrête avant leurs lignes.
- Brouillard approché (§4).
- Autres écarts : pages des monstres.

## 7. Essais dans Flycast

Écran virtuel, image construite par `zone184.py`, « contrôle : OK ». L'outil déplaçait le joueur et mettait souvent les PV à 1.

- **East, Normal** : arrivée, huit déclencheurs, vagues, portes, dix niveaux. Epsilon tué, sortie, retour en ville, registre de
  réussite (255) à 1. Fiches de combat d'origine rendues, tas identique.
- **West, Normal** : arrivée, six déclencheurs, obscurité du niveau 3. La scie tourne et blesse (80 PV), avec un répit.
  Les 17 téléporteurs mènent au bon endroit (celui du niveau 3 vers 4 vu dans l'East, mêmes coordonnées).
- **East, Ultimate** : monstres et PV Ultimate, huit déclencheurs, Epsilon tué.
- Liste des entités triée, aucune panne. Tas libre : 1,07 Mo.
- Temple : sa Poison Lily est toujours celle du DC (54 PV).

**Défaut corrigé** : le Delbiter s'affichait « Chaos Bringer ». Il héritait du nom de sa classe parente. Cas ajouté à son essai.

**Non vus** : la console ; les sons et la musique ; la fin de la West Tower et son Epsilon ; Hard et Very Hard ; une partie à
plusieurs ; un parcours entier à pied ; les quêtes 1, 2 et 4 avec cette image.

## 8. Place restante

L'extension occupe 493 Ko sur 523 : il reste environ 30 Ko. La prochaine zone avec des monstres portés devra en libérer.
