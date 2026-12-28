# 608 — Fonds marins bas, carte _02, et quêtes q497 à q500 (phase 381)

_2026-12-28. Suite des docs [499](499-seabed-02.md) (carte haute _02) et [596](596-quetes-d.md) (lot 5). Outils : `zone249.py`,
`quest452.py`. Banc : `tests/jeu/quatre381.py`. Tests : `tests/test_zone381.py`, `tests/test_zone167.py`. Les fichiers de quête restent hors dépôt._

## 1. En bref

- La carte GC `map_seabed02_02` est dans l'image : variante **29** de la zone 0x12.
- Les quatre « Maximum Attack 4th Stage » (q497 à q500) sont servies.
- **Défaut corrigé en route** (§4) : Gibbles, Mericarol et Gi Gue n'apparaissaient pas hors de leur carte du jeu libre. Il touchait aussi
  q434, q502, q494 et q222.
- Extension : +544 octets chargés, +192 de bss. `/PSO/EP2` : 446 fichiers.

## 2. La carte

| Fichier | `_02` | `_00` |
|---|---:|---:|
| C.REL | 512 768 | 765 632 |
| N.REL | 613 440 | |
| D.REL | 428 960 | |
| R.REL | 15 968 | |

- Les quatre gros fichiers font 318 Ko de moins que ceux de `_00`.
- Mêmes ressources que les variantes 21 et 22, **plus Deldepth** : ces quêtes en placent 12, 25 et 10 par étage. Les règles des cartes 21
  et 22 ne changent pas (`zone219.enemy_skip`, test).
- Objet 0x12 (`TObjQuestCol`, sphère qui lance une étiquette) : même classe au DC. Gardé si son étiquette est dans la quête. Au Labo de
  q500, il ouvre le choix de l'étage.
- Table des fichiers : 464 places (448 avant), alerte à 456. Le dossier du disque reste à 12 secteurs. Le jeu lui-même compte 446 (quatre
  consoles).

## 3. Les quêtes

| Quête | Étages | Monstres | Compte demandé |
|---|---|---:|---:|
| q497 | 5, 11 | 440 | 440 |
| q498 | 5, 11 | 490 | 490 |
| q499 | 5, 11, 17 | 484 | 484 |
| q500 | 3, 4, 5, 9, 10, 11, 17 | 1 414 | 900 |

- **Départ** : le terminal du premier étage (étiquette 15). Chacun répond « Yes », puis « Mission Start », et 30 minutes au chrono.
- **Réussite** : le terminal de la fin (étiquette 17 à q497 et q498, 30 à q499 et q500) pose r254.
- **Compte** : vaincre tous les monstres donne « Terminated all enemies! ». Ce n'est pas la condition de fin.
- `quest452.check_goal` : si le `.dat` servi a moins de monstres que le script n'en compte, q497 à q500 sont refusées ; les autres quêtes
  donnent une alerte.
- Pas joignables en cours, comme au GC : tous entrent avant le départ.

## 4. Des monstres qui n'apparaissaient jamais

- Vu à deux dans q497 : 433 vaincus sur 440. Manquaient les 6 Gibbles et le Mericarol de l'étage 5. À q498 : les 8 Mericarol.
- Cause (`ext/zone167`) : modèles du Gibbles chargés à la Montagne seulement, du Mericarol à la Jungle Est, du Gi Gue à la Côte. Sans
  modèle, la création rend 0 sans rien dire, et la vague suivante sort quand même.
- Remède : **en quête de l'épisode 2**, charger aussi l'espèce si un placement de l'étage l'emploie (lecture de `ext197_keep`). 192 octets.
  Jeu libre et fichiers de quête inchangés (`test_zone167.test_quete`). La Tour a sa propre liste.

| Quête | Étage | Monstres rendus |
|---|---:|---:|
| q497 | 5 | 7 |
| q498 | 5 | 8 |
| q499 | 5 | 15 |
| q500 | 3, 4, 5 | 7, 8, 15 |
| q434 | 5 | 11 |
| q502 | 5 | 27 |
| q494 | 6 | 15 |
| q222 | 5 | 1 |

## 5. Mesures

Règle des quêtes (utilisateur, relayée par la coordination le 2026-12-28) : elle doit tenir avec **un joueur et 3 PNJ** ; à quatre joueurs,
la mesure est indicative. Creux du tas ≥ 65 536, 0 refus, TA ≤ 0,9.

Sans la mention « mission lancée », la mesure date d'avant le §7 : monstres et PNJ présents, mais terminal du départ pas employé.

| Quête, étages | Équipe | Creux du tas | Plus grand bloc | Refus | TA au plus |
|---|---|---:|---:|---:|---:|
| q497, 5 et 11 | 1 + 3 PNJ | 402 688 | 402 656 | 0 | 0,55 |
| q498, 5 et 11 | 1 + 3 PNJ | 403 744 | 403 712 | 0 | |
| q499, 11 et 17 | 1 + 3 PNJ | 403 328 | 403 296 | 0 | |
| q500, 5, 10 et 11 | 1 + 3 PNJ | 401 344 | 401 312 | 0 | 0,552 (étages 10 et 11) |
| q502, 5, mission lancée | 1 + 3 PNJ | 549 632 | 549 600 | 0 | 0,498 |
| q497, 5 et 11, mission lancée | 1 + 3 PNJ | 403 296 | 403 264 | 0 | 0,553 |
| q494, 6 | 1 + 3 PNJ | 125 984 | 125 952 | 0 | |
| q494, 6 | 4 joueurs | 127 200 | 127 168 | 0 | |
| q497, 5 et 11 | 4 joueurs | 404 864 | 404 864 | 0 | |
| q498, 5 et 11 | 4 joueurs (sans les espèces du §4) | 405 600 | 405 600 | 0 | 0,66 |
| q500, 10 et 11 | 4 joueurs | 403 520 | 403 488 | 0 | |

