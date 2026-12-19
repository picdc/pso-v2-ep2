# 260c — Tests des images GDI et de la mémoire (phase 158, lot C)

_2026-12-19. Périmètre : jeu V2 d'origine, demo142, GDI, patchs 155, 156 et 157. Rien n'a tourné en jeu._

## Défaut trouvé, puis corrigé : les GDI cassaient Ruines 3 en Ultime

_Corrigé dans cette phase : `gdi_build.py` garde ces octets, les cinq GDI sont refaits, les 62 tests passent.
Le texte qui suit décrit l'état trouvé._

**Mesuré** (disque, exécutable, vidage vierge). `test_gdi_variantes_ultimes` échoue sur les quatre GDI gardés
(base 149, 155, 156, 157). Il doit rester rouge tant que `gdi_build.py` n'est pas corrigé.

- L'Enhancement Pack range des données du jeu dans l'**IP.BIN**, en +0x150..+0x1BB (108 octets). Le BIOS charge
  l'IP.BIN en 8C008000. Ces octets y sont encore quand le jeu tourne (`pso-ram.bin` : identiques au CDI).
- L'exécutable pointe dessus par cinq mots :

| Mot | Valeur | Contenu attendu |
|---|---|---|
| 8C32FF08 (`map_variations_ultimate`, zone 0xA) | 8C008150 | liste des 5 variantes `map_aancient03_00`..`_04` |
| 8C32FD8C | 8C008178 | `map_acave01_05` |
| 8C32FDE4 | 8C008187 | `map_acave03_05` |
| 8C32FE14 | 8C008196 | `map_amachine01_05` |
| 8C32FE44 | 8C0081A8 | `map_amachine02_05` |

- `gdi_build.gd_fix_ip` prend ces 27 mots pour des « entrées de piste parasites » de la TOC et écrit FFFFFFFF
  (docs/dc/254 §1.3).
- Effet dans le code : 8C03096C `scene_load_area_files` lit le nom de la carte dans cette liste. En **Ruines 3
  Ultime**, toutes les variantes ont un pointeur FFFFFFFF. En **Grottes 1, Grottes 3, Mines 1 et Mines 2 Ultime**,
  la variante 5 a un nom illisible. **Supposé** : plantage ou zone vide ; non essayé.
- Le patch newserv `UltimateMapFix` refait les listes des zones 3, 5, 6 et 7 (decomp/docs/21), pas celle de la
  zone 0xA.
- Preuve de la cause : avec ces 108 octets du CDI remis dans une copie en mémoire du GDI, le test passe.
- Le CDI n'a pas le défaut (`test_cdi_variantes_ultimes`). Toute image faite par `gdi_build.py` avec ses
  corrections par défaut l'a.
- Piste de correction (non faite ici) : ne plus effacer +0x150..+0x1BB. Les sha1 des GDI changeront.

## Fichiers

| Fichier | Contenu |
|---|---|
| `tests/test_image_outils.py` | lecteurs GDI, CDI, ISO9660 et vérificateur de secteurs, sans `tools/dc` |
| `tests/test_image_gdi.py` | `.gdi`, pistes, secteurs, IP.BIN, ISO, mots GD-ROM |
| `tests/test_image_fichiers.py` | GDI contre CDI, exécutable patché, noms ouverts par le jeu |
| `tests/test_image_memoire.py` | carte mémoire, tas, VRAM, RAM son, tampons `d.rel` |
| `tests/test_image_reconstruction.py` | reconstruction des cinq images (`--slow`) |

`python3 tests/run.py image` ; avec `--slow`, les reconstructions et tous les secteurs. Durées : voir la fin.

## Ce qui est vérifié

- **Secteurs** : synchro, MSF, mode, EDC, ECC P et Q. Les codes sont vérifiés par syndromes nuls (ECMA-130), pas
  recalculés comme dans l'outil. Par défaut : 2 000 secteurs tirés (graine 158), les 90 premiers, le dernier et
  toute la piste 1. `--slow` : les 504 150.
- **IP.BIN** : CRC du produit, fichier de démarrage présent, saut AC010000, piste 3 et fin de la TOC ; aucun autre
  écart avec le CDI que ceux de docs/dc/254.
- **ISO9660** : deux ordres d'octets, `.` et `..`, tri, tables L et M égales à l'arborescence, étendues dans
  45000..548999, aucun recouvrement, quatre partages exactement (ceux du CDI).
- **GD-ROM** : le PVD est bien au FAD lu par 8C3757CE ; aucun mot du CD-R ne reste dans les programmes.
- **Fichiers** : mêmes noms, tailles et octets que le CDI ; seuls changent les mots de docs/dc/254 §1.5. Les
  fichiers extraits de `scratch/p141/formats/dc/PSO` viennent bien du CDI.
