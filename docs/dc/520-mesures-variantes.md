# 520 — Mesures du TA avec les bons placements (phase 340)

Suite du doc 468 (vue raccourcie) et du défaut de méthode trouvé au doc 499. Outil : `tests/jeu/ta340.py`.

## 1. Le défaut

Forcer la variante d'une partie déjà ouverte change la **carte**, pas les **placements** : monstres et objets restent ceux de l'autre
variante. Les mesures du doc 468 pouvaient donc être trop basses. De plus, un étage a jusqu'à trois jeux de placements : un seul était mesuré.

L'outil relance la partie avec la carte et le jeu voulus, compare les entités chargées au fichier de l'image et refuse de mesurer s'ils
ne correspondent pas. Il balaie l'étage (grille, puis balayage fin autour des pires vues), quatre personnages, équipe la plus lourde.

## 2. Résultats

Pire vue, à quatre. Limite : 0,9 ; Jungle Est : 0,961.

| Étage:variante:jeu | Avant (vue) | Après (vue) | Tas |
|---|---|---|---|
| Fonds marins bas 11:21 | 0,937 (540) | **0,809** (480) | 207 Ko |
| Fonds marins bas 11:22 | 0,941 (540) | **0,815** (480) | 285 Ko |
| Vaisseau 3:13 | 0,950 (1400) | **0,798** (1200) | 512 Ko |
| Vaisseau 3:14 | 0,923 (1400) | **0,791** (1200) | 485 Ko |
| Vaisseau 4:15 | 0,872 (1400) | **0,851** (1300) | 521 Ko |
| Vaisseau 4:16 | 0,913 (1400) | **0,865** (1300) | 476 Ko |
| Jungle Nord 6:2:0, :1, :2 | 0,960, 0,938, 0,973 (590) | **0,833, 0,826, 0,876** (460) | 751 Ko |
| Jungle Est 7:4:0, :1, :2 | 1,007, 0,894, 0,953 (600) | **0,926, 0,837, 0,904** (520) | 311 Ko |
| Côte 9:5:0, :1, :2 | 0,873, 0,897, **1,004** (800) | **0,792, 0,780, 0,853** (650) | 592 Ko |
| Fonds marins hauts 10:19, 10:20 | 0,876, 0,869 (520) | inchangé | — |
| Montagne 8:0:0, 8:0:1, 8:1:0, 8:1:1 | 0,756, 0,736, 0,737, 0,815 | inchangé | — |
| Temple 1:9, 1:10, 2:11, 2:12 | 0,527, 0,510, 0,630, 0,628 | inchangé | — |
| CCA 5:3:0, :1, :2 | 0,600, 0,611, 0,587 | inchangé | 1111 Ko |

- Le tas est le plus petit des jeux mesurés.
- La Côte passait 1 avec son troisième jeu : c'est le cas le plus grave après la Jungle Est, et il n'était pas connu (0,78 au doc 468).
- Jungle Est, équipe mixte, à 520 : 0,924 et 0,874 (jeux 0 et 2).
- Étages inchangés : mesurés sur l'image de la phase 339 (CCA : sur une image de la 340). Leur réglage n'a pas bougé.

## 3. Ce qui change

| Carte | Distance de vue | Où |
|---|---|---|
| `map_jungle02` (Jungle Nord) | 590 → **460** | n.rel, brouillard |
| `map_jungle03` (Jungle Est) | 600 → **520** | n.rel, brouillard |
| `map_jungle05` (Côte) | 800 → **650** | n.rel, brouillard |
| `map_space01` | 1400 → **1200** | n.rel |
| `map_space02` | 1400 → **1300** | n.rel |
| `map_seabed02` | 540 → **480** | n.rel |

Réglages : `zone152.VIEW_MAX`, `cull.VIEW_LIMITS`, `ext354_far` et `ext354_keys` (`ext/zone354/coupe354.cpp`). Un test vérifie qu'ils
sont d'accord (`tests/test_budget354.py`).

Sur les trois cartes à brouillard, chaque densité reste à peu près à la même profondeur ; la fin se ferme plus vite, pour être pleine à la coupe.
Aucun mot du jeu modifié. Fin de l'extension : 8CFFA020 (8CFF9D00 sur l'image de la 339 ; la part de cette phase n'a pas été isolée).
Image comparée à celle de la 339 : 699 fichiers de données et de quêtes identiques ; seuls changent le programme, trois `ZONE*_CODE.BIN` de
même taille et les n.rel des cartes ci-dessus. Suite : 1251 tests, 0 échec, 17 sautés.

## 4. Aspect

Vaisseau et Fonds marins (sans brouillard) : photos alternées, ancienne et nouvelle distance, dans la même partie.

| Carte | Vues | Écart > 0,3 % |
|---|---|---|
| 11:21, 540 → 480 | 872 | 35 |
| 11:22, 540 → 480 | 848 | 32 |
| 3:13, 1400 → 1200 | 600 | 36 |
| 3:14, 1400 → 1200 | 608 | 19 |
| 4:15, 1400 → 1300 | 576 | 26 |
| 4:16, 1400 → 1300 | 640 | 26 |

Les 18 plus fortes paires de chaque planche ont été relues (une planche par carte en 11, une pour les deux cartes de l'étage 3, une pour
celles de l'étage 4) : personnages, monstres, effets, panoramas animés, caméra. **Aucun décor manquant vu.** Témoin : à 60 au lieu de 540, un
couloir disparaît et l'écart monte à 31 %.

Cartes à brouillard : photos des images avant et après, quatre endroits par carte, deux angles comparés. Jungle Nord (460) et Côte (650) :
pas de différence de décor vue. Jungle Est (520) : près du joueur, rien. Au large, les falaises de la cascade étaient déjà des
**silhouettes vert menthe** noyées de brouillard ; elles sont un peu plus unies.

## 5. Limites

- La même vue varie d'environ 0,04 d'un passage à l'autre, avec les monstres présents. La Jungle Nord (0,876) et la Jungle Est (0,926) ont
  une marge de cet ordre, pas plus. Le jeu 2 de la Jungle Est (0,904) compte dans l'exception de la carte.
- Les paires d'écart plus faible n'ont pas été relues.
- Pas refaits ici : cartes à une seule variante (boss, Tour, Côte de nuit) et cartes _02 des quêtes. Fait en phase 342 (doc 541).
- Mesures sur Flycast. Rien sur console.
