#!/usr/bin/env python3
"""Online progression also counts offline (phase 155, docs/dc/257-progression-1.md).

What it builds: the extension ext/progress155 (tools/dc/extension.py), whose single hook replaces entry 0x75
of the subcommand table (word 8C2F91F0, 8C1A75E4 sub6x75_handler -> ext155_sub6x75). Online, every quest
flag set goes through that handler; the extension calls it, then, for a set made by this client
(dispatching_local_subcommand), copies the progression flags (bosses, areas, Dark Falz) into the saved character (char_file_part2 + 0x44) for the game's difficulty, with their offline
equivalent (0x17 -> 0x18, 0x20 -> 0x21, 0x2A -> 0x30).

Steps of `build`:
  1. checks on the original image (decomp/build/baserom.bin): the table word, the bytes of the functions the
     reasoning relies on (they must match their proofs: done by the decompilation, here only their first words
     and the literals that matter are re-read);
  2. selftest: ext/progress155/progress155.cpp + selftest.cpp under qemu-sh4 (user mode, 15 cases);
  3. tools/dc/extension.py ext/progress155/ext.json --cdi IN --gdi DIR (link, hook, stub under qemu-sh4,
     GD-ROM image read back);
  4. package re-read from the GDI: hook word and payload.

Usage:
  python3 -I tools/dc/progress155.py build --cdi IN_EP.cdi --gdi DIR [--work DIR]
  python3 -I tools/dc/progress155.py --selftest WORK_DIR
Outputs stay out of the repository.
"""
import argparse
import hashlib
import importlib.util
import os
import pathlib
import shutil
import struct
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parent.parent
ROOT = (EP2 / "decomp").resolve()
EXT = EP2 / "ext" / "progress155"
NCASES = 15

HOOK_AT, HOOK_OLD = 0x8C2F91F0, 0x8C1A75E4

# Facts the hook relies on, re-read in the original image (address -> expected u32, what).
IMAGE_FACTS = [
    (0x8C2F91EC, 0x00070075, "table des sous-commandes : clé 0x75, drapeaux 7"),
    (0x8C2F91F0, 0x8C1A75E4, "table des sous-commandes : gestionnaire 6x75 = sub6x75_handler"),
]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def u32(rom, a):
    return struct.unpack_from("<I", rom, a - 0x8C000000)[0]


def image_checks(say):
    rom = (ROOT / "build" / "baserom.bin").read_bytes()
    ok = True
    for a, want, what in IMAGE_FACTS:
        got = u32(rom, a)
        good = got == want
        ok &= good
        say(f"- image {a:08X} = {got:08X} ({what}) : {'OK' if good else f'ATTENDU {want:08X}'}")
    # The functions whose behaviour explains the separation (docs/dc/257 §1): proved byte for byte by
    # decomp/tests/mwshc/units/quest.cpp; here the call that makes the online save skip the flags.
    # quest_flags_save_to_char_file (8C177E6C) starts by calling get_current_sequence and comparing to 16.
    seq_lit = [u32(rom, a) for a in range(0x8C177EA4, 0x8C177EC0, 4)]
    has = 0x8C01C25C in seq_lit
    ok &= has
    say(f"- 8C177E6C quest_flags_save_to_char_file : littéral 8C01C25C get_current_sequence "
        f"{'présent' if has else 'ABSENT'} (pool 8C177EA4..8C177EC0 ; sortie en séquence 16, preuve tests/mwshc/units/quest.cpp)")
    return ok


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


def selftest(work, ext_dir=None, names=("progress155.cpp", "selftest.cpp")):
    """progress155.cpp + selftest.cpp under qemu-sh4: ([(case, ok)], stubs) ; None without qemu-sh4 ;
    a string on error. ext_dir, names : another extension and its two files (phase 483, tools/dc/progress483.py)."""
    qemu = shutil.which("qemu-sh4")
    if not qemu:
        return None
    ext = _load("extension")
    mwc = ext.load_module("make_patch").load_mwc()
    d = pathlib.Path(work) / "selftest"
    d.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("EXT_TMP", str(d))
    objs, glob, undef = [], set(), set()
    src_dir = pathlib.Path(ext_dir) if ext_dir else EXT
    for i, name in enumerate(names):
        tmp = d / f"src{i}"
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir()
        mwc.compile_source(src_dir / name, [], str(tmp))
        t, g, u = ext.object_to_asm((tmp / "out.o").read_bytes(), f"t{i}")
        (d / f"s{i}.s").write_text(t)
        ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(d / f"s{i}.o"), str(d / f"s{i}.s")])
        objs.append(str(d / f"s{i}.o"))
        glob |= set(g)
        undef |= u
    (d / "start.s").write_text(SELFTEST_START)
    ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(d / "start.o"), str(d / "start.s")])
    stubs = sorted(undef - glob)
    if stubs:
        return f"symboles non définis par selftest.cpp : {stubs}"
    ld = ["ENTRY(_start)", "SECTIONS {", " .all 0x10001000 : { *start.o(.text) *(.text.*) *(.rodata.*) *(.data.*)"
          " *(.bss.*) . = ALIGN(4); }", "}"]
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
    return [(w >> 1, bool(w & 1)) for w in words]


