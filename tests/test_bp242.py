"""Phase 242 : fiches des monstres de l'épisode 1 du GC, par difficulté (tools/dc/bp242.py, docs/dc/358)."""
import functools
import random
import unittest

from common import CDI, REPO, needs, tool

GC = REPO / "disc" / "extract" / "files"


class Tranches(unittest.TestCase):
    def test_couverture(self):
        """Les seize tranches couvrent le fichier une fois, sans recouvrement."""
        b = tool("bp242")
        seen = bytearray(b.SIZE)
        for d in range(4):
            for a, z in b.slices(d):
                for i in range(a, z):
                    seen[i] += 1
        self.assertEqual(set(seen), {1})

    def test_fusion(self):
        """Difficultés données : octets du GC ; les autres : du disque. Contrôle des erreurs."""
        b = tool("bp242")
        r = random.Random(242)
        dc, gc = bytes(r.randrange(256) for _ in range(b.SIZE)), bytes(r.randrange(256) for _ in range(b.SIZE))
        for difs in ([], [3], [0, 2], [0, 1, 2, 3]):
            out = b.merge(dc, gc, difs)
            self.assertEqual(b.check(out, dc, gc, difs), [])
        self.assertEqual(b.merge(dc, gc, [0, 1, 2, 3]), gc)
        self.assertEqual(b.merge(dc, gc, []), dc)
        self.assertEqual(len(b.check(b.merge(dc, gc, [3]), dc, gc, [2])), 8)
        with self.assertRaises(ValueError):
            b.merge(dc[:-1], gc, [0])


@needs(CDI, GC / "BattleParamEntry.dat")
class Disque(unittest.TestCase):
    @functools.cached_property
    def iso(self):
        import sys
        sys.path.insert(0, str(REPO / "tools" / "dc"))
        import cdi_iso
        return cdi_iso.CdiIso(str(CDI))

    def test_ultimate(self):
        """Ultimate GC seul : PV du 0x49 hors ligne 4550 (EP) → 1900 (GC) ; Normal inchangé (180)."""
        import struct
        b = tool("bp242")
        f = b.files(self.iso, GC, [3])
        off = f["/PSO/BATTLEPARAMENTRY.DAT"]
        self.assertEqual(struct.unpack_from("<H", off, (3 * 0x60 + 0x49) * 0x24 + 6)[0], 1900)
        self.assertEqual(struct.unpack_from("<H", off, 0x49 * 0x24 + 6)[0], 180)
        dc = self.iso.read_file("/PSO/BATTLEPARAMENTRY.DAT")
        self.assertEqual(struct.unpack_from("<H", dc, (3 * 0x60 + 0x49) * 0x24 + 6)[0], 4550)
        self.assertEqual(b.files(self.iso, GC, []), {})


if __name__ == "__main__":
    unittest.main()
