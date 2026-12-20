#!/usr/bin/env python3
"""Phase 184, lot D : Ill Gill (type 0xE1) et Del Lily (type 0x61 de la Tour) sur le DC (ext/enemy184d/).

--selftest DIR    illgill.cpp, lily.cpp et selftest_184d.cpp compilés par mwshc, liés à 0x10001000 et lancés sous
                  qemu-sh4, deux fois : avec une fausse table GC, puis sans table (replis DC). Sans disque.
convert           tout ce qui vient du disque GC, écrit dans --out (hors du dépôt) :
                    ZONE184D_ILLGILL.BML  bm_ene_ill_gill.bml, fichier libre du disque GC, par tools/convert
                    ZONE184D_LILY.BML     bm_ene_dkflower.bml de gsl_jungle07.gsl
                    gc_data184d.cpp       BattleParamEntry_lab.dat (indices BP_ILL et BP_LILY, 4 difficultés) ;
                                          particules 0x222..0x224 (particleentrya35.dat)
                    REPORT.txt
--sounds IN.MLT   (avec convert) ajoute aussi les sons de SE_ILL puis SE_LILY à la banque 3 d'une MLT DC : écrit
                  SE_184D.MLT, pour mesurer et pour écouter. L'intégration appelle add_sounds sur sa MLT.

Pour l'intégration (zoneNNN.py) : convert_models, gc_data_source, se_ids, add_sounds, selftest.
Les sorties contiennent le jeu : elles restent hors du dépôt.

Usage :
  python3 -I tools/dc/enemy184d.py --selftest DIR
  python3 -I tools/dc/enemy184d.py convert --gc-files disc/extract/files --out DIR [--sounds SE_DUEL02.MLT]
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
EXT = EP2 / "ext" / "enemy184d"
SOURCES = ["illgill.cpp", "lily.cpp"]             # puis l'essai
TEST = "selftest_184d.cpp"
VARIANTS = {"gc": "", "dc": "#define SELFTEST_DC 1\n"}

GSL = "gsl_jungle07.gsl"
MODELS = (("bml184d-ill", "illgill.cpp", None), ("bml184d-lily", "lily.cpp", GSL))   # None : fichier libre du disque
KEYS = (0x40, 0.02)                               # clés retirées à moins de 0,35 degré et 0,02 unité de l'interpolation
BP_FILE = "BattleParamEntry_lab.dat"
BP_SIZES = (0x24, 0x30, 0x20, 0x30)               # stats, attaque, résistances, mouvement (0x60 entrées x 4)
BP_ILL = ((0x26,), (0x26, 0x27, 0x28, 0x29), (0x26,), (0x26,))    # PsoV3.dol 80367C0C
BP_LILY = ((0x25,), (0x25,), (0x25,), (0x25,))                    # PsoV3.dol 8043AD9C.. (troisième colonne)
PARTICLES, PART_SIZE = "particleentrya35.dat", 0x98
PART_FIRST, PART_NAMES = 0x22, ("ill_tackle", "ill_kage_a", "ill_kage_b")   # genres GC 0x222..0x224
EFFECT_DC = {0xBFDF7: 0xB71ED}                    # effet GC absent des 55 effets du DC -> voisin (phase 168)

# Sons : ids GC dans l'ordre des SE_BASE de illgill.cpp et de lily.cpp. Jeu GC de la zone 0x23 : 20.
SE_ILL = [0x3A34D, 0x3A34E, 0x3A34F, 0x3A350, 0x3A351, 0x3A352, 0x3A353, 0x3A356, 0x3A357, 0x3A358, 0x39E54, 0x39E55]
SE_LILY = [0x3A339, 0x3A53A, 0x3A33B, 0x3A63C, 0x3A83D, 0x3A83E, 0x3A13F, 0x3A341, 0x3A840]
SE_AREA, SE_SET, SE_BANK, SE_PITCH = 0x23, 20, 3, 0x7000          # 11 025 Hz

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


def tag(name, source, src=EXT):
    """Mots de la ligne « // @name ... » d'une source du lot."""
    m = re.search(r"^//\s*@" + name + r"\s+(.+)$", (src / source).read_text(), re.M)
    if not m:
        raise SystemExit(f"ext/enemy184d/{source} : ligne @{name} absente")
    return m.group(1).split()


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


