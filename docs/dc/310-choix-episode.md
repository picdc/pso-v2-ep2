# 310 — Choisir l'épisode hors ligne (phase 190)

_2026-12-20. Étape 1 du plan `docs/18-choix-episode.md`. Spec : `specs/190-episode/`. Outil : `tools/dc/zone190.py`,
code `ext/zone190/`. Base : `tools/dc/items176.py` (zones jusqu'à la Tour, plus les objets 176 à 185)._

## 1. En jeu

Hors ligne, un écran « Episode 1 / Episode 2 » vient après le choix du mode, avant la difficulté. En épisode 2, on part de Pioneer 2.
Le téléporteur principal liste neuf zones, toutes ouvertes. Les téléporteurs des cartes mènent de l'une à l'autre et aux boss.

| Étage | Zone | Variante (zone 0x12) | Jeux de placements | Mène à | Butin |
|---:|---|---|---:|---|---:|
| 0x1 | Temple Alpha | 9, 10 | 1 par carte | ville, 0x2 | 1 |
| 0x2 | Temple Beta | 11, 12 | 1 par carte | 0x1, 0xE | 2 |
| 0x3 | Spaceship Alpha | 13, 14 | 1 par carte | ville, 0x4 | 3 |
| 0x4 | Spaceship Beta | 15, 16 | 1 par carte | 0x3, 0x10 | 4 |
| 0x5 | Control Center | 3 | 3 | ville, 0xC | 8 |
| 0x6 | Jungle North | 2 | 3 | 0x5, 0x7 | 5 |
| 0x7 | Jungle East | 4 | 3 | 0x5, 0x6 | 6 |
| 0x8 | Mountain | 0, 1 | 2 par carte | 0x5 | 7 |
| 0x9 | Seaside | 5 | 3 | 0x5 | 8 |
| 0xC | Gal Gryphon | 6 | 1 | ville | 9 |
| 0xE | Barba Ray | 7 | 1 | ville | 3 |
| 0x10 | Gol Dragon | 8 | 1 | ville | 5 |

Les numéros d'étage sont ceux du GC (zone GC moins 0x12), sauf le Gol Dragon (0xF sur GC, voir §2). Absents, donc jamais proposés : 0xA et 0xB (fonds marins), 0xD (Olga Flow).
La Tour reste une quête : le disque GC n'a pas de placements pour elle.

## 2. Comment

- `quest_floor_maps_active` (8C527F44) prend une valeur de plus : **3**, jeu libre de l'épisode 2. La table des étages (8C4F2450) et le
  tirage (8C4F23C0) sont remplis au premier mot de la table d'initialisation hors ligne. En ligne et en défi : rien n'est écrit.
- `map_variations[étage]` = {variante de carte, jeu de placements}. Le premier garde nos numéros (0 à 16), que tout le code de la
  zone 0x12 lit déjà. La table des placements a donc des rangs vides.
- **Placements** : 81 fichiers dans `/PSO/SET/` et leur table `SETDATAE2.REL` (2,4 Ko). Elle remplace celle du jeu dans son tampon.
  L'étage 0 y est recopié de la table d'origine. L'Ultimate du GC nomme les mêmes fichiers : une seule table.
- **Téléporteurs** : le paramètre 4 du GC est déjà le bon étage. Celui des boss y vaut 0 : l'outil y écrit l'étage de l'arène.
  Au Centre de contrôle, le téléporteur du boss est celui des zones, car le modèle du DC n'est pas chargé dans la jungle : il n'est pas verrouillé.
- **Départs** : le GC en a déjà pour le retour dans cinq cartes ; ils sont gardés. Les autres zones reçoivent des copies.
- **Étage 0xF** : pour le jeu d'origine, c'est le salon. Attaques, techniques, mags et lignes du menu y sont coupés : une dizaine de tests
  `floor == 15` (`TObjPlayer`, `TTecLuker`, `TWindowMainMenu`, `TItem`…). Vu en jeu : le personnage ne frappe pas. Le Gol Dragon est donc à
  l'étage 0x10, un étage de combat ordinaire. La Côte de nuit, 0x10 sur GC, devra prendre un autre numéro.
- **Étages 16 et 17** : le jeu ne charge d'avance que les placements des étages 0 à 15 (8C186614, 8C1866A4, 8C1870A8). En jeu libre
  d'épisode 2, trois fonctions de l'extension font les 18. Sinon, celles du jeu. Au pire tirage : 1 758 objets sur 2 976, 582 ennemis sur 1 448.
- **Musique** : les quêtes la lançaient par leur script. En jeu libre, l'arrivée dans la zone le fait ; les arènes ont déjà la leur.
- **Quêtes** : au début, retour aux étages et aux placements de l'épisode 1 ; à la fin, l'épisode choisi est rétabli.
- **Retour au titre** : épisode 1. Rien n'est sauvegardé, le format ne change pas.

**Défaut corrigé** (plan, lot 5) : après une quête Ep2, le drapeau restait à 2, et les étages de la quête restaient en place en jeu libre.

## 3. Zone donnée au tirage du butin

`item_drop_resolve_area` reçoit la zone. En jeu libre d'épisode 2, elle est remplacée par la dernière colonne du tableau (1 à 10), d'après
l'étage. C'est le numéro du GC pour ses tables de l'épisode 2 (newserv, `get_by_drop_area_norm`, plus 1). Les **tables** restent pourtant celles de
l'épisode 1 du DC : le 8 tire aujourd'hui dans les Ruines 1. Dans les quêtes Ep2, c'est toujours 10, réglé par le script.

## 4. Mots du jeu modifiés

| Mot | Fonction d'origine | Rôle |
|---|---|---|
| 8C313BE8, 8C313C60 | 8C242D34, 8C09F2B8 | début de partie : étages, table de placements |
| 8C0E82BC, 8C0E846C | 8C1738E4, 8C1A9FC0 | début et fin de quête |
| 8C334BD4 | 8C03F490 | écran titre |
| 8C01E910, 8C18A2A0 | 8C0E7A38 | sens du passage |
| 8C18657C, 8C186580, 8C187090 | 8C186614, 8C1866A4, 8C1870A8 | placements et événements des étages 16 et 17 |
| 8C158CD4, 8C158D14, 8C158D5C | 8C1642C4 | zone de butin |
| 8C1BE364, 8C1BE6C8, 8C0E84A4 | 8C1BE398 | zones ouvertes |
| 8C280B34 | 8C1BE564 | liste du téléporteur principal |
| 8C1CC2E8 | 8C1CC4D4 | création des écrans du menu (écran 24) |
| 8C0EC228, 8C1CC148, 8C0ED544 | 8C1CCA78, 8C1CCA60 | entrée de l'écran, retour par B |

Plus l'init et la libération de la zone 0x12 (`area_table`), qui passent par `ext190_area_*`.

## 5. Place dans l'extension

442 368 octets chargés et 61 824 de bss, sur 523 264 : **il reste 19 072 octets**, objets 176 à 185 compris. Le talon pose 166 mots.

## 6. Essais dans Flycast

Écran virtuel, personnage de niveau 200, partie hors ligne par les vrais menus.

| Quoi | Résultat |
|---|---|
| Menu | Episode 1 / 2, curseur, textes ; B revient au mode ; B depuis la difficulté revient à l'épisode, choix gardé |
| Ville en épisode 2 | marchands, garde, téléporteur principal : neuf zones nommées ; 2,1 Mo libres, comme en épisode 1 |
| Cartes | les 12 cartes de zones et les 3 arènes, tous les jeux de placements (Jungle Est : jeux 1 et 2 vus) |
| Passages entre cartes | Temple, Vaisseau, Centre de contrôle, Jungles, Montagne, Côte, trois entrées de boss : bonne zone, bon départ |
| Boss | Gal Gryphon, Barba Ray, Gol Dragon : tués, téléporteur de sortie, ville ; mémoire rendue en entier (Barba Ray et Gol Dragon mesurés) |
| Quête Ep1 depuis l'épisode 2 | Magnitude of Metal : Forêt 1 d'origine ; annulée : l'épisode 2 revient, avec un nouveau tirage |
| Quête Ep2 depuis l'épisode 2 | ses propres étages ; annulée : l'épisode 2 revient |
| Butin | un objet ramassé dans l'arène du Gol Dragon |
| Retour au titre, puis Episode 1 | étages d'origine ; six zones Ep1 chargées en Ultimate |
| Ultimate en épisode 2 | Temple, Vaisseau, Centre de contrôle, Jungle Nord, Montagne, Côte : chargées |

Les PV des boss ont été baissés par l'outil ; les coups sont vrais, sauf pour Barba Ray. Les difficultés de l'écran ont été débloquées en
mémoire : avec un personnage qui n'a que Normal, l'écran se ferme tout seul, comme dans le jeu d'origine.
Mémoire libre la plus basse vue : 146 Ko, en Jungle Est.

## 7. Limites

- Non vérifié : console, sons et musique, multijoueur, partie sauvegardée puis relue sur le jeu d'origine, parcours à pied.
- Bandeau, sous-titre et textes du cadre : ceux du GC depuis la phase 466, en cinq langues (doc [610](610-ultimate-terminaux-ecran-episode.md)).
- Les tables de butin sont encore celles de l'épisode 1 (§3).
- Pas de progression : les neuf zones sont ouvertes dès le début, boss compris. Pas de Laboratoire.
- Démarrer une partie **directement** dans la Jungle Est, par l'outil d'essai, fige le jeu faute de mémoire. Aucun chemin du jeu ne le fait.
