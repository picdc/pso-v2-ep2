#!/usr/bin/env python3
"""Phase 193, lot 193a (docs/dc/313a-olga-forme1.md) : première forme d'Olga Flow (TBoss6Type1) sur le DC (ext/enemy193a/).

--selftest DIR    olga1.cpp, olga1_fx.cpp, bp193a.cpp, zanzo193.cpp et selftest_olga1.cpp compilés par mwshc, liés à
                  0x10001000 et lancés sous qemu-sh4, deux fois : avec de fausses tables GC, puis sans (bp_dc.cpp :
                  replis). Sans disque.
convert           tout ce qui vient du disque GC, écrit dans --out (hors du dépôt) :
                    gc_data193a.cpp      BattleParamEntry_lab.dat, indices de la ligne @bp193a, 4 difficultés ;
                                         particules de la ligne @part193a (particleentrya31.dat)
                    REPORT.txt
                  Pas de BML : la forme prend le BML commun du contrôleur (ext193_bml, ZONE193_OLGA1.BML).
--sounds IN.MLT   (avec convert) ajoute aussi les sons de la ligne @se193a à la banque 3 d'une MLT DC : écrit
                  SE_OLGA1.MLT, pour mesurer. L'intégration (zone193.py) appelle add_sounds sur sa MLT.
--first N         (avec --sounds) numéro du premier son dans la banque 3 (0x38 ; EXT193A_SE de olga1.h doit suivre)

Pour l'intégration (zone193.py) : selftest, gc_data, add_sounds, se_ids.
Les sorties contiennent le jeu : elles restent hors du dépôt.

Usage :
  python3 -I tools/dc/enemy193a.py --selftest DIR
  python3 -I tools/dc/enemy193a.py convert --gc-files disc/extract/files --out DIR [--sounds SE.MLT [--first 0x38]]
"""
import argparse
import importlib.util
import pathlib
import re
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
EXT = EP2 / "ext" / "enemy193a"
SOURCES = ["olga1.cpp", "olga1_fx.cpp", "bp193a.cpp", "zanzo193.cpp"]   # puis l'essai
TEST = "selftest_olga1.cpp"

DOL = "PsoV3.dol"
BP_FILE = "BattleParamEntry_lab.dat"
BP_SIZES = (0x24, 0x30, 0x20, 0x30)               # stats, attaque, résistances, mouvement (0x60 entrées x 4)
BP_WORDS = 2 * 9 + 2 * 12 + 2 * 8 + 3 * 12
PARTICLES, PART_SIZE, PART_N, PART_BASE = "particleentrya31.dat", 0x98, 15, 0x200
SE_SET, SE_BANK, SE_FIRST, SE_PITCH = 17, 3, 0x38, 0x7000   # jeu GC de la zone 0x1F ; ids DC 0x30038.. ; 11 025 Hz
SE_BUDGET = 170 * 1024                            # part de la forme 1 dans la RAM son restante (consigne du coordinateur)


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def tag(name, source="olga1.cpp", src=EXT):
    """Mots de la ligne « // @name ... » d'une source du lot."""
    m = re.search(r"^//\s*@" + name + r"\s+(.+)$", (src / source).read_text(), re.M)
    if not m:
        raise SystemExit(f"ext/enemy193a/{source} : ligne @{name} absente")
    return m.group(1).split()


def se_ids():
    """Ids GC des sons du lot, dans l'ordre des ids DC 0x30038.."""
    return [int(x, 0) for x in tag("se193a")]


# ---------------------------------------------------------------------------------------------
# Essai sous qemu-sh4 : même banc que le Gol Dragon (tools/dc/enemy174.py)
# ---------------------------------------------------------------------------------------------

