"""Phase 303 (docs/dc/423-invincibilite-coup.md) : règle 6, invincibilité après un coup léger."""
import unittest

from common import REPO
from test_code_machine import USER, Script, needs_build
from test_regles25x import Base, src
from test_regles28x import machine

BLOC, DIFF = 0x8C2B7D40, 0x8C480EC0
BATTLE, ONLINE = 0x8C02B2A4, 0x8C034CE4


class Forme(Base):
    def test_une_fonction(self):
        pf = self.detours("regles303", ["8C1EEA7C"])
        self.assertIn("ext303_invincible(p, (is_battle_mode() || difficulty == 3) ? 30 : 60)",
                      pf["8C1EEA7C"]["edits"][1]["replace"])
        self.assertEqual(src("regles303").count("regle(6)"), 1)
        self.assertTrue((REPO / "ext/regles303/include/regles.h").is_symlink())
        row = [l for l in (REPO / "docs/dc/370-regles-gc.md").read_text(encoding="utf-8").splitlines()
               if l.startswith("| 6 |")]
        self.assertEqual(len(row), 1)
        self.assertIn("8C1EEA7C", row[0])


@needs_build
class Duree(unittest.TestCase):
    def duree(self, regle, diff, kind=1, battle=0, online=0, regle37=0):
        m, sym = machine("regles303", {BATTLE: (battle, False), ONLINE: (online, False)})
        dc = 30 if battle or diff == 3 else 60
        s = (Script().w8(BLOC + 6, regle).w8(BLOC + 37, regle37).w32(DIFF, diff).fill(USER, 0, 0x700).w8(USER + 0x308, kind)
             .call(sym["ext303_invincible"], USER, dc, keep=True))
        return m.run(s)[0]

    def test_hors_ligne(self):
        """60 pas partout ; PNJ alliés : table du GC."""
        for d in range(4):
            self.assertEqual(self.duree(1, d), 60)
            self.assertEqual(self.duree(1, d, kind=3), (120, 150, 180, 210)[d])

    def test_en_ligne(self):
        """Règle 37 : 60, 60, 30, 1 pas en ligne, règle 6 active ou non ; hors ligne et en bataille, sans effet."""
        for d in range(4):
            for six in (0, 1):
                self.assertEqual(self.duree(six, d, online=1, regle37=1), (60, 60, 30, 1)[d])
                self.assertEqual(self.duree(six, d, online=1, battle=1, regle37=1), 30)
            self.assertEqual(self.duree(0, d, regle37=1), 30 if d == 3 else 60)
            self.assertEqual(self.duree(1, d, regle37=1), 60)

    def test_ver2_garde(self):
        """Règle coupée, bataille, en ligne : la durée du Ver.2, PNJ compris."""
        for k in (1, 3):
            for d in range(4):
                self.assertEqual(self.duree(0, d, k), 30 if d == 3 else 60)
                self.assertEqual(self.duree(1, d, k, online=1), 30 if d == 3 else 60)
                self.assertEqual(self.duree(1, d, k, battle=1), 30)


if __name__ == "__main__":
    unittest.main()
