#!/usr/bin/env python3
"""Episode II zones with the GameCube combat interface (phase 171, docs/dc/284-interface-combat-gc.md).

Image of phase 169, plus the plates, action palette, radar and menu bars of PSO Ep1&2: code in ext/ui171/, art in ui171.py.

  python3 -I tools/dc/zone171.py build --cdi IN_EP.cdi --gc-files GC_FILES_DIR --gdi DIR [--work DIR]
"""
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parent.parent


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


zone169, ui171 = _load("zone169"), _load("ui171")
zone161, zone154 = zone169.zone161, zone169.zone154
EXT = EP2 / "ext" / "ui171"


def art(base, gc):
    def files(iso, say):
        out = base(iso, say)
        ui159 = zone161.ui159
        sheet, pal = ui159.SHEET, ui159.SHOP_PVP
        out[sheet], out[pal], used = ui171.build_menus(out[sheet], out[pal], gc, ui159)
        say(f"menus GC : barres, lignes choisies et icônes d'état, {used} couleurs sur {ui171.ROOM}")
        out[sheet] = ui171.build(out[sheet], gc)
        say(f"interface de combat GC : {sheet}, textures {', '.join(ui171.NAMES)} ajoutées, {len(out[sheet])} octets")
        out[ui171.RADAR] = ui171.build_radar(iso.read_file(ui171.RADAR), gc)
        return out
    return files


def configure(work, gc=None):
    zone169.configure(work, gc)
    zone154.INCLUDES.append(EXT / "core.json")
    if gc:
        zone154.PATCH_FILES = art(zone154.PATCH_FILES, gc)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone171-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
