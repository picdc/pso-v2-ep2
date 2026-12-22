"""Phase 233 : cartes _02 du Temple et du Vaisseau (tools/dc/zone233.py, docs/dc/353-temple-vaisseau-02.md)."""
import functools
import re
import unittest

from common import REPO, tool


@functools.lru_cache(None)
def z():
    return tool("zone233")


class Outil(unittest.TestCase):
    def test_variantes(self):
        """Variantes 23 à 26, à la suite des Fonds marins ; lumières des zones GC 0x13 à 0x16."""
        self.assertEqual(z().FIRST, 23)
        self.assertEqual(z().FIRST, z().zone199.FIRST + 4)
        self.assertEqual(z().MAPS, ["map_ruins01_02", "map_ruins02_02", "map_space01_02", "map_space02_02"])
        self.assertEqual(z().LIGHTS, [0x13, 0x14, 0x15, 0x16])

    def test_init_de_zone(self):
        """Les init des phases 175 et 182 acceptent les nouvelles variantes ; les noms suivent."""
        t = (REPO / "ext" / "zone175" / "zone175.cpp").read_text(encoding="utf-8")
        s = (REPO / "ext" / "zone182" / "zone182.cpp").read_text(encoding="utf-8")
        self.assertIn("#define VAR_02 23 ", t)
        self.assertIn("#define VAR_02 25 ", s)
        n = int(re.search(r"#define VAR_NAMES (\d+) ", t).group(1))
        self.assertGreaterEqual(n, 27)                   # 27 : Côte de nuit (phase 249)
        for src, flag in ((t, "temple_on"), (s, "space_on")):
            self.assertIn(f"{flag} = (v >= VAR_ALPHA && v <= VAR_LAST) || v == VAR_02 || v == VAR_02 + 1;", src)

    def test_pas_de_jeu_libre(self):
        """Le GC n'a pas de placements _02 en jeu libre : la table des étages de la phase 190 ne change pas."""
        for floor, (first, maps) in z().zone190.MAPS.items():
            self.assertFalse(set(maps) & set(z().MAPS), floor)


if __name__ == "__main__":
    unittest.main()
