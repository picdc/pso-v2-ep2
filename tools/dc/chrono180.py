#!/usr/bin/env python3
"""Frame times on screen, to find what is slow on a real console (phase 180, docs/dc/300-chrono.md).

Compiled from ext/chrono180/chrono180.cpp, linked at CODE_AT in the free zone, after the code of phase 170. Two data
words change; the logic of the game does not.

  python3 -I tools/dc/chrono180.py newserv [--out patches/newserv/FrameTimes.s]
  python3 -I tools/dc/chrono180.py build --cdi IN_EP.cdi --gdi DIR [--sans-npc] [--with-156] [--with-157]
Checks: tests/test_code_chrono.py. GDIs stay out of the repository.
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
SRC = EP2 / "ext" / "chrono180" / "chrono180.cpp"
CODE_AT = 0x8C298280                     # page 3 of the free zone (docs/dc/290 §5), after phase 170 (ends at 8C297DE0)
STATE = (0x8C298E80, 0x8C298F80)         # written at run time, inside page 6
HOOKS = [(0x8C38D590, 0x8C3C57C0, "_chrono_km_render", "njWaitVSync -> kmRender"),
         (0x8C280B70, 0x8C1BF30C, "_chrono_window_render", "vtable de TWindowCtrlMain, render")]
GUARD = (0x8C01C2A8, 0x8C45C9F4)
NEWSERV_S = EP2 / "patches" / "newserv" / "FrameTimes.s"
META = {"visibility": "all", "name": "Frame times", "description": "Show CPU and GPU\\ntime per frame", "show_return_value": None}


def blocks(work, say=print):
    payload, nm, used = npc.link_unit(SRC, CODE_AT, pathlib.Path(work) / "link180", "_chrono")
    if CODE_AT + len(payload) > STATE[0]:
        raise SystemExit("le code atteint l'état")
    say(f"- code : {SRC.relative_to(EP2)} (mwshc), lié en {CODE_AT:08X}..{CODE_AT + len(payload):08X} ({len(payload)} octets) ; "
        f"{len(used)} symboles du jeu")
    out = [(CODE_AT, bytes(len(payload)), payload, "chronomètre")]
    return out + [(a, struct.pack("<I", o), struct.pack("<I", nm[f]), w) for a, o, f, w in HOOKS]


def newserv(a):
    work = pathlib.Path(a.work or EP2.parent / "scratch" / "p180" / "work").resolve()
    ns = npc._load("newserv_patch")
    bl = blocks(work)
    if not npc.checks(npc.read_dec(), bl):
        raise SystemExit("contrôles en échec")
    hooks = [(x, npc.u32(o, x, x), npc.u32(n, x, x)) for x, o, n, _w in bl[1:]]
    blob = ns.make_blob_multi(work / "ns", GUARD, hooks, CODE_AT, bl[0][2])
    out = pathlib.Path(a.out or NEWSERV_S).resolve()
    ns.write_s(out, blob, META, ["2OEF"],
               "Phase 180 (pso-v2-ep2, docs/dc/300-chrono.md). Written by tools/dc/chrono180.py: do not edit.\n"
               "Measuring tool: CPU and GPU time per frame on screen. Source: ext/chrono180/chrono180.cpp.\n"
               "Returns 1 when applied or already applied, 2 if the version differs, 3 if a hook is taken, 4 if the zone is taken.\n"
               "Version: 2OEF only.")
    good = ns.parse_blob_multi(ns.read_s(out)[0], work / "ns-read") == dict(guard=GUARD, hooks=hooks, dest=CODE_AT, payload=bl[0][2])
    print(f"- {out} : code B2 {len(blob)} octets, relecture {'OK' if good else 'ÉCHEC'}")
    return 0 if good else 1


def build(a):
    """npc170.build, with our blocks added to those of phase 170."""
    base = npc.blocks

    def both(patches, work, atomizers=3, say=print):
        return ([] if a.sans_npc else base(patches, work, atomizers, say)) + blocks(work, say)

    npc.blocks = both
    a.patchs, a.atomiseurs, a.connexion = None, 3, "1"
    try:
        return npc.build(a)
    finally:
        npc.blocks = base


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["newserv", "build"])
    ap.add_argument("--cdi", help="CDI de l'Enhancement Pack (lu seulement)")
    ap.add_argument("--gdi", help="dossier de sortie")
    ap.add_argument("--sans-npc", action="store_true", help="sans les patchs de la phase 170")
    ap.add_argument("--with-156", action="store_true")
    ap.add_argument("--with-157", action="store_true")
    ap.add_argument("--out")
    ap.add_argument("--work")
    a = ap.parse_args()
    if a.cmd == "newserv":
        return newserv(a)
    if not (a.cdi and a.gdi):
        ap.error("build --cdi IN.cdi --gdi DIR")
    return build(a)


if __name__ == "__main__":
    sys.exit(main())
