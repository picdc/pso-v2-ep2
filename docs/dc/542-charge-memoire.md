# 542 — Sinow Berill sans Sinow Beat ; banc de charge de la mémoire (phase 343)

Suite du doc 541 §3. Outils : `tests/jeu/charge343.py` (et `.s`), `tests/jeu/berill343.py`. Flycast, hors ligne, difficulté Normale.

## 1. En bref

- Les quêtes 431, 432 et 435 du Labo gagnent environ **121 Ko** en Jungle Est. Un seul test change dans `zone197.cpp`.
- Extension : **−32 octets**. `__ext_end` 8CFFDBE0 → 8CFFDBC0 ; il restait 8256 octets. Sur le master 7438a76, avec les écrans de la phase 422 : 8CFFE9C0,
  il reste 4672 octets. Mots du jeu modifiés : aucun de plus.
- Au banc, à quatre et en plein combat : **0 refus de syMalloc** sur tous les étages essayés. Creux le plus bas : **103 Ko** (q494, Jungle Est).
- Sans le correctif, le même banc descend à **22 Ko**, et un passage a eu un **refus** : le modèle d'un équipier n'est jamais arrivé.
- Nouvelle règle de mémoire, adoptée le 2026-12-25 : voir le §5.

## 2. Le correctif

`ext197_keep` gardait les ressources de Sinow Beat (environ 124 Ko) dès qu'un étage plaçait un Sinow Berill (0xD4). C'était inutile :

- les 25 emplacements de la table virtuelle de Sinow Beat (8C272A00) sont tous remplacés chez Sinow Berill ;
- les données de Sinow Beat (8C480894 à 8C4808E3) ne sont lues que par le code de Sinow Beat (8C0D46F4 à 8C0D7F50).

`tests/test_zone197.py` vérifie ces deux points sur le programme du jeu.

En jeu (Labo 434, étage 5, modèle de Sinow Beat absent) : deux Sinow Berill tués par de vrais coups, phases 6, 8, 9, 12, 14, 15 et 16 vues,
pas de plantage.

Sinow Beat (0x82) garde ses ressources là où il est placé. L'épisode 2 n'en place aucun. La quête 22 (épisode 1, étage 7) en place : son modèle
est bien chargé dans l'image corrigée. Aucun fichier de quête ne change.

## 3. Le banc

Une sonde suit chaque appel aux deux allocateurs, puis relit la liste des blocs libres : le creux est exact, pas échantillonné. Elle vit dans les
32 Mo de Flycast, jamais dans l'image. Étapes, avec un relevé après chacune :

1. chargement de l'étage ;
2. **toutes les vagues de l'étage d'un coup** : bien plus que le jeu n'en montre. C'est un majorant ;
3. trois équipiers arrivent un par un en plein étage, puis suivent et se battent ;
4. combat au milieu de la foule : techniques de niveau 30 à la chaîne, monstres tenus en vie ;
5. morts et butin, deux fois.

Trois équipes : RAcaseal, FOmar, RAcaseal, FOnewm ; RAcaseal, FOnewearl, FOmar, FOmarl ; RAcaseal et trois FOmar.
`--salles 4` ne réveille que la plus grosse vague des quatre salles les plus denses : le plus que quatre joueurs séparés peuvent faire.

Limites :
- les équipiers sont des PNJ de niveau 13 et leurs armes sont celles du modèle de PNJ. En ligne, rien n'est mesuré ;
- le joueur est parfois ramené en ville pendant le combat (431 et 435, 3 passages sur 9 avec le correctif ; cause non trouvée). Le combat de ces passages-là
  est incomplet, mais chaque étage a au moins un passage entier.

**Piège corrigé.** La première version du banc figeait le jeu une fois sur trois environ. Elle remettait les PV de monstres déjà morts, dont la mémoire avait
été reprise. Preuve sur un relevé de la mémoire pendant le blocage : l'adresse écrite était le lien parent d'une sphère de collision de Barta, et la
valeur, la moitié du vtable de ce Barta. Le banc ne touche plus que les monstres présents dans la liste du jeu. Depuis : aucun blocage.
Les chiffres ci-dessous viennent tous de la version corrigée, sauf mention.

## 4. Résultats

Tableau : image posée sur le master 18ea941. Refait le 2026-12-25 sur l'image du master 7438a76 (phase 422 comprise), RAcaseal et trois FOmar :
0 refus, combats complets, creux de 143, 150, 143, 103 et 107 Ko (431, 432, 435, q494, Fonds marins), plus petit bloc 97 Ko, TA 0,911 au plus.

En Ko. « Creux » et « bloc » : tas libre et plus grand bloc libre au plus bas, tout le combat compris. Trois chiffres : trois équipes.

