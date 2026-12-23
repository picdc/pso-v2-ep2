"""Phase 331 (docs/dc/491-eau.md) : bruit de l'eau du GC cuit dans la texture."""
import struct
import sys
import types
import unittest

from common import REPO

sys.path.insert(0, str(REPO / "tools"))
from convert import bruit, gvm2pvm, gvr, pvr  # noqa: E402


class Bruit(unittest.TestCase):
    def test_effets(self):
        info = bytearray(512)
        info[8 * 3:8 * 3 + 8] = bytes((1, 10, 20, 0, 8, 8, 30, 2))
        info[8 * 4:8 * 4 + 8] = bytes((0, 9, 9, 0, 1, 0, 30, 5))
        ind = b"ind0" + struct.pack(">I", 2) + struct.pack(">HBBB3x", 0x21, 1, 0, 3) + struct.pack(">HBBB3x", 0x22, 1, 1, 4)
        self.assertEqual(bruit.read_effects(ind, bytes(info)), {0x21: (0, 2, 10, 20, 30), 0x22: (1, 5, 0, 0, 0)})

    def test_deplacement(self):
        """Bruit nul : texture intacte. Bruit constant d : texture décalée de d en s et en t, avec répétition."""
        w = 128
        src = bytes(v for y in range(w) for x in range(w) for v in (x, y, x ^ y, 255))
        self.assertEqual(bruit.bake(w, w, src, [0] * 4096, 1), src)
        for d in (1, 37, 200):
            out = bruit.bake(w, w, src, [d] * 4096, 0)
            self.assertEqual(out, bytes(v for y in range(w) for x in range(w)
                                        for v in ((x + d) % w, (y + d) % w, (x + d) % w ^ (y + d) % w, 255)), d)

    def test_onde(self):
        n = bruit.waved([100] * 4096, 10, 20, 90)
        self.assertEqual([n[64 * y + x] for x, y in ((0, 0), (1, 0), (3, 0), (0, 1), (1, 1))], [100, 110, 90, 120, 130])
        n = bruit.waved([100] * 4096, 10, 20, 90, 90)
        self.assertEqual([n[0], n[1], n[2]], [130, 120, 110])
        self.assertEqual((min(bruit.waved([0] * 4096, 50, 50, 30)), max(bruit.waved([255] * 4096, 50, 50, 30))), (0, 254))

    def test_choix(self):
        """L'effet qui couvre le plus de points ; une texture surtout dessinée sans bruit ou avec une réfraction reste intacte."""
        data = struct.pack(">IIIHHIIIHH", 0, 0, 0, 1, 0, 0, 0, 0, 2, 0)
        effects = {1: (0, 2, 0, 0, 0), 2: (1, 1, 0, 0, 0)}

        def entry(tex, points, key=None, flags=0):
            me = types.SimpleNamespace(state={8: tex}, prims=[(0x98, [None] * points)])
            objs[len(objs)] = ob = types.SimpleNamespace(model=types.SimpleNamespace(opaque=[], trans=[me]), child=None, sibling=None)
            self.assertIsNotNone(ob)
            return types.SimpleNamespace(flags=flags | (0x200 if key else 0), obj=len(objs) - 1,
                                         raw=struct.pack(">I", 16 * (key - 1) if key else 0))
        objs = {}
        ents = [entry(0, 10, 1), entry(0, 30, 2), entry(1, 10, 1), entry(1, 10), entry(2, 5, 1), entry(2, 9, 1, 0x80), entry(3, 4, 1)]
        m = types.SimpleNamespace(data=data, objects=objs, texnames=[(b"A", 0, 0), (b"b", 0, 0), (b"c", 0, 0), (b"", 0, 0)],
                                  sections=[types.SimpleNamespace(statics=ents, anims=[])])
        self.assertEqual(bruit.choose(m, effects), {"a": effects[2]})

    def test_taille(self):
        """Même format et même taille avec et sans bruit."""
        g = gvr.GvrTexture(32, 32, 0xE, 1, bytes(gvr.level_size(0xE, 32, 32) + 128 + 32 * 8))
        table = [[k] * 4096 for k in range(8)]
        a, _ = gvm2pvm.convert_texture(g)
        b, _ = gvm2pvm.convert_texture(g, levels=bruit.bake_levels(g, table, (0, 3, 5, 5, 30)))
        self.assertEqual((a.datafmt, len(pvr.build_pvrt(a))), (b.datafmt, len(pvr.build_pvrt(b))))


if __name__ == "__main__":
    unittest.main()
