# 511 — Butin de l'épisode 1 : trois rares et Photon Drop (phase 411)

_2026-12-23. Corrige les phases 206 ([324](324-objets-collection.md)) et 258 ([378](378-butin-ep1-gc.md)). Équilibrage `gc`, le défaut._

## 1. Trois rares vidés à tort

La phase 258 les croyait absents du Ver.2. Ils y sont, sous le même code, avec un autre nom :

| Code | GC | Ver.2 | Lâché par (épisode 1, GC) |
|---|---|---|---|
| 010232 | RICO'S EARRING | RICO'S EARRINGS | Dark Falz et Chaos Bringer, Ultimate |
| 030D04 | Bringer's Right Arm | C-bringer's Right Arm | Chaos Bringer, Ultimate |
| 030D05 | Delsaber's Left Arm | Delsabre's Left Arm | Delsaber, Hard, Very Hard et Ultimate |

- Ils rejoignent `LOOT_RENAMED` (`tools/dc/items176.py`), avec YASMINKOV 9000M. Plus aucune case de l'épisode 1 n'est vidée.
- Même liste, autre effet : ces trois objets prennent enfin la fiche du GC. RICO'S EARRINGS demande le niveau 132 de la fiche, au
  lieu de 160 ; les deux bras coûtent 80, au lieu de 30 000, comme Delsaber's Right Arm déjà. Leur nom reste celui du Ver.2.

## 2. Photon Drop

- La classe d'outil 0x1A devient Photon Drop au GC. La phase 206 ne le faisait que pour les tables de l'épisode 2.
- Depuis la phase 258, l'épisode 1 a aussi des tables du GC : on y trouvait Cell of MAG 502 à la place.
- Les tables du disque (ITEMPT, 40 entrées ; ITEMCT, 40 entrées) ont toutes un poids nul pour cette classe. `ext206_tool_class` la traduit
  donc toujours, sans regarder les tables chargées. En `ep`, rien ne change.
- Fréquence, parmi les outils tirés : 0,15 %, 0,2 %, 0,5 %, 0,8 % (Normal à Ultimate), comme en épisode 2.

## 3. Butin tiré par le serveur

- **Rares** : newserv lit l'ItemRT de l'image. Il suffit de réexporter les tables (`newserv_export.py`).
- **Photon Drop** : même défaut, **dans les deux épisodes**. newserv ne traduit la classe 0x1A que pour la V3.
  Correction : pour DC V2, l'id de 030E42 dans la table d'objets, s'il existe. Une table V2 d'origine n'a pas cet objet : rien ne change.
  Un piège : la classe était gardée sur un octet, trop peu pour l'id 0x2FF.
  Correctif sur la branche locale `phase411-photon-drop` (`../scratch/p411/newserv`), partie de `feature/dc-v25`. À fusionner.

## 4. Dark Falz

Sa case rare porte RICO'S EARRINGS, mais son taux de lâcher (ItemPT, type 47) est 0 dans les tables de la section Purplenum,
au GC comme sur le disque du Ver.2. Donnée d'origine, laissée telle quelle. Je n'ai pas cherché si le GC a un autre chemin pour lui.

## 5. Essais

| Où | Geste | Résultat |
|---|---|---|
| `tests/test_butin258.py`, `test_items176.py` | tables du disque et du GC, classe 0x1A sous qemu | bons |
| Flycast, `tests/jeu/butin411.py`, `../scratch/p372/image17`, Ultimate, Purplenum | vraies tables, vraies fonctions de tirage, chance forcée | les trois rares, puis Photon Drop |
| newserv d'avant, 400 000 caisses par épisode (Ultimate) | tirage par `ItemCreator` | 277 Cell of MAG 502, 0 Photon Drop dans chaque épisode |
| newserv corrigé, mêmes tirages | idem | 277 Photon Drop, 0 Cell of MAG 502 |
| newserv corrigé, 200 000 Delsaber, puis 200 000 Chaos Bringer | idem | 400 Delsabre's Left Arm, 577 C-bringer's Right Arm |

**Pas vérifié** : un vrai monstre qui lâche ces objets sans chance forcée, une partie en ligne, la console.
