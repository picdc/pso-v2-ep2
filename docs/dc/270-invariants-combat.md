# 270 — Invariants du combat et des personnages (phase 160, lot 2)

_2026-12-19. Tout est mesuré hors du jeu, sur les vraies fonctions de l'exécutable. Rien n'a tourné en jeu._

## 1. Ce qui est vérifié

34 règles de plus (`tests/invariants_combat.py`). Elles tournent sur l'original et sur toute image donnée à
`run.py --image`, en moins de 6 s sur un cœur. Les extensions du dossier `ext/` les tiennent toutes.

| Règles | Sujet |
|---|---|
| PREC-1 à 3 | chance de toucher : sens, formule, tir à distance, portée et angle |
| DEG-1 à 4, RECUL-1 | dégâts physiques : bornes, refus, critique, formule ; recul |
| ELEM-1 à 3, SOIN-1, MEGID-1 | éléments et résistances, les 24 types d'attaque, gel et choc, Resta, Megid |
| ETAT-1 à 4 | chaque état seul, en suites tirées au hasard, Shifta et les autres, poison |
| SPEC-1 à 3 | les 13 effets d'armes : plafonds, coûts, chances, paquets en ligne et en bataille |
| TECH-1 à 3, PT-2 | 19 techniques × 30 niveaux : table, puissance ; coût en PT et refus de lancer |
| STAT-1 à 3 | plafonds de la fiche et marques, ajouts de stats, stats de combat |
| NIV-3, 4, MORT-1 | montée de niveau et paquet 6x30 ; mort et réanimation |
| COUP-1, PB-1, 2 | liste de cibles d'un coup ; jauge et puissance du Photon Blast |
| ALEA-2 | nombre de tirages au hasard par action |

Deux sortes de règles. Les **propriétés** (DEG-1, PREC-1, TECH-1, ETAT-2…) restent vraies si l'on change l'équilibre du
jeu. Les **formules** (DEG-4, PREC-2, TECH-3…) figent le calcul d'origine : les casser est normal quand c'est voulu, et
cela doit être dit.

## 2. Comment

Deux combattants sont fabriqués en mémoire. Les effets visuels et les sons sont remplacés par des talons, mais leurs
appels, leurs numéros et leur position sont contrôlés. Le générateur `PSOV2Encryption_next` est remplacé par une valeur
choisie : on sait donc exactement où est la limite entre touché et raté, et on compte les tirages. ALEA-2 garde le vrai
générateur. Les niveaux, les techniques lancées et les coups passent par le vrai joueur de `pso-ram.bin`.

## 3. Ce que fait l'original, vu en l'exécutant

Défauts d'origine. Les tests les figent comme exceptions nommées.

- **Quatre techniques sont plus faibles au niveau 16 qu'au 15** (`TTec*_init_params` change de formule, table 8C310708) :
  Foie 460 → 445, RaFoie 568 → 540, RaZonde 720 → 700, Megid 101 → 72. Les trois premières se rattrapent au niveau 17.
  **Megid ne se rattrape jamais** : 100 au niveau 30. Rien de tel en mode bataille.
- **Une cible disparue arrête la liste d'un coup** : `TObjPlayer_process_attack_hits` (8C1EB5B0) ne passe pas à l'entrée
  suivante quand une cible n'est plus valable. Les cibles suivantes ne sont pas touchées.
- **Des PV de fiche négatifs sont marqués mais pas corrigés** par `player_clamp_stats_to_class_max` (8C02C390) : la
  correction à 1 est aussitôt écrasée. Les autres stats sont bien corrigées.
- **La lenteur ne finit jamais sur l'entité 0x1000** : `inflict_slow` (8C046BE8) accepte l'identifiant 0x1000,
  `update_slow` (8C045BA0) le refuse. Aucun cas en jeu n'a été cherché.
- **Cible sans sphères** : `find_hit_sphere` (8C046260) met la portée deux fois au carré. Portée 4 : touche jusqu'à 16.
- **Shifta et les autres** : `receive_attack` teste « identifiant <= 0x1000 et > 0x4000 » avant un envoi. C'est toujours
  faux, cet envoi ne part jamais.
- Un retrait plus grand qu'une jauge de Photon Blast pleine la rend négative (`photon_gauge_subtract`).
- Une résistance de plus de 100 donne des dégâts négatifs, rendus à l'appelant ; les PV ne bougent pas.

