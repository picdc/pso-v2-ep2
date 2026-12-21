# 315 — Phase 195 : progression de l'épisode 2 hors ligne

_2026-12-21. Plan : [../18-choix-episode.md](../18-choix-episode.md) §4 étape 2. Étude des conditions du GC et des drapeaux libres :
[315a-progression-etude.md](315a-progression-etude.md). Spec : `specs/195-progression/`._

## Résultat

En jeu libre de l'épisode 2, le téléporteur principal du Labo ne liste plus toutes les zones. Il suit les boss vaincus, comme le GC.
L'arène d'Olga Flow ne s'ouvre qu'après Gal Gryphon. Vu dans Flycast.

## Drapeaux

Les numéros du GC, lus et posés pour la **difficulté courante** (`quest_flags` 8C4EC1E0, sauvés dans la fiche du personnage).
La Ver.2 n'emploie aucun drapeau de 0x42 à 0x63 (code, quêtes du disque, scripts de zone, quêtes DC de newserv : étude §4.1).

| Drapeau | Sens | Posé par |
|---|---|---|
| 0x4B | Temple Beta atteint | `ext190_area_init`, étage 2 (nouveau) |
| 0x4C | Barba Ray vaincu | phase 173 (`barba.cpp`) |
| 0x4D | compte rendu de Barba Ray | script du Labo (pas encore porté) |
| 0x4E | Vaisseau Beta atteint | `ext190_area_init`, étage 4 (nouveau) |
| 0x4F | Gol Dragon vaincu | phase 174 (`goldragon.cpp`) |
| 0x50 | compte rendu de Gol Dragon | script du Labo (pas encore porté) |
| 0x51 | Centre de contrôle atteint | `ext190_area_init`, étage 5 (nouveau ; lu par personne pour l'instant) |
| 0x52 | Gal Gryphon vaincu | phase 168 (`gryphon.cpp`) |
| 0x56, 0x57 | Olga Flow : combat commencé, vaincue | phase 193 (`plot193.cpp`) |

Sur GC, « Temple Beta » et « Vaisseau Beta » viennent de bits « visité » non sauvés. Ici, 0x4B et 0x4E sont sauvés : une fois
atteinte, la zone reste dans la liste. Petite différence voulue.

## Téléporteur principal

`ext190_ep2_mask` (ext/zone190), bit = étage − 1 :

| Étage | Zone | Ouvert si |
|---|---|---|
| 1 | Temple Alpha | toujours |
| 2 | Temple Beta | 0x4B |
| 3 | Vaisseau Alpha | 0x4C ou 0x4D |
| 4 | Vaisseau Beta | 0x4E |
| 5 à 9 | Centre de contrôle, Jungles, Montagne, Côte | 0x4F ou 0x50 |

On lit « boss **ou** compte rendu » : les PNJ du Labo n'ont pas encore de script. Les étages 6 à 9 s'ouvrent avec le Centre : sur GC,
on y va à pied depuis le Centre ; nos cartes du Centre n'y mènent pas.

Le masque est calculé à l'arrivée (`ext190_warps_unlock`, phase 190) **et** à chaque ouverture du téléporteur
(`ext190_open_prompt`) : en jeu libre de l'Ep2 (mode quête), le jeu ne rappelle pas 8C1BE398 au retour en ville.
Avec une seule zone ouverte, le jeu part sans menu (comportement d'origine du DC).

## Garde de l'arène d'Olga

La fin de la Côte (étage 9) mène à l'étage 0xD (phase 193). Sans 0x52, `ext195_do_warp*` remplace la destination par le Centre de
contrôle (étage 5), comme le GC. Deux mots détournés : le slot `do_warp` (+0x54) des vtables de `TObjAreaWarp`
(8C270634 → 8C0895A4) et de `TObjAreaWarpForest` (8C2705DC → 8C089904 ; c'est la classe des zones de la jungle). Étage visé :
champ +0xF0 de l'objet.

## Place

`ext/zone195` : 224 octets de code, 0 de bss ; deux mots. `ext/zone190` : le masque et les drapeaux « atteint » (quelques dizaines
d'octets de plus), aucun mot nouveau.

## Essais Flycast (écran 93)

- Aucun drapeau : une seule zone, Temple Alpha (le téléporteur part sans menu).
- 0x4C + 0x4F : sept lignes (Temple Alpha, Vaisseau Alpha, Centre, Jungle Nord, Jungle Est, Montagne, Côte) ; masque 0x1F5.
- Arrivée à l'étage 2 : 0x4B posé.
- Côte, téléporteur de fin : sans 0x52, arrivée à l'étage 5 ; avec 0x52, arrivée à l'étage 0xD (arène d'Olga).

## Pas encore vu

- Conservation des drapeaux après sauvegarde et nouvelle partie (posés par les mêmes fonctions que les quêtes de l'Ep1).
- Combat réel d'un boss Ep2 qui ouvre la zone suivante (les boss posent leur drapeau depuis leur phase ; non revu ici).

## Reste à faire

Script du Labo (comptes rendus 0x4D, 0x50, 0x53 ; doc 15). Filtre VR / Centre des deux téléporteurs du Labo (param5 +0x8C).
Fonds marins (0x52 ou 0x53, 0x54, 0x55) quand la zone existera. Difficulté suivante ouverte aussi par 0x57, comme le GC (8C0EC750).
