#!/usr/bin/env python3
"""Phase 195 (docs/dc/315-progression.md) : progression de l'épisode 2 hors ligne.

  python3 -I tools/dc/zone195.py build --cdi IMAGE.cdi --gdi DIR/disc.gdi --gc-files DIR [--work DIR]

Reprend tools/dc/zone194.py. Le masque des zones du téléporteur principal et les drapeaux « atteint » sont dans ext/zone190
(ext190_ep2_mask, ext190_area_init) ; ext/zone195 ajoute la garde de l'arène d'Olga Flow (drapeau 0x52).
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


zone194 = _load("zone194")
zone154, zone161 = zone194.zone154, zone194.zone161
EXT = EP2 / "ext" / "zone195"


def configure(work, gc=None):
    zone194.configure(work, gc)
    zone154.INCLUDES.append(EXT / "core.json")


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone195-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
