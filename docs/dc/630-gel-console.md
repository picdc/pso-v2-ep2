# 630 — Gel sur une vraie Dreamcast au chargement de la ville de l'épisode 2 (phase 484)

_2026-12-30. Code : `tools/convert/gj2nj.py`, `tools/convert/alignement.py`, `tools/dc/doors336.py`, `carte299.py`, `zone163.py`,
`zone175.py`, `zone182.py`, `tests/jeu/pilote.py`, `tests/jeu/flycast_strict/`. Tests : `tests/test_alignement484.py`,
`tests/test_doors336.py`. Brouillon : `../scratch/p484/`._

## En bref

- **Cause : des couleurs mal alignées dans nos modèles convertis.** Le SH-4 de la console refuse de lire un mot de 32 bits à une
  adresse qui n'est pas un multiple de 4 : exception, écran figé, le son continue. Flycast ordinaire laisse passer.
- Sur l'image gdi-93, le contrôle a trouvé 7 100 matériaux mal alignés sur 70 733 : toutes les zones Ep2, les arènes, 31 modèles
  d'armes. Il n'ouvrait pas encore les archives GSL. Le disque d'origine n'en a aucun.
- Corrigé dans le convertisseur. Image i2 : **0 sur 75 854, archives comprises.**
- Un Flycast strict reproduit le gel. Il est maintenant le **défaut de tous nos bancs** (décision de l'utilisateur).
- Il a trouvé trois autres défauts, corrigés aussi (§3).
- **Pas encore vérifié sur une vraie console.**

## 1. La faute

- `njCnkSetMaterial` (8C3A4984, lecture en 8C3A49A8), appelée par `njCnkDirectPlist` (8C3CD860), lit la couleur d'un bloc matériau par
  mots de 32 bits. Exception SH-4 0xE0. Adresse lue à la ville Ep2 : 8C7FECFE.
- Une bande de triangles peut avoir un nombre impair de mots de 16 bits. Le bloc suivant tombe alors à un multiple de 2.
- Les fichiers de SEGA mettent un mot nul (0x0000) entre la bande et la suite. Nos convertisseurs ne le faisaient pas.
- Le mot nul va devant la texture ou le matériau, jamais entre la texture et sa bande : le défilement des textures lit la bande juste après.
- `gj2nj.align_list` le met pour tous les outils qui refont une liste (portes 336, carte 299). Tous nos lecteurs sautent ce mot.

Coût : au plus un mot de 2 octets par bloc décalé. Tas mesuré à l'étage 6 de q494 : 124 096 octets, contre 124 480 avant.

## 2. Contrôle d'une image

`python3 -I tools/convert/alignement.py IMAGE.gdi` : lit tous les fichiers, BML, AFS, GSL et PRS compris ; code 1 s'il y a une faute.

La première version n'ouvrait pas les GSL. Elle disait « 0 » sur l'image i1, alors que les deux portes des Fonds marins étaient encore
fausses. C'est la tournée stricte qui l'a montré.

## 3. Les trois autres défauts

- **Portes des Fonds marins** (`doors336.py`) : le drapeau 0x10 (« pas de fils ») manquait sur les feuilles ajoutées. Ninja dessinait
  un objet lu à l'adresse 0, donc la ROM de la console : effet imprévisible.
- **Anneau de soin et piège à mâchoires**, Temple et Vaisseau : leurs textures sont des fichiers à part
  (`fe_obj_kaifuku_moto.pvm`, `fs_obj_o_torabasami.pvm`), que nos archives n'avaient pas. Adresse de texture nulle. Ajoutés, ainsi que
  dans les fichiers de la Jungle, où la faute n'a pas été observée.
- **PNJ de quête hors de la ville** (`ext/npc280`, type 0x33 ; `ext/npc448`, type 0xFD) : en ville, le jeu branche les animations des
  PNJ par une entrée à part de sa table de ressources (`npc_male_motion_data_bind` 8C11FAC4, `npc_female_motion_data_bind` 8C124284).
  Nos modules ne l'appelaient pas : table lue à l'adresse 0, puis exception 0xE0 dans `TObjMotion_resolve_motion` (q207, étage 7, en
  strict). Vu pour 0x33 ; trouvé à la lecture pour 0xFD.

## 4. Le Flycast strict

Construction, options et limites : `tests/jeu/flycast_strict/README.md`.

- Mémoire : mêmes tailles qu'en mode normal, celles de la console (RAM 16 Mo, VRAM 8 Mo, son 2 Mo).
- Minutage : le coût des défauts de cache est compté, pas le temps de dessin.
- **Notre « TA » est un remplissage** de la zone de polygones (doc 436), pas un temps : le mode strict ne le change pas et ne voit pas un
  débordement. La sonde reste nécessaire.
- Lua lit et écrit en accord avec les caches émulés ; sinon un banc lirait une valeur périmée.
- Accès hors de la RAM faits par le jeu d'origine, donc non comptés : écriture en 0 (`njMemCopy` 8C3958E8), police de la ROM (8C05F5xx),
  ROM en A00007C0, modem.

## 5. Tournée stricte sur i2

Joueur posé près des objets de chaque carte (12 places au plus), une variante par étage en Ep1. **74 passages, 0 faute.**

| | Normal | Ultimate |
|---|---:|---:|
| Ep2 : les 23 cartes et arènes | 23 | 23 |
| Ep1 : étages 1 à 14 | 14 | 14 |

- Les arènes sont chargées, mais les combats de boss n'ont pas été joués dans cette tournée (Ep1 : §7).
- Sur i1, la même tournée avait montré les défauts des portes et des textures.
- Sur i3 (tous les correctifs, plus la phase 486) : les quatre arènes, Fonds marins 19 à 21, Temple 9, Vaisseau 15 refaits ; 0 faute.

## 6. Quêtes en strict, 1 joueur + 3 PNJ

0 faute (sauf q207 sur i2, qui a montré le défaut des PNJ) et 0 refus de mémoire partout. Le normal est mesuré sur gdi-93 ou i3 ;
q211, q235, q494 et q497 sont refaites sur i4, en strict et en normal, avec la sonde corrigée.

| Quête | Lieu | Image | Tas au plus bas, strict / normal | TA au plus, strict / normal |
|---|---|---|---|---|
| q494 | Jungle 2, Fonds marins 19 | i4 | 124 096 / 124 096 | 0,718 / 0,689 |
| q207 | Jungle Est, Labo, Côte (étages 7, 8, 9) | i3 | 143 040 / 143 040 | non mesuré |
| q211 | Jungle Est, Labo | i4 | 155 488 / 155 488 | 0,734 / 0,622 |
| q235 | Fonds marins, étages 10 et 11 | i4 | 222 464 / 222 464 | 0,666 / 0,689 |
| q497 | Jungle, Fonds marins bas | i4 | 401 280 / 401 280 | 0,619 / 0,629 |
| q435 | Gal Gryphon | i3 | 325 280 / 325 280 | 0,693 / 0,57 à 0,672 |
| q430 | Gol Dragon | i3 | 1 127 264 / 1 127 264 | 0,518 / 0,471 |
| q232 | Côte de nuit, voiles F8F3 | i3 | 485 952 / 485 952 | 0,428 / 0,448 ; ville avec voile 0,724 / 0,747 |

- TA au plus haut par étage, sur i4 (1 joueur + 3 PNJ, limite 0,9) :

| Quête | Étage | Strict | Normal |
|---|---|---|---|
| q211 | 7 | 0,734 | 0,555 |
| q211 | 8 | 0,639 | 0,622 |
| q235 | 10 | 0,652 | 0,689 |
| q235 | 11 | 0,666 | 0,639 |
| q494 | 6 | 0,718 | 0,689 |
| q494 | 10 | 0,601 | 0,644 |
| q497 | 5 | 0,618 | 0,599 |
| q497 | 11 | 0,619 | 0,629 |

- Plus grand bloc libre au plus bas, sur i4 : q494 124 064, q211 155 456, q235 222 464, q497 401 248. Mêmes valeurs en strict et en normal.
- Seuls ces étages sont remesurés. Une partie des monstres est restée en vie : le pire moment de l'étage a pu être manqué.
- L'ancienne sonde relisait la liste translucide à travers le cache, avec des lignes de l'image d'avant. Corrigé (`purger` dans
  `sonde_ta/`) : à l'étage 16 de q232, 0,562 est devenu 0,428. Plus aucune valeur du tableau ne vient d'elle pour ces quatre quêtes.
