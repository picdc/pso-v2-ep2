#!/usr/bin/env python3
"""Phase 184, lot C: real Epsilon and its four guards (GC type 0xE0 of area 35, the Tower) on the DC (ext/enemy184c/).

Selftest (no disc data): ext/enemy184c/epsilon.cpp is compiled by mwshc with bp184c.cpp and selftest_epsilon.cpp
(stubs of the game functions), linked and run under qemu-sh4 (user mode).

Data (GC disc, extracted): what the integration needs, written to DIR (contains the game: keep it outside the repo)
  ZONE184C_EPSILON.BML  DC BML (tools/convert: NJ, NJM, GVM -> PVM) of bm_ene_epsilon.bml of gsl_jungle07.gsl;
  gc_data184c.cpp       combat entries of BattleParamEntry_lab.dat ("@bp184c" line of bp184c.cpp, 4 difficulties) and
                        particle entries 0x220, 0x221, 0x225 of particleentrya35.dat (ext184c_bp_table,
                        ext184c_ptcl_table). Put it in the manifest in place of gc_none.cpp, with
                        ext/enemy184c/core.json.
Sounds: se_ids() gives the GC ids (set 20, area 35) to add to the area bank, in order, from DC id SE_BASE
(include/enemy184c.h) on; sdShotPlay refuses a number above 0x7F in a bank.

Link: --link DIR links ext/enemy184c/ext.json (or core.json + gc_data184c.cpp with --data) and prints the sizes.

Usage:
  python3 -I tools/dc/enemy184c.py --selftest WORK_DIR
  python3 -I tools/dc/enemy184c.py --data DIR --gc-files GC_FILES_DIR
  python3 -I tools/dc/enemy184c.py --link DIR [--data DIR]
"""
import argparse
import hashlib
import importlib.util
import json
import os
import pathlib
import re
import struct
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
ROOT = (EP2 / "decomp").resolve()
EXT = EP2 / "ext" / "enemy184c"
CLASSES = ["epsilon"]
DC_BML = "ZONE184C_EPSILON.BML"
GC_GSL, GC_BML = "gsl_jungle07.gsl", "bm_ene_epsilon.bml"
BP_FILE = "BattleParamEntry_lab.dat"
BP_SIZES = (0x24, 0x30, 0x20, 0x30)               # stats, attack, resist, movement (0x60 entries x 4 difficulties)
PTCL_FILE = "particleentrya35.dat"                # area 35; ids 0x200..0x23F, 0x98 bytes each
PTCL_IDS, PTCL_SIZE = (0x220, 0x221, 0x225), 0x98
PTCL_TEX = {785981: 700151}                       # grey smoke missing from the DC EFFECT_NT.PVM -> its 4 x 4 smoke sheet
SE_SET, SE_COUNT = 20, 10


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def convert_path():
    if str(EP2 / "tools") not in sys.path:
        sys.path.insert(0, str(EP2 / "tools"))


# ---------------------------------------------------------------------------------------------
# Selftest under qemu-sh4 (machinery of tools/dc/enemy154b.py, sources of this lot)
# ---------------------------------------------------------------------------------------------

def selftest_one(work, cls="epsilon", ext=None):
    """[(case, ok)], number of stubs, expected count; None without qemu-sh4; or an error text."""
    e = _load("enemy154b")
    src = pathlib.Path(ext or EXT)
    view = pathlib.Path(work) / "src"                     # enemy154b links <class>.cpp, bp154b.cpp, selftest
    view.mkdir(parents=True, exist_ok=True)
    for name, target in ((f"{cls}.cpp", f"{cls}.cpp"), ("bp154b.cpp", "bp184c.cpp"),
                         (f"selftest_{cls}.cpp", f"selftest_{cls}.cpp"), ("include", "include")):
        p = view / name
        if p.is_symlink() or p.exists():
            p.unlink()
        p.symlink_to(src / target)
    e.EXT = view
    return e.selftest_one(work, cls)


