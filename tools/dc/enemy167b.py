#!/usr/bin/env python3
"""Phase 167, lot B (docs/dc/278-mericarol.md): real Mericarol / Merikle / Mericus (GC type 0xD6) on the DC
(ext/enemy167b/).

Selftest (no disc data): ext/enemy167b/mericarol.cpp is compiled by mwshc with bp167b.cpp and
selftest_mericarol.cpp (stubs of the game functions), linked and run under qemu-sh4 (user mode).

Data (GC disc, extracted): what the integration needs, written to DIR (contains the game: keep it outside the repo)
  ZONE167B_MERI.BML  DC BML of the family (tools/convert: NJ, NJM, GVM -> PVM), reduced for the heap:
                     --model low (default, online model of the GC: same skeleton, same motions, same textures) or
                     full; --keys ANGLE,POS drops the motion keys that a linear interpolation gives back within
                     ANGLE (BAMS, 0x10000 = 360 degrees) and POS (units) on each track; --keys 0,0 keeps them;
  gc_data167b.cpp    combat entries of BattleParamEntry_lab.dat ("@bp167b" line of bp167b.cpp, 4 difficulties) and
                     particle entries 0x207..0x20D of particleentryaNN.dat (ext167b_bp_table, ext167b_ptcl_table).
                     Put it in the manifest in place of gc_none.cpp, with ext/enemy167b/core.json.
Sounds: se_ids() gives the GC ids (set 12) to add to bank 4, in order, from DC id 0x40017 on (sdShotPlay refuses any number above 0x7F).

Link: --link DIR links ext/enemy167b/ext.json (or core.json + gc_data167b.cpp with --data) and prints the sizes.

Usage:
  python3 -I tools/dc/enemy167b.py --selftest WORK_DIR
  python3 -I tools/dc/enemy167b.py --data DIR --gc-files GC_FILES_DIR [--model low|full] [--keys 0x40,0.02]
  python3 -I tools/dc/enemy167b.py --link DIR [--data DIR --gc-files GC_FILES_DIR]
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
EXT = EP2 / "ext" / "enemy167b"
CLASSES = ["mericarol"]
DC_BML = "ZONE167B_MERI.BML"
BODY = "bm9_s_meri_body.nj"
MODELS = {"full": ("gsl_jungle03.gsl", "bm_ene_bm9_s_mericarol.bml"),
          "low": ("gsl_jungle03_multi.gsl", "bm_ene_bm9_s_mericarol_low.bml")}
KEYS = (0x40, 0.02)
BP_FILE = "BattleParamEntry_lab.dat"
BP_SIZES = (0x24, 0x30, 0x20, 0x30)               # stats, attack, resist, movement (0x60 entries x 4 difficulties)
PTCL_FILE = "particleentrya25.dat"                # area 0x19 (jungle03); ids 0x200..0x23F, 0x98 bytes each
PTCL_FIRST, PTCL_N, PTCL_SIZE = 0x207, 7, 0x98
SE_SET, SE_FIRST, SE_COUNT, SE_PITCH = 12, 0x40017, 11, 0x7000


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

def selftest_one(work, cls="mericarol", ext=None):
    """[(case, ok)], number of stubs, expected count; None without qemu-sh4; or an error text."""
    e = _load("enemy154b")
    src = pathlib.Path(ext or EXT)
    view = pathlib.Path(work) / "src"                     # enemy154b links <class>.cpp, bp154b.cpp, selftest
    view.mkdir(parents=True, exist_ok=True)
    for name, target in ((f"{cls}.cpp", f"{cls}.cpp"), ("bp154b.cpp", "bp167b.cpp"),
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
        say("essai sous qemu-sh4 (mericarol) : non fait (qemu-sh4 absent)")
        return True
    if not isinstance(st, tuple):
        say(f"essai sous qemu-sh4 (mericarol) : ÉCHEC ({st})")
        return False
    cases, nstubs, want = st
    bad = [c for c, ok in cases if not ok]
    say(f"essai sous qemu-sh4 (mericarol.cpp + bp167b.cpp + selftest_mericarol.cpp, {nstubs} fonctions du jeu sans "
        f"effet) : {len(cases) - len(bad)}/{len(cases)} cas OK (attendu {want})" + (f", en échec : {bad}" if bad else ""))
    return not bad and len(cases) == want


# ---------------------------------------------------------------------------------------------
# Model and motions
# ---------------------------------------------------------------------------------------------

def reduce_track(keys, tol, angle):
    """Fewer keys (frame, v...): each dropped one is within tol of the line between its kept neighbours.

    angle: the DC interpolates angles by the shortest way (16 bits): kept neighbours stay less than 90 degrees apart."""
    if tol <= 0 or len(keys) < 2:
        return keys
    out, i, n = [keys[0]], 0, len(keys)
    while i < n - 1:
        j = i + 1
        while j + 1 < n:
            a, c = keys[i], keys[j + 1]
            if angle and any(abs(x - y) >= 0x4000 for x, y in zip(a[1:], c[1:])):
                break
            if any(abs(x + (y - x) * (k[0] - a[0]) / (c[0] - a[0]) - z) > tol
                   for k in keys[i + 1:j + 1] for x, y, z in zip(a[1:], c[1:], k[1:])):
                break
            j += 1
        out.append(keys[j])
        i = j
    return out[:1] if len(out) == 2 and out[0][1:] == out[1][1:] else out


def reduce_motion(data, keys=KEYS):
    """DC .njm -> DC .njm with fewer keys: (bytes, keys before, keys after)."""
    convert_path()
    from convert import njm                               # noqa: E402
    from convert.nj import iff_chunks, pof0_encode        # noqa: E402
    (tag, p, size), *_ = iff_chunks(data)[0]
    m = njm.parse(data[p:p + size], False, False)
    before = after = 0
    for node in m.nodes:
        for b, k in node.items():
            if k:
                before += len(k)
                node[b] = reduce_track(k, keys[0] if b == njm.ANG else keys[1], b == njm.ANG)
                after += len(node[b])
    blob, ptrs = njm.build_dc(m)
    pof = pof0_encode(ptrs)
    return (tag.encode() + struct.pack("<I", len(blob)) + blob + b"POF0" + struct.pack("<I", len(pof)) + pof,
            before, after)


def blk(n):
    return ((n + 31) & ~31) + 32


def build_model(gc, model, keys, say):
    """DC BML of the family."""
    convert_path()
    from convert import bml, gsl, maps                    # noqa: E402
    arc_name, name = MODELS[model]
    src = next(e.payload() for e in gsl.read((gc / arc_name).read_bytes()) if e.name == name)
    with tempfile.TemporaryDirectory() as d:
        a, b = pathlib.Path(d) / name, pathlib.Path(d) / "out.bml"
        a.write_bytes(src)
        subprocess.run([sys.executable, "-I", str(EP2 / "tools" / "convert" / "cli.py"), "conv", str(a), str(b)],
                       check=True, capture_output=True)
        arc = bml.read(b.read_bytes(), False)
    before = after = 0
    for i, e in enumerate(arc.entries):
        if e.name.endswith(".nj"):
            e.name = BODY                                 # low model: lo_bm9_s_meri_body.nj
        elif any(keys):
            data, n0, n1 = reduce_motion(e.payload(), keys)
            arc.entries[i] = new_entry(bml, e, data)
            before, after = before + n0, after + n1
    out = bml.write(arc, False)
    back = bml.read(out, False)
    if [x.payload() for x in back.entries] != [x.payload() for x in arc.entries]:
        raise SystemExit("BML relu différent")
    heap = sum(len(e.payload()) for e in back.entries)
    vram = sum(maps.pvm_texture_bytes(e.texture()) for e in back.entries if e.tex)
    say(f"modèle : {name} ({len(src)} octets GC) -> {DC_BML} {len(out)} octets, sha1 {hashlib.sha1(out).hexdigest()[:12]}… ; "
        f"tas {heap} (modèle {len(back.entries[0].payload())}, motions {heap - len(back.entries[0].payload())}), "
        f"VRAM {vram}" + (f" ; clés {before} -> {after}" if before else ""))
    return out, heap, vram


def new_entry(bml, e, data):
    """Same entry with another content (PRS, as the other entries)."""
    from convert import prs                               # noqa: E402
    return bml.BmlEntry(e.name, prs.compress(data), len(data), e.tex, e.tex_dsize, e.unk24, e.tail)


# ---------------------------------------------------------------------------------------------
# Combat and particle entries
# ---------------------------------------------------------------------------------------------

def bp_rows(bp):
    """41 words per (difficulty, variant), and (difficulty, variant, stats, exp) to show."""
    n = 0x60
    if len(bp) != 4 * n * sum(BP_SIZES):
        raise SystemExit(f"{BP_FILE} : {len(bp)} octets inattendus")
    idx = [int(x, 16) for x in re.search(r"@bp167b\s+(.+)", (EXT / "bp167b.cpp").read_text()).group(1).split()]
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
    return ("// Généré par tools/dc/enemy167b.py depuis le disque GC : ne pas versionner.\n// @flags -O4\n"
            + table("ext167b_bp_table", bp) + table("ext167b_ptcl_table", pt)), shown, pt


def se_ids():
    ids = [int(x, 0) for x in re.search(r"//\s*@se167b\s+(.+)", (EXT / "mericarol.cpp").read_text()).group(1).split()]
    if len(ids) != SE_COUNT:
        raise SystemExit(f"sons : {len(ids)} ids @se167b, attendu {SE_COUNT}")
    return ids


def build_data(out, gc, model, keys, say):
    out.mkdir(parents=True, exist_ok=True)
    bmlb, heap, vram = build_model(gc, model, keys, say)
    (out / DC_BML).write_bytes(bmlb)
    src, shown, pt = data_source(gc)
    (out / "gc_data167b.cpp").write_text(src)
    for d, k, st, exp in shown:
        say(f"combat : difficulté {d} {('Mericarol', 'Merikle', 'Mericus')[k]:9} ATP {st[0]} MST {st[1]} EVP {st[2]} "
            f"PV {st[3]} DFP {st[4]} ATA {st[5]} LCK {st[6]} EXP {exp}")
    for k, r in enumerate(pt):
        say(f"particule GC {PTCL_FIRST + k:#x} {struct.pack('<4I', *r[:4]).split(bytes(1))[0].decode()} : "
            f"forme {r[4]}, texture {r[5]}")
    say("sons : " + ", ".join(f"GC {g:#x} -> DC {SE_FIRST + i:#x}" for i, g in enumerate(se_ids())))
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
        j["sources"], j["include"] = [str(data / "gc_data167b.cpp")], [str(EXT / "core.json")]
        man = work / "ext167b.json"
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
    ap.add_argument("--model", choices=sorted(MODELS), default="low")
    ap.add_argument("--keys", default=f"{KEYS[0]:#x},{KEYS[1]}", help="angle (BAMS), position tolerance")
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
        ang, pos = a.keys.split(",")
        build_data(d, path(a.gc_files), a.model, (int(ang, 0), float(pos)), print)
    if a.link:
        ok &= link(path(a.link), path(a.data) if a.data else None, print)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