- Le TA change d'un passage à l'autre, en normal aussi (q435). Un écart de 0,1 entre deux passages ne prouve rien.
  Sur i4, le plus grand écart est à l'étage 7 de q211 : 0,18.
- L'étage 16 est la Côte de nuit dans q232, et Gol Dragon dans q430 : regarder la variante, pas l'étage.
- Quêtes servies refaites pour i2 et i3 : identiques à l'octet à celles de gdi-93. Celles d'i4 (`scratch/p484/servies4`) changent pour
  d'autres quêtes, mais pas pour q211, q235, q494 et q497.

## 7. Essais complémentaires en strict (2026-12-30)

**Boss de l'épisode 1, sur i3.** Dragon, De Rol Le, Vol Opt et Dark Falz, de l'intro au drapeau de victoire. 0 faute.
- Seul, hors ligne, Normal et Ultimate (`tests/jeu/boss.py`).
- Avec 3 PNJ, Hard, sur un serveur local (`$npc` en a besoin) : les trois PNJ sont encore là après chaque boss.
- Ce ne sont pas des combats aux dégâts réels : le banc baisse les points de vie. Les phases et la mort sont jouées par le jeu.

**VRAM des textures libre, au plus bas** (listes de Kamui, comme `kmiFBgetfreemem` ; 15 relevés par carte, un joueur, sans combat).
Comparaison avec i1, qui n'a pas les deux textures ajoutées (mesurée en Flycast normal) :

