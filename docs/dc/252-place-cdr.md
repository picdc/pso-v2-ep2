# 252 — Place sur le CD-R (phase 147, partie disque)

_2026-12-12. Partie « place sur le CD-R » de `decomp/docs/252-pointeurs-1.md`, déplacée ici avec
`tools/dc/cdi_iso.py`. La table des pointeurs (L4) reste dans decomp. Spec : `decomp/specs/146-pointeurs-1/`.
Avec un GDI (phase 149, `docs/dc/254-gdi-1.md`), cette place n'est plus nécessaire : 321 Mo libres sans rien retirer._

- **CD-R (mesuré).** Le film d'ouverture (36 811 secteurs) et un fichier de bourrage `DUMMY.TXT` (19 585 secteurs)
  sont dans la **piste 1**, nommés par l'ISO de la session 2. `tools/dc/cdi_iso.py --free-dummy --sfd-keep 256`
  libère **56 289 secteurs** (115 Mo) dans la piste 1. Fichiers placés là par `--low` / `--move`.
- **CDI de démonstration** : `pso/scratch/p147/PSOV2_EP_space147.cdi`, sha1
  `8e46096ce32591c76f8c70ed75609770dbaf6f5d`. Essai Flycast : l'utilisateur.

## Place sur le CD-R (T003)

### 1 Ce qu'il y a sur le disque (mesuré)

- L'ISO de la session 2 nomme 126 fichiers dont l'étendue est dans la **piste 1** (LBA 0..93 599) : polices et
  textures de Dream Passport, musiques ADX, le film. Le jeu les lit déjà là (musiques, film).
- La piste 1 porte aussi sa propre ISO (« Win32 », secteurs 16..34), pour un PC. Le DC lit celle de la session 2.
- **`/DPMODEL/DUMMY.TXT`** : LBA 35, 40 110 080 octets (19 585 secteurs). Un secteur de texte (« Do NOT remove
  this directory. ») puis des zéros. Aucun programme ne l'ouvre : ni `dpmodel` ni `dummy.txt` dans
  `dp_address.dec`, `2_DP.BIN`, `1ST_READ.BIN`, `DP2.INI` (recherche des chaînes, mesuré). C'est un bourrage.
- **Film** : `PSO_OP3600{,E,F,G,S}.SFD`, une étendue LBA 56 637, 75 388 928 octets (36 811 secteurs). MPEG-1 système,
  un paquet de 2 048 octets par secteur, vidéo 320×336 et ADX stéréo, 2 min 27 s (`ffprobe`). Dernier secteur :
  code de fin 000001B9.
- Après le film, 150 secteurs déjà libres (93 448..93 597), puis 2 secteurs de fin de piste.

### 2 Comment le jeu lit le film (mesuré, preuves)

- 8C0E9B18 `TAdOpeningMovie` crée un `TMovie` sur `pso_op3600*.sfd` selon la langue.
- `TMovie::run_task` (8C08B378) : état 3 (fin de lecture) ou 4 (erreur) du lecteur → l'objet se termine, le
  rappel met `opening_movie_finished` à 1 et le mode rend la main. Une touche l'arrête aussi.
- Au démarrage, `check_opening_movie_files` (8C0E9E28) compare la taille des cinq fichiers à la table 8C290E68
  (75 388 928 chacun). Une taille différente met seulement le bit 0x40 de l'octet 7 de la fiche du personnage
  (`char_file_part1_fill_from_local_player` 8C027D68) : une marque pour le serveur. Rien d'autre ne la lit.
- **Supposé** : un fichier absent donnerait l'état 4 et le jeu passerait. Non retenu : un film court valide est sûr.

### 3 L'outil (`tools/dc/cdi_iso.py`, ajout compatible)

