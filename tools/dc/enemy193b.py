#!/usr/bin/env python3
"""Phase 193, lot 193b (docs/dc/313b-olga-forme2.md) : seconde forme d'Olga Flow (TBoss6Type2) sur le DC (ext/enemy193b/).

--selftest DIR    olga2.cpp, olga2_fx.cpp, bp193b.cpp et selftest_olga2.cpp compilés par mwshc, liés à 0x10001000 et
                  lancés sous qemu-sh4, deux fois : avec de fausses tables GC, puis sans (bp_dc.cpp : replis). Sans disque.
convert           tout ce qui vient du disque GC, écrit dans --out (hors du dépôt) :
                    gc_data193b.cpp      BattleParamEntry_lab.dat, indices de la ligne @bp193b, 4 difficultés ;
                                         particules de la ligne @part193b (particleentrya31.dat, particleentry.dat)
                    ZONE193_ROCK.BML     boss06_rock_dat.bml et sa GVM (textures jointes à la première entrée)
                    REPORT.txt
                  Le reste du modèle vient du BML commun du contrôleur (ext193_bml, ZONE193_OLGA2.BML).
--sounds IN.MLT   (avec convert) ajoute aussi les sons de la ligne @se193b à la banque 3 d'une MLT DC : écrit
                  SE_OLGA2.MLT, pour mesurer. L'intégration (zone193.py) appelle add_sounds sur sa MLT.
--first N         (avec --sounds) numéro du premier son dans la banque 3 (0x58 ; EXT193B_SE de olga193b.h doit suivre)

Pour l'intégration (zone193.py) : selftest, convert_models, gc_data, add_sounds, se_ids.
Les sorties contiennent le jeu : elles restent hors du dépôt.

Usage :
  python3 -I tools/dc/enemy193b.py --selftest DIR
  python3 -I tools/dc/enemy193b.py convert --gc-files disc/extract/files --out DIR [--sounds SE.MLT [--first 0x58]]
"""
import argparse
import importlib.util
import pathlib
import re
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
EXT = EP2 / "ext" / "enemy193b"
SOURCES = ["olga2.cpp", "olga2_fx.cpp", "bp193b.cpp"]   # puis l'essai
TEST = "selftest_olga2.cpp"

DOL = "PsoV3.dol"
BP_FILE = "BattleParamEntry_lab.dat"
BP_SIZES = (0x24, 0x30, 0x20, 0x30)               # stats, attaque, résistances, mouvement (0x60 entrées x 4)
BP_WORDS = 3 * 9 + 3 * 12 + 3 * 8 + 4 * 12
PART_AREA, PART_COMMON, PART_SIZE, PART_N = "particleentrya31.dat", "particleentry.dat", 0x98, 33
ROCK_SRC, ROCK_TEX, ROCK_OUT = "boss06_rock_dat.bml", "boss06_rock_dat.GVM", "/PSO/ZONE193_ROCK.BML"
SE_SET, SE_BANK, SE_FIRST, SE_PITCH = 17, 3, 0x58, 0x7000   # jeu GC de la zone 0x1F ; ids DC 0x30058.. ; 11 025 Hz
SE_MAX = 40                                       # 0x30058..0x3007F
SE_BUDGET = 170 * 1024                            # part de la forme 2 dans la RAM son restante (consigne du coordinateur)


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


def tag(name, source="olga2.cpp", src=EXT):
    """Mots de la ligne « // @name ... » d'une source du lot."""
    m = re.search(r"^//\s*@" + name + r"\s+(.+)$", (src / source).read_text(), re.M)
    if not m:
        raise SystemExit(f"ext/enemy193b/{source} : ligne @{name} absente")
    return m.group(1).split()


def se_ids():
    """Ids GC des sons du lot, dans l'ordre des ids DC 0x30058.."""
    return [int(x, 0) for x in tag("se193b")]


def part_ids():
    """Genres GC de la ligne @part193b, dans l'ordre de la table."""
    return [int(x, 16) for x in tag("part193b", "olga2_fx.cpp")]


def rock_names(src=EXT):
    """Noms du descripteur rock_names de olga2_fx.cpp, dans l'ordre."""
    s = (src / "olga2_fx.cpp").read_text(encoding="utf-8")
    i = s.index("rock_names[")
    return re.findall(r'"([\w]+\.nj)"', s[i:s.index("};", i)])


# ---------------------------------------------------------------------------------------------
# Essai sous qemu-sh4 : même banc que le Gol Dragon (tools/dc/enemy174.py)
# ---------------------------------------------------------------------------------------------

