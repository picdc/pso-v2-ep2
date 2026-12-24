"""Phase 338 (docs/dc/498-olga-restes.md) : découpe des objets compilés de la salle 2 d'Olga Flow."""
import functools
import struct
import unittest

from common import REPO, needs, tool
from test_nappe309 import Decoupe as Nappe

ARENA = REPO / "disc" / "extract" / "files" / "Scene" / "map_boss06n.rel"
BUDGET = 0xE0000


class Decoupe(unittest.TestCase):
    @functools.lru_cache(None)
    def maps(self):
        z = tool("zone193")
        from convert import cull, maps
        how = [int(x) for x in z.SPLIT.split(",")]
        d = ARENA.read_bytes()
        return cull, [maps.convert_nrel(d, opts=maps.Opts(direct_budget=BUDGET, split_big=s, split_direct=s)) for s in (None, how)]

    @needs(ARENA)
    def test_memes_triangles(self):
        """n.rel et d.rel ensemble : aucun triangle perdu, aucun ajouté, à l'arrondi du recentrage près."""
        _cull, (a, b) = self.maps()
        t = Nappe.triangles
        x, y = (t(self, m[0]) + t(self, m[1]) for m in (a, b))
        self.assertGreater(sum(x.values()), 15000)
        self.assertEqual(sum(x.values()), sum(y.values()))
        self.assertLess(sum((x - y).values()), sum(x.values()) * 0.02)

    @needs(ARENA)
    def test_spheres(self):
        """Salle 2 : les morceaux compilés ont tous une sphère, posée dans leur modèle et non à l'origine de la salle."""
        cull, (_a, b) = self.maps()
        n, _ = cull.add_direct_radii(b[0], b[1])
        sec = struct.unpack_from("<I", n, struct.unpack_from("<I", n, len(n) - 16)[0] + 8)[0] + 0x3C
        first, count = struct.unpack_from("<I", n, sec + 0x24)[0], struct.unpack_from("<I", n, sec + 0x30)[0]
        r = [struct.unpack_from("<f", n, first + 0xC * j + 4)[0] for j in range(count)]
        self.assertGreater(count, 60)
        self.assertTrue(all(x > 0 for x in r))
        self.assertLess(sorted(r)[count // 2], 400)


if __name__ == "__main__":
    unittest.main()