def selftest_all(work, say=print):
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
    """{chemin DC: octets} : les deux BML convertis, entrées dans l'ordre des descripteurs (.gj -> .nj)."""
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import bml, gsl                         # noqa: E402
    gc, work, res = pathlib.Path(gc), pathlib.Path(work), {}
    for name, source, arch in MODELS:
        gname, dname = tag(name, source)[:2]
        if arch:
            ents = {e.name: e for e in gsl.read((gc / arch).read_bytes())}
            if gname not in ents:
                raise SystemExit(f"{arch} : {gname} absent")
            raw = ents[gname].payload()
        else:
            raw = (gc / gname).read_bytes()
        src, tmp = work / gname, work / ("conv_" + dname)
        src.write_bytes(raw)
        r = subprocess.run([sys.executable, "-I", str(EP2 / "tools" / "convert" / "cli.py"), "conv", str(src), str(tmp),
                            "--log", str(work / (dname + ".log.json"))], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f"tools/convert/cli.py conv : {(r.stdout + r.stderr).strip()[-1500:]}")
        arc = bml.read(tmp.read_bytes(), False)
        light, before, after = _load("enemy167b"), 0, 0  # même allègement des motions que le Mericarol
        for i, e in enumerate(arc.entries):
            if e.name.endswith(".gj"):
                e.name = e.name[:-3] + ".nj"
            elif e.name.endswith(".njm"):
                low, n0, n1 = light.reduce_motion(e.payload(), KEYS)
                arc.entries[i] = light.new_entry(bml, e, low)
                before, after = before + n0, after + n1
        data = bml.write(arc, False)
        back = [e.name for e in bml.read(data, False).entries]
        want = re.findall(r'"(\w+\.njm?)"', (EXT / source).read_text())
        if back != want:
            raise SystemExit(f"{dname} : entrées {back}, attendu {want}")
        out = work / dname.upper()
        out.write_bytes(data)
        say(f"modèle : {gname} ({len(raw)} octets GC) -> /PSO/{out.name} {len(data)} octets, sha1 "
            f"{sha1(data)[:12]}… ; {len(back)} entrées dans l'ordre du descripteur ; "
            f"clés {before} -> {after}")
        res["/PSO/" + out.name] = data
    return res


def bp_rows(bp, idx):
    """Mots des quatre difficultés, pour des indices (stats, attaques, résistances, mouvement)."""
    n = 0x180 // 4
    if len(bp) != 4 * n * sum(BP_SIZES):
        raise SystemExit(f"{BP_FILE} : {len(bp)} octets inattendus")
    rows = []
    for d in range(4):
        words, base = [], 0
        for size, ids in zip(BP_SIZES, idx):
            for i in ids:
                words += struct.unpack_from(f"<{size // 4}I", bp, base + (d * n + i) * size)
            base += 4 * n * size
        rows.append(words)
    return rows


def particle_rows(blob):
    """Entrées GC (gros-boutistes) au format DC : mots retournés, nom et 16 octets de drapeaux tels quels."""
    rows = []
    for k, name in enumerate(PART_NAMES):
        e = blob[(PART_FIRST + k) * PART_SIZE:(PART_FIRST + k + 1) * PART_SIZE]
        if len(e) != PART_SIZE or e[:16].split(b"\0")[0].decode("latin-1") != name:
            raise SystemExit(f"{PARTICLES} : entrée {PART_FIRST + k:#x} inattendue")
        w = list(struct.unpack("<4I", e[:16]) + struct.unpack(">30I", e[16:0x88]) + struct.unpack("<4I", e[0x88:]))
        w[5] = EFFECT_DC.get(w[5], w[5])
        rows.append((name, w))
    return rows


