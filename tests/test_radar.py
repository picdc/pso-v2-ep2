"""Radar (r.rel) : le rayon qui révèle une pièce est gardé, une pièce tournée est recentrée (défaut des images 152 à 168)."""
import math
import struct
import unittest

from common import REPO, needs, tool

SCENE = REPO / "disc" / "extract" / "files" / "Scene"
MAPS = [SCENE / f"map_{n}r.rel" for n in ("forest01", "jungle01_00", "jungle02_00", "jungle03_00", "jungle04_00", "jungle04_01",
                                          "jungle05_00", "boss05")]


def parts(d, e):
    root = struct.unpack_from(e + "I", d, len(d) - 16)[0]
    tab, _tl, n = struct.unpack_from(e + "3I", d, root)
    return [struct.unpack_from(e + "2H3f3i2fI", d, tab + 0x28 * k) for k in range(n)]


def model(d, obj):
    """(centre, sommets) du modèle chunk d'une pièce DC."""
    md = struct.unpack_from("<I", d, obj + 4)[0]
    vl, out = struct.unpack_from("<I", d, md)[0], []
    size = {34: 3, 35: 4, 41: 6, 42: 7}
    while d[vl] != 0xFF:
        head, count = struct.unpack_from("<2I", d, vl)
        out += [struct.unpack_from("<3f", d, vl + 8 + 4 * size[head & 0xFF] * k) for k in range(count >> 16)]
        vl += 4 + 4 * (head >> 16)
    return struct.unpack_from("<3f", d, md + 8), out


class Radar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tool("zone168")                                                             # met tools/ dans le chemin
        from convert import maps
        cls.maps = maps

    @needs(*MAPS)
    def test_rayons(self):
        for p in MAPS:
            src = p.read_bytes()
            out = self.maps.convert_rrel(src)[0]
            a, b = parts(src, ">"), parts(out, "<")
            self.assertEqual([x[9] for x in a], [x[9] for x in b], p.name)
            self.assertTrue(all(x[9] > 0 and x[8] == 0 for x in b), p.name)

    @needs(*MAPS)
    def test_piece_visible_de_partout(self):
        """Un joueur posé sur un sommet d'une pièce est toujours à moins de 650 de son origine, sinon le jeu ne la dessine pas."""
        for p in MAPS:
            d = self.maps.convert_rrel(p.read_bytes())[0]
            for x in parts(d, "<"):
                self.assertEqual(x[5:8][0::2], (0, 0))
                ctr, pts = model(d, x[10])
                self.assertTrue(pts)
                self.assertLess(max(math.hypot(v[0], v[2]) for v in pts), 650, (p.name, x[0]))

    @needs(*MAPS)
    def test_cote_recentree(self):
        d = self.maps.convert_rrel((SCENE / "map_jungle05_00r.rel").read_bytes())[0]
        rows = parts(d, "<")
        self.assertEqual({x[5:8] for x in rows}, {(0, 0, 0)})
        self.assertEqual(len({x[2:5] for x in rows}), 14)
        first = min(rows, key=lambda x: math.hypot(x[2] - 100, x[4] + 20) - x[9])   # départ de la Côte 1
        self.assertEqual(first[0], 1)
        for x in rows:
            self.assertEqual(model(d, x[10])[0], (0.0, 0.0, 0.0))

    def test_sens_de_rotation(self):
        """njRotateY : un quart de tour envoie +z sur +x et +x sur -z."""
        for v, w in (((0, 0, 1), (1, 0, 0)), ((1, 2, 0), (0, 2, -1))):
            for a, b in zip(self.maps._rot_y(v, 0x4000), w):
                self.assertAlmostEqual(a, b)


if __name__ == "__main__":
    unittest.main()
