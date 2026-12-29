# 627 — Répartition des rares et réglage du taux global (phase 481)

_2026-12-29. Étude et choix de l'utilisateur : doc [626](626-repartition-rares-etude.md). Tables de départ : doc [602](602-plusieurs-rares-etude.md)._

## 1. Ce qui change

- Chaque rare garde son monstre d'origine et son taux, à l'octet. Les caisses ne changent pas.
- Il s'ajoute à d'autres monstres de la même zone, même difficulté : **trois** pour les sections de classe, **un** pour Whitill.
- Ensemble, ces monstres donnent la moitié des chances d'origine, par traversée de zone. Un rare réparti sort 1,47 fois plus souvent (médiane).
- Pas répartis : les rares déjà attendus une fois en quatre traversées, et ceux que seul un boss donne. Epsilon est un monstre ordinaire.
- Seul `ITEMRT.AFS` change. Aucun code du jeu ni du serveur, aucun octet d'extension ni de tas.
- **Un réglage du taux global** (§4), à 1 : rien n'est multiplié pour l'instant.

Rares par traversée de toutes les zones d'un épisode, avant → après :

| | HU | RA | FO | Whitill |
|---|---|---|---|---|
| Ép. 1, Normal | 54,1 → 54,4 | 54,1 → 54,4 | 54,1 → 54,4 | 39,3 → 39,6 |
| Ép. 1, Hard | 10,8 → 12,0 | 8,3 → 9,3 | 7,5 → 8,4 | 5,1 → 6,3 |
| Ép. 1, Very Hard | 20,1 → 22,7 | 13,9 → 16,2 | 10,7 → 12,8 | 5,5 → 6,8 |
| Ép. 1, Ultimate | 20,4 → 22,0 | 10,0 → 11,5 | 7,0 → 8,2 | 4,3 → 5,0 |
| Ép. 2, Normal | 59,7 → 60,1 | 59,7 → 60,1 | 59,6 → 60,0 | 52,9 → 53,0 |
| Ép. 2, Hard | 14,0 → 16,8 | 11,6 → 13,7 | 8,2 → 10,0 | 4,7 → 6,0 |
| Ép. 2, Very Hard | 22,2 → 25,4 | 17,0 → 19,9 | 13,7 → 16,5 | 5,1 → 6,3 |
| Ép. 2, Ultimate | 15,7 → 18,1 | 9,8 → 11,0 | 7,0 → 8,5 | 3,4 → 4,2 |

## 2. Différences avec l'étude

- **HU en Ultimate, épisode 2, a trois monstres en plus, et non deux.** Sans les rares courants, la liste tient : 4 000 octets sur 4 096. Il en reste
  96. Si une entrée débordait, l'outil retirerait un monstre par rare à cette classe, et le dirait.
- **Les monstres choisis ne sont plus tous ceux du tableau d'exemples du doc 626.** Le choix commence par les listes les plus courtes, et les rares courants ne
  les remplissent plus. GOD HAND va chez Savage Wolf, Barbarous Wolf et Delsaber, au lieu de Pan Arms et Hidoom. Les chances totales restent les mêmes.

## 3. Outil

- `tools/dc/sections460.py` : `ajouts()` choisit, `etendre()` écrit les listes.
- `ext/rares462/taux.json`, bloc « répartition » : part (0 : aucune), taux au plus, seuil, monstres en plus.
- `ext/rares462/monstres.json` : nombre de monstres par zone, boss, et monstres qui ne reçoivent rien. Des comptes, aucune donnée du disque.

## 4. Changer le taux global des rares

**Un seul nombre** : « multiplicateur des rares », dans `ext/rares462/taux.json`. Défaut 1. Il vaut pour toutes les sections, toutes les difficultés, les monstres
et les caisses, dans les deux épisodes.

| Où | Comment | Effet |
|---|---|---|
| **Image et serveur** | changer le nombre, reconstruire l'image, réexporter les tables du serveur | partout, mêmes taux |
| **Serveur seul** | `python3 -I tools/dc/sections460.py 2 ItemRT-dc-v25.afs SORTIE.afs`, puis mettre SORTIE.afs à la place du premier fichier | seulement le butin tiré par le serveur ; les joueurs gardent leur image |

- **Mêmes taux dans les deux cas** : c'est la même fonction, et les fichiers sont identiques à l'octet (testé).
- Pour le serveur seul, partir du fichier **à 1** et le garder : la commande n'écrase rien, mais elle ne sait pas si un fichier est déjà multiplié.
- Le butin tiré par le client (mode par défaut du jeu, et tout le hors ligne) suit l'image.
- Avec un serveur multiplié seul, `newserv_export.py --verifier-tables` signale `ItemRT` : c'est normal.
- **Ne pas se servir de `ServerGlobalDropRateMultiplier`** de newserv pour cela. Il touche aussi les autres versions de PSO, et il ne connaît pas notre
  plafond. À x5, 547 listes de monstres sur 3 740 y dépassent 100 % : les derniers rares de la liste ne tombent alors plus, ou moins. Le laisser à 1.