def selftest_one(work, variant="gc", src=EXT, data=None):
    """([(cas, réussi)], bouchons, cas attendus), ou un texte d'erreur ; None sans qemu-sh4."""
    e174 = _load("enemy174")
    saved = (e174.SOURCES, e174.TEST, e174.tag)
    e174.SOURCES, e174.TEST = SOURCES, TEST
    e174.tag = lambda name, source="olga1.cpp", s=src: tag(name, source, s)
    try:
        return e174.selftest_one(work, variant, src, data)
    finally:
        e174.SOURCES, e174.TEST, e174.tag = saved


def selftest(work, say=print):
    """Les deux variantes. Vrai si tous les cas réussissent (ou si qemu-sh4 manque : dit, pas réussi)."""
    ok = True
    for v, what in (("gc", "tables GC factices"), ("dc", "sans table, replis DC")):
        st = selftest_one(pathlib.Path(work) / "s193a", v)
        if st is None:
            say("essai 193a sous qemu-sh4 : non fait (qemu-sh4 absent)")
            return True
        if not isinstance(st, tuple):
            say(f"essai 193a sous qemu-sh4 ({what}) : ÉCHEC ({st})")
            ok = False
            continue
        cases, nstubs, want = st
        bad = [c for c, good in cases if not good]
        good = not bad and [c for c, _ in cases] == list(range(1, want + 1))
        say(f"essai 193a sous qemu-sh4 ({what}, {nstubs} fonctions du jeu sans effet) : {len(cases) - len(bad)}/"
            f"{len(cases)} cas OK (attendu {want})" + (f", en échec : {bad}" if bad else ""))
        ok &= good
    return ok


# ---------------------------------------------------------------------------------------------
# Données du disque GC
# ---------------------------------------------------------------------------------------------

def bp_rows(bp):
    """[(94 mots)] des quatre difficultés, indices de la ligne @bp193a (2 stats, 2 attaques, 2 résistances, 3 mouvements)."""
    n = 0x180 // 4
    if len(bp) != 4 * n * sum(BP_SIZES):
        raise SystemExit(f"{BP_FILE} : {len(bp)} octets inattendus")
    idx = [[int(x, 16) for x in t.split(",")] for t in tag("bp193a", "bp193a.cpp")]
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


def particle_rows(blob):
    """Les entrées GC de la ligne @part193a (gros-boutistes) au format DC : mots retournés, nom et drapeaux tels quels."""
    ids = [int(x, 16) - PART_BASE for x in tag("part193a", "olga1_fx.cpp")]
    if len(ids) != PART_N or ids != list(range(ids[0], ids[0] + PART_N)) or len(blob) < (max(ids) + 1) * PART_SIZE:
        raise SystemExit(f"{PARTICLES} : {len(blob)} octets, genres {ids}")
    rows = []
    for i in ids:
        e = blob[i * PART_SIZE:(i + 1) * PART_SIZE]
        w = list(struct.unpack("<4I", e[:16]) + struct.unpack(">30I", e[16:0x88]) + struct.unpack("<4I", e[0x88:]))
        rows.append((e[:16].split(b"\0")[0].decode("ascii", "replace"), w))
    return rows