| | i3, Normal | i3, Ultimate | Écart avec i1 |
|---|---:|---:|---:|
| Temple, étage 1 | 954 304 | 911 296 | -20 480 |
| Temple, étage 2 | 935 360 | **892 352** | -20 480 |
| Vaisseau, étage 3 | 1 206 432 | 1 217 376 | -22 528 |
| Vaisseau, étage 4 | 1 195 936 | 1 206 880 | -22 528 |

**Serveur newserv « release »** (binaire ea16a7ec3, données servies de la 483), deux consoles. 0 faute, 0 « Ignored error ».
- Réglages : ceux de `config.example.json`, avec les deux adresses remplies. Sans elles, le DNS du serveur donne 255.255.255.255 aux
  consoles du réseau local et 0.0.0.0 aux autres. L'image Docker les prend maintenant dans `NEWSERV_LOCAL_ADDRESS` et
  `NEWSERV_EXTERNAL_ADDRESS` (6d5398796). Écart du banc : console interactive de newserv ouverte.
- Rang S : noms affichés au client et au serveur ; dépôt, reprise, sauvegarde, retour. Seules lectures près de l'adresse 0 : 8C170E16 et
  8C170E38, quand le banc appelle F862 hors quête, sans registres. Ce n'est pas un cas du jeu.
- Chaîne q9421 → q9422, puis reconnexion : « Auto-load: 1 quest flags added ». À deux, une quête que B n'a pas ouverte est cachée.
  Fait sur l'image de la 483 (`p483/gdi5`), car i3 n'a pas `ext/progress483`.
- q494 à deux sur i3, étages 6 et 10 : récompense et fin ; tas au plus bas 126 592, 0 refus.

