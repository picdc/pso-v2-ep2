# 435 — Classes Ep1 selon les placements, aussi en quête ; q494 dans l'image (phase 315)

_2026-12-22. Suite de la phase 314 (doc 434 §5, proposition 1). Code : `ext/zone197/zone197.cpp` (phase 197, session Lieux),
`tools/dc/quest320.py`. Tests : `tests/test_zone197.py`, `tests/test_quest314.py`, `tests/test_npc313.py`. Scripts d'étude et
d'essai hors dépôt : `../scratch/p315/` (`scan.py`, `evtpos.py`, `salles2.py`, `fly/quete.py`, `cmp.py`)._

> Depuis la phase 343 (doc 542), Sinow Berill ne garde plus Sinow Beat : le gain vaut pour tous les étages de la jungle.

## 1. En bref

- `ext197_load` vaut maintenant aussi en quête de l'épisode 2 (`quest_floor_maps_active` 2), avec les mêmes règles qu'en jeu
  libre : une classe de l'épisode 1 reste si un placement de l'étage l'emploie.
- Gain en quête, par étage de la zone 0x12 : **282 304 octets** sans classe Ep1 gardée, **158 144** avec Sinow Beat gardé
  (Sinow Berill présent). Temple, Vaisseau, Fonds marins, Tour : inchangés.
- q494, Jungle Est (étage 7) : **15 040 → 297 344** octets libres au chargement (seuil 150 Ko). q494 entre dans l'image
  (`quest320.ORDER`).
- Labo (18 quêtes), q201, q216, q239 : identiques à l'octet près (135 fichiers).

## 2. Vérifications

### a. Les placements de la quête sont là quand `ext197_load` tourne

Code (décompilation) :
- `game_mode_offline_start_quest` et `game_mode_online_start_quest` appellent `quest_dat_load` (8C1500E8) au départ de la
  quête, avant tout chargement d'étage (doc 36 §2 de la décompilation).
- `quest_dat_load_floor_sets` (8C1501D4) recopie, pour les étages 0 à 17, le bloc 2 du `.dat` dans `map_enemy_sets`, à la
  suite, et pose `map_enemy_set_counts[étage]`. Étage désigné en mode 1 ou 2 : les fichiers du jeu libre, au même endroit.
- `ext197_keep` lit la même table, au même décalage (somme des comptes des étages précédents) que le jeu quand il crée les
  ennemis (`floor_create_enemy_sets`, `floor_enemy_sets_unhide`).

Flycast (Labo 434, « 7-4:Central Control », étage 5, CCA, image de la phase) :
- Au Labo, après l'offre : comptes `[19, 0, 0, 0, 0, 125, 0, …]`, ceux du `.dat`.
- Au chargement de l'étage 5 : 125 placements, dont **17 × 0xD4** (Sinow Berill). Liste réduite : 13 paires, avec
  `TObjEneMe3Shinowa` (8C0D46F4), sans les six autres classes Ep1.
- Joueur posé sur les 10 `TObjEvtCollision` de l'étage : 30 ennemis créés, dont **7 Sinow Berill**
  (`TObjEneMe3StelthReal`), avec Gibbon, Gee, Merillia. Tous encore là 900 images plus tard, joueur vivant, pas de plantage.
- Pas vu : les 10 autres Sinow Berill. Ils viennent aux vagues 2 et 3 de leurs salles, après la mort de la vague précédente.
  Mettre leurs PV (+0x330) à 0 par la mémoire ne les tue pas. À voir en jouant (TODO-essais).

Piège du banc : une ligne du menu du Labo déjà faite est grise et ne se prend pas. Poser les drapeaux de fin jusqu'à la quête
précédente seulement (`LABO_FAIT=433` pour la 434). Sinon, le banc reste en jeu libre et les placements sont ceux du jeu libre.

### b. Aucun ennemi créé hors placement

Code : au DC, toute création d'ennemi passe par `enemy_create_table_find` (8C09E350). Ses quatre appelants lisent une entrée
de `map_enemy_sets` de l'étage courant :

