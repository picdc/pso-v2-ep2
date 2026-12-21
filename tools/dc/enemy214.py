#!/usr/bin/env python3
"""Phase 214 (docs/dc/332-deldepth.md): real Deldepth (GC type 0xDB) and its mine on the DC (ext/enemy214/).

Selftest (no disc data): ext/enemy214/deldepth.cpp is compiled by mwshc with bp214.cpp and selftest_deldepth.cpp
(stubs of the game functions), linked and run under qemu-sh4 (user mode), with the machinery of
tools/dc/enemy154b.py.

Data (GC disc, extracted): what the integration needs, written to DIR (contains the game: keep it outside the repo)
  ZONE214_DELD.BML   DC BML: --model full (default, gsl_seabed01.gsl) or low (online model of the GC, body
                     lo_swim_body.nj renamed swim_body.nj); --keys ANGLE,POS reduces the motion keys as in
                     tools/dc/enemy167b.py (default: none);
  gc_data214.cpp     combat entry of BattleParamEntry_lab.dat ("@bp214" line of bp214.cpp, 4 difficulties).
                     Put it in the manifest in place of gc_none.cpp, with ext/enemy214/core.json.
  It also prints the heap cost of one Deldepth (model, objects, mines) and the VRAM of its textures.
Sounds: "@se214" line of deldepth.cpp (GC ids). Without SE_BASE (include/deldepth.h) the class plays the
Pofuilly Slime DC sounds; not converted by this tool.

Link: --link DIR links ext/enemy214/ext.json (or core.json + gc_data214.cpp with --data) and prints the sizes.

Usage:
  python3 -I tools/dc/enemy214.py --selftest WORK_DIR
  python3 -I tools/dc/enemy214.py --data DIR --gc-files GC_FILES_DIR [--model full|low] [--keys 0x80,0.05]
  python3 -I tools/dc/enemy214.py --link DIR [--data DIR --gc-files GC_FILES_DIR]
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
EXT = EP2 / "ext" / "enemy214"
DC_BML = "ZONE214_DELD.BML"
MODELS = {"full": ("gsl_seabed01.gsl", "bm_ene_del_depth.bml"),
          "low": ("gsl_seabed01_multi.gsl", "bm_ene_del_depth_low.bml")}
RENAME = {"lo_swim_body.nj": "swim_body.nj"}
BP_FILE = "BattleParamEntry_lab.dat"
BP_SIZES = (0x24, 0x30, 0x20, 0x30)               # stats, attack, resist, movement (0x60 entries x 4 difficulties)
# objects of one Deldepth on the heap (include/deldepth.h): Dd, TObjControl, animator, sphere; mine
OBJ_SIZES = {"Deldepth": 0x3F8, "TObjControl": 0x24, "animateur": 0x2C, "sphère": 0x2C}
MINE_SIZE, MINES = 0x3B4, 2                       # at most two mines alive (life <= 335 frames, cycle >= 160)
MODEL_STRUCT = 0x440                              # TBinModel


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def convert_path():
    if str(EP2 / "tools") not in sys.path:
        sys.path.insert(0, str(EP2 / "tools"))


def tag(key, name="deldepth.cpp"):
    return re.search(rf"//\s*@{key}\s+(.+)", (EXT / name).read_text(encoding="utf-8")).group(1).split()


# ---------------------------------------------------------------------------------------------
# Selftest under qemu-sh4 (machinery of tools/dc/enemy154b.py, sources of this module)
# ---------------------------------------------------------------------------------------------

def selftest_one(work, cls="deldepth", ext=None):
    """[(case, ok)], number of stubs, expected count; None without qemu-sh4; or an error text."""
    e = _load("enemy154b")
    src = pathlib.Path(ext or EXT)
    view = pathlib.Path(work) / "src"                     # enemy154b links <class>.cpp, bp154b.cpp, selftest
    view.mkdir(parents=True, exist_ok=True)
    for name, target in ((f"{cls}.cpp", f"{cls}.cpp"), ("bp154b.cpp", "bp214.cpp"),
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
        say("essai sous qemu-sh4 (deldepth) : non fait (qemu-sh4 absent)")
        return True
    if not isinstance(st, tuple):
        say(f"essai sous qemu-sh4 (deldepth) : ÉCHEC ({st})")
        return False
    cases, nstubs, want = st
    bad = [c for c, ok in cases if not ok]
    say(f"essai sous qemu-sh4 (deldepth.cpp + bp214.cpp + selftest_deldepth.cpp, {nstubs} fonctions du jeu sans "
        f"effet) : {len(cases) - len(bad)}/{len(cases)} cas OK (attendu {want})" + (f", en échec : {bad}" if bad else ""))
    return not bad and len(cases) == want


# ---------------------------------------------------------------------------------------------
# Model and motions
# ---------------------------------------------------------------------------------------------

def class_names():
    """Model and motion names of the descriptor of deldepth.cpp, in the order the class reads them."""
    text = (EXT / "deldepth.cpp").read_text(encoding="utf-8")
    return re.findall(r'"(\w+\.njm?)"', text)


def motion_frames(payload):
    i = payload.find(b"NMDM")
    return struct.unpack_from("<I", payload, i + 12)[0] if i >= 0 else None


def build_model(gc, model, keys, say):
    """DC BML: (bytes, heap, vram, frames by motion name)."""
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
    reduce = _load("enemy167b") if any(keys) else None   # reduce_motion, new_entry
    for i, e in enumerate(arc.entries):
        if e.name.endswith(".gj"):
            e.name = e.name[:-3] + ".nj"
        e.name = RENAME.get(e.name, e.name)
        if reduce and e.name.endswith(".njm"):
            data, n0, n1 = reduce.reduce_motion(e.payload(), keys)
            arc.entries[i] = reduce.new_entry(bml, e, data)
            before, after = before + n0, after + n1
    if [e.name for e in arc.entries] != class_names():
        raise SystemExit(f"BML : entrées {[e.name for e in arc.entries]}, la classe attend {class_names()}")
    out = bml.write(arc, False)
    back = bml.read(out, False)
    if [x.payload() for x in back.entries] != [x.payload() for x in arc.entries]:
        raise SystemExit("BML relu différent")
    heap = sum(len(e.payload()) for e in back.entries)
    vram = sum(maps.pvm_texture_bytes(e.texture()) for e in back.entries if e.tex)
    nj = sum(len(e.payload()) for e in back.entries if e.name.endswith(".nj"))
    frames = {e.name: motion_frames(e.payload()) for e in back.entries if e.name.endswith(".njm")}
    say(f"modèle : {name} ({len(src)} octets GC) -> {DC_BML} {len(out)} octets, sha1 {hashlib.sha1(out).hexdigest()[:12]}… ; "
        f"tas {heap} (modèles {nj}, motions {heap - nj}), VRAM {vram}" + (f" ; clés {before} -> {after}" if before else ""))
    return out, heap, vram, frames


# ---------------------------------------------------------------------------------------------
# Combat entry
# ---------------------------------------------------------------------------------------------

def bp_rows(bp):
    """41 words per difficulty."""
    n = 0x60
    if len(bp) != 4 * n * sum(BP_SIZES):
        raise SystemExit(f"{BP_FILE} : {len(bp)} octets inattendus")
    i = int(tag("bp214", "bp214.cpp")[0], 16)
    rows = []
    for d in range(4):
        words, base = [], 0
        for size in BP_SIZES:
            words += struct.unpack_from(f"<{size // 4}I", bp, base + (d * n + i) * size)
            base += 4 * n * size
        rows.append(words)
    return rows


def data_source(gc):
    rows = bp_rows((gc / BP_FILE).read_bytes())
    src = ("// Généré par tools/dc/enemy214.py depuis le disque GC : ne pas versionner.\n// @flags -O4\n"
           f"extern \"C\" const unsigned long ext214_bp_table_gc[{sum(map(len, rows))}] = {{\n"
           + "\n".join("    " + ", ".join(f"0x{w:08X}" for w in r) + "," for r in rows) + "\n};\n"
           "extern \"C\" const unsigned long *const ext214_bp_table = ext214_bp_table_gc;\n")
    return src, rows


def heap_cost(model_heap):
    """Heap of the class in a zone: model (TBinModel + entries), one Deldepth and its mines."""
    one = sum(OBJ_SIZES.values()) + MINES * MINE_SIZE
    return MODEL_STRUCT + model_heap, one


def build_data(out, gc, model, keys, say):
    out.mkdir(parents=True, exist_ok=True)
    bmlb, heap, vram, frames = build_model(gc, model, keys, say)
    (out / DC_BML).write_bytes(bmlb)
    src, rows = data_source(gc)
    (out / "gc_data214.cpp").write_text(src, encoding="utf-8")
    for d, w in enumerate(rows):
        st = struct.unpack("<8H", struct.pack("<4I", *w[:4]))
        f = struct.unpack("<6f6i", struct.pack("<12I", *w[29:]))
        say(f"combat : difficulté {d} ATP {st[0]} EVP {st[2]} PV {st[3]} DFP {st[4]} ATA {st[5]} EXP {w[7]} ; "
            f"nage {f[0]:g} / {f[1]:g}, techniques niveau {f[6]}, rotation {f[7]:#x}")
    say("motions (images) : " + ", ".join(f"{k[:-4]} {v}" for k, v in frames.items()))
    m, one = heap_cost(heap)
    say(f"tas : modèle {m} (une fois par zone), par Deldepth {one} (objet, contrôleur, animateur, sphère, "
        f"{MINES} mines) ; VRAM {vram}")
    say("sons GC (@se214) : " + " ".join(tag("se214")))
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
        j["sources"], j["include"] = [str(data / "gc_data214.cpp")], [str(EXT / "core.json")]
        man = work / "ext214.json"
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
    ap.add_argument("--model", choices=sorted(MODELS), default="full")
    ap.add_argument("--keys", default="0,0", help="angle (BAMS), position tolerance; 0,0: keys kept")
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
