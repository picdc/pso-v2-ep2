#!/usr/bin/env python3
"""Phase 483 (docs/dc/629-chaines-en-ligne.md) : la 155 étendue, dans l'image commune (option B du doc 628 §3).

Ce que fait ext/progress483 :
  - entrée 0x75 de la table des sous-commandes (mot 8C2F91F0, 8C1A75E4 sub6x75_handler), comme la 155 : en ligne, hors
    défi et hors bataille, chaque drapeau posé par ce client va dans la fiche sauvée (char_file_part2 + 0x44), avec
    l'équivalent hors ligne des boss (0x17 -> 0x18, 0x20 -> 0x21, 0x2A -> 0x30) ;
  - mots de pool de gclear, grev et glet (8C16CF2C, 8C16CF5C, 8C16CF94 : 8C177CB0 quest_flag_clear) : en ligne, hors défi et
    hors bataille, à partir de 0x64, la 6x75 « efface » (8C1A7614, action 1, comme le BB) : rejouée ici (mémoire, puis fiche
    sauvée par le gestionnaire), vue du serveur. Sinon, l'effacement d'origine (mémoire seulement).

La 155 (ext/progress155) et la 156 (exécutable, patch newserv) restent telles quelles : elles ne sont pas dans l'image.

  python3 -I tools/dc/progress483.py --selftest WORK_DIR     essai sous qemu-sh4 (NCASES cas)
  python3 -I tools/dc/progress483.py --faits                  faits relus dans l'image d'origine
Dans l'image : tools/dc/image260.py appelle configure(zone154).
"""
import argparse
import importlib.util
import os
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parent.parent
ROOT = (EP2 / "decomp").resolve()
EXT = EP2 / "ext" / "progress483"
NCASES = 17
KEEP_BELOW = 0x64
CLEAR = 0x8C177CB0                      # quest_flag_clear
# Faits relus dans l'image d'origine (adresse -> u32 attendu, quoi).
IMAGE_FACTS = [
    (0x8C2F91EC, 0x00070075, "table des sous-commandes : clé 0x75, drapeaux 7"),
    (0x8C2F91F0, 0x8C1A75E4, "table des sous-commandes : gestionnaire 6x75 = sub6x75_handler"),
    (0x8C32366C, 0x8C16CF24, "table des opcodes 8C3235C8, entrée 0x14 : qop_14_gclear"),
    (0x8C323674, 0x8C16CF30, "entrée 0x15 : qop_15_grev"),
    (0x8C32367C, 0x8C16CF64, "entrée 0x16 : qop_16_glet"),
    (0x8C16CF2C, CLEAR, "pool de qop_14_gclear : quest_flag_clear"),
    (0x8C16CF5C, CLEAR, "pool de qop_15_grev : quest_flag_clear"),
    (0x8C16CF94, CLEAR, "pool de qop_16_glet : quest_flag_clear"),
]
POOL_WORDS = (0x8C16CF2C, 0x8C16CF5C, 0x8C16CF94)


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def u32(rom, a):
    return struct.unpack_from("<I", rom, a - 0x8C000000)[0]


def callers(rom, want=CLEAR, lo=0x8C010000):
    """Mots alignés du binaire d'origine égaux à want (littéraux de pool) : [adresse]."""
    pat, out, i = struct.pack("<I", want), [], 0
    while (i := rom.find(pat, i)) >= 0:
        if i % 4 == 0 and 0x8C000000 + i >= lo:
            out.append(0x8C000000 + i)
        i += 1
    return out


def image_checks(say=print):
    rom = (ROOT / "build" / "baserom.bin").read_bytes()
    ok = True
    for a, want, what in IMAGE_FACTS:
        got = u32(rom, a)
        ok &= got == want
        say(f"- image {a:08X} = {got:08X} ({what}) : {'OK' if got == want else f'ATTENDU {want:08X}'}")
    # Chaque mot de pool est lu par sa fonction : mov.l @(disp,pc) du corps de l'opcode (entrée de table -> mot).
    for a, (entry, _w, _t) in zip(POOL_WORDS, [IMAGE_FACTS[i] for i in (2, 3, 4)]):
        start = u32(rom, entry)
        hit = [pc for pc in range(start, a, 2)
               if (struct.unpack_from("<H", rom, pc - 0x8C000000)[0] & 0xF000) == 0xD000
               and ((pc & ~3) + 4 + 4 * (struct.unpack_from("<H", rom, pc - 0x8C000000)[0] & 0xFF)) == a]
        ok &= bool(hit)
        say(f"- {a:08X} lu par mov.l en {', '.join(f'{p:08X}' for p in hit) or 'AUCUN'} (fonction {start:08X})")
    others = [a for a in callers(rom) if a not in POOL_WORDS]
    say(f"- autres littéraux 8C177CB0 (non branchés, hors scripts) : {', '.join(f'{a:08X}' for a in others)}")
    return ok


def selftest(work):
    return _load("progress155").selftest(work, EXT, ("progress483.cpp", "selftest.cpp"))


def report_selftest(say, st):
    if st is None:
        say("essai sous qemu-sh4 : non fait (qemu-sh4 absent)")
        return False
    if not isinstance(st, list):
        say(f"essai sous qemu-sh4 : ÉCHEC ({st})")
        return False
    bad = [c for c, ok in st if not ok]
    say(f"essai sous qemu-sh4 (progress483.cpp + selftest.cpp) : {len(st) - len(bad)}/{len(st)} cas OK"
        + (f", en échec : {bad}" if bad else ""))
    return not bad and len(st) == NCASES


def configure(zone154):
    """Image commune (tools/dc/image260.py) : le manifeste lié avec les autres."""
    p = EXT / "ext.json"
    if p not in zone154.INCLUDES:
        zone154.INCLUDES.append(p)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", metavar="WORK_DIR")
    ap.add_argument("--faits", action="store_true")
    a = ap.parse_args()
    if a.faits:
        return 0 if image_checks() else 1
    if a.selftest:
        return 0 if report_selftest(print, selftest(os.path.abspath(a.selftest))) else 1
    ap.error("--selftest WORK_DIR ou --faits")


if __name__ == "__main__":
    sys.exit(main())
