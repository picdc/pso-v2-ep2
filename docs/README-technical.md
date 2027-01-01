# pso-v2-ep2 — porting content from PSO Ep1&2 (GameCube) to PSO Ver.2 (Dreamcast)

The rest of the documentation (docs/, specs/, journal) is in French. French version of this page: [README-technique.md](README-technique.md).

This folder prepares the import of content from **PSO Episode I & II** (GameCube, European version
`GPOP8P`) into **PSO Ver.2** Dreamcast (US, Enhancement Pack): interface improvements,
items, then Episode II areas and enemies. It also prepares the **linking** of a
complete DC binary from the decompilation.

It contains no data from the GC disc or the DC disc. Only the tools, the analyses
(names, sizes, addresses) and the documents are versioned.

## Links

| Link | Target | Useful content |
|---|---|---|
| [`decomp/`](../decomp/) | `../pso-v2-decomp` | DC decompilation: `CLAUDE.md`, `docs/243-bilan-projet.md`, `symbols/`, `tools/relink.sh`, `tools/pointers.py` |
| [`arch/`](../arch/) | `../pso-v2-decomp/docs/arch` | DC game architecture for patching: [index](../arch/00-index-modifier.md), [engine](../arch/10-moteur.md), [files](../arch/11-fichiers.md), [rendering](../arch/12-rendu.md), [enemies](../arch/32-ennemis.md), [items](../arch/33-objets.md), [maps](../arch/35-cartes.md), [menus](../arch/37-menus.md), [SH-4 patch](../arch/40-patch-sh4.md), [recipe](../arch/41-patch-recette.md) |
| [`solo/`](../solo/) | `../pso-v2-solo-playground` | solo mod: [project.md](../solo/project.md), [memory map](../solo/docs/pso-v2-memory-layout.md), [custom CDI](../solo/docs/build-custom-cdi.md), patches [NoWeaponDrop](../solo/docs/no-weapon-drop-patch-writeup.md) and [ExpShare](../solo/docs/exp-share-patch-session.md), [NPCs](../solo/docs/pso-v2-npc-full-reference.md) |
| `decomp/tools/external/pso-gc` | GC decompilation (US, no license) | GC class and function names: **facts only** |
| `decomp/tools/external/pso-solo-enhancement/newserv` | server (no license) | table formats, client patches: **facts only** |

## Layout

- `disc/` (outside the repository): `rvz/` (dump), `GPOP8P.iso` (decoded GCM), `extract/sys`, `extract/files`.
- `tools/`: `rvz_extract.py`, `gcm_extract.py`; `ghidra_gc/`: Ghidra export of `PsoV3.dol`
  (`run.sh`, Gekko language, import, naming and export scripts).
- `tools/match/`: GC ↔ DC matcher (`match.py`, `evaluate.py`, `fields.py`).
- `tools/convert/`: GC → DC converters (PRS, AFS, GSL, BML, NJ, NJM, GVM → PVM, ItemPMT,
  texts, GJ → chunk, maps, MusyX sound effects → MLT), CLI `cli.py`, tests `tests/` (F1 to F8).
- `tools/dc/`: DC-side tools (moved from pso-v2-decomp on 2026-12-12): patch and CDI (`make_patch.py`,
  `cdi_patch.py`, `cdi_iso.py`), code extension (`extension.py`, `ext_stub.s`), content (`zone144.py`,
  `enemy145.py`, `weapon146.py`), table relocation (`relocate.py`, `zone148.py`), GDI image (`gdi_build.py`),
  newserv client patch (`newserv_patch.py`, `progress156.py`).
