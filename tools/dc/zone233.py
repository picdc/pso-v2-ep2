#!/usr/bin/env python3
"""Phase 233 (docs/dc/353-temple-vaisseau-02.md) : cartes _02 du Temple et du Vaisseau.

  python3 -I tools/dc/zone233.py build --cdi IMAGE.cdi --gdi DIR/disc.gdi --gc-files DIR [--work DIR]

Reprend tools/dc/zone231.py. Quatre variantes de plus dans la zone 0x12 : 23, 24 (map_ruins01_02, map_ruins02_02), 25, 26
(map_space01_02, map_space02_02). Init de zone : celles des phases 175 et 182, qui les acceptent. Le GC n'a pas de
placements _02 pour le jeu libre (gsl_set_*.gsl) : ces cartes ne servent qu'aux quêtes 5-3 et 6-3 (423, 428), qui les
désignent par la table des étages de la quête (quêtes du Labo, Objets). Le jeu libre ne change pas.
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


zone231 = _load("zone231")
zone199, zone154, zone161 = zone231.zone199, zone231.zone154, zone231.zone161
zone175, zone182, zone190 = zone199.zone175, _load("zone182"), zone199.zone190

TEMPLE, SPACE = ["map_ruins01_02", "map_ruins02_02"], ["map_space01_02", "map_space02_02"]
MAPS = TEMPLE + SPACE
FIRST, LIGHTS = 23, [0x13, 0x14, 0x15, 0x16]            # zones GC de la lumière, comme _00 et _01
def configure(work, gc=None):
    zone231.configure(work, gc)
    zone154.EXTRA_MAPS = zone154.EXTRA_MAPS + [(m[:-3], m) for m in MAPS]
    zone154.LIGHT_ZONES = zone154.LIGHT_ZONES + LIGHTS
    if len(zone154.LIGHT_ZONES) != FIRST + len(MAPS):
        raise SystemExit(f"variantes {FIRST} à {FIRST + len(MAPS) - 1} attendues, {len(zone154.LIGHT_ZONES)} lumières")
    zone154.NO_SKY.add(TEMPLE[0])                         # comme map_ruins01_00 et _01 (phase 175)
    zone154.STILL_SKY.update(MAPS[1:])
    zone154.MAP_ARGS.update({m: ("--split-floor", zone175.SPLIT) for m in MAPS})


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone233-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
