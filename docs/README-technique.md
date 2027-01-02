# pso-v2-ep2 — porter du contenu de PSO Ep1&2 (GameCube) vers PSO Ver.2 (Dreamcast)

English version: [README-technical.md](README-technical.md).

Ce dossier prépare l'import de contenu de **PSO Episode I & II** (GameCube, version Europe
`GPOP8P`) dans **PSO Ver.2** Dreamcast (US, Enhancement Pack) : améliorations d'interface,
objets, puis zones et ennemis de l'Episode II. Il prépare aussi l'**édition des liens** d'un
binaire DC complet depuis la décompilation.

Il ne contient aucune donnée du disque GC ni du disque DC. Seuls les outils, les analyses
(noms, tailles, adresses) et les documents sont versionnés.

## Liens

| Lien | Cible | Contenu utile |
|---|---|---|
| [`decomp/`](../decomp/) | `../pso-v2-decomp` | décompilation DC : `CLAUDE.md`, `docs/243-bilan-projet.md`, `symbols/`, `tools/relink.sh`, `tools/pointers.py` |
| [`arch/`](../arch/) | `../pso-v2-decomp/docs/arch` | architecture du jeu DC pour patcher : [index](../arch/00-index-modifier.md), [moteur](../arch/10-moteur.md), [fichiers](../arch/11-fichiers.md), [rendu](../arch/12-rendu.md), [ennemis](../arch/32-ennemis.md), [objets](../arch/33-objets.md), [cartes](../arch/35-cartes.md), [menus](../arch/37-menus.md), [patch SH-4](../arch/40-patch-sh4.md), [recette](../arch/41-patch-recette.md) |
| [`solo/`](../solo/) | `../pso-v2-solo-playground` | mod solo : [project.md](../solo/project.md), [carte mémoire](../solo/docs/pso-v2-memory-layout.md), [CDI perso](../solo/docs/build-custom-cdi.md), patchs [NoWeaponDrop](../solo/docs/no-weapon-drop-patch-writeup.md) et [ExpShare](../solo/docs/exp-share-patch-session.md), [PNJ](../solo/docs/pso-v2-npc-full-reference.md) |
| `decomp/tools/external/pso-gc` | décompilation GC (US, sans licence) | noms de classes et de fonctions GC : **faits seulement** |
| `decomp/tools/external/pso-solo-enhancement/newserv` | serveur (sans licence) | formats des tables, patchs clients : **faits seulement** |

## Arborescence

- `disc/` (hors dépôt) : `rvz/` (dump), `GPOP8P.iso` (GCM décodé), `extract/sys`, `extract/files`.
- `tools/` : `rvz_extract.py`, `gcm_extract.py` ; `ghidra_gc/` : export Ghidra de `PsoV3.dol`
  (`run.sh`, langage Gekko, scripts d'import, de noms et d'export).
- `tools/match/` : apparieur GC ↔ DC (`match.py`, `evaluate.py`, `fields.py`).
- `tools/convert/` : convertisseurs GC → DC (PRS, AFS, GSL, BML, NJ, NJM, GVM → PVM, ItemPMT,
  textes, GJ → chunk, cartes, bruitages MusyX → MLT), CLI `cli.py`, tests `tests/` (F1 à F8).
- `tools/dc/` : outils du côté DC (déplacés de pso-v2-decomp le 2026-12-12) : patch et CDI (`make_patch.py`,
  `cdi_patch.py`, `cdi_iso.py`), extension de code (`extension.py`, `ext_stub.s`), contenu (`zone144.py`,
  `enemy145.py`, `weapon146.py`), déplacement de tables (`relocate.py`, `zone148.py`), image GDI (`gdi_build.py`),
  patch client newserv (`newserv_patch.py`, `progress156.py`).