- `patches/newserv/`: client patches for newserv (our own text, produced by the tools).
- `ext/`: manifests and C++ sources of the extensions (`demo142`, `ui143`, `enemy145`, `weapon146`, `zones148`).
- `docs/dc/`: docs for phases 140 and 142–149 (original pso-v2-decomp numbers); `specs/`: their specs.
- `build/` (outside the repository): `decomp/`, the decompiled C of the GC game produced by `tools/ghidra_gc/run.sh`.
- `analysis/`: lists taken from the executables and the disc (`gc-files.tsv`, `classes-*.txt`,
  `gc-functions.tsv`: the 27,278 GC functions of the Ghidra export; `gc-dc-match.tsv`: 8,360
  GC ↔ DC function pairs; `gc-dc-fields.tsv`: GC → DC field offsets…).
- `docs/`:
  - [00-plan](00-plan.md): the work items and their order;
  - [01-disque-gc](01-disque-gc.md): dump, decoding, content;
  - [02-formats-gc-dc](02-formats-gc-dc.md): data formats and conversion;
  - [03-code-gc-dc](03-code-gc-dc.md): GC code, DC code, existing decompilations;
  - [04-edition-des-liens](04-edition-des-liens.md): producing a DC binary from the decompilation;
  - [05-export-ghidra-gc](05-export-ghidra-gc.md): Ghidra export of `PsoV3.dol` (M1);
  - [06-appariement-gc-dc](06-appariement-gc-dc.md): GC ↔ DC functions and fields (M2, M3);
  - [07-convertisseurs](07-convertisseurs.md): GC → DC converters (F1 to F5);
  - [08-gj](08-gj.md): GJ format (Ninja GC) and conversion to Ninja chunk (F6);
  - [09-cartes](09-cartes.md): maps `n.rel`, `d.rel`, `c.rel`, `t.rel`, `r.rel`, `.tam` (F7);
  - [10-sons](10-sons.md): MusyX sound effects (GC) → MLT banks (DC) (F8).
  - [14-newserv-contenu-ajoute](14-newserv-contenu-ajoute.md): what newserv accepts from a modified game.
  - [15-quetes-labo](15-quetes-labo.md): the 18 Lab quests, what is missing for each one.
  - [16-butin-temple](16-butin-temple.md): the 28 VR Temple rare items missing from Ver.2, one sheet per item.
- [docs/17-objets-absents.md](17-objets-absents.md): all GC items missing from Ver.2, area by area and outside areas, with their
  location in `PsoV3.dol` (list: `analysis/objets-absents.tsv`).
- [docs/18-choix-episode.md](18-choix-episode.md): plan (not started) to choose episode 1 or 2 offline.
- [docs/19-portage-gc-vers-dc.md](19-portage-gc-vers-dc.md): study and plan for the reverse direction, the GameCube game ported to Dreamcast.
- [docs/20-regles-gc.md](20-regles-gc.md): inventory of the GameCube game rules that differ from Ver.2, with an opinion on each one.
- [docs/21-coordination.md](21-coordination.md): split of the work between sessions (areas, items, rules), order, shared limits.
- [docs/22-ep2-en-ligne-pnj.md](22-ep2-en-ligne-pnj.md): study, playing episode 2 online alone with the newserv NPCs.

## Files to provide

The repository contains no game file. Without them, the test suite passes: the affected tests are skipped, and it ends with
the list of what is missing. Details: [docs/dc/625](dc/625-preparer-publication.md).

The three repositories sit side by side, under these names (the `decomp`, `arch` and `solo` links depend on it): `pso-v2-ep2`,
`pso-v2-decomp`, `pso-v2-solo-playground`.

| File | Default location | Variable |
|---|---|---|
| CDI of the DC game, "Enhancement Pack" | `disc/dc/ep.cdi` | `PSO_CDI` |
| CDI of the original DC game | `disc/dc/v2.cdi` | `PSO_CDI_V2` |
| GameCube disc Ep1&2, Europe | `disc/GPOP8P.iso`, extracted into `disc/extract/` (below) | — |
| Decoded and relinked DC executables, memory image | `decomp/build/`, produced by the `pso-v2-decomp` tools (see its README) | — |
| Compilers, pso-gc | `decomp/tools/external/` (same README) | — |
| Recompiled game sources (`pso-v2-decomp` proofs) | `decomp/tests/mwshc/`, **not distributed** | — |
| newserv quests and tables | `decomp/tools/external/pso-solo-enhancement/newserv/`: a separate clone | — |
| Compiled newserv, to play online | folder with `newserv/` (sources) and `build-newserv/newserv` | `PSO_NEWSERV` |
| Test scratch folder | `../scratch/p158/work` | `PSO_WORK` |

