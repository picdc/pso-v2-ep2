#!/usr/bin/env python3
"""Phase 193, lot 193c (docs/dc/313c-olga-demos.md) : les cinq démos du combat d'Olga Flow sur le DC (ext/enemy193c/).

--selftest DIR    demos193c.cpp et selftest_demos193c.cpp compilés par mwshc, liés à 0x10001000 et lancés sous qemu-sh4,
                  deux fois : avec une fausse table de particules, puis sans (ptcl_dc.cpp : repli). Sans disque.
convert           ce qui vient du disque GC, écrit dans --out (hors du dépôt) :
                    gc_data193c.cpp       particules de la ligne @part193c (particleentrya31.dat ; 0x0A4 : particleentry.dat)
                    ZONE193_OPCAM.BML     caméra de démo (Bo06OpCam.rel, quatre motions, dans l'ordre GC) ; il faut
                                          --dc-cam (BOSSOP_CAM_INT1.BML du disque DC, modèle du format)
                    REPORT.txt
--sounds IN.MLT   (avec convert) ajoute les sons de la ligne @se193c à la banque 3 d'une MLT DC, à partir de --first
                  (0x23), pour mesurer : SE_OLGA_DEMOS.MLT. L'intégration appelle add_sounds sur sa MLT.

Pour l'intégration (zone193.py) : gc_data_source, cameras, se_ids, add_sounds, selftest.
Les sorties contiennent le jeu : elles restent hors du dépôt.

Usage :
  python3 -I tools/dc/enemy193c.py --selftest DIR
  python3 -I tools/dc/enemy193c.py convert --gc-files disc/extract/files --out DIR [--dc-cam BML] [--sounds SE.MLT]
"""
import argparse
import importlib.util
import math
import pathlib
import re
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
EXT = EP2 / "ext" / "enemy193c"
CODE = "demos193c.cpp"
SOURCES = [CODE]                                          # puis l'essai
TEST = "selftest_demos193c.cpp"
VARIANTS = {"gc": "", "dc": "#define SELFTEST_DC 1\n"}

DOL = "PsoV3.dol"
PART_AREA, PART_COMMON, PART_SIZE, PART_N = "particleentrya31.dat", "particleentry.dat", 0x98, 16
CAM_SRC, CAM_OUT, CAM_FRAMES = "Bo06OpCam.rel", "/PSO/ZONE193_OPCAM.BML", (180, 500, 350, 285)
AREA = 0x1F                                               # zone GC d'Olga Flow (particleentrya31.dat, Bo06OpCam.rel)
SE_BANK, SE_FIRST, SE_PITCH, SE_RESERVED = 3, 0x23, 0x7000, 0x38   # ids 0x30023..0x30037 réservés au lot (phase 193 : 18 sons)


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


def tag(name, source=CODE, src=EXT):
    """Mots de la ligne « // @name ... » d'une source du lot."""
    m = re.search(r"^//\s*@" + name + r"\s+(.+)$", (src / source).read_text(), re.M)
    if not m:
        raise SystemExit(f"ext/enemy193c/{source} : ligne @{name} absente")
    return m.group(1).split()


def se_ids():
    """Ids GC des sons du lot, dans l'ordre des ids DC 0x30023.."""
    return [int(x, 0) for x in tag("se193c")]


def part_ids():
    return [int(x, 16) for x in tag("part193c")]


# ---------------------------------------------------------------------------------------------
# Essai sous qemu-sh4 (même montage que tools/dc/enemy174.py)
# ---------------------------------------------------------------------------------------------

def selftest_one(work, variant="gc", src=EXT):
    """([(cas, réussi)], bouchons, cas attendus), ou un texte d'erreur ; None sans qemu-sh4.
    Le montage est celui de enemy174.selftest_one, avec les sources de ce lot."""
    e174 = _load("enemy174")
    old = (e174.SOURCES, e174.TEST, e174.VARIANTS)
    e174.SOURCES = SOURCES + (["ptcl_dc.cpp"] if variant == "dc" else [])
    e174.TEST = TEST
    e174.VARIANTS = {"gc": VARIANTS["gc"], "dc193c": VARIANTS["dc"]}      # pas « dc » : enemy174 y ajoute bp_dc.cpp
    try:
        return e174.selftest_one(work, "dc193c" if variant == "dc" else "gc", src)
    finally:
        e174.SOURCES, e174.TEST, e174.VARIANTS = old