| Option | Effet |
|---|---|
| `--free-dummy` | `DUMMY.TXT` garde son premier secteur ; 19 584 secteurs libérés |
| `--sfd-keep N` | le film devient un flux Sofdec de N secteurs (`sfd_mini`) ; les cinq noms suivent ; les cinq tailles de la table 8C290E68 sont réécrites dans `DP_ADDRESS.JPN` (le bit 0x40 reste à 0) |
| `--low` | les fichiers `--add` vont dans la place libre de la piste 1 (premier trou assez long) |
| `--move NOM` | un fichier (ou son contenu `--replace`) part dans la place libre de la piste 1 ; son ancienne étendue en piste 1 est remise à zéro |

- `sfd_mini` (sans encodeur) : les N−2 premiers paquets, un paquet audio avec la marque de fin ADX (0x8001),
  le dernier secteur d'origine (000001B9). Le nombre d'échantillons de l'en-tête ADX est réécrit. Coupure sur une
  frontière de paquet : le flux reste valide. `ffmpeg` le lit sans erreur (1,06 s, 31 images) ; sans la marque
  ADX, il signalait une trame audio tronquée.
- Les tailles du film dans `DP_ADDRESS.JPN` : le fichier est un XOR mot à mot d'une seule clé (decomp/docs/15). La clé
  se lit sur le mot de nom voisin (valeur connue). Pas de décodage.
- Les secteurs libérés sont réécrits à zéro (forme 1, EDC/ECC) : un nouveau passage les retrouve (`--low --list`).
- `offset()` accepte les LBA de la piste 1. Rien d'autre ne change sans option : mêmes sha1 (en bref).
- API pour les outils de construction : `cdi_iso.write(iso, out, replace, add, space=dict(dummy=True,
  sfd_keep=256, low=True, move=[…]))`. Ou bien, à la suite : `cdi_iso.py --cdi SORTIE_DE_L_OUTIL --free-dummy
  --sfd-keep 256 --out …` (essayé sur le CDI weapon146 : `DP_ADDRESS.JPN` avec extension relu identique,
  table du film réécrite).
- Limite : si un outil réécrit `DP_ADDRESS.JPN` **après** `--sfd-keep`, la table des tailles revient à 75 388 928 :
  le bit 0x40 reviendra (marque serveur seulement). Passer `space` dans le même `write`, ou réduire en dernier.

### 4 Démonstration (mesuré)

```
python3 -I tools/dc/cdi_iso.py --cdi ~/disques/IVES_PSOV2_US_R2_EP/IVES_PSOV2_US_R2_EP.cdi \
    --free-dummy --sfd-keep 256 --out ../scratch/p147/PSOV2_EP_space147.cdi
```

- `DUMMY.TXT` 40 110 080 → 2 048 octets ; film 75 388 928 → 524 288 octets (256 secteurs, ~1 s) ; 5 mots de
  `DP_ADDRESS.JPN` (relus : 0x80000 dans le fichier décodé) ; 58 466 secteurs écrits, EDC/ECC justes.
- **Place libre : 56 289 secteurs dans la piste 1** (36..19 619 et 56 893..93 597), soit 115 Mo ; plus la marge de
  la piste 2 (65 secteurs après la phase 145, 167 sur le disque d'origine).
- Essai de `--low --add` (100 000 octets) et `--move /PSO/OPENING.ADX` sur ce CDI : relus identiques ; place
  restante 52 684 secteurs. CDI d'essai effacé.

### 5 Procédure d'essai (utilisateur, T005)

1. Flycast, `PSOV2_EP_space147.cdi`. Le jeu démarre comme d'habitude (logos, écran titre).
2. Attendre à l'écran titre : la démo d'ouverture se lance ; le film dure ~1 s puis le jeu revient au titre.
   Une touche pendant le film le coupe aussi.
3. Créer ou charger un personnage, entrer en ville, écouter une musique de zone (fichiers de la piste 1 intacts).
4. Si le film fige l'écran : refaire avec `--sfd-keep 1024` (4 s) ; si le problème reste, garder seulement
   `--free-dummy` (19 584 secteurs).

