#!/usr/bin/env python3
"""Phase 231 (scratch/p231/doc.md): Morfos (GC type 0xDE), its arm and its shot on the DC (ext/enemy231/).

Selftest (no disc data): ext/enemy231/morfos.cpp is compiled by mwshc with gc_none.cpp and selftest_morfos.cpp
(stubs of the game functions), linked and run under qemu-sh4 (user mode).

Data (GC disc, extracted), written to DIR (contains the game: keep it outside the repo)
  ZONE231_MORF.BML  DC BML (tools/convert: NJ, NJM, GVM -> PVM), entries in the order read by morfos.cpp;
  gc_data231.cpp    particle entries 0x212, 0x213, 0x214, 0x21A of particleentrya29.dat (ext231_ptcl_table).
                    Put it in the manifest in place of gc_none.cpp, with ext/enemy231/core.json.
Combat entries: none here, the GC BattleParamEntry_lab.dat is already loaded by zone (ext175).
Sounds: se_ids() gives the GC ids (sound set 16, Seabed), in order, from SE_BASE of morfos.cpp on.

Usage:
  python3 -I tools/dc/enemy231.py --selftest WORK_DIR
  python3 -I tools/dc/enemy231.py --data DIR --gc-files GC_FILES_DIR
  python3 -I tools/dc/enemy231.py --link DIR [--data DIR --gc-files GC_FILES_DIR]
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
EXT = EP2 / "ext" / "enemy231"
DC_BML = "ZONE231_MORF.BML"
SRC = "morfos.cpp"
PTCL_FILE = "particleentrya29.dat"                # Seabed lower (areas 0x1C, 0x1D); ids 0x200.., 0x98 bytes each
PTCL_SIZE = 0x98
PTCL_NAMES = (b"morfos_tame", b"morfos_beam", b"morfos_guard", b"morfos_guard_02")
SE_COUNT = 6
# polygon lists scrolled by morfos.cpp: (model, path of children, texture id)
SCROLLED = (("kabe_body.nj", 1, 2), ("kabe_wall.nj", 0, 0))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def convert_path():
    for p in (EP2 / "tools", EP2 / "tools" / "study"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))


# ---------------------------------------------------------------------------------------------
# Selftest under qemu-sh4 (machinery of tools/dc/enemy154b.py)
# ---------------------------------------------------------------------------------------------

def selftest_one(work, cls="morfos", ext=None):
    """[(case, ok)], number of stubs, expected count; None without qemu-sh4; or an error text."""
    e = _load("enemy154b")
    src = pathlib.Path(ext or EXT)
    view = pathlib.Path(work) / "src"                     # enemy154b links <class>.cpp, bp154b.cpp, selftest
    view.mkdir(parents=True, exist_ok=True)
    for name, target in ((f"{cls}.cpp", f"{cls}.cpp"), ("bp154b.cpp", "gc_none.cpp"),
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
        say("essai sous qemu-sh4 (morfos) : non fait (qemu-sh4 absent)")
        return True
    if not isinstance(st, tuple):
        say(f"essai sous qemu-sh4 (morfos) : ÉCHEC ({st})")
        return False
    cases, nstubs, want = st
    bad = [c for c, ok in cases if not ok]
    say(f"essai sous qemu-sh4 (morfos.cpp + gc_none.cpp + selftest_morfos.cpp, {nstubs} fonctions du jeu sans "
        f"effet) : {len(cases) - len(bad)}/{len(cases)} cas OK (attendu {want})" + (f", en échec : {bad}" if bad else ""))
    return not bad and len(cases) == want


# ---------------------------------------------------------------------------------------------
# Model and motions
# ---------------------------------------------------------------------------------------------

def tag(name, src=SRC):
    """Words of the "// @name ..." line of a source."""
    return re.search(rf"//\s*@{name}\s+(.+)", (EXT / src).read_text()).group(1).split()


def plist_of(nj, child):
    """Shorts of the chunk polygon list of the root object (child 0) or of its first child (child 1), DC file."""
    i = nj.find(b"NJCM")
    base = i + 8
    u32 = lambda o: struct.unpack_from("<I", nj, base + o)[0]          # noqa: E731
    obj = 0
    if child:
        obj = u32(obj + 0x2C)
    model = u32(obj + 4)
    pl = u32(model + 4)
    n = (len(nj) - base - pl) // 2
    return struct.unpack_from(f"<{n}h", nj, base + pl)


def scroll_layout(s, texid):
    """Walks a chunk list with the rules of morfos.cpp (GC 8023D778): (TID header, strip type, user flags, strips)
    of the strip following the TID of texid; None if absent or if a chunk is one the walk would misread."""
    p = 0
    while p < len(s):
        t = s[p] & 0xFF
        if t == 0xFF:
            return None
        if t in (6, 7, 9) or 0x38 <= t <= 0x3A:          # bits 6/7, TID 9, volumes: not met in the Morfos models
            return None
        if t == 8 and (s[p + 1] & 0x1FFF) == texid:
            q = p + 2
            return s[p] & 0xFFFF, s[q] & 0xFF, (s[q + 2] & 0xFFFF) >> 14, s[q + 2] & 0x1FFF
        p += 1 if t <= 5 else 2 if t == 8 else 2 + (s[p + 1] & 0xFFFF)
    return None


def convert_model(gc, work, say=print):
    """DC BML (bytes) of the Morfos; entries in the order read by morfos.cpp."""
    convert_path()
    from convert import bml, gsl                          # noqa: E402
    arc_name, name, dc = tag("bml231")
    if dc.upper() != DC_BML:
        raise SystemExit(f"{dc} : {DC_BML} attendu")
    src = next(e.payload() for e in gsl.read((pathlib.Path(gc) / arc_name).read_bytes()) if e.name == name)
    work = pathlib.Path(work)
    work.mkdir(parents=True, exist_ok=True)
    a, b = work / name, work / "out231.bml"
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
    # défilement : la bande qui suit la texture doit être UVN (0x41, index, u, v) sans drapeaux utilisateur
    for model, child, texid in SCROLLED:
        nj = next(e.payload() for e in back.entries if e.name == model)
        lay = scroll_layout(plist_of(nj, child), texid)
        if lay is None or lay[1] != 0x41 or lay[2] != 0:
            raise SystemExit(f"{model} : texture {texid} : liste de polygones inattendue {lay}")
        say(f"défilement : {model} {'fils' if child else 'racine'}, texture {texid} : TID {lay[0]:#06x}, "
            f"bande {lay[1]:#x}, {lay[3]} bandes")
    say(f"modèle : {name} ({len(src)} octets GC) -> {DC_BML} {len(out)} octets, sha1 {hashlib.sha1(out).hexdigest()[:12]}…")
    return out


def measure(path):
    """(heap, VRAM) of a loose BML, as tools/study/zone_model.py counts it."""
    convert_path()
    zm = _load_study("zone_model")
    return zm.loose_mem(str(path.parent), [path.name])


def _load_study(name):
    convert_path()
    spec = importlib.util.spec_from_file_location(name, EP2 / "tools" / "study" / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ---------------------------------------------------------------------------------------------
# Particle entries
# ---------------------------------------------------------------------------------------------

def ptcl_ids():
    return [int(x, 16) for x in tag("ptcl231")]


def ptcl_rows(data):
    """GC particle entries -> DC words: name and flag bytes kept, 32-bit fields swapped (as enemy184b)."""
    rows = []
    for i in ptcl_ids():
        raw = data[(i - 0x200) * PTCL_SIZE:(i - 0x200 + 1) * PTCL_SIZE]
        rows.append(list(struct.unpack("<4I", raw[:0x10])) + list(struct.unpack(">30I", raw[0x10:0x88]))
                    + list(struct.unpack("<4I", raw[0x88:])))
    return rows


def data_source(gc):
    rows = ptcl_rows((pathlib.Path(gc) / PTCL_FILE).read_bytes())
    names = [struct.pack("<4I", *r[:4]).split(b"\0")[0] for r in rows]
    if names != list(PTCL_NAMES):
        raise SystemExit(f"{PTCL_FILE} : entrées {names}, attendu {PTCL_NAMES}")
    src = ("// Généré par tools/dc/enemy231.py depuis le disque GC : ne pas versionner.\n// @flags -O4\n"
           f"extern \"C\" const unsigned long ext231_ptcl_table_gc[{sum(map(len, rows))}] = {{\n"
           + "\n".join("    " + ", ".join(f"0x{w:08X}" for w in r) + "," for r in rows) + "\n};\n"
           "extern \"C\" const unsigned long *const ext231_ptcl_table = ext231_ptcl_table_gc;\n")
    return src, rows


# ---------------------------------------------------------------------------------------------
# Sounds
# ---------------------------------------------------------------------------------------------

def se_base():
    return int(re.search(r"#define SE_BASE (0x[0-9A-Fa-f]+)", (EXT / SRC).read_text()).group(1), 16)


def se_ids():
    """GC ids, in order (DC ids SE_BASE + 0..); the Seabed plays them unchanged (sound set 16)."""
    ids = [int(x, 0) for x in tag("se231")]
    if len(ids) != SE_COUNT:
        raise SystemExit(f"sons : {len(ids)} ids @se231, attendu {SE_COUNT}")
    return ids


def build_data(out, gc, say):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        bmlb = convert_model(gc, d, say)
    (out / DC_BML).write_bytes(bmlb)
    heap, vram = measure(out / DC_BML)
    say(f"mémoire : tas {heap} octets, VRAM {vram} octets (tools/study/zone_model.py loose_mem)")
    src, rows = data_source(gc)
    (out / "gc_data231.cpp").write_text(src)
    for i, r in zip(ptcl_ids(), rows):
        say(f"particule GC {i:#x} {struct.pack('<4I', *r[:4]).split(bytes(1))[0].decode()}")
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
        j["sources"], j["include"] = [str(data / "gc_data231.cpp")], [str(EXT / "core.json")]
        man = work / "ext231.json"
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
