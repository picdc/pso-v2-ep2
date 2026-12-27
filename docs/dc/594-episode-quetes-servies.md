# 594 — Épisode des quêtes servies et zones GC du serveur (phase 454)

_2026-12-27. Lot 4 du doc [590](590-quetes-gc-en-ligne-etude.md). Serveur : newserv local `phase454-episode` (d60ba7885). Outil :
`quest452.py`. Banc : `tests/jeu/menu454.py`. **Aucun changement du jeu.**_

## 1. Résultat

**Le menu suit l'épisode de la partie.** Partie épisode 2 : les 23 quêtes servies de l'épisode 2, aucune quête de l'épisode 1 dans les
catégories filtrées. Partie épisode 1 : q9124 seule des quêtes servies, aucune de l'épisode 2.

| Partie | Catégories envoyées | Quêtes servies vues | Hors épisode | Absentes |
|---|---|---|---:|---:|
| épisode 1 | Hero in Red, Retrieval, Extermination, Events, Shops, Virtual Reality | 9124 | 0 | 0 |
| épisode 2 | The Military's Hero, Events, Virtual Reality | 9201, 9216, 9239 ; 9222, 9494 ; 9421 à 9438 | 0 | 0 |

- Avant (doc 590 §4) : toute partie V2.5 est l'épisode 1 pour le serveur, et toute quête DC aussi. Les quêtes de l'épisode 2 venaient
  donc dans une partie épisode 1, et les quêtes DC de l'épisode 1 dans une partie épisode 2.
- Partie épisode 2 : les catégories sans quête de l'épisode 2 (Retrieval, Extermination, Shops, Hero in Red) ne sont plus envoyées. Comme au GC.
- Partie épisode 1 : q9124 demande l'événement 3 (AvailableIf du GC). Le banc prend un compte sans conditions de quête, comme le banc 453.
- Contrôle au banc 453, serveur neuf : q201, q437 et q124 réussies (menu, étages, mémoire, fin, récompense pour q201 et q437).
  Carte de quête construite sans erreur (« Constructed cacheable supermap for quest 9201 / 9437 »), 0 erreur au journal du serveur.

## 2. Serveur

Deux clés du JSON de la quête, lues seulement si `ClientCustomizationOnly` est vrai (donc jamais pour un disque d'origine) :

- `V25Episode` (1 ou 2) : épisode pour le filtre du menu (`QuestIndex::filter`). Une partie marquée `V25_EP2` filtre comme l'épisode 2
  (`Lobby::quest_menu_episode`), au menu des catégories et des quêtes. L'épisode de la partie pour le serveur ne change pas (épisode 1 :
  cartes, tables, tout le reste des phases 347 et 359).
- `V25FloorAreas` (18 zones GC, une par étage) : zones de la carte de la quête (`Quest::get_supermap`) et de `Lobby::area_for_floor`.
  Sans la clé : les zones du script, comme avant.

Le reste de la quête n'est pas touché : numéro, épisode d'en-tête, contrôles de `assert_valid`.

## 3. Outil

`quest452.py` écrit les deux clés dans le JSON servi, à partir du script DC servi (le .bind anglais) :

- Épisode 2 si un étage est désigné (map_designate_ex, F80D) en zone 0x12, sinon épisode 1 (q124).
- Zone GC d'un étage désigné : inverse de `quest216.GC_AREAS` (une variante DC de la zone 0x12 par carte GC, contrôlé par un test). Le
  Labo (zone 0, variante 1) est la zone 0x12. Étage non désigné : zone par défaut du jeu libre épisode 2 de la phase 359 (0xF = salon).
- Variante DC sans zone GC : refus, en clair.
- Exemples : q201, étage 0x10 → 0x22 (Côte de nuit) ; q222, étage 0xE → 0x21 (Gol Dragon, étage renuméroté de la phase 323) ;
  q436, étage 0xB → 0x1C ; q239, étages 5 à 8 → 0x1A (Montagne).

**Numéro 459** (q204, q210, q219) : newserv range les quêtes par numéro de fichier (q9000 + n), pas par celui de l'en-tête. Trois quêtes
au même numéro d'en-tête restent donc trois quêtes, chacune avec sa carte. Aucune des trois n'est encore servie (lot 5).

## 4. Essais

- `tests/test_quest452.py` : 5 tests de plus (inverse de GC_AREAS, épisode 2, épisode 1, variante inconnue, JSON servi).
- `menu454.py` : deux parties, chaque catégorie ouverte, listes lues dans le journal du serveur. Réussi aux deux épisodes.
- Suite complète (`tests/run.py --slow -j 4`) : 1378 tests, 0 échec.

## 5. Fusions des phases 445 et 462 (newserv)

- `phase451-reunion` reçoit `phase445-ep2-seabed-drops` (5f9fddf0b, 2c25186ac) et `phase462-multi-rares` (183e3164e, 765fcfc7d), sans
  conflit ; `phase454-episode` les reprend (819e295c1).
- La fonction de la phase 445 (`v25_ep2_area_for_floor`, butin du jeu libre) reste : `V25FloorAreas` ne sert qu'aux quêtes. Les zones par
  défaut de quest452 (étages non désignés) donnent les mêmes 0x1C, 0x1D, 0x1F aux étages 0A, 0B, 0D ; test `Zones445` (2 tests).
- Image la plus récente (phase 377) : `newserv_export.py --verifier` « les cartes du serveur sont celles de l'image ». `--verifier-tables` :
  ItemRT différente de celle du serveur d'essai (exportée de l'image 372) ; tables réexportées de l'image 377, puis « les tables du serveur
  sont celles de l'image ».
- Butin tiré par le serveur à deux, étage 10, mode partagé (`serveur445.py` de master, sur l'image 377) : réussi. 13 morts et 1 caisse,
  8 objets au sol, mêmes listes chez A, chez B et au serveur, 35 envois identiques ; tirages « enemy 1C » 13, « box 1C » 48, aucun sans zone.
  Le serveur d'essai a maintenant l'API HTTP (port 5099), que ce banc lit.
