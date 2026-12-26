# 572 — Objets au sol et mag en épisode 2 : l'étage, pas la zone (phase 440)

2026-12-26. Code : `ext/items176/core.json`, `ext/regles291/`. Tests : `tests/test_etage440.py`, `tests/jeu/etage440.py`.

## 1. Résultat

- **Les objets au sol restent en place en épisode 2.** Avant, ils disparaissaient dès qu'on quittait l'étage, et un joueur qui arrivait n'en
  voyait aucun. Le jeu et le serveur les gardaient dans leurs listes, mais personne ne pouvait les ramasser.
- **Le mag reconnaît les étages et les boss de l'épisode 2.** Son effet « salle de boss » ne partait jamais.
- Extension : 32 octets, reste 25 440. Serveur et cartes inchangés.

## 2. Cause

Le jeu a deux numéros : l'**étage** (0 à 17) et la **zone** (la carte jouée). Ils sont égaux en épisode 1 en jeu libre.
En épisode 2, tous les étages hors ville sont en zone 18.

| Fonction | Avant | Maintenant |
|---|---|---|
| 8C163B1C `area_create_item_objects` | passe la zone à 8C192BD8, qui attend un étage et ne fait rien à partir de 18 | passe `current_floor` |
| 8C07D5A4 `TItemMag_on_equip` et 8C07E398 `mag_check_activation_triggers` | le mag retient la zone ; un boss est une zone 11 à 14 | étage si la zone dépasse 17 ; un boss est ce que dit `is_boss_area`, comme au GC (80112904) |

Le défaut des objets vient du jeu libre en épisode 2 (phase 310). Une quête d'épisode 1 qui place une zone à un autre étage l'avait aussi
(lu dans le code et vérifié sous qemu, pas joué).

## 3. Essais dans le jeu

`etage440.py` : A pose des objets à plusieurs étages, passe par la ville et revient par un vrai Telepipe ; B rejoint après la première pose et
vient par le même Telepipe ; chacun refait le tour des étages ; B ramasse, A revient.

| Cas | Avant | Maintenant |
|---|---|---|
| Épisode 2 hors ligne, étages 1 et 7 | 2 pas justes sur 9 | 9 sur 9 |
| Épisode 1 hors ligne, étages 1 et 7 | — | 9 sur 9 |
| Épisode 2 à deux, étages 1 et 7 | objets perdus pour A et B (essai court de la phase 438) | 13 sur 13 |
| Épisode 2 à deux, étages 1, 5 et 11 | — | objets revus partout |
| Épisode 1 à deux, étages 1 et 7 | objets revus | objets revus partout |
| Mag, étages 1, 2 et 12 (Gal Gryphon) | étage retenu 18 partout, aucun effet | 1, 2, 12 ; effet chez le Gal Gryphon seulement |

- Dans les deux lignes « objets revus partout », un seul pas a échoué : B, qui avait déjà 10 Monomates, ne pouvait pas en prendre d'autres.
  Le banc lui donne depuis un sac sans Monomates.
- Pour le mag, la chance de l'effet est forcée à 100. Seule l'arène du Gal Gryphon a été essayée.
- Banc de charge 343 (`vr494`, étage 7) : 0 refus, creux du tas 106 464 octets, plus grand bloc 104 512, TA 0,747.

## 4. Inventaire : qui lit la zone ?

204 fonctions du jeu appellent `get_current_map_area` (8C032B10). Le relevé est fait dans le code ; seuls les cas ci-dessous rangent la zone
comme un étage, la comparent à un étage ou s'en servent d'indice dans une table d'étages. Les autres comparent à une zone nommée (ville, salon,
Cavernes…) ou indexent une table de zones : c'est bien la zone qu'il leur faut.

| Fonctions | Rôle | État |
|---|---|---|
| 8C163B1C | repose les objets au sol | **corrigé**, phase 440 |
| 8C07D5A4, 8C07E398 | étage retenu par le mag, salle de boss | **corrigé**, phase 440 |
| 8C0B415C, 8C0B4758, 8C0B4D24 | Telepipe | corrigé, phase 364 |
| 8C02C0C4, 8C02C100, 8C02C148, 8C1696A4 | étage du joueur, même étage ?, chaîne photonique | corrigé, phase 161 |
| 8C129D20 | fumée du nid, compare l'étage du joueur | corrigé pour le nid de l'épisode 2, phase 163 ; l'objet d'origine n'y sert pas |
| 8C0E7FE4, 8C115660, 8C11585C | `mainwarp_unlock` reçoit la zone | sans effet : le masque de l'épisode 2 est réécrit (`ext190_ep2_mask`) |
| 8C163620 | objet posé par une carte | sans effet : la table d'objets des zones nouvelles n'a pas `TItem` |
| 8C163278, 8C1633A0 | demandes de butin au chef ou au serveur | sans effet : étage et zone envoyés dans deux champs |
| 8C019B14, 8C09F48C | variantes du salon, ciel de la Forêt | sans effet : jamais appelées en zone 18 |
| 8C130814 | interrupteur, zone gardée à la création | sans effet : aucun lecteur trouvé |

### Cas voisins, hors objets

La zone est la bonne donnée, mais la liste des boss de l'épisode 2 est absente ou incomplète. À trancher par Lieux.

| Fonctions | Ce qui manque | État |
|---|---|---|
| `ext168_is_boss_area` (`ext/zone168`) | l'arène d'Olga Flow (variante 18) : le jeu ne la tient pas pour une salle de boss, donc pièges permis et mag muet | **corrigé**, phase 368 |
| 8C0FE010 `TOMineTrap_ctor` | pièges refusés dans les zones 11 à 14 seulement | **corrigé**, phase 369 |
| 8C048F80 `TObjAction_receive_player_attack` | vol d'expérience permis sur les boss | **corrigé**, phase 369 |
| 8C0A207C `camera_cycle_target_player` | changement de joueur suivi refusé dans les zones 11 à 14 | **corrigé**, phase 369 |
| 8C14E418, 8C155BCC, 8C1562A8, 8C1643BC, 8C164C08, 8C178D3C | modèle du ciel des photon blasts | sans effet : paramètre jamais lu |

Comparaison au GC et essais : doc [567](567-regles-de-zone.md).