`gcc`, `qemu-sh4`, the `sh-elf-*` binutils, Flycast, Dolphin and Xvfb are used by part of the tests; if they are missing, that part is skipped.

**Building the extensions, and the images that contain them, requires `decomp/tests/mwshc/`**: `tools/dc/extension.py` recompiles game functions from
these sources. The public `pso-v2-decomp` repository does not contain them. Without them, you can read `ext/`, `specs/` and `docs/`, but not build:
the tests that build are skipped.

## Reproducing the extraction

```sh
mkdir -p disc/rvz && unzip "Phantasy Star Online Episode I II (Europe) (EnJaFrDeEs).zip" -d disc/rvz
python3 -I tools/rvz_extract.py disc/rvz/*.rvz disc/GPOP8P.iso
python3 -I tools/gcm_extract.py disc/GPOP8P.iso disc/extract
```

## GC Ghidra export (M1)

```sh
tools/ghidra_gc/run.sh   # ~2 min: analysis/gc-functions.tsv and build/decomp/ (outside the repository)
```

See [docs/05-export-ghidra-gc.md](05-export-ghidra-gc.md).

## GC ↔ DC matching (M2, M3)

```sh
python3 -I tools/match/match.py      # ~45 s: analysis/gc-dc-match.tsv
python3 -I tools/match/evaluate.py   # check against the pso-gc names
python3 -I tools/match/fields.py     # analysis/gc-dc-fields.tsv
tools/ghidra_gc/run.sh               # applies the dc_match names to the export
```

See [docs/06-appariement-gc-dc.md](06-appariement-gc-dc.md).

## GC → DC converters (F1 to F6)

```sh
python3 -I tools/convert/cli.py conv GC.bml SORTIE.BML        # .nj .gj .njm .gvm .gvr .bml .gsl .afs
python3 -I tools/convert/tests/test_roundtrip.py DOSSIER_DC   # byte-exact round trips
```

```sh
python3 -I tools/convert/cli.py gj2nj MODÈLE.gj SORTIE.nj --png contrôle.png   # GJ -> chunk (F6)
python3 -I tools/convert/tests/test_gj.py disc/extract/files DOSSIER_DC BROUILLON
python3 -I tools/convert/cli.py map disc/extract/files/Scene map_jungle01_00 SORTIE/   # map (F7); shared models by default, --no-share for one model per object (198)
python3 -I tools/convert/tests/test_maps.py disc/extract/files DOSSIER_DC BROUILLON
python3 -I tools/convert/cli.py se-add DC/SE_DUEL01.MLT GC/sound.bin GC/PsoV3.dol SORTIE.MLT \
    --set 16 --ids 0x4003AD00,0x4003A801       # GC sound effects -> DC bank (F8)
python3 -I tools/convert/tests/test_sound.py DOSSIER_DC disc/extract/files BROUILLON
```

See [docs/07-convertisseurs.md](07-convertisseurs.md), [docs/08-gj.md](08-gj.md), [docs/09-cartes.md](09-cartes.md) and [docs/10-sons.md](10-sons.md).

## DC images (phases 140, 142–149, 152, 154–157, 159, 161, 163–175)

From the root of this repository, after `decomp/tools/relink.sh` (relink A, sha1 `cf11fa9e…`):

