"""Phase 351 (docs/dc/461-plafonds-stats.md) : plafonds de stats du GC ; une fiche existante n'est ni marquée ni réduite."""
import struct
import unittest

from common import REPO, needs, tool
from test_code_machine import USER, Script, needs_build
from test_regles28x import machine

GC = REPO / "disc/extract/files"
EXE = REPO / "decomp/build/disc/dp_address.dec"
CAPS, CLASS, FLAGS, STATS = 0x8C2933C8, 0x815, 0x3B0, 0x184
MARK = 8


class Table(unittest.TestCase):
    @needs(EXE, GC / "PsoV3.dol")
    def test_plafonds(self):
        p = tool("ply243")
        exe = EXE.read_bytes()
        b = p.caps_bytes(exe, (GC / "PsoV3.dol").read_bytes())
        self.assertEqual(len(b), 9 * 0x24)
        for c in range(9):
            play, save = struct.unpack_from("<8H", b, 0x24 * c), struct.unpack_from("<8H", b, 0x24 * c + 0x14)
            dc = struct.unpack_from("<8H", exe, CAPS - p.LOAD + 0x24 * c)
            self.assertEqual(save, tuple(map(max, play, dc)))
            self.assertEqual(play[6:], (100, 100))


@needs_build
class Fiche(unittest.TestCase):
    """Classe 0. Plafonds de jeu 1000, de fiche 1200 ; la table d'essai remplace celle du jeu."""

    def clamp(self, value, spare=True):
        m, _sym = machine("plafonds351", {0x8C1A77C8: (0, False)})      # class_get_exp_for_level
        s = Script().fill(USER, 0, 0x900).fill(USER + 0x1000, 0, 0x40)
        for k in range(4):
            s.w32(CAPS + 4 * k, 0x03E803E8).w32(CAPS + 0x14 + 4 * k, 0x04B004B0 if spare else 0)
            s.w32(USER + 0x1800 + 4 * k, value | value << 16)
        s.fill(USER + 0x1810, 0, 0x20).w32(USER + STATS, USER + 0x1800)      # +0x184 : pointeur vers les stats
        s.call(0x8C02C390, USER, USER + 0x1000, CAPS, keep=False).dump(USER + 0x1000, 16).dump(USER + FLAGS, 4)
        out, flags = m.run(s)
        return struct.unpack("<8H", out)[:7], flags & MARK

    def test_marque(self):
        self.assertEqual(self.clamp(900), ((900,) * 7, 0))
        self.assertEqual(self.clamp(1150), ((1150,) * 7, 0))            # au-dessus du GC, permis par le Ver.2
        self.assertEqual(self.clamp(1201), ((1200,) * 7, MARK))         # au-dessus des deux : marquée, comme avant
        self.assertEqual(self.clamp(1150, spare=False), ((1000,) * 7, MARK))    # table d'origine : comme le Ver.2

    def add(self, old, v, top=1000):
        m, _sym = machine("plafonds351")
        s = Script().w32(USER, old).call(0x8C025764, v & 0xFFFFFFFF, USER, top).dump(USER, 4)
        over, new = m.run(s)
        over &= 0xFFFF
        return new & 0xFFFF, over - 0x10000 if over & 0x8000 else over

    def test_gain(self):
        self.assertEqual(self.add(990, 5), (995, -5))                  # rendu : écart au plafond, comme le Ver.2
        self.assertEqual(self.add(990, 25), (1000, 15))
        self.assertEqual(self.add(1150, 5), (1150, 5))                  # ni hausse, ni chute au plafond du GC
        self.assertEqual(self.add(1150, 0), (1150, 0))
        self.assertEqual(self.add(1150, -200), (950, -200))
        self.assertEqual(self.add(10, -20), (0, 0))


if __name__ == "__main__":
    unittest.main()
