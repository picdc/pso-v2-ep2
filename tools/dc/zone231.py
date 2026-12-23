#!/usr/bin/env python3
"""Phase 231 (docs/dc/351-morfos.md) : le Morfos (0xDE) dans les Fonds marins bas.

  python3 -I tools/dc/zone231.py build --cdi IMAGE.cdi --gdi DIR/disc.gdi --gc-files DIR [--work DIR]

Reprend tools/dc/zone215.py (Objets : Sinow Zoa, Deldepth ; sous elle, la 230). La classe est dans ext/enemy231 (tools/dc/enemy231.py : modèle, sons GC, essai). Chargée au bas
seulement (variantes 21 et 22) par ext/zone231 ; sons dans SE_TOWER.MLT, banque 3, à partir de 0x66 (muets dans la Tour).
"""
import importlib.util
import json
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


zone215 = _load("zone215")
zone230 = _load("zone230")
zone199, zone154, zone161, zone175, zone184, zone167 = (zone230.zone199, zone230.zone154, zone230.zone161, zone230.zone175,
                                                         zone230.zone184, zone230.zone167)
enemy231 = _load("enemy231")

EXT, SRC = EP2 / "ext" / "zone231", EP2 / "ext" / "enemy231" / "morfos.cpp"
MORFOS = 0xDE
CREATE = [(MORFOS, "ext231_morfos_create", 0)]
BML_PATH = "/PSO/ZONE231_MORF.BML"
SE_SET = 16                              # jeu de sons GC (comme le Dolmolm, phase 230)


def se_first():
    """Premier numéro de la banque 3 : SE_BASE de morfos.cpp."""
    m = re.search(r"#define SE_BASE (0x[0-9A-Fa-f]+)", SRC.read_text(encoding="utf-8"))
    if not m or int(m[1], 16) >> 16 != 3:
        raise SystemExit("morfos.cpp : SE_BASE absent ou hors de la banque 3")
    return int(m[1], 16) & 0xFFFF


def enemy_table(work):
    """0xDE à la fin de la table commune de la zone 0x12."""
    zone175.enemy_table(work, zone175.Settings({"CREATE": [(t, 0, k) for t, _f, k in CREATE]}))
    p = work / "zone154_tables.cpp"
    s = p.read_text(encoding="utf-8")
    for a, b in [(f"{{ {t:#x}, 0x00000000, ", f"{{ {t:#x}, (unsigned long){f}, ") for t, f, _k in CREATE] + [
            ("struct CE154 {", "".join(f"void *{f}(void *rec);\n" for _t, f, _k in CREATE) + "struct CE154 {")]:
        if s.count(a) != 1:
            raise SystemExit(f"zone154_tables.cpp : {a!r} trouvé {s.count(a)} fois")
        s = s.replace(a, b)
    p.write_text(s, encoding="utf-8")
    n = len(zone154.CREATE) - len(CREATE)
    zone154.CREATE = zone154.CREATE[:n] + CREATE


def sounds(base):
    """Les sons du Morfos dans SE_TOWER.MLT, à la place de sons muets (après ceux du Dolmolm)."""
    def run(mlt, m, gt, groups, tpl, say):
        done = base(mlt, m, gt, groups, tpl, say)
        from convert import aica, sebank                 # noqa: E402
        ids, first = enemy231.se_ids(), se_first()
        free = set(zone184.SE_MUTE) - set(range(zone230.SE_FIRST, zone230.SE_FIRST + len(zone230.SE_IDS)))
        if not set(range(first, first + len(ids))) <= free:
            raise SystemExit(f"sons du Morfos : {first:#x}..{first + len(ids) - 1:#x} hors des sons muets libres")
        t = mlt.parse(zone167.EXTRA_FILES[zone184.SE_OUT])
        S = t.bank(3).sosb
        for i, g in enumerate(ids):
            pcm, rate, _ = sebank.gc_sfx_pcm(groups, gt.sfx_id(g, SE_SET))
            pcm = aica.resample(pcm, rate, tpl.rate)
            pcm = pcm[:min(max(aica.active_length(pcm, 256), 1), 0xFFFF)]
            k = mlt.add_sample(S, tpl, pcm)
            S.entries[first + i] = S.entries.pop(k)
        out = mlt.build(t)
        back = mlt.parse(out)
        end = mlt.aica_end(back)
        say(f"sons : {zone184.SE_OUT} : + {len(ids)} sons du Morfos ({first:#x}..{first + len(ids) - 1:#x}) ; "
            f"fin AICA {end:#x} (limite {zone154.AICA_LIMIT:#x})")
        if end > zone154.AICA_LIMIT or mlt.build(back) != out:
            raise SystemExit("sons du Morfos : trop de RAM son, ou relecture différente")
        zone167.EXTRA_FILES[zone184.SE_OUT] = out
        return done
    return run


def models(base):
    def run(gc, iso, work, say):
        out = base(gc, iso, work, say)
        st = enemy231.selftest_one(work / "s231")
        if st is not None and (not isinstance(st, tuple) or any(not ok for _c, ok in st[0])):
            raise SystemExit(f"essai du Morfos en échec : {st if not isinstance(st, tuple) else [c for c, ok in st[0] if not ok]}")
        if BML_PATH in zone167.EXTRA_FILES or BML_PATH in out:
            raise SystemExit("modèle du Morfos déjà présent")
        heap, vram = enemy231.build_data(work / "d231", gc, say)     # BML et gc_data231.cpp (particules GC)
        say(f"Morfos : {BML_PATH}, tas {heap} octets, VRAM {vram} octets")
        zone167.EXTRA_FILES[BML_PATH] = (work / "d231" / enemy231.DC_BML).read_bytes()
        return out
    return run


def configure(work, gc=None):
    zone215.configure(work, gc)
    zone199.LIVE[MORFOS] = zone199.LATER.pop(MORFOS)
    zone154.TYPES[MORFOS] = "Morfos"
    zone154.VARIANTS[(MORFOS, 0)] = "Morfos"
    zone154.INSTANCE[MORFOS] = 0x4E0 + 0x24              # objet GC 0x4D8, arrondi, + en-tête de bloc (ordre de grandeur)
    enemy_table(work)
    zone154.ZONE_WORDS["area_table"].update({"1": "&ext231_area_init", "2": "&ext231_area_release"})
    zone154.INCLUDES.append(EXT / "core.json")
    data = EP2 / "ext" / "enemy231" / "gc_none.cpp"     # sans disque GC : particules DC
    if gc:
        data = work / "d231" / "gc_data231.cpp"
    p = work / "data231.json"
    p.write_text(json.dumps({"name": "zone231-data", "comment": "généré par tools/dc/zone231.py", "base": "8CF80000",
                             "limit": "8CFFFC00", "stub_at": "8C296D00", "sources": [str(data)]}) + "\n")
    zone154.INCLUDES.append(p)
    if gc:
        zone154.EDIT_MLT = sounds(zone154.EDIT_MLT)
        zone154.EDIT_MLT = zone199.doors336.sounds(zone154.EDIT_MLT, zone154, zone167, zone184.SE_OUT)      # phase 336
        zone154.EXTRA_MODELS = models(zone154.EXTRA_MODELS)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone231-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
