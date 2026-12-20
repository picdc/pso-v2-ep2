#!/usr/bin/env python3
"""« V2.5 »: the disc announces sub-version 0x2A instead of 0x26 (phase 181, docs/dc/303-version.md).

A server that knows 0x2A (newserv, our branch feature/dc-v25) keeps our discs and the original ones in separate games.
Any other server may refuse it: keep an image without this patch.

  python3 -I tools/dc/version181.py build --cdi IN_EP.cdi --gdi DIR [--chrono] [--sans-npc] [--with-156] [--with-157]
The other options are those of murs180.py. One instruction changes: mov #0x26,r6 in TLobby_ctor, the only place where the
game sets the number. Checks: tests/test_code_version.py. GDIs stay out of the repository.
"""
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
AT, SEGA, OURS = 0x8C01534A, 0x26, 0x2A


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    m = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, [name]
    spec.loader.exec_module(m)
    sys.argv = argv
    return m


def blocks():
    return [(AT, bytes((SEGA, 0xE6)), bytes((OURS, 0xE6)), "numéro de version 0x2A")]


def main():
    if sys.argv[1:2] != ["build"]:
        print(__doc__)
        return 0 if {"-h", "--help"} & set(sys.argv[1:]) else 2
    murs = _load("murs180")
    base = murs.blocks
    murs.blocks = lambda work, say=print: base(work, say) + blocks()
    return murs.main()


if __name__ == "__main__":
    sys.exit(main())