def selftest(work, say=print):
    """Les deux variantes. Vrai si tous les cas réussissent (ou si qemu-sh4 manque : dit)."""
    ok = True
    for v, what in (("gc", "fausse table de particules"), ("dc", "sans table, repli DC")):
        st = selftest_one(work, v)
        if st is None:
            say("essai sous qemu-sh4 : non fait (qemu-sh4 absent)")
            return True
        if not isinstance(st, tuple):
            say(f"essai sous qemu-sh4 ({what}) : ÉCHEC ({st})")
            ok = False
            continue
        cases, nstubs, want = st
        bad = [c for c, good in cases if not good]
        good = not bad and [c for c, _ in cases] == list(range(1, want + 1))
        say(f"essai sous qemu-sh4 ({what}, {nstubs} fonctions du jeu sans effet) : {len(cases) - len(bad)}/{len(cases)} "
            f"cas OK (attendu {want})" + (f", en échec : {bad}" if bad else ""))
        ok &= good
    return ok


# ---------------------------------------------------------------------------------------------
# Données du disque GC
# ---------------------------------------------------------------------------------------------

def particle_rows(area, common):
    """Entrées GC de la ligne @part193c au format DC (même conversion que enemy174) : [(nom, 38 mots)].
    Genres 0x200.. : fichier de la zone (particleentrya31.dat) ; en dessous : fichier commun (particleentry.dat)."""
    rows = []
    ids = part_ids()
    if len(ids) != PART_N:
        raise SystemExit(f"@part193c : {len(ids)} genres, attendu {PART_N}")
    for i in ids:
        blob, k = (area, i - 0x200) if i >= 0x200 else (common, i)
        if len(blob) < (k + 1) * PART_SIZE:
            raise SystemExit(f"particules : genre {i:#x} hors du fichier ({len(blob)} octets)")
        e = blob[k * PART_SIZE:(k + 1) * PART_SIZE]
        w = list(struct.unpack("<4I", e[:16]) + struct.unpack(">30I", e[16:0x88]) + struct.unpack("<4I", e[0x88:]))
        rows.append((e[:16].split(b"\0")[0].decode("ascii", "replace"), w))
    return rows


def gc_data_source(area, common, say=print):
    """Texte de gc_data193c.cpp (remplace ptcl_dc.cpp)."""
    rows = particle_rows(area, common)
    say(f"particules : {len(rows)} entrées, {' '.join(f'{i:X}:{n}' for i, (n, _w) in zip(part_ids(), rows))}")
    body = "\n".join("    " + ", ".join(f"0x{x:08X}" for x in w) + "," for _n, w in rows)
    return (f"// Généré par tools/dc/enemy193c.py depuis {PART_AREA} et {PART_COMMON} (disque GC) : ne pas versionner.\n"
            "// @flags -O4\n"
            "// genres GC de la ligne @part193c de demos193c.cpp, 38 mots (0x98 octets) chacun\n"
            f"extern \"C\" const unsigned long ext193c_gc_particles[{PART_N} * 38] = {{\n{body}\n}};\n"
            "extern \"C\" const unsigned long *const ext193c_ptcl_table = ext193c_gc_particles;\n")


def camera_motions(rel):
    """Les motions de caméra d'un .rel GC (racine -> table de n têtes -> NJS_MOTION 0x1C1) : [(images, nœud)]."""
    root = struct.unpack_from(">I", rel, len(rel) - 16)[0]
    table, n = struct.unpack_from(">IH", rel, root)
    out = []
    for k in range(n):
        head = struct.unpack_from(">I", rel, table + 4 * k)[0]
        md, nf, mtype, inp = struct.unpack_from(">IIHH", rel, head)
        if (mtype, inp) != (0x1C1, 4):
            raise SystemExit(f"caméra GC : motion {k} de type {mtype:#x}/{inp}")
        ptr, cnt = struct.unpack_from(">4I", rel, md), struct.unpack_from(">4I", rel, md + 16)
        node = {}
        for bit, p, c in zip((0x1, 0x40, 0x80, 0x100), ptr, cnt):
            fmt = ">I3f" if bit < 0x80 else ">Ii"
            keys = [struct.unpack_from(fmt, rel, p + i * struct.calcsize(fmt)) for i in range(c)]
            if [x[0] for x in keys] != sorted({x[0] for x in keys}) or keys[-1][0] >= nf or \
                    (bit < 0x80 and not all(math.isfinite(v) and abs(v) < 1e5 for x in keys for v in x[1:])):
                raise SystemExit(f"caméra GC : clés inattendues (motion {k}, élément {bit:#x})")
            node[bit] = keys
        out.append((nf, node))
    return out


