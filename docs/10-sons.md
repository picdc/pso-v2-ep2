# 10 — Bruitages : MusyX (GC) → banques MLT (DC) (F8)

_Phase 141, 2026-12-12. Outils dans `tools/convert/` : `aica.py`, `dsp_adpcm.py`, `musyx.py`,
`mlt.py`, `sebank.py`, CLI `cli.py`, test `tests/test_sound.py`. Python 3, sans dépendance.
Écrits d'après les fichiers des deux disques et le C décompilé des deux jeux. Aucun code de
bibliothèque (MusyX, Katana) n'est repris._

**Mesuré** : vérifié par un script sur les fichiers (chiffres rejouables, §7).
**Supposé** : déduit, non vérifié en jeu. Rien n'a encore été écouté ni essayé dans Flycast.

## En bref

1. **DC** : une zone charge **une** banque `SE_*.MLT` entière dans la RAM son (2 Mo). Elle
   contient 6 banques d'effets `SOSB` 0..5. Un son = `(banque << 16) | entrée`.
2. **GC** : `sound.bin` = 38 groupes MusyX (proj, pool, sdir, samp). Le jeu GC garde **les mêmes
   numéros de banque** que le DC (0, 1, 2, 5 communes ; 3 et 4 propres à la zone ; 6 en plus).
3. **Lecteurs et écrivain** : les 18 MLT du disque DC sont relues et réécrites **à l'octet près**.
4. **Décodeurs validés** : 5 sons communs ont une corrélation GC ↔ DC de 0,993 à 1,000 et la même
   durée à 1 ms près. L'encodeur ADPCM AICA redonne les octets du disque (249 échantillons sur 295).
5. **Démonstration** : les 6 sons du Dolmolm/Dolmdarl sont ajoutés à `SE_DUEL01.MLT` (zone 16),
   ids DC `0x30044..0x30049`. Fichier prêt dans le brouillon. Le branchement se fera dans `decomp`.

## 1. Usage

```sh
C="python3 -I tools/convert/cli.py"
$C mlt-list DC/SE_FOREST1.MLT -v              # unités, entrées SOSP (id, format, fréquence, boucle)
$C mlt-wav DC/SE_FOREST1.MLT DOSSIER [--bank 3]
$C musyx-list GC/sound.bin GC/PsoV3.dol       # groupes, jeux de sons, zones
$C musyx-list GC/sound.bin GC/PsoV3.dol --set 16   # effets du jeu 16 : id de jeu -> MusyX -> échantillon
$C musyx-wav GC/sound.bin DOSSIER --sfx 1129,1130
$C se-add DC/SE_DUEL01.MLT GC/sound.bin GC/PsoV3.dol SORTIE/SE_DUEL01.MLT --set 16 \
   --ids 0x4003AD00,0x4003A801,0x4003A802,0x4003B203,0x4003A804,0x4003B205 \
   [--bank 3] [--pitch 0x7800] --json SORTIE/dolmolm.json
python3 -I tools/convert/tests/test_sound.py ../scratch/p141/formats/dc/PSO disc/extract/files \
   ../scratch/p141/sound/test_out
```

`--pitch` choisit l'entrée modèle (et donc la fréquence) : `0x7800` = 22 050 Hz, `0x71CD` =
15 988 Hz, `0x7000` = 11 025 Hz.

## 2. Côté DC : MLT (Manatee, AICA)

### 2.1 Fichiers (mesuré)

17 `SE_*.MLT` (1,3 à 1,9 Mo) et `STREAM.MLT` (288 octets) dans `PSO/`. `MANATEE.DRV` est le pilote.

