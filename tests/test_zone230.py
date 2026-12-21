"""Phase 230 : Dolmolm et Dolmdarl dans les Fonds marins (tools/dc/zone230.py, ext/zone230, docs/dc/350-dolmolm-fonds-marins.md)."""
import functools
import re
import struct
import unittest

from common import REPO, tool


@functools.lru_cache(None)
def z():
    return tool("zone230")


class Outil(unittest.TestCase):
    def test_sons(self):
        """Six sons du Dolmolm à la place de six sons muets de la Tour ; même premier numéro dans l'extension."""
        src = (REPO / "ext" / "zone230" / "zone230.cpp").read_text(encoding="utf-8")
        self.assertEqual(int(re.search(r"#define DOLM_SE (0x[0-9A-Fa-f]+)", src)[1], 16), 0x30000 | z().SE_FIRST)
        self.assertEqual(len(z().SE_IDS), 6)
        self.assertLessEqual(set(range(z().SE_FIRST, z().SE_FIRST + 6)), set(z().zone184.SE_MUTE))

    def test_fiches(self):
        """Fiches GC de l'épisode II : Dolmolm 0x4F / 0x54 / 0x4E, Dolmdarl 0x50 / 0x55 / 0x4F."""
        src = (REPO / "ext" / "zone230" / "zone230.cpp").read_text(encoding="utf-8")
        self.assertIn("gc_stats[2] = { 0x4F, 0x50 }, gc_attack[2] = { 0x54, 0x55 }, gc_resist[2] = { 0x4E, 0x4F };", src)
        dolm = (REPO / "ext" / "enemy145" / "dolmolm.cpp").read_text(encoding="utf-8")
        for k in ("stats", "attack", "resist", "move"):
            self.assertIn(f"long ext145_bp_{k}[2] = ", dolm)
            self.assertIn(f"(ext145_bp_{k}[k])", dolm)

    def test_placements(self):
        """Le Dolmolm passe dans les placements ; les familles d'Objets restent à venir."""
        z199 = z().zone199
        live, later = dict(z199.LIVE), dict(z199.LATER)
        try:
            z199.LIVE[0xDD] = z199.LATER.pop(0xDD)
            e = b"".join(struct.pack("<H", t) + bytes(0x46) for t in (0xDD, 0xDB, 0xDF, 0xDE, 0xE0))
            got = z199.live_only(e)
            self.assertEqual([struct.unpack_from("<H", got, i)[0] for i in range(0, len(got), 0x48)], [0xDD, 0xDF])
        finally:
            z199.LIVE.clear(); z199.LIVE.update(live)
            z199.LATER.clear(); z199.LATER.update(later)

    def test_chaine(self):
        """Init des Fonds marins puis Dolmolm (variantes 19 à 22) ; libération dans l'ordre inverse."""
        src = (REPO / "ext" / "zone230" / "zone230.cpp").read_text(encoding="utf-8")
        init = src[src.index("void ext230_area_init"):src.index("void ext230_area_release")]
        rel = src[src.index("void ext230_area_release"):]
        self.assertLess(init.index("ext199_area_init();"), init.index("ext145_dolm_load_assets();"))
        self.assertLess(rel.index("ext145_dolm_release_assets();"), rel.index("ext199_area_release();"))
        self.assertIn("#define VAR_FIRST 19", src)
        self.assertIn("#define VAR_LAST 22", src)
        self.assertIn('e->variant ? "Dolmdarl" : "Dolmolm"', src)


if __name__ == "__main__":
    unittest.main()
