# Phase 194 — Le Labo à l'étage 0 de l'épisode 2

_2026-12-21. Plan : docs/18-choix-episode.md §4 étape 3. Étude : docs/dc/314a-labo-etude.md._

## But

En jeu libre de l'épisode 2 (hors ligne), l'étage 0 est le Labo du GC (carte `map_labo00_00`) au lieu de Pioneer 2.
L'épisode 1 et le jeu en ligne ne changent pas.

## Choix

- Le Labo est la **variante 1 de la ville** (zone 0). Le code de la ville le traite donc en ville (boutiques, téléporteur,
  retour en ville, pas d'attaque).
- Tables `map_variations_normal` / `_ultimate`, entrée 0 : deux paires (ville, Labo). L'épisode 1 tire sa variante dans
  d'autres tables (8C1A9FC0) : il reste sur la variante 0.
- `ext190_floors[0]` = { 1, 1, 1, 1 } ; `quest_floor_maps[0].area` reste 0.
- Placements : 24 objets gardés sur 52 (0x2BD -> 0x45), 19 PNJ retypés en PNJ du DC, muets (étude §2, §3). Lumières
  `map_labo00d.dat` (aussi sous le nom `ad`).
- Correctifs de zone 0 au Labo : entretien du Principal sauté (8C0208B0), pas de voitures volantes (8C122E5C), retour après la
  mort devant l'infirmière (8C0215A4), arrivées de télépipe devant les Luker (8C0B4E54/58).

## Hors de cette phase

Portes du Labo, ordinateurs 0x2B1, vrais modèles des PNJ, script de zone du Labo (opcode 0x49 : traducteur, doc 15),
filtre VR / Centre de contrôle des téléporteurs, musique `labo.adx`.