def selftest_all(work, say=print):
    st = selftest_one(work)
    if st is None:
        say("essai sous qemu-sh4 (epsilon) : non fait (qemu-sh4 absent)")
        return True
    if not isinstance(st, tuple):
        say(f"essai sous qemu-sh4 (epsilon) : ÉCHEC ({st})")
        return False
    cases, nstubs, want = st
    bad = [c for c, ok in cases if not ok]
    say(f"essai sous qemu-sh4 (epsilon.cpp + bp184c.cpp + selftest_epsilon.cpp, {nstubs} fonctions du jeu sans "
        f"effet) : {len(cases) - len(bad)}/{len(cases)} cas OK (attendu {want})" + (f", en échec : {bad}" if bad else ""))
    return not bad and len(cases) == want


# ---------------------------------------------------------------------------------------------
# Model, combat and particle entries
# ---------------------------------------------------------------------------------------------

def build_model(gc, say):
    """DC BML: (bytes, heap, VRAM)."""
    convert_path()
    from convert import bml, gsl, maps                    # noqa: E402
    src = next(e.payload() for e in gsl.read((gc / GC_GSL).read_bytes()) if e.name == GC_BML)
    with tempfile.TemporaryDirectory() as d:
        a, b = pathlib.Path(d) / GC_BML, pathlib.Path(d) / "out.bml"
        a.write_bytes(src)
        subprocess.run([sys.executable, "-I", str(EP2 / "tools" / "convert" / "cli.py"), "conv", str(a), str(b)],
                       check=True, capture_output=True)
        out = b.read_bytes()
    arc = bml.read(out, False)
    heap = sum(len(e.payload()) for e in arc.entries)
    vram = sum(maps.pvm_texture_bytes(e.texture()) for e in arc.entries if e.tex)
    say(f"modèle : {GC_BML} ({len(src)} octets GC) -> {DC_BML} {len(out)} octets, sha1 "
        f"{hashlib.sha1(out).hexdigest()[:12]}… ; tas {heap}, VRAM {vram}")
    return out, heap, vram


def bp_rows(bp):
    """41 words per (difficulty, body or guard), and (difficulty, class, stats, exp) to show."""
    n = 0x60
    if len(bp) != 4 * n * sum(BP_SIZES):
        raise SystemExit(f"{BP_FILE} : {len(bp)} octets inattendus")
    idx = [int(x, 16) for x in re.search(r"@bp184c\s+(.+)", (EXT / "bp184c.cpp").read_text()).group(1).split()]
    rows, shown = [], []
    for d in range(4):
        for k, i in enumerate(idx):
            words, base = [], 0
            for size in BP_SIZES:
                words += struct.unpack_from(f"<{size // 4}I", bp, base + (d * n + i) * size)
                base += 4 * n * size
            rows.append(words)
            shown.append((d, k, struct.unpack_from("<7H", struct.pack("<9I", *words[:9])), words[7]))
    return rows, shown


def ptcl_rows(data):
    """GC particle entries -> DC words: name and flag bytes kept, 32-bit fields swapped, missing textures replaced."""
    rows = []
    for k in PTCL_IDS:
        raw = data[(k - 0x200) * PTCL_SIZE:(k - 0x200 + 1) * PTCL_SIZE]
        r = (list(struct.unpack("<4I", raw[:0x10])) + list(struct.unpack(">30I", raw[0x10:0x88]))
             + list(struct.unpack("<4I", raw[0x88:])))
        if r[5] in PTCL_TEX:
            r[5] = PTCL_TEX[r[5]]
            r[34] &= ~0x0C                                # single-image bits: the DC sheet is animated
        rows.append(r)
    return rows


def data_source(gc):
    def table(name, rows):
        return (f"extern \"C\" const unsigned long {name}_gc[{sum(map(len, rows))}] = {{\n"
                + "\n".join("    " + ", ".join(f"0x{w:08X}" for w in r) + "," for r in rows) + "\n};\n"
                f"extern \"C\" const unsigned long *const {name} = {name}_gc;\n")
    bp, shown = bp_rows((gc / BP_FILE).read_bytes())
    pt = ptcl_rows((gc / PTCL_FILE).read_bytes())
    return ("// Généré par tools/dc/enemy184c.py depuis le disque GC : ne pas versionner.\n// @flags -O4\n"
            + table("ext184c_bp_table", bp) + table("ext184c_ptcl_table", pt)), shown, pt