def gc_data_source(bp, blob, say=print):
    """Texte de gc_data193a.cpp (remplace bp_dc.cpp)."""
    rows, parts = bp_rows(bp), particle_rows(blob)
    for d, w in enumerate(rows):
        st = struct.unpack("<18H", struct.pack("<9I", *w[:9]))
        mv, mm, mx = (struct.unpack("<6f6i", struct.pack("<12I", *w[k:k + 12])) for k in (58, 70, 82))
        say(f"combat {('Normal', 'Hard', 'Very Hard', 'Ultimate')[d]:9} : ATP {st[0]}, PV {st[3]} ; sabre {mv[0]:g}, "
            f"tirs {mv[1]:g}, laser {mv[2]:g}, rayon {mv[3]:g}, envol {mv[4]:g} ; seuils {list(mv[6:10])} ; cri "
            f"{mv[10]}+{mv[11]} ; mines {mm[0]:g} ; virage {mx[4]:g}")
    say(f"particules : {len(parts)} entrées, {' '.join(n for n, _w in parts)}")

    def body(ws):
        return "\n".join("    " + ", ".join(f"0x{x:08X}" for x in w) + "," for w in ws)
    return (f"// Généré par tools/dc/enemy193a.py depuis {BP_FILE} et {PARTICLES} (disque GC) : ne pas versionner.\n"
            "// @flags -O4\n"
            "// [difficulté 0..3][stats 2 x 9, attaques 2 x 12, résistances 2 x 8, mouvements 3 x 12 mots]\n"
            f"extern \"C\" const unsigned long ext193a_gc_bp[4 * {BP_WORDS}] = {{\n" + body(rows) + "\n};\n"
            "extern \"C\" const unsigned long *const ext193a_bp_table = ext193a_gc_bp;\n"
            "// genres GC de la ligne @part193a, 38 mots (0x98 octets) chacun\n"
            f"extern \"C\" const unsigned long ext193a_gc_particles[{PART_N} * 38] = {{\n" + body(w for _n, w in parts) + "\n};\n"
            "extern \"C\" const unsigned long *const ext193a_ptcl_table = ext193a_gc_particles;\n")


def gc_data(gc, work, say=print):
    """Écrit work/gc_data193a.cpp (appelé par zone193.py) ; rend son chemin."""
    gc, out = pathlib.Path(gc), pathlib.Path(work) / "gc_data193a.cpp"
    out.write_text(gc_data_source((gc / BP_FILE).read_bytes(), (gc / PARTICLES).read_bytes(), say), encoding="utf-8")
    return out


def add_sounds(m, gc, say=print, first=SE_FIRST):
    """Sons du lot ajoutés à la banque 3 de la MLT `m` (mlt.parse), bourrée jusqu'à l'entrée `first`. Dit le total."""
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import mlt, musyx, sebank               # noqa: E402
    s = m.bank(SE_BANK).sosb
    n0 = len(s.entries)
    if n0 > first:
        raise SystemExit(f"banque 3 : {n0} entrées, le lot 193a commence à {first:#x}")
    pad = next(e for e in s.entries if e.chunk is not None)
    for _ in range(first - n0):                          # copies d'une entrée, sans échantillon de plus
        e = mlt.Sosp(bytes(pad.raw))
        e.chunk = pad.chunk
        s.entries.append(e)
    gc = pathlib.Path(gc)
    groups = musyx.read_sound_bin((gc / "sound.bin").read_bytes())
    gt = musyx.GameTables((gc / DOL).read_bytes())
    rows = sebank.add_gc_sounds(m, SE_BANK, groups, gt, se_ids(), SE_SET, pitch=SE_PITCH)
    ids = [int(r["dc_id"], 16) for r in rows]
    if ids != list(range(SE_BANK << 16 | first, (SE_BANK << 16 | first) + len(ids))):
        raise SystemExit(f"sons : ids {[r['dc_id'] for r in rows]}")
    if first + len(ids) > 0x80:
        raise SystemExit(f"banque 3 : dernier son {first + len(ids) - 1:#x}, sdShotPlay s'arrête à 0x7f")
    for r in rows:
        say(f"  son GC {r['game_id']:>8} -> MusyX {r['sfx']:4} -> DC {r['dc_id']} ({r['dc_samples']} éch., "
            f"{r['dc_bytes']} octets)")
    total = sum(r["dc_bytes"] for r in rows)
    say(f"  forme 1 : {len(rows)} sons, {total} octets de RAM son"
        + (f" (au-delà de la part prévue, {SE_BUDGET} octets)" if total > SE_BUDGET else ""))
    return rows


def convert(a, say):
    gc, work = pathlib.Path(a.gc_files).resolve(), pathlib.Path(a.out).resolve()
    if work == EP2 or EP2 in work.parents:
        raise SystemExit("--out : hors du dépôt (les sorties contiennent le jeu)")
    work.mkdir(parents=True, exist_ok=True)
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
        (work / "SE_OLGA1.MLT").write_bytes(out)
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
