# 602 — Plusieurs rares par monstre (phase 462)

_2026-12-27. Étude (§1 à §7), choix de l'utilisateur (§8), réalisation et mesures (§9). Demande : plusieurs rares par monstre, pour mieux
répartir le butin et ne plus avoir de manque._

> Complété par la phase 481 (doc [627](627-repartition-rares.md)) : un rare s'ajoute à d'autres monstres de sa zone. Les taux d'origine décrits ici ne changent pas.

## 1. Ce que fait le jeu

- Un monstre : tirage du lâcher (ItemPT), puis **un** rare, puis sinon un objet ordinaire (`item_drop_generate_enemy_item`, 8C219B04).
- Une caisse : une **liste** de rares, chacun avec son propre tirage ; le premier réussi gagne (8C2199F0).
- Les deux passent par la même fonction, `item_drop_create_rare_item` (8C219200).
- newserv : une liste possible pour les deux, avec **un seul** tirage pour toute la liste (chances empilées). Mais son lecteur AFS ne
  rend qu'un rare par monstre.

## 2. Données : la liste des caisses, étendue

Chaque ligne de caisse porte un octet de zone (1 et plus). On ajoute à la même liste des lignes dont l'octet vaut **0x80 + monstre**.

- Une zone n'atteint jamais 0x80 : le code des caisses les ignore, sans changement.
- 5 octets par ligne : 194 lignes en plus pour une classe, 317 pour Whitill si elle porte tout. Le fichier a la place sans grossir.
- Chargées par la même lecture, avec la même table. Mémoire : 2 Ko de plus dans le tas (§9).
- 0x80 + monstre tient dans un octet : numéros 0 à 0x64.

## 3. Client

Un seul endroit : dans 8C219B04, le tirage du rare. La fonction est déjà détournée par l'extension.
Estimation : 150 à 250 octets de code, sur 25 280 libres. À mesurer.

**Tirage proposé : empilé, comme le serveur.** Un seul nombre au sort, dont on retire la chance de chaque ligne.
- L'ordre des lignes ne compte pas, et chaque rare a exactement la chance écrite.
- Avec un tirage par ligne, les dernières lignes seraient plus rares qu'écrit, et le serveur devrait changer sa règle.
- Un monstre à un seul rare garde le tirage d'aujourd'hui.

Client et serveur ne tirent jamais tous les deux pour le même objet. Une différence ne casserait pas la partie : seules les chances
s'écarteraient.

## 4. Serveur

| Voie | Travail | Avis |
|---|---|---|
| JSON | un export, avec la correspondance numéro → monstres ; et un changement de code : la clé cherchée est `ItemRT-dc-v25`, or un JSON doit s'appeler `…-v2.json` | deux fichiers à garder d'accord |
| Même AFS | le lecteur AFS range les lignes 0x80 et plus chez les monstres : une dizaine de lignes | **conseillé** : un seul fichier, disque et serveur identiques par copie |

Le tirage empilé du serveur ne change pas. Un serveur non modifié lirait les lignes en plus comme des caisses de zones qui n'existent
pas : pas de plantage attendu, mais un seul rare par monstre. À essayer.

## 5. Tables : une seule par classe

Les trois sections d'une classe auraient la même table. Pour chaque monstre : toutes les armes du GC utiles à la classe et tous les objets
neutres, venus des dix sections. Whitill aurait tout.

**Épisode 2**, monstres seulement. « Échange » = phase 460.

| | Objets différents, échange → liste | Dont neutres | Rares par monstre | Lignes en plus |
|---|---|---|---:|---:|
| HU, Hard | 30 → 31 | 13 → 15 / 15 | 2,9 | 95 |
| HU, Very Hard | 34 → 44 | 12 → 24 / 24 | 4,2 | 159 |
| HU, Ultimate | 66 → 93 | 17 → 45 / 45 | 4,8 | 194 |
| RA, Hard | 28 → 25 | 9 → 15 / 15 | 2,6 | 73 |
| RA, Very Hard | 38 → 37 | 16 → 24 / 24 | 3,5 | 113 |
| RA, Ultimate | 67 → 65 | 32 → 45 / 45 | 3,3 | 115 |
| FO, Hard | 34 → 25 | 11 → 15 / 15 | 1,7 | 31 |
| FO, Very Hard | 49 → 35 | 23 → 24 / 24 | 2,6 | 73 |
| FO, Ultimate | 70 → 63 | 30 → 45 / 45 | 3,1 | 101 |
| Whitill, Ultimate | 40 → 131 | 13 → 45 / 45 | 7,2 | 317 |

