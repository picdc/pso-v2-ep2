#!/usr/bin/env python3
"""Episode II enemy on the DC: Dolmolm / Dolmdarl (type 0xDD) in the Spaceship (phase 145,
docs/dc/250-ennemi-ep2-1.md).

Builds, from the two discs, everything that cannot be versioned:
  1. model:   gsl_seabed01.gsl of the GC disc -> bm_ene_abgc01_wola_body.bml (2 NJ, 9 NJM, GVM)
              -> DC BML by pso-v2-ep2/tools/convert (NJ big -> little endian, NJM, GVM CMPR -> PVM
              VQ), added to the CDI as /PSO/ZONE145_DOLM.BML (loaded by name, "zone145_dolm.bml");
  2. movement: entries 0x4E / 0x4F (Dolmolm / Dolmdarl) of BattleParamEntry_lab.dat (GC, offline
              Episode II), four difficulties -> gc_move.cpp (table ext145_move_table) in the work
              directory;
  3. code:    tools/dc/extension.py on a manifest of the work directory that includes
              ext/enemy145/core.json and gc_move.cpp (class, zone 16 tables);
  4. quest:   tools/dc/zone144.py with a second Quest (name zone145, Dolmolm in the Spaceship rooms),
              music patch applied on the DP_ADDRESS.JPN of the extension;
  5. CDI:     tools/dc/cdi_iso.py (DP_ADDRESS.JPN grows, QTOFFTITLELIST_*.REL replaced, quest files and
              the BML added), read back and checked; sha1 written next to the CDI. With --gdi DIR
              (phase 149, docs/254): a GD-ROM image DIR/disc.gdi (tools/dc/gdi_build.py) from the same
              input CDI, read back with the same checks (--out is then optional).
Checks without emulator (printed, and in REPORT.txt of the work directory): the extension report
(link, hooks, stub under qemu-sh4), package and hooks re-read from the CDI, quest re-read
(zone144.check), BML re-read from the CDI (entries, PRS, NJ/NJM chunks, PVM textures decoded to
PNG in the work directory), memory (BML, decompressed sizes, VRAM estimate), free sectors.

Before the build (and alone with --selftest WORK_DIR): ext/enemy145/dolmolm.cpp is compiled with
ext/enemy145/selftest.cpp (stubs of the game functions, 29 cases: loading, creation, AI, phases 10
and 11, appearance, death effect), linked at 0x10001000 and run under qemu-sh4 (user mode).

Usage:
  python3 -I tools/dc/enemy145.py --cdi IN_EP.cdi --gc-files GC_FILES_DIR (--out OUT.cdi | --gdi DIR | both)
      [--work DIR] [--ep2 PSO_V2_EP2_DIR]
  python3 -I tools/dc/enemy145.py --selftest WORK_DIR
GC_FILES_DIR: files of the GC disc (pso-v2-ep2/disc/extract/files). Outputs stay out of the
repository (they contain both games).
"""
import argparse
import hashlib
import importlib.util
import json
import os
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EP2 = os.path.dirname(os.path.dirname(HERE))  # pso-v2-ep2
ROOT = os.path.realpath(os.path.join(EP2, "decomp"))  # pso-v2-decomp (lien decomp/)


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


zone144 = _load("zone144")
cdi_iso = zone144.cdi_iso
gdi_build = zone144.gdi_build