def se_ids():
    """GC sound ids of the "@se184c" line of epsilon.cpp, in the order of the DC ids."""
    ids = [int(x, 0) for x in re.search(r"//\s*@se184c\s+(.+)", (EXT / "epsilon.cpp").read_text()).group(1).split()]
    if len(ids) != SE_COUNT:
        raise SystemExit(f"sons : {len(ids)} ids @se184c, attendu {SE_COUNT}")
    return ids


def se_base():
    return int(re.search(r"#define SE_BASE (0x[0-9A-Fa-f]+)", (EXT / "include" / "enemy184c.h").read_text()).group(1), 16)


def build_data(out, gc, say):
    out.mkdir(parents=True, exist_ok=True)
    bmlb, heap, vram = build_model(gc, say)
    (out / DC_BML).write_bytes(bmlb)
    src, shown, pt = data_source(gc)
    (out / "gc_data184c.cpp").write_text(src)
    for d, k, st, exp in shown:
        say(f"combat : difficulté {d} {('Epsilon', 'garde')[k]:7} ATP {st[0]} MST {st[1]} EVP {st[2]} "
            f"PV {st[3]} DFP {st[4]} ATA {st[5]} LCK {st[6]} EXP {exp}")
    for k, r in zip(PTCL_IDS, pt):
        say(f"particule GC {k:#x} {struct.pack('<4I', *r[:4]).split(bytes(1))[0].decode()} : forme {r[4]}, texture {r[5]}")
    say("sons : " + ", ".join(f"GC {g:#x} -> DC {se_base() + i:#x}" for i, g in enumerate(se_ids())))
    return heap, vram


# ---------------------------------------------------------------------------------------------
# Link and size
# ---------------------------------------------------------------------------------------------

def link(work, data, say):
    """Links the class alone with tools/dc/extension.py and says its size; False if the link or a check fails."""
    work.mkdir(parents=True, exist_ok=True)
    man = EXT / "ext.json"
    if data:
        j = json.loads(man.read_text())
        j["sources"], j["include"] = [str(data / "gc_data184c.cpp")], [str(EXT / "core.json")]
        man = work / "ext184c.json"
        man.write_text(json.dumps(j, indent=1, ensure_ascii=False) + "\n")
    r = subprocess.run([sys.executable, "-I", str(HERE / "extension.py"), str(man), "--out", str(work)],
                       capture_output=True, text=True)
    if r.returncode:
        say("lien : ÉCHEC\n" + (r.stdout + r.stderr)[-2000:])
        return False
    m = re.search(r"extension (\w+)\.\.\w+ \(chargée, (\d+) octets\) \+ bss \.\.(\w+)", r.stdout)
    base, size, end = int(m.group(1), 16), int(m.group(2)), int(m.group(3), 16)
    say(f"lien : code et données {size} octets, bss {end - base - size}"
        + (" (avec les tables GC)" if data else " (sans les tables GC)"))
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", metavar="WORK_DIR")
    ap.add_argument("--data", metavar="DIR")
    ap.add_argument("--link", metavar="DIR")
    ap.add_argument("--gc-files")
    a = ap.parse_args()
    if not (a.selftest or a.data or a.link):
        ap.error("--selftest, --data ou --link")
    path = lambda s: pathlib.Path(os.path.expanduser(s)).resolve()      # noqa: E731
    ok = True
    if a.selftest:
        w = path(a.selftest)
        w.mkdir(parents=True, exist_ok=True)
        ok &= selftest_all(w)
    if a.data and (a.gc_files or not a.link):
        if not a.gc_files:
            ap.error("--data : --gc-files est nécessaire")
        d = path(a.data)
        if d == EP2 or EP2 in d.parents or d == ROOT or ROOT in d.parents:
            raise SystemExit(f"{d} : les sorties contiennent le jeu, les garder hors du dépôt")
        build_data(d, path(a.gc_files), print)
    if a.link:
        ok &= link(path(a.link), path(a.data) if a.data else None, print)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