- À quatre : aller-retour en ville d'un joueur en plein combat, départ du chef, consoles d'accord.
- **q497 en entier à deux** : terminal du départ, 440 sur 440, terminal de la fin, réussite sur les deux consoles en 1 004 s de chrono.
- Image finale (avec la phase 465) : q497 à q500 refaites à un, réussies. Fichiers servis identiques à ceux des mesures ; l'image ne diffère que
  par les deux mots de l'opcode F8EA.
- Parcours et guichet (réussite posée par le banc) : q497 à q500 à un et à deux ; q434, q502, q494 et q222 à un, espèces comprises.

## 6. Ce que le banc a appris

- **Gi Gue** : il vole et sa barrière rend « MISS ». Le banc l'abandonnait après deux coups, et q502 restait à 37 sur 95. Il insiste
  maintenant. Le jeu n'y est pour rien.
- **Mort à la Tour (q499 à quatre)** : le **Megid** de la Del Lily, comme au GC (toutes difficultés, doc 298). Un joueur seul, au même
  endroit : résistance 100, vivant après 2 400 images à 60, 90 et 120 unités ; résistance 0, mort en une image, 3 143 PV perdus, la même
  perte qu'à quatre. Le banc ne tient la résistance que pendant ses coups. Le moment exact où elle manque à quatre n'est pas prouvé.

## 7. Départ bloqué avec des PNJ

**Défaut** : avec 3 PNJ recrutés, q497 restait au terminal du départ (« Verifying situation... Please wait »). Le script attend chaque joueur
présent (F928 au GC, F8C3 chez nous), et F8C3 comptait les PNJ, qui ne répondent jamais. F809, fonction d'origine, les compte aussi. Vu en jeu
sur q497. D'après leur script, la même attente existe dans 20 autres quêtes servies.

**Un PNJ recruté et un PNJ de script ont le même type.** Les opcodes 60, 66, 7C et 7F passent par 6x69, comme `$npc` : `player_type` vaut 3 sur
la console qui le mène. Parmi les 24 quêtes qui emploient F8C3, seules q222 et q230 créent ainsi des PNJ ; q201 n'en crée pas. Écarter le
type 3 partout aurait cassé q230 : elle cherche avec F8C3 une place libre pour son compagnon (étiquette 437).

**Correction, limitée aux boucles d'attente**, sans nouvel opcode :
- `quest216.human_waits` reconnaît les attentes (cinq formes, décrites dans le code) ;
- le traducteur y pose la valeur `HUMANS` dans le registre juste avant F8C3, qui compte alors les PNJ pour absents ;
- dans ces boucles, F809 devient la somme des présents. La comparaison n'est pas retirée : dans une des formes, c'est elle qui fait attendre.
Menus, premier joueur, place libre : inchangés, les PNJ y comptent toujours.

| Quêtes | Fichiers | Pourquoi |
|---|---|---|
| q124, q125, q141, q147, q203, q210, q211, q216, q219, q220, q230, q239, q494, q497 à q500, q502 | scripts | attente des présents, avec F809 |
| q201, q222, q237 | scripts | attente des présents, sans F809 |
| q229, q232, q236 | aucun | F8C3 n'y sert pas à attendre |
| q235 | `.dat` | sans rapport : un Deldepth de plus à l'étage 10 (variante 28, dont le modèle est chargé) |

Les 146 autres fichiers servis sont identiques. Sur l'image, les scripts de q201, q216, q222, q239 et q494 changent de la même façon.

**Vu en jeu** (image corrigée) :
- 1 joueur + 3 PNJ : la mission part dans q497 et q502 ; mesures du §5 refaites mission en cours ;
- 2 joueurs, un « Yes » après l'autre : rien ne part après le premier, tout part après le second (q497 et q502).

- quêtes modifiées, parcours à un joueur : q124, q125, q147, q201, q203, q211, q216, q219, q230, q237, q239, q494, q497 à q500 et q502 réussies ;
  q222 aussi, avec le drapeau 0x52 qu'elle exige ; q220 réussie à deux (elle refuse un joueur seul). 0 refus de mémoire.
- q210 : dialogue et cadeau, puis sortie par le script ; le banc la finit en passant les textes et la note donc « ratée », avec l'ancien script
  comme avec le nouveau. q141 : le banc générique la note aussi « ratée » avec les deux scripts (pas de récompense au guichet, doc 605).

**Pas traité** : les F809 employés hors de ces boucles comptent toujours les PNJ. Les autres quêtes n'ont pas été essayées avec des PNJ.

Extension : 454 048 octets chargés, 47 232 de bss, marge 21 984 (phases 446, 466, 467 et 468 comprises). La correction coûte 64 octets. `/PSO/EP2` : 448 fichiers.

**q211** (phase 446, passé à Objets) : son script compte 843 monstres, comme son `.dat` GC ; le nôtre en a 841. Deux Gi Gue de l'étage 6 sont
retirés à la traduction. `check_goal` le signale par une alerte.

## 8. Pas vu

- Console réelle ; sons des trois espèces à la CCA et à la Jungle Nord.
- Vraie fin par les terminaux : q497 seulement. q498 à q500 ont le même mécanisme, lu dans le script.
- q499 et q500 à la Tour à quatre joueurs, jusqu'au bout.
