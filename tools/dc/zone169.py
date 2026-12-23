#!/usr/bin/env python3
"""Phase 169 (docs/dc/282-objets-169.md) : grande porte du Centre de contrôle, brouillard et repères du radar.

  python3 -I tools/dc/zone169.py build --cdi CDI --gc-files DIR --gdi DIR [--work DIR]
  python3 -I tools/dc/zone169.py selftest --work DIR

Reprend tools/dc/zone168.py. Ajoute ext/zone169 : grande porte 0x0204 (chargée au Centre de contrôle seulement) et repère
du radar 0x0027. Le brouillard à interrupteur 0x0018 est la classe du jeu DC. La capsule 0x0229 n'est pas portée : sans
le script de zone du GC, elle ne fait rien.
"""
import importlib.util
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


zone168 = _load("zone168")
zone167, zone161, zone154, zone152 = zone168.zone167, zone168.zone161, zone168.zone154, zone168.zone152
zone163, enemy154b = zone168.zone163, zone167.enemy154b

EXT = EP2 / "ext" / "zone169"
FOG, ICON, DOOR = 0x0018, 0x0027, 0x0204
CREATE = [(FOG, 0x8C136F18),                     # TObjFogCollisionSwitch_create : absente de la table du Temple
          (ICON, "ext169_icon_create"), (DOOR, "ext169_door_create"),
          (0x020A, "ext334_main_create")]        # téléporteur principal du Centre de contrôle (docs/dc/494)
ASSETS = ["ext169_main_door", "ext334_warp", "ext335_terminal"]
TERM_BML = "/PSO/ZONE335_TERM.BML"
TERM_TEX = ("fs_obj_tanmatu02.gvm", "ZONE335_TERM.PVM")          # textures du terminal vert (docs/dc/495), fichier à part
DOOR_GSL = "gsl_jungle01.gsl"                    # les autres objets viennent de enemy154b.GSL
SE = [0x43220, 0x4C123]                          # SE_OPENING, SE_UNLOCK de objects169.cpp
SE_FIRST = 0x40022                               # après le dernier son du Mericarol
FOG_ENTRIES = 64                                 # FOGENTRY.DAT du DC ; 128 sur GC


def fog_rule(x):
    """Brouillard : param4 = entrée, plus 0x1000 sur GC pour passer devant les autres. Le DC n'a pas ce bit."""
    n = struct.unpack_from("<i", x, 0x34)[0] & 0xFFF
    if n >= FOG_ENTRIES:
        raise SystemExit(f"brouillard : entrée {n} absente du DC")
    struct.pack_into("<i", x, 0x34, n)


def terminal_screen(data):
    """Écran sans lumière : le dessin du DC éclaire tout sommet à normale (tools/convert/unlit.py)."""
    from convert import bml, prs, unlit                  # noqa: E402
    arc, n = bml.read(data, False), 0
    for e in arc.entries:
        x, k = unlit.convert(e.payload())
        if k:
            e.data, e.dsize, n = prs.compress(x), len(x), n + k
    if n != 1:
        raise SystemExit(f"terminal : {n} nœud(s) sans lumière, 1 attendu")
    return bml.write(arc, False)


def terminal_textures(gc, work):
    from convert import gsl                              # noqa: E402
    src = next(e for e in gsl.read((gc / DOOR_GSL).read_bytes()) if e.name == TERM_TEX[0])
    (work / TERM_TEX[0]).write_bytes(src.payload())
    dst = work / TERM_TEX[1].lower()
    zone152.cli("conv", work / TERM_TEX[0], dst, "--log", str(dst) + ".log.json")
    return dst.read_bytes()


def models(base):
    def run(gc, iso, work, say):
        out = base(gc, iso, work, say)
        old = zone163.SRCS, zone163.DC_FILES, enemy154b.GSL
        zone163.SRCS, zone163.DC_FILES, enemy154b.GSL = [EXT / "objects169.cpp", EP2 / "ext" / "warp334" / "warp334.cpp",
                                                                    EP2 / "ext" / "terminal335" / "terminal335.cpp"], {}, DOOR_GSL
        try:
            out.update(zone163.models(gc, iso, work, say))
            out["/PSO/" + TERM_TEX[1]] = terminal_textures(gc, work)
            out[TERM_BML] = terminal_screen(out[TERM_BML])
        finally:
            zone163.SRCS, zone163.DC_FILES, enemy154b.GSL = old
        return out
    return run


def cull(mapdir, say):
    """Rayons d'élimination hors écran, lus par cull169.cpp."""
    from convert import cull as tool                     # noqa: E402
    for f in sorted(mapdir.glob("*N.REL")):
        data, n = tool.add_radii(f.read_bytes())
        direct = f.with_name(f.name[:-5] + "D.REL")
        if direct.exists():
            data, k = tool.add_direct_radii(data, direct.read_bytes())
            n += k
        tool.check_view(f.name, data)
        f.write_bytes(data)
        band = tool.biggest_band(data)
        if band > tool.BAND_MAX:
            raise SystemExit(f"{f.name} : bande translucide de {band:#x} octets, plus que {tool.BAND_MAX:#x} (docs/dc/429)")
        say(f"  {f.name} : {n} éléments de décor avec un rayon (docs/dc/283), plus grande bande translucide {band:#x} octets")


def sounds(base):
    """Sons de la porte dans la banque 4, après ceux du Mericarol."""
    def run(mlt, m, gt, groups, tpl, say):
        from convert import sebank                      # noqa: E402
        done = base(mlt, m, gt, groups, tpl, say)
        rows = sebank.add_gc_sounds(m, SE_FIRST >> 16, groups, gt, SE, zone154.SE_SET, pitch=zone167.enemy167b.SE_PITCH)
        ids = [int(r["dc_id"], 16) for r in rows]
        if ids != list(range(SE_FIRST, SE_FIRST + len(SE))):
            raise SystemExit(f"sons de la porte : ids {[hex(i) for i in ids]}")
        say(f"  banque {SE_FIRST >> 16} : " + ", ".join(f"{r['dc_id']} <- GC {r['game_id']} ({r['dc_samples']} éch., "
                                                        f"{r['dc_bytes']} o)" for r in rows))
        return done | {SE_FIRST >> 16}
    return run


def configure(work, gc=None):
    zone167.ASSETS = zone167.ASSETS + ASSETS            # avant zone167.configure, qui écrit la table des ressources
    zone168.configure(work, gc)
    zone154.INCLUDES.append(EXT / "core.json")
    zone154.INCLUDES.append(EP2 / "ext" / "zone354" / "core.json")     # phase 354 : décor coupé à 800, brouillard
    zone154.INCLUDES.append(EP2 / "ext" / "lampes330" / "core.json")   # phase 330 : lampes de l'épisode 2 dans le repère du DC
    zone154.INCLUDES.append(EP2 / "ext" / "warp334" / "core.json")     # phase 334 : téléporteurs de la Jungle
    zone154.INCLUDES.append(EP2 / "ext" / "terminal335" / "core.json")  # phase 335 : terminal vert
    zone154.OBJ_CREATE = zone154.OBJ_CREATE + CREATE
    zone152.OBJECTS.update({FOG: (FOG, fog_rule), ICON: (ICON, "keep"), DOOR: (DOOR, "keep")})
    zone154.EDIT_MAP = cull
    zone154.EDIT_MLT, zone154.EXTRA_MODELS = sounds(zone154.EDIT_MLT), models(zone154.EXTRA_MODELS)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone169-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
