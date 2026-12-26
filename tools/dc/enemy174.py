#!/usr/bin/env python3
"""Phase 174, lot A (docs/dc/288-gol-dragon.md) : boss GC Gol Dragon (type 0xCC) sur le DC (ext/enemy174/).

--selftest DIR    goldragon.cpp, goldragon_fx.cpp, bp174.cpp et selftest_goldragon.cpp compilés par mwshc, liés à
                  0x10001000 et lancés sous qemu-sh4, deux fois : avec de fausses tables GC, puis sans (bp_dc.cpp :
                  replis). Sans disque.
convert           tout ce qui vient du disque GC, écrit dans --out (hors du dépôt) :
                    ZONE174_GOLDRAGON.BML   modèles et motions (ligne @bml174 de goldragon.cpp), sans les motions inutiles
                    gc_data174.cpp       BattleParamEntry_lab.dat, indices de la ligne @bp174, 4 difficultés ;
                                         particules de la ligne @part174 (particleentrya33.dat)
                    REPORT.txt
--sounds IN.MLT   (avec convert) ajoute aussi les sons de la ligne @se174 à la banque 3 d'une MLT DC (SE_BOSS01.MLT) :
                  écrit SE_GOLDRAGON.MLT, pour mesurer et pour écouter. L'intégration appelle add_sounds sur sa MLT.
--first N         (avec --sounds) numéro du premier son dans la banque 3 (0x20 ; EXT174_SE de enemy174.h doit suivre)

Pour l'intégration (zoneNNN.py) : convert_models, gc_data_source, se_ids, add_sounds, selftest.
Les sorties contiennent le jeu : elles restent hors du dépôt.

Usage :
  python3 -I tools/dc/enemy174.py --selftest DIR
  python3 -I tools/dc/enemy174.py convert --gc-files disc/extract/files --out DIR [--sounds SE.MLT [--first 0x20]]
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
EXT = EP2 / "ext" / "enemy174"
SOURCES = ["goldragon.cpp", "goldragon_fx.cpp", "bp174.cpp", "arena_stub.cpp"]   # puis l'essai
TEST = "selftest_goldragon.cpp"
VARIANTS = {"gc": "", "dc": "#define SELFTEST_DC 1\n", "real": "#define SELFTEST_REAL 1\n"}

DOL = "PsoV3.dol"
BP_FILE = "BattleParamEntry_lab.dat"
BP_SIZES = (0x24, 0x30, 0x20, 0x30)               # stats, attaque, résistances, mouvement (0x60 entrées x 4)
BP_WORDS = 9 + 5 * 12 + 8 + 3 * 12
PARTICLES, PART_SIZE, PART_N = "particleentrya33.dat", 0x98, 21     # genres GC de la ligne @part174
INSTANCE = 0xC48                                  # boss, queue, sphères, listes : vérifié par l'essai
SE_SET, SE_BANK, SE_FIRST, SE_PITCH = 21, 3, 0x20, 0x7000   # jeu GC du boss ; ids DC 0x30020.. ; 11 025 Hz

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


TEX_BUFFER = 0x40000                     # nj_texture_buffer (8C42D660) : tampon de décompression de TBinModel_load_bml

def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def sha1(b):
    return hashlib.sha1(b).hexdigest()


def tag(name, source="goldragon.cpp", src=EXT):
    """Mots de la ligne « // @name ... » d'une source du lot."""
    m = re.search(r"^//\s*@" + name + r"\s+(.+)$", (src / source).read_text(), re.M)
    if not m:
        raise SystemExit(f"ext/enemy174/{source} : ligne @{name} absente")
    return m.group(1).split()


def se_ids():
    """Ids GC des sons du lot, dans l'ordre des ids DC 0x30020.."""
    return [int(x, 0) for x in tag("se174")]


# ---------------------------------------------------------------------------------------------
# Essai sous qemu-sh4
# ---------------------------------------------------------------------------------------------

