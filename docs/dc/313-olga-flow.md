# 313 — Olga Flow (phase 193)

_2026-12-21. Spec : `specs/193-olga-flow/`. Outil : `tools/dc/zone193.py`. Code : `ext/enemy193/` (contrôleur, tube, aides),
`ext/enemy193a/` (forme 1, doc 313a), `ext/enemy193b/` (forme 2, doc 313b), `ext/enemy193c/` (démos, doc 313c),
`ext/arena193/` (entrée et sortie de l'arène). Réécriture d'après le comportement lu dans PsoV3.dol ; aucun code GC recopié._

## 1. En jeu

Jeu libre de l'épisode 2 : l'étage **0xD** est l'arène d'Olga Flow, comme sur GC. Carte GC `map_boss06` (deux salles), variante
**18** de la zone 0x12. Placements du GC (`map_boss06o/e/evt`) ; les caisses (0x0092) sont retirées, leur modèle n'est pas chargé
dans la zone 0x12.

**Accès** : les fonds marins (0xA, 0xB) n'existent pas. Le téléporteur de fin de la Côte (étage 9, paramètre 6 à 0) mène à
l'arène ; sur GC, il ramenait au Centre de contrôle. L'autre téléporteur de la Côte (l'arrivée) mène toujours au Centre.
La sortie de l'arène (section 1 de la carte, donc dans la salle 2) mène en ville ; sur GC hors ligne, c'est le téléporteur
de fin d'épisode (0x02BC), remplacé par le téléporteur ordinaire. Le téléporteur principal ne liste pas Olga Flow.

## 2. Le combat

Le contrôleur (type 0xCA, `TBoss6PlotFalz` sur GC, 512 rangs d'ennemis réservés) est invisible. Il suit la table d'états du GC
(source de la table : 804DF490, remplie par 802B01D8) :

| État | Entrée | Pendant | Suite |
|---:|---|---|---|
| 0 | — | son à l'image 0x69 | 1 après 300 images |
| 1 | musique `proto1.adx`, ATH caché, drapeau de quête 0x56, démo 10 | mags | 2 après 500 |
| 2 | ATH rendu, tremblement, forme 1 | — | 3 quand la forme 1 a fini |
| 3 | forme 1 détruite, musique coupée, démo 11 | voile noir dès 0xF7 | 4 après 0x101 |
| 4 | joueurs posés en cercle (rayon 350) autour de la salle 2 (-10000, 10, 0), tube détruit, `HALL.adx`, démo 15, **modèle de la forme 2 chargé** | voile levé, ATH rendu à 0x2D | 5 quand un joueur approche |
| 5 | démo 20, `proto2.adx` | mags | 6 après 0x198 |
| 6 | ATH rendu, forme 2 | — | 7 quand la forme 2 a fini |
| 7 | récompenses, drapeau 0x57, démo 21 | mags | fin après 0x2CA |

Fin : expérience au joueur local, état de l'ennemi envoyé, salle marquée vidée, comme `TBoss4DarkFalz::award_defeat` du DC.

**Butin** (correction de la phase 194) : la fin appelle `enemy_award_exp_and_request_drop` (8C0129F4), donc aussi la demande 6x60
(`enemy_request_item_drop`, 8C1633A0). Celle-ci lit la position +0x3C et la salle +0x2C : on y met le joueur le temps de l'appel,
le butin tombe à ses pieds (comme le GC, 802AAC24). Indice de butin du contrôleur : **0x4F**. Dans l'ItemPTl du GC, 0x4E a un taux
de 0 (forme 1) et 0x4F un taux de 100, type 255 (boss). La forme 2 a le même indice. Vu dans Flycast : 672 Meseta aux pieds du joueur (fin forcée en état 7). Après un combat
complet, rien : le tirage hors ligne de `item_drop_generate_enemy_item` (8C219B04) choisit entre Meseta, outil et
`enemy_item_kind[0x4F]` ; ce dernier vaut 255 dans l'ItemPTl, qui ne donne rien. Hors rare, un boss ne lâche donc rien une fois sur
trois. C'est la règle du DC sur la table du GC (session Objets).

**Tube** (`TBoss6Tube`) : trois modèles répétés tous les 800 le long de y, bornes selon l'état et l'altitude de la forme 1. Modes :
attente (0x10D images), accélération (jusqu'à 0x3333, jeu de ±7,5 %), freinage puis arrêt.

## 3. Écarts voulus

- **État 8 omis** : sur GC, hors ligne, la fin de l'épisode suit (`TObjOnlineEnding`). Ici, le combat finit à l'état 7.
- **TBoss6Thanks omis** : un événement réservé (drapeaux 0x98/0x9A, objets précis).
- Objets au sol de la salle 1 : pas déplacés vers la salle 2.
- Caisses de l'arène retirées.
- Accès par la Côte, pas par les fonds marins.

## 4. Mémoire

Le modèle GC (`boss06_plotfalz_dat.bml`) fait 2,56 Mo une fois converti : trop pour le tas. Il est coupé en **deux fichiers**, un par
forme, aux 76 entrées du GC dans le même ordre ; celles de l'autre forme sont des doublures (le modèle du laser, sans textures,
et la motion la plus courte). Le mag et le laser sont dans les deux. Les démos 15 et 20 dessinent la forme 1 quand le second
fichier est chargé : ses modèles 3 et 6 et ses motions 31 et 33 y sont aussi. Le second fichier est chargé à l'entrée de
l'état 4, sous le voile noir, après la libération du premier. La mine (M2, N0) sert aux deux formes.

| Fichier | Octets | Tas | Textures |
|---|---:|---:|---:|
| `ZONE193_OLGA1.BML` | 946 368 | 1 349 352 | 279 968 |
| `ZONE193_OLGA2.BML` | 1 676 736 | 1 687 092 | 664 992 |
| `ZONE193_TUBE.BML` (tube et son GVM) | 149 504 | 67 764 | 129 568 |
| `ZONE193_ROCK.BML` (lot 193b) | 51 200 | 6 204 | 35 072 |
| `ZONE193_CODE.BIN` (module) | 128 704 | 128 704 | — |

Mesuré dans Flycast, Normal, joueur seul (tas `malloc9`, total libre et plus grand bloc) : arène et forme 1 **792 800** /
773 184 ; salle 2, forme 2 en combat **454 720** / 454 656.

Le code (contrôleur, formes, démos, données GC) est le module `ZONE193_CODE` (phase 192), chargé par `ext193_area_init`.

## 5. Sons

`SE_BOSS06.MLT` = `SE_BOSS01.MLT` du DC, plus, dans la banque 3, jeu GC 17 (zone 0x1F) :

| Ids DC | Qui |
|---|---|
| 0x30020..0x30022 | contrôleur (`@se193` de plot193.cpp) : tube qui démarre, tube qui tourne, état 0 |
| 0x30023..0x30034 | démos (lot 193c, 18 sons) |
| 0x30038..0x30055 | forme 1 (lot 193a, 30 sons ; 4 rendus muets, voir plus bas) |
| 0x30058..0x30070 | forme 2 (lot 193b, 25 sons gardés sur 40) |

La banque 3 de `SE_BOSS01.MLT` porte les sons du Dragon du DC (0x30000..0x3001F), jamais joués ici : tous pointent sur un
échantillon muet (402 Ko rendus). Même avec cela, les deux formes dépassaient : quatre sons de la forme 1 sont muets (charge,
boucle de bombardement, choc, mines lâchées). Fin AICA **0x1EAEC0**, limite 0x1EBEC0 (marge 4 Ko).

Musiques : `PROTO1.ADX`, `PROTO2.ADX`, `HALL.ADX`, copiées du GC.

## 6. Place dans l'extension

Résident : `ext/arena193` seulement (entrée et sortie de zone), **1 248 octets**. Le reste est dans le module. Extension, sur master
12d5719 : 287 712 octets chargés + bss 22 272 ; **il reste 213 280 octets** (214 528 avant Olga Flow). Mots du jeu modifiés : aucun de plus ;
`area_table` (init et libération de la zone 0x12) et la table des caméras de démo passent par `ext193_*`.
La table des étages de la phase 190 (`ext190_floors`) reçoit l'étage 0xD dans une copie faite par l'outil : les images des
phases 190 à 192 ne changent pas.

## 7. Essais

`tests/test_enemy193.py` : liaison du contrôleur avec les doublures, partage des entrées entre les formes, noms du tube, sons.
Lots : `test_enemy193a`, `test_enemy193b`, `test_enemy193c` (essais qemu, mutations, données du disque).

**Flycast** (écran virtuel, personnage de niveau 200, Normal) : arrivée à l'étage 0xD, démo 10, forme 1 qui attaque (PV mis
à 0 à la main), démo 11, voile noir, salle 2, démo 15 (âme touchée en posant le joueur dessus), démo 20, forme 2 qui attaque
avec ses mags (PV mis à 0), démo 21, fin du combat. Aucun plantage. Sortie dans la salle 2, confirmée par A : retour en
ville, tas rendu en entier (2 085 216 octets libres). La Côte mène au Centre (arrivée) et à l'arène (fin).

**Défaut vu** : un carré noir autour du joueur pendant la forme 2, sans doute une particule sans texture (le lot 193c signale
les genres 0x21F et 0x225, absents de `EFFECT_NT.PVM`). À reprendre.
