#!/usr/bin/env python3
"""Demo zone 0x12, the 19th zone (phase 148, docs/dc/253-zones-19-1.md).

Zone 0x12 is a copy of zone 0x11 (VERSUS2, the Temple, map map_vs02_02): every table indexed by the
zone is moved into the extension with a 19th entry equal to entry 0x11 (tools/dc/relocate.py,
ext/zones148/zones.json), and the code bounds that stop at 0x11 are moved to 0x12. Floors stay at
18, as on the GameCube: a quest maps a floor to a zone. The offline quest "zone148" (the phase 144
generator, tools/dc/zone144.py) designates floor 0x11 -> zone 0x12 by qop F80D map_designate_ex
(8C150438, recompiled in ext/zones148/ext.json: zones up to 0x12, quest_floor_maps_active = 2).

Steps of `build`:
  1. tools/dc/relocate.py build ext/zones148/zones.json (extension linked, references and bounds read back);
  2. qemu-sh4: the RAM left by the stub (image + hooks + extension) runs the zone functions for zones
     0..0x13, against the relink A without extension (zones 0..0x11 identical, zone 0x12 = zone 0x11),
     and the designation through the detoured 8C150438 / 8C1738E4;
  3. quest zone148 (zone144.generate, designate_ex floor 0x11 -> zone 0x12), music words, CDI written
     with tools/dc/cdi_iso.py, read back: package and hooks, quest (zone144.check), files of the base CDI.
     With --gdi DIR (phase 149, docs/254): a GD-ROM image DIR/disc.gdi (tools/dc/gdi_build.py) from the same
     input CDI, read back with the same checks (--out is then optional).

Usage:
  python3 -I tools/dc/zone148.py build --cdi IN.cdi (--out OUT.cdi | --gdi DIR | both) [--work DIR]
  python3 -I tools/dc/zone148.py selftest --work DIR          (steps 1 and 2 only)
Outputs contain the game: keep them out of the repository.
"""
import argparse
import importlib.util
import os
import pathlib
import shutil
import struct
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]                                     # pso-v2-ep2
ROOT = (EP2 / "decomp").resolve()                         # pso-v2-decomp (lien decomp/)
LOAD = 0x8C010000
MANIFEST = EP2 / "ext" / "zones148" / "zones.json"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


relocate = _load("relocate")
zone144 = _load("zone144")
cdi_iso = _load("cdi_iso")
gdi_build = zone144.gdi_build

NEW_ZONE = 0x12
FLOOR = 0x11                     # the Temple floor of the phase 144 quest, now in zone 0x12
QUEST = dict(name="zone148", title="Temple of zone 0x12",
             short="Episode I enemies in the\nSpaceship and in zone 0x12,\na copy of the Temple.",
             long=("Take the warp near the\ntelepipe gate to the\nSpaceship, then reach the\n"
                   "Temple of the new zone\n0x12 (19th zone) and its\nfar end."),
             designate_ex=[(0, 0, 0), (zone144.FLOOR_SHIP, zone144.FLOOR_SHIP, zone144.MAP_SHIP[1]),
                           (FLOOR, NEW_ZONE, zone144.MAP_TEMPLE[1])])

# globals used by the qemu test
CURRENT_FLOOR = 0x8C45C904
MAPS_ACTIVE = 0x8C527F44
QUEST_FLOOR_MAPS = 0x8C4F2450    # {zone, variant 1, variant 2} x 18
FUNCS = [  # (name, address, arguments) : leaf functions that read the zone
    ("get_current_map_area", 0x8C032B10, ()),
    ("area_get_direct_compile_buffer_size", 0x8C032AF0, ()),
    ("map_variations_get_pairs(z)", 0x8C1A9F28, ("z",)),
    ("area_allows_item_drops(z)", 0x8C164104, ("z",)),
    ("remap_enemy_effect_se(0x30001)", 0x8C259BC8, (0x30001,)),
    ("remap_enemy_se_id(0x30005, 0)", 0x8C259B68, (0x30005, 0)),
]
ZONES = range(0, 0x14)


