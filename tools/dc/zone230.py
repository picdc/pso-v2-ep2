#!/usr/bin/env python3
"""Phase 230 (docs/dc/350-dolmolm-fonds-marins.md) : Dolmolm et Dolmdarl (0xDD) dans les Fonds marins.

  python3 -I tools/dc/zone230.py build --cdi IMAGE.cdi --gdi DIR/disc.gdi --gc-files DIR [--work DIR]

Reprend tools/dc/zone199.py. La classe est celle de la phase 145 (ext/enemy145/dolmolm.cpp), appelée par ext/zone230 :
fiches de combat GC de l'épisode II, modèle /PSO/ZONE145_DOLM.BML converti comme à la phase 145, six sons GC dans
SE_TOWER.MLT (banque 3, 0x60..0x65, muets dans la Tour). Le type 0xDD passe de LATER à LIVE dans les placements.
"""
import hashlib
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


zone199 = _load("zone199")
zone154, zone161, zone175, zone184, zone167 = zone199.zone154, zone199.zone161, zone199.zone175, zone199.zone184, zone199.zone167
enemy145, zone152 = _load("enemy145"), zone199.zone152

EXT = EP2 / "ext" / "zone230"
DOLM, NAME = 0xDD, "Dolmolm"
CREATE = [(DOLM, "ext230_dolm_create", 0)]
INSTANCE = 0x400 + 0x24                  # objet du Dolmolm (dolmolm.cpp) + en-tête de bloc, comme zone154.INSTANCE[0xD5]
SE_IDS, SE_SET = zone152.DOLM_IDS, 16    # comme la phase 152 : jeu de sons GC 16
SE_FIRST = 0x60                          # DOLM_SE de zone230.cpp ; muets dans SE_TOWER.MLT (zone184.SE_MUTE)


def enemy_table(work):
    """0xDD à la fin de la table commune de la zone 0x12."""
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
    """Les six sons du Dolmolm dans SE_TOWER.MLT, à la place de six sons muets."""
    def run(mlt, m, gt, groups, tpl, say):
        done = base(mlt, m, gt, groups, tpl, say)
        from convert import aica, sebank                 # noqa: E402
        if SE_FIRST + len(SE_IDS) > 0x70 or SE_FIRST < 0x60 or not set(range(SE_FIRST, SE_FIRST + 6)) <= set(zone184.SE_MUTE):
            raise SystemExit("sons du Dolmolm : numéros hors des sons muets de la Tour")
        t = mlt.parse(zone167.EXTRA_FILES[zone184.SE_OUT])
        S = t.bank(3).sosb
        for i, g in enumerate(int(x, 16) for x in SE_IDS):
            pcm, rate, _ = sebank.gc_sfx_pcm(groups, gt.sfx_id(g, SE_SET))
            pcm = aica.resample(pcm, rate, tpl.rate)
            pcm = pcm[:min(max(aica.active_length(pcm, 256), 1), 0xFFFF)]
            k = mlt.add_sample(S, tpl, pcm)
            S.entries[SE_FIRST + i] = S.entries.pop(k)
        out = mlt.build(t)
        back = mlt.parse(out)
        end = mlt.aica_end(back)
        say(f"sons : {zone184.SE_OUT} : + {len(SE_IDS)} sons du Dolmolm ({SE_FIRST:#x}..{SE_FIRST + len(SE_IDS) - 1:#x}) ; "
            f"fin AICA {end:#x} (limite {zone154.AICA_LIMIT:#x})")
        if end > zone154.AICA_LIMIT or mlt.build(back) != out:
            raise SystemExit("sons du Dolmolm : trop de RAM son, ou relecture différente")
        zone167.EXTRA_FILES[zone184.SE_OUT] = out
        return done
    return run


def model(gc, work, say):
    """BML du Dolmolm, comme la phase 152 : entrée du GC convertie, contenu vérifié."""
    from convert import gsl                              # noqa: E402
    ent = [e for e in gsl.read((gc / enemy145.GSL).read_bytes()) if e.name == enemy145.GC_BML]
    if len(ent) != 1:
        raise SystemExit(f"{enemy145.GSL} : {enemy145.GC_BML} absent")
    (work / enemy145.GC_BML).write_bytes(ent[0].payload())
    out = work / "ZONE145_DOLM.BML"
    zone152.cli("conv", work / enemy145.GC_BML, out)
    _gsl, bml, prs = enemy145.convert_tools(str(EP2))
    _arc, entries = enemy145.read_bml(bml, prs, out.read_bytes())
    want = enemy145.MODELS + [f"{m}_abgc01_wola_body.njm" for m in enemy145.MOTIONS]
    if [n for n, _, _ in entries] != want:
        raise SystemExit("BML du Dolmolm : entrées inattendues")
    data = out.read_bytes()
    say(f"Dolmolm : {enemy145.BML_PATH}, {len(data)} octets, sha1 {hashlib.sha1(data).hexdigest()[:12]}…")
    return data


def models(base):
    def run(gc, iso, work, say):
        out = base(gc, iso, work, say)
        if enemy145.BML_PATH in zone167.EXTRA_FILES or enemy145.BML_PATH in out:
            raise SystemExit("modèle du Dolmolm déjà présent")
        zone167.EXTRA_FILES[enemy145.BML_PATH] = model(gc, work, say)
        return out
    return run


def configure(work, gc=None):
    zone199.configure(work, gc)
    zone199.LIVE[DOLM] = zone199.LATER.pop(DOLM)
    zone154.TYPES[DOLM] = "Dolmolm / Dolmdarl"
    zone154.VARIANTS.update({(DOLM, 0): "Dolmolm", (DOLM, 1): "Dolmdarl"})
    zone154.INSTANCE[DOLM] = INSTANCE
    zone154.ABSENT = ()
    enemy_table(work)
    zone154.ZONE_WORDS["area_table"].update({"1": "&ext230_area_init", "2": "&ext230_area_release"})
    zone154.INCLUDES.append(EXT / "core.json")
    if gc:
        zone154.EDIT_MLT = sounds(zone154.EDIT_MLT)
        zone154.EXTRA_MODELS = models(zone154.EXTRA_MODELS)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone230-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