def selftest_one(work, variant="gc", src=EXT, data=None):
    """([(cas, réussi)], bouchons, cas attendus), ou un texte d'erreur ; None sans qemu-sh4."""
    e174 = _load("enemy174")
    saved = (e174.SOURCES, e174.TEST, e174.tag)
    e174.SOURCES, e174.TEST = SOURCES, TEST
    e174.tag = lambda name, source="olga2.cpp", s=src: tag(name, source, s)
    try:
        return e174.selftest_one(work, variant, src, data)
    finally:
        e174.SOURCES, e174.TEST, e174.tag = saved


def selftest(work, say=print):
    """Les deux variantes. Vrai si tous les cas réussissent (ou si qemu-sh4 manque : dit, pas réussi)."""
    ok = True
    for v, what in (("gc", "tables GC factices"), ("dc", "sans table, replis DC")):
        st = selftest_one(pathlib.Path(work) / "s193b", v)
        if st is None:
            say("essai 193b sous qemu-sh4 : non fait (qemu-sh4 absent)")
            return True
        if not isinstance(st, tuple):
            say(f"essai 193b sous qemu-sh4 ({what}) : ÉCHEC ({st})")
            ok = False
            continue
        cases, nstubs, want = st
        bad = [c for c, good in cases if not good]
        good = not bad and [c for c, _ in cases] == list(range(1, want + 1))
        say(f"essai 193b sous qemu-sh4 ({what}, {nstubs} fonctions du jeu sans effet) : {len(cases) - len(bad)}/"
            f"{len(cases)} cas OK (attendu {want})" + (f", en échec : {bad}" if bad else ""))
        ok &= good
    return ok


# ---------------------------------------------------------------------------------------------
# Données du disque GC
# ---------------------------------------------------------------------------------------------

def bp_rows(bp):
    """[(135 mots)] des quatre difficultés, indices de la ligne @bp193b (3 stats, 3 attaques, 3 résistances, 4 mouvements)."""
    n = 0x180 // 4
    if len(bp) != 4 * n * sum(BP_SIZES):
        raise SystemExit(f"{BP_FILE} : {len(bp)} octets inattendus")
    idx = [[int(x, 16) for x in t.split(",")] for t in tag("bp193b", "bp193b.cpp")]
    rows = []
    for d in range(4):
        words, base = [], 0
        for size, ii in zip(BP_SIZES, idx):
            for i in ii:
                words += struct.unpack_from(f"<{size // 4}I", bp, base + (d * n + i) * size)
            base += 4 * n * size
        if len(words) != BP_WORDS:
            raise SystemExit(f"{BP_FILE} : {len(words)} mots, attendu {BP_WORDS}")
        rows.append(words)
    return rows


def particle_rows(area, common):
    """Entrées GC de la ligne @part193b au format DC (même conversion que enemy174) : [(nom, 38 mots)].
    Genres 0x200.. : fichier de la zone (particleentrya31.dat) ; en dessous : fichier commun (particleentry.dat)."""
    rows = []
    ids = part_ids()
    if len(ids) != PART_N or ids != sorted(set(ids)):
        raise SystemExit(f"@part193b : {len(ids)} genres, attendu {PART_N}, croissants")
    for i in ids:
        blob, k = (area, i - 0x200) if i >= 0x200 else (common, i)
        if len(blob) < (k + 1) * PART_SIZE:
            raise SystemExit(f"particules : genre {i:#x} hors du fichier ({len(blob)} octets)")
        e = blob[k * PART_SIZE:(k + 1) * PART_SIZE]
        w = list(struct.unpack("<4I", e[:16]) + struct.unpack(">30I", e[16:0x88]) + struct.unpack("<4I", e[0x88:]))
        rows.append((e[:16].split(b"\0")[0].decode("ascii", "replace"), w))
    return rows


