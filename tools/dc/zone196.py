#!/usr/bin/env python3
"""Phase 196 (docs/dc/316-ep2-en-ligne.md) : épisode 2 en ligne, seul avec des PNJ (doc 22, lots 1 et 2).

  python3 -I tools/dc/zone196.py build --cdi IMAGE.cdi --gdi DIR/disc.gdi --gc-files DIR [--work DIR]

Reprend tools/dc/zone195.py. ext/zone196 : ligne « Ver.2 Episode 2 » au comptoir et octet episode de C1 ; les mots en ligne des étages et des
placements sont dans ext/zone190.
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


zone195 = _load("zone195")
zone154, zone161 = zone195.zone154, zone195.zone161
EXT = EP2 / "ext" / "zone196"


def configure(work, gc=None):
    zone195.configure(work, gc)
    zone154.INCLUDES.append(EXT / "core.json")


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone196-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