GSL = "gsl_seabed01.gsl"
GC_BML = "bm_ene_abgc01_wola_body.bml"
BML_PATH = "/PSO/ZONE145_DOLM.BML"           # "zone145_dolm.bml" in ext/enemy145/dolmolm.cpp
BP_FILE = "BattleParamEntry_lab.dat"
BP_MOVE = (0x4E, 0x4F)                       # GC movement entries of Dolmolm, Dolmdarl
MODELS = ["abgc01_wola_body.nj", "abgc01l_wola_body.nj"]
MOTIONS = ["atack_l", "atack_r", "damage", "dead", "odori", "wait", "wait2", "wake", "walk"]
QUEST = dict(name="zone145", title="Dolmolm in the Spaceship",
             short="Dolmolm and Dolmdarl\n(Episode II) in the\nSpaceship.",
             long=("Take the warp near the\ntelepipe gate to the\nSpaceship: Dolmolm and\n"
                   "Dolmdarl wait in every\nroom. Then cross the\nTemple. (phase 145 demo)"),
             ship_types=[(0xDD, 0), (0xDD, 0), (0xDD, 1), 0x40, 0x63, 0x60])


def sha1(b):
    return hashlib.sha1(b).hexdigest()


def find_ep2(arg):
    for c in ([arg] if arg else []) + [EP2, os.path.join(ROOT, "..", "pso-v2-ep2"),
                                        os.path.join(ROOT, "..", "..", "pso-v2-ep2")]:
        if c and os.path.isfile(os.path.join(c, "tools", "convert", "cli.py")):
            return os.path.abspath(c)
    raise SystemExit("pso-v2-ep2 introuvable (--ep2) : il faut tools/convert/cli.py")


def convert_tools(ep2):
    sys.path.insert(0, os.path.join(ep2, "tools"))
    import convert.gsl as gsl          # noqa: E402
    import convert.bml as bml          # noqa: E402
    import convert.prs as prs          # noqa: E402
    return gsl, bml, prs


def cli(ep2, *args):
    r = subprocess.run([sys.executable, "-I", os.path.join(ep2, "tools", "convert", "cli.py"), *args],
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"tools/convert/cli.py {args[0]} : {r.stderr.strip()[-800:]}")
    return r.stdout


def gc_move_source(bp):
    """gc_move.cpp: 4 difficulties x 2 variants x 12 words of the GC movement entries."""
    if len(bp) != 0x180 * (0x24 + 0x30 + 0x20 + 0x30):
        raise SystemExit(f"{BP_FILE} : {len(bp)} octets inattendus")
    base = (0x24 + 0x30 + 0x20) * 0x180
    rows, shown = [], []
    for diff in range(4):
        for k in BP_MOVE:
            o = base + (diff * 0x60 + k) * 0x30
            w = struct.unpack_from("<12I", bp, o)          # GC battle files are little endian
            f = struct.unpack_from("<5f", bp, o)
            if not (0.0 < f[0] < 5.0 and 0.0 < f[4] < 100.0 and 0 < w[6] <= 0x4000 and 0 < w[7] < 30):
                raise SystemExit(f"{BP_FILE} : entrée {k:#x} difficulté {diff} inattendue {f} {w[6:8]}")
            rows.append("    " + ", ".join(f"0x{x:08X}" for x in w) + ",")
            shown.append((diff, k, [round(x, 3) for x in f], w[6], w[7]))
    src = ("// Généré par tools/dc/enemy145.py depuis " + BP_FILE + " (disque GC) : ne pas versionner.\n"
           "// Entrées de mouvement 0x4E (Dolmolm) et 0x4F (Dolmdarl), difficultés 0 à 3.\n"
           "// @flags -O4\n"
           "extern \"C\" const unsigned long ext145_gc_move[4 * 2 * 12] = {\n" + "\n".join(rows) + "\n};\n"
           "extern \"C\" const unsigned long *const ext145_move_table = ext145_gc_move;\n")
    return src, shown


def read_bml(bml, prs, data):
    """[(name, decompressed payload, decoded texture or b'')] of a DC BML, with checks."""
    arc = bml.read(data, False)
    out = []
    for e in arc.entries:
        p = e.payload()
        if len(p) != e.dsize:
            raise SystemExit(f"BML : {e.name} : {len(p)} octets décompressés au lieu de {e.dsize}")
        t = e.texture() or b""
        out.append((e.name, p, t))
    return arc, out


