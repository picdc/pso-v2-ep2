# 499 — Fonds marins hauts, carte _02 : variante 28 (phase 339)

Demande : la quête 224 « The West Tower » (session Objets) se joue sur `map_seabed01_02`. Outil : `tools/dc/zone249.py`.

## 1. Ce qui est fait

| Élément | Valeur |
|---|---|
| Carte | `map_seabed01_02`, **variante 28** de la zone 0x12 ; textures communes `MAP_SEABED01.PVM` |
| Zone GC | 0x1C, variante 2 : `quest216.GC_AREAS[(0x1C, 2)]` = (0x12, 28) |
| Lumière | zone GC 0x1C, comme les variantes 19 et 20 |
| Règles des placements | celles de l'étage 10 (`zone249.rule_floor`) |
| Nom | « Seabed Upper » (`ext/zone175`) |
| Décors | `map_seabed01_02d.dat` : 119 gardés, 122 retirés (classes absentes, comme les deux autres cartes) |

La variante 28 reçoit tout ce qu'ont les variantes 19 et 20 : ressources (199), Dolmolm (230), Recon, Sinow Zoa et Deldepth (215),
terminal vert (335), portes et leurs textures du haut (336), facteur de piège 1,45 (352).

Le GC n'a pas de placements de jeu libre pour cette carte : elle ne sert qu'aux quêtes. Le téléporteur principal ne la propose pas.

## 2. Pour la quête 224

- Les 45 portes de l'étage 10 suivent la règle du doc 496 : les six 0x222 (fines) sont toutes à 40 du centre de leur salle.
- Sa clé 0xC0 et son téléporteur vers la Tour (étage 0x11) sont à autoriser par l'outil de la quête : les règles du jeu libre retirent
  l'une et refusent l'autre.
- Étages du GC 10 (cette carte) et 17 (la Tour).

## 3. Mesures

Image d'**essai**, hors dépôt : le jeu libre y reçoit les placements de q224 à l'étage 10 (120 objets, 55 ennemis), vagues déclenchées.
Quatre personnages (RAcast, HUmar, RAmar, FOnewm), 105 points, 8 directions.

| Mesure | Valeur | Limite |
|---|---|---|
| TA au pire | **0,704** en (−455, −32, 390) | 0,9 |
| Tas libre au plus bas | **492 Ko** | 150 Ko |
| Cadence relevée en fin de parcours | 21 et 31 images/s | — |

- Piège de mesure : le jeu choisit les placements au début de la partie, avec la variante tirée. Forcer ensuite la variante ne change que
  la carte. Une première mesure (0,676) portait donc sur les placements de la variante 19 ou 20 : écartée.
- Vus : Delbiter, Sinow Zoa, Sinow Zele, portes verrouillées et libres, minimap, eau, cascade, hublots, noms des téléporteurs.
- Relevés en mémoire : Dolmolm, Recobox et Recon.

Jungle Est, remesurée sur l'image de cette phase (téléporteurs de la 334 compris) : **0,970** au pire, en (714, 16, −513), avec RAmarl,
HUcaseal, FOmar et FOmarl ; 0,961 avec l'équipe ci-dessus. Tas 321 Ko. L'exception acceptée était de 0,961.

## 4. Place

- Extension fixe : `__ext_end` 8CFF9D00, soit 256 octets de plus. Aucun mot du jeu modifié.
- Disque : huit fichiers, 1,68 Mo en tout (`MAP_SEABED01_02` C, D, N, R, S, TAM et décors).
- Placements et quêtes : 698 fichiers identiques à ceux de la phase 338.
- Suite : 1233 tests, 0 échec, 17 sautés.

## 5. Pas vu

- La quête 224 elle-même : elle n'est pas traduite ici. Un combat complet, et la console.
