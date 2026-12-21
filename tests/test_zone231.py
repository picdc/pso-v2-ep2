"""Phase 231 : le Morfos dans les Fonds marins bas (tools/dc/zone231.py, ext/zone231, docs/dc/351-morfos.md)."""
import functools
import struct
import unittest

from common import REPO, tool


@functools.lru_cache(None)
def z():
    return tool("zone231")


class Outil(unittest.TestCase):
    def test_sons(self):
        """Sons du Morfos à partir de SE_BASE (0x66), dans les muets de la Tour, sans les numéros du Dolmolm ni ceux d'Objets."""
        first, n = z().se_first(), len(z().enemy231.se_ids())
        mine = set(range(first, first + n))
        self.assertEqual((first, n), (0x66, 6))
        self.assertLessEqual(mine, set(z().zone184.SE_MUTE))
        self.assertFalse(mine & set(range(0x60, 0x66)))           # Dolmolm (230)
        self.assertFalse(mine & set(range(0x50, 0x57)))           # Objets (215)
        self.assertLessEqual(max(mine), 0x6F)                     # 0x66..0x6F réservés au Morfos

    def test_chaine(self):
        """Init de la 215 puis Morfos, au bas seulement (variantes 21, 22) ; libération dans l'ordre inverse."""
        src = (REPO / "ext" / "zone231" / "zone231.cpp").read_text(encoding="utf-8")
        init = src[src.index("void ext231_area_init"):src.index("void ext231_area_release")]
        rel = src[src.index("void ext231_area_release"):]
        self.assertLess(init.index("ext215_area_init();"), init.index("ext231_morfos_load_assets();"))
        self.assertLess(rel.index("ext231_morfos_release_assets();"), rel.index("ext215_area_release();"))
        self.assertIn("#define VAR_FIRST 21", src)
        self.assertIn("#define VAR_LAST 22", src)

    def test_placements(self):
        """Le Morfos passe dans les placements une fois configuré."""
        z199 = z().zone199
        live, later = dict(z199.LIVE), dict(z199.LATER)
        try:
            for t in (0xDD, 0xDE):
                if t in z199.LATER:
                    z199.LIVE[t] = z199.LATER.pop(t)
            e = b"".join(struct.pack("<H", t) + bytes(0x46) for t in (0xDE, 0xDF, 0xDD))
            got = z199.live_only(e)
            self.assertEqual([struct.unpack_from("<H", got, i)[0] for i in range(0, len(got), 0x48)], [0xDE, 0xDF, 0xDD])
        finally:
            z199.LIVE.clear(); z199.LIVE.update(live)
            z199.LATER.clear(); z199.LATER.update(later)


if __name__ == "__main__":
    unittest.main()