| Unité | Rôle (supposé d'après le nom Katana) | Données |
|---|---|---|
| `SFPW` | zone de travail du DSP (0x10040) | aucune |
| `SFPB` | programme DSP (`REV.FPD`) | 0xC60 |
| `SFOB` | réglages des sorties | 0x40 |
| `SOSB` 0..5 | banques d'effets (« one shot ») | variable ; une banque peut être vide |
| `SMPB`, `SMSB` | MIDI (ville seulement) | aucune |
| `SPSR` 0..7 | tampons de flux (`STREAM.MLT`) | aucune |

En-tête : `'SMLT'`, version 2, nombre d'unités, 0x14 × 0xFF. Puis une table de 0x20 octets par
unité : étiquette, banque, adresse AICA, taille AICA, position dans le fichier (0xFFFFFFFF = pas
de données), taille dans le fichier, 0, 0. Dans les 17 `SE_*`, les unités se suivent en RAM son à
partir de 0x18000 et dans le fichier à partir de la fin de la table. `STREAM.MLT` laisse 0x20
octets entre ses unités : l'écrivain garde alors les adresses lues.

Chaque bloc de données : étiquette, version, taille utile, ..., **somme des octets** de
[4, taille − 8[ sur 32 bits, `'ENDB'`, puis 0xFF jusqu'à un multiple de 0x20. La somme est juste
pour les 132 blocs `SOSB`, `SFPB`, `SFOB` du disque.

### 2.2 Banque SOSB (mesuré)

`'SOSB'`, version 2, taille, N ; N positions (depuis le bloc) ; N entrées `SOSP` de 0x40
contiguës ; puis les échantillons `'SOSD'` + données + `'ENDD'`, à la suite, dans l'ordre du
fichier. Plusieurs entrées peuvent viser le même échantillon.

| SOSP | Champ |
|---|---|
| +04 u16 | bits 0-6 : adresse haute ; bits 7-8 : format (0 PCM 16, 1 PCM 8, 2 ADPCM) ; bit 9 : boucle. C'est le registre 0 d'une voie AICA |
| +06 u16 | adresse basse. Adresse = position des données dans le bloc SOSB |
| +08, +0A | début et fin de boucle, en échantillons (fin = longueur sans boucle) ; recopiés en +30, +34 |
| +10 u16 | hauteur AICA : octave signée (bits 11-14) et FNS (bits 0-9). 0x7800 = 22 050 Hz, 0x71CD = 15 988 Hz, 0x7000 = 11 025 Hz |
| +2C, +2D | note de base et réglage fin : 0x48 (72) à 22 050 Hz, 0x54 (84) à 11 025 Hz, 0x4E/0x73 à 15 988 Hz |
| reste | enveloppe, volume, panoramique (+0C, +0E, +17, +1A..+27…) : non décodés, recopiés d'un modèle |

Chiffres : 3 601 entrées, 3 079 échantillons ; 3 094 entrées ADPCM, 387 PCM 16, 17 PCM 8.
Quelques entrées sont invalides (bits 10-15 de +04 non nuls, ex. entrées 0 à 3 de la banque 0 des
ruines) : l'écrivain les garde telles quelles. Les données d'un échantillon sont plus longues que
la fin de boucle (0 à 32 octets de plus, 0x80 ou 0x08 le plus souvent).

### 2.3 ADPCM Yamaha (mesuré)

Deux échantillons par octet, quartet bas d'abord. Quartet = signe (bit 3) + amplitude m (bits 0-2).
Écart = pas × (2m + 1) / 8 ; pas suivant = pas × {230, 230, 230, 230, 307, 409, 512, 614}[m] / 256,
borné à [127, 24576] ; départ : signal 0, pas 127.

Preuve : notre encodeur glouton, appliqué au son décodé, **redonne les octets du disque** pour 249
échantillons sur 295 (forêt 1 et ville). Les 46 autres saturent (±32 767) : l'encodeur d'origine
traite la saturation autrement. Écart alors ≥ 24,7 dB.

### 2.4 Choix de la banque et de l'id par le jeu DC (mesuré dans le C décompilé)

- Chaque zone a sa fonction d'initialisation, qui appelle 8C05FBD8 `snd_load_se_bank_file("se_….mlt")`
  (forêts, machines, duel…), ou 8C06060C `snd_load_area_se_bank(zone)` (table `area_se_bank_names`).
  Toute la MLT est envoyée à l'AICA (`sdMultiUnitDownload`) : une seule banque de zone à la fois.
  La zone 16 (Vaisseau, combat) charge `se_duel01.mlt`.
- Un ennemi joue 8C05FF54 `snd_play_se_at_pos(id, pos, a, b)` ou 8C0600D8 `snd_play_se_for_owner` ;
  id = `(banque << 16) | entrée` → `sdShotPlay(obj, banque, entrée)`. Les ennemis de zone sont en
  banque 3 (Booma : 0x3002C..0x30031, appels directs dans le code de l'ennemi).
- Zones 0x10 et 0x11 seulement : 8C259B68 `remap_enemy_se_id(id, drop_rt_index)` décale les ids
  0x3xxxx : `id − ancien + nouveau` d'après la table 8C34C420 (paires {nouveau, ancien}, −1 = rien ;
  lue dans `pso-ram.bin` : entrées 3 et 4 = {0xB, 0x22}, 12 = {0x15, 0}, 16..18 = {0x20, 0xB}).

## 3. Côté GC : MusyX

### 3.1 sound.bin (mesuré)

AFS de 152 entrées = 38 groupes × 4 fichiers gros-boutistes, dans l'ordre **proj, pool, sdir,
samp**. Un groupe d'effets (type 1) par proj. Total : 1 571 effets (1 463 avec un échantillon),
1 433 échantillons, tous en DSP-ADPCM, à 44 100 Hz (1 350), 22 050 (55), 32 000 (25) ou 11 025 (3).
Formats détaillés dans l'en-tête de `musyx.py`. Points utiles :

- proj : table des effets {id, macro, priorité, voix, vélocité, panoramique, note}. La note vaut
  60 partout, comme la note de base des échantillons : hauteur d'origine.
- pool : macros de commandes de 8 octets. Celles des effets lancent un seul échantillon
  (`StartSample`, opcode 0x10) ; aucune ne change la hauteur (opcodes 0x17..0x1F absents).
- sdir : entrées de 0x20 + paramètres DSP de 0x28 (8 couples de coefficients, historique).

### 3.2 DSP-ADPCM (connu, vérifié par la corrélation §5)

Trames de 8 octets : en-tête (indice de coefficients, exposant) + 14 quartets signés.

### 3.3 Choix de l'effet par le jeu GC (mesuré dans le C décompilé de PsoV3.dol)

- Id de jeu, ex. `0x4003A801` : bits 8-14 = atténuation (0x28 ici), bit 30 = drapeau ; le jeu masque
  par 0xBFFF00FF : banque 3, numéro 1. **Mêmes banques que le DC.**
- 8023F404 : banques 0, 1, 2, 5 → plages fixes (804CDAD0) : 0..33, 34..102, 103..152, 231..263.
  Banques 3, 4, 6 → plage du **jeu de sons** chargé (804CDAEC, 804CDB44, 804CDB9C, 22 jeux).
  Id MusyX = début de la plage + numéro.
- 8022784C `snd_load_se_bank_file(zone)` : zone → jeu (8044C6D0), puis 8023FF94 charge les groupes
  du jeu (804CDD98 : rangs de groupes dans `sound.bin`, pas les ids MusyX).
- Exemples : forêt (zones 1, 2) → jeu 2, groupes 22-23, banque 3 = effets 153..204 (52, comme les
  52 entrées de la banque 3 DC de la forêt) ; Fond marin (28, 29) → jeu 16, groupes 36-37, banque 3
  = 1129..1182.
- GC aussi décale les ids des ennemis dans les zones de combat (0x10, 0x11 ; en Ep2 0x13..0x16,
  0x22, 0x23) : 800F067C, tables 804974D0 et 80497748.

## 4. Conversion (`sebank.py`)

id de jeu GC → id MusyX → macro → premier `StartSample` → DSP-ADPCM décodé → rééchantillonnage
linéaire (moyenne glissante avant réduction) à la fréquence d'une entrée modèle DC → coupe de la
fin sous l'amplitude 256 (−42 dB) → ADPCM Yamaha (+ 4 ms de silence, longueur multiple de 4 octets)
→ entrée SOSP copiée du modèle (hauteur, note de base, enveloppe, volume) → ajoutée **à la fin**
de la banque. Les anciennes entrées gardent leur numéro ; l'écrivain recalcule adresses, tailles,
somme et disposition AICA. Limite : 65 535 échantillons par entrée (champ de 16 bits).

Non converti (supposé sans effet pour des bruitages courts) : boucles MusyX (aucune pour le
Dolmolm), enveloppes ADSR des macros, atténuation de l'id de jeu (le volume vient du modèle DC).

## 5. Validation GC ↔ DC (mesuré)

Forêt 1, effets présents des deux côtés. Corrélation sur le DC, après rééchantillonnage du GC à la
fréquence DC, au meilleur décalage (±48 échantillons) :

| Cas | MusyX | DC | GC | Corr. | Env. |
|---|---:|---|---|---:|---:|
| banque 3, 0x2E (Booma) | 199 | 10 617 éch., 22 050 Hz, 0,481 s | 21 236 éch., 44 100 Hz, 0,482 s | 1,000 | 0,999 |
| banque 3, 0x2F (Booma) | 200 | 14 116, 22 050 Hz, 0,640 s | 28 234, 44 100 Hz, 0,640 s | 1,000 | 0,999 |
| banque 3, 0 (ambiance) | 153 | 43 732, 22 050 Hz, 1,983 s | 87 469, 44 100 Hz, 1,983 s | 0,998 (décalage 20) | 0,993 |
| banque 2, 0x2F (commune) | 150 | 12 931, 22 050 Hz, 0,586 s | 25 856, 44 100 Hz, 0,586 s | 0,999 | 0,996 |
| banque 2, 0x26 (commune) | 141 | 11 039, 11 025 Hz, 1,001 s | 44 160, 44 100 Hz, 1,001 s | 0,993 | 0,990 |

Sur toute la banque 3 de la forêt : 39 paires, 19 avec corrélation ≥ 0,95, 28 de même durée
(±10 ms). Banque 2 : 50 paires, 8 ≥ 0,95, 31 de même durée. Les autres paires sont des sons
refaits ou recoupés pour le GC (durées différentes), ou décalés de plus de 48 échantillons
(supposé). Les décodeurs sont donc justes ; l'appariement par numéro l'est seulement en partie.
WAV de contrôle : `../scratch/p141/sound/test_out/cmp/`.

## 6. Démonstration : Dolmolm / Dolmdarl (mesuré, sauf essai)

Le code GC du Dolmolm (`TObjEneDolmOlm`, 803000BC..80302194) joue 6 ids, tous par
`remap_enemy_se_id` : 0x4003AD00 (80300354), 0x4003A801 (80300288), 0x4003A802 (803002CC),
0x4003B203 (80300310), 0x4003A804 (80300B54), 0x4003B205 (80301014). Zone d'origine : Fond marin,
jeu 16.

| Id GC | MusyX | Échantillon GC | Id DC | DC | Octets | Corr. |
|---|---:|---|---|---|---:|---:|
| 0x4003AD00 | 1129 | 3 : 20 540 éch. 44 100 Hz | 0x30044 | 7 691 éch. 22 050 Hz | 3 968 | 0,993 |
| 0x4003A801 | 1130 | 13 : 43 350 | 0x30045 | 17 480 | 8 860 | 0,999 |
| 0x4003A802 | 1131 | 24 : 43 350 | 0x30046 | 17 480 | 8 860 | 0,999 |
| 0x4003B203 | 1132 | 35 : 17 028 | 0x30047 | 8 374 | 4 308 | 0,996 |
| 0x4003A804 | 1133 | 44 : 46 110 | 0x30048 | 19 167 | 9 704 | 0,997 |
| 0x4003B205 | 1134 | 53 : 38 720 | 0x30049 | 16 942 | 8 592 | 0,994 |

Base : `SE_DUEL01.MLT` (zone 16, où vit le Dolmolm de la phase 145), banque 3 (68 entrées → 74).
Modèle : entrée 3:0 (ADPCM, 22 050 Hz). Les banques 0, 1, 2, 4, 5 sont identiques à l'octet ; les
68 entrées d'origine aussi (hors adresse). La MLT relue se réécrit à l'identique.

Fichier : `../scratch/p141/sound/demo/SE_DUEL01.MLT` (1 882 784 octets, +45 Ko) et
`dolmolm.json` (correspondances). Variantes 15 988 Hz et 11 025 Hz : `SE_DUEL01_16k.MLT`,
`SE_DUEL01_11k.MLT`.

**RAM son.** Fin AICA : 0x1F39A0 (origine 0x1E8CA0 ; 11 025 Hz : 0x1EE2C0). La plus haute des MLT
du disque finit à 0x1EBCA0 (`SE_BOSS04`). Au-delà, rien ne dit si la RAM son est libre (flux ADX,
tampons du pilote) : **supposé** libre jusqu'à 0x200000, à vérifier en premier dans Flycast.

**Correction (phase 154, mesuré : C décompilé du SDK et 23 vidages ; `docs/dc/256-ennemis-ep2-2.md` §5).**
Ce n'est pas libre : 5 anneaux de flux ADX de 0x4000 octets (`mwSndOpenPort`, adresse 0x200000 − (16 − n) × 0x4040,
n = 15..11) occupent 0x1EBEC0..0x1FFFC0. Une MLT de zone doit finir sous **0x1EBEC0**.

### À brancher (phase `decomp`, pas ici)

1. Remplacer `/PSO/SE_DUEL01.MLT` dans l'image (+45 Ko sur le CD-R), ou ajouter un fichier et
   changer le nom chargé par l'initialisation de la zone 16 (`area_versus1_init`).
2. Dans `ext/enemy145`, faire jouer 0x30044..0x30049 au lieu des sons du Booma (slots 93 à 97 et
   appels des phases) : même place que les ids GC ci-dessus.
3. Ne pas passer ces ids par `remap_enemy_se_id` (zone 16 : ils seraient décalés si l'entrée de
   `drop_rt_index` de la table 8C34C420 n'est pas −1), ou vérifier que cette entrée vaut −1.
4. Volume : l'atténuation GC (0x28 à 0x32) n'est pas reportée ; régler +17 de l'entrée SOSP ou
   passer par les arguments de `snd_play_se_at_pos` après écoute.
5. Pour une zone Ep2 (Z4) : faire une MLT de zone entière (banques 3 et 4 du jeu GC de la zone)
   avec `se-add` sur une MLT DC de base, et la charger dans l'initialisation de la zone.

## 7. Reproduire

```sh
python3 -I tools/convert/tests/test_sound.py ../scratch/p141/formats/dc/PSO disc/extract/files \
   ../scratch/p141/sound/test_out          # ~30 s ; rapport.json, WAV, SE_DUEL01_dolmolm.MLT
```

Résultat : 18 MLT sur 18 identiques ; réencodage ADPCM de 5 échantillons identique ; 38 groupes,
1 571 effets ; corrélations du §5 ; 6 sons Dolmolm (corr. 0,993 à 0,999 aux sources, RSB 18 à
26 dB, dû surtout au passage à 22 050 Hz). Le réencodage de toutes les banques de deux MLT :
`../scratch/p141/sound/scripts/reencode_all.py`.