Comportements à connaître avant de modifier :

- **Gel, choc et Megid ne sont tirés que chez l'attaquant** (ou chez le joueur touché, pour gel et choc). Chez les autres
  clients, le générateur de la cible n'avance pas. Les générateurs des clients ne sont donc **pas** toujours égaux.
- Un tir (`roll_hit_from_point`) fait un tirage même sur une cible morte ; un coup (`roll_hit`) n'en fait pas.
- Une cible cachée ne fait pas tirer le critique.
- Mourir met le meseta porté à 0 (`player_mark_dead`), après la chute au sol.

## 4. Erreurs dans nos docs

À corriger dans pso-v2-decomp (rien n'y a été changé) :

- Le bit 0x20 de la fiche marque le **meseta**, pas les stats (plan §4, corrigé). Stats : 8 ; niveau : 2 ; expérience : 4.
- `docs/arch/34` §4.5 : en Ultimate, le +30 des effets d'armes va à un **attaquant** androïde, pas contre une machine.
  De même, le vol de PT exclut un attaquant androïde, et se calcule sur les PT max de l'attaquant.
- `docs/arch/34` §8 : « chaque client tire au même flux » est faux pour le gel, le choc et Megid (voir §3).
- `docs/arch/34` §4.2 dit vrai pour `roll_hit` seulement : le tir ne teste pas la mort.

## 5. Force des règles

Mutations vues dans les fonctions citées (`python3 tests/temoins.py -j 1`) :

- PREC-1 19/22, PREC-2 52/60, PREC-3 68/78, DEG-1 66/151, DEG-2 34/152, DEG-3 36/151 ;
- DEG-4 85/151, RECUL-1 28/34, ELEM-1 247/438, ELEM-2 211/438, SOIN-1 35/438, ELEM-3 51/438 ;
- MEGID-1 40/438, ETAT-1 258/404, ETAT-2 229/408, ETAT-3 120/134, ETAT-4 28/97, SPEC-1 168/589 ;
- SPEC-2 221/589, SPEC-3 239/589, TECH-1 184/557, TECH-3 542/557, TECH-2 421/445, PT-2 104/121 ;
- STAT-1 80/81, STAT-2 16/16, STAT-3 42/42, NIV-3 45/52, NIV-4 101/143, MORT-1 29/33 ;
- COUP-1 59/91, PB-1 78/79, PB-2 27/30, ALEA-2 38/173.

Beaucoup de règles citent la même grosse fonction et n'en regardent qu'une part. Le chiffre utile est l'**union** :

| Fonctions | Vues | Mutations |
|---|---|---|
| toucher, portée, dégâts, recul | 291 | 324 |
| `receive_attack` (éléments, soins, Megid) | 381 | 438 |
| `receive_player_attack` (effets d'armes) | 427 | 589 |
| états | 538 | 634 |
| techniques et PT | 1068 | 1123 |
| coups du joueur | 59 | 91 |
| stats, niveaux, mort, Photon Blast | 418 | 476 |
| **total** | **3182** | **3675** |

Les mutations non vues ont été classées à la lecture du désassemblage (toutes celles des deux grosses fonctions, les autres
par sondage). Trois familles :

- sans effet, d'après la lecture : valeur bornée deux fois, test toujours faux, copie jamais relue, zéro de départ aussitôt remplacé ;
- visuel non contrôlé : nombre et vitesse des particules, position de quelques textes ;
- cas non joué : coup spécial porté par un joueur distant hors bataille (en partie), arme en main pendant un coup.

## 6. Pas testé

- Les redéfinitions des ennemis, pièges, caisses et boss (18 pour les dégâts) : seule la version de base l'est.
- Les armes elles-mêmes (`TItemWeapon_apply_hit`, tirs, 151 sous-classes) et leurs bonus : aucun lot ne les couvre encore.
- Les objets de technique en vol, le choix des cibles, la chaîne de Photon Blast (`TPhotonLine_apply_blast_to_targets`).
- Les phases du joueur et l'animation ; la réception des paquets 6x46, 6x47, 6x48 et 6x30.
- La valeur des bonus d'objets au passage de niveau : on vérifie seulement que chaque objet équipé ôte puis remet le sien.
- Deux consoles ensemble : les immunités sont testées d'un seul côté à la fois.
- Des puissances ou des PV au-delà de 32 767 : le jeu passe par des entiers de 16 bits.