- `patches/newserv/` : patchs clients pour newserv (texte à nous, produits par les outils).
- `ext/` : manifestes et sources C++ des extensions (`demo142`, `ui143`, `enemy145`, `weapon146`, `zones148`).
- `docs/dc/` : docs des phases 140 et 142–149 (numéros d'origine de pso-v2-decomp) ; `specs/` : leurs specs.
- `build/` (hors dépôt) : `decomp/`, le C décompilé du jeu GC produit par `tools/ghidra_gc/run.sh`.
- `analysis/` : listes tirées des exécutables et du disque (`gc-files.tsv`, `classes-*.txt`,
  `gc-functions.tsv` : les 27 278 fonctions GC de l'export Ghidra ; `gc-dc-match.tsv` : 8 360
  paires de fonctions GC ↔ DC ; `gc-dc-fields.tsv` : offsets de champs GC → DC…).
- `docs/` :
  - [00-plan](00-plan.md) : les chantiers et leur ordre ;
  - [01-disque-gc](01-disque-gc.md) : dump, décodage, contenu ;
  - [02-formats-gc-dc](02-formats-gc-dc.md) : formats de données et conversion ;
  - [03-code-gc-dc](03-code-gc-dc.md) : code GC, code DC, décompilations existantes ;
  - [04-edition-des-liens](04-edition-des-liens.md) : produire un binaire DC depuis la décompilation ;
  - [05-export-ghidra-gc](05-export-ghidra-gc.md) : export Ghidra de `PsoV3.dol` (M1) ;
  - [06-appariement-gc-dc](06-appariement-gc-dc.md) : fonctions et champs GC ↔ DC (M2, M3) ;
  - [07-convertisseurs](07-convertisseurs.md) : convertisseurs GC → DC (F1 à F5) ;
  - [08-gj](08-gj.md) : format GJ (Ninja GC) et conversion en Ninja chunk (F6) ;
  - [09-cartes](09-cartes.md) : cartes `n.rel`, `d.rel`, `c.rel`, `t.rel`, `r.rel`, `.tam` (F7) ;
  - [10-sons](10-sons.md) : bruitages MusyX (GC) → banques MLT (DC) (F8).
  - [14-newserv-contenu-ajoute](14-newserv-contenu-ajoute.md) : ce que newserv accepte d'un jeu modifié.
  - [15-quetes-labo](15-quetes-labo.md) : les 18 quêtes du Labo, ce qui manque pour chacune.
  - [16-butin-temple](16-butin-temple.md) : les 28 objets rares du Temple VR absents de la Ver.2, une fiche par objet.
- [docs/17-objets-absents.md](17-objets-absents.md) : tous les objets GC absents de la Ver.2, zone par zone et hors zones, avec leur
  emplacement dans `PsoV3.dol` (liste : `analysis/objets-absents.tsv`).
- [docs/18-choix-episode.md](18-choix-episode.md) : plan (non commencé) pour choisir l'épisode 1 ou 2 hors ligne.
- [docs/19-portage-gc-vers-dc.md](19-portage-gc-vers-dc.md) : étude et plan du sens inverse, le jeu GameCube porté sur Dreamcast.
- [docs/20-regles-gc.md](20-regles-gc.md) : inventaire des règles de jeu GameCube qui diffèrent de la Ver.2, avec un avis pour chacune.
- [docs/21-coordination.md](21-coordination.md) : répartition du travail entre les sessions (lieux, objets, règles), ordre, limites partagées.
- [docs/22-ep2-en-ligne-pnj.md](22-ep2-en-ligne-pnj.md) : étude, jouer l'épisode 2 en ligne seul avec les PNJ de newserv.

## Fichiers à fournir

Le dépôt ne contient aucun fichier de jeu. Sans eux, la suite de tests passe : les tests concernés sont sautés, et elle finit par
la liste de ce qui manque. Détail : [docs/dc/625](dc/625-preparer-publication.md).

Les trois dépôts vont côte à côte, sous ces noms (les liens `decomp`, `arch` et `solo` en dépendent) : `pso-v2-ep2`,
`pso-v2-decomp`, `pso-v2-solo-playground`.

| Fichier | Place par défaut | Variable |
|---|---|---|
| CDI du jeu DC, « Enhancement Pack » | `disc/dc/ep.cdi` | `PSO_CDI` |
| CDI du jeu DC d'origine | `disc/dc/v2.cdi` | `PSO_CDI_V2` |
| Disque GameCube Ep1&2, Europe | `disc/GPOP8P.iso`, extrait dans `disc/extract/` (ci-dessous) | — |
| Exécutables DC décodé et relié, image mémoire | `decomp/build/`, produits par les outils de `pso-v2-decomp` (voir son README) | — |
| Compilateurs, pso-gc | `decomp/tools/external/` (même README) | — |
| Sources recompilées du jeu (preuves de `pso-v2-decomp`) | `decomp/tests/mwshc/`, **non distribuées** | — |
| Quêtes et tables de newserv | `decomp/tools/external/pso-solo-enhancement/newserv/` : un clone à part | — |
| newserv compilé, pour jouer en ligne | dossier avec `newserv/` (sources) et `build-newserv/newserv` | `PSO_NEWSERV` |
| Brouillon des tests | `../scratch/p158/work` | `PSO_WORK` |

`gcc`, `qemu-sh4`, les binutils `sh-elf-*`, Flycast, Dolphin et Xvfb servent à une partie des tests ; absents, elle est sautée.

**Construire les extensions, et les images qui en contiennent, demande `decomp/tests/mwshc/`** : `tools/dc/extension.py` recompile des fonctions du jeu à partir de
ces sources. Le dépôt public de `pso-v2-decomp` ne les contient pas. Sans elles, on peut lire `ext/`, `specs/` et `docs/`, mais pas construire :
les tests qui construisent sont sautés.

## Reproduire l'extraction

```sh
mkdir -p disc/rvz && unzip "Phantasy Star Online Episode I II (Europe) (EnJaFrDeEs).zip" -d disc/rvz
python3 -I tools/rvz_extract.py disc/rvz/*.rvz disc/GPOP8P.iso
python3 -I tools/gcm_extract.py disc/GPOP8P.iso disc/extract
```

## Export Ghidra GC (M1)

```sh
tools/ghidra_gc/run.sh   # ~2 min : analysis/gc-functions.tsv et build/decomp/ (hors dépôt)
```

Voir [docs/05-export-ghidra-gc.md](05-export-ghidra-gc.md).

## Appariement GC ↔ DC (M2, M3)

```sh
python3 -I tools/match/match.py      # ~45 s : analysis/gc-dc-match.tsv
python3 -I tools/match/evaluate.py   # contrôle par les noms pso-gc
python3 -I tools/match/fields.py     # analysis/gc-dc-fields.tsv
tools/ghidra_gc/run.sh               # applique les noms dc_match à l'export
```

Voir [docs/06-appariement-gc-dc.md](06-appariement-gc-dc.md).

## Convertisseurs GC → DC (F1 à F6)

```sh
python3 -I tools/convert/cli.py conv GC.bml SORTIE.BML        # .nj .gj .njm .gvm .gvr .bml .gsl .afs
python3 -I tools/convert/tests/test_roundtrip.py DOSSIER_DC   # allers-retours à l'octet
```

```sh
python3 -I tools/convert/cli.py gj2nj MODÈLE.gj SORTIE.nj --png contrôle.png   # GJ -> chunk (F6)
python3 -I tools/convert/tests/test_gj.py disc/extract/files DOSSIER_DC BROUILLON
python3 -I tools/convert/cli.py map disc/extract/files/Scene map_jungle01_00 SORTIE/   # carte (F7)  ; modèles partagés par défaut, --no-share pour un modèle par objet (198)
python3 -I tools/convert/tests/test_maps.py disc/extract/files DOSSIER_DC BROUILLON
python3 -I tools/convert/cli.py se-add DC/SE_DUEL01.MLT GC/sound.bin GC/PsoV3.dol SORTIE.MLT \
    --set 16 --ids 0x4003AD00,0x4003A801       # bruitages GC -> banque DC (F8)
python3 -I tools/convert/tests/test_sound.py DOSSIER_DC disc/extract/files BROUILLON
```

Voir [docs/07-convertisseurs.md](07-convertisseurs.md), [docs/08-gj.md](08-gj.md), [docs/09-cartes.md](09-cartes.md) et [docs/10-sons.md](10-sons.md).

## Images DC (phases 140, 142–149, 152, 154–157, 159, 161, 163–175)

Depuis la racine de ce dépôt, après `decomp/tools/relink.sh` (relink A, sha1 `cf11fa9e…`) :

```sh
CDI=disc/dc/ep.cdi      # ou $PSO_CDI
python3 -I tools/dc/gdi_build.py build --cdi $CDI --out ../scratch/pNNN/base          # GDI de base (phase 149)
python3 -I tools/dc/extension.py ext/demo142/ext.json --out DIR --cdi $CDI --gdi GDI_DIR  # extension (142)
python3 -I tools/dc/zone144.py build --cdi $CDI --gdi GDI_DIR                        # Temple et Vaisseau (144)
python3 -I tools/dc/enemy145.py --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # Dolmolm (145)
python3 -I tools/dc/weapon146.py build --cdi $CDI --gc disc/GPOP8P.iso --gdi GDI_DIR   # DARK BRIDGE (146)
python3 -I tools/dc/zone148.py build --cdi $CDI --gdi GDI_DIR                        # zone 0x12 (148)
python3 -I tools/dc/zone152.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # jungle04 GC en zone 0x12 (152)
python3 -I tools/dc/zone154.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # Montagne avec ses vrais ennemis Ep2 (154)
python3 -I tools/dc/zone161.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, corrigée, avec les cadres arrondis (161)
python3 -I tools/dc/zone163.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, avec ses objets GC : porte, pièges, caisses (163)
python3 -I tools/dc/zone164.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, avec ses quatre parcours et un guide en ville (164)
python3 -I tools/dc/zone165.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, avec ses rochers et son herbe (165)
python3 -I tools/dc/zone166.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus Jungle Nord et Centre de contrôle (166)
python3 -I tools/dc/zone167.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus une quête : Jungle Est et Côte, Mericarol, Gi Gue (167)
python3 -I tools/dc/zone168.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus le Gal Gryphon dans son arène (168)
python3 -I tools/dc/zone169.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus la grande porte, le brouillard et le radar réparé (169)
python3 -I tools/dc/zone171.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus l'interface de combat GC (171)
python3 -I tools/dc/zone172.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus le décor de l'arène du Gal Gryphon (172)
python3 -I tools/dc/zone173.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus Barba Ray et son tunnel (173)
python3 -I tools/dc/zone174.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus le Gol Dragon et son arène (174)
python3 -I tools/dc/zone175.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus le Temple Alpha et Beta (175)
python3 -I tools/dc/zone182.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus le Vaisseau Alpha et Beta (182)
python3 -I tools/dc/zone184.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus la Tour (184), placements lus dans newserv
python3 -I tools/dc/items176.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus 109 objets des épisodes 1 et 2 (176, 178, 179, 183, 185 à 189, 200, 201), les 6 unités Cure/… (177) et le butin de l'épisode 2 (202) les 48 anneaux de couleur (203) les outils de combinaison hors zone (205) les objets de collection (206) six boucliers à modèle GC (207), les cellules de mag et le Christmas Present (208), les neuf mags du niveau 100 (209), FATSIA (210), Parasitic gene "Flow" (211), DARK FLOW et DARK METEOR (212)
python3 -I tools/dc/zone190.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # tout ce qui précède, plus le choix de l'épisode hors ligne (190)
python3 -I tools/dc/zone192.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, code des trois boss chargé à la demande (192)
python3 -I tools/dc/zone193.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus Olga Flow à l'étage 0xD (193)
python3 -I tools/dc/zone194.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus le Labo à l'étage 0 de l'épisode 2 (194)
python3 -I tools/dc/zone195.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus la progression de l'épisode 2 (195)
python3 -I tools/dc/zone196.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus l'épisode 2 en ligne (196)
python3 -I tools/dc/zone197.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus les ressources par étage (197)
python3 -I tools/dc/zone199.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus les Fonds marins (199)
python3 -I tools/dc/zone230.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus le Dolmolm (230)
python3 -I tools/dc/zone231.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # la même, plus Objets (215) et le Morfos (231)
python3 -I tools/dc/progress155.py build --cdi $CDI --gdi GDI_DIR                   # progression en ligne gardée hors ligne (155)
python3 -I tools/dc/progress156.py build --cdi $CDI --gdi GDI_DIR                   # même code, exécutable patché sans extension (156)
python3 -I tools/dc/connect157.py build --cdi $CDI --gdi GDI_DIR [--connexion 2] [--with-156]  # connexion rapide (157)
python3 -I tools/dc/npc170.py build --cdi $CDI --gdi GDI_DIR [--patchs …] --with-156 --with-157  # PNJ équipiers et patchs solo (170)
python3 -I tools/dc/chrono180.py build --cdi $CDI --gdi GDI_DIR [--sans-npc] --with-156 --with-157  # temps par image à l'écran (180)
python3 -I tools/dc/murs180.py build --cdi $CDI --gdi GDI_DIR [--chrono] [--sans-npc] --with-156 --with-157  # test des murs plus rapide (180)
python3 -I tools/dc/version181.py build --cdi $CDI --gdi GDI_DIR --with-156 --with-157  # disque « V2.5 », numéro 0x2A (181, docs/dc/303)
python3 -I tools/dc/ui159.py build --cdi $CDI --gc disc/extract/files --gdi GDI_DIR      # cadres de fenêtres arrondis d'Ep1&2 (159)
```

`--out FICHIER.cdi` à la place de `--gdi` donne un CDI. Docs : [docs/dc/](dc/) (247 extension, 254 GDI, 255 première zone Ep2, 256 vrais ennemis Ep2, 257 progression partagée, 258 patch SH-4 de la progression, 259 connexion rapide, 260 suite de tests, 261 cadres arrondis, 262 comparaison et invariants, 263 invariants de la sauvegarde, 264 Montagne corrigée, 265 jeu piloté dans Flycast, 266 objets de la Montagne, 267 ses quatre parcours, 268 ses rochers et son herbe…).
`zone152.py`, `zone154.py` et `connect157.py` n'ont que `--gdi`. `zone154.py selftest --work DIR` : la partie code, sans disque. `progress155.py --selftest DIR` : idem. `connect157.py selftest --work DIR [--gdi DIR/disc.gdi]` : essai `qemu-sh4`.

**Patch client newserv** (phase 156) : `patches/newserv/ProgressionOnlineToOffline.s` (version 2OEF), produit par
`python3 -I tools/dc/progress156.py newserv` ; essai `progress156.py selftest --work DIR [--gdi DIR/disc.gdi]`.
À copier dans `system/client-functions/` de newserv, puis l'activer (`AutoPatches` ou menu Patches) :
docs/dc/258 §2.5. De même, `NpcCompanions.s` (phase 170, PNJ équipiers) : `npc170.py newserv`, docs/dc/290 ; `FrameTimes.s` (phase 180, temps par image) : `chrono180.py newserv`, docs/dc/300.

## Tests de la V2 et des patchs

Optimisations (phase 180, docs/dc/301) : `python3 tests/profil.py` (coût des scènes), `python3 tests/jumeaux.py --image X.bin`
(même jeu, pas plus lent ?).

```
python3 tests/run.py -j 6            # rapide (environ 20 s)
python3 tests/run.py --slow -j 8     # avec les images reconstruites (environ 1 min 40, 7 Go de disque)
```

Voir [docs/dc/260](dc/260-tests-v2.md).

Vérifier un exécutable modifié (comparaison à l'original, invariants, ce que les tests n'ont pas vu) :

```sh
python3 tests/run.py --image MON_EXE.bin --changements MES_CHANGEMENTS.json -j 12
```

Voir [docs/dc/262](dc/262-invariants-1.md).

Bancs en jeu (`tests/jeu/`) : ils lancent par défaut le **Flycast strict**, qui s'arrête sur les fautes qu'une vraie console refuse
(phase 484). À construire une fois : `tests/jeu/flycast_strict/construire.sh`. Flycast ordinaire : `PSO_FLYCAST=normal`. Voir
[tests/jeu/flycast_strict/README.md](../tests/jeu/flycast_strict/README.md) et [docs/dc/630](dc/630-gel-console.md).

Alignement (phase 503, [docs/dc/649](dc/649-garde-fous-alignement.md)) : `python3 -I tools/convert/alignement.py IMAGE.gdi` contrôle les
données d'une image ; `python3 tools/dc/decalages503.py` contrôle les décalages écrits dans les structures de `ext/` ;
`zone249.py build … --filet-alignement` ajoute le filet à l'exécution (prototype, absent par défaut).

Banc GC ↔ DC (phase 220, docs/dc/342) : `python3 tests/jeu/banc_gc_dc.py NOM` (Dolphin puis Flycast, même personnage,
même étage, relevés et écarts) ; `tests/jeu/dolphin.py` (Dolphin sans fenêtre, mémoire par GDB, manette par tube),
`tools/fiche_gc_dc.py` (fiche de personnage GC → DC), `tests/jeu/carte_gc.py` (carte GPOP).

Essais à faire à la main : [docs/TODO-essais.md](TODO-essais.md). Plan des tests de non-régression :
[specs/160-invariants/plan.md](../specs/160-invariants/plan.md).
