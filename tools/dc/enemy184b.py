#!/usr/bin/env python3
"""Phase 184, lot B (scratch/p184/b/doc.md): real Recobox, its Recons and their bombs (GC type 0xDF) on the DC
(ext/enemy184b/).

Selftest (no disc data): ext/enemy184b/recobox.cpp is compiled by mwshc with bp184b.cpp and selftest_recobox.cpp
(stubs of the game functions), linked and run under qemu-sh4 (user mode).

Data (GC disc, extracted): what the integration needs, written to DIR (contains the game: keep it outside the repo)
  ZONE184B_RECO.BML  DC BML of the family (tools/convert: NJ, GJ, NJM, GVM -> PVM); --keys ANGLE,POS drops the motion
                     keys that a linear interpolation gives back (see enemy184b.py); --keys 0,0 keeps them (default:
                     the whole file takes less than 33 KB of heap);
  gc_data184b.cpp    combat entries of BattleParamEntry_lab.dat ("@bp184b" line of bp184b.cpp, 4 difficulties) and
                     particle entries 0x217, 0x218 of particleentrya35.dat (ext184b_bp_table, ext184b_ptcl_table).
                     Put it in the manifest in place of gc_none.cpp, with ext/enemy184b/core.json.
Sounds: se_ids() gives the GC ids to add, in order, from the DC id SE_BASE of recobox.cpp on. In the Tower (GC area
0x23, sound set 20) the GC adds 0x28 to the low byte of each id: se_ids() returns the result.

Link: --link DIR links ext/enemy184b/ext.json (or core.json + gc_data184b.cpp with --data) and prints the sizes.

Usage:
  python3 -I tools/dc/enemy184b.py --selftest WORK_DIR
  python3 -I tools/dc/enemy184b.py --data DIR --gc-files GC_FILES_DIR
  python3 -I tools/dc/enemy184b.py --link DIR [--data DIR --gc-files GC_FILES_DIR]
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
EXT = EP2 / "ext" / "enemy184b"
CLASSES = ["recobox"]
DC_BML = "ZONE184B_RECO.BML"
SRC = "recobox.cpp"
BP_FILE = "BattleParamEntry_lab.dat"
BP_SIZES = (0x24, 0x30, 0x20, 0x30)               # stats, attack, resist, movement (0x60 entries x 4 difficulties)
PTCL_FILE = "particleentrya35.dat"                # area 0x23 (Tower); ids 0x200..0x23F, 0x98 bytes each
PTCL_FIRST, PTCL_N, PTCL_SIZE = 0x217, 2, 0x98
PTCL_NAMES = (b"recon_move", b"recon_hibana")
SE_SET, SE_TOWER, SE_COUNT, SE_PITCH = 20, 0x28, 10, 0x7000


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

def selftest_one(work, cls="recobox", ext=None):
    """[(case, ok)], number of stubs, expected count; None without qemu-sh4; or an error text."""
    e = _load("enemy154b")
    src = pathlib.Path(ext or EXT)
    view = pathlib.Path(work) / "src"                     # enemy154b links <class>.cpp, bp154b.cpp, selftest
    view.mkdir(parents=True, exist_ok=True)
    for name, target in ((f"{cls}.cpp", f"{cls}.cpp"), ("bp154b.cpp", "bp184b.cpp"),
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
        say("essai sous qemu-sh4 (recobox) : non fait (qemu-sh4 absent)")
        return True
    if not isinstance(st, tuple):
        say(f"essai sous qemu-sh4 (recobox) : ÉCHEC ({st})")
        return False
    cases, nstubs, want = st
    bad = [c for c, ok in cases if not ok]
    say(f"essai sous qemu-sh4 (recobox.cpp + bp184b.cpp + selftest_recobox.cpp, {nstubs} fonctions du jeu sans "
        f"effet) : {len(cases) - len(bad)}/{len(cases)} cas OK (attendu {want})" + (f", en échec : {bad}" if bad else ""))
    return not bad and len(cases) == want


# ---------------------------------------------------------------------------------------------
# Model and motions
# ---------------------------------------------------------------------------------------------

def tag(name, src=SRC):
    """Words of the "// @name ..." line of a source."""
    return re.search(rf"//\s*@{name}\s+(.+)", (EXT / src).read_text()).group(1).split()


def build_model(gc, say):
    """DC BML of the family: (bytes, heap, VRAM); entries in the order read by recobox.cpp."""
    convert_path()
    from convert import bml, gsl, maps                    # noqa: E402
    arc_name, name, dc = tag("bml184b")
    if dc.upper() != DC_BML:
        raise SystemExit(f"{dc} : {DC_BML} attendu")
    src = next(e.payload() for e in gsl.read((gc / arc_name).read_bytes()) if e.name == name)
    with tempfile.TemporaryDirectory() as d:
        a, b = pathlib.Path(d) / name, pathlib.Path(d) / "out.bml"
        a.write_bytes(src)
        subprocess.run([sys.executable, "-I", str(EP2 / "tools" / "convert" / "cli.py"), "conv", str(a), str(b)],
                       check=True, capture_output=True)
        arc = bml.read(b.read_bytes(), False)
    for e in arc.entries:
        if e.name.endswith(".gj"):
            e.name = e.name[:-3] + ".nj"
    out = bml.write(arc, False)
    back = bml.read(out, False)
    if [x.payload() for x in back.entries] != [x.payload() for x in arc.entries]:
        raise SystemExit("BML relu différent")
    want = re.findall(r'"(\w+\.njm?)"', (EXT / SRC).read_text())
    if [e.name for e in back.entries] != want:
        raise SystemExit(f"{DC_BML} : entrées {[e.name for e in back.entries]}, attendu {want}")
    size = [len(e.payload()) for e in back.entries]
    vram = [maps.pvm_texture_bytes(e.texture()) if e.tex else 0 for e in back.entries]
    n = sum(e.name.endswith(".nj") for e in back.entries)
    say(f"modèle : {name} ({len(src)} octets GC) -> {DC_BML} {len(out)} octets, sha1 {hashlib.sha1(out).hexdigest()[:12]}… ; "
        f"tas {sum(size)} (modèles {size[:n]}, motions {sum(size[n:])}), VRAM {sum(vram)} {vram[:n]}")
    return out, sum(size), sum(vram)


# ---------------------------------------------------------------------------------------------
# Combat and particle entries
# ---------------------------------------------------------------------------------------------

def bp_rows(bp):
    """41 words per (difficulty, variant), and (difficulty, variant, stats, exp) to show."""
    n = 0x60
    if len(bp) != 4 * n * sum(BP_SIZES):
        raise SystemExit(f"{BP_FILE} : {len(bp)} octets inattendus")
    idx = [int(x, 16) for x in re.search(r"@bp184b\s+(.+)", (EXT / "bp184b.cpp").read_text()).group(1).split()]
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
    """GC particle entries -> DC words: name and flag bytes kept, 32-bit fields swapped."""
    rows = []
    for k in range(PTCL_FIRST - 0x200, PTCL_FIRST - 0x200 + PTCL_N):
        raw = data[k * PTCL_SIZE:(k + 1) * PTCL_SIZE]
        rows.append(list(struct.unpack("<4I", raw[:0x10])) + list(struct.unpack(">30I", raw[0x10:0x88]))
                    + list(struct.unpack("<4I", raw[0x88:])))
    return rows


def data_source(gc):
    def table(name, rows):
        return (f"extern \"C\" const unsigned long {name}_gc[{sum(map(len, rows))}] = {{\n"
                + "\n".join("    " + ", ".join(f"0x{w:08X}" for w in r) + "," for r in rows) + "\n};\n"
                f"extern \"C\" const unsigned long *const {name} = {name}_gc;\n")
    bp, shown = bp_rows((gc / BP_FILE).read_bytes())
    pt = ptcl_rows((gc / PTCL_FILE).read_bytes())
    return ("// Généré par tools/dc/enemy184b.py depuis le disque GC : ne pas versionner.\n// @flags -O4\n"
            + table("ext184b_bp_table", bp) + table("ext184b_ptcl_table", pt)), shown, pt


def se_base():
    return int(re.search(r"#define SE_BASE (0x[0-9A-Fa-f]+)", (EXT / SRC).read_text()).group(1), 16)


def se_ids():
    """GC ids as the Tower plays them (8031F498): 0x28 added to the low byte of the ids of the source."""
    ids = [(i & ~0xFF) | ((i & 0xFF) + SE_TOWER) for i in (int(x, 0) for x in tag("se184b"))]
    if len(ids) != SE_COUNT:
        raise SystemExit(f"sons : {len(ids)} ids @se184b, attendu {SE_COUNT}")
    return ids


def build_data(out, gc, say):
    out.mkdir(parents=True, exist_ok=True)
    bmlb, heap, vram = build_model(gc, say)
    (out / DC_BML).write_bytes(bmlb)
    src, shown, pt = data_source(gc)
    (out / "gc_data184b.cpp").write_text(src)
    for d, k, st, exp in shown:
        say(f"combat : difficulté {d} {('Recobox', 'Recon')[k]:7} ATP {st[0]} MST {st[1]} EVP {st[2]} "
            f"PV {st[3]} DFP {st[4]} ATA {st[5]} LCK {st[6]} EXP {exp}")
    for k, r in enumerate(pt):
        say(f"particule GC {PTCL_FIRST + k:#x} {struct.pack('<4I', *r[:4]).split(bytes(1))[0].decode()} : "
            f"forme {r[4]}, texture {r[5]}")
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
        j["sources"], j["include"] = [str(data / "gc_data184b.cpp")], [str(EXT / "core.json")]
        man = work / "ext184b.json"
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
    if a.data:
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