def selftest_one(work, variant="gc", src=EXT, data=None, cpu=120):
    """([(cas, réussi)], bouchons, cas attendus), ou un texte d'erreur ; None sans qemu-sh4.
    `data` : gc_data174.cpp, pour la variante « real » (combats simulés avec les vrais paramètres).
    `cpu` : secondes de processeur laissées à qemu ; au-delà, un texte d'erreur."""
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
    for i, name in enumerate([*SOURCES, *([data] if data else ["bp_dc.cpp"] if variant == "dc" else []), TEST]):
        text = (src / name).read_text()
        name = pathlib.Path(name).name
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
    # limite en temps de processeur, pas en temps réel : une machine chargée ne fait plus échouer l'essai (phase 425)
    r = subprocess.run(["sh", "-c", 'ulimit -c 0; ulimit -t "$1"; shift; exec "$@"', "sh", str(cpu), qemu, str(d / "t.exe")],
                       capture_output=True, timeout=10 * cpu)
    if r.returncode or len(r.stdout) % 4:
        return r.stderr.decode("latin-1").strip()[-300:] or f"code {r.returncode}"
    words = struct.unpack(f"<{len(r.stdout) // 4}I", r.stdout)
    return [(w >> 1, bool(w & 1)) for w in words], len(stubs), int(tag("cases", TEST, src)[0])


def selftest(work, say=print):
    """Les deux variantes. Vrai si tous les cas réussissent (ou si qemu-sh4 manque : dit, pas réussi)."""
    ok = True
    for v, what in (("gc", "tables GC factices"), ("dc", "sans table, replis DC")):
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
    """{chemin DC: octets} : BML convertis, entrées dans l'ordre des descripteurs des sources (.gj -> .nj)."""
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import bml                              # noqa: E402
    gc, work = pathlib.Path(gc), pathlib.Path(work)
    names, files = tag("bml174"), {}
    for gname, dname, cpp in zip(names[::2], names[1::2], ("goldragon.cpp",)):
        src, tmp = gc / gname, work / ("conv_" + dname)
        r = subprocess.run([sys.executable, "-I", str(EP2 / "tools" / "convert" / "cli.py"), "conv", str(src), str(tmp),
                            "--log", str(work / (dname + ".log.json"))], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f"tools/convert/cli.py conv : {(r.stdout + r.stderr).strip()[-1500:]}")
        arc = bml.read(tmp.read_bytes(), False)
        for e in arc.entries:
            if e.name.endswith(".gj"):
                e.name = e.name[:-3] + ".nj"
        text = (EXT / cpp).read_text()
        want = re.findall(r'"([\w]+\.njm?)"', text)
        n_gc = len(arc.entries)
        arc.entries = [e for e in arc.entries if e.name in want]   # motions des phases jamais atteintes : retirées
        if [e.name for e in arc.entries] != want or f'"{dname}"' not in text:
            raise SystemExit(f"{dname} : entrées {[e.name for e in arc.entries]}, attendu {want}")
        if any(max(e.dsize, e.tex_dsize) > TEX_BUFFER for e in arc.entries):
            raise SystemExit(f"{dname} : une entrée dépasse le tampon du jeu ({TEX_BUFFER:#x})")
        data = bml.write(arc, False)
        if [(e.name, e.payload()) for e in bml.read(data, False).entries] != [(e.name, e.payload()) for e in arc.entries]:
            raise SystemExit(f"{dname} : relecture différente")
        out = work / dname.upper()
        out.write_bytes(data)
        files["/PSO/" + out.name] = data
        say(f"modèle : {gname} ({src.stat().st_size} octets GC) -> /PSO/{out.name} {len(data)} octets, sha1 {sha1(data)[:12]}… ; "
            f"{len(arc.entries)} entrées sur {n_gc}")
    return files


def bp_rows(bp):
    """[(113 mots)] des quatre difficultés, indices de la ligne @bp174 (stats, 5 attaques, résistances, 3 mouvements)."""
    n = 0x180 // 4
    if len(bp) != 4 * n * sum(BP_SIZES):
        raise SystemExit(f"{BP_FILE} : {len(bp)} octets inattendus")
    idx = [[int(x, 16) for x in t.split(",")] for t in tag("bp174", "bp174.cpp")]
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
    """Les entrées GC de la ligne @part174 (gros-boutistes) au format DC : mots retournés, nom et 16 octets de drapeaux tels quels."""
    ids = [int(x, 16) - 0x200 for x in tag("part174", "goldragon_fx.cpp")]
    if len(ids) != PART_N or len(blob) < (max(ids) + 1) * PART_SIZE:
        raise SystemExit(f"{PARTICLES} : {len(blob)} octets, {len(ids)} genres demandés")
    rows = []
    for i in ids:
        e = blob[i * PART_SIZE:(i + 1) * PART_SIZE]
        w = list(struct.unpack("<4I", e[:16]) + struct.unpack(">30I", e[16:0x88]) + struct.unpack("<4I", e[0x88:]))
        rows.append((e[:16].split(b"\0")[0].decode("ascii", "replace"), w))
    return rows