- **Exécutable** : original + mots et plages de chaque patch, rien d'autre. Le code de 156 est comparé à la charge
  du patch newserv. Le paquet de 155 est relu (magie, somme, réserve, branchement).
- **Noms** : les noms de fichiers en dur des données du jeu, les chargements à nom littéral du C décompilé, les
  tables par zone (GSL, sons, cartes), les tailles attendues des films et musiques (8C290E68, 8C290E98), le nombre
  de fichiers des AFS.
- **Carte mémoire** : pile, exécutable, `.bss`, tas et réserve, lus dans `_INIT`, `_B_BGN`, `_BSG_END` et
  `system_init`. 155 retire 8CF80000..8D000000 du tas ; 156 et 157 gardent tout le tas.
- **RAM son** : 5 anneaux ADX de 0x4000 (pas 0x4040), donc limite 0x1EBEC0, relue dans 8C36162A et 8C10052C et dans
  les 23 vidages. Toutes les MLT du jeu finissent dessous, sans recouvrement interne.
- **Tampons `d.rel`** : chaque variante de chaque zone, normale et Ultime, tient dans son tampon. Grottes 3 variante
  1 : 96 octets de reste. L'estimateur est `maps.direct_compile_size_drel` de `tools/convert`.
- **Tas et VRAM** : pour 144 entrées de variantes, la zone plus la partie fixe la plus lourde des vidages (6 375 890 octets
  de tas, 1 279 280 de VRAM) tient. Le plus juste : Temple (`vs01_01`), 988 516 octets de reste, **464 228** avec la
  réserve de 155 ; VRAM : Dark Falz, 429 536. La partie fixe est la même à 1 % près entre Forêt 1 et Grottes 1.

## Exceptions nommées

- Absents du disque dès l'origine, et aussi du GD-ROM PAL : `TGS_JAPANESE.SFD`, `battle.adx`,
  `PSO_DEMO_001..006.BIN` (démo de salon), les fichiers des éditeurs (`setentry`, `enemyentry`, `cameraentry`,
  `particleentry00`, `foginfo`), `j_clear.adx` (jamais joué). `PSO_DEMO.bin` est un fichier VMU.
- `DPETC/DP2SOUND.MLT` finit en 0x1F6040, au-dessus des anneaux : banque de Dream Passport, un autre programme.

## Écart dans une doc

docs/11 §2.6 : la VRAM commune de Forêt 1 est de 1 275 056 octets, pas 1 242 288. `zone_model.py` compte deux fois
`MAP_FOREST01S.PVM` (32 768 octets) quand la carte et sa variante ont le même nom. La place pour une zone est donc de
2 919 248 octets au lieu de 2 952 016.

## Contre-épreuves (gardées comme tests)

| Famille | Mutations refusées |
|---|---|
| `.gdi` | LBA, taille de secteur, prégap, fins de ligne, nom, taille de piste |
| secteur | chaque champ abîmé, mauvais LBA |
| IP.BIN | saut du CD-R, TOC, fichier de démarrage, produit, support, octets lus par le jeu |
| ISO | un seul ordre d'octets, recouvrement, hors zone, tri, volume, PVD, table des chemins, partage nouveau |
| fichiers | un bit changé, mot CD-R oublié, octets en plus |
| exécutable | un bit hors des plages ou dans chaque mot du patch, patch pris pour un autre |
| paquet 155 | bourrage, magie, adresse, branchement, charge |
| noms | fichier retiré, nom abîmé |
| mémoire | fin du tas, `.bss`, pile, réserve oubliée, MLT trop haute, `d.rel` trop gros, réserve de 1 Mio |

## Non couvert

- Aucun essai en jeu, ni sous Flycast ni sur console : démarrage, caches, lecture réelle.
- Le rôle complet de la routine +0x61A0 de l'IP.BIN, que le GDI ne lance plus.
- Les noms construits par `sprintf` ou par suffixe (sauf les cartes), les textures `.pvr` de la démo de salon, les
  modèles `.nj`/`.njm` à l'intérieur des BML.
- Le tas est un modèle étalonné sur des vidages de Forêt 1 et Grottes 1 pris en ligne. Les objets d'inventaire, la
  fragmentation et les quêtes ne sont pas modélisés.
- Le GDI demo142 n'est contrôlé que par sa reconstruction (aucune image gardée).

## Durées et résultat

62 tests. En rapide : 12 s, 7 sautés (longs), 4 échecs, tous dus au défaut ci-dessus (un par image). En `--slow` :
`image_gdi` 86 s (504 150 secteurs de piste 3 justes, sha1 des pistes), `image_reconstruction` 256 s (cinq images aux sha1 documentés,
une à la fois, effacées après).
