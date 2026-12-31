# 314 — Phase 194 : le Labo à l'étage 0 de l'épisode 2

_2026-12-21. Plan : [../18-choix-episode.md](../18-choix-episode.md) §4 étape 3. Étude des objets, PNJ et tests de zone 0 :
[314a-labo-etude.md](314a-labo-etude.md). Spec : `specs/194-labo/`._

## Résultat

En jeu libre de l'épisode 2, l'étage 0 est le Labo du GC : hors ligne d'abord, et en ligne depuis la phase 196. L'épisode 1 garde
Pioneer 2. Depuis la phase 490, les PNJ ont les dialogues du GC ([636-dialogues-labo.md](636-dialogues-labo.md)).
Vu dans Flycast (écran 93) : départ à l'entrée du Labo, téléporteur vers le bureau du Chef, téléporteur principal vers le
Temple, guichet de la guilde (liste des quêtes), retour après la mort, boutiques et PNJ à leur place.

## Choix

- Le Labo est la **variante 1 de la ville** (zone 0). Le code de la ville le traite donc en ville : boutiques, téléporteur
  principal, retour en ville, pas d'attaque, caméra de ville.
- Tables `map_variations_normal` (8C32FCB8) et `_ultimate` (8C32FEB8), entrée 0 : deux paires de cartes au lieu d'une
  (`ext194_city_pairs`, `ext194_city_pairs_ult` ; nombre 2). En Ultimate, la variante 1 est aussi le Labo.
- L'épisode 1 ne tire pas sa variante dans ces tables : `map_variations_randomize` (8C1A9FC0) lit
  `map_variation_ranges_15/16`. La ville y reste la variante 0.
- Étage 0 du jeu libre (`ext190_floors[0]`, copie faite par `tools/dc/zone194.py`) : `{ 1, 1, 1, 1 }`. `quest_floor_maps[0].area`
  reste 0 (changement de `ext/zone190/zone190.cpp` : `f->maps && i`).
- Carte `map_labo00_00` convertie au tampon d.rel de la ville (`area_direct_compile_buffer_sizes[0]` = 0x93000) : n.rel 636 320,
  d.rel 506 400, c.rel 146 624, PVM 938 112 octets. Lumières `map_labo00d.dat` (18 `TObjLight`), aussi sous le nom `ad`.

## Placements

Règles de l'étude (§2, §3), dans `tools/dc/zone194.py` :

- **Objets** : 24 gardés sur 52. Gardés : départs 0x00, comptoirs 0x40, Luker 0x41, téléporteurs 0x43, 0x44, 0x45.
  `TObjLaboMapWarp` 0x2BD devient 0x45 (même éditeur ; plaque 0 « GOVERNOR », le DC n'a pas « LABO »). Retirés : portes 0x56 et
  0x2BB, échanges 0x57, saison 0x51, ordinateurs 0x2B1, déclencheurs de script 0x2BA. Sans portes, les passages restent ouverts.
- **PNJ** : 19, retypés en PNJ du DC du même rôle (guilde et banque 0x1D, infirmière 0x1F, tekker 0x1C, armes 0x0C, armures 0x0B,
  outils 0x05, Chef 0x1B, adjointe 0x20…). `talk_mode` et étiquette à 0 : le script de zone chargé reste celui de la ville
  (remplacé à la phase 490 : script du Labo et étiquettes du GC). Les
  rôles des comptoirs viennent des objets 0x40, pas des PNJ.

## Code de la ville qui suppose sa géométrie

Six mots de réserve détournés vers `ext/zone194/zone194.cpp` :

| Mot | Valeur d'origine | Fonction | Au Labo |
|---|---|---|---|
| 8C0208B0 | 8C177DDC `quest_flag_get_for_difficulty` | `TObjPlayer_reset_spawn_position` (8C0206C4) : entretien du Principal, joueur en (0, 0, −2015) | le drapeau 11 vaut 1 : départ du Labo |
| 8C122E5C | 8C1C1328 `TObjCityAirCar_Ctrl_ctor` | `area_city_init` : voitures volantes | un `TObject` vide ; pose aussi les points de retour |
| 8C122E4C | 8C1AA55C `bgm_col_ctrl_create` | `area_city_init` : 12 zones de musique | créées de rayon nul (table rétablie après) |
| 8C0215A4 | 8C2F2FE4 (infirmerie de la ville) | retour après la mort, hors quête | 40 unités devant l'infirmière |
| 8C0B4E58 | 8C290AD8 `town_spawn_points` | `player_take_telepipe_spawn_point` | 20 unités devant les quatre Luker |
| 8C0B4E54 | 8C290B08 `town_spawn_angles` | idem | angles des Luker |

Hors du Labo, les mêmes fonctions rendent les valeurs d'origine (copiées à chaque entrée en ville).

**Octets pris dans l'extension** : 640 de code et de données, 96 de bss (736). **Mots modifiés** : les six ci-dessus, plus les
entrées 0 des deux tables de variantes (4 mots) et la ligne de l'étage 0 de `ext190_floors`.

## Contrôles de l'outil

- `zone152.CHANGED` : le contrôle qemu-sh4 des zones 0..0x11 admet le changement voulu de la zone 0
  (`map_variations_get_pairs(0)` → `ext194_city_pairs`).
- `zone190.check_free` : l'étage 0 commence par la ville du jeu, puis le Labo.

## Mesures (Flycast)

- Tas libre au Labo : 1 314 720 octets (un seul bloc).
- Retour après la mort : le jeu libre de l'épisode 2 tourne en mode quête (`quest_active`) ; le jeu soigne alors sans téléporter.
  Le joueur revient au point de quête (0, 0, 0), qui est un sol du Labo (couloir des boutiques). Le point de l'infirmière ne sert
  donc qu'hors quête.

## Pas encore vu dans Flycast

- Arrivée par télépipe devant les Luker : vue en phase 364 (doc 562).
- Banque, boutiques, tekker, infirmerie : même objet 0x40 que la guilde, qui marche ; non ouverts un par un.

## Reste à faire (autres phases)

Portes du Labo (famille de la phase 175), ordinateurs 0x2B1, vrais modèles des PNJ, script de zone du Labo (opcode GC 0x49 :
traducteur, doc 15), filtre VR / Centre de contrôle des téléporteurs principaux, musique `labo.adx`. Progression de l'épisode 2
(doc 18 §4 étape 2).
