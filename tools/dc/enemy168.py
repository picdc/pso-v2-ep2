#!/usr/bin/env python3
"""Phase 168, lot A (docs/dc/280-gal-gryphon.md) : boss GC Gal Gryphon (type 0xC0) sur le DC (ext/enemy168/).

--selftest DIR    gryphon.cpp, gryphon_fx.cpp, bp168.cpp et selftest_gryphon.cpp compilés par mwshc, liés à
                  0x10001000 et lancés sous qemu-sh4, deux fois : avec une fausse table GC, puis sans table
                  (replis DC). Sans disque.
convert           tout ce qui vient du disque GC, écrit dans --out (hors du dépôt) :
                    ZONE168_GRYPHON.BML  modèles et motions : bm_boss5_gryphon.bml, par tools/convert, sans les
                                         deux modèles lo_ (écran partagé, absent du DC)
                    gc_data168.cpp       BattleParamEntry_lab.dat, indices de la ligne @bp168, 4 difficultés ;
                                         particules 0x200..0x225 (particleentrya30.dat) ; scripts du boss (PsoV3.dol)
                    REPORT.txt
--sounds IN.MLT   (avec convert) ajoute aussi les sons de la ligne @se168 à la banque 3 d'une MLT DC : écrit
                  SE_GRYPHON.MLT, pour mesurer et pour écouter. L'intégration appelle add_sounds sur sa MLT.
--first N         (avec --sounds) numéro du premier son dans la banque 3 (0x40 ; EXT168_SE de enemy168.h doit suivre)

Pour l'intégration (zoneNNN.py) : convert_models, gc_data_source, se_ids, add_sounds, selftest.
Les sorties contiennent le jeu : elles restent hors du dépôt.

Usage :
  python3 -I tools/dc/enemy168.py --selftest DIR
  python3 -I tools/dc/enemy168.py convert --gc-files disc/extract/files --out DIR [--sounds SE.MLT [--first 0x40]]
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
EXT = EP2 / "ext" / "enemy168"
SOURCES = ["gryphon.cpp", "gryphon_fx.cpp", "bp168.cpp", "arena168.cpp"]   # puis l'essai
TEST = "selftest_gryphon.cpp"
VARIANTS = {"gc": "", "dc": "#define SELFTEST_DC 1\n", "real": "#define SELFTEST_REAL 1\n"}

DOL = "PsoV3.dol"
BP_FILE = "BattleParamEntry_lab.dat"
BP_SIZES = (0x24, 0x30, 0x20, 0x30)               # stats, attaque, résistances, mouvement (0x60 entrées x 4)
BP_WORDS = 9 + 5 * 12 + 8 + 3 * 12
PARTICLES, PART_SIZE, PART_N = "particleentrya30.dat", 0x98, 38     # genres GC 0x200..0x225
# effet GC absent des 55 effets du DC (8C47F8A4) -> effet DC voisin
EFFECT_DC = {0xBFDF7: 0xB71ED}
SCRIPTS_AT, SCRIPTS_N, SCRIPT_SIZE = 0x804ED110, 29, 0x48           # table de pointeurs des scripts
PHASE_LAST = 0x22
SE_SET, SE_BANK, SE_FIRST, SE_PITCH = 13, 3, 0x40, 0x7000   # jeu GC de la zone 0x1E ; ids DC 0x30040.. ; 11 025 Hz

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


def tag(name, source="gryphon.cpp", src=EXT):
    """Mots de la ligne « // @name ... » d'une source du lot."""
    m = re.search(r"^//\s*@" + name + r"\s+(.+)$", (src / source).read_text(), re.M)
    if not m:
        raise SystemExit(f"ext/enemy168/{source} : ligne @{name} absente")
    return m.group(1).split()


def se_ids():
    """Ids GC des sons du lot, dans l'ordre des ids DC 0x30040.."""
    return [int(x, 0) for x in tag("se168")]


# ---------------------------------------------------------------------------------------------
# Essai sous qemu-sh4
# ---------------------------------------------------------------------------------------------