- **La baisse des neutres disparaît** : chaque classe a tous les neutres des monstres, dans une seule section.
- **Aucun rare perdu** : chaque rare est dans la table d'au moins une classe, aux quatre difficultés, dans les deux épisodes.
- Les totaux RA et FO qui baissent sont des armes d'une autre classe, retirées de leurs tables.
- Quelques monstres n'ont alors plus de rare pour une classe (FO : 3 en Hard, 4 en Very Hard et Ultimate ; RA : 3, 3 et 1). On peut leur
  laisser une arme d'une autre classe, pour ne pas les laisser vides.
- En épisode 1, même résultat : HU en Ultimate, 24 → 48 neutres sur 48.
- Les caisses gardent leur liste d'aujourd'hui dans ces chiffres.

## 6. Taux : deux options

**(a) Chaque rare garde son taux du GC.** Le butin rare devient plus fréquent. Rares lâchés, par rapport à la moyenne du GC :

| | Normal | Hard | Very Hard | Ultimate |
|---|---:|---:|---:|---:|
| Ép. 2, HU / RA / FO | 1,8 / 1,8 / 1,8 | 2,2 / 2,0 / 1,5 | 2,9 / 3,0 / 2,3 | 3,3 / 1,9 / 2,1 |
| Ép. 2, Whitill | 1,8 | 4,4 | 5,0 | 3,8 |
| Ép. 1, HU / RA / FO | 2,6 / 2,6 / 2,6 | 4,0 / 2,4 / 1,4 | 5,2 / 5,2 / 5,1 | 5,4 / 4,2 / 3,4 |
| Ép. 1, Whitill | 2,6 | 7,7 | 6,7 | 7,7 |