def gc_data_source(bp, blob, say=print):
    """Texte de gc_data184d.cpp (remplace bp_dc.cpp)."""
    ill, lily, parts = bp_rows(bp, BP_ILL), bp_rows(bp, BP_LILY), particle_rows(blob)
    for what, rows in (("Ill Gill", ill), ("Del Lily", lily)):
        for d, w in enumerate(rows):
            st = struct.unpack("<8h", struct.pack("<4I", *w[:4]))
            mv = struct.unpack("<6f6i", struct.pack("<12I", *w[-12:]))
            at = [struct.unpack("<fi", struct.pack("<2I", *w[9 + 12 * i + 2:9 + 12 * i + 4])) for i in range((len(w) - 29) // 12)]
            say(f"combat {what}, {('Normal', 'Hard', 'Very Hard', 'Ultimate')[d]:9} : ATP {st[0]}, PV {st[3]}, EXP {w[7]} ; "
                f"portée et angle {', '.join(f'{r:g} {a:#x}' for r, a in at)} ; mouvement {mv[0]:g} {mv[1]:g} / {mv[6]} {mv[7]}")
    say("particules : " + ", ".join(f"{0x200 + PART_FIRST + i:#x} {n} effet {w[5]:#x}" for i, (n, w) in enumerate(parts)))

    def table(name, pub, rows):
        body = "\n".join("    " + ", ".join(f"0x{x:08X}" for x in w) + "," for w in rows)
        return (f"extern \"C\" const unsigned long {name}[{sum(map(len, rows))}] = {{\n{body}\n}};\n"
                f"extern \"C\" const unsigned long *const {pub} = {name};\n")
    return (f"// Généré par tools/dc/enemy184d.py depuis {BP_FILE} et {PARTICLES} (disque GC) : ne pas versionner.\n"
            "// @flags -O4\n"
            + table("ext184d_gc_ill_bp", "ext184d_ill_bp_table", ill)
            + table("ext184d_gc_lily_bp", "ext184d_lily_bp_table", lily)
            + table("ext184d_gc_particles", "ext184d_particle_table", [w for _n, w in parts]))


def se_ids():
    """Ids GC des sons du lot : Ill Gill, puis Del Lily."""
    return SE_ILL + SE_LILY


def se_bases():
    """SE_BASE de chaque classe, lus dans les sources."""
    return [int(re.search(r"^#define SE_BASE (0x[0-9A-F]+)$", (EXT / s).read_text(), re.M).group(1), 16) for s in SOURCES]


def add_sounds(m, gc, say=print):
    """Sons du lot posés dans la banque 3 de la MLT `m` (mlt.parse), à partir du SE_BASE de l'Ill Gill.

    Les entrées déjà là à ces numéros sont remplacées (muettes dans la MLT de la Tour) ; la banque est bourrée s'il le
    faut. Les échantillons remplacés restent dans la banque : l'intégration les retire."""
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import mlt, musyx, sebank               # noqa: E402
    first, lily = (b & 0xFFFF for b in se_bases())
    if lily != first + len(SE_ILL):
        raise SystemExit("SE_BASE : les sons du Del Lily suivent ceux de l'Ill Gill")
    s = m.bank(SE_BANK).sosb
    n0 = len(s.entries)
    pad = next(e for e in s.entries if e.chunk is not None)
    for _ in range(first - n0):                          # copies d'une entrée, sans échantillon de plus
        e = mlt.Sosp(bytes(pad.raw))
        e.chunk = pad.chunk
        s.entries.append(e)
    gc = pathlib.Path(gc)
    groups = musyx.read_sound_bin((gc / "sound.bin").read_bytes())
    gt = musyx.GameTables((gc / "PsoV3.dol").read_bytes())
    if gt.area_set[SE_AREA] != SE_SET:
        raise SystemExit(f"PsoV3.dol : zone GC {SE_AREA:#x} -> jeu {gt.area_set[SE_AREA]} (attendu {SE_SET})")
    rows = sebank.add_gc_sounds(m, SE_BANK, groups, gt, se_ids(), SE_SET, pitch=SE_PITCH)
    start = int(rows[0]["dc_id"], 16) & 0xFFFF            # posés à la fin de la banque, puis mis à leur numéro
    if [int(r["dc_id"], 16) & 0xFFFF for r in rows] != list(range(start, start + len(rows))):
        raise SystemExit(f"sons : ids {[r['dc_id'] for r in rows]}")
    new = s.entries[start:]
    del s.entries[start:]
    s.entries[first:first + len(new)] = new
    for i, r in enumerate(rows):
        r["dc_id"] = f"{SE_BANK << 16 | first + i:#x}"
    for r in rows:
        say(f"  son GC {r['game_id']:>8} -> MusyX {r['sfx']:4} -> DC {r['dc_id']} ({r['dc_samples']} éch., "
            f"{r['dc_bytes']} octets)")
    for what, part in (("Ill Gill", rows[:len(SE_ILL)]), ("Del Lily", rows[len(SE_ILL):])):
        say(f"  {what} : {len(part)} sons, {sum(r['dc_bytes'] for r in part)} octets de RAM son")
    return rows


def convert(a, say):
    gc, work = pathlib.Path(a.gc_files).resolve(), pathlib.Path(a.out).resolve()
    if work == EP2 or EP2 in work.parents:
        raise SystemExit("--out : hors du dépôt (les sorties contiennent le jeu)")
    work.mkdir(parents=True, exist_ok=True)
    convert_models(gc, work, say)
    (work / "gc_data184d.cpp").write_text(gc_data_source((gc / BP_FILE).read_bytes(), (gc / PARTICLES).read_bytes(), say),
                                          encoding="utf-8")
    sys.path.insert(0, str(EP2 / "tools" / "study"))
    import zone_model                                    # noqa: E402
    for name, source, _arch in MODELS:
        f = tag(name, source)[1].upper()
        h, v = zone_model.loose_mem(str(work), [f])
        say(f"mémoire de {f} (modèle de docs/11) : tas {h} octets, VRAM {v} octets")
    if a.sounds:
        from convert import mlt                          # noqa: E402
        m = mlt.parse(pathlib.Path(a.sounds).read_bytes())
        end = mlt.aica_end(m)
        add_sounds(m, gc, say)
        out = mlt.build(m)
        (work / "SE_184D.MLT").write_bytes(out)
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
        return 0 if selftest_all(work) else 1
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
