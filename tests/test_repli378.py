"""Phase 378 (docs/dc/478-version-0x2a.md) : image sans les classes GC, HUcaseal, FOmar et RAmarl reçus en ligne."""
import json
import struct
import unittest

from common import BASE, REPO, exe, u32
from test_code_machine import USER, Script, needs_build
from test_regles28x import machine

SANITIZE, VALIDATE = 0x8C02C30C, 0x8C034E20
MEME = {9: 2, 10: 7, 11: 3}                              # HUcast, FOnewm, RAmar : comme newserv (phase 375)
FLAGS = 0x8C2F7A88
DRAPEAUX = {9: 0x32, 10: 0x85, 11: 0x46}
GC = {9: (1, 25, 1, 5, 1), 10: (18, 4, 5, 1, 10), 11: (18, 4, 5, 1, 10)}   # choix par classe


class Forme(unittest.TestCase):
    def test_branchements(self):
        man = json.loads((REPO / "ext/repli378/core.json").read_text(encoding="utf-8"))
        self.assertEqual([(h["kind"], h["at"]) for h in man["hooks"]],
                         [("detour", "8C02C30C"), ("detour", "8C1DCEA0"), ("word", "8C0350FC")])
        self.assertEqual(u32(0x8C0350FC), VALIDATE)


@needs_build
class Repli(unittest.TestCase):
    def setUp(self):
        self.m, self.sym = machine("repli378")

    def test_classe(self):
        for c in range(-1, 15):
            r = self.m.run(Script().call(self.sym["ext378_sanitize"], c))[0]
            self.assertEqual(r & 0xFF, MEME.get(c, c if 0 <= c < 9 else 0), c)

    def test_apparence(self):
        """Toutes les tenues : visual_config_validate, en vrai, n'a rien à réparer et ne marque pas la fiche (+0x32, robe noire)."""
        nombre = lambda c: struct.unpack_from("<5h", exe(), 0x8C301588 + 44 * c - BASE)
        for c, bornes in GC.items():
            n = MEME[c]
            for k in range(25):
                b = bytearray(0x50)
                b[:5] = b"ESSAI"
                struct.pack_into("<I", b, 0x18, 0xFFFFFFFF)
                b[0x30], b[0x31] = 3, c
                tenue = [min(k, m - 1) for m in bornes]
                struct.pack_into("<I5H", b, 0x34, DRAPEAUX[c], *tenue)
                struct.pack_into("<2f", b, 0x48, 0.5, 0.5)
                r = self.m.run(Script().data(USER, b).call(self.sym["ext378_validate"], USER).dump(USER, 0x50))
                o = r[1]
                self.assertEqual((r[0], o[0x31], o[0x32], struct.unpack_from("<I5H", o, 0x34)),
                                 (1, n, 0, (u32(FLAGS + 4 * n), *(t % m if m else 0 for t, m in zip(tenue, nombre(n))))), (c, k))

    def test_anciennes(self):
        """Classes 0 à 8 : rien ne change."""
        for c in range(9):
            b = bytearray(0x50)
            b[:5] = b"ESSAI"
            struct.pack_into("<I", b, 0x18, 0xFFFFFFFF)
            b[0x31] = c
            struct.pack_into("<I", b, 0x34, u32(FLAGS + 4 * c))
            r = self.m.run(Script().data(USER, b).call(self.sym["ext378_validate"], USER).dump(USER, 0x50))
            self.assertEqual((r[0], bytes(r[1])), (1, bytes(b)))

    def test_carte(self):
        for c in range(12):
            for abimee in range(5):
                b = bytearray(0x80)
                b[0x79], b[0x7C] = 1, c
                if abimee:
                    b[0x78 + abimee - 1] = (1, 0, 0xFF, 0xFF)[abimee - 1]
                r = self.m.run(Script().data(USER, b).call(self.sym["ext378_card_invalid"], USER).dump(USER + 0x7C, 1))
                self.assertEqual((r[0], r[1] if isinstance(r[1], int) else r[1][0]), (int(abimee > 0), MEME.get(c, c)))


if __name__ == "__main__":
    unittest.main()
