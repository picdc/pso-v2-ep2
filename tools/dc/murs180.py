#!/usr/bin/env python3
"""Faster wall test, same results (phase 180 lot 4, docs/dc/302-murs.md).

ext/murs180/murs180.s replaces csn_vector_test_cell_polys (8C011960) in place: no hook, no free zone.

  python3 -I tools/dc/murs180.py exe --out X.bin                      patched executable, for tests/jumeaux.py
  python3 -I tools/dc/murs180.py newserv                              patches/newserv/FastWalls.s
  python3 -I tools/dc/murs180.py build --cdi IN_EP.cdi --gdi DIR [--chrono] [--sans-npc] [--with-156] [--with-157]
Checks: tests/test_code_murs.py. GDIs stay out of the repository.
"""
import argparse
import importlib.util
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parent.parent


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    m = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, [name]
    spec.loader.exec_module(m)
    sys.argv = argv
    return m


npc = _load("npc170")
SRC = EP2 / "ext" / "murs180" / "murs180.s"
FN, END = 0x8C011960, 0x8C011B94         # csn_vector_test_cell_polys, next function
COPY_AT = 0x8C298A80                     # newserv: free zone, between the code and the state of chrono180
CALLER = 0x8C011284                      # word of csnVector that holds FN
NEWSERV_S = EP2 / "patches" / "newserv" / "FastWalls.s"
META = {"visibility": "all", "name": "Fast walls", "description": "Faster wall checks,\\nsame results", "show_return_value": None}


def code(work):
    """The routine. Position independent, 32-byte aligned."""
    work = pathlib.Path(work)
    work.mkdir(parents=True, exist_ok=True)
    ext = _load("extension")
    ext.run(["sh-elf-as", "--isa=sh4", "-little", "--fatal-warnings", "-o", str(work / "murs.o"), str(SRC)])
    ext.run(["sh-elf-objcopy", "-O", "binary", "-j", ".text", str(work / "murs.o"), str(work / "murs.bin")])
    if "U " in ext.run(["sh-elf-nm", str(work / "murs.o")]):
        raise SystemExit("murs180.s : symbole sans adresse")
    end = [int(x.split()[0], 16) for x in ext.run(["sh-elf-nm", str(work / "murs.o")]).splitlines() if x.endswith(" L_moins")][0] + 4
    return (work / "murs.bin").read_bytes()[:end]        # the assembler pads to 32 bytes


def blocks(work, say=print):
    c = code(work)
    if len(c) > END - FN:
        raise SystemExit(f"{len(c)} octets : plus long que la fonction d'origine ({END - FN})")
    say(f"- test des murs : {SRC.relative_to(EP2)}, {len(c)} octets sur {END - FN}")
    dec = npc.read_dec()
    return [(FN, dec[FN - npc.LOAD:END - npc.LOAD], c + bytes(END - FN - len(c)), "test des murs")]


def newserv(a):
    work = pathlib.Path(a.work or EP2.parent / "scratch" / "p180" / "work").resolve()
    ns, c = npc._load("newserv_patch"), code(work)
    bl = [(COPY_AT, bytes(len(c)), c, "test des murs"), (CALLER, struct.pack("<I", FN), struct.pack("<I", COPY_AT), "csnVector")]
    if not npc.checks(npc.read_dec(), bl):
        raise SystemExit("contrôles en échec")
    guard, hooks = (0x8C01127C, npc.u32(npc.read_dec(), 0x8C01127C)), [(CALLER, FN, COPY_AT)]
    blob = ns.make_blob_multi(work / "ns", guard, hooks, COPY_AT, c)
    out = pathlib.Path(a.out or NEWSERV_S).resolve()
    ns.write_s(out, blob, META, ["2OEF"],
               "Phase 180 (pso-v2-ep2, docs/dc/302-murs.md). Written by tools/dc/murs180.py: do not edit.\n"
               "Faster test of a segment against the walls, same results. Source: ext/murs180/murs180.s.\n"
               "Returns 1 when applied or already applied, 2 if the version differs, 3 if the hook is taken, 4 if the zone is taken.\n"
               "Version: 2OEF only.")
    good = ns.parse_blob_multi(ns.read_s(out)[0], work / "ns-read") == dict(guard=guard, hooks=hooks, dest=COPY_AT, payload=c)
    print(f"- {out} : code B2 {len(blob)} octets, relecture {'OK' if good else 'ÉCHEC'}")
    return 0 if good else 1


def build(a):
    """npc170.build, with our block, and the frame times if asked."""
    base = npc.blocks

    def tous(patches, work, atomizers=3, say=print):
        return (([] if a.sans_npc else base(patches, work, atomizers, say)) + blocks(work, say)
                + (_load("chrono180").blocks(work, say) if a.chrono else []))

    npc.blocks = tous
    a.patchs, a.atomiseurs, a.connexion = None, 3, "1"
    try:
        return npc.build(a)
    finally:
        npc.blocks = base


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["exe", "newserv", "build"])
    ap.add_argument("--cdi", help="CDI de l'Enhancement Pack (lu seulement)")
    ap.add_argument("--gdi", help="dossier de sortie")
    ap.add_argument("--chrono", action="store_true", help="avec les temps par image à l'écran (docs/dc/300)")
    ap.add_argument("--sans-npc", action="store_true", help="sans les patchs de la phase 170")
    ap.add_argument("--with-156", action="store_true")
    ap.add_argument("--with-157", action="store_true")
    ap.add_argument("--out")
    ap.add_argument("--work")
    a = ap.parse_args()
    if a.cmd == "newserv":
        return newserv(a)
    if a.cmd == "exe":
        if not a.out:
            ap.error("exe --out X.bin")
        work = pathlib.Path(a.work or EP2.parent / "scratch" / "p180" / "work").resolve()
        pathlib.Path(a.out).write_bytes(npc.patched_exe(npc.read_dec(), blocks(work)))
        return 0
    if not (a.cdi and a.gdi):
        ap.error("build --cdi IN.cdi --gdi DIR")
    return build(a)


if __name__ == "__main__":
    sys.exit(main())
