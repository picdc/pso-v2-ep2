# 626 — Répartir un rare sur plusieurs monstres : étude (phase 480)

_2026-12-29. Étude seulement : rien n'est changé dans le jeu ni au serveur, rien n'est essayé en jeu. Suite du doc
[602](602-plusieurs-rares-etude.md) (phase 462). Tables lues : celles de l'image d'aujourd'hui (master 9eb4899, équilibrage gc)._

## 1. En bref

- **C'est faisable sans toucher au code**, ni du jeu ni du serveur : les listes de la phase 462 suffisent. Seules les tables changent.
- **Le taux ajouté ne peut pas être une simple part du taux d'origine.** Un rare donné par un monstre rare (Hildeblue, Nar Lily) deviendrait
  courant. Il faut compter en **rares par traversée de zone** (§3).
- **Conseil** : les monstres ajoutés donnent ensemble la moitié de ce que donne le monstre d'origine. Un rare précis sort alors **1,47 fois** plus
  souvent (médiane), et le total des rares monte de 26 à 42 % dans les sections de classe.
- **Une limite de place** : 3 monstres de plus partout ne tient pas dans les listes actuelles. Le conseil tient : 3 pour les classes (2 pour HU en
  Ultimate, épisode 2), **1 seul pour Whitill**. C'est un écart à la règle « 2 ou 3 », à trancher (§8).

## 2. Méthode

- **Zones** : Forêt, Grottes, Mines, Ruines ; Temple, Vaisseau, zone centrale (jungles, montagne, côte), Fonds marins ; Tour, qui n'existe qu'en quête.
- **Monstres par zone** : moyenne sur toutes les variantes de cartes du jeu libre, étages réunis, lues par l'outil de cartes de newserv
  (cartes Ver.2 en épisode 1, GC en épisode 2). Tour : moyenne de six quêtes.
- **Traversée** : tous les monstres d'une zone tués une fois. C'est un maximum : personne ne tue tout.
- **Chance d'un rare** : nombre de monstres × taux de lâcher (ItemPT) × taux du rare.
- **Monstres qui reçoivent** : même zone, au moins deux par traversée. Jamais un boss, un monstre rare, ni un Mothmant ou un Recon, dont le nombre
  dépend du joueur.
- **Choix** : d'abord les monstres dont la liste est la plus courte. Mêmes monstres pour toutes les sections : une seule règle à retenir pour les joueurs.
- Un rare déjà présent sur plusieurs monstres d'une zone les garde tous.
- Une arme n'est répartie que dans les sections dont la classe s'en sert.

Suppositions : 1 Hildeblue, Al Rappy, Nar Lily, Pouilly ou Love Rappy pour 512 ; 1 Merikle et 1 Mericus pour 10 Mericarol ; Pan Arms fermé une
fois sur deux. Les Rappies de fête ne sont pas comptés.

## 3. Quel taux pour les monstres ajoutés

**Règle A, une part du taux** (par exemple le quart). Simple, mais fausse pour les monstres rares. FROZEN SHOOTER (RA) : le Hildeblue le donne une
fois sur 3, mais il y en a un pour 512 Hildebear. Au quart du taux, un Rag Rappy le donnerait une fois sur 11 : plusieurs par traversée, au lieu
d'un toutes les 284. Écartée.

**Règle B, une part des chances par traversée.** Les monstres ajoutés donnent ensemble X fois ce que donnent les monstres d'origine dans la zone,
et jamais plus de la moitié du taux d'origine. Un monstre nombreux reçoit donc un petit taux.

| Ultimate, rares par traversée de tout l'épisode | Aujourd'hui | X = 0,5 | X = 1 |
|---|---:|---:|---:|
| Ép. 1, HU | 20,4 | 25,7 | 27,4 |
| Ép. 1, RA | 10,0 | 12,7 | 13,9 |
| Ép. 1, FO | 7,0 | 9,1 | 10,2 |
| Ép. 1, Whitill | 4,3 | 5,0 | 5,2 |
| Ép. 2, HU | 15,7 | 21,0 | 23,0 |
| Ép. 2, RA | 9,8 | 12,9 | 14,4 |
| Ép. 2, FO | 7,0 | 9,7 | 11,3 |
| Ép. 2, Whitill | 3,4 | 4,2 | 4,4 |