class Harness:
    """SH-4 code at 0x10000000: stores, calls, results written to stdout (write, exit)."""

    def __init__(self):
        self.lines = ["\t.text", "\t.global _start", "_start:", "\tmov\t#0,r0", "\tlds\tr0,fpscr",
                      "\tmov.l\t9f,r14", "\tbra\t8f", "\tnop", "\t.balign 4", "9:\t.long\tresults", "8:"]
        self.n = 0

    def li(self, reg, val):
        self.lines += [f"\tmov.l\t1f,{reg}", "\tbra\t2f", "\tnop", "\t.balign 4", f"1:\t.long\t{val & 0xFFFFFFFF:#x}", "2:"]

    def store(self, addr, val):
        self.li("r1", addr)
        self.li("r2", val)
        self.lines.append("\tmov.l\tr2,@r1")

    def load(self, addr):
        self.li("r1", addr)
        self.lines += ["\tmov.l\t@r1,r0", "\tmov.l\tr0,@r14", "\tadd\t#4,r14"]
        self.n += 1

    def call(self, addr, args=()):
        for i, v in enumerate(args[:4]):
            self.li(f"r{4 + i}", v)
        extra = list(args[4:])
        for v in reversed(extra):
            self.li("r1", v)
            self.lines.append("\tmov.l\tr1,@-r15")
        self.li("r0", addr)
        self.lines += ["\tjsr\t@r0", "\tnop"]
        if extra:
            self.lines.append(f"\tadd\t#{4 * len(extra)},r15")
        self.lines += ["\tmov.l\tr0,@r14", "\tadd\t#4,r14"]
        self.n += 1

    def text(self):
        return "\n".join(self.lines + [
            "\tmov\t#4,r3", "\tmov\t#1,r4", "\tmov.l\t3f,r5", "\tmov.l\t4f,r6", "\ttrapa\t#0x13",
            "\tmov\t#1,r3", "\tmov\t#0,r4", "\ttrapa\t#0x11", "\t.balign 4",
            "3:\t.long\tresults", f"4:\t.long\t{4 * self.n}",
            "\t.section .bss", "\t.balign 4", f"results:\t.zero\t{4 * self.n + 4}", ""])


def sweep(h):
    """For each zone z: floor 0x11 mapped to z (quest_floor_maps_active = 1), then the leaf functions."""
    for z in ZONES:
        h.store(QUEST_FLOOR_MAPS + FLOOR * 12, z)
        h.store(MAPS_ACTIVE, 1)
        h.store(CURRENT_FLOOR, FLOOR)
        for _n, a, args in FUNCS:
            h.call(a, tuple(z if x == "z" else x for x in args))


def designate(h):
    """Through the detoured addresses: map_designate_ex(type 0, floor 0x11, zone 0x12, var 2, 0)."""
    m = QUEST_FLOOR_MAPS + FLOOR * 12
    h.store(MAPS_ACTIVE, 0)
    for k in range(3):
        h.store(m + 4 * k, 0x77)
    h.call(0x8C150438, (0, FLOOR, 0x13, 2, 0))     # zone 0x13 refused
    h.load(m)
    h.load(MAPS_ACTIVE)
    h.call(0x8C150438, (0, FLOOR, NEW_ZONE, 2, 0))
    for k in range(3):
        h.load(m + 4 * k)
    h.load(MAPS_ACTIVE)
    h.store(CURRENT_FLOOR, FLOOR)
    h.call(0x8C032B10)                              # get_current_map_area
    h.call(0x8C1738E4)                              # quest_floor_handlers_reset: mode 2 cleared
    h.load(MAPS_ACTIVE)
    h.store(MAPS_ACTIVE, 1)
    h.call(0x8C1738E4)                              # mode 1 (challenge) kept
    h.load(MAPS_ACTIVE)
    h.call(0x8C150438, (0, FLOOR, NEW_ZONE, 2, 0))  # active already 1: stays 1
    h.load(MAPS_ACTIVE)


DESIGNATE_WANT = [None, 0x77, 0, None, 0x12, 2, 0, 2, 0x12, None, 0, None, 1, None, 1]   # None: r0 of a void call


