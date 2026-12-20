#!/usr/bin/env python3
"""Phase 167, lot A (docs/dc/273-gi-gue.md) : ennemi GC Gi Gue (type 0xDA) sur le DC (ext/enemy167a/).

--selftest DIR    gigue.cpp, bp167a.cpp et selftest_gigue.cpp compilés par mwshc, liés à 0x10001000 et lancés
                  sous qemu-sh4, deux fois : avec une fausse table GC, puis sans table (replis DC). Sans disque.
convert           tout ce qui vient du disque GC, écrit dans --out (hors du dépôt) :
                    ZONE167A_GIGUE.BML   modèle : bm_ene_gi_gue.bml de gsl_jungle05.gsl, par tools/convert
                    gc_data167a.cpp      BattleParamEntry_lab.dat, indice de la ligne @bp167a, 4 difficultés ;
                                         particules 0x201..0x206 (particleentrya23.dat, entrées 1 à 6)
                    REPORT.txt
--sounds IN.MLT   (avec convert) ajoute aussi les sons de la ligne @se167a à la banque 3 d'une MLT DC : écrit
                  SE_GIGUE.MLT, pour mesurer et pour écouter. L'intégration appelle add_sounds sur sa MLT.

Pour l'intégration (zoneNNN.py) : convert_models, gc_data_source, se_ids, add_sounds, selftest, report_selftest.
Les sorties contiennent le jeu : elles restent hors du dépôt.

Usage :
  python3 -I tools/dc/enemy167a.py --selftest DIR
  python3 -I tools/dc/enemy167a.py convert --gc-files disc/extract/files --out DIR [--sounds SE_DUEL02.MLT]
"""
import argparse
import csv
import hashlib
import importlib.util
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
ROOT = (EP2 / "decomp").resolve()
EXT = EP2 / "ext" / "enemy167a"
SOURCES = ["gigue.cpp", "bp167a.cpp"]             # puis l'essai
TEST = "selftest_gigue.cpp"
VARIANTS = {"gc": "", "dc": "#define SELFTEST_DC 1\n"}

GSL = "gsl_jungle05.gsl"
BP_FILE = "BattleParamEntry_lab.dat"
BP_SIZES = (0x24, 0x30, 0x20, 0x30)               # stats, attaque, résistances, mouvement (0x60 entrées x 4)
PARTICLES, PART_SIZE = "particleentrya23.dat", 0x98
PART_FIRST, PART_N = 1, 6                         # genres GC 0x201..0x206
# effet GC absent des 55 effets du DC (8C47F8A4) -> effet DC voisin (explosion du genre commun 0xFB)
EFFECT_DC = {0xBFE3D: 0xB71F7}
SE_SET, SE_BANK, SE_FIRST, SE_PITCH = 12, 3, 0x70, 0x7000   # jeu GC Jungle ; ids DC 0x30070.. ; 11 025 Hz

SELFTEST_START = """\t.text
\t.global _start
_start:\tmov\t#0,r0
\tlds\tr0,fpscr
\tmov.l\tL_main,r0
\tmov.l\tL_buf,r4
\tjsr\t@r0
\tnop
\tmov\tr0,r6
\tshll2\tr6
\tmov\t#4,r3
\tmov\t#1,r4
\tmov.l\tL_buf,r5
\ttrapa\t#0x13
\tmov\t#1,r3
\tmov\t#0,r4
\ttrapa\t#0x11
\t.balign 4
L_main:\t.long\t_selftest_main
L_buf:\t.long\tselftest_buf
\t.section .bss.buf,"aw",@nobits
\t.balign 4
selftest_buf:\t.zero\t4096
"""


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def sha1(b):
    return hashlib.sha1(b).hexdigest()


def tag(name, source="gigue.cpp", src=EXT):
    """Mots de la ligne « // @name ... » d'une source du lot."""
    m = re.search(r"^//\s*@" + name + r"\s+(.+)$", (src / source).read_text(), re.M)
    if not m:
        raise SystemExit(f"ext/enemy167a/{source} : ligne @{name} absente")
    return m.group(1).split()


def se_ids():
    """Ids GC des sons du lot, dans l'ordre des ids DC 0x30070.."""
    return [int(x, 0) for x in tag("se167a")]


