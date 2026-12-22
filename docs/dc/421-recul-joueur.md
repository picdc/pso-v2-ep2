# 421 — Règle 5 : recul du joueur touché (phase 301)

_2026-12-22. Suite de l'étude 420. Validée par la coordination : règle 5 du bloc (doc 370), active par défaut,
indépendante de `--equilibrage`. Module : `ext/regles301/`. Test : `tests/test_regles301.py`. Brouillon :
`../scratch/p301/` (`releves/`, `bilan.py`, `mes.sh`, `ETAT.md`)._

## En bref

| Question | Réponse |
|---|---|
| Écarts DC corrigés | la vitesse de recul n'est jamais appliquée ; la division par deux met à 0 toute composante négative ; tout contact annule le recul |
| Recul par coup | **9,9 unités, comme sur GC** (0 avant) ; vu avec le Booma et le Savage Wolf |
| Cadence du Booma, Ultimate | règle coupée 42 trames ; **règle 5 : 53** ; GC 102 (même départ) |
| Pourquoi pas 100 ? | **seconde cause**, hors de la règle 5 : l'invincibilité après un coup dure 30 trames sur DC en Ultimate, 60 sur GC hors ligne (§4) |
| Avec 60 trames (essai en mémoire) | **103** : la cadence du GC |
| Traversée d'obstacle | non : 14 coups de suite contre un obstacle, position fixe |
| En ligne | pas essayé (`docs/TODO-essais.md`) |

## 1. Code DC et GC

| Étape | GC | Ver.2 | Règle 5 |
|---|---|---|---|
| Vitesse / 2 | 801B646C : 0 si \|v\| < 1e-05 | 8C0259F8 : 0 si v < 1e-07 (**négatif perdu**) | `ext301_halve` : comme le GC |
| Objet proche | 801B6298 : bloque si (point visé − centre de la sphère touchée) · v < 0, en XZ | dans 8C025C50 : bloque à tout contact (8C052F94) | copie de 8C052F94, même test que le GC |
| Passage | 801B6360 : sol, mur, drapeaux, zone | 8C025C50 : idem | copie de 8C025C50 |
| Déplacement | 800105C8 : position += vitesse | aucun | `ext301_move` |

Sortie de 8C052F94 : 0 ou 1 seulement. Mais `collision_sphere_list_test` (8C052AAC), qu'elle appelle, rend la **sphère
touchée** ; elle jette ce résultat. La copie le garde : centre en +0x1C, drapeaux en +0x18. Une sphère au drapeau 0x200 ne
bloque pas (0x100 sur GC : à partir du bit 3, les drapeaux du GC sont ceux du DC décalés d'un bit ; vu en comparant 8C0530AC et
80155DA0, 8C0531B4 et son équivalent).

Un premier jet jugeait le sens avec la position du monstre. Il bloquait le recul entre deux Booma. Le relevé GC montre que le
joueur, lui aussi encadré (x 424 et 456), recule quand même.

## 2. Mots du jeu modifiés

Réserves de constantes des deux mises à jour (mots, `expect` vérifié) :

| Mot | Avant | Après |
|---|---|---|
| 8C1EEB78, 8C1EF0C0 | 8C0259F8 | `ext301_halve` |
| 8C1EEB80, 8C1EF0C8 | 8C025C50 | `ext301_displace_with_collision` |

Les autres appelants de 8C0259F8 et 8C025C50 ne changent pas (marche et course réseau 8C1EA168, 8C1EA974).
Extension : `regles301.cpp 312+0+0` octets (code + données + bss), plus les deux copies recompilées.
Règle coupée (`--regle-off 5` ou octet 8C2B7D45 à 0) : fonctions d'origine ; vu au banc (recul 0, 42 trames).

## 3. Banc (Forêt 1, Ultimate, variante 0,2 ; fiche Tali du GC)