def report_selftest(say, st):
    if st is None:
        say("essai sous qemu-sh4 : non fait (qemu-sh4 absent)")
        return False
    if not isinstance(st, list):
        say(f"essai sous qemu-sh4 : ÉCHEC ({st})")
        return False
    bad = [c for c, ok in st if not ok]
    say(f"essai sous qemu-sh4 (progress155.cpp + selftest.cpp, aucune fonction du jeu) : "
        f"{len(st) - len(bad)}/{len(st)} cas OK" + (f", en échec : {bad}" if bad else ""))
    return not bad and len(st) == NCASES


def package_hooks(jpn):
    o = 0x409800
    magic, ver, base, plen, bss, csum, nh, _ = struct.unpack_from("<8I", jpn, o)
    body = jpn[o + 32:o + 32 + 8 * nh + plen]
    ok = magic == 0x584F5350 and ver == 1 and (sum(struct.unpack(f"<{len(body) // 4}I", body)) & 0xFFFFFFFF) == csum
    hooks = [struct.unpack_from("<II", jpn, o + 32 + 8 * i) for i in range(nh)]
    return ok, base, plen, hooks


def sha1(p):
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def build(a):
    work = pathlib.Path(a.work or (pathlib.Path(a.gdi).resolve().parent / "progress155-work")).resolve()
    work.mkdir(parents=True, exist_ok=True)
    rep = []

    def say(s=""):
        print(s)
        rep.append(s)

    say("1. image d'origine :")
    if not image_checks(say):
        raise SystemExit("image : contrôle en échec")
    say("2. essai du code :")
    if not report_selftest(say, selftest(work)):
        raise SystemExit("essai sous qemu-sh4 en échec")
    say("3. extension et GDI (tools/dc/extension.py) :")
    gdi = pathlib.Path(a.gdi).resolve()
    cmd = [sys.executable, "-I", str(HERE / "extension.py"), str(EXT / "ext.json"), "--out", str(work / "ext"),
           "--cdi", os.path.expanduser(a.cdi), "--gdi", str(gdi)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    for line in r.stdout.splitlines():
        say("   " + line)
    if r.returncode:
        say(r.stderr[-2000:])
        raise SystemExit("extension.py en échec")
    say("4. relecture du GDI :")
    gb = _load("gdi_build")
    jpn = gb.GdiIso(str(gdi / "disc.gdi")).read_file("DP_ADDRESS.JPN")
    ok, base, plen, hooks = package_hooks(jpn)
    ext_map = (work / "ext" / "ext.map").read_text()
    target = None
    for line in ext_map.splitlines():
        if line.strip().endswith("_ext155_sub6x75"):
            target = int(line.split()[0], 16)
    good = ok and hooks == [(HOOK_AT, target)] and target is not None
    say(f"- paquet {'valide' if ok else 'INVALIDE'}, charge {base:08X} + {plen} octets, branchements "
        + ", ".join(f"{x:08X} -> {y:08X}" for x, y in hooks)
        + f" ; attendu {HOOK_AT:08X} -> {target or 0:08X} (_ext155_sub6x75) : {'OK' if good else 'ÉCHEC'}")
    if not good:
        raise SystemExit("relecture du GDI en échec")
    t3 = gdi / "track03.bin"
    s = sha1(t3)
    say(f"- {gdi / 'disc.gdi'} ; track03.bin sha1 {s}")
    with open(gdi / "SHA1SUMS", "w") as f:
        for p in sorted(gdi.iterdir()):
            if p.name != "SHA1SUMS" and p.is_file():
                f.write(f"{sha1(p)}  {p.name}\n")
    (work / "REPORT.txt").write_text("\n".join(rep) + "\n")
    say(f"rapport : {work / 'REPORT.txt'}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", choices=["build"])
    ap.add_argument("--cdi", help="CDI de l'Enhancement Pack (lu seulement)")
    ap.add_argument("--gdi", metavar="DIR", help="dossier de sortie du GDI (disc.gdi, pistes, SHA1SUMS)")
    ap.add_argument("--work")
    ap.add_argument("--selftest", metavar="WORK_DIR", help="essai sous qemu-sh4 seulement")
    a = ap.parse_args()
    if a.selftest:
        return 0 if report_selftest(print, selftest(os.path.abspath(a.selftest))) else 1
    if a.cmd != "build" or not (a.cdi and a.gdi):
        ap.error("build --cdi IN.cdi --gdi DIR (ou --selftest WORK_DIR)")
    return build(a)


if __name__ == "__main__":
    sys.exit(main())
