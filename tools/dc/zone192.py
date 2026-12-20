#!/usr/bin/env python3
"""Phase 192 (docs/dc/312-modules.md) : code des boss chargé à la demande.

Comme zone190.py, plus : le code des trois boss (Gal Gryphon, Barba Ray, Gol Dragon), avec leurs paramètres GC, sort de
l'extension résidente. Chacun devient un module (tools/dc/extension.py, clé "modules"), un fichier de /PSO/EP2 chargé
à l'entrée de son arène par ext/zone192.

  zone192.py build --cdi IMAGE.cdi --gdi DIR/disc.gdi --gc-files DIR [--work DIR]
"""
import importlib.util
import json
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


zone190 = _load("zone190")
zone161, zone154 = zone190.zone161, zone190.zone154

EXT = EP2 / "ext" / "zone192"
# module -> sources ; le nom du fichier (module + ".BIN") est aussi dans ext/zone192/zone192.cpp
MODULES = {
    "ZONE168_CODE": ["ext/enemy168/gryphon.cpp", "ext/enemy168/gryphon_fx.cpp", "ext/enemy168/bp168.cpp", "gc_data168.cpp"],
    "ZONE173_CODE": ["ext/enemy173/barba.cpp", "ext/enemy173/barba_fx.cpp", "ext/enemy173/crawfish.cpp",
                     "ext/enemy173/bp173.cpp", "gc_data173.cpp"],
    "ZONE174_CODE": ["ext/enemy174/goldragon.cpp", "ext/enemy174/goldragon_fx.cpp", "ext/enemy174/bp174.cpp",
                     "gc_data174.cpp"],
}


def modules(work):
    """Sources de chaque module : celles du dépôt, et les données GC générées dans `work`."""
    return {k: [str(EP2 / s if s.startswith("ext/") else pathlib.Path(work) / s) for s in v] for k, v in MODULES.items()}


def configure(work, gc=None):
    zone190.configure(work, gc)
    zone154.ZONE_WORDS["area_table"].update({"1": "&ext192_area_init", "2": "&ext192_area_release"})
    zone154.INCLUDES.append(EXT / "core.json")
    if gc:
        p = pathlib.Path(work) / "modules192.json"
        p.write_text(json.dumps({"name": "zone192-modules", "comment": "généré par tools/dc/zone192.py",
                                 "base": "8CF80000", "limit": "8CFFFC00", "stub_at": "8C296D00",
                                 "modules": modules(work)}, indent=1, ensure_ascii=False) + "\n")
        zone154.INCLUDES.append(p)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone192-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