# ---------------------------------------------------------------------------------------------
# Essai sous qemu-sh4
# ---------------------------------------------------------------------------------------------

def selftest_one(work, variant="gc", src=EXT):
    """([(cas, réussi)], bouchons, cas attendus), ou un texte d'erreur ; None sans qemu-sh4."""
    qemu = shutil.which("qemu-sh4")
    if not qemu:
        return None
    ext = _load("extension")
    mwc = ext.load_module("make_patch").load_mwc()
    d = pathlib.Path(work) / f"selftest-{variant}"
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    os.environ["EXT_TMP"] = str(d)
    shutil.copytree(src / "include", d / "include")
    with open(ROOT / "symbols" / "functions.csv") as f:
        funcs = {int(r["address"], 16): r["name"] for r in csv.DictReader(f)}
    objs, glob, undef, allowed = [], set(), set(), {"_" + n for n in funcs.values()}
    for i, name in enumerate([*SOURCES, TEST]):
        text = (src / name).read_text()
        one = d / name
        one.write_text(VARIANTS[variant] + text if name == TEST else text)
        tmp = d / f"src{i}"
        tmp.mkdir()
        mwc.compile_source(one, [], str(tmp))
        t, g, u = ext.object_to_asm((tmp / "out.o").read_bytes(), f"t{i}")
        (d / f"s{i}.s").write_text(t)
        ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(d / f"s{i}.o"), str(d / f"s{i}.s")])
        objs.append(str(d / f"s{i}.o"))
        glob |= set(g)
        undef |= u
        if name != TEST:
            allowed |= {n for n, v in ext.at_syms(text).items() if v in funcs}
    (d / "start.s").write_text(SELFTEST_START)
    ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(d / "start.o"), str(d / "start.s")])
    stubs = sorted(undef - glob)
    bad = sorted(set(stubs) - allowed)
    if bad:
        return f"symboles sans bouchon qui ne sont pas des fonctions du jeu : {bad}"
    ld = ["ENTRY(_start)", "SECTIONS {", " .all 0x10001000 : { *start.o(.text) *(.text.*) *(.rodata.*) *(.data.*)"
          " *(.bss.*) . = ALIGN(4); }", "}"] + [f"{ext.asm_name(n)} = _stub_generic;" for n in stubs]
    (d / "t.ld").write_text("\n".join(ld) + "\n")
    ext.run(["sh-elf-ld", "-EL", "-T", str(d / "t.ld"), "-o", str(d / "t.elf"), str(d / "start.o"), *objs])
    ext.run(["sh-elf-objcopy", "-O", "binary", str(d / "t.elf"), str(d / "t.bin")])
    b = (d / "t.bin").read_bytes()
    eh = struct.pack("<16sHHIIIIIHHHHHH", b"\x7fELF\x01\x01\x01" + bytes(9), 2, 42, 1, 0x10001000, 52, 0, 0, 52,
                     32, 1, 40, 0, 0)
    ph = struct.pack("<8I", 1, 0x1000, 0x10001000, 0x10001000, len(b), len(b), 7, 0x1000)
    (d / "t.exe").write_bytes((eh + ph).ljust(0x1000, b"\0") + b)
    (d / "t.exe").chmod(0o755)
    r = subprocess.run([qemu, str(d / "t.exe")], capture_output=True, timeout=120)
    if r.returncode or len(r.stdout) % 4:
        return r.stderr.decode("latin-1").strip()[-300:] or f"code {r.returncode}"
    words = struct.unpack(f"<{len(r.stdout) // 4}I", r.stdout)
    return [(w >> 1, bool(w & 1)) for w in words], len(stubs), int(tag("cases", TEST, src)[0])


def selftest(work, say=print):
    """Les deux variantes. Vrai si tous les cas réussissent (ou si qemu-sh4 manque : dit, pas réussi)."""
    ok = True
    for v, what in (("gc", "table GC factice"), ("dc", "sans table, replis DC")):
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