```sh
CDI=disc/dc/ep.cdi      # or $PSO_CDI
python3 -I tools/dc/gdi_build.py build --cdi $CDI --out ../scratch/pNNN/base          # base GDI (phase 149)
python3 -I tools/dc/extension.py ext/demo142/ext.json --out DIR --cdi $CDI --gdi GDI_DIR  # extension (142)
python3 -I tools/dc/zone144.py build --cdi $CDI --gdi GDI_DIR                        # Temple and Spaceship (144)
python3 -I tools/dc/enemy145.py --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # Dolmolm (145)
python3 -I tools/dc/weapon146.py build --cdi $CDI --gc disc/GPOP8P.iso --gdi GDI_DIR   # DARK BRIDGE (146)
python3 -I tools/dc/zone148.py build --cdi $CDI --gdi GDI_DIR                        # area 0x12 (148)
python3 -I tools/dc/zone152.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # GC jungle04 as area 0x12 (152)
python3 -I tools/dc/zone154.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # Mountain with its real Ep2 enemies (154)
python3 -I tools/dc/zone161.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, fixed, with the rounded windows (161)
python3 -I tools/dc/zone163.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, with its GC objects: door, traps, boxes (163)
python3 -I tools/dc/zone164.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, with its four routes and a guide in town (164)
python3 -I tools/dc/zone165.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, with its rocks and its grass (165)
python3 -I tools/dc/zone166.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus Jungle North and Central Control Area (166)
python3 -I tools/dc/zone167.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus a quest: Jungle East and Seaside, Mericarol, Gi Gue (167)
python3 -I tools/dc/zone168.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus Gal Gryphon in its arena (168)
python3 -I tools/dc/zone169.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus the large door, the fog and the fixed radar (169)
python3 -I tools/dc/zone171.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus the GC battle interface (171)
python3 -I tools/dc/zone172.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus the scenery of the Gal Gryphon arena (172)
python3 -I tools/dc/zone173.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus Barba Ray and its tunnel (173)
python3 -I tools/dc/zone174.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus Gol Dragon and its arena (174)
python3 -I tools/dc/zone175.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus Temple Alpha and Beta (175)
python3 -I tools/dc/zone182.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus Spaceship Alpha and Beta (182)
python3 -I tools/dc/zone184.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus the Tower (184), placements read from newserv
python3 -I tools/dc/items176.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus 109 items from episodes 1 and 2 (176, 178, 179, 183, 185 to 189, 200, 201), the 6 Cure/… units (177) and the episode 2 drops (202) the 48 colored rings (203) the combination tools outside areas (205) the collection items (206) six shields with a GC model (207), the mag cells and the Christmas Present (208), the nine level 100 mags (209), FATSIA (210), Parasitic gene "Flow" (211), DARK FLOW and DARK METEOR (212)
python3 -I tools/dc/zone190.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # all of the above, plus the offline episode choice (190)
python3 -I tools/dc/zone192.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, code of the three bosses loaded on demand (192)
python3 -I tools/dc/zone193.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus Olga Flow on floor 0xD (193)
python3 -I tools/dc/zone194.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus the Lab on floor 0 of episode 2 (194)
python3 -I tools/dc/zone195.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus episode 2 progression (195)
python3 -I tools/dc/zone196.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus episode 2 online (196)
python3 -I tools/dc/zone197.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus per-floor resources (197)
python3 -I tools/dc/zone199.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus the Seabed (199)
python3 -I tools/dc/zone230.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus Dolmolm (230)
python3 -I tools/dc/zone231.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR  # the same, plus Items (215) and Morfos (231)
python3 -I tools/dc/progress155.py build --cdi $CDI --gdi GDI_DIR                   # online progression kept offline (155)
python3 -I tools/dc/progress156.py build --cdi $CDI --gdi GDI_DIR                   # same code, executable patched without extension (156)
python3 -I tools/dc/connect157.py build --cdi $CDI --gdi GDI_DIR [--connexion 2] [--with-156]  # quick connection (157)
python3 -I tools/dc/npc170.py build --cdi $CDI --gdi GDI_DIR [--patchs …] --with-156 --with-157  # NPC companions and solo patches (170)
python3 -I tools/dc/chrono180.py build --cdi $CDI --gdi GDI_DIR [--sans-npc] --with-156 --with-157  # frame times on screen (180)
python3 -I tools/dc/murs180.py build --cdi $CDI --gdi GDI_DIR [--chrono] [--sans-npc] --with-156 --with-157  # faster wall test (180)
python3 -I tools/dc/version181.py build --cdi $CDI --gdi GDI_DIR --with-156 --with-157  # "V2.5" disc, number 0x2A (181, docs/dc/303)
python3 -I tools/dc/ui159.py build --cdi $CDI --gc disc/extract/files --gdi GDI_DIR      # Ep1&2 rounded window frames (159)
```