Un rare précis, médiane en Ultimate : 1,46 ou 1,47 fois plus souvent avec X = 0,5 ; de 1,77 à 1,91 fois avec X = 1 (Whitill : 1,44, puis 1,47 à 1,49).
Taux ajouté, en médiane : un septième du taux d'origine avec X = 0,5, un tiers avec X = 1.

**Conseil : X = 0,5.** Les taux solo plus généreux viendront s'y multiplier.

**Un seuil possible.** Certains « rares » sont déjà courants : GAE BOLG sort en Forêt une fois toutes les deux traversées. Si on ne répartit pas ceux
qui sortent déjà plus d'une fois en quatre traversées, les vrais rares gagnent autant, et le total monte deux fois moins :

| Ultimate, X = 0,5 | HU | RA | FO |
|---|---|---|---|
| Ép. 1, sans seuil → avec seuil | 25,7 → 22,0 | 12,7 → 11,4 | 9,1 → 8,2 |
| Ép. 2, sans seuil → avec seuil | 21,0 → 17,9 | 12,9 → 11,0 | 9,7 → 8,3 |

## 4. Avant et après, par zone

Ultimate, X = 0,5, sans seuil. « Monstres » : nombre moyen de monstres qui donnent un même rare dans la zone.

| Zone | HU : monstres ; rares par traversée | RA | FO | Whitill |
|---|---|---|---|---|
| Forêt | 1,5 → 4,5 ; 3,8 → 5,2 | 1,4 → 4,3 ; 1,7 → 2,3 | 1,2 → 4,0 ; 0,9 → 1,2 | 1,5 → 2,5 ; 0,8 → 1,0 |
| Grottes | 1,5 → 4,5 ; 5,1 → 6,3 | 1,6 → 4,6 ; 3,9 → 4,7 | 1,3 → 4,3 ; 1,8 → 2,1 | 1,6 → 2,6 ; 1,4 → 1,6 |
| Mines | 1,3 → 4,3 ; 3,6 → 4,6 | 1,4 → 4,4 ; 2,9 → 3,6 | 1,3 → 4,3 ; 1,7 → 2,2 | 1,3 → 2,3 ; 0,9 → 1,0 |
| Ruines | 1,5 → 4,5 ; 7,8 → 9,7 | 1,5 → 4,5 ; 1,5 → 2,1 | 1,4 → 4,4 ; 2,6 → 3,6 | 1,5 → 2,5 ; 1,3 → 1,4 |
| Temple | 1,5 → 3,5 ; 4,2 → 5,7 | 1,4 → 4,3 ; 2,7 → 3,6 | 1,3 → 4,2 ; 1,5 → 2,1 | 1,5 → 2,5 ; 0,9 → 1,2 |
| Vaisseau | 1,5 → 3,5 ; 3,1 → 3,7 | 1,6 → 4,6 ; 2,6 → 3,1 | 1,6 → 4,6 ; 1,4 → 1,9 | 1,6 → 2,6 ; 0,7 → 0,8 |
| Zone centrale | 1,5 → 3,5 ; 6,3 → 8,6 | 1,2 → 4,2 ; 2,5 → 3,6 | 1,2 → 4,1 ; 2,8 → 4,0 | 1,5 → 2,5 ; 1,2 → 1,5 |
| Fonds marins | 1,3 → 3,3 ; 1,6 → 2,2 | 1,4 → 4,4 ; 1,5 → 2,1 | 1,4 → 4,4 ; 0,9 → 1,2 | 1,4 → 2,4 ; 0,4 → 0,5 |

Autres difficultés, X = 0,5, total par traversée d'un épisode :

| | HU | RA | FO | Whitill |
|---|---|---|---|---|
| Ép. 1, Normal | 54,1 → 76,8 | 54,1 → 76,8 | 54,1 → 76,8 | 39,3 → 54,8 |
| Ép. 1, Hard | 10,8 → 14,9 | 8,3 → 11,2 | 7,5 → 9,7 | 5,1 → 6,3 |
| Ép. 1, Very Hard | 20,1 → 26,5 | 13,9 → 18,4 | 10,7 → 14,7 | 5,5 → 6,7 |
| Ép. 2, Normal | 59,7 → 76,3 | 59,7 → 76,3 | 59,6 → 76,2 | 52,9 → 64,3 |
| Ép. 2, Hard | 14,0 → 18,5 | 11,6 → 15,3 | 8,2 → 11,0 | 4,7 → 5,9 |
| Ép. 2, Very Hard | 22,2 → 29,6 | 17,0 → 22,2 | 13,7 → 18,1 | 5,1 → 6,3 |

