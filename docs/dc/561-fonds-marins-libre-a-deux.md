# 561 — Les Fonds marins en jeu libre, à deux (phase 363)

_2026-12-26. Étape 4 du doc [544](544-ep2-plusieurs-humains.md), même essai que le doc [558](558-vaisseau-libre-a-deux.md).
**Extension : 0 octet, il reste 25 792 octets. 17 mots du jeu changés** (`ext/zone190/core.json`). Aucun fichier de disque._

## 1. Résultat

| Étage | Carte | Attaque | Monstres vaincus, A et B | Écarts |
|---|---|---|---|---|
| 10 | | 6000 | 77 sur 77 | aucun |
| 11 | 21 (`map_seabed02_00`) | 6000 | 78 sur 78 | aucun |
| 11 | 21 | 1300 | 78 sur 78, deux essais | aucun |
| 11 | 22 (`map_seabed02_01`) | 6000 | 85 sur 85, deux essais, plus 2 qui ne sortent jamais (§6) | aucun |
| 11 | 22 | 1300 | 85 sur 85, plus les mêmes 2 | aucun |

Aucune « Ignored error » au serveur. Les essais de l'étage 11 à 1300 sont faits sur l'image finale. Les deux défauts corrigés ici ne sont pas propres aux
Fonds marins : la carte 21 est seulement celle qui laisse le moins de mémoire.

## 2. Enfants du Sinow Zoa (C3) : rien à corriger

Le client ne réserve aucun enfant au Sinow Zoa. Le serveur non plus, avec nos fichiers de placement. Les identifiants sont les mêmes partout.

## 3. Un joueur arrivait, l'autre console plantait

Vu trois fois sur quatre sur la carte 21. C'est un défaut du jeu d'origine, dans l'envoi des objets au sol (`send_item_states_6x6D`, 8C01AC30).

- La fonction réserve trois blocs : 32, 32 et 29 Ko. Si le tas refuse le deuxième, elle copie quand même, avec une taille jamais calculée.
- La mémoire est écrasée à partir du premier bloc. Une copie prise au plantage le montre.

**Correction (13 mots)** : les objets sont préparés dans le bloc d'envoi lui-même. Il reste deux blocs, 32 et 29 Ko. Si le tas refuse, rien n'est envoyé et le jeu
continue. `tests/test_arrivee363.py` joue les vraies fonctions sous qemu : les objets sont relus à l'identique (de 0 à 750, la limite du jeu), et rien
n'est envoyé si le tas est plein.

## 4. En ligne, 128 Ko de moins

La carte 21 laisse 125 Ko hors ligne, mais le tas tombait à 24 Ko en ligne, et le modèle de l'arrivant était refusé.

- La seule différence est `demo_record_buffer` (8C09CE50) : 128 Ko, réservés à la connexion. La phase 197 l'avait retiré hors ligne.
- Il sert en ligne : il garde les paquets reçus pendant un chargement, puis les rejoue. On ne peut pas l'enlever.

**Correction (4 mots)** : 56 Ko au lieu de 128 (8C09CE88, 8C09CEDC, 8C09CF24, 8C09CF7C). Le réserver à la demande est écarté : sur un tas morcelé, il pourrait être refusé.
Depuis la phase 372 : 40 Ko (doc [577](577-tampon-40-ko.md)).

## 5. Mesures sur l'image finale

Creux du tas de A pendant que B arrive (règle du doc [542](542-charge-memoire.md) : creux de 65 536, bloc de 32 768) :

| Carte 11 | Ce que fait A | Refus | Creux | Plus grand bloc | Tampon de B |
|---|---|---:|---:|---:|---:|
| 21 | cherche des monstres, 4 objets au sol | 0 | 71 360 | 68 992 | 14 748 |
| 21 | **se bat : 21 coups, 18 objets au sol** | 0 | **70 816** | 68 224 | 15 176 |
| 22 | cherche des monstres, 7 objets au sol | 0 | 153 280 | 147 040 | 15 224 |

- **Tampon** : 15 620 octets au plus sur toutes les arrivées mesurées, sur 57 344. Il reste 41 Ko. Au changement d'étage : 444 octets au plus.
- Le combat ajoute peu : l'essentiel est l'état de la partie, envoyé une fois.
- **Marge du creux** : 5 280 octets au-dessus de la règle. C'est juste. 64 Ko de tampon serait passé dessous.

Banc 343 (hors ligne, quatre personnages, équipe la plus lourde) sur la même image :

| Étage | Refus | Creux | Plus grand bloc | TA au plus |
|---|---:|---:|---:|---:|
| Fonds marins, 11, carte 21 | 0 | 110 272 | 105 504 | 0,729 ; 0,809 pendant un trajet |
| Jungle Est, 7, carte 4 | 0 | 338 208 | 301 600 | 0,607 ; 0,611 pendant un trajet |

## 6. Des monstres que le jeu ne fait jamais sortir

Leur vague n'est dans aucun événement, ou rien n'appelle son événement. Lu dans les fichiers hors ligne du GameCube (`_off`), ceux de notre image :

| Fichier | Zone | Monstres | Cause |
|---|---|---:|---|
| `map_jungle01_02_off` | CCA | 3 sur 18 | événements 0x35 et 0x213 : personne n'appelle le premier |
| `map_jungle04_01_01_off` | Montagne | 4 sur 67 | vague sans événement |
| `map_jungle05_00_off` | Côte | 2 sur 57 | événement 0x2C8 jamais appelé |
| `map_jungle05_01_off` | Côte | 2 sur 60 | vague sans événement |
| `map_seabed02_01_00_off` | Fonds marins, bas | 2 sur 87 | salle 71 vague 2, et salle 263 |

Oubli du jeu d'origine, à un joueur comme à plusieurs. **On ne corrige pas.** Le banc les reconnaît (`temple359.sans_vague`) et les retire du total ;
un monstre vu vivant y revient. `map_jungle05_00_off` est lue dans le fichier seulement, pas jouée ici.

## 7. Pas vérifié

- **q494 en ligne** : environ 47 Ko de creux, par calcul. À mesurer avant de l'ouvrir à plusieurs (doc 542 §6).
- **Trois et quatre joueurs** : creux et tampon à remesurer. La règle hors ligne ne voit pas ce tampon. Un paquet qui n'y tient pas est perdu.
- L'étage 10 à attaque 1300 ; modem et console réels ; un chargement très long (lecteur de disque lent), qui remplirait plus le tampon.
