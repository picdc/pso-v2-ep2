#!/usr/bin/env python3
"""Phase 306 (docs/dc/426-essais-gc.md) : le ciel suit la variante courante de la carte, pas map_variations[zone]."""
import json
import pathlib
import struct
import unittest

R = pathlib.Path(__file__).resolve().parents[1]
EXE = R / "decomp" / "build" / "disc" / "dp_address.dec"
BASE = 0x8C010000
CHARGE = 0x8C09F48C                     # TSceneSora_load_assets
VARIATIONS, COURANTE = 0x8C4F23C0, 0x8C45C908


def mots(s):
    return b"".join(struct.pack("<H", int(x, 16)) for x in s.split())


class Ciel(unittest.TestCase):
    def setUp(self):
        man = json.loads((R / "ext" / "zone152" / "zones.json").read_text())
        self.e = {int(e["at"], 16): e for e in man["edits"] if CHARGE <= int(e["at"], 16) < 0x8C09F554}

    def test_modifications(self):
        self.assertEqual(sorted(self.e), [0x8C09F49A, 0x8C09F528])
        self.assertEqual(mots(self.e[0x8C09F528]["expect"]), struct.pack("<I", VARIATIONS))
        self.assertEqual(mots(self.e[0x8C09F528]["value"]), struct.pack("<I", COURANTE))
        # mov.l @(lit,pc),r0 gardé, puis mov.l @r0,r14 à la place de mov.l @(r0,r1),r14 ; l'indice (shll2, shll) disparaît
        code = struct.unpack("<4H", mots(self.e[0x8C09F49A]["value"]))
        self.assertEqual(code, (0x0009, 0xD022, 0x0009, 0x6E02))
        self.assertEqual(((0x8C09F49C + 4) & ~3) + 4 * (code[1] & 0xFF), 0x8C09F528)

    @unittest.skipUnless(EXE.exists(), "image du jeu absente")
    def test_constante_a_un_seul_lecteur(self):
        b = EXE.read_bytes()
        for at, e in self.e.items():
            o = at - BASE
            self.assertEqual(b[o:o + len(mots(e["expect"]))], mots(e["expect"]))
        lecteurs = []
        for a in range(0x8C09F48C, 0x8C09F524, 2):
            w = struct.unpack_from("<H", b, a - BASE)[0]
            if w >> 12 == 0xD and ((a + 4) & ~3) + 4 * (w & 0xFF) == 0x8C09F528:
                lecteurs.append(a)
        self.assertEqual(lecteurs, [0x8C09F49C])


if __name__ == "__main__":
    unittest.main()