def cameras(gc, template, say=print):
    """{CAM_OUT: BML} : les quatre motions de Bo06OpCam.rel, dans l'ordre GC (motion = DemoCam.flag), au format du
    BML de caméra DC `template` (octets de BOSSOP_CAM_INT1.BML)."""
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import bml, njm, prs                    # noqa: E402
    mots = camera_motions((pathlib.Path(gc) / CAM_SRC).read_bytes())
    if tuple(nf for nf, _n in mots) != CAM_FRAMES:
        raise SystemExit(f"{CAM_SRC} : images {[nf for nf, _n in mots]}, attendu {CAM_FRAMES}")
    arc = bml.read(template, False)
    proto = arc.entries[0]
    ents = []
    for k, (nf, node) in enumerate(mots):
        blob, ptrs = njm.build_dc(njm.Motion(nf, 0x1C1, 4, [node]))
        pof = njm.pof0_encode(ptrs)
        data = b"NCAM" + struct.pack("<I", len(blob)) + blob + b"POF0" + struct.pack("<I", len(pof)) + pof
        e = bml.BmlEntry(f"bo06opcam_{k}.njm", prs.compress(data), len(data), unk24=proto.unk24, tail=proto.tail)
        ents.append((e, data))
        say(f"caméra : {CAM_SRC} motion {k} -> {e.name}, {nf} images, clés {[len(v) for v in node.values()]}")
    arc.entries = [e for e, _d in ents]
    out = bml.write(arc, False)
    back = bml.read(out, False).entries
    if [(x.name, x.payload()) for x in back] != [(e.name, d) for e, d in ents]:
        raise SystemExit(f"{CAM_OUT} : relecture différente")
    return {CAM_OUT: out}


def add_sounds(m, gc, say=print, first=SE_FIRST, sound_set=None):
    """Sons du lot ajoutés à la banque 3 de la MLT `m`, bourrée jusqu'à `first` (même méthode que enemy174)."""
    e174 = _load("enemy174")
    old = (e174.se_ids, e174.SE_SET)
    e174.se_ids = se_ids
    e174.SE_SET = sound_set if sound_set is not None else find_sound_set(gc)
    try:
        return e174.add_sounds(m, gc, say, first)
    finally:
        e174.se_ids, e174.SE_SET = old


def find_sound_set(gc):
    """Jeu de sons GC de la zone d'Olga Flow (zone GC 0x1F, table des zones de PsoV3.dol : 17)."""
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import musyx                            # noqa: E402
    gt = musyx.GameTables((pathlib.Path(gc) / DOL).read_bytes())
    s = gt.area_set[AREA]
    if not all(gt.sfx_id(i, s) is not None for i in se_ids()):
        raise SystemExit(f"sons : un son du lot manque au jeu GC {s}")
    return s


def convert(a, say):
    gc, work = pathlib.Path(a.gc_files).resolve(), pathlib.Path(a.out).resolve()
    if work == EP2 or EP2 in work.parents:
        raise SystemExit("--out : hors du dépôt (les sorties contiennent le jeu)")
    work.mkdir(parents=True, exist_ok=True)
    (work / "gc_data193c.cpp").write_text(gc_data_source((gc / PART_AREA).read_bytes(), (gc / PART_COMMON).read_bytes(),
                                                         say), encoding="utf-8")
    if a.dc_cam:
        for path, data in cameras(gc, pathlib.Path(a.dc_cam).read_bytes(), say).items():
            (work / pathlib.Path(path).name).write_bytes(data)
            say(f"{path} : {len(data)} octets")
    else:
        say("caméra : non faite (--dc-cam absent)")
    say(f"sons : jeu GC {find_sound_set(gc)}, {len(se_ids())} sons, ids DC {0x30000 | SE_FIRST:#x}.."
        f"{0x30000 | (SE_FIRST + len(se_ids()) - 1):#x} (réservés : ..{0x30000 | (SE_RESERVED - 1):#x})")
    if a.sounds:
        from convert import mlt                          # noqa: E402
        m = mlt.parse(pathlib.Path(a.sounds).read_bytes())
        end = mlt.aica_end(m)
        add_sounds(m, gc, say, a.first)
        out = mlt.build(m)
        (work / "SE_OLGA_DEMOS.MLT").write_bytes(out)
        say(f"MLT : {len(out)} octets ; fin AICA {end:#x} -> {mlt.aica_end(m):#x}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", choices=["convert"])
    ap.add_argument("--selftest", metavar="DIR")
    ap.add_argument("--gc-files", metavar="DIR")
    ap.add_argument("--out", metavar="DIR")
    ap.add_argument("--dc-cam", metavar="BML")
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