def run_qemu(work, ram, with_designate):
    qemu = shutil.which("qemu-sh4")
    if not qemu:
        return None
    work.mkdir(parents=True, exist_ok=True)
    h = Harness()
    sweep(h)
    if with_designate:
        designate(h)
    (work / "h.s").write_text(h.text())
    subprocess.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(work / "h.o"), str(work / "h.s")], check=True)
    subprocess.run(["sh-elf-ld", "-EL", "-e", "_start", "-Ttext", "0x10000000", "-Tbss", "0x10100000", "-o", str(work / "h.elf"),
                    str(work / "h.o")], check=True)
    subprocess.run(["sh-elf-objcopy", "-O", "binary", "-j", ".text", str(work / "h.elf"), str(work / "h.bin")], check=True)
    code = (work / "h.bin").read_bytes()
    # ELF with three segments: harness, results, RAM 8C010000..8D000000 (image, hooks, extension, bss at 0)
    segs = [(0x10000000, code, len(code), 5), (0x10100000, b"", 4 * h.n + 4, 6),
            (LOAD, ram, 0x8D000000 - LOAD, 7)]
    off = 0x1000
    ph, body = b"", b""
    for va, data, memsz, fl in segs:
        ph += struct.pack("<8I", 1, off + len(body), va, va, len(data), memsz, fl, 0x1000)
        body += data + bytes(-len(data) % 0x1000)
    eh = struct.pack("<16sHHIIIIIHHHHHH", b"\x7fELF\x01\x01\x01" + bytes(9), 2, 42, 1, 0x10000000, 52, 0, 0,
                     52, 32, len(segs), 40, 0, 0)
    exe = work / "t.exe"
    exe.write_bytes((eh + ph).ljust(off, b"\0") + body)
    exe.chmod(0o755)
    r = subprocess.run([qemu, str(exe)], capture_output=True, timeout=60)
    exe.unlink()
    if r.returncode or len(r.stdout) != 4 * h.n:
        raise SystemExit(f"qemu-sh4 : code {r.returncode}, {len(r.stdout)} octets ({4 * h.n} attendus) {r.stderr[-300:]}")
    return list(struct.unpack(f"<{h.n}I", r.stdout))


def selftest(work, reloc, say=print):
    """qemu-sh4 on the RAM after the stub, against the relink A."""
    exe = (reloc / "ext" / "exe.bin").read_bytes()
    pk = (reloc / "ext" / "package.bin").read_bytes()
    _m, _v, base, size, _bss, _c, n, _z = struct.unpack_from("<8I", pk, 0)
    ram = bytearray(exe)
    for a, v in struct.iter_unpack("<II", pk[32:32 + 8 * n]):
        struct.pack_into("<I", ram, a - LOAD, v)
    ram = bytes(ram).ljust(base - LOAD, b"\0") + pk[32 + 8 * n:32 + 8 * n + size]
    orig = (ROOT / "build" / "disc" / "dp_address.dec").read_bytes()
    new_r = run_qemu(work / "qemu-new", ram, True)
    if new_r is None:
        say("qemu-sh4 absent : essai sauté")
        return None
    old_r = run_qemu(work / "qemu-old", orig, False)
    k = len(FUNCS)
    tab = lambda r, z: r[z * k:(z + 1) * k]
    ok = True
    same18 = all(tab(new_r, z) == tab(old_r, z) for z in range(0x12))
    ok &= same18
    say(f"- qemu-sh4, zones 0..0x11 : {k} fonctions de zone, résultats identiques au relink A sans extension : "
        f"{'oui' if same18 else 'NON'}")
    for i, (nm, _a, _x) in enumerate(FUNCS):
        n11, n12, n13, o12 = tab(new_r, 0x11)[i], tab(new_r, 0x12)[i], tab(new_r, 0x13)[i], tab(old_r, 0x12)[i]
        want = 0x12 if i == 0 else n11
        good = n12 == want
        if i == 2:
            good &= n13 == 0 and o12 == 0
        if i == 3:
            good &= n13 == 0 and o12 == 0 and n12 == 1
        ok &= good
        say(f"  {nm:38} zone 0x11 {n11:#x} ; zone 0x12 {n12:#x} (sans extension {o12:#x}) ; zone 0x13 {n13:#x}"
            + ("" if good else "  ÉCHEC"))
    d = new_r[len(ZONES) * k:]
    good = all(w is None or w == g for w, g in zip(DESIGNATE_WANT, d)) and len(d) == len(DESIGNATE_WANT)
    ok &= good
    say(f"- qemu-sh4, 8C150438 détourné : zone 0x13 refusée (entrée {d[1]:#x}, mode {d[2]}) ; zone 0x12 -> "
        f"quest_floor_maps[0x11] = {{{d[4]:#x}, {d[5]}, {d[6]}}}, mode {d[7]}, get_current_map_area {d[8]:#x} ; "
        f"8C1738E4 détourné : mode 2 -> {d[10]}, mode 1 -> {d[12]} ; désignation en mode 1 -> {d[14]} : "
        + ("OK" if good else "ÉCHEC"))
    return ok


