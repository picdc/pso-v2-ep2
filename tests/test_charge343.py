"""Phase 343 (docs/dc/542-charge-memoire.md) : banc de charge de la mémoire, parties sans émulateur."""
import importlib.util
import re
import shutil
import sys
import unittest

from common import REPO


@unittest.skipUnless(shutil.which("sh-elf-as"), "sh-elf-as absent")
class Sonde(unittest.TestCase):
    def test_assemblage(self):
        sys.path.insert(0, str(REPO / "tests" / "jeu"))
        self.addCleanup(sys.path.remove, str(REPO / "tests" / "jeu"))
        spec = importlib.util.spec_from_file_location("charge343", REPO / "tests" / "jeu" / "charge343.py")
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        code, sym = m.assembler()
        self.assertEqual(sym["sy"], 0)
        self.assertEqual(len(code), sym["copie"])
        self.assertEqual(sym["copie"] % 4, 0)                      # la copie de THeap_heap_alloc suit, alignée
        self.assertLess(len(code) + 68, 0x1000)                    # avant l'état, en 8DF41000

    def test_ecritures(self):
        """Le banc n'écrit des PV que chez les monstres encore dans la liste du jeu."""
        s = (REPO / "tests" / "jeu" / "charge343.py").read_text()
        self.assertRegex(s, re.escape("if L[o] and m.read16(o + {d['pv']}) > 0 then"))


    def test_trajet_camera(self):
        """Chaque téléportation du banc est suivie de suivre() : le trajet de la caméra ne compte pas dans ta (doc 548)."""
        s = (REPO / "tests" / "jeu" / "charge343.py").read_text()
        for bout in s.split("self.aller_a(")[1:]:
            self.assertIn("self.suivre(", bout[:200])


if __name__ == "__main__":
    unittest.main()
