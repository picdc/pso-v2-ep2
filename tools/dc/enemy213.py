#!/usr/bin/env python3
"""Phase 213 (docs/dc/331-sinow-zoa.md): Sinow Zoa / Sinow Zele (GC type 0xE0) on the DC (ext/enemy213/).

Selftest (no disc data): ext/enemy213/zoa.cpp is compiled by mwshc with bp213.cpp and selftest_zoa.cpp (stubs of the
game functions), linked and run under qemu-sh4 (user mode), with the machinery of tools/dc/enemy154b.py.

Data (GC disc, extracted): what the integration needs, written to DIR (contains the game: keep it outside the repo)
  ZONE213_ZOA.BML    DC BML of the full model ("@bml213" line of zoa.cpp: gsl_seabed01.gsl), motion keys reduced
                     with --keys ANGLE,POS as in tools/dc/enemy167b.py (0,0: none);
  gc_data213.cpp     combat entries 0x43 (Zoa) and 0x44 (Zele) of BattleParamEntry_lab.dat ("@bp213" line of
                     bp213.cpp, 4 difficulties). Put it in the manifest in place of gc_none.cpp, with
                     ext/enemy213/core.json.
  --sounds MLT       also adds the seven sounds to bank 3 of that MLT (SE_ZOA.MLT in DIR), to measure and listen.
                     The integration calls add_sounds() on its own MLT.
Sounds: "@se213" line of zoa.cpp, GC ids in order, from SE_BASE (include/zoa.h) on; GC sound set of area 28 (seabed).

Link: --link DIR links ext/enemy213/ext.json (or core.json + gc_data213.cpp with --data) and prints the sizes.

Usage:
  python3 -I tools/dc/enemy213.py --selftest WORK_DIR
  python3 -I tools/dc/enemy213.py --data DIR --gc-files GC_FILES_DIR [--keys 0x80,0.05] [--sounds MLT]
  python3 -I tools/dc/enemy213.py --link DIR [--data DIR --gc-files GC_FILES_DIR]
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
EXT = EP2 / "ext" / "enemy213"
CLS = "zoa"
DC_BML = "ZONE213_ZOA.BML"
KEYS = (0x80, 0.05)
COLOR_NODES = (9, 13, 38)                         # nœuds dont la couleur de matériau suit la furtivité
BP_FILE = "BattleParamEntry_lab.dat"
BP_SIZES = (0x24, 0x30, 0x20, 0x30)               # stats, attack, resist, movement (0x60 entries x 4 difficulties)
SE_AREA, SE_COUNT, SE_PITCH = 28, 7, 0x7000      # GC area of the seabed (28 and 29); 11 025 Hz


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def convert_path():
    if str(EP2 / "tools") not in sys.path:
        sys.path.insert(0, str(EP2 / "tools"))


def tag(key, name="zoa.cpp"):
    return re.search(rf"//\s*@{key}\s+(.+)", (EXT / name).read_text(encoding="utf-8")).group(1).split()


# ---------------------------------------------------------------------------------------------
# Selftest under qemu-sh4 (machinery of tools/dc/enemy154b.py, sources of this phase)
# ---------------------------------------------------------------------------------------------

def selftest_one(work, ext=None):
    """[(case, ok)], number of stubs, expected count; None without qemu-sh4; or an error text."""
    e = _load("enemy154b")
    src = pathlib.Path(ext or EXT)
    view = pathlib.Path(work) / "src"                     # enemy154b links <class>.cpp, bp154b.cpp, selftest
    view.mkdir(parents=True, exist_ok=True)
    for name, target in ((f"{CLS}.cpp", f"{CLS}.cpp"), ("bp154b.cpp", "bp213.cpp"),
                         (f"selftest_{CLS}.cpp", f"selftest_{CLS}.cpp"), ("include", "include")):
        p = view / name
        if p.is_symlink() or p.exists():
            p.unlink()
        p.symlink_to(src / target)
    e.EXT = view
    return e.selftest_one(work, CLS)


def selftest_all(work, say=print):
    st = selftest_one(work)
    if st is None:
        say("essai sous qemu-sh4 (zoa) : non fait (qemu-sh4 absent)")
        return True
    if not isinstance(st, tuple):
        say(f"essai sous qemu-sh4 (zoa) : ÉCHEC ({st})")
        return False
    cases, nstubs, want = st
    bad = [c for c, ok in cases if not ok]
    say(f"essai sous qemu-sh4 (zoa.cpp + bp213.cpp + selftest_zoa.cpp, {nstubs} fonctions du jeu sans effet) : "
        f"{len(cases) - len(bad)}/{len(cases)} cas OK (attendu {want})" + (f", en échec : {bad}" if bad else ""))
    return not bad and len(cases) == want


# ---------------------------------------------------------------------------------------------
# Model and motions
# ---------------------------------------------------------------------------------------------

def nj_nodes(nj):
    """Objects of a DC .nj in the order of object_tree_get_node (depth first, child before sibling):
    [(object offset, first polygon chunk type or None)]."""
    convert_path()
    from convert import nj as njmod                       # noqa: E402
    blk = next((p, s) for t, p, s in njmod.iff_chunks(nj)[0] if t == "NJCM")
    d = nj[blk[0]:blk[0] + blk[1]]
    u32 = lambda o: struct.unpack_from("<I", d, o)[0]    # noqa: E731
    out = []

    def walk(o):
        while o is not None:
            m = u32(o + 4)
            first = None
            if m and u32(m + 4):
                first = struct.unpack_from("<H", d, u32(m + 4))[0] & 0xFF
            out.append((o, first))
            c = u32(o + 0x2C)
            if c:
                walk(c)
            s = u32(o + 0x30)
            o = s if s else None
    walk(0)
    return out


def build_model(gc, keys, say):
    """DC BML: (bytes, heap, vram, facts)."""
    reduce = _load("enemy167b")                           # reduce_motion, new_entry
    convert_path()
    from convert import bml, gsl, maps, pvr              # noqa: E402
    arc_name, name, _dc = tag("bml213")
    src = next(e.payload() for e in gsl.read((gc / arc_name).read_bytes()) if e.name == name)
    with tempfile.TemporaryDirectory() as d:
        a, b = pathlib.Path(d) / name, pathlib.Path(d) / "out.bml"
        a.write_bytes(src)
        subprocess.run([sys.executable, "-I", str(EP2 / "tools" / "convert" / "cli.py"), "conv", str(a), str(b)],
                       check=True, capture_output=True)
        arc = bml.read(b.read_bytes(), False)
    before = after = 0
    for i, e in enumerate(arc.entries):
        if not e.name.endswith(".nj") and any(keys):
            data, n0, n1 = reduce.reduce_motion(e.payload(), keys)
            arc.entries[i] = reduce.new_entry(bml, e, data)
            before, after = before + n0, after + n1
    out = bml.write(arc, False)
    back = bml.read(out, False)
    if [x.payload() for x in back.entries] != [x.payload() for x in arc.entries]:
        raise SystemExit("BML relu différent")
    heap = sum(len(e.payload()) for e in back.entries)
    vram = sum(maps.pvm_texture_bytes(e.texture()) for e in back.entries if e.tex)
    nj = back.entries[0].payload()
    nodes = nj_nodes(nj)
    ntex = sum(len(pvr.read_pvm(e.texture()).textures()) for e in back.entries if e.tex)
    facts = {"names": [e.name for e in back.entries], "nodes": len(nodes), "textures": ntex,
             "colors": [nodes[n][1] if n < len(nodes) else None for n in COLOR_NODES]}
    say(f"modèle : {name} ({len(src)} octets GC) -> {DC_BML} {len(out)} octets, sha1 {hashlib.sha1(out).hexdigest()[:12]}… ; "
        f"tas {heap} (modèle {len(nj)}, motions {heap - len(nj)}), VRAM {vram}" + (f" ; clés {before} -> {after}" if before else ""))
    say(f"  {facts['nodes']} nœuds, {ntex} textures ; premier morceau des nœuds {COLOR_NODES} : {facts['colors']} "
        "(17..23 impair : matériau avec diffuse, couleur écrite ; sinon la classe écrit ailleurs)")
    return out, heap, vram, facts


# ---------------------------------------------------------------------------------------------
# Combat entries, sounds
# ---------------------------------------------------------------------------------------------

def bp_rows(bp):
    """[difficulty][variant] -> 41 words."""
    n = 0x60
    if len(bp) != 4 * n * sum(BP_SIZES):
        raise SystemExit(f"{BP_FILE} : {len(bp)} octets inattendus")
    idx = [int(x, 16) for x in tag("bp213", "bp213.cpp")]
    rows = []
    for d in range(4):
        for i in idx:
            words, base = [], 0
            for size in BP_SIZES:
                words += struct.unpack_from(f"<{size // 4}I", bp, base + (d * n + i) * size)
                base += 4 * n * size
            rows.append(words)
    return rows


def data_source(gc):
    bp = bp_rows((gc / BP_FILE).read_bytes())
    src = ("// Généré par tools/dc/enemy213.py depuis le disque GC : ne pas versionner.\n// @flags -O4\n"
           f"extern \"C\" const unsigned long ext213_bp_table_gc[{sum(map(len, bp))}] = {{\n"
           + "\n".join("    " + ", ".join(f"0x{w:08X}" for w in r) + "," for r in bp) + "\n};\n"
           "extern \"C\" const unsigned long *const ext213_bp_table = ext213_bp_table_gc;\n")
    return src, bp


def se_ids():
    ids = [int(x, 0) for x in tag("se213")]
    if len(ids) != SE_COUNT:
        raise SystemExit(f"sons : {len(ids)} ids @se213, attendu {SE_COUNT}")
    return ids


def se_base():
    """First DC id of the phase (SE_BASE of zoa.h)."""
    return int(re.search(r"#define SE_BASE (0x\w+)", (EXT / "include" / "zoa.h").read_text()).group(1), 16)


def add_sounds(m, gc, say=print, base=None):
    """Adds the seven sounds to the bank of `base` of MLT `m` (mlt.parse), padded up to its entry number."""
    convert_path()
    from convert import mlt, musyx, sebank               # noqa: E402
    base = se_base() if base is None else base
    bank, first = base >> 16, base & 0xFFFF
    if first + SE_COUNT > 0x80:
        raise SystemExit(f"sons : {base:#x} + {SE_COUNT} dépasse l'entrée 0x7F (limite de sdShotPlay)")
    s = m.bank(bank).sosb
    if len(s.entries) > first:
        raise SystemExit(f"banque {bank} : {len(s.entries)} entrées, la phase commence à {first:#x}")
    pad = next(e for e in s.entries if e.chunk is not None)
    while len(s.entries) < first:                        # copies of an entry, no extra sample
        e = mlt.Sosp(bytes(pad.raw))
        e.chunk = pad.chunk
        s.entries.append(e)
    gc = pathlib.Path(gc)
    groups = musyx.read_sound_bin((gc / "sound.bin").read_bytes())
    gt = musyx.GameTables((gc / "PsoV3.dol").read_bytes())
    sset = gt.area_set[SE_AREA]
    if gt.area_set[SE_AREA + 1] != sset:
        raise SystemExit(f"PsoV3.dol : zones GC {SE_AREA} et {SE_AREA + 1} de jeux différents")
    rows = sebank.add_gc_sounds(m, bank, groups, gt, se_ids(), sset, pitch=SE_PITCH)
    if [int(r["dc_id"], 16) for r in rows] != list(range(base, base + SE_COUNT)):
        raise SystemExit(f"sons : ids {[r['dc_id'] for r in rows]}")
    for r in rows:
        say(f"  son GC {r['game_id']:>8} -> MusyX {r['sfx']:4} -> DC {r['dc_id']} ({r['dc_samples']} éch., "
            f"{r['dc_bytes']} octets)")
    say(f"  {len(rows)} sons (jeu GC {sset}), {sum(r['dc_bytes'] for r in rows)} octets de RAM son")
    return rows


def build_data(out, gc, keys, say, sounds=None):
    out.mkdir(parents=True, exist_ok=True)
    bmlb, heap, vram, facts = build_model(gc, keys, say)
    (out / DC_BML).write_bytes(bmlb)
    src, bp = data_source(gc)
    (out / "gc_data213.cpp").write_text(src, encoding="utf-8")
    for k, w in enumerate(bp):
        st = struct.unpack("<7H", struct.pack("<9I", *w[:9])[:14])
        f = struct.unpack("<6f6i", struct.pack("<12I", *w[29:]))
        cone = struct.unpack("<i", struct.pack("<I", w[9 + 3]))[0]
        say(f"combat : difficulté {k // 2} {('Zoa', 'Zele')[k % 2]} ATP {st[0]} EVP {st[2]} PV {st[3]} DFP {st[4]} "
            f"ATA {st[5]} EXP {w[7]} ; marche {f[0]:g}, avance {f[2]:g}, épée {f[3]:g}, recul {f[4]:g}, soutien {f[5]:g} "
            f"(niv. {f[6]}, {f[7]} images), attente {f[8]}, Barta niv. {f[9]}, cône {cone:#x}")
    say("sons : " + ", ".join(f"GC {g:#x} -> DC {se_base() + i:#x}" for i, g in enumerate(se_ids())))
    if sounds:
        convert_path()
        from convert import mlt                          # noqa: E402
        m = mlt.parse(pathlib.Path(sounds).read_bytes())
        add_sounds(m, gc, say)
        data = mlt.build(m)
        (out / "SE_ZOA.MLT").write_bytes(data)
        say(f"  MLT {len(data)} octets, relue à l'identique : {'oui' if mlt.build(mlt.parse(data)) == data else 'NON'}")
    return heap, vram, facts


# ---------------------------------------------------------------------------------------------
# Link and size
# ---------------------------------------------------------------------------------------------

def link(work, data, say):
    """Links the class alone with tools/dc/extension.py and says its size; False if the link or a check fails."""
    work.mkdir(parents=True, exist_ok=True)
    man = EXT / "ext.json"
    if data:
        j = json.loads(man.read_text())
        j["sources"], j["include"] = [str(data / "gc_data213.cpp")], [str(EXT / "core.json")]
        man = work / "ext213.json"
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
        build_data(d, path(a.gc_files), (int(ang, 0), float(pos)), print, a.sounds)
    if a.link:
        ok &= link(path(a.link), path(a.data) if a.data else None, print)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
