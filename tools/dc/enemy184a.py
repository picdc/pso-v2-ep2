#!/usr/bin/env python3
"""Phase 184, lot A (docs/dc/298-tour.md): real Delbiter (GC type 0xDC) on the DC (ext/enemy184a/).

Selftest (no disc data): ext/enemy184a/delbiter.cpp is compiled by mwshc with bp184a.cpp and
selftest_delbiter.cpp (stubs of the game functions), linked and run under qemu-sh4 (user mode).

Data (GC disc, extracted): what the integration needs, written to DIR (contains the game: keep it outside the repo)
  ZONE184A_DELB.BML  DC BML, reduced for the heap: --model low (default, online model of the GC: same skeleton, same
                     textures, same motions) or full; --keys ANGLE,POS as in tools/dc/enemy167b.py;
  gc_data184a.cpp    combat entry of BattleParamEntry_lab.dat ("@bp184a" line of bp184a.cpp, 4 difficulties) and ten
                     particle entries of particleentrya35.dat ("@ptcl184a" line of delbiter.cpp).
                     Put it in the manifest in place of gc_none.cpp, with ext/enemy184a/core.json.
  --sounds MLT       also adds the nine sounds to bank 4 of that MLT (SE_DELBITER.MLT in DIR), to measure and listen.
                     The integration calls add_sounds() on its own MLT.
Sounds: "@se184a" line of delbiter.cpp, GC ids of set 20 in order, from SE_BASE (delbiter.h) on.

Link: --link DIR links ext/enemy184a/ext.json (or core.json + gc_data184a.cpp with --data) and prints the sizes.

Usage:
  python3 -I tools/dc/enemy184a.py --selftest WORK_DIR
  python3 -I tools/dc/enemy184a.py --data DIR --gc-files GC_FILES_DIR [--model low|full] [--keys 0x80,0.05] [--sounds MLT]
  python3 -I tools/dc/enemy184a.py --link DIR [--data DIR --gc-files GC_FILES_DIR]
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
EXT = EP2 / "ext" / "enemy184a"
CLASSES = ["delbiter"]
DC_BML = "ZONE184A_DELB.BML"
BODY = "biter_body.nj"
MODELS = {"full": ("gsl_jungle07.gsl", "bm_ene_biter_body.bml"),
          "low": ("gsl_seabed01_multi.gsl", "bm_ene_biter_body_low.bml")}
KEYS = (0x80, 0.05)
BP_FILE = "BattleParamEntry_lab.dat"
BP_SIZES = (0x24, 0x30, 0x20, 0x30)               # stats, attack, resist, movement (0x60 entries x 4 difficulties)
PTCL_FILE, PTCL_SIZE = "particleentrya35.dat", 0x98          # area 0x23 (tower); ids 0x200..0x23F
SE_SET, SE_COUNT, SE_PITCH = 20, 9, 0x7000        # sound set of the tower; 11 025 Hz


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def convert_path():
    if str(EP2 / "tools") not in sys.path:
        sys.path.insert(0, str(EP2 / "tools"))


def tag(key, name="delbiter.cpp"):
    return re.search(rf"//\s*@{key}\s+(.+)", (EXT / name).read_text(encoding="utf-8")).group(1).split()


# ---------------------------------------------------------------------------------------------
# Selftest under qemu-sh4 (machinery of tools/dc/enemy154b.py, sources of this lot)
# ---------------------------------------------------------------------------------------------

def selftest_one(work, cls="delbiter", ext=None):
    """[(case, ok)], number of stubs, expected count; None without qemu-sh4; or an error text."""
    e = _load("enemy154b")
    src = pathlib.Path(ext or EXT)
    view = pathlib.Path(work) / "src"                     # enemy154b links <class>.cpp, bp154b.cpp, selftest
    view.mkdir(parents=True, exist_ok=True)
    for name, target in ((f"{cls}.cpp", f"{cls}.cpp"), ("bp154b.cpp", "bp184a.cpp"),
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
        say("essai sous qemu-sh4 (delbiter) : non fait (qemu-sh4 absent)")
        return True
    if not isinstance(st, tuple):
        say(f"essai sous qemu-sh4 (delbiter) : ÉCHEC ({st})")
        return False
    cases, nstubs, want = st
    bad = [c for c, ok in cases if not ok]
    say(f"essai sous qemu-sh4 (delbiter.cpp + bp184a.cpp + selftest_delbiter.cpp, {nstubs} fonctions du jeu sans "
        f"effet) : {len(cases) - len(bad)}/{len(cases)} cas OK (attendu {want})" + (f", en échec : {bad}" if bad else ""))
    return not bad and len(cases) == want


# ---------------------------------------------------------------------------------------------
# Model and motions
# ---------------------------------------------------------------------------------------------

def build_model(gc, model, keys, say):
    """DC BML: (bytes, heap, vram)."""
    reduce = _load("enemy167b")                           # reduce_motion, new_entry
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
            e.name = BODY                                 # low model: lo_biter_body.nj
        elif any(keys):
            data, n0, n1 = reduce.reduce_motion(e.payload(), keys)
            arc.entries[i] = reduce.new_entry(bml, e, data)
            before, after = before + n0, after + n1
    out = bml.write(arc, False)
    back = bml.read(out, False)
    if [x.payload() for x in back.entries] != [x.payload() for x in arc.entries]:
        raise SystemExit("BML relu différent")
    heap = sum(len(e.payload()) for e in back.entries)
    vram = sum(maps.pvm_texture_bytes(e.texture()) for e in back.entries if e.tex)
    nj = len(back.entries[0].payload())
    say(f"modèle : {name} ({len(src)} octets GC) -> {DC_BML} {len(out)} octets, sha1 {hashlib.sha1(out).hexdigest()[:12]}… ; "
        f"tas {heap} (modèle {nj}, motions {heap - nj}), VRAM {vram}" + (f" ; clés {before} -> {after}" if before else ""))
    return out, heap, vram


# ---------------------------------------------------------------------------------------------
# Combat and particle entries, sounds
# ---------------------------------------------------------------------------------------------

def bp_rows(bp):
    """41 words per difficulty."""
    n = 0x60
    if len(bp) != 4 * n * sum(BP_SIZES):
        raise SystemExit(f"{BP_FILE} : {len(bp)} octets inattendus")
    i = int(tag("bp184a", "bp184a.cpp")[0], 16)
    rows = []
    for d in range(4):
        words, base = [], 0
        for size in BP_SIZES:
            words += struct.unpack_from(f"<{size // 4}I", bp, base + (d * n + i) * size)
            base += 4 * n * size
        rows.append(words)
    return rows


def ptcl_rows(data):
    """GC particle entries -> DC words: name and flag bytes kept, 32-bit fields swapped."""
    rows = []
    for x in tag("ptcl184a"):
        k = int(x, 16) - 0x200
        raw = data[k * PTCL_SIZE:(k + 1) * PTCL_SIZE]
        rows.append(list(struct.unpack("<4I", raw[:0x10])) + list(struct.unpack(">30I", raw[0x10:0x88]))
                    + list(struct.unpack("<4I", raw[0x88:])))
    return rows


def ptcl_name(row):
    return struct.pack("<4I", *row[:4]).split(bytes(1))[0].decode("ascii")


def data_source(gc):
    def table(name, rows):
        return (f"extern \"C\" const unsigned long {name}_gc[{sum(map(len, rows))}] = {{\n"
                + "\n".join("    " + ", ".join(f"0x{w:08X}" for w in r) + "," for r in rows) + "\n};\n"
                f"extern \"C\" const unsigned long *const {name} = {name}_gc;\n")
    bp = bp_rows((gc / BP_FILE).read_bytes())
    pt = ptcl_rows((gc / PTCL_FILE).read_bytes())
    return ("// Généré par tools/dc/enemy184a.py depuis le disque GC : ne pas versionner.\n// @flags -O4\n"
            + table("ext184a_bp_table", bp) + table("ext184a_ptcl_table", pt)), bp, pt


def se_ids():
    ids = [int(x, 0) for x in tag("se184a")]
    if len(ids) != SE_COUNT:
        raise SystemExit(f"sons : {len(ids)} ids @se184a, attendu {SE_COUNT}")
    return ids


def se_base():
    """First DC id of the lot (SE_BASE of delbiter.h)."""
    return int(re.search(r"#define SE_BASE (0x\w+)", (EXT / "include" / "delbiter.h").read_text()).group(1), 16)


def add_sounds(m, gc, say=print, base=None):
    """Adds the nine sounds to the bank of `base` of MLT `m` (mlt.parse), padded up to its entry number."""
    convert_path()
    from convert import mlt, musyx, sebank               # noqa: E402
    base = se_base() if base is None else base
    bank, first = base >> 16, base & 0xFFFF
    if first + SE_COUNT > 0x80:
        raise SystemExit(f"sons : {base:#x} + {SE_COUNT} dépasse l'entrée 0x7F (limite de sdShotPlay)")
    s = m.bank(bank).sosb
    if len(s.entries) > first:
        raise SystemExit(f"banque {bank} : {len(s.entries)} entrées, le lot commence à {first:#x}")
    pad = next(e for e in s.entries if e.chunk is not None)
    while len(s.entries) < first:                        # copies of an entry, no extra sample
        e = mlt.Sosp(bytes(pad.raw))
        e.chunk = pad.chunk
        s.entries.append(e)
    gc = pathlib.Path(gc)
    groups = musyx.read_sound_bin((gc / "sound.bin").read_bytes())
    gt = musyx.GameTables((gc / "PsoV3.dol").read_bytes())
    rows = sebank.add_gc_sounds(m, bank, groups, gt, se_ids(), SE_SET, pitch=SE_PITCH)
    if [int(r["dc_id"], 16) for r in rows] != list(range(base, base + SE_COUNT)):
        raise SystemExit(f"sons : ids {[r['dc_id'] for r in rows]}")
    for r in rows:
        say(f"  son GC {r['game_id']:>8} -> MusyX {r['sfx']:4} -> DC {r['dc_id']} ({r['dc_samples']} éch., "
            f"{r['dc_bytes']} octets)")
    say(f"  {len(rows)} sons, {sum(r['dc_bytes'] for r in rows)} octets de RAM son")
    return rows


def build_data(out, gc, model, keys, say, sounds=None):
    out.mkdir(parents=True, exist_ok=True)
    bmlb, heap, vram = build_model(gc, model, keys, say)
    (out / DC_BML).write_bytes(bmlb)
    src, bp, pt = data_source(gc)
    (out / "gc_data184a.cpp").write_text(src, encoding="utf-8")
    for d, w in enumerate(bp):
        st = struct.unpack("<7H", struct.pack("<9I", *w[:9])[:14])
        f = struct.unpack("<6f6i", struct.pack("<12I", *w[29:]))
        say(f"combat : difficulté {d} ATP {st[0]} EVP {st[2]} PV {st[3]} DFP {st[4]} ATA {st[5]} EXP {w[7]} ; charge {f[0]:g} "
            f"à partir de {f[5]:g}, puissance {f[8]} (électrisé {f[7]}, {f[11]} s), rayon {f[9]}, griffes à {f[10]}, "
            f"repos {f[6]}")
    say("particules : " + ", ".join(f"{x} {ptcl_name(r)}" for x, r in zip(tag("ptcl184a"), pt)))
    say("sons : " + ", ".join(f"GC {g:#x} -> DC {se_base() + i:#x}" for i, g in enumerate(se_ids())))
    if sounds:
        convert_path()
        from convert import mlt                          # noqa: E402
        m = mlt.parse(pathlib.Path(sounds).read_bytes())
        add_sounds(m, gc, say)
        data = mlt.build(m)
        (out / "SE_DELBITER.MLT").write_bytes(data)
        say(f"  MLT {len(data)} octets, relue à l'identique : {'oui' if mlt.build(mlt.parse(data)) == data else 'NON'}")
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
        j["sources"], j["include"] = [str(data / "gc_data184a.cpp")], [str(EXT / "core.json")]
        man = work / "ext184a.json"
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
    ap.add_argument("--sounds", metavar="MLT")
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
        build_data(d, path(a.gc_files), a.model, (int(ang, 0), float(pos)), print, a.sounds)
    if a.link:
        ok &= link(path(a.link), path(a.data) if a.data else None, print)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