def chunks(b):
    out, o = [], 0
    while o + 8 <= len(b):
        tag = b[o:o + 4]
        n = struct.unpack_from("<I", b, o + 4)[0]
        if not tag.isalnum() and tag != b"\0\0\0\0":
            break
        out.append(tag.decode("latin-1"))
        o += 8 + n
    return out


def pvm_textures(t):
    """[(name, width, height, data bytes, format)] of a PVM (VRAM estimate: PVRT payload)."""
    if t[:4] != b"PVMH":
        return []
    hl = struct.unpack_from("<I", t, 4)[0]
    flags, n = struct.unpack_from("<HH", t, 8)
    names, o = [], 12
    for _ in range(n):
        o += 2
        names.append(t[o:o + 28].split(b"\0")[0].decode("latin-1"))
        o += 28
        if flags & 8:
            o += 2
        if flags & 4:
            o += 2
        if flags & 2:
            o += 4
    o = 8 + hl
    out = []
    for name in names:
        while t[o:o + 4] != b"PVRT":
            if t[o:o + 4] == b"GBIX":
                o += 8 + struct.unpack_from("<I", t, o + 4)[0]
            else:
                o += 4
        size = struct.unpack_from("<I", t, o + 4)[0]
        fmt, w, h = t[o + 8], struct.unpack_from("<H", t, o + 12)[0], struct.unpack_from("<H", t, o + 14)[0]
        out.append((name, w, h, size - 8, f"pixel {t[o + 8]:#x}/data {t[o + 9]:#x}"))
        o += 8 + size
    return out