| Relevé | Trames | Coups | Pour 1 000 | Écart médian | Recul par coup |
|---|---:|---:|---:|---:|---|
| GC `booma-gc` (doc 420) | 1 801 | 13 | 7,2 | 100,5 | 9,9 (9 coups), puis 5 et 0 |
| **GC `est-gc`**, même départ que `est` | 900 | 8 | 8,9 | 102 | 9,8 à 9,9 |
| DC `est-off`, règle coupée | 900 | 19 | 21,1 | 42 | 0 |
| DC `est-r5`, **règle 5** | 1 200 | 15 | 12,5 | 53 | 9,6 à 9,9 (11 coups), puis 0 (4) |
| DC `est`, règle 5 + 60 trames | 1 200 | 10 | 8,3 | 103 | 9,7 à 9,9 |
| DC `nord`, règle 5 + 60 trames | 1 200 | 13 | 10,8 | 86 | 9,9 (7 coups), puis 0 (6) |
| DC `booma-exact`, règle 5, départ du GC | 1 800 | 37 | 20,6 | 44,5 | 9,9 (2), puis 0 : joueur encadré |

- Les relevés `est` partent tous du même point (500, 3, −540), hors de l'encadrement, sur GC comme sur DC.
- Même unité de temps des deux côtés : le Booma poursuit à 1,2 unité par trame sur GC et sur DC.
- **Unité de temps** : voir « Pas par seconde » ci-dessous. Les cadences sont en pas du jeu.
- « + 60 trames » : mot 8C1EEAC8 = E13C écrit en mémoire (`mov #30` → `#60`). **Pas dans l'image.**
- Un joueur encadré par deux Booma reste bloqué : le recul de l'un pousse vers l'autre. Le GC a aussi deux coups à 0.
- **Obstacle** (`long`, 3 000 trames) : 16 coups font reculer le joueur jusqu'en (549,3 ; −410,6), puis 14 coups le
  poussent contre un obstacle : position fixe, hauteur fixe. Nature de l'obstacle (mur ou zone de maintien) : pas vue.
- **Savage Wolf** (capteur 22, joueur en −291, 17, −340 ; 1 200 trames) : 9,9 par coup avec la règle (2 coups), 0 sans
  (1 coup). Trop peu de coups pour une cadence.

### Pas par seconde

**Notre disque GC est européen : PAL, 50 Hz, 25 pas par seconde. Le DC fait 30 pas par seconde (60 Hz).** Les comparaisons du banc en
pas restent justes. Une comparaison en secondes doit en tenir compte.

**Le banc GC tourne aujourd'hui en 50 Hz. Le disque européen a aussi un mode 60 Hz**, qui permet de comparer en secondes.
- Le choisir : tenir **B** au démarrage, jusqu'à la question « Would you like to display in 60 », puis **A** sur YES. Le mode
  vidéo courant (pointeur en 805D3964) passe de 804808C0 (PAL) à 804F5ED0 (EURGB60).
- Le jeu pose aussi la question si l'option 60 Hz de la console est active (lu dans le code, pas essayé).
- Outil : `tests/jeu/pas301.py --cote gc --hz60` (fonction `gc_60hz`). Les autres scripts du banc ne l'utilisent pas encore.
- Mesuré au vaisseau dans ce mode : 265 pas / 530 images, 283 / 566. Toujours un pas toutes les deux images, donc 30 pas par
  seconde à 60 Hz. La fréquence vient du mode vidéo : la machine était trop chargée pour la contrôler à l'horloge murale.

Mesure demandée par l'utilisateur (2026-12-22). Outil : `tests/jeu/pas301.py`. Pas : compteur de la boucle principale (DC 8C428D44, GC
805D15E4). Horloge : images vidéo de l'émulateur (DC : rappel vblank de Flycast ; GC : compteur du gestionnaire VI, 805D33D0).

| Scène | DC : pas / images | GC : pas / images |
|---|---:|---:|
| Vaisseau (2 mesures) | 600 / 1 200, 600 / 1 200 | 500 / 1 000, 414 / 828 |
| Forêt 1 | 600 / 1 200, 600 / 1 200 | 216 / 432, 162 / 324 |
| Forêt 1, 2 Booma | 600 / 1 200, 600 / 1 200 | 193 / 386, 211 / 422 |