| Étage | Creux | Bloc | Objets | Refus | TA au banc |
|---|---|---|---|---|---|
| Labo 431, Jungle Est | 146 / 144 / 143 | 112 | 162 | 0 | 0,826 |
| Labo 432, Jungle Est | 152 / 151 / 150 | 148 | 190 | 0 | 0,917 |
| Labo 435, Jungle Est | 146 / 144 / 143 | 107 | 180 | 0 | 0,911 |
| q494, Jungle Est | 106 / 104 / **103** | 101 | 137 | 0 | 0,786 |
| Fonds marins (11:21:0) | 109 / 108 / 107 | 63 | 79 | 0 | 0,817 |
| Labo 438, Fonds marins, étage 11 | 172 | 170 | 63 | 0 | 0,473 |
| Labo 436, étage 10 | 198 | 132 | 43 | 0 | 0,785 |
| q494, Montagne | 566 | 564 | 8 | 0 | 0,747 |
| q494, Côte | 382 | 340 | 85 | 0 | 0,758 |
| q494, Tour | 969 | 967 | 106 | 0 | 0,323 |
| Labo 434, CCA | 940 | 903 | 128 | 0 | 0,518 |
| Labo 428, Vaisseau | 545 | 543 | 105 | 0 | 0,519 |
| Labo 423, Temple | 1050 | 1048 | 126 | 0 | 0,385 |
| q216, Côte de nuit | 415 | 413 | 258 | 0 | 0,515 |
| Ép. 1, étage 5 (5:0:0) | 236 | 234 | 47 | 0 | 0,421 |
| Ép. 1, étage 10 (10:0:0) | 485 | 479 | **0** | 745 (objets) | 0,437 |
| **Sans correctif**, 431 / 432 / 435 | **22 / 29 / 27** | 12 / 27 / 18 | 188 | 0 ici | 0,891 |

- **D'où vient le creux.** De l'arrivée d'un équipier : 95 à 107 Ko pris le temps de charger son modèle, puis presque tout est rendu. Les
  monstres, eux, coûtent peu : toutes les vagues de q494 prennent 10 Ko.
- **Plus grosse demande** pendant le jeu : 28 Ko d'un bloc.
- **Refus sans correctif.** Vu une fois, avec la première version du banc : 24 Ko demandés, plus grand bloc de 19 Ko.
- **Tas des objets.** L'épisode 1, étage 10, le vide avec ses 170 monstres d'un coup : c'est le banc qui exagère. Avec `--salles 4`, il garde 174 Ko.
  De même, Labo 436 et q494 Montagne passent à 162 et 164 Ko.
- **Jungle Est et TA.** Au banc, 0,917 au plus. Avec `ta340`, vue par vue : 0,940 pour la 431, 0,913 pour la 432, 0,853 pour la 435. La limite acceptée pour cette carte est 0,961. Depuis la phase 349, le banc compte à part le trajet de la caméra (doc [548](548-pointe-ta.md)).

## 5. Règle de mémoire

**Décision de l'utilisateur, 2026-12-25** (transmise par la coordination). Elle remplace « tas > 150 Ko ». Elle s'applique avec le banc du §3,
`tests/jeu/charge343.py`, sur l'étage touché et avec l'équipe la plus lourde :

1. **0 refus** de `syMalloc` au banc, équipe la plus lourde ;
2. **creux du tas ≥ 64 Ko** au banc ;
3. **plus grand bloc ≥ 32 Ko** au banc.

**Exception connue** (décision de l'utilisateur, 2026-12-27, transmise par la coordination) : Fonds marins, étage 11, carte 21, **à quatre joueurs en ligne**. Le plus
grand bloc peut y passer sous 32 768 octets, tant que rien n'est refusé. Mesuré : 26 240 au plus bas, 0 refus (phase 462, doc
[602](602-plusieurs-rares-etude.md) ; avant, 26 272, docs [568](568-ep2-a-quatre.md) et [577](577-tampon-40-ko.md)). Pas de plancher, seulement 0 refus.
Les points 1 et 2 valent toujours.

Pourquoi 64 Ko : ce qui peut s'ajouter au creux est la plus grosse demande vue (28 Ko) et les modèles des armes de quatre joueurs (7,5 Ko au plus chacun, soit
30 Ko). Total : 58 Ko, arrondi à 64. Pourquoi 32 Ko : la plus grosse demande, arrondie.

L'ancienne règle regardait un tas à un moment variable : au repos, ou à quatre. Ici le creux est pris au pire moment. Avec cette règle, tous les étages mesurés
passent, et les trois quêtes sans correctif sont refusées. Un plancher de 96 Ko passerait aussi, mais avec 7 Ko de marge seulement (q494).

## 6. En ligne : ce que la règle ne voit pas (phase 363)

Le banc du §3 joue hors ligne. En ligne, deux choses s'ajoutent. Détail : doc [561](561-fonds-marins-libre-a-deux.md).

1. **Le tampon des paquets** (`demo_record_buffer`, 8C09CE50) : hors ligne, la phase 197 ne le réserve plus. En ligne, il est réservé tout le temps : il garde les
   paquets reçus pendant un chargement. 128 Ko à l'origine, 56 Ko depuis la phase 363, 40 Ko depuis la phase 372 (doc [577](577-tampon-40-ko.md)). **À retirer des creux du §4** pour estimer un étage en ligne.
2. **L'arrivée d'un joueur** : la console qui mène la partie envoie son état. Elle réserve jusqu'à 61 Ko de plus (93 Ko avant la phase 363), pendant que le modèle
   de l'arrivant se charge.

La règle du §5 vaut donc aussi en ligne, mesurée à l'arrivée d'un joueur, sur l'étage touché.

**À mesurer avant d'ouvrir à plusieurs** :

- **q494, Jungle Est** : mesurée en phase 373, dans la règle (152 896 octets au plus bas, à deux et à quatre). L'estimation de 47 Ko était fausse (doc [578](578-q494-en-ligne.md)) ;
- les autres quêtes jouées en ligne par plusieurs humains ;
- trois et quatre joueurs : zones mesurées (doc [568](568-ep2-a-quatre.md) §5 ; carte 21 à quatre : creux dans la règle depuis la phase 372, bloc en exception, §5) et boss (doc [569](569-boss-a-quatre.md), dans la règle). Le remplissage du tampon compte aussi : Un paquet qui n'y tient pas est perdu, et la partie
  se désynchronise.
