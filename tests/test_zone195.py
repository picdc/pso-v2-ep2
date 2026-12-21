"""Phase 195 (docs/dc/315-progression.md) : garde de l'arène d'Olga Flow. Liaison et mots détournés."""
import unittest

from common import REPO, u32
from test_code_machine import extension, needs_build

# mot détourné -> (valeur d'origine, symbole) : slot do_warp (+0x54) de TObjAreaWarp et de TObjAreaWarpForest
WORDS = {0x8C270634: (0x8C0895A4, "_ext195_do_warp"), 0x8C2705DC: (0x8C089904, "_ext195_do_warp_forest")}


@needs_build
class Liaison(unittest.TestCase):
    def test_mots(self):
        e = extension("zone195")
        self.assertEqual(dict(e["hooks"]), {a: e["sym"][s] for a, (_v, s) in WORDS.items()})
        for a, (v, _s) in WORDS.items():
            self.assertEqual(u32(a), v, hex(a))
        self.assertLess(len(e["payload"]) + e["bss"], 0x200)


class Source(unittest.TestCase):
    def test_masque(self):
        """Masque du téléporteur principal : les drapeaux du GC, dans ext/zone190 (doc 315a)."""
        s = (REPO / "ext" / "zone190" / "zone190.cpp").read_text(encoding="utf-8")
        for n in ("0x4B", "0x4C", "0x4D", "0x4E", "0x4F", "0x50"):
            self.assertIn(f"flag({n})", s)
        self.assertIn("main_warp_unlocked = ext190_ep2_mask();", s)


if __name__ == "__main__":
    unittest.main()
