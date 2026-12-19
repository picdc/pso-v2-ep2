# 261 — Cadres de fenêtres arrondis d'Ep1&2 (phase 159)

_2026-12-19. Spec : `specs/159-ui-arrondie/`. Étude : `docs/12` §2. Brouillon : `pso/scratch/p159/`._

**Mesuré** = lu dans le code ou nos sorties ; **supposé** = déduit.

## En bref

La forme des cadres est dans la texture. Deux fichiers et **un octet** de l'exécutable changent. Pas d'extension.

| Fichier | Changement |
|---|---|
| `/PSO/F256_HYOUJI.PRS` | carré (0, 0)-(96, 96) des textures 1 (`f256_hyouji_b`) et 10 (`f128_shopwindow`) = cadre GC ; indices de couleur de ces deux textures renumérotés |
| `/PSO/F128_SHOPWINDOW.PVP` | 16 -> 256 couleurs : 0 à 15 pour la texture 10, 16 à 255 pour la texture 1 |
| `DP_ADDRESS.JPN` | 8C0DB44C : `mov #16,r5` -> `mov #48,r5` (banque de palette de la texture 1) |

## Pourquoi cela suffit (mesuré)

- 8C0DB3A0 `window_system_load_textures` charge déjà `f128_shopwindow.pvp` en 0x300, avec le nombre de couleurs lu
  dans le fichier. Son tampon sert aussi à `f256_hyouji_a.pvp`, qui a 256 couleurs.
- Les banques des planches de fenêtres ne sont posées que dans cette fonction (`njSetPaletteBankNum` : 5 autres
  appels, pour la police). La banque suit la texture : icônes, curseurs et barres de la texture 1 suivent aussi.
- Entrées 0x310 à 0x3FF : aucun autre usage. Les deux appels restants de `njSetPaletteData` lisent un bloc `PVPL`
  dans un fichier de textures ; il n'y en a aucun dans les 1 706 fichiers, les PRS, ni les textures des 105 BML.
  Un fichier n'a pas pu être décompressé (`PRIME.PRS`).
- Couleurs : 12 sur 16 pour la texture 10, 146 sur 240 pour la texture 1.

## Ce qui change à l'écran

- Arrondis : les 32 classes de fenêtres qui appellent 8C0DB938, celles de 8C0DC158 (message de quête, symbol chat),
  et celles de 8C0DBCF0 (boutiques, `TWindowMenuInfomation`).
- Inchangés : barres de sélection, curseurs, état du joueur, palette d'actions (lots B et C de `docs/12`).
- Création de personnage : elle charge l'autre planche (`f256_hyoujismall`), sans ces cadres. Inchangée.
- Pendant l'ouverture d'une fenêtre (7,5 trames), le contour tracé par 8C0E8A24 garde ses coins coupés.
- Les boutiques perdent leurs deux onglets de coin. Le reflet animé de la GC (8024540C) n'est pas porté.

## Construire et vérifier

```sh
python3 -I tools/dc/ui159.py build --cdi $CDI --gc disc/extract/files --gdi ../scratch/p159/gdi --work ../scratch/p159/work
python3 -I tools/dc/ui159.py check --cdi $CDI --gc disc/extract/files --gdi ../scratch/p159/gdi/disc.gdi
python3 tests/run.py test_ui159
```

- GDI : `pso/scratch/p159/gdi/disc.gdi`, piste 3 `288df134a39dc69e5c03784180e2abab06c5a65a`.
- Relecture : chaque pixel des deux textures, vu par sa palette, est celui d'origine ou celui du cadre GC ; les autres
  textures ont les mêmes octets ; l'exécutable n'a que l'octet attendu, plus le mot GD-ROM de `gdi_build.py`.
- `qemu-sh4` : la vraie fonction pose la banque 48 pour la texture 1, et les banques d'origine pour les dix autres.
- Rendu simulé depuis les fichiers du GDI : `pso/scratch/p159/rendu.png`.

## Premier essai dans Flycast (mesuré, 2026-12-19)

Flycast 2.7 sur un écran virtuel (Xvfb, rendu logiciel, BIOS simulé), lancé par `pso/scratch/p159/flycast/start.sh` ;
touches et captures : `k.sh`. Le GDI démarre. Écran titre, puis messages d'avant jeu : cadres arrondis corrects, y
compris une fenêtre dans une autre et une fenêtre de saisie ; clavier virtuel normal. Capture :
`pso/scratch/p159/flycast-cadres.png`.

**Suite, même jour.** Console émulée enregistrée à l'écran du jeu avec le numéro de l'utilisateur ; personnage d'essai
de newserv rechiffré pour ce numéro (`make_test_character.py --rekey-serial`, profil `ruins`) : accepté par le jeu.
Hors ligne, vus et corrects : choix de la carte mémoire, menu principal, équipement, objets et sous-menu, nom du lieu au
téléporteur, boutique d'armes. Icônes, curseurs et barres de sélection : couleurs d'origine. Le contour d'ouverture a
bien ses coins coupés pendant quelques trames. Aucun plantage (bureau du Principal, Pioneer 2, boutiques).
Captures : `pso/scratch/p159/essai-flycast.png`. Pas vus : message de quête, symbol chat, création de personnage, jeu
en ligne, vraie console.

Le paquet Flycast demande `libcdio.so.19`, absent ici (2.4.0 donne
`.so.21`) : remplacé par une bibliothèque factice locale.

## À essayer (utilisateur)

Sur console. Message de quête, symbol chat, puis créer un personnage et revenir en jeu (passage d'une planche à l'autre).
