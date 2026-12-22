# 420 — Cadence d'attaque du Booma : recul du joueur (phase 300, étude)

_2026-12-22. Demande de la coordination : un Booma frappe toutes les 45 trames sur DC, 97 sur GC (doc 369 §3). Spec :
`specs/300-cadence-booma/`. Relevés : `tests/jeu/cadence300.py`. Brouillon : `../scratch/p300/` (`releves/`,
`analyse300.py`)._

> **Complété par le doc 421 (§4).** Le recul n'est pas la seule cause : l'invincibilité après un coup dure 30 trames sur DC en
> Ultimate, 60 sur GC hors ligne.

## En bref

| Question | Réponse |
|---|---|
| IA du Booma (phase 5, attaque) | **identique** : coup à l'image 7, puis 15 trames d'attente, des deux côtés |
| Contrôleur d'IA, test de portée, recul calculé | **identiques** : vitesse de recul 20 − stats+0x14 (10 ici), argument 3,0 |
| Lecture GC toutes les 0,25 s | écartée : relevé à la trame du jeu, mêmes intervalles |
| **Cause** | **le joueur DC n'est jamais repoussé par un coup** ; le GC le repousse (≈ 8 unités par coup) |
| Effet | sur GC, le Booma doit rejoindre le joueur (phase 3, poursuite) avant de frapper : un cycle de ≈ 100 trames. Sur DC, il frappe sans bouger : ≈ 42 trames |
| Banc en cause ? | non : même résultat sans aucune écriture du banc (personnage niveau 200, PV d'origine) |
| Portée | règle du joueur, pas du Booma : tout coup qui met le joueur en phase « coup léger » (0xD) ou « coup fort » (0xE) |
| Proposition | porter la règle GC (§4), dans le bloc des règles générales. Pas codée ici |

## 1. Relevés (Forêt 1, Ultimate, variante 0,2, 2 Booma)

`tests/jeu/cadence300.py` note à chaque trame du jeu : PV, position et phase du joueur ; phase et position de chaque
monstre. DC : à chaque trame (Lua). GC : relevé par le relais, avec une pause de 0,1 s (le relais arrête Dolphin pendant
une lecture) ; la trame vient du compteur du jeu, pas de l'horloge.

| Relevé | Trames | Coups | Coups / 1 000 trames | Déplacement max du joueur |
|---|---:|---:|---:|---:|
| GC (Tali, fiche du banc) | 1 801 | 13 | 7,2 | **74,6** |
| DC image gc, fiche Tali recopiée | 1 800 | 40 | 22,2 | **0,4** |
| DC image gc, personnage de la sauvegarde (niv. 200), aucun PV écrit | 599 | 11 | 18,4 | **2,1** |

- **GC** : chaque coup déplace le joueur de 7 à 10 unités. Les phases du Booma alternent 5 (attaque) et 3 (poursuite) :
  `5@129+37 3@169+59 5@230+132 3@364+48 5@414+45 3@460+6 …`. Débuts d'attaque espacés de 53 à 190 trames (médiane ≈ 100).
- **DC** : le Booma entre en phase 5 et n'en sort plus (`3@7+100 5@108+1692`). Un coup toutes les 40 à 47 trames.
- Joueur DC à la position du joueur GC (terrain dégagé) : même résultat. Le rocher derrière le joueur n'y est pour rien.

## 2. Ce qui est identique

| Élément | GC | DC |
|---|---|---|
| Phase 5 du Booma (`TObjEnePackBase`) | 800C53A4 : coup à l'image 7, attente `0xF` | 8C0E4DD8 : idem |
| Fin de l'attente | slot +0x190 vide (80092A44) | rien |
| Coup porté | cible : +0x50 (1,0), +0x58 (1,0), +0x64 (**3,0**) | cible : +0x60 (1,0), +0x68 (1,0), +0x74 (**3,0**, 8C0E4F54) |
| Recul (`apply_knockback`) | 80014094 : vitesse = 20 − stats+0x14 | 8C047DAC : idem |
| Contrôleur d'IA | 800F5EA8 | 8C01312C (même arbre de décision) |

## 3. Ce qui diffère : le joueur touché

Le coup met le joueur en phase 0xD (coup léger) ou 0xE (coup fort). Mise à jour par trame (événement 1) :

| | GC | DC |
|---|---|---|
| Coup léger (0xD) | 801CB524 | 8C1EEB58 |
| Coup fort (0xE) | 801CAFB4 | 8C1EF000 |
| 1. vitesse | divisée par deux (801B646C) | divisée par deux (8C0259F8) |
| 2. objet proche | 801B6298 : vitesse annulée **seulement si le recul va vers** l'objet touché (produit scalaire < 0) | dans le test de passage : **tout** contact annule la vitesse (8C052F94, ennemis et objets à moins de 100) |
| 3. passage | 801B6360 : sol, zone de maintien, collisions | 8C025C50 : idem, plus le test 2 |
| 4. **déplacement** | **position += vitesse** si le passage est libre (800105C8) | **aucun** : le résultat du test est ignoré |

Relevé DC trame par trame (joueur en 438,9 / −553,4) : au coup, la vitesse vaut (−7,2 ; 6,9) ; à la trame suivante, phase
13 (0xD), elle est remise à 0 (au premier coup, x seulement ; ensuite x et z) : test 2, les Booma sont au contact. La
position ne change pas.

Essai en mémoire (Flycast, pas dans l'image) : test 2 sauté (8C025CD6 `bt` → `bra 8C025CF4`). La vitesse décroît alors comme
sur GC (3,27 → 1,63 → 0,82 …), mais x et z ne changent toujours pas : la phase DC n'applique jamais la vitesse (point 4).

Seules les phases debout, marche et course du DC déplacent le joueur (`player_move_with_collision`, 8C025A44).

## 4. Proposition (pas codée)

Règle générale « recul du joueur touché », dans le bloc des règles (numéros 5 à 15, doc 370) : la règle ne dépend pas des
fiches, elle change le combat dans toutes les zones.

- Nouvelles mises à jour des phases 0xD et 0xE (événement 1), dans l'extension, à la place de 8C1EEB58 et 8C1EF000 dans
  leurs gestionnaires (8C1EE7A8, 8C1EEBB8) :
  1. `entity_halve_xz_velocity` (8C0259F8) ;
  2. test d'objet proche directionnel, comme 801B6298 : `entity_spheres_hit_nearby_object_at` (8C052F94), puis vitesse à 0
     seulement si elle pointe vers le point touché ;
  3. test de passage sans le test d'objet proche (8C025C50 à partir de 8C025CF4, ou sa copie dans l'extension) ;
  4. si libre : position += vitesse.
  Le reste de 8C1EF000 (image clé, son) est gardé.
- À vérifier avant de coder : la sortie de 8C052F94 (point touché, drapeau 0x100 du GC) ; les autres appelants de
  8C025C50 (marche et course réseau 8C1EA168, 8C1EA974 : non touchés).
- Contrôle : banc Forêt 1 Ultimate, cadence du Booma et déplacement du joueur égaux au GC ; un Savage Wolf ou un Rag Rappy.
- En ligne : la position du joueur est envoyée aux autres (6x40, 6x42). Un recul local de plus est normal sur GC ; à
  vérifier sur DC.

## 5. Pas vu

- Un autre monstre (Savage Wolf, Rag Rappy) au banc. Le code montre une règle du joueur, commune à tous les coups ; la
  mesure reste à faire, de préférence avec la règle portée.
- Pourquoi le GC fait parfois deux attaques de suite sans poursuite (`5@230+132`) : le joueur reste à portée.
- Le coup fort (0xE) au banc.

## 6. Outils de la phase

- `tests/jeu/cadence300.py` : relevé GC/DC trame par trame. GC : passe par `cote_gc` du banc (même mise en place). DC :
  options `--fiche`, `--pose`, `--pvmax 0`, `--pv 0`, `--soin`, `--essai-mot ADR=VAL` (essai en RAM seulement).
- `tests/jeu/dolphin.py` : écrans :94 à :99 permis si donnés explicitement (session Lieux).
- `tests/jeu/banc_gc_dc.py` : option `--ecran-gc`.
- **Jeu, extension, image : inchangés.**
