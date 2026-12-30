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

- Les arènes sont chargées, mais les combats de boss n'ont pas été joués.
- Sur i1, la même tournée avait montré les défauts des portes et des textures.
- Sur i3 (tous les correctifs, plus la phase 486) : les quatre arènes, Fonds marins 19 à 21, Temple 9, Vaisseau 15 refaits ; 0 faute.

## 6. Quêtes en strict, 1 joueur + 3 PNJ

@QUETES@