def convert_models(gc, work, say=print):
    """{chemin DC: octets} : BML converti, entrées dans l'ordre du descripteur de gigue.cpp (.gj -> .nj)."""
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import bml, gsl                         # noqa: E402
    gc, work = pathlib.Path(gc), pathlib.Path(work)
    gname, dname = tag("bml167a")[:2]
    ents = {e.name: e for e in gsl.read((gc / GSL).read_bytes())}
    if gname not in ents:
        raise SystemExit(f"{GSL} : {gname} absent")
    src, tmp = work / gname, work / ("conv_" + dname)
    src.write_bytes(ents[gname].payload())
    r = subprocess.run([sys.executable, "-I", str(EP2 / "tools" / "convert" / "cli.py"), "conv", str(src), str(tmp),
                        "--log", str(work / (dname + ".log.json"))], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"tools/convert/cli.py conv : {(r.stdout + r.stderr).strip()[-1500:]}")
    arc = bml.read(tmp.read_bytes(), False)
    for e in arc.entries:
        if e.name.endswith(".gj"):
            e.name = e.name[:-3] + ".nj"
    data = bml.write(arc, False)
    back = [e.name for e in bml.read(data, False).entries]
    want = re.findall(r'"([\w]+\.njm?)"', (EXT / "gigue.cpp").read_text())
    if back != want:
        raise SystemExit(f"{dname} : entrées {back}, attendu {want}")
    out = work / dname.upper()
    out.write_bytes(data)
    say(f"modèle : {gname} ({src.stat().st_size} octets GC) -> /PSO/{out.name} {len(data)} octets, sha1 "
        f"{sha1(data)[:12]}… ; {len(back)} entrées dans l'ordre du descripteur")
    return {"/PSO/" + out.name: data}


def bp_rows(bp):
    """[(41 mots)] des quatre difficultés, indice de la ligne @bp167a."""
    n = 0x180 // 4
    if len(bp) != 4 * n * sum(BP_SIZES):
        raise SystemExit(f"{BP_FILE} : {len(bp)} octets inattendus")
    idx = [int(x, 16) for x in tag("bp167a", "bp167a.cpp")[0].split(",")]
    rows = []
    for d in range(4):
        words, base = [], 0
        for size, i in zip(BP_SIZES, idx):
            words += struct.unpack_from(f"<{size // 4}I", bp, base + (d * n + i) * size)
            base += 4 * n * size
        rows.append(words)
    return rows


def particle_rows(blob):
    """Six entrées GC (gros-boutistes) au format DC : mots retournés, nom et 16 octets de drapeaux tels quels."""
    rows = []
    for i in range(PART_FIRST, PART_FIRST + PART_N):
        e = blob[i * PART_SIZE:(i + 1) * PART_SIZE]
        if len(e) != PART_SIZE or not e.startswith(b"gigue_"):
            raise SystemExit(f"{PARTICLES} : entrée {i} inattendue")
        w = list(struct.unpack("<4I", e[:16]) + struct.unpack(">30I", e[16:0x88]) + struct.unpack("<4I", e[0x88:]))
        w[5] = EFFECT_DC.get(w[5], w[5])
        rows.append((e[:16].split(b"\0")[0].decode("ascii"), w))
    return rows


def gc_data_source(bp, blob, say=print):
    """Texte de gc_data167a.cpp (remplace bp_dc.cpp)."""
    rows, parts = bp_rows(bp), particle_rows(blob)
    for d, w in enumerate(rows):
        mv = struct.unpack("<6f6i", struct.pack("<12I", *w[29:]))
        st = struct.unpack("<18H", struct.pack("<9I", *w[:9]))
        rng, ang = struct.unpack("<fi", struct.pack("<2I", *w[11:13]))
        say(f"combat {('Normal', 'Hard', 'Very Hard', 'Ultimate')[d]:9} : ATP {st[0]}, PV {st[3]}, EXP {w[7]}, portée "
            f"{rng:g}, angle {ang:#x} ; vol {mv[0]:g}, missile vitesse {mv[1]:g} puissance {mv[6]}, tir vitesse {mv[2]:g} "
            f"puissance {mv[7]}, accél. {mv[3]:g} pas {mv[4]:g}, confusion {mv[5]:g}, niveau des techniques {mv[8]}, "
            f"barrière {mv[9]} s, durée d'attaque {mv[10]}")
    say("particules : " + ", ".join(f"{0x200 + PART_FIRST + i:#x} {n} effet {w[5]:#x}" for i, (n, w) in enumerate(parts)))

    def body(ws):
        return "\n".join("    " + ", ".join(f"0x{x:08X}" for x in w) + "," for w in ws)
    return (f"// Généré par tools/dc/enemy167a.py depuis {BP_FILE} et {PARTICLES} (disque GC) : ne pas versionner.\n"
            "// @flags -O4\n"
            "// [difficulté 0..3][stats 9, attaque 12, résistances 8, mouvement 12 mots]\n"
            "extern \"C\" const unsigned long ext167a_gc_bp[4 * 41] = {\n" + body(rows) + "\n};\n"
            "extern \"C\" const unsigned long *const ext167a_bp_table = ext167a_gc_bp;\n"
            "// genres GC 0x201..0x206, 38 mots (0x98 octets) chacun\n"
            "extern \"C\" const unsigned long ext167a_gc_particles[6 * 38] = {\n" + body(w for _n, w in parts) + "\n};\n"
            "extern \"C\" const unsigned long *const ext167a_particle_table = ext167a_gc_particles;\n")