def selftest_one(work, variant="gc", src=EXT, data=None):
    """([(cas, réussi)], bouchons, cas attendus), ou un texte d'erreur ; None sans qemu-sh4.
    `data` : gc_data168.cpp, pour la variante « real » (combat simulé avec les vrais scripts)."""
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
    for i, name in enumerate([*SOURCES, *([data] if data else []), TEST]):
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
    """{chemin DC: octets} : BML converti sans les modèles lo_, entrées dans l'ordre du descripteur (.gj -> .nj)."""
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import bml                              # noqa: E402
    gc, work = pathlib.Path(gc), pathlib.Path(work)
    gname, dname, iname = tag("bml168")[:3]
    src, tmp = gc / gname, work / ("conv_" + dname)
    r = subprocess.run([sys.executable, "-I", str(EP2 / "tools" / "convert" / "cli.py"), "conv", str(src), str(tmp),
                        "--log", str(work / (dname + ".log.json"))], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"tools/convert/cli.py conv : {(r.stdout + r.stderr).strip()[-1500:]}")
    arc = bml.read(tmp.read_bytes(), False)
    arc.entries = [e for e in arc.entries if not e.name.startswith("lo_")]
    for e in arc.entries:
        if e.name.endswith(".gj"):
            e.name = e.name[:-3] + ".nj"
    # une entrée trop grande pour le tampon du jeu a son propre fichier (INTRO_BUFFER, gryphon.cpp)
    big = [e for e in arc.entries if e.dsize > TEX_BUFFER]
    src_cpp = (EXT / "gryphon.cpp").read_text()
    want = re.findall(r'"([\w]+\.njm?)"', src_cpp)
    limit = int(re.search(r"#define INTRO_BUFFER (0x\w+)", src_cpp)[1], 16)
    names = [e.name for e in arc.entries if e not in big] + [e.name for e in big]
    if names != want or len(big) != 1 or big[0].dsize > limit or any(e.tex_dsize > TEX_BUFFER for e in arc.entries):
        raise SystemExit(f"{dname} : entrées {names} (grandes : {[(e.name, e.dsize) for e in big]}), attendu {want}")
    arc.entries, files = [e for e in arc.entries if e not in big], {}
    say(f"modèle : {gname} ({src.stat().st_size} octets GC)")
    for name, ents in ((dname, arc.entries), (iname, big)):
        arc.entries = ents
        data = bml.write(arc, False)
        back = [(e.name, e.payload()) for e in bml.read(data, False).entries]
        if back != [(e.name, e.payload()) for e in ents]:
            raise SystemExit(f"{name} : relecture différente")
        out = work / name.upper()
        out.write_bytes(data)
        files["/PSO/" + out.name] = data
        say(f"  -> /PSO/{out.name} {len(data)} octets, sha1 {sha1(data)[:12]}… ; {len(ents)} entrées")
    return files


def bp_rows(bp):
    """[(113 mots)] des quatre difficultés, indices de la ligne @bp168 (stats, 5 attaques, résistances, 3 mouvements)."""
    n = 0x180 // 4
    if len(bp) != 4 * n * sum(BP_SIZES):
        raise SystemExit(f"{BP_FILE} : {len(bp)} octets inattendus")
    idx = [[int(x, 16) for x in t.split(",")] for t in tag("bp168", "bp168.cpp")]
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
    """38 entrées GC (gros-boutistes) au format DC : mots retournés, nom et 16 octets de drapeaux tels quels."""
    if len(blob) < PART_N * PART_SIZE:
        raise SystemExit(f"{PARTICLES} : {len(blob)} octets, trop court")
    rows = []
    for i in range(PART_N):
        e = blob[i * PART_SIZE:(i + 1) * PART_SIZE]
        w = list(struct.unpack("<4I", e[:16]) + struct.unpack(">30I", e[16:0x88]) + struct.unpack("<4I", e[0x88:]))
        w[5] = EFFECT_DC.get(w[5], w[5])
        rows.append((e[:16].split(b"\0")[0].decode("ascii", "replace"), w))
    return rows


