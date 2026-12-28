"""Phase 231 : le Morfos dans les Fonds marins bas (tools/dc/zone231.py, ext/zone231, docs/dc/351-morfos.md)."""
import functools
import struct
import unittest

from common import BASE, REPO, tool
from test_code_machine import USER, Machine, Script, extension, needs_build, needs_qemu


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


@functools.lru_cache(None)
def built():
    e = extension("zone231")
    img = bytearray(e["exe"])
    for a, v in e["hooks"]:
        struct.pack_into("<I", img, a - BASE, v)
    return bytes(img), {e["base"]: e["payload"] + bytes(e["bss"])}, {k.lstrip("_"): v for k, v in e["sym"].items()}


@needs_qemu
@needs_build
class Chargement(unittest.TestCase):
    """Phase 447 (doc 614) : le Morfos est chargé en bas, et partout où un étage de quête en place ; jeu libre inchangé."""
    BAS = (21, 22, 29)

    def calls(self, variant, quest=0, floor=10, morfos=()):
        """[chargé, libéré, init 215, libération 215] après l'entrée, puis après la sortie."""
        img, seg, sym = built()
        c = sym["ext231_test_calls"]
        s = Script().w32(sym["ext167_test_variant"], variant)
        for k in range(4):
            s.w32(c + 4 * k, 0)
        s.w32(0x8C527F44, quest).w32(0x8C45C904, floor).w32(0x8C47F754, USER)          # un placement par étage
        for f in range(18):
            s.w32(0x8C47F7A0 + 4 * f, 1).w32(USER + 0x48 * f, 0xDE if f in morfos else 0xDD)
        for n in ("init", "release"):
            s.call(sym[f"ext231_area_{n}"], keep=False)
            s.dump(c, 16)
        return [list(struct.unpack("<4i", x)) for x in Machine(img, {}, seg).run(s)]

    def test_jeu_libre(self):
        """Hors quête de l'épisode 2, seule la carte compte, même si l'étage place des Morfos."""
        for quest in (0, 1, 3):
            for v in range(30):
                n = int(v in self.BAS)
                self.assertEqual(self.calls(v, quest, morfos=(10,)), [[n, 0, 1, 0], [n, n, 1, 1]], (quest, v))

    def test_quete(self):
        for v in (19, 20, 28):
            self.assertEqual(self.calls(v, 2, morfos=(10,)), [[1, 0, 1, 0], [1, 1, 1, 1]], v)
            self.assertEqual(self.calls(v, 2, morfos=(9, 11)), [[0, 0, 1, 0], [0, 0, 1, 1]], v)
        for v in self.BAS:
            self.assertEqual(self.calls(v, 2, morfos=(10,)), [[1, 0, 1, 0], [1, 1, 1, 1]], v)      # une seule fois


if __name__ == "__main__":
    unittest.main()
