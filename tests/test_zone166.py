"""Phase 166, Jungle Nord et Centre de contrôle : menu du guide, lumière par carte, ennemis au plafond, réglages."""
import os
import struct
import sys
import unittest
from unittest import mock

from common import exe, tool
from test_zone164 import Parcours as P164


class Zones(unittest.TestCase):
    run_label = P164.run_label

    @classmethod
    def setUpClass(cls):
        cls.z = tool("zone166")
        z4 = cls.z.zone164
        cls.z144 = z4.zone144
        cls.z144.OPS.update(z4.OPS)
        cls.rom = bytes(0x10000) + exe()
        cls.routes = z4.ROUTES + cls.z.NORTH + cls.z.CCA
        with mock.patch.multiple(z4, ROUTES=cls.routes, guide=cls.z.guide):
            cls.code, cls.table = z4.script([(100 * k, -5, 7) for k in range(10)])
        cls.labels = {i: v for i, (v,) in enumerate(struct.iter_unpack("<I", cls.table)) if v != 0xFFFFFFFF}

    def floor(self, picks, rand=0):
        out, _regs = self.run_label(110, picks, rand)
        self.assertEqual([n for n, _ in out].count("mesend"), 1)                    # bulle fermée une fois
        return next((v for n, v in out if n == "étage"), None)

    def test_menu(self):
        k = 0
        for area, (_name, n) in enumerate(self.z.AREAS):
            self.choices = n
            for j in range(n):
                self.assertEqual(self.floor([area, j]), self.routes[k][0])
                self.assertEqual(self.floor([area, n], j), self.routes[k][0])       # au hasard
                k += 1
            self.assertIsNone(self.floor([area, n + 1]))                            # rester
        self.assertEqual(k, 10)
        self.assertIsNone(self.floor([3]))

    def test_etages(self):
        floors = [r[0] for r in self.routes]
        self.assertEqual(len(set(floors)), 10)
        self.assertFalse(set(floors) & {0, 11, 12, 13, 14, 15})                     # ville, boss, salon
        self.assertEqual({r[1] for r in self.routes}, set(range(len(self.z.LIGHTS))))
        self.assertEqual(len(self.z.MAPS) + 1, len(self.z.LIGHTS))

    def test_plafond(self):
        e = tool("enemy154b")

        def foe(t, p1):
            x = bytearray(0x48)
            struct.pack_into("<H", x, 0, t)
            struct.pack_into("<f", x, 0x2C, p1)
            return e.aloft(bytes(x))
        self.assertEqual([foe(0xD4, p) for p in (0, 0.5, 1, 1.9, 2, 2.9, 3)], [False, False, True, True, False, False, True])
        self.assertTrue(foe(0xD9, 0))
        self.assertFalse(foe(0xD5, 1))

    def test_lumiere(self):
        light = struct.pack("<17f", *[0.5] * 17) * 0x60
        z = self.z.zone152
        self.assertIn("ext152_gc_light[2 * 17]", z.gc_light_source(light)[0])
        src, shown = z.gc_light_source(light, self.z.LIGHTS)
        self.assertIn("ext152_gc_light[8 * 17]", src)
        self.assertEqual([k for k, _ in shown], [0x1A, 0x4A, 0x1A, 0x4A, 0x18, 0x48, 0x17, 0x47])

    def test_reglages_par_defaut(self):
        z = self.z.zone154
        self.assertEqual((z.EXTRA_MAPS, z.LIGHT_ZONES, len(self.z.zone164.ROUTES)), ([], [], 4))


SCENE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "disc/extract/files/Scene")


@unittest.skipUnless(os.path.isdir(SCENE), "fichiers GC absents")
class PremierBloc(unittest.TestCase):
    """Aucun pointeur d'une carte convertie ne vise la position 0 : il ne serait pas relogé."""

    def test_premier_bloc(self):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
        from convert import maps

        def rd(n):
            with open(os.path.join(SCENE, n), "rb") as f:
                return f.read()
        for base in ("map_jungle01_00", "map_jungle04_00"):
            n, d, _ = maps.convert_nrel(rd(base + "n.rel"))
            for x, kinds in ((n, ("statics", "motions")), (d, ("statics",))):
                objs = [e[0] for s in maps.read_dc_nrel(x)["sections"] for k in kinds for e in s[k]]
                self.assertTrue(objs)
                self.assertNotIn(0, objs)
            for fn, suffix in ((maps.convert_crel, "c.rel"), (maps.convert_rrel, "r.rel")):
                x = fn(rd(base + suffix))
                x = x[0] if isinstance(x, tuple) else x
                self.assertEqual(x[:maps.HEAD], bytes(maps.HEAD))


del P164
if __name__ == "__main__":
    unittest.main()