Ces facteurs comptent toute la somme. Or elle dépasse 100 % pour certains monstres dont le rare est presque sûr (jusqu'à 875 %) :
il faut la plafonner, donc partager quand même pour eux. Le facteur réel sera un peu plus bas.

**(b) Le taux du monstre est partagé.** La somme de la liste vaut la moyenne des dix sections du GC pour ce monstre.
- Autant de rares qu'au GC, et presque tous utiles à la classe.
- Un rare précis tombe moins souvent que dans « sa » section du GC : la liste se partage la chance. En contrepartie, il est dans les
  trois sections de sa classe, sans avoir à changer de personnage.
- Ne dépasse jamais 100 %.

**Conseil : (b)**, la plus proche du GC. Un multiplicateur commun (par exemple 1,5 ou 2) peut s'ajouter ensuite, plafonné à 100 %.

## 7. Mode « gc »

Aucune ligne ajoutée : même fichier qu'aujourd'hui, à l'octet. Une liste vide ne change ni le tirage ni le nombre de nombres au sort. À
prouver par un test sous qemu, ancien et nouveau code côte à côte.

## 8. Choix de l'utilisateur (2026-12-27)

1. Changer le client et le serveur : oui.
2. Taux : (b), partagés ; puis, le même jour, le meilleur taux du GC pour les sections de classe, Whitill restant partagée (§9).
3. Une seule table par classe.
4. Whitill : tous les rares.
5. Monstre sans rare pour une classe : il garde une arme d'une autre classe.
6. Les deux épisodes à la fois.

## 9. Réalisation

- **Tables** : `tools/dc/sections460.py`. Règle des taux plus bas. Même règle pour les caisses, zone par zone.
- **Client** : `ext/items176/loot462.cpp`, **384 octets** (l'estimation du §3 était trop basse). Un monstre sans liste garde l'appel du jeu.
- **Serveur** : `RareItemSet::ParsedRELData::as_collection`, 8 lignes, branche newserv `phase462-multi-rares`.
- **Le serveur et l'image vont ensemble** : nouveau binaire et tables réexportées.
- Tests : `tests/test_sections460.py`, `test_plusieurs_rares` dans `tests/test_items176.py`. Banc : `tests/jeu/sections460.py`.

### Tables obtenues

Rares accessibles, avant et après : 76, 77, 128, 152 (épisode 1) ; 69, 80, 113, 162 (épisode 2). Mêmes ensembles.
Chaque classe a **toutes** ses armes et **tous** les objets neutres, dans chacune de ses trois sections.

| Ultimate, objets différents (monstres et caisses) | Ép. 1 | Ép. 2 |
|---|---|---|
| HU : trois sections du GC → une table | 82 → 107 | 99 → 117 |
| dont neutres | 29 → 67 / 67 | 32 → 63 / 63 |
| RA | 86 → 93 | 101 → 88 |
| dont neutres | 33 → 67 / 67 | 36 → 63 / 63 |
| FO | 101 → 89 | 115 → 87 |
| dont neutres | 49 → 67 / 67 | 47 → 63 / 63 |

Les totaux qui baissent sont des armes d'une autre classe.

### Taux : la règle finale

Décision de l'utilisateur, 2026-12-27, après les chiffres du partage (une arme précise environ cinq fois plus longue à trouver en Ultimate) :

- **Sections de classe** : chaque rare a exactement le taux de sa **meilleure section du GC**, pour le même monstre. Rien n'est plus long à
  trouver qu'au GC, et le total des rares monte.
- **Whitill** : taux **partagés**. Total de chaque monstre égal à la moyenne des dix sections du GC, partagé entre tous ses rares.
  Sinon, Whitill serait toujours au moins aussi bonne que les autres.
- **Plafond** : 87,5 % par monstre, le taux le plus haut du GC. Au-delà, la règle est impossible à tenir : les rares se partagent ces 87,5 %, en
  proportion.

Chance totale d'un rare par monstre, contre la moyenne du GC (médiane, avant plafond) :

| | Normal | Hard | Very Hard | Ultimate |
|---|---|---|---|---|
| Ép. 1, HU / RA / FO | 2,2 / 2,2 / 2,2 | 2,0 / 1,0 / 1,0 | 3,4 / 2,2 / 2,0 | 4,5 / 3,1 / 2,4 |
| Ép. 2, HU / RA / FO | 4,2 / 3,9 / 3,9 | 4,0 / 3,0 / 1,0 | 5,0 / 3,1 / 2,0 | 4,9 / 2,4 / 1,9 |
| Whitill | 1 | 1 | 1 | 1 |

Whitill : l'octet de taux impose un arrondi, 5 % au plus par monstre, moins de 1 % en moyenne. Sections de classe : aucun arrondi hors plafond.

**Réglage** : `ext/rares462/taux.json` donne la base (`meilleur` ou `partage`), le facteur des sections de classe et de Whitill, et le plafond.
Lu à la construction ; aucun code à changer. `gc` ne le lit pas. Disque et serveur ont aujourd'hui le même fichier ; un autre facteur pour
le serveur demanderait un second passage de l'outil, à écrire le jour venu.

### Les 37 cas plafonnés

Somme des meilleurs taux du GC, en %, HU / RA / FO. Un cas est un monstre, dans un épisode et une difficulté ; il est plafonné pour les classes
au-dessus de 87,5. Un monstre peut partager sa ligne avec d'autres. Deux autres cas ne concernaient que Whitill, qui n'y est plus soumise.

| Ép. | Monstre | N° | Normal | Hard | Very Hard | Ultimate |
|---|---|---|---|---|---|---|
| 1 | Hildeblue | 0x2 | 525 / 525 / 525 | 438 / 350 / 88 | 350 / 350 / 350 | 109 / 110 / 59 |
| 1 | Al Rappy | 0x6 | 350 / 350 / 350 | 175 / 175 / 175 | 175 / 175 / 175 | 305 / 355 / 250 |
| 1 | Nar Lily | 0xe | 350 / 350 / 350 | 350 / 262 / 88 | 700 / 700 / 700 | 292 / 100 / 150 |
| 1 | Nano Dragon | 0xf | 112 / 112 / 112 | — | — | — |
| 1 | Guil Shark | 0x12 | 113 / 113 / 113 | — | — | — |
| 1 | Pouilly Slime | 0x14 | 438 / 438 / 438 | 525 / 88 / 175 | 788 / 788 / 788 | 255 / 200 / 200 |
| 1 | Sinow Gold | 0x1b | 134 / 134 / 134 | — | — | — |
| 1 | Canane | 0x1d | 113 / 113 / 113 | — | — | — |
| 1 | Chaos Sorcerer | 0x1f | 256 / 256 / 256 | — | — | — |
| 1 | Chaos Bringer | 0x24 | 112 / 112 / 112 | — | — | — |
| 1 | Dark Belra | 0x25 | 169 / 169 / 169 | — | — | — |
| 2 | Hildeblue | 0x2 | 612 / 612 / 612 | 350 / 262 / 175 | 262 / 262 / 175 | 338 / 50 / 100 |
| 2 | Nar Lily | 0xe | 612 / 612 / 612 | 350 / 262 / 175 | 525 / 525 / 438 | 475 / 338 / 338 |
| 2 | Garanz | 0x19 | 113 / 113 / 113 | — | — | — |
| 2 | Love Rappy | 0x33 | — | 175 / 262 / 175 | 438 / 612 / 350 | 238 / 138 / 238 |
| 2 | Morfos | 0x42 | 112 / 112 / 112 | — | — | — |
| 2 | Barba Ray Joint, Barba Ray | 0x49 | — | — | — | 104 / 61 / 20 |

### Mémoire et disque

- Le jeu lit une table dans un tampon fixe, et cherche son pied à une taille fixe : 0x280 octets, écrits dans `TItemDrop_ctor` (mot
  8C218FAC). Une entrée plus longue fait planter le jeu : vu à la première image. Toutes les entrées font donc **0x1000 octets**, et ce
  mot passe à 0x1000 (`ext/rares462`). Le tampon passe de 2 à 4 Ko : **2 Ko de plus dans le tas**.
- La plus longue liste (Whitill, Ultimate, épisode 2) en remplit 2 784.
- `ITEMRT.AFS` garde sa taille.
- En `gc`, ce mot n'est pas changé et le fichier est celui d'avant, à l'octet.

### Essais en jeu (Flycast, image finale)

- **Client, vrai tirage, taux de la table inchangés** (lâcher forcé à 100 %), 250 tirages, Ultimate. Épisode 2 : HUmar Skyly, RAmar Purplenum,
  FOmarl Pinkal, HUmar Whitill. Épisode 1 : Skyly et Whitill. La table en mémoire est celle de l'image ; chaque rare sort à la fréquence écrite.
  Al Rappy, cas plafonné : 1 500 tirages, khi2 de 11,2 pour 7 degrés de liberté.
- **Serveur** (`$dropmode shared`), épisode 2 : pour les quatre sections, même liste, mêmes chances, même ordre que l'image.
  Hors jeu, `newserv convert-rare-item-set` relit les 3 780 listes de monstres telles quelles.
- **À deux**, étages 1 et 2, tirages rares forcés, butin du client puis du serveur : mêmes objets au sol et dans les sacs chez A, chez B et au
  serveur, à chaque pas. Il faut un newserv qui ouvre l'épisode 2 à plusieurs (branche `phase451-reunion`) avec le commit de la 462 en plus.
- **`gc`** : `ITEMRT.AFS` identique à l'octet à celui de l'image de la phase 443. En jeu, un seul rare par monstre, au taux du GC, chez le client
  et au serveur.
- **Mémoire** : extension +384 octets, reste **24 928**. Tas : 2 048 octets de plus en mode classe, mesurés à quatre (Fonds marins, étage 11, carte 21,
  `quatre370.py`, chef éteint), 0 refus partout :

| Image | Creux du tas | Plus grand bloc |
|---|---:|---:|
| classe | 78 496 ; 78 784 ; 78 880 | 26 592 ; 31 328 ; 26 240 |
| `gc`, même code | 80 448 ; 80 928 | 28 576 ; 32 448 |
| phase 443 (tampon de 56 Ko, avant la phase 372) | 63 968 ; 64 448 | 26 016 ; 32 064 |

  Creux : 1 968 octets de moins en moyenne, encore 12 960 au-dessus de la règle. Plus grand bloc : deux niveaux selon le passage, sur toutes les images ;
  environ 2 Ko de moins au niveau bas. L'exception du doc [542](542-charge-memoire.md) §5 s'applique.

Deux faits vus pendant ces mesures, étudiés ensuite par la phase 463 (doc [603](603-degats-croises.md)) :

- **1 ou 2 points de dégâts d'écart entre consoles** sur un monstre (classes 0xdc et 0xde) : deux passages `gc` et un passage 443, aucun des trois
  passages classe. Cause : deux coups croisés sur le réseau, comme sur le disque d'origine. Tous les monstres sont morts sur toutes les consoles.
- **Un passage `gc` sans mesure** : la console A n'a porté aucune attaque pendant 45 minutes, jusqu'à la limite de temps. Le jeu répondait encore au
  serveur. Cause pas établie, étudiée par la phase 444.

## 10. Limites

- Un client V2.5 plus ancien ne lit pas les listes : tous les joueurs doivent avoir la même image, comme aujourd'hui.
- Les caisses gardent un tirage par ligne chez le client et un seul au serveur, comme avant. Leur chance totale ne dépasse pas 5 % par
  zone : l'écart est de l'ordre du millième.