def package_hooks(jpn):
    o = 0x409800
    magic, ver, base, plen, bss, csum, nh, _ = struct.unpack_from("<8I", jpn, o)
    body = jpn[o + 32:o + 32 + 8 * nh + plen]
    ok = magic == 0x584F5350 and ver == 1 and (sum(struct.unpack(f"<{len(body) // 4}I", body)) & 0xFFFFFFFF) == csum
    hooks = [struct.unpack_from("<II", jpn, o + 32 + 8 * i) for i in range(nh)]
    return ok, base, plen, bss, hooks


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
selftest_buf:\t.zero\t1024
"""


def selftest(work):
    """dolmolm.cpp + selftest.cpp under qemu-sh4: [(case, ok)] or None if qemu-sh4 is missing."""
    import pathlib
    import shutil
    qemu = shutil.which("qemu-sh4")
    if not qemu:
        return None
    ext = _load("extension")
    mwc = ext.load_module("make_patch").load_mwc()
    d = pathlib.Path(work) / "selftest"
    d.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("EXT_TMP", str(d))
    objs, glob, undef = [], set(), set()
    for i, name in enumerate(("dolmolm.cpp", "selftest.cpp")):
        src = pathlib.Path(EP2) / "ext" / "enemy145" / name
        tmp = d / f"src{i}"
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir()
        mwc.compile_source(src, [], str(tmp))
        t, g, u = ext.object_to_asm((tmp / "out.o").read_bytes(), f"t{i}")
        (d / f"s{i}.s").write_text(t)
        ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(d / f"s{i}.o"), str(d / f"s{i}.s")])
        objs.append(str(d / f"s{i}.o"))
        glob |= set(g)
        undef |= u
    (d / "start.s").write_text(SELFTEST_START)
    ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(d / "start.o"), str(d / "start.s")])
    stubs = sorted(undef - glob)
    import csv
    funcs = {int(r["address"], 16): r["name"] for r in csv.DictReader(open(os.path.join(ROOT, "symbols", "functions.csv")))}
    allowed = {"_" + n for n in funcs.values()} | {n for n, v in ext.at_syms(
        (pathlib.Path(EP2) / "ext" / "enemy145" / "dolmolm.cpp").read_text()).items() if v in funcs}
    if set(stubs) - allowed:
        return f"symboles sans bouchon qui ne sont pas des fonctions du jeu : {sorted(set(stubs) - allowed)}"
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
    r = subprocess.run([qemu, str(d / "t.exe")], capture_output=True, timeout=60)
    if r.returncode or len(r.stdout) % 4:
        return r.stderr.decode("latin-1").strip()[-300:] or f"code {r.returncode}"
    words = struct.unpack(f"<{len(r.stdout) // 4}I", r.stdout)
    return [(w >> 1, bool(w & 1)) for w in words], len(stubs)


def report_selftest(say, st):
    if st is None:
        say("essai sous qemu-sh4 : non fait (qemu-sh4 absent)")
        return True
    if not isinstance(st, tuple):
        say(f"essai sous qemu-sh4 : ÉCHEC (exécution : {st})")
        return False
    cases, nstubs = st
    bad = [c for c, ok in cases if not ok]
    say(f"essai sous qemu-sh4 (dolmolm.cpp + selftest.cpp, {nstubs} fonctions du jeu sans effet) : "
        f"{len(cases) - len(bad)}/{len(cases)} cas OK" + (f", en échec : {bad}" if bad else ""))
    return not bad and len(cases) == 29


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cdi", help="CDI de l'Enhancement Pack (lu seulement)")
    ap.add_argument("--gc-files", help="fichiers du disque GC (gsl_seabed01.gsl, BattleParamEntry_lab.dat)")
    ap.add_argument("--out")
    ap.add_argument("--gdi", metavar="DIR", help="phase 149: GD-ROM image DIR/disc.gdi (tools/dc/gdi_build.py)")
    ap.add_argument("--selftest", metavar="WORK_DIR", help="essai sous qemu-sh4 seulement")
    ap.add_argument("--work")
    ap.add_argument("--ep2")
    ap.add_argument("--rom", default=os.path.join(ROOT, "build", "baserom.bin"))
    a = ap.parse_args()
    if a.selftest:
        return 0 if report_selftest(print, selftest(os.path.abspath(a.selftest))) else 1
    if not (a.cdi and a.gc_files and (a.out or a.gdi)):
        ap.error("--cdi, --gc-files et --out (ou --gdi) sont nécessaires (ou --selftest)")
    out = os.path.abspath(os.path.expanduser(a.out)) if a.out else None
    gdi = os.path.abspath(os.path.expanduser(a.gdi)) if a.gdi else None
    work = os.path.abspath(os.path.expanduser(a.work or os.path.join(os.path.dirname(out or gdi), "enemy145-work")))
    for p in [x for x in (out, gdi, work) if x]:
        if (p + os.sep).startswith(EP2 + os.sep) or (p + os.sep).startswith(ROOT + os.sep):
            raise SystemExit(f"{p} : les sorties contiennent les jeux, les garder hors du dépôt")
    os.makedirs(work, exist_ok=True)
    ep2 = find_ep2(a.ep2)
    gsl, bml, prs = convert_tools(ep2)
    gcdir = os.path.expanduser(a.gc_files)
    rep = []

    def say(s=""):
        print(s)
        rep.append(s)

    st = selftest(work)
    if not report_selftest(say, st):
        raise SystemExit("essai sous qemu-sh4 en échec")

    # 1. model
    gsl_data = open(os.path.join(gcdir, GSL), "rb").read()
    ent = [e for e in gsl.read(gsl_data) if e.name == GC_BML]
    if len(ent) != 1:
        raise SystemExit(f"{GSL} : {GC_BML} absent")
    gc_bml = ent[0].payload()
    open(os.path.join(work, GC_BML), "wb").write(gc_bml)
    dc_bml_path = os.path.join(work, "ZONE145_DOLM.BML")
    say("modèle : " + cli(ep2, "conv", os.path.join(work, GC_BML), dc_bml_path,
                          "--log", os.path.join(work, "conv-log.json")).strip())
    dc_bml = open(dc_bml_path, "rb").read()
    arc, entries = read_bml(bml, prs, dc_bml)
    names = [n for n, _, _ in entries]
    want = MODELS + [f"{m}_abgc01_wola_body.njm" for m in MOTIONS]
    if names != want:
        raise SystemExit(f"BML : entrées {names}, attendu {want} (ordre du descripteur de dolmolm.cpp)")
    say(f"BML DC : {len(dc_bml)} octets ({(len(dc_bml) + 2047) // 2048} secteurs), {len(names)} entrées "
        f"dans l'ordre du descripteur (2 modèles, 9 motions), sha1 {sha1(dc_bml)}")

    # 2. movement
    bp = open(os.path.join(gcdir, BP_FILE), "rb").read()
    src, shown = gc_move_source(bp)
    open(os.path.join(work, "gc_move.cpp"), "w").write(src)
    for diff, k, f, ang, hold in shown:
        say(f"mouvement GC {k:#x} difficulté {diff} : pas {f[0]}/{f[2]}, vitesse {f[1]}/{f[3]}, "
            f"rayon de danse {f[4]}, angle {ang:#x}, retenue {hold} s")

    # 3. extension
    core = os.path.join(EP2, "ext", "enemy145", "core.json")
    top = json.load(open(core))
    man = {"name": "enemy145-gc", "comment": "généré par tools/dc/enemy145.py",
           "base": top["base"], "limit": top["limit"], "stub_at": top["stub_at"],
           "sources": ["gc_move.cpp"], "include": [core]}
    json.dump(man, open(os.path.join(work, "ext.json"), "w"), indent=1, ensure_ascii=False)
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "extension.py"), os.path.join(work, "ext.json"),
                        "--out", os.path.join(work, "ext")], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("extension.py : " + (r.stdout + r.stderr)[-2000:])
    for line in r.stdout.splitlines():
        if line.startswith(("source", "lien", "branchement", "paquet", "DP_ADDRESS", "- talon sous", "- mémoire",
                            "- mot 8C2F", "- paquet relu", "- exécutable")):
            say("extension : " + line)
    ext_jpn = open(os.path.join(work, "ext", "DP_ADDRESS.JPN"), "rb").read()
    emap = {l.split()[1]: int(l.split()[0], 16) for l in open(os.path.join(work, "ext", "ext.map"))
            if "(jeu)" not in l}

    # 4. quest
    rom = open(a.rom, "rb").read()
    iso = cdi_iso.CdiIso(os.path.expanduser(a.cdi))
    q = zone144.Quest(**QUEST)
    add, repl, info = zone144.generate(iso, rom, True, q)
    zone144.report(info, add)
    jpn = zone144.patch_music(ext_jpn, rom)
    repl["DP_ADDRESS.JPN"] = jpn
    add[BML_PATH] = dc_bml
    nd = sum(1 for e in info["floors"][zone144.FLOOR_SHIP]["enemies"] if struct.unpack_from("<H", e)[0] == 0xDD)
    say(f"quête : {q.name}, étage 0x10 : {nd} Dolmolm/Dolmdarl (type 0xDD) sur "
        f"{len(info['floors'][zone144.FLOOR_SHIP]['enemies'])} ennemis")

    # 5. CDI and/or GDI
    ok = True
    for kind, target in [x for x in (("CDI", out), ("GDI", gdi)) if x[1]]:
        ok &= write_and_check(kind, target, iso, os.path.expanduser(a.cdi), repl, add, ext_jpn, emap, dc_bml,
                              bml, prs, ep2, work, q, rom, say)
    say("contrôle :" + (" OK" if ok else " ÉCHEC"))
    open(os.path.join(work, "REPORT.txt"), "w").write("\n".join(rep) + "\n")
    return 0 if ok else 1


def write_and_check(kind, out, iso, src, repl, add, ext_jpn, emap, dc_bml, bml, prs, ep2, work, q, rom, say):
    """Write the CDI (tools/dc/cdi_iso.py) or the GDI (tools/dc/gdi_build.py, from the input CDI) and read it back."""
    if kind == "CDI":
        summary, written, moved = cdi_iso.write(iso, out, repl, add)
        for s in summary:
            say("CDI : " + s)
        ok = cdi_iso.verify(out, dict(repl, **moved, **add), written)
        digest = cdi_iso.sha1(out)
        open(out + ".sha1", "w").write(f"{digest}  {os.path.basename(out)}\n")
        say(f"CDI : {out}, sha1 {digest}, relecture {'OK' if ok else 'ÉCHEC'}")
        back = cdi_iso.CdiIso(out)
        ref = ext_jpn
    else:
        res = gdi_build.build(cdi_iso.CdiIso(src), out, repl, add, say=say)
        ok = gdi_build.check(res["gdi"], None, res["expected"], say=lambda s="": say("GDI : " + s))
        out = res["gdi"]
        back = gdi_build.GdiIso(out)
        ref = gdi_build.gd_fix_file("/DP_ADDRESS.JPN", ext_jpn)[0]      # + the GD-ROM word gdg_fs_pvd

    # checks on the written image
    say("")
    say(f"contrôles sur le {kind} écrit :")
    bj = back.read_file("DP_ADDRESS.JPN")
    words = [i for i in range(0, min(len(bj), len(ref)), 4) if bj[i:i + 4] != ref[i:i + 4]]
    say(f"- DP_ADDRESS.JPN : {len(bj)} octets ; écarts avec celui de l'extension : "
        + ", ".join(f"{zone144.LOAD + i:08X}" for i in words) + " (mots de la musique)")
    pk_ok, base, plen, bss, hooks = package_hooks(bj)
    targets = {emap.get("_ext145_create_ship"), emap.get("_ext145_assets_ship")}
    say(f"- paquet relu : {'valide' if pk_ok else 'INVALIDE'}, {base:08X} + {plen} (+ bss {bss}) ; branchements "
        + ", ".join(f"{x:08X} -> {v:08X}" for x, v in hooks))
    ok &= pk_ok and words == [m - zone144.LOAD for m, _, _ in zone144.MUSIC] and {v for _, v in hooks} == targets
    b2 = back.read_file(BML_PATH.lstrip("/"))
    ok &= b2 == dc_bml
    _, ents = read_bml(bml, prs, b2)
    tot = vram = 0
    pngdir = os.path.join(work, "png")
    for name, p, t in ents:
        tot += len(p)
        c = chunks(p)
        expect = ["NJTL", "POF0", "NJCM", "POF0"] if name.endswith(".nj") else ["NMDM", "POF0"]
        good = c[:len(expect)] == expect
        ok &= good
        line = f"- {name} : {len(p)} octets, {'+'.join(c)}" + ("" if good else " INATTENDU")
        if t:
            tex = pvm_textures(t)
            vram += sum(x[3] for x in tex)
            line += " ; PVM " + ", ".join(f"{n} {w}x{h} {sz} o ({fm})" for n, w, h, sz, fm in tex)
            tp = os.path.join(work, name + ".pvm")
            open(tp, "wb").write(t)
            line += " ; PNG : " + ", ".join(os.path.basename(x.split()[0]) for x in
                                            cli(ep2, "tex2png", tp, pngdir).splitlines())
        say(line)
    say(f"- mémoire : BML {len(dc_bml)} octets sur le disque ; modèles + motions décompressés {tot} octets "
        f"(tas malloc9, pendant la zone 16) ; VRAM estimée {vram} octets (textures des 2 modèles)")
    say("- quête relue (zone144.check) :")
    ok &= zone144.check(out, rom, None, q)
    first, last = back.free_tail()
    say(f"- secteurs libres restants en fin de piste : {last - first + 1} ({first}..{last})")
    return ok


if __name__ == "__main__":
    sys.exit(main())