## 8. Tournée complète sur i5, avec combats (2026-12-30)

Image de jeu `scratch/p488/i5`. Banc : `tests/jeu/tournee.py`, Flycast strict. À chaque étage hors arènes : 12 points de la carte ou plus,
une dizaine de monstres tués, 8 caisses frappées, un objet ramassé si le sac a de la place. Les arènes sont chargées, sans combat.

**236 passages : 0 faute, 0 refus de mémoire, 0 erreur du serveur, 0 panne.**

| | Seul, hors ligne | 1 joueur + 3 PNJ, serveur local |
|---|---|---|
| Ep1 Normal | étages 1 à 14, variante 0 | étages 1 à 14, variante 1 |
| Ep1 Hard | étages 1 à 14, variante 1 | étages 1 à 14, variante 2 |
| Ep1 Very Hard | étages 1 à 14, variante 2 | étages 1 à 14, variante 0 |
| Ep1 Ultimate | étages 1 à 14, variante 0 ; étages 3 à 10, variante 2 | étages 1 à 14, variante 1 |
| Ep2 Normal et Ultimate | les 23 cartes et arènes | tous les étages sauf le 17 ; cartes tirées par le serveur |

La variante vaut pour les étages 3 à 10 ; les autres étages sont en variante 0.

Mémoire au plus bas (limites : tas 65 536, plus grand bloc 32 768). Le creux vient presque toujours du chargement :

| Étage | Tas | Plus grand bloc |
|---|---:|---:|
| Ep2 étage 11, carte 21, hors ligne | **136 064** | **122 592** |
| Ep2 étage 11, carte 21, 3 PNJ | 152 032 | 152 032 |
| Ep2 étage 11, carte 22, hors ligne | 218 784 | 205 312 |
| Ep2 étage 10, carte 19, hors ligne | 252 992 | 239 488 |
| Ep1 étage 5, variante 0, hors ligne | 274 496 | 265 856 |

- Tournée principale : 196 passages, 1 659 monstres tués, 5 au moins par étage hors arènes.
- **Caisses.** Le premier compteur du banc était faux : 314 cassées sur 1 165 frappées, et aucune sur 22 passages. Il attendait que l'objet
  disparaisse. Une caisse cassée prend d'abord la marque 0x20 à +4 et peut rester un moment en mémoire. Le banc frappait aussi d'un seul
  côté, et un joueur paralysé (Ruines) ne peut pas attaquer. Corrigé.
- Les 22 passages sont refaits, pour les caisses seulement : 8 sur 8 pour 21 d'entre eux, 7 sur 8 pour l'étage 9 (Ep1 Hard, variante 1).
  Avec les PNJ en Ep2, la carte est retirée au sort : l'étage est refait, pas toujours la même carte.
- 16 passages de plus en Ep2 avec 3 PNJ, pour les cartes pas encore sorties : 9, 12 et 16 sont venues. La carte 1 n'est jamais sortie.
- Photos : une par étage, utiles pour les arènes. Ailleurs, la caméra est souvent dans un mur, car le banc pose le joueur : elles ne prouvent rien
  sur l'affichage.
- Les points de vie des joueurs sont remplis à chaque image et les chances de butin forcées : ce n'est pas une mesure d'équilibrage.

## 9. Pas fait

- L'essai sur la vraie console.
- Aucun combat de boss dans cette tournée. Ceux de l'épisode 2 en strict : docs 634 et 635.
- La tournée sur i6 (i5 plus la phase 489, qui ne change que la scène de mort d'Olga Flow).
- Avec 3 PNJ : la carte 1 de l'épisode 2 (étage 8) et l'étage 17. Les deux sont passés hors ligne.
- Épisode 1 : toutes les variantes dans toutes les difficultés, et les autres placements de monstres (deuxième chiffre de la variante).
- Le TA et la VRAM pendant cette tournée.