def package_hooks(jpn):
    o = 0x409800
    magic, ver, base, plen, bss, csum, nh, _ = struct.unpack_from("<8I", jpn, o)
    body = jpn[o + 32:o + 32 + 8 * nh + plen]
    ok = magic == 0x584F5350 and ver == 1 and (sum(struct.unpack(f"<{len(body) // 4}I", body)) & 0xFFFFFFFF) == csum
    return ok, base, plen, bss, dict(struct.iter_unpack("<II", jpn[o + 32:o + 32 + 8 * nh])), jpn[o + 32 + 8 * nh:o + 32 + 8 * nh + plen]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "selftest"])
    ap.add_argument("--cdi")
    ap.add_argument("--out")
    ap.add_argument("--gdi", metavar="DIR", help="phase 149: GD-ROM image DIR/disc.gdi (tools/dc/gdi_build.py)")
    ap.add_argument("--work")
    ap.add_argument("--rom", default=str(ROOT / "build" / "baserom.bin"))
    a = ap.parse_args()
    if a.cmd == "build" and not (a.cdi and (a.out or a.gdi)):
        ap.error("build : --cdi et --out (ou --gdi) sont nécessaires")
    out = pathlib.Path(os.path.expanduser(a.out)).resolve() if a.out else None
    gdi = pathlib.Path(os.path.expanduser(a.gdi)).resolve() if a.gdi else None
    first = out or gdi
    work = pathlib.Path(os.path.expanduser(a.work)).resolve() if a.work else (first.parent / "zone148-work" if first else None)
    if not work:
        ap.error("--work nécessaire")
    for p in (out, gdi, work):
        if p and (str(p).startswith(str(EP2) + os.sep) or str(p).startswith(str(ROOT) + os.sep)):
            raise SystemExit(f"{p} : les sorties contiennent le jeu, les garder hors du dépôt")
    work.mkdir(parents=True, exist_ok=True)
    rep = []

    def say(s=""):
        print(s)
        rep.append(s)

    # 1. relocation + extension
    reloc = work / "reloc"
    man = relocate.load_manifest(MANIFEST)
    say("déplacement (tools/dc/relocate.py, ext/zones148/zones.json) :")
    relocate.build(man, reloc, say=say)
    # 2. qemu
    say("")
    say("essai sous qemu-sh4 :")
    st = selftest(work, reloc, say)
    if st is False:
        raise SystemExit("essai sous qemu-sh4 en échec")
    if a.cmd == "selftest":
        return 0
    # 3. quest + CDI
    rom = open(a.rom, "rb").read()
    src = os.path.expanduser(a.cdi)
    iso = cdi_iso.CdiIso(src)
    q = zone144.Quest(**QUEST)
    add, repl, info = zone144.generate(iso, rom, True, q)
    say("")
    zone144.report(info, add)
    ext_jpn = (reloc / "ext" / "DP_ADDRESS.JPN").read_bytes()
    repl["DP_ADDRESS.JPN"] = zone144.patch_music(ext_jpn, rom)
    ok = True
    for kind, target in [x for x in (("CDI", out), ("GDI", gdi)) if x[1]]:
        ok &= write_and_check(kind, target, iso, src, repl, add, ext_jpn, reloc, q, rom, say)
    say("contrôle :" + (" OK" if ok else " ÉCHEC"))
    (work / "REPORT.txt").write_text("\n".join(rep) + "\n")
    return 0 if ok else 1


