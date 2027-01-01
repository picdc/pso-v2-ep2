# PSO Episode I & II content on Dreamcast

This project brings the content of **Phantasy Star Online Episode I & II** (GameCube) to
**Phantasy Star Online Ver.2** on Dreamcast (US, Enhancement Pack). The result is a GD-ROM image
(GDI) that runs on a real Dreamcast or in an emulator, offline or online with a
[newserv](https://github.com/picdc/newserv) server.

The original Dreamcast executable is kept as is. New code and data are added on top of it, through a
code extension loaded in RAM and build options. The GameCube code is never copied: it is read and
rewritten for the Dreamcast CPU (SH-4).

**The drop tables are not the original ones**: they are redesigned for solo play, so that one
player with NPC partners can find every item (see [Drops](#drops-tables-redesigned-for-solo-play)).

**This repository contains no game data.** It holds only tools, analyses (names, sizes, addresses)
and documentation. You need your own discs to build an image.

> Status: the port is complete and tested in emulators (Flycast, and Dolphin for comparison with the
> GameCube). Testing on a real console has started. This README and the technical README
> ([docs/README-technical.md](docs/README-technical.md)) are in English. The rest of the
> documentation (docs/, specs/, journal) is in French.

## Screenshots

All screenshots come from the Flycast emulator.

| | |
|---|---|
| ![Title screen: PHANTASY STAR ONLINE EPISODE I&II, DREAMCAST EDITION](docs/images/title-screen.png) | ![Seaside, an Episode 2 area](docs/images/seaside.png) |
| Title screen | Seaside, one of the Episode 2 areas |
| ![Olga Flow, first form](docs/images/olga-flow.png) | ![Recruiting a partner at the quest counter](docs/images/npc-recruitment.png) |
| Olga Flow (first form), Episode 2 final boss | Recruiting an NPC partner at the quest counter |

![The three GameCube classes at character creation: HUcaseal, FOmar, RAmarl](docs/images/gamecube-classes.png)
*The three GameCube classes at character creation: HUcaseal, FOmar and RAmarl (French text).*

## Features

### Episode 2

- **Episode choice** offline, as on GameCube, and free play in every Episode 2 area.
- **Areas**: VR Temple and VR Spaceship (Alpha and Beta), Central Control Area, Jungle North and East,
  Mountain, Seaside (day and night), Seabed upper and lower levels, the Tower, and the Lab as the
  Episode 2 city.
- **Enemies**: every Episode 2 family, from Gibbon to Morfos, with GameCube stats in all four
  difficulties.
- **Bosses**: Barba Ray, Gol Dragon, Gal Gryphon, Olga Flow, and Epsilon in the Tower.
- **The Lab**: its counters, its NPCs with their GameCube dialogues, and its 18 quests. Episode 2
  progression opens areas in the same order as on GameCube.

### Drops: tables redesigned for solo play

**The drop tables are not the original ones.** They are a new version, designed so that a
single player (with NPC partners) can find every item. The GameCube Episode I & II tables are the
starting point, then:

- **One class per section ID.** Three section IDs drop hunter gear, three ranger gear, three force
  gear (Whitill drops everything). Each class section holds every weapon of that class and every
  neutral item, in both episodes. No rare is left out.
- **Several rares per monster.** A monster has a list of rares instead of a single one. Each rare
  uses the best GameCube rate found for it, capped at 87.5 % per monster.
- **Rares spread over several monsters.** Each rare also drops from three other monsters of the
  same area, so you do not have to farm one enemy. Rares drop about 1.5 times more often (median).
- **One global setting.** A single "rare multiplier" in `ext/rares462/taux.json` makes rares more
  or less rare, for the disc and the server alike.
- The original GameCube tables are still available as a build option (`--butin-sections gc`).

newserv uses the same tables as the disc, so drops are identical offline and online.

### Items and balance

- 324 of the 327 GameCube item codes missing from Ver.2: Episode 2 weapons, S-rank weapons, colored
  rings, level 100 mags, units, combinations, quest items. SEALED J-SWORD unseals into TSUMIKIRI J-SWORD.
- GameCube weapon effects (MAHU cards, projectiles, moving parts).
- **Episode I & II Ultimate balance** for enemies, weapons, players, techniques and stat caps.
- Drop tables redesigned for solo play: see [Drops](#drops-tables-redesigned-for-solo-play) above.
- About 50 small GameCube rules, one build option each (traps, Shifta, meseta on death, tekker,
  Scape Doll, revive at half HP…).

### Classes and interface

- The three GameCube classes, **HUcaseal, FOmar and RAmarl**, with all their outfits.
- GameCube-style interface: rounded windows, battle HUD, team status, scrolling messages, large map,
  in-game menus, title screen and pre-game screens (« EPISODE I&II » logo).

### Solo play with NPCs

- Recruit up to three NPC companions at the quest counter, at the player's level.
- NPCs heal, revive the player, can be revived, and refill their items in town.
- The player gets 80 % of the experience of enemies killed by an NPC.
- No weapon or meseta lost on death.
- Quests: the NPC slots a quest needs are kept free; recruiting works during offline quests too.

### Online (« V2.5 »)

- The disc reports itself as a distinct version (0x2A), so that newserv keeps these players apart
  from original Ver.2 players.
- Episode 2 with several players: enemies and bosses are synchronized.
- 61 GameCube quests translated and served online, unlocked one after the other as on GameCube;
  locked quests stay hidden.
- Drops can be generated by the server with the disc's own tables.
- Quick connection: one button on ONLINE MODE starts dialing with the first complete ISP setting.
- No item or meseta lost when an online game is cut off.

### Save file

- A new 20-block save file (`PSO_V25__SYS`) next to the original one: 200-slot bank, materials, quest
  counters. The original file is converted, not erased, and the original disc still reads it.

## What was left out

- Split-screen multiplayer: too heavy for the Dreamcast.
- Episode 3 (card game): a different game.
- Some GameCube graphics effects (water refraction, indirect textures): simplified, because the
  Dreamcast GPU has no equivalent.
- The Jungle capsule and gift wrapping at Gallon's Shop: they need features Ver.2 does not have.

## Main technical limits

The real limit was not the RAM but the graphics chip: Episode 2 maps send far more polygons than
Ver.2 maps. Draw distance, culling and fog were tuned map by map. Other limits and their workarounds:

- **Code extension** of 512 KB: enemy and boss code is loaded per area.
- **Area memory** (4.25 MB): shared models, and unused map sections removed in the Seabed.
- **Sound RAM** (2 MB): sounds resampled and sorted by area.

The full list is in the French documentation.

## Repository layout

| Path | Content |
|---|---|
| `tools/` | extraction and conversion tools, GameCube to Dreamcast (models, textures, maps, sounds, tables, quest scripts) |
| `tools/dc/` | Dreamcast-side tools: code extension, patches, disc image builders |
| `ext/` | sources and manifests of the code extension (C++ for the SH-4) |
| `tests/` | test suite: data formats, new code run in `qemu-sh4`, game invariants, scripted games in Flycast |
| `docs/` | documentation: plan, formats, code, one document per phase in `docs/dc/` |
| `specs/` | one specification per phase |

Related repositories:

- [pso-v2-decomp](https://github.com/picdc/pso-v2-decomp): the Dreamcast decompilation this work relies on.
- [pso-v2-solo-improvements](https://github.com/picdc/pso-v2-solo-improvements): the earlier solo mod.
- [newserv](https://github.com/picdc/newserv) (branch `release-code`): the server with V2.5 support.

## Building and testing

You need your own GameCube disc (Episode I & II, Europe) and Dreamcast disc (Ver.2, Enhancement
Pack), plus the outputs of `pso-v2-decomp`. Rebuilding the code extension also needs
recompiled game sources that are not distributed. Without them, you can read the tools, code and
documents, and the tests that need them are skipped.

```sh
python3 tests/run.py -j 6          # quick tests
python3 tests/run.py --slow -j 8   # with rebuilt images and Flycast games
```

Details: [docs/README-technical.md](docs/README-technical.md) (commands, files to provide, build
steps; French version: [docs/README-technique.md](docs/README-technique.md)). The plan, in French:
[docs/00-plan.md](docs/00-plan.md).

## How it was made

This work was done with AI coding agents (Claude), under the author's direction. Every change went
through a specification, a document and the test suite. Each phase is described in
[docs/journal.md](docs/journal.md) and [docs/dc/](docs/dc/).

PSO, its assets and its code belong to SEGA and Sonic Team. This is a fan project. It distributes no
game data.
