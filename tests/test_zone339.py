"""Phase 339 (docs/dc/499-seabed-02.md) : map_seabed01_02, variante 28, reçoit partout ce qu'ont les Fonds marins hauts."""
import re
import unittest

from common import REPO, tool

SRC = REPO / "ext"


class Variante(unittest.TestCase):
    def test_carte(self):
        z = tool("zone249")
        self.assertEqual((z.SEABED, z.SEABED_VARIANT, z.SEABED_LIGHT), (("map_seabed01", "map_seabed01_02"), 28, 0x1C))
        self.assertEqual(z.quest216.GC_AREAS[(0x1C, 2)], (0x12, 28))

    def test_partout(self):
        """Chaque fichier qui reconnaît les Fonds marins par leur variante connaît aussi la 28 et la 29 (phase 381)."""
        for d in ("zone199", "zone230", "zone215"):
            self.assertIn("|| v == VAR_UPPER_02 || v == VAR_LOWER_02;", (SRC / d / f"{d}.cpp").read_text(encoding="utf-8"), d)
        self.assertIn("v == 28", (SRC / "terminal335" / "terminal335.cpp").read_text(encoding="utf-8"))
        self.assertIn("v == 28", (SRC / "regles352" / "regles352.cpp").read_text(encoding="utf-8"))
        doors = (SRC / "doors336" / "doors336.cpp").read_text(encoding="utf-8")
        self.assertIn("ext166_variant() <= VAR_LAST) || ext166_variant() == VAR_LOWER_02 ? \"zone336_bas.pvm\"", doors)
        names = (SRC / "zone175" / "zone175.cpp").read_text(encoding="utf-8")
        table = names[names.index("area_names[VAR_NAMES] = {"):]
        self.assertEqual(re.findall(r'"([^"]+)"', table[:table.index("};")])[28], "Seabed Upper")


if __name__ == "__main__":
    unittest.main()