def gc_data_source(bp, area, common, say=print):
    """Texte de gc_data193b.cpp (remplace bp_dc.cpp)."""
    rows, parts = bp_rows(bp), particle_rows(area, common)
    for d, w in enumerate(rows):
        st = [struct.unpack("<18H", struct.pack("<9I", *w[k * 9:k * 9 + 9])) for k in range(3)]
        mo, mi, mg, sp = (struct.unpack("<6f6i", struct.pack("<12I", *w[87 + k * 12:99 + k * 12])) for k in range(4))
        say(f"combat {('Normal', 'Hard', 'Very Hard', 'Ultimate')[d]:9} : PV forme {st[0][3]}, mag {st[1][3]}, mine "
            f"{st[2][3]} ; vague {mo[0]:g}, pas {mo[1]:g}, DPB {mo[2]:g}, rocher {mo[3]:g}, possédé {mo[4]:g}, attente "
            f"{mo[5]:g} ; seuils {list(mo[6:12])} ; mine {mi[1]:g} ({mi[2]:g} %) ; mag {mg[0]:g} {mg[1]:g} ; vitesses "
            f"{sp[0]:g} {sp[1]:g} furie x{sp[2]:g} info {sp[3]:g}")
    say(f"particules : {len(parts)} entrées, {' '.join(f'{i:X}:{n}' for i, (n, _w) in zip(part_ids(), parts))}")

    def body(ws):
        return "\n".join("    " + ", ".join(f"0x{x:08X}" for x in w) + "," for w in ws)
    return (f"// Généré par tools/dc/enemy193b.py depuis {BP_FILE}, {PART_AREA} et {PART_COMMON} (disque GC) : ne pas "
            "versionner.\n// @flags -O4\n"
            "// [difficulté 0..3][stats 3 x 9, attaques 3 x 12, résistances 3 x 8, mouvements 4 x 12 mots]\n"
            f"extern \"C\" const unsigned long ext193b_gc_bp[4 * {BP_WORDS}] = {{\n" + body(rows) + "\n};\n"
            "extern \"C\" const unsigned long *const ext193b_bp_table = ext193b_gc_bp;\n"
            "// genres GC de la ligne @part193b, 38 mots (0x98 octets) chacun\n"
            f"extern \"C\" const unsigned long ext193b_gc_particles[{PART_N} * 38] = {{\n" + body(w for _n, w in parts)
            + "\n};\n"
            "extern \"C\" const unsigned long *const ext193b_ptcl_table = ext193b_gc_particles;\n")


def gc_data(gc, work, say=print):
    """Écrit work/gc_data193b.cpp (appelé par zone193.py) ; rend son chemin."""
    gc, out = pathlib.Path(gc), pathlib.Path(work) / "gc_data193b.cpp"
    out.write_text(gc_data_source((gc / BP_FILE).read_bytes(), (gc / PART_AREA).read_bytes(),
                                  (gc / PART_COMMON).read_bytes(), say), encoding="utf-8")
    return out


def convert_models(gc, work, say=print):
    """{ROCK_OUT: BML} : les rochers du GC, leur GVM jointe à la première entrée (comme le tube de zone193.py)."""
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import bml, prs                         # noqa: E402
    z = _load("zone193")
    gc, work = pathlib.Path(gc), pathlib.Path(work)
    tmp, pvm = work / "conv_rock193.bml", work / "rock193.pvm"
    for src, dst in ((ROCK_SRC, tmp), (ROCK_TEX, pvm)):
        z.zone152.cli("conv", gc / src, dst, "--log", str(dst) + ".log.json")
    arc, tex = bml.read(tmp.read_bytes(), False), pvm.read_bytes()
    for e in arc.entries:
        if e.name.endswith(".gj"):
            e.name = e.name[:-3] + ".nj"
    if [e.name for e in arc.entries] != rock_names():
        raise SystemExit(f"{ROCK_SRC} : entrées {[e.name for e in arc.entries]}, descripteur {rock_names()}")
    first = arc.entries[0]
    x = first.payload()
    if x[:4] != b"NJCM":
        raise SystemExit(f"{ROCK_SRC} : premier modèle {x[:4]}, attendu NJCM seul")
    x = z.zone163.njtl(tex) + x
    first.tex, first.tex_dsize, first.data, first.dsize = prs.compress(tex), len(tex), prs.compress(x), len(x)
    if max(max(e.dsize, e.tex_dsize) for e in arc.entries) > z.zone168.enemy168.TEX_BUFFER:
        raise SystemExit(f"{ROCK_OUT} : une entrée dépasse le tampon du jeu")
    data = bml.write(arc, False)
    back = bml.read(data, False).entries
    if [(e.name, e.payload()) for e in back] != [(e.name, e.payload()) for e in arc.entries]:
        raise SystemExit(f"{ROCK_OUT} : relecture différente")
    heap = sum(e.dsize for e in arc.entries)
    say(f"rochers : {ROCK_SRC} et {ROCK_TEX} -> {ROCK_OUT} {len(data)} octets ({heap} en mémoire, {len(tex)} de "
        f"textures)")
    return {ROCK_OUT: data}