| Appelant | Origine |
|---|---|
| 8C09E324 `enemy_set_entry_find_and_create` (par `floor_create_enemy_sets`) | entrée dans une salle |
| 8C09E638 `map_enemy_sets_spawn_wave` | événements `.evt`, op 9 |
| 8C09E8B4 `map_enemy_sets_spawn_wave_into_list` | `TSetEvtDestroy` (vagues qui s'enchaînent) |
| 8C09E76C `floor_enemy_sets_unhide` | opcode 8B (`unhide_ene`, « construct_delayed_enemy ») : étage, salle, vague ; rien si l'étage n'est pas l'étage courant |

Les enfants (Sinow : 4) sont créés par la fabrique de leur parent. Aucun opcode du DC, ni F8C5..F8D6 (`ext/quest320`), ne crée
d'ennemi. Les PNJ (`npc_crt` et suivants) sont des `TNpcPlayer`. Aucun code de l'extension n'appelle une fabrique d'ennemi Ep1
en dehors des tables de création. `ext197_keep` compte tous les placements de l'étage, vagues et cachés compris.

Relevé des scripts de l'image (`scan.py`, désassemblage depuis les étiquettes) :

| Quêtes | 8B | Étages avec une classe Ep1 placée |
|---|---:|---|
| Labo 421 à 425 (Temple) | 0 | Hildebear, Grass Assassin (liste du Temple, hors ext197) |
| Labo 426 à 430 (Vaisseau) | 0 | Delsaber (liste du Vaisseau) |
| Labo 431 à 435 | 0 | Sinow Berill (434 : 17 à l'étage 5) |
| Labo 436 à 438, q201, q216, q239 | 0 | aucune |
| q494 | 0 | 2 : Hildebear 18, Grass 6 ; 3 : Delsaber 36 ; 5 : Sinow Berill 20 ; 9 : Sinow Berill 1 |
| quêtes d'essai zone154, 167, 175, 182, 184 | 0 | Sinow Berill, Hildebear, Grass, Delsaber selon l'étage |

q222 (Objets, phase 323, hors image) : deux 8B (relevé d'Objets). L'étiquette 1638 vise l'étage 23, qui n'existe pas, et rien
ne l'appelle ; l'étiquette 601 prend ses registres à l'exécution. Au DC, les deux ne révèlent que des placements. Rien à garder
par quête : ext197 n'a pas de liste d'exceptions.

## 3. Le changement (`ext/zone197/zone197.cpp`)

```
-    if (area != ZONE_EP2 || quest_floor_maps_active != FREE_EP2 || current_floor >= 18) {
+    if (area != ZONE_EP2 || (quest_floor_maps_active != FREE_EP2 && quest_floor_maps_active != QUEST_EP2)
+        || current_floor >= 18) {
```

Plus `#define QUEST_EP2 2` et trois lignes de commentaire. La libération, la liste des types et le levier D ne changent pas.
Épisode 1, défi (1), autres zones : la fonction du jeu. Taille de l'extension : identique avant et après (403 008 octets).

## 4. Mesures (Flycast, tas libre syMalloc au chargement de l'étage, octets)

Même construction (master e197ed2, q494 dans `ORDER`), avec l'ancien `ext197` (« avant ») puis le nouveau (« après »).
Seuls `DP_ADDRESS.JPN` et `ZONE168_CODE.BIN` diffèrent entre les deux images.

| Quête, étage | Carte (variante) | Avant | Après | Gain | Plus bas vu après | Ennemis vus |
|---|---|---:|---:|---:|---:|---:|
| q494, 2 | Temple β (11) | 694 208 ¹ | 694 208 | 0 | 690 496 | 12 |
| q494, 3 | Vaisseau α (14) | 448 640 ¹ | 448 480 | −160 | 444 768 | 25 |
| q494, 5 | CCA (3) | 781 056 | 939 200 | +158 144 | 936 960 | 9 |
| q494, 6 | Jungle Nord (2) | 394 208 | 676 352 | +282 144 | 676 352 | 0 |
| **q494, 7** | **Jungle Est (4)** | **15 040** | **297 344** | **+282 304** | **293 696** | **15 (vague)** |
| q494, 8 | Montagne (0) | 454 720 | 736 864 | +282 144 | 735 232 | 8 |
| q494, 9 | Côte (5) | 236 832 | 394 976 | +158 144 | 394 976 | 0 |
| q494, 10 | Fonds marins haut (19) | 329 920 ¹ | 329 760 | −160 | 329 760 | 0 |
| q494, 17 | Tour (17) | 1 103 616 ¹ | 1 103 456 | −160 | 1 103 456 | 0 |
| Labo 434, 5 | CCA (3) | 824 928 | 983 232 | +158 304 | 976 704 | 30 |
| q216, 9 | Côte (5) | 228 576 | 510 880 | +282 304 | — | 18 PNJ Rappy |
| q216, 16 | Côte de nuit (27) | 227 904 | 510 208 | +282 304 | — | 15 PNJ Rappy |

¹ Doc 434 (image de la phase 314) ; les étages hors de la liste de la zone 0x12 n'ont pas été remesurés « avant ».
−160 : écart avec l'image de la 314 (avant les fusions 294 à 304), pas ext197 : l'extension a la même taille avant et après.

- q494 : neuf étages chargés, joueur vivant, pas de plantage. `obj_heap` libre : 227 Ko au plus bas (Tour), comme la 314.
- Étage 7, vague : joueur posé sur les `TObjEvtCollision` de l'étage (ids 71, 31, 51, 81) ; 15 ennemis créés par les
  événements (2 Gibbon, 13 Merillia), tas libre 293 696 au plus bas, 1 800 images sans plantage.
- Côte de nuit (étage 0x10, q216) : 510 Ko libres, ce qui répond aussi à q222 (146 304 libres là, relevé d'Objets avant ce
  changement) : à remesurer avec q222 quand elle sera construite.

## 5. Image

- Contrôle : OK. Extension : 403 008 sur 523 264 (marge 120 256 ; la 314 donnait 384 320 avant les fusions des phases 294, 297,
  298, 303 et 304). Disque : `VR494_J.DAT` 167 932 octets, `VR494_*.BIN` × 5 ; menu : 51 entrées, q494 au rang 40.
- Comparaison fichier par fichier (`cmp.py`) avec l'image de la 314 : en plus, les six fichiers de q494 ; différents :
  `DP_ADDRESS.JPN`, `ZONE168_CODE.BIN`, `QTOFFTITLELIST_*.REL` (menu). Labo, q201, q216, q239 : 135 fichiers, aucun différent.

- Après rebase sur master b937796 (phase 305, correctif de q431), image reconstruite : contrôle OK, extension 403 744 octets
  (marge 119 520). Face à l'image d'avant le rebase, ne changent que `LABO431_J.DAT` (32 812 octets, correctif) et
  `EVENT201_*.BIN` (caméras, 305), plus l'extension. Les fichiers de q494 sont identiques. Piste 3 : sha1
  `f6d45fedc417ed4337e89c98298ce25beb2fe2b0`.

## 6. Pas vu

- q494 jouée : minuterie, toutes les vagues, points, récompense, fin ; Mericarol, Gibbles et Gi Gue de l'étage 6.
- Les 17 Sinow Berill de Labo 434 en même temps (vagues 2 et 3 après combat) ; combat contre eux.
- Console.
