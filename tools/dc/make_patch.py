#!/usr/bin/env python3
"""Build a code patch from a proof and a modified copy of it (phase 140, docs/dc/244-image-1.md).

Input: a proof that matches the image (BASE, e.g. a copy of tests/mwshc/units/X.cpp) and a modified
copy (NEW) with the same @flags/@compiler. Both are compiled by tools/mw_compare.py's compiler
driver (mwshc, r3, r3ide; SHC objects are not ELF and are refused).

Symbol addresses come from the image itself: BASE is compiled, its function FUNC must equal the
executable at ORIG (relocated words aside); each relocated word of the image then gives the
address of its symbol (word - addend). NEW may only use symbols known that way, or given with
--defsym NAME=ADDR. Only absolute relocations (R_SH_DIR32) are supported: that is what mwshc
emits for calls and globals (one pool word each).

Placement:
  --inplace           NEW's function is written at ORIG; its size must fit the room up to the
                      next function start of symbols/functions.csv.
  --at ADDR           NEW's function is linked at ADDR (free zone, e.g. 8C296D00; must be zero
                      in the executable) and ORIG starts with a 12-byte detour:
                        mov.l @(disp,pc),r0 ; jmp @r0 ; nop ; [nop] ; .long ADDR
                      (docs/arch/40-patch-sh4.md §5.4). r0 is a scratch register at entry.

Output: a patch file for tools/dc/cdi_patch.py ("ADDR hexbytes" lines) and a summary.

Usage:
  python3 tools/dc/make_patch.py --base BASE.cpp --new NEW.cpp --func enemy_award_experience \\
      --orig 8C012884 (--inplace | --at 8C296D00) --out x.patch [--defsym _sym=8C...]
"""
import argparse
import csv
import importlib.util
import os
import pathlib
import struct
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent          # pso-v2-ep2/tools/dc
EP2 = HERE.parents[1]                                     # pso-v2-ep2
ROOT = (EP2 / "decomp").resolve()                         # pso-v2-decomp (lien decomp/)
LOAD = 0x8C010000


def load_mwc():
    spec = importlib.util.spec_from_file_location("mw_compare", ROOT / "tools" / "mw_compare.py")
    m = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, ["mw_compare"]
    spec.loader.exec_module(m)
    sys.argv = argv
    return m


def compile_func(mwc, src, func):
    text = pathlib.Path(src).read_text()
    if mwc.compiler_of(text).startswith("shc-"):
        raise SystemExit(f"{src}: objet SHC (SYSROF) : non lié par cet outil, écrire le patch en mwshc")
    with tempfile.TemporaryDirectory() as tmp:
        funcs = mwc.compile_source(pathlib.Path(src).resolve(), [], tmp)
    hits = [n for n in funcs if n == func or n.lstrip("_").startswith(func)]
    exact = [n for n in hits if n.lstrip("_") == func or n.lstrip("_").split("__")[0] == func]
    pick = exact or hits
    if len(pick) != 1:
        raise SystemExit(f"{src}: fonction {func} : {len(pick)} candidates {pick[:5]}")
    return pick[0], funcs[pick[0]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--func", required=True)
    ap.add_argument("--orig", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--inplace", action="store_true")
    g.add_argument("--at")
    ap.add_argument("--out", required=True)
    ap.add_argument("--exe", default=str(ROOT / "build" / "disc" / "dp_address.dec"))
    ap.add_argument("--defsym", action="append", default=[])
    a = ap.parse_args()
    exe = pathlib.Path(a.exe).read_bytes()
    orig = int(a.orig, 16)
    mwc = load_mwc()

    def word(addr):
        return struct.unpack_from("<I", exe, addr - LOAD)[0]

    # 1. base must match the image; symbol addresses from the relocated words
    name, (bdata, bmask, brel) = compile_func(mwc, a.base, a.func)
    o = orig - LOAD
    img = exe[o:o + len(bdata)]
    bad = [i for i in range(len(bdata)) if i not in bmask and bdata[i] != img[i]]
    if bad:
        raise SystemExit(f"{a.base}: {name} différent de l'image en +0x{bad[0]:X} ({len(bad)} octets) : base non saine")
    syms = {}
    for off, sym, typ, add in brel:
        if typ != 1:
            raise SystemExit(f"base : relocation de type {typ} ({sym}) non prise en charge")
        addr = (word(orig + off) - add) & 0xFFFFFFFF
        if syms.setdefault(sym, addr) != addr:
            raise SystemExit(f"base : {sym} a deux adresses")
    for d in a.defsym:
        k, v = d.split("=")
        syms[k] = int(v, 16)
    print(f"base : {name} = image en {orig:08X} ({len(bdata)} octets, {len(syms)} symboles lus dans l'image)")

    # 2. new function, relocated
    nname, (ndata, nmask, nrel) = compile_func(mwc, a.new, a.func)
    code = bytearray(ndata)
    for off, sym, typ, add in nrel:
        if typ != 1:
            raise SystemExit(f"nouveau : relocation de type {typ} ({sym}) non prise en charge")
        if sym not in syms:
            raise SystemExit(f"nouveau : symbole {sym} inconnu (absent de la base) : --defsym {sym}=ADRESSE")
        struct.pack_into("<I", code, off, (syms[sym] + add) & 0xFFFFFFFF)
    lines = []
    starts = sorted(int(r["address"], 16) for r in csv.DictReader(open(ROOT / "symbols" / "functions.csv")))
    nxt = next(s for s in starts if s > orig)
    room = nxt - orig
    if a.inplace:
        if len(code) > room:
            raise SystemExit(f"nouveau : {len(code)} octets, place {room} jusqu'à {nxt:08X} : utiliser --at")
        lines.append((orig, bytes(code)))
        print(f"nouveau : {nname}, {len(code)} octets, sur place (place {room})")
    else:
        at = int(a.at, 16)
        if at % 4:
            raise SystemExit("--at doit être aligné sur 4")
        zone = exe[at - LOAD: at - LOAD + len(code)]
        if any(zone):
            raise SystemExit(f"zone {at:08X}..{at + len(code):08X} non nulle dans l'exécutable")
        lines.append((at, bytes(code)))
        if orig % 4:
            raise SystemExit("--orig non aligné sur 4 : détour à adapter à la main")
        # mov.l @(1,pc),r0 (pc+4 aligned = orig+4, +4) ; jmp @r0 ; nop ; nop ; .long at
        det = bytes.fromhex("01d0" "2b40" "0900" "0900") + struct.pack("<I", at)
        lines.append((orig, det))
        print(f"nouveau : {nname}, {len(code)} octets, lié en {at:08X} ; détour de 12 octets en {orig:08X}")
    with open(a.out, "w") as f:
        f.write(f"# make_patch.py : {a.func} ; base {a.base} ; nouveau {a.new}\n")
        for addr, data in lines:
            f.write(f"{addr:08X} {data.hex()}\n")
    print(f"écrit {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