def script_rows(dol_raw):
    """(première entrée de chaque script, [18 mots] de chaque entrée) : scripts contigus de PsoV3.dol."""
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import musyx                            # noqa: E402
    dol = musyx.Dol(dol_raw)
    at = [dol.u32(SCRIPTS_AT + 4 * i) for i in range(SCRIPTS_N)]
    if None in at or at != sorted(at) or any((a - at[0]) % SCRIPT_SIZE for a in at):
        raise SystemExit(f"{DOL} : table de scripts inattendue en {SCRIPTS_AT:#x}")
    rows, a = [], at[0]
    while a < SCRIPTS_AT and len(rows) < 1000:           # jusqu'à la fin du dernier script (entrée 0x21 ou 0x22)
        raw = dol.read(a, SCRIPT_SIZE)
        w = list(struct.unpack(">18I", raw))
        if not 0 <= w[0] <= PHASE_LAST:
            raise SystemExit(f"{DOL} : entrée de script {a:#x} inattendue (phase {w[0]:#x})")
        w[1] = (w[1] & 0xFFFF) << 16 | w[1] >> 16        # deux shorts : durée, hasard
        rows.append(w)
        a += SCRIPT_SIZE
        if a > at[-1] and w[0] >= 0x21:
            break
    first = [(x - at[0]) // SCRIPT_SIZE for x in at]
    for f, g in zip(first, [*first[1:], len(rows)]):
        if rows[g - 1][0] not in (0x21, 0x22):
            raise SystemExit(f"{DOL} : script {f} sans fin")
    return first, rows


def gc_data_source(bp, blob, dol_raw, say=print):
    """Texte de gc_data168.cpp (remplace bp_dc.cpp)."""
    rows, parts = bp_rows(bp), particle_rows(blob)
    first, scripts = script_rows(dol_raw)
    for d, w in enumerate(rows):
        st = struct.unpack("<18H", struct.pack("<9I", *w[:9]))
        mv = struct.unpack("<6f6i", struct.pack("<12I", *w[-12:]))
        say(f"combat {('Normal', 'Hard', 'Very Hard', 'Ultimate')[d]:9} : ATP {st[0]}, PV {st[3]}, EXP {w[7]} ; puissances "
            f"onde {mv[0]:g}, boule {mv[1]:g}, tornade {mv[2]:g}, éclairs {mv[3]:g} ; rayon de pose {mv[4]:g} ; sphères "
            f"{mv[6:10]} ; niveau des scripts {mv[10]}")
    say(f"particules : {len(parts)} entrées, 0x200 à {0x200 + len(parts) - 1:#x}")
    say(f"scripts : {len(first)} scripts, {len(scripts)} entrées")

    def body(ws):
        return "\n".join("    " + ", ".join(f"0x{x:08X}" for x in w) + "," for w in ws)
    return (f"// Généré par tools/dc/enemy168.py depuis {BP_FILE}, {PARTICLES} et {DOL} (disque GC) : ne pas versionner.\n"
            "// @flags -O4\n"
            "struct ScriptEntry;\n"
            "// [difficulté 0..3][stats 9, attaques 5 x 12, résistances 8, mouvements 3 x 12 mots]\n"
            f"extern \"C\" const unsigned long ext168_gc_bp[4 * {BP_WORDS}] = {{\n" + body(rows) + "\n};\n"
            "extern \"C\" const unsigned long *const ext168_bp_table = ext168_gc_bp;\n"
            "// genres GC 0x200..0x225, 38 mots (0x98 octets) chacun\n"
            f"extern \"C\" const unsigned long ext168_gc_particles[{PART_N} * 38] = {{\n" + body(w for _n, w in parts) + "\n};\n"
            "extern \"C\" const unsigned long *const ext168_ptcl_table = ext168_gc_particles;\n"
            "// scripts : 18 mots par entrée (ScriptEntry)\n"
            f"extern \"C\" const unsigned long ext168_gc_scripts[{len(scripts)} * 18] = {{\n" + body(scripts) + "\n};\n"
            "extern \"C\" const ScriptEntry *const ext168_scripts = (const ScriptEntry *)ext168_gc_scripts;\n"
            f"extern \"C\" const unsigned short ext168_script_first[{SCRIPTS_N}] = {{\n    "
            + ", ".join(map(str, first)) + " };\n")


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
    (work / "gc_data168.cpp").write_text(gc_data_source((gc / BP_FILE).read_bytes(), (gc / PARTICLES).read_bytes(),
                                                        (gc / DOL).read_bytes(), say), encoding="utf-8")
    st = selftest_one(work, "real", data=work / "gc_data168.cpp")
    if st is None:
        say("combat simulé avec les vrais scripts : non fait (qemu-sh4 absent)")
    else:
        bad = [c for c, ok in st[0] if not ok] if isinstance(st, tuple) else st
        if bad:
            raise SystemExit(f"essai avec les données du disque : {bad}")
        say(f"essai avec les données du disque, quatre combats simulés : {len(st[0])} cas OK")
    sys.path.insert(0, str(EP2 / "tools" / "study"))
    import zone_model                                    # noqa: E402
    h, v = zone_model.loose_mem(str(work), [x.upper() for x in tag("bml168")[1:3]])
    say(f"mémoire du BML (modèle de docs/11) : tas {h} octets, VRAM {v} octets")
    if a.sounds:
        from convert import mlt                          # noqa: E402
        m = mlt.parse(pathlib.Path(a.sounds).read_bytes())
        end = mlt.aica_end(m)
        add_sounds(m, gc, say, a.first)
        out = mlt.build(m)
        (work / "SE_GRYPHON.MLT").write_bytes(out)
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
