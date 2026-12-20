#!/usr/bin/env python3
"""Phase 166 (docs/dc/269-jungle-nord-cca.md) : Jungle Nord et Centre de contrôle, à côté de la Montagne.

  python3 -I tools/dc/zone166.py build --cdi CDI --gc-files DIR --gdi DIR [--work DIR]
  python3 -I tools/dc/zone166.py selftest --work DIR

Reprend tools/dc/zone165.py. Les deux cartes GC (map_jungle02_00, map_jungle01_00) sont deux variantes de plus de la zone
0x12 : mêmes ennemis, mêmes objets, mêmes sons. La texture et la lumière suivent la variante. Trois jeux de placements
hors ligne chacune, un étage par parcours. Le guide demande d'abord la zone, puis le parcours.
"""
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


zone165 = _load("zone165")
zone164, zone161, zone154, zone152 = zone165.zone164, zone165.zone161, zone165.zone154, zone165.zone152

MAPS = [("map_jungle04", "map_jungle04_01"), ("map_jungle02", "map_jungle02_00"), ("map_jungle01", "map_jungle01_00")]
LIGHTS = [0x1A, 0x1A, 0x18, 0x17]        # zone GC de chaque variante : Montagne ×2, Jungle Nord, Centre de contrôle
NORTH = [(f, 2, "map_jungle02_00", f"map_jungle02_0{k}_off") for k, f in enumerate((0x08, 0x07, 0x06))]
CCA = [(f, 3, "map_jungle01_00", f"map_jungle01_0{k}_off") for k, f in enumerate((0x05, 0x04, 0x03))]
AREAS = [("Mountain", 4), ("Jungle North", 3), ("Control Center", 3)]        # nom, nombre de parcours, dans l'ordre
OBJECTS = {0x0090: (0x0090, "keep"),     # TOKeyGenericSw, déjà dans la table du Temple
           0x0019: (0x0002, "warp")}     # TObjWarpBoss (Gal Gryphon) : sortie, le boss n'est pas porté


def guide(a):
    """Script du garde : la zone, puis le parcours."""
    G, n = zone164.GUIDE, len(zone164.ROUTES)
    a.label(G[2])
    a.op("message", G[1], "Where do you want\nto go?")
    a.op("list", zone164.R_PICK, "\n".join([name for name, _k in AREAS] + ["Stay here"]))
    zone164.jump(a, zone164.R_PICK, [60 + i for i in range(len(AREAS))])
    a.op("mesend")
    a.op("ret")
    first = 0
    for i, (_name, k) in enumerate(AREAS):
        go = [40 + first + j for j in range(k)]
        a.label(60 + i)
        if k == 1:                                       # un seul parcours : départ sans deuxième liste
            a.op("mesend")
            a.regs(zone164.R_GO, 0, zone164.ROUTES[first][0])
            a.op("go_floor", zone164.R_GO, zone164.R_GO + 1)
            a.op("ret")
            first += 1
            continue
        a.op("list", zone164.R_PICK, "\n".join([f"Route {j + 1}" for j in range(k)] + ["Any route", "Stay here"]))
        zone164.jump(a, zone164.R_PICK, go + [70 + i])
        a.op("mesend")
        a.op("ret")
        a.label(70 + i)
        a.regs(zone164.R_RAND, 0, k)
        a.op("get_random", zone164.R_RAND, zone164.R_PICK)
        zone164.jump(a, zone164.R_PICK, go)
        a.op("mesend")
        a.op("ret")
        first += k
    if first != n:
        raise SystemExit(f"{first} parcours au menu, {n} dans la quête")
    for k, r in enumerate(zone164.ROUTES):
        a.label(40 + k)
        a.op("mesend")
        a.regs(zone164.R_GO, 0, r[0])
        a.op("go_floor", zone164.R_GO, zone164.R_GO + 1)
        a.op("ret")


def configure(work, gc=None):
    zone165.configure(work, gc)
    zone164.ROUTES = zone164.ROUTES + NORTH + CCA
    zone164.guide = guide
    zone154.EXTRA_MAPS, zone154.LIGHT_ZONES = MAPS, LIGHTS
    zone152.OBJECTS.update(OBJECTS)
    zone154.QUEST.short = "Episode II on the DC:\nMountain, Jungle North\nand Control Center."
    zone154.QUEST.long = ("Talk to the guard near\nthe telepipe gate to pick\nan area and a route. The\n"
                          "warp leads to the\nMountain (phase 166).")


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone166-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
