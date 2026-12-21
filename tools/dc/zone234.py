#!/usr/bin/env python3
"""Phase 234 (docs/dc/354-module-fonds-marins.md) : code du Dolmolm et du Morfos dans le module des Fonds marins.

  python3 -I tools/dc/zone234.py build --cdi IMAGE.cdi --gdi DIR/disc.gdi --gc-files DIR [--work DIR]

Reprend tools/dc/zone216.py (Objets : quêtes du Labo), qui reprend zone233. Le chargeur (phase 192) ne tient qu'un module à la fois ; celui des Fonds marins est
ZONE215_CODE (Objets), chargé par ext215_area_init avant ext230_area_init et ext231 (Morfos), libéré après eux. On y ajoute
les sources des phases 230 et 231 qui ne servent qu'aux Fonds marins : la clé « modules » d'un manifeste inclus s'ajoute à
celle du même nom (tools/dc/extension.py). Restent résidents : ext230_dolm_create et ext231 (aiguillage, init).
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


zone216 = _load("zone216")
zone233 = zone216.zone233
zone231, zone215 = zone233.zone231, zone233.zone231.zone215
zone154, zone161 = zone233.zone154, zone233.zone161
MODULE = zone215.MODULE                                  # ZONE215_CODE
EXT = EP2 / "ext"
FIXED = [EXT / "zone230" / "bp230.cpp", EXT / "enemy145" / "dolmolm.cpp", EXT / "enemy145" / "move_dc.cpp",
         EXT / "enemy231" / "morfos.cpp"]


def module_sources(work, gc):
    data = pathlib.Path(work) / "d231" / "gc_data231.cpp" if gc else EXT / "enemy231" / "gc_none.cpp"
    return [str(p.resolve()) for p in FIXED] + [str(pathlib.Path(data).resolve())]


def configure(work, gc=None):
    zone216.configure(work, gc)
    srcs = module_sources(work, gc)
    p = pathlib.Path(work) / "module234.json"
    p.write_text(json.dumps({"name": "zone234-module", "comment": "généré par tools/dc/zone234.py", "base": "8CF80000",
                             "limit": "8CFFFC00", "stub_at": "8C296D00", "sources": srcs, "modules": {MODULE: srcs}},
                            indent=1, ensure_ascii=False) + "\n")
    zone154.INCLUDES.append(p)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone234-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