- **Un pas toutes les deux images**, des deux côtés, dans les trois scènes. DC : l'écart entre deux pas vaut toujours 2 images,
  aucun saut.
- **DC : 60 Hz, 30 pas par seconde.** Horloge interne émulée (RTC AICA) : 30 s, 1 799 images, 900 pas.
- **GC : 50 Hz, 25 pas par seconde.** Notre disque est l'européen (GPOP8P) : mode TV lu en 800000CC = 1 (PAL), mode vidéo du
  jeu en 804808C0 = PAL ; 49,5 images par seconde murales au vaisseau, première mesure, vitesse limitée à 100 %.
- Vitesse réelle des émulateurs : la machine était chargée. Flycast tournait à 30 à 42 images par seconde murales, Dolphin à 16
  à 49,5. Le rapport pas / images n'en dépend pas ; les secondes ci-dessus viennent du RTC (DC) et du mode vidéo (GC).
- Limite : un émulateur ne reproduit pas forcément les ralentissements d'une console en scène chargée. Pas vu sur console.

Les constantes du GC européen ne compensent pas les 50 Hz : le Booma avance de 1,2 par pas sur les deux jeux, l'attente est de 15
pas, l'invincibilité de 60. En 50 Hz, le jeu est donc plus lent de 1/6 en temps réel. En 60 Hz, il va à la vitesse du DC.

| Durée | Pas | DC (30/s) | GC en 50 Hz (25/s) | GC en 60 Hz (30/s) |
|---|---:|---:|---:|---:|
| Entre deux coups de Booma, DC d'origine | 42 | 1,4 s | — | — |
| Règle 5 seule | 53 | 1,8 s | — | — |
| Règle 5 et 60 pas d'invincibilité | 103 | 3,4 s | — | — |
| GC | 102 | — | 4,1 s | 3,4 s |
| Invincibilité DC, Ultimate | 30 | 1,0 s | — | — |
| Invincibilité GC hors ligne | 60 | 2,0 s | 2,4 s | 2,0 s |

## 4. Seconde cause : invincibilité après un coup (codée en phase 303, doc 423)

À l'entrée du coup léger, un compteur rend le joueur intouchable (DC +0x5C8, 8C1EEA7C ; GC +0x644, 801CB580).

| Durée en trames | Normal | Hard | Very Hard | Ultimate |
|---|---:|---:|---:|---:|
| DC, hors bataille | 60 | 60 | 60 | **30** |
| GC hors ligne (804490B4) | 60 | 60 | 60 | **60** |
| GC en ligne (804490D4) | 60 | 60 | 30 | 1 |
| GC, PNJ alliés (804490C4, 804490E4) | 120 | 150 | 180 | 210 |

En bataille : 30 des deux côtés. Le cycle d'attaque du Booma dure 45 trames : avec 30, chaque attaque touche ; avec 60, une
sur deux est ignorée. C'est ce que montre le GC (attaques sans effet 45 à 53 trames après un coup ; jamais moins de 64 entre
deux coups). Après une chute ou un relevé : 60 sur DC ; tables GC 804490F4 (hors ligne 60 partout) et 80449114 (en ligne
60, 60, 60, 30). Séquence 0xF = jeu **en ligne** sur GC (0x10 sur DC).

Le doc 420 donnait le recul comme seule cause : c'est incomplet.

## 5. Raison réseau ?

Rien vu dans le code qui justifie l'absence du recul. Les phases 0xD et 0xE tournent sur chaque client, pour le joueur
local et pour les copies des autres (6x4B). La position repart par les commandes ordinaires (6x3E, 6x3F, 6x40, 6x42).
À contrôler avec deux clients.

## 6. Reste

En ligne et coup fort : vus en phase 304 (doc 424). Liste : `docs/TODO-essais.md`.
