#!/usr/bin/env python3
"""Phase 161 (docs/dc/264-montagne-corrigee.md) : la Montagne de la phase 154, corrigée, avec l'interface arrondie.

Même construction que tools/dc/zone154.py (importé), avec :
  - ext/zone161 : modèle des caisses, tampon translucide agrandi et gardé, étage du joueur, nom sous le viseur ;
  - les ressources de cinq ennemis du Temple jamais placés retirées (le tas paie ainsi le tampon) ;
  - les cadres arrondis de la phase 159 (tools/dc/ui159.py : planche, palette, un mot de code).

  python3 -I tools/dc/zone161.py selftest --work DIR
  python3 -I tools/dc/zone161.py build --cdi IN_EP.cdi --gc-files GC_FILES_DIR --gdi DIR [--work DIR]
Les sorties contiennent les deux jeux : hors du dépôt.
"""
import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]


def _load(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


zone154, ui159 = _load("zone154"), _load("ui159")

# Hildebear, Evil Shark, Grass Assassin, Chaos Bringer (création), et leurs chargeurs. Restent : Sinow Beat et
# Delsaber, dont le Sinow Berill et le Gibbles copient la vtable.
DROP_CREATE = ["0x40", "0x63", "0x60", "0xA4"]
DROP_ASSETS = ["0x8C0387FC", "0x8C04CE34", "0x8C0548A8", "0x8C03769C", "0x8C0F491C"]


def core_manifest(work):
    """Copie de ext/zone154/zone154.cpp sans les entrées retirées, et son manifeste."""
    s = (zone154.EXT / "zone154.cpp").read_text(encoding="utf-8")
    for k in DROP_CREATE + DROP_ASSETS:
        hit = [l for l in s.splitlines(True) if l.startswith("    { " + k + ",")]
        if len(hit) != 1:
            raise SystemExit(f"zone154.cpp : entrée {k} trouvée {len(hit)} fois")
        s = s.replace(hit[0], "")
    for name, n, drop in (("ENE_TEMPLE", 6, DROP_CREATE), ("ASSET_TEMPLE", 9, DROP_ASSETS)):
        old = f"#define {name} {n} "
        if s.count(old) != 1:
            raise SystemExit(f"zone154.cpp : {old!r} introuvable")
        s = s.replace(old, f"#define {name} {n - len(drop)} ")
    (work / "zone154_tables.cpp").write_text("// Généré par tools/dc/zone161.py. Ne pas versionner.\n" + s,
                                             encoding="utf-8")
    man = json.loads((zone154.EXT / "core.json").read_text())
    man["sources"] = [str(work / "zone154_tables.cpp")]
    man["include"] = [str((zone154.EXT / x).resolve()) for x in man["include"]]
    p = work / "core154.json"
    p.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    return p


def rounded_ui(gc):
    def files(iso, say):
        src = {n: iso.read_file(n) for n in (ui159.SHEET, ui159.MAIN_PVP, ui159.SHOP_PVP)}
        old, frame = [src[n] for n in (ui159.SHEET, ui159.MAIN_PVP, ui159.SHOP_PVP)], ui159.gc_frame(gc)
        sheet, pvp, used = ui159.compose(*old, frame)
        bad = ui159.verify(*old, sheet, pvp, frame)
        if bad:
            raise SystemExit(f"interface arrondie : {bad[:5]}")
        say(f"interface arrondie (phase 159) : {ui159.SHEET}, {ui159.SHOP_PVP} ({used} couleurs), composées et vérifiées")
        return {ui159.SHEET: sheet, ui159.SHOP_PVP: pvp}
    return files


def configure(work, gc=None):
    zone154.CORE = core_manifest(work)
    zone154.INCLUDES = [EP2 / "ext" / "zone161" / "core.json"]
    zone154.DROP = {int(x, 16) for x in DROP_CREATE + DROP_ASSETS}
    zone154.EDITS = [{"at": f"{ui159.BANK_AT:08X}", "expect": f"{ui159.BANK_OLD:04X}", "value": f"{ui159.BANK_NEW:04X}",
                      "comment": "banque de la texture 1 des fenêtres (phase 159)"}]
    zone154.PATCH_FILES = rounded_ui(gc) if gc else None
    zone154.QUEST.short = "Episode II on the DC:\nthe GC Mountain with\nits real foes."
    zone154.QUEST.long = ("Take the warp near the\ntelepipe gate: Gibbons,\nGibbles, Merillia, Gee\n"
                          "and Sinow Berill of the\nMountain (phase 161).")


def arg(name):
    a = sys.argv
    return pathlib.Path(a[a.index(name) + 1]).expanduser().resolve() if name in a[:-1] else None


if __name__ == "__main__":
    work = arg("--work") or (arg("--gdi") and arg("--gdi").parent / "zone161-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        configure(work, arg("--gc-files"))
    sys.exit(zone154.main())