- **Mode `gc`** : jamais multiplié. Même fichier à l'octet, et la commande refuse ces tables.

**Plafond et arrondis.** L'outil les annonce à chaque construction.

- Un monstre donne un rare 87,5 % du temps au plus. Au-delà, sa liste monte jusqu'au plafond et garde ses proportions. Aucun rare ne baisse.
- Un taux tient sur un octet. x2, x4, x8 : exact. Les autres : 6,7 % d'écart au plus (x5).
- Tables à dix sections : à x2, 784 listes sur 4 540 atteignent le plafond ; à x5, 821. Une liste est un monstre ou une zone de caisses, dans une section et une
  difficulté.
- **Un rare tenu par un monstre rare monte moins** : le Hildeblue et le Nar Lily sont déjà au plafond. Seuls les monstres ajoutés montent.

Exemples en Ultimate. Une fois toutes les N traversées de la zone, en moyenne ; entre parenthèses, la chance chez le meilleur monstre ordinaire.

| Rare, section, zone | Phase 462 | x1 (aujourd'hui) | x2 | x5 |
|---|---:|---:|---:|---:|
| GOD HAND, HU, Vaisseau | 147 | 100 (1/315) | 50 (1/158) | 20 (1/64) |
| YAMIGARASU, HU, Fonds marins | 60 | 40 (1/315) | 20 (1/158) | 8 (1/64) |
| SOUL BANISH, HU, zone centrale | 23 | 16 (1/315) | 8 (1/158) | 3 (1/64) |
| SOUL BANISH, Whitill, zone centrale | 121 | 81 (1/1638) | 41 (1/819) | 17 (1/341) |
| SPREAD NEEDLE, RA, Ruines | 11 | 7 (1/315) | 4 (1/158) | 1,5 (1/64) |
| CADUCEUS, FO, Grottes | 22 | 15 (1/186) | 11 (1/93) | 7 (1/37) |
| FROZEN SHOOTER, RA, Forêt | 284 | 191 (1/9362) | 144 (1/4681) | 83 (1/1820) |
| PSYCHO WAND, FO, Grottes | 4 190 | 2 870 (1/74898) | 2 182 (1/37449) | 1 273 (1/14564) |
| HEAVEN PUNISHER, RA, Forêt | 24 273 | 16 585 (1/838861) | 12 596 (1/419430) | 7 407 (1/174763) |

Rares par traversée d'un épisode, Ultimate :

| | x1 | x2 | x5 |
|---|---:|---:|---:|
| Ép. 1, HU / RA / FO / Whitill | 22 / 11,5 / 8 / 5 | 44 / 23 / 16 / 10 | 109 / 57 / 40 / 24 |
| Ép. 2, HU / RA / FO / Whitill | 18 / 11 / 8 / 4 | 36 / 22 / 17 / 8 | 90 / 54 / 42 / 20 |

À x5, les rares déjà courants tombent sans cesse. Pour n'aider que les rares extrêmes, il faudrait une autre règle.

## 5. Contrôles

- **Tests** : `tests/test_sections460.py`, 25 tests. Origines et caisses à l'octet, règles, plafond, `gc` à l'octet, multiplicateur 1 = tables de la phase à l'octet.
- **newserv** relit 3 740 listes de monstres sur 3 740 : mêmes objets, mêmes chances, à x1, x2 et x5.
- **Butin tiré par le client** (`tests/jeu/sections460.py client`), 200 tirages par section : fréquences attendues. Épisode 2 : les quatre sections. Épisode 1 :
  Purplenum et Whitill.
- **Butin tiré par le serveur**, épisode 2 : même liste au serveur que dans l'image, les quatre sections.
- **Serveur seul à x5**, image inchangée : le serveur tire dans la liste multipliée, Skyly et Whitill, sans erreur. Skyly a demandé plus de tirages : à x5, un rare
  sort presque à chaque fois et la liste ne se lit en entier que rarement.
- **Un rare ajouté, monstre réellement tué** (`ajoute`, Ultimate, Skyly). Son taux est forcé à 7 chances sur 8 dans la mémoire du banc ; la table de l'image ne change pas.

| Épisode | Monstre | Rare ajouté | Chance écrite | Résultat |
|---|---|---|---|---|
| 1, hors ligne | Booma (0x09) | 003E00, RED PARTISAN | 1/18725 | tombe, se ramasse |
| 2, en ligne, butin du client | Dimenian (0x29) | 002000, VICTOR AXE | 1/146 | tombe, se ramasse |

- **Mémoire**, quête 494, un joueur et trois PNJ : 0 refus, creux de 124 480 octets (étage 6), le même qu'à la phase 476 ; plus petit bloc libre 124 448 octets.
  Banc arrêté par sa limite de 50 minutes pendant les combats du dernier étage lancé (le 9), où il restait 437 Ko.
- **TA**, même quête, étages 2 et 3 : 0,625 au plus. Quête finie, récompense reçue.

Pas essayé : une image construite avec un autre multiplicateur que 1. Ses tables sont celles, à l'octet, que le serveur à x5 a lues.