En Normal, la plupart de ces « rares » sont des objets ordinaires presque sûrs. Le seuil du §3 y supprime presque toute la hausse.

**La Tour.** Trois monstres seulement lui sont propres : Del Lily, Ill Gill, Epsilon. Un rare y gagne donc au plus deux monstres, et certains sont déjà
sur les trois. Ses autres monstres (Gi Gue, Gibbles, Recobox…) suivent leur zone du jeu libre : la table est par monstre, pas par zone.
De ce fait, 2,6 % des chances ajoutées en épisode 2 (Ultimate) sortent de la zone voulue ; 0 % en épisode 1. Même effet dans toute quête qui place
des monstres hors de leur zone.

## 5. Plafond, boss, mode gc

- **Plafond de 87,5 %** : jamais dépassé. Un monstre qui le dépasserait est sauté, et un autre reçoit le rare : 47 fois en épisode 1 Normal, 13 fois en
  épisode 2 Normal, jamais ailleurs. Les 37 cas de la phase 462 restent les mêmes.
- Monstres au-dessus de 80 % : 62 → 65 cas. Les trois nouveaux sont en Normal : Pan Arms (ép. 1), Migium et Hidoom (ép. 2).
- **Rares d'origine** : même monstre et même taux dans les 80 tables d'essai, contrôlé un par un.
- **Boss** : un rare que seul un boss donne ne bouge pas. Treize cas, dont RED RING, HOLY RAY et Parasitic gene "Flow" (Ultimate), PHOTON CLAW et BRAVE KNUCKLE
  (Hard). Un rare donné par un boss **et** un monstre ordinaire se répartit autour du monstre ordinaire ; le boss garde le sien.
- **Mode `gc`** : l'outil rend le fichier d'entrée sans le lire. La répartition se placerait après ce point : même fichier, à l'octet, par construction.
  À garder sous test.
- **Caisses** : inchangées.

## 6. Place, disque et serveur

Une entrée fait 4 096 octets aujourd'hui, avec 2 784 au plus. Le fichier est de 606 208 octets, dont 329 728 servent.

| Monstres ajoutés | Plus longue liste | Entrée | Tas | Fichier |
|---|---:|---:|---:|---|
| **a. 3 (HU Ultimate ép. 2 : 2), Whitill 1** | 3 968 | 4 096 | **0** | même taille |
| a'. 2 partout, Whitill 1 | 3 968 | 4 096 | 0 | même taille |
| b. 3 partout, Whitill 2 | 5 152 | 6 144 | +2 048 | même taille |
| c. 3 partout | 6 240 | 8 192 | +4 096 | +51 200 octets |

- En a, il reste 128 octets dans la plus longue liste (Whitill, Ultimate, épisode 2). Tout ajout futur à Whitill demanderait b.
- En b et c, un seul mot du jeu change, celui de la phase 462. Le creux du tas passerait d'environ 78 500 à 76 500 ou 74 400 octets : au-dessus de la
  règle (65 536). Mais le plus grand bloc libre (26 240 au plus bas) est déjà sous 32 Ko, par exception : il perdrait encore 2 ou 4 Ko. Estimé, pas mesuré.
- **Client** : `loot462.cpp` lit une liste de toute longueur. La plus longue passerait de 10 à 22 rares. Aucun octet d'extension.
- **Serveur** : aucun code à changer ; tables à réexporter **avec** l'image, comme en phase 462. Vérifié : newserv relit les tables d'essai a et b,
  3 740 listes de monstres sur 3 740 identiques (objets).

## 7. Exemples

Ultimate. « 1/315 » : chance quand le monstre lâche un objet. Dernières colonnes : une fois toutes les N traversées de la zone.