def add_sounds(m, gc, say=print, first=SE_FIRST):
    """Sons du lot ajoutés à la banque 3 de la MLT `m` (mlt.parse), bourrée jusqu'à l'entrée `first`."""
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import mlt, musyx, sebank               # noqa: E402
    s = m.bank(SE_BANK).sosb
    n0 = len(s.entries)
    if n0 > first:
        raise SystemExit(f"banque 3 : {n0} entrées, le lot commence à {first:#x}")
    pad = next(e for e in s.entries if e.chunk is not None)
    for _ in range(first - n0):                          # copies d'une entrée, sans échantillon de plus
        e = mlt.Sosp(bytes(pad.raw))
        e.chunk = pad.chunk
        s.entries.append(e)
    gc = pathlib.Path(gc)
    groups = musyx.read_sound_bin((gc / "sound.bin").read_bytes())
    gt = musyx.GameTables((gc / "PsoV3.dol").read_bytes())
    rows = sebank.add_gc_sounds(m, SE_BANK, groups, gt, se_ids(), SE_SET, pitch=SE_PITCH)
    ids = [int(r["dc_id"], 16) for r in rows]
    if ids != list(range(SE_BANK << 16 | first, (SE_BANK << 16 | first) + len(ids))):
        raise SystemExit(f"sons : ids {[r['dc_id'] for r in rows]}")
    for r in rows:
        say(f"  son GC {r['game_id']:>8} -> MusyX {r['sfx']:4} -> DC {r['dc_id']} ({r['dc_samples']} éch., "
            f"{r['dc_bytes']} octets)")
    say(f"  {len(rows)} sons, {sum(r['dc_bytes'] for r in rows)} octets de RAM son")
    return rows


def convert(a, say):
    gc, work = pathlib.Path(a.gc_files).resolve(), pathlib.Path(a.out).resolve()
    if work == EP2 or EP2 in work.parents:
        raise SystemExit("--out : hors du dépôt (les sorties contiennent le jeu)")
    work.mkdir(parents=True, exist_ok=True)
    convert_models(gc, work, say)
    (work / "gc_data167a.cpp").write_text(gc_data_source((gc / BP_FILE).read_bytes(), (gc / PARTICLES).read_bytes(), say),
                                          encoding="utf-8")
    sys.path.insert(0, str(EP2 / "tools" / "study"))
    import zone_model                                    # noqa: E402
    h, v = zone_model.loose_mem(str(work), [tag("bml167a")[1].upper()])
    say(f"mémoire du BML (modèle de docs/11) : tas {h} octets, VRAM {v} octets")
    if a.sounds:
        from convert import mlt                          # noqa: E402
        m = mlt.parse(pathlib.Path(a.sounds).read_bytes())
        end = mlt.aica_end(m)
        add_sounds(m, gc, say)
        out = mlt.build(m)
        (work / "SE_GIGUE.MLT").write_bytes(out)
        say(f"MLT : {len(out)} octets, relue à l'identique : {'oui' if mlt.build(mlt.parse(out)) == out else 'NON'} ; fin "
            f"AICA {end:#x} -> {mlt.aica_end(m):#x}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", choices=["convert"])
    ap.add_argument("--selftest", metavar="DIR")
    ap.add_argument("--gc-files", metavar="DIR")
    ap.add_argument("--out", metavar="DIR")
    ap.add_argument("--sounds", metavar="MLT")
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
