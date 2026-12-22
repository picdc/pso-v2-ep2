"""Phase 350 (docs/dc/460-regles-monstres-pieges.md) : règles 7 à 9, Megid de Falz, monstres rares, pièges et plafonds."""
import struct
import unittest

from common import REPO
from test_code_machine import LOG, USER, Script, log_entries, needs_build
from test_regles25x import Base, src
from test_regles28x import machine

BLOC, DIFF, ONLINE = 0x8C2B7D40, 0x8C480EC0, 0x8C034CE4
SITES = {"8C1BA834": 7, "8C04FE4C": 8, "8C03B250": 8, "8C05CD44": 8, "8C0F88D0": 8, "8C1415F0": 9, "8C12A318": 9}
FACTOR = (1, 2, 3, 6)
VPTR = 0x18                                              # table virtuelle d'un TObject


def bits(x):
    return struct.unpack("<I", struct.pack("<f", x))[0]


def num(w):
    return struct.unpack("<f", struct.pack("<I", w))[0]


class Forme(Base):
    def test_sept_fonctions(self):
        self.detours("regles350", list(SITES))
        rows = (REPO / "docs/dc/370-regles-gc.md").read_text(encoding="utf-8").splitlines()
        for n in (7, 8, 9):
            self.assertEqual(src("regles350").count(f"regle({n})"), 1)
            row = [l for l in rows if l.startswith(f"| {n} |")]
            self.assertEqual(len(row), 1)
            for a in (a for a, r in SITES.items() if r == n):
                self.assertIn(a, row[0])


@needs_build
class Megid(unittest.TestCase):
    def cast(self, rule, diff, online=0):
        """(origine, cible) du Megid lancé sur un joueur au centre (100, 20, 300) ; Falz à une unité de lui, en x : la direction
        est déjà unitaire (njUnitVector, 8C388570, utilise une instruction que qemu-sh4 n'a pas : talon)."""
        player, move, falz = USER + 0x2000, USER + 0x3000, USER + 0x1000
        m, sym = machine("regles350", {0x8C021EF8: (player, False), 0x8C21C85C: (1, False), 0x8C17989C: (move, False),
                                       0x8C191A6C: (0, False), 0x8C0B5954: (0, True), 0x8C388570: (0, False),
                                       ONLINE: (online, False)})
        s = Script().fill(falz, 0, 0x400).fill(player, 0, 0x400).fill(move, 0, 0x40).w8(BLOC + 7, rule).w32(DIFF, diff)
        for k, (p, f) in enumerate(((100.0, 101.0), (20.0, 20.0), (300.0, 300.0))):
            s.w32(player + 0x324 + 4 * k, bits(p)).w32(falz + 0x3C + 4 * k, bits(f))
        s.w32(0x8C478374, 1).w32(falz + 0x3A0, 0x46).w32(falz + 0x39C, 0x46).clear_log()
        s.call(0x8C1BA834, falz, keep=False).dump(LOG, 1024)
        e = [x for x in log_entries(m.run(s)[0]) if x[0] == 4]
        self.assertEqual(len(e), 1)
        self.assertEqual(e[0][3], player + 0x324)                   # la cible est toujours le joueur
        return e[0][2] == player + 0x324, num(e[0][5]), num(e[0][6])

    def test_distance(self):
        for d in range(4):
            on_player, x, y = self.cast(1, d)
            self.assertFalse(on_player)
            self.assertTrue(135.0 <= x < 175.1, x)                  # 35 à 75 unités, du côté de Falz
            self.assertAlmostEqual(y, 20.0, 2)
        for rule, online in ((0, 0), (1, 1)):
            self.assertEqual([self.cast(rule, d, online)[0] for d in range(4)], [True, True, True, False])


@needs_build
class Rares(unittest.TestCase):
    def rare(self, draw, rule, online=0):
        """Moja (8C03B250) : variante rare pour un tirage imposé (sur 65 536)."""
        e, model, tab = USER + 0x1000, USER + 0x2000, USER + 0x3000
        m, _sym = machine("regles350", {0x8C038194: (draw << 16, False), 0x8C01C25C: (8, False), ONLINE: (online, False)})
        s = (Script().fill(e, 0, 0x400).fill(model, 0, 0x440).fill(tab, 0, 0x40).w32(model + 0x42C, tab).w32(0x8C473510, model)
             .w8(BLOC + 8, rule).call(0x8C03B250, e, keep=False).dump(e + 0x384, 4).dump(e + 0x38C, 4))
        r = m.run(s)
        self.assertEqual(r[1], 2 if r[0] else 1)
        return r[0]

    def test_seuils(self):
        self.assertEqual([self.rare(x, 1) for x in (0, 65, 66, 131, 132, 60000)], [1, 1, 1, 1, 0, 0])      # 0,002
        self.assertEqual([self.rare(x, 0) for x in (0, 65, 66, 131)], [1, 1, 0, 0])                        # 0,001
        self.assertEqual([self.rare(x, 1, online=1) for x in (65, 66, 131)], [1, 0, 0])


@needs_build
class Pieges(unittest.TestCase):
    def ceiling(self, rule, diff, dc, online=0):
        """Dégâts du coup donné par le vrai plafond (8C12A318, +0x6C : échelle, z = 20) à un joueur."""
        ceil, player, vt, code, out = (USER + 0x1000 * k for k in range(1, 6))
        m, _sym = machine("regles350", {0x8C021EF8: (player, False), 0x8C12A4D4: (0, False), 0x8C052790: (1, False),
                                        0x8C12A4AC: (0, False), ONLINE: (online, False)})
        s = Script().fill(ceil, 0, 0x400).fill(player, 0, 0x400).fill(out, 0, 8).w8(BLOC + 9, rule).w32(DIFF, diff)
        # receive_attack d'essai : range le HitInfo de la pile (nature, dégâts) en « out »
        s.w32(code, 0x51F1D203).w32(code + 4, 0x1211_60F2 & 0xFFFFFFFF).w32(code + 8, 0x2202000B)
        s.w32(code + 12, 0x00090009).w32(code + 16, out)
        for k in range(0, 0x100, 4):
            s.w32(vt + k, code)
        s.w32(player + VPTR, vt).w32(0x8C45C904, 0)
        s.w32(ceil + 0x74, bits(20.0)).w32(ceil + 0x354, bits(dc)).call(0x8C12A318, ceil, keep=False).dump(out, 8)
        kind, dmg = struct.unpack("<If", m.run(s)[0])
        self.assertEqual(kind, 0)
        return dmg

    def test_plafonds(self):
        for d in range(4):
            self.assertAlmostEqual(self.ceiling(1, d, 2400.0), 120.0 * FACTOR[d], 2)
            self.assertAlmostEqual(self.ceiling(0, d, 2400.0), 2400.0, 2)
            self.assertAlmostEqual(self.ceiling(1, d, 2400.0, online=1), 2400.0, 2)

    def test_pieges(self):
        """Même fonction que le plafond, appelée avec le nombre du piège (+0x88) et le résultat du Ver.2."""
        p = next(p for p in self.man()["proof_functions"] if p["orig"] == "8C1415F0")
        self.assertIn("hit.damage = ext350_damage((float)event_id, hit.damage);", p["edits"][1]["replace"])

    def man(self):
        import json
        return json.loads((REPO / "ext/regles350/core.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