| Rare, section, zone | Monstres d'origine (inchangés) | Monstres ajoutés, X = 0,5 | Avant | X = 0,5 | X = 1 |
|---|---|---|---:|---:|---:|
| GOD HAND, HU, Vaisseau | Migium 1/315 | Pan Arms 1/1489, Hidoom 1/1260 | 147 | 99 | 75 |
| YAMIGARASU, HU, Fonds marins | Sinow Zele, Deldepth 1/315 | Morfos 1/1638, Delbiter 1/1170 | 60 | 41 | 31 |
| SOUL BANISH, HU, zone centrale | Merikle, Sinow Spigell 1/315 | Merillia 1/2048, Meriltas 1/1024 | 23 | 16 | 13 |
| SOUL BANISH, Whitill, zone centrale | Merikle 1/3277, Sinow Spigell 1/1638 | Merillia 1/5041 | 121 | 82 | 70 |
| SPREAD NEEDLE, RA, Ruines | Chaos Bringer, La Dimenian 1/315 | So Dimenian, Delsaber 1/910, Dark Belra 1/630 | 11 | 7 | 7 |
| CADUCEUS, FO, Grottes | Nar Lily 1/4, Pouilly 1/5 | Nano Dragon 1/1260, Grass Assassin 1/1170, Guil Shark 1/410 | 22 | 15 | 11 |
| FROZEN SHOOTER, RA, Forêt | Hildeblue 1/3 | Gigobooma 1/9362, Barbarous Wolf 1/5461, Rag Rappy 1/29127 | 284 | 191 | 144 |
| PSYCHO WAND, FO, Grottes | Nar Lily 1/372 | Pofuilly 1/349525, Poison Lily 1/299593, Nano Dragon 1/233017 | 4 190 | 2 828 | 2 135 |
| HEAVEN PUNISHER, RA, Forêt | Hildeblue 1/228 | Barbarous Wolf 1/466034, Booma 1/2396745, Rag Rappy 1/2581110 | 24 273 | 16 513 | 12 513 |

Les trois derniers montrent la limite de l'idée : pour un rare tenu par un monstre rare, les monstres ajoutés ont des taux minuscules. On peut
l'avoir ailleurs, mais c'est presque aussi long. Seuls des taux plus généreux changeraient cela.

## 8. Décisions à poser à l'utilisateur

1. **Combien en plus ?** X = 0,5 (**conseillé** : un rare précis environ 1,5 fois plus souvent) ou X = 1 (presque 2 fois).
2. **Whitill** : un seul monstre de plus par rare, sans coût (**conseillé**, option a) ; ou deux, avec 2 Ko de mémoire de plus (option b).
3. **Rares déjà courants** (plus d'une fois en quatre traversées) : ne pas les répartir (**conseillé**, sinon ils font plus de la moitié de la hausse pour HU) ou
   répartir tout.
4. **Boss** : seuls les rares donnés uniquement par un boss y restent (**conseillé**), ou aussi ceux qu'un monstre ordinaire donne déjà.
5. **Epsilon** (fin des quêtes de la Tour) : le traiter en monstre ordinaire (**conseillé** : sans lui, la Tour n'a que deux monstres) ou en boss.

**Choix de l'utilisateur (2026-12-29) : toutes les recommandations.** X = 0,5 ; un seul monstre de plus pour Whitill ; les rares déjà courants ne sont
pas répartis ; seuls les rares propres aux boss y restent ; Epsilon est un monstre ordinaire. Fait en phase 481, doc
[627](627-repartition-rares.md) : avec le seuil, les monstres choisis changent un peu, les exemples du §7 aussi.

## 9. Si c'est accepté

- Une étape de plus dans `tools/dc/sections460.py`, et X, les nombres de monstres et le seuil dans `ext/rares462/taux.json`.
- Le nombre de monstres par zone dans une petite table du dépôt, pour que la construction ne dépende pas de newserv.
- Tests : origine inchangée, plafond, taille, `gc` à l'octet. En jeu : fréquences du client, liste du serveur, à deux, dans les deux modes.
- Déploiement : image et tables du serveur ensemble. Une ancienne image avec le nouveau serveur ne devrait pas planter : seules les chances diffèrent.

## 10. Pas vérifié

- Rien en jeu : ni tirage, ni mémoire.
- Cartes du jeu hors ligne à un joueur, si elles diffèrent : pas comptées.
- Quêtes : elles placent d'autres monstres, en d'autres nombres. Seule la Tour est comptée ainsi.

Calculs hors du dépôt : `scratch/p480/` (`maps.py`, `sim.py`, `final.py`, `proto.py`, `ex.py` ; table complète des rares, `rares.tsv`, X = 0,5).