`--out FILE.cdi` instead of `--gdi` produces a CDI. Docs: [docs/dc/](dc/) (247 extension, 254 GDI, 255 first Ep2 area, 256 real Ep2 enemies, 257 shared progression, 258 SH-4 patch of the progression, 259 quick connection, 260 test suite, 261 rounded windows, 262 comparison and invariants, 263 save file invariants, 264 fixed Mountain, 265 game driven in Flycast, 266 Mountain objects, 267 its four routes, 268 its rocks and its grass…).
`zone152.py`, `zone154.py` and `connect157.py` only have `--gdi`. `zone154.py selftest --work DIR`: the code part, without a disc. `progress155.py --selftest DIR`: same. `connect157.py selftest --work DIR [--gdi DIR/disc.gdi]`: `qemu-sh4` test.

**newserv client patch** (phase 156): `patches/newserv/ProgressionOnlineToOffline.s` (version 2OEF), produced by
`python3 -I tools/dc/progress156.py newserv`; test `progress156.py selftest --work DIR [--gdi DIR/disc.gdi]`.
Copy it into newserv's `system/client-functions/`, then enable it (`AutoPatches` or Patches menu):
docs/dc/258 §2.5. Likewise, `NpcCompanions.s` (phase 170, NPC companions): `npc170.py newserv`, docs/dc/290; `FrameTimes.s` (phase 180, frame times): `chrono180.py newserv`, docs/dc/300.

## Tests of V2 and of the patches

Optimizations (phase 180, docs/dc/301): `python3 tests/profil.py` (cost of the scenes), `python3 tests/jumeaux.py --image X.bin`
(same game, not slower?).

```
python3 tests/run.py -j 6            # quick (about 20 s)
python3 tests/run.py --slow -j 8     # with the rebuilt images (about 1 min 40, 7 GB of disk)
```

See [docs/dc/260](dc/260-tests-v2.md).

Checking a modified executable (comparison with the original, invariants, what the tests did not see):

```sh
python3 tests/run.py --image MON_EXE.bin --changements MES_CHANGEMENTS.json -j 12
```

See [docs/dc/262](dc/262-invariants-1.md).

In-game benches (`tests/jeu/`): by default they run the **strict Flycast**, which stops on the faults a real console rejects
(phase 484). Build it once: `tests/jeu/flycast_strict/construire.sh`. Ordinary Flycast: `PSO_FLYCAST=normal`. See
[tests/jeu/flycast_strict/README.md](../tests/jeu/flycast_strict/README.md) and [docs/dc/630](dc/630-gel-console.md).

GC ↔ DC bench (phase 220, docs/dc/342): `python3 tests/jeu/banc_gc_dc.py NOM` (Dolphin then Flycast, same character,
same floor, readings and differences); `tests/jeu/dolphin.py` (Dolphin without a window, memory through GDB, controller through a pipe),
`tools/fiche_gc_dc.py` (GC → DC character sheet), `tests/jeu/carte_gc.py` (GPOP map).

Tests to do by hand: [docs/TODO-essais.md](TODO-essais.md). Non-regression test plan:
[specs/160-invariants/plan.md](../specs/160-invariants/plan.md).
