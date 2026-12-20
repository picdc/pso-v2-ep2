#!/usr/bin/env python3
"""Phase 172 (docs/dc/285-decor-arene-gryphon.md) : décor de l'arène du Gal Gryphon (herbe, dalles, piliers, vent).

  python3 -I tools/dc/zone172.py build --cdi CDI --gc-files DIR --gdi DIR [--work DIR]

Reprend tools/dc/zone171.py et ajoute ext/arena172, /PSO/ZONE172_ARENA.BML et deux sons dans SE_BOSS05.MLT.
"""
import importlib.util
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


zone171 = _load("zone171")
zone168 = zone171.zone169.zone168
zone167, zone163, zone161, zone154, zone152 = (zone168.zone167, zone168.zone163, zone168.zone161, zone168.zone154,
                                               zone168.zone152)
enemy168 = zone168.enemy168
EXT = EP2 / "ext" / "arena172"
MODEL, TEXTURES, OUT = "bm_obj_boss5_common.bml", "obj_boss5_common.GVM", "/PSO/ZONE172_ARENA.BML"
SE = [0x40033215, 0x4003A819]            # SE_WIND, SE_FALL de arena172.cpp
SE_FIRST = 0x30054                       # après les vingt sons du boss


def models(gc, work, say):
    """BML du GC, ses textures mises au premier modèle ; noms dans l'ordre du descripteur de arena172.cpp."""
    from convert import bml, prs                         # noqa: E402
    tmp, pvm = work / "conv_arena172.bml", work / "arena172.pvm"
    for src, dst in ((MODEL, tmp), (TEXTURES, pvm)):
        zone152.cli("conv", gc / src, dst, "--log", str(dst) + ".log.json")
    arc, tex = bml.read(tmp.read_bytes(), False), pvm.read_bytes()
    for e in arc.entries:
        if e.name.endswith(".gj"):
            e.name = e.name[:-3] + ".nj"
    first = arc.entries[0]
    x = first.payload()
    if x[:4] != b"NJCM":
        raise SystemExit(f"{MODEL} : premier modèle {x[:4]}, attendu NJCM seul")
    x = zone163.njtl(tex) + x
    first.tex, first.tex_dsize, first.data, first.dsize = prs.compress(tex), len(tex), prs.compress(x), len(x)
    want = re.findall(r'"([\w]+\.njm?)"', (EXT / "arena172.cpp").read_text(encoding="utf-8"))
    if want != [e.name for e in arc.entries]:
        raise SystemExit(f"{OUT} : entrées {[e.name for e in arc.entries]}, descripteur {want}")
    if max(max(e.dsize, e.tex_dsize) for e in arc.entries) > enemy168.TEX_BUFFER:
        raise SystemExit(f"{OUT} : une entrée dépasse le tampon du jeu")
    data = bml.write(arc, False)
    say(f"décor de l'arène : {MODEL} et {TEXTURES} -> {OUT} {len(data)} octets")
    return {OUT: data}


def sounds(base):
    """Les deux sons du décor, après ceux du boss."""
    def run(m, gc, say=print, first=enemy168.SE_FIRST):
        from convert import musyx, sebank                # noqa: E402
        rows = base(m, gc, say, first)
        gc = pathlib.Path(gc)
        more = sebank.add_gc_sounds(m, SE_FIRST >> 16, musyx.read_sound_bin((gc / "sound.bin").read_bytes()),
                                    musyx.GameTables((gc / enemy168.DOL).read_bytes()), SE, enemy168.SE_SET,
                                    pitch=enemy168.SE_PITCH)
        ids = [int(r["dc_id"], 16) for r in more]
        if ids != list(range(SE_FIRST, SE_FIRST + len(SE))):
            raise SystemExit(f"sons du décor : ids {[hex(i) for i in ids]}")
        say("sons du décor : " + ", ".join(f"{r['dc_id']} <- GC {r['game_id']} ({r['dc_samples']} éch., {r['dc_bytes']} o)"
                                           for r in more))
        return rows + more
    return run


def extra(base):
    def run(gc, iso, work, say):
        out = base(gc, iso, work, say)
        zone167.EXTRA_FILES.update(models(gc, work, say))    # chargé dans l'arène seulement
        return out
    return run


def configure(work, gc=None):
    zone171.configure(work, gc)
    zone154.INCLUDES.append(EXT / "core.json")
    zone154.ZONE_WORDS["area_table"].update({"1": "&ext172_area_init", "2": "&ext172_area_release"})
    if gc:
        enemy168.add_sounds = sounds(enemy168.add_sounds)
        zone154.EXTRA_MODELS = extra(zone154.EXTRA_MODELS)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone172-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