def gc_data_source(bp, blob, dol_raw=None, say=print):
    """Texte de gc_data174.cpp (remplace bp_dc.cpp). Rien ne vient du DOL : l'argument garde la forme de enemy174."""
    rows, parts = bp_rows(bp), particle_rows(blob)
    for d, w in enumerate(rows):
        st = struct.unpack("<18H", struct.pack("<9I", *w[:9]))
        mv, cam, cp = (struct.unpack("<6f6i", struct.pack("<12I", *w[k:k + 12])) for k in (77, 89, 101))
        say(f"combat {('Normal', 'Hard', 'Very Hard', 'Ultimate')[d]:9} : ATP {st[0]}, PV {st[3]}, EXP {w[7]} ; souffle {mv[0]:g}, "
            f"boule {mv[1]:g} ; marche {mv[4]:g}, vol {mv[5]:g} ; {mv[10]} copies de {mv[9]} PV ; palier {cp[2]:g} % ; caméra "
            f"{[round(x, 1) for x in cam[:6]]}")
    say(f"particules : {len(parts)} entrées, {' '.join(n for n, _w in parts)}")

    def body(ws):
        return "\n".join("    " + ", ".join(f"0x{x:08X}" for x in w) + "," for w in ws)
    return (f"// Généré par tools/dc/enemy174.py depuis {BP_FILE} et {PARTICLES} (disque GC) : ne pas versionner.\n"
            "// @flags -O4\n"
            "// [difficulté 0..3][stats 9, attaques 5 x 12, résistances 8, mouvements 3 x 12 mots]\n"
            f"extern \"C\" const unsigned long ext174_gc_bp[4 * {BP_WORDS}] = {{\n" + body(rows) + "\n};\n"
            "extern \"C\" const unsigned long *const ext174_bp_table = ext174_gc_bp;\n"
            "// genres GC de la ligne @part174, 38 mots (0x98 octets) chacun\n"
            f"extern \"C\" const unsigned long ext174_gc_particles[{PART_N} * 38] = {{\n" + body(w for _n, w in parts) + "\n};\n"
            "extern \"C\" const unsigned long *const ext174_ptcl_table = ext174_gc_particles;\n")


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
    say(f"  {len(rows)} sons, {sum(r['dc_bytes'] for r in rows)} octets de RAM son")
    return rows


def convert(a, say):
    gc, work = pathlib.Path(a.gc_files).resolve(), pathlib.Path(a.out).resolve()
    if work == EP2 or EP2 in work.parents:
        raise SystemExit("--out : hors du dépôt (les sorties contiennent le jeu)")
    work.mkdir(parents=True, exist_ok=True)
    convert_models(gc, work, say)
    (work / "gc_data174.cpp").write_text(gc_data_source((gc / BP_FILE).read_bytes(), (gc / PARTICLES).read_bytes(),
                                                        (gc / DOL).read_bytes(), say), encoding="utf-8")
    st = selftest_one(work, "real", data=work / "gc_data174.cpp")
    if st is None:
        say("combat simulé avec les vrais paramètres : non fait (qemu-sh4 absent)")
    else:
        bad = [c for c, ok in st[0] if not ok] if isinstance(st, tuple) else st
        if bad:
            raise SystemExit(f"essai avec les données du disque : {bad}")
        say(f"essai avec les données du disque, seize combats simulés : {len(st[0])} cas OK")
    sys.path.insert(0, str(EP2 / "tools" / "study"))
    import zone_model                                    # noqa: E402
    h, v = zone_model.loose_mem(str(work), [x.upper() for x in tag("bml174")[1::2]])
    say(f"mémoire des BML (modèle de docs/11) : tas {h} octets, VRAM {v} octets")
    if a.sounds:
        from convert import mlt                          # noqa: E402
        m = mlt.parse(pathlib.Path(a.sounds).read_bytes())
        end = mlt.aica_end(m)
        add_sounds(m, gc, say, a.first)
        out = mlt.build(m)
        (work / "SE_GOLDRAGON.MLT").write_bytes(out)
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
