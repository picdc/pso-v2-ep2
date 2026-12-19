#!/usr/bin/env python3
"""Phase 165 (docs/dc/268-montagne-rochers.md) : les quatre parcours de la Montagne, avec leurs rochers et leur herbe.

  python3 -I tools/dc/zone165.py build --cdi CDI --gc-files DIR --gdi DIR [--work DIR]
  python3 -I tools/dc/zone165.py selftest --work DIR

Reprend tools/dc/zone164.py. Ajoute ext/zone165 : rochers 0x0206 à 0x0208 (deux tailles barrent un passage jusqu'à un
interrupteur) et herbe 0x0209.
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


zone164 = _load("zone164")
zone163, zone161, zone154, zone152 = zone164.zone163, zone164.zone161, zone164.zone154, zone164.zone152

CREATE = [(0x0206, "ext165_rock_s_create"), (0x0207, "ext165_rock_m_create"), (0x0208, "ext165_rock_l_create"),
          (0x0209, "ext165_grass_create")]
EXTRA_SE = [(0x4BC19, "rocher brisé")]           # 0x30075, SE_ROCK de rocks165.cpp


def configure(work, gc=None):
    zone163.SRCS = zone163.SRCS + [EP2 / "ext" / "zone165" / "rocks165.cpp"]
    zone163.ASSET_TABLE = "ext165_object_assets"
    zone163.OWN_ASSETS = zone163.OWN_ASSETS + ["ext165_rock", "ext165_grass"]
    zone164.configure(work, gc)
    zone154.INCLUDES.append(EP2 / "ext" / "zone165" / "core.json")
    zone154.OBJ_CREATE = zone154.OBJ_CREATE + CREATE
    zone154.EXTRA_SE = zone154.EXTRA_SE + EXTRA_SE
    zone152.OBJECTS.update({t: (t, "keep") for t, _ in CREATE})
    zone154.QUEST.long = zone154.QUEST.long.replace("phase 164", "phase 165")


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone165-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