def write_and_check(kind, out, iso, src, repl, add, ext_jpn, reloc, q, rom, say):
    """Write the CDI (tools/dc/cdi_iso.py) or the GDI (tools/dc/gdi_build.py, from the input CDI) and read it back."""
    if kind == "CDI":
        summary, written, moved = cdi_iso.write(iso, str(out), repl, add)
        for s in summary:
            say("CDI : " + s)
        ok = cdi_iso.verify(str(out), dict(repl, **moved, **add), written)
        digest = cdi_iso.sha1(str(out))
        pathlib.Path(str(out) + ".sha1").write_text(f"{digest}  {out.name}\n")
        say(f"CDI : {out}, sha1 {digest}, relecture {'OK' if ok else 'ÉCHEC'}")
        back = cdi_iso.CdiIso(str(out))
        fix = lambda p, blob: blob
    else:
        res = gdi_build.build(cdi_iso.CdiIso(src), str(out), repl, add, say=say)
        ok = gdi_build.check(res["gdi"], None, res["expected"], say=lambda s="": say("GDI : " + s))
        out = pathlib.Path(res["gdi"])
        back = gdi_build.GdiIso(str(out))
        fix = lambda p, blob: gdi_build.gd_fix_file(p, blob)[0]      # GD-ROM words (gdg_fs_pvd)

    say("")
    say(f"contrôles sur le {kind} écrit :")
    bj = back.read_file("DP_ADDRESS.JPN")
    ref = fix("/DP_ADDRESS.JPN", ext_jpn)
    words = [i for i in range(0, min(len(bj), len(ref)), 4) if bj[i:i + 4] != ref[i:i + 4]]
    good = len(bj) == len(ref) and words == [m - LOAD for m, _, _ in zone144.MUSIC]
    ok &= good
    say(f"- DP_ADDRESS.JPN : {len(bj)} octets ; écarts avec celui de l'extension : "
        + ", ".join(f"{LOAD + i:08X}" for i in words) + " (mots de la musique)")
    pk = (reloc / "ext" / "package.bin").read_bytes()
    n = struct.unpack_from("<I", pk, 24)[0]
    want_hooks = dict(struct.iter_unpack("<II", pk[32:32 + 8 * n]))
    pk_ok, base, plen, bss, hooks, payload = package_hooks(bj)
    good = pk_ok and hooks == want_hooks and payload == pk[32 + 8 * n:]
    ok &= good
    say(f"- paquet relu : {'valide' if pk_ok else 'INVALIDE'}, {base:08X} + {plen} (+ bss {bss}), {len(hooks)} mots "
        f"posés par le talon, identiques au paquet construit : {'oui' if good else 'NON'}")
    names = {v[0]: k for k, v in zone144.OPS.items()}
    prog = zone144.disasm(back.read_file(f"PSO/QUEST/{q.name.upper()}_E.BIN"), zone144.op_formats(rom))
    dex = [x for x in prog if names.get(x[2]) == "map_designate_ex"]
    say(f"- script : {len(dex)} map_designate_ex (F80D)")
    say("- quête relue (zone144.check) :")
    ok &= zone144.check(str(out), rom, None, q)
    b = cdi_iso.CdiIso(src)
    inside = [p for p in b.files if b.base <= b.files[p]["lba"] < b.end]
    diff = sorted(p for p in inside if p not in back.files or fix(p, b.read_file(p)) != back.read_file(p))
    new = sorted(set(back.files) - set(b.files))
    want_diff = sorted(["/" + p if not p.startswith("/") else p for p in repl])
    good = [p.lstrip("/") for p in diff] == [p.lstrip("/") for p in want_diff] and \
        sorted(p.lstrip("/") for p in new) == sorted(p.lstrip("/") for p in add)
    ok &= good
    say(f"- fichiers contre {os.path.basename(src)} : {len(inside) - len(diff)} identiques (dont tous les fichiers de "
        f"cartes, de placements et d'ennemis des 18 zones), modifiés {diff}, ajoutés {new} : "
        + ("conforme" if good else "INATTENDU"))
    first, last = back.free_tail()
    say(f"- secteurs libres restants en fin de piste : {last - first + 1}")
    return ok


if __name__ == "__main__":
    sys.exit(main())
