"""Phase 340 (docs/dc/520-mesures-variantes.md) : outil de mesure du TA tests/jeu/ta340.py, parties sans émulateur."""
import importlib.util
import math
import struct
import unittest

from common import REPO


def t():
    spec = importlib.util.spec_from_file_location("ta340", REPO / "tests" / "jeu" / "ta340.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


SOL = [(-100.0, 5.0, -100.0, 100.0, 5.0, -100.0, 0.0, 5.0, 200.0)]


class Outil(unittest.TestCase):
    def setUp(self):
        self.m = t()

    def test_accord(self):
        """Les bons placements sont reconnus, ceux de l'autre variante non."""
        a, b = [(0.0, 0.0), (100.0, 50.0), (-30.0, 7.0)], [(500.0, 0.0), (0.0, 900.0)]
        vus = [(x + 0.5, z - 0.5) for x, z in a] + [(1.0e3, 1.0e3)]
        self.assertEqual(self.m.accord(a, vus), 1.0)
        self.assertEqual(self.m.accord(b, vus), 0.0)
        self.assertEqual(self.m.accord([], vus), 0.0)

    def test_reconnu(self):
        """Relevés du 2026-12-24 : le jeu demandé ressort, un autre est refusé."""
        self.assertTrue(self.m.reconnu({"4:0": 0.058, "4:1": 0.107, "4:2": 0.34}, "4:2"))
        self.assertTrue(self.m.reconnu({"21:0": 0.0, "22:0": 0.667}, "22:0"))
        self.assertFalse(self.m.reconnu({"21:0": 0.65, "22:0": 0.0}, "22:0"))
        self.assertFalse(self.m.reconnu({"0:0": 0.3, "0:1": 0.2}, "0:0"))
        self.assertTrue(self.m.reconnu({"18:0": 0.05}, "18:0"))                            # arène de boss : un seul jeu
        self.assertFalse(self.m.reconnu({"18:0": 0.0}, "18:0"))

    def test_constant(self):
        """Seul ce qui suit l'alternance compte."""
        from PIL import Image
        im = lambda *v: Image.frombytes("L", (4, 1), bytes(v))                             # noqa: E731
        a, b = [im(100, 10, 50, 90), im(100, 90, 50, 90)], [im(10, 90, 50, 95), im(12, 10, 50, 95)]
        self.assertEqual(self.m.constant(a, b), 0.25)
        self.assertEqual(self.m.constant(b, a), 0.25)
        self.assertEqual(self.m.constant(a[:1], b[:1]), 0.5)

    def test_monde(self):
        """Salle tournée d'un quart de tour, comme les placements du jeu."""
        p = self.m.monde({"pos": (10.0, 2.0, 20.0), "ang": (0, 0x4000, 0)}, 5.0, 1.0, 0.0)
        for v, w in zip(p, (10.0, 3.0, 15.0)):
            self.assertAlmostEqual(v, w, 4)

    def test_fiches(self):
        o, e = bytearray(0x44), bytearray(0x48)
        struct.pack_into("<H", o, 0, 0x221); struct.pack_into("<H", o, 0xC, 7); struct.pack_into("<3f", o, 0x10, 1, 2, 3)
        struct.pack_into("<H", e, 0, 0xDD); struct.pack_into("<H", e, 0xC, 8); struct.pack_into("<3f", e, 0x14, 4, 5, 6)
        self.assertEqual(self.m.fiches(bytes(o) * 2, False), [(0x221, 7, 1.0, 2.0, 3.0)] * 2)
        self.assertEqual(self.m.fiches(bytes(e), True), [(0xDD, 8, 4.0, 5.0, 6.0)])

    def test_placements_quete(self):
        """Fichier de quête : seuls les blocs de l'étage demandé, objets et ennemis séparés."""
        o, e = bytearray(0x44), bytearray(0x48)
        struct.pack_into("<H", o, 0, 0x221); struct.pack_into("<3f", o, 0x10, 1, 2, 3)
        struct.pack_into("<H", e, 0, 0xD4); struct.pack_into("<3f", e, 0x14, 4, 5, 6)
        bloc = lambda genre, etage, b: struct.pack("<4I", genre, 16 + len(b), etage, len(b)) + bytes(b)      # noqa: E731
        dat = bloc(1, 7, o) + bloc(2, 7, e * 2) + bloc(1, 6, o * 3) + bytes(16)
        self.assertEqual(self.m.placements_quete(dat, 7), ([(0x221, 0, 1.0, 2.0, 3.0)], [(0xD4, 0, 4.0, 5.0, 6.0)] * 2))
        self.assertEqual([len(x) for x in self.m.placements_quete(dat, 6)], [3, 0])
        self.assertEqual(self.m.placements_quete(dat, 5), ([], []))

    def test_points(self):
        """Déclencheurs d'abord ; tout est au sol ; rien hors du sol ; voisins à 13 et 25 unités."""
        m, salles = self.m, {1: {"id": 1, "pos": (0.0, 0.0, 0.0), "ang": (0, 0, 0)}}
        pts = m.points(salles, SOL, [(0x221, 1, 0.0, 0.0, 90.0), (m.DECLENCHEUR, 1, 10.0, 0.0, -20.0), (0x88, 1, 900.0, 0.0, 0.0)], [])
        self.assertEqual(pts[0], (10.0, 5.0, -20.0))
        self.assertTrue(all(p[1] == 5.0 and abs(p[0]) <= 100 for p in pts))
        self.assertEqual({round(math.dist(p, (0, 5.0, 0))) for p in m.voisins(SOL, (0.0, 5.0, 0.0))}, {13, 25})

    def test_flycast_isole(self):
        """Jamais le dossier personnel de Flycast."""
        src = (REPO / "tests" / "jeu" / "ta340.py").read_text(encoding="utf-8")
        self.assertIn("base-essai", src)
        self.assertNotIn('FLYCAST / "base"', src)


if __name__ == "__main__":
    unittest.main()
