"""Phase 325 (docs/dc/444-reanimation.md) : règle 29, réanimation hors quête à la moitié des PV."""
import struct
import unittest

from test_code_machine import USER, Script, needs_build
from test_regles25x import Base
from test_regles28x import BLOC, DIFF, machine

ENABLED, VER2, QUEST, RESET = 0x8C244718, 0x8C2EE530, 0x8C4ED300, 0x8C020444
P, VT = USER, USER + 0x2000
PV, PT = 1421, 793


class Forme(Base):
    def test_deux_fonctions(self):
        self.detours("regles325", ["8C02C998", "8C029A04"])


@needs_build
class Reanimation(unittest.TestCase):
    def etat(self, fn, regle=1, diff=0, etage=1, quete=0, bataille=0, genre=1):
        m, sym = machine("regles325", {ENABLED: (bataille, False), RESET: (0, False)})
        s = (Script().w8(BLOC + 29, regle).w32(VER2, 1).w32(DIFF, diff).w32(QUEST, quete).fill(P, 0, 0x900)
             .w32(P + 0x18, VT).w32(VT + 0x108, RESET).w8(P + 0x308, genre).w32(P + 0x37C, etage)
             .data(P + 0x198, struct.pack("<hh", PV, PT)).data(P + 0x330, struct.pack("<hh", 0, 5)))
        out = m.run(s.call(sym[fn], P, keep=False).dump(P + 0x330, 4))
        return struct.unpack("<hh", struct.pack("<I", out[0]))

    def test_moitie(self):
        for d in range(4):
            self.assertEqual(self.etat("ext325_restore_hp", diff=d), (PV // 2, 5), d)

    def test_plein(self):
        """Quête, ville, étage 15, bataille, PNJ : tout, comme au Ver.2 et au GC."""
        for k in (dict(quete=1), dict(etage=0), dict(etage=15), dict(bataille=1), dict(genre=3)):
            for r in (0, 1):
                self.assertEqual(self.etat("ext325_restore_hp", regle=r, diff=3, **k), (PV, PT), (r, k))

    def test_ver2(self):
        """Règle coupée : tout, et 1 PV en Ultimate."""
        for d in range(4):
            self.assertEqual(self.etat("ext325_restore_hp", regle=0, diff=d), (1, 5) if d == 3 else (PV, PT), d)

    def test_rechargement(self):
        self.assertEqual(self.etat("ext325_after_reload", diff=3), (PV, PT))
        self.assertEqual(self.etat("ext325_after_reload", regle=0, diff=3), (1, 5))


if __name__ == "__main__":
    unittest.main()