def add_sounds(m, gc, say=print, first=SE_FIRST):
    """Sons du lot ajoutés à la banque 3 de la MLT `m` (mlt.parse), bourrée jusqu'à l'entrée `first`. Dit le total."""
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import mlt, musyx, sebank               # noqa: E402
    ids_gc = se_ids()
    if len(ids_gc) > SE_MAX:
        raise SystemExit(f"@se193b : {len(ids_gc)} sons, {SE_MAX} au plus")
    s = m.bank(SE_BANK).sosb
    n0 = len(s.entries)
    if n0 > first:
        raise SystemExit(f"banque 3 : {n0} entrées, le lot 193b commence à {first:#x}")
    pad = next(e for e in s.entries if e.chunk is not None)
    for _ in range(first - n0):                          # copies d'une entrée, sans échantillon de plus
        e = mlt.Sosp(bytes(pad.raw))
        e.chunk = pad.chunk
        s.entries.append(e)
    gc = pathlib.Path(gc)
    groups = musyx.read_sound_bin((gc / "sound.bin").read_bytes())
    gt = musyx.GameTables((gc / DOL).read_bytes())
    sound_set = _load("enemy193c").find_sound_set(gc) if (HERE / "enemy193c.py").exists() else SE_SET
    rows = sebank.add_gc_sounds(m, SE_BANK, groups, gt, ids_gc, sound_set, pitch=SE_PITCH)
    ids = [int(r["dc_id"], 16) for r in rows]
    if ids != list(range(SE_BANK << 16 | first, (SE_BANK << 16 | first) + len(ids))):
        raise SystemExit(f"sons : ids {[r['dc_id'] for r in rows]}")
    if first + len(ids) > 0x80:
        raise SystemExit(f"banque 3 : dernier son {first + len(ids) - 1:#x}, sdShotPlay s'arrête à 0x7f")
    for r in rows:
        say(f"  son GC {r['game_id']:>8} -> MusyX {r['sfx']:4} -> DC {r['dc_id']} ({r['dc_samples']} éch., "
            f"{r['dc_bytes']} octets)")
    total = sum(r["dc_bytes"] for r in rows)
    say(f"  forme 2 : {len(rows)} sons, {total} octets de RAM son"
        + (f" (au-delà de la part prévue, {SE_BUDGET} octets)" if total > SE_BUDGET else ""))
    return rows


def convert(a, say):
    gc, work = pathlib.Path(a.gc_files).resolve(), pathlib.Path(a.out).resolve()
    if work == EP2 or EP2 in work.parents:
        raise SystemExit("--out : hors du dépôt (les sorties contiennent le jeu)")
    work.mkdir(parents=True, exist_ok=True)
    for path, data in convert_models(gc, work, say).items():
        (work / pathlib.Path(path).name).write_bytes(data)
    data = gc_data(gc, work, say)
    st = selftest_one(work, "real", data=data)
    if st is None:
        say("combat simulé avec les vrais paramètres : non fait (qemu-sh4 absent)")
    else:
        bad = [c for c, ok in st[0] if not ok] if isinstance(st, tuple) else st
        if bad:
            raise SystemExit(f"essai avec les données du disque : {bad}")
        say(f"essai avec les données du disque : {len(st[0])} cas OK")
    if a.sounds:
        sys.path.insert(0, str(EP2 / "tools"))
        from convert import mlt                          # noqa: E402
        m = mlt.parse(pathlib.Path(a.sounds).read_bytes())
        end = mlt.aica_end(m)
        add_sounds(m, gc, say, a.first)
        out = mlt.build(m)
        (work / "SE_OLGA2.MLT").write_bytes(out)
        say(f"MLT : {len(out)} octets, relue à l'identique : {'oui' if mlt.build(mlt.parse(out)) == out else 'NON'} ; fin "
            f"AICA {end:#x} -> {mlt.aica_end(m):#x}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", choices=["convert"])
    ap.add_argument("--selftest", metavar="DIR")
    ap.add_argument("--gc-files", metavar="DIR")
    ap.add_argument("--out", metavar="DIR")
    ap.add_argument("--sounds", metavar="MLT")
    ap.add_argument("--first", type=lambda x: int(x, 0), default=SE_FIRST, metavar="N")
    a = ap.parse_args()
    if a.selftest:
        work = pathlib.Path(a.selftest).expanduser().resolve()
        work.mkdir(parents=True, exist_ok=True)
        return 0 if selftest(work) else 1
    if not (a.cmd == "convert" and a.gc_files and a.out):
        ap.error("convert : --gc-files et --out sont nécessaires (ou --selftest DIR)")
    rep = []

    def say(s=""):
        print(s)
        rep.append(s)
    convert(a, say)
    (pathlib.Path(a.out) / "REPORT.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
