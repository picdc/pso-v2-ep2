"""Phase 332 (docs/dc/492-ciel-barba-ray.md) : calottes du ciel de Barba Ray à deux faces, le reste du tunnel inchangé."""
import pathlib
import subprocess
import sys
import tempfile
import unittest

from common import REPO

sys.path.insert(0, str(REPO / "tools"))
from convert import bml  # noqa: E402

GC = REPO / "disc/extract/files/bm_obj_boss7_common.bml"


@unittest.skipUnless(GC.exists(), "fichiers GC absents")
class Ciel(unittest.TestCase):
    def conv(self, d, *a):
        out = pathlib.Path(d) / "x.bml"
        subprocess.run([sys.executable, "-I", str(REPO / "tools/convert/cli.py"), "conv", str(GC), str(out), *a], check=True, capture_output=True)
        return {e.name: e.payload() for e in bml.read(out.read_bytes(), False).entries}

    def test_faces(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = self.conv(d), self.conv(d, "--double-names", "bosstenkyu")
        self.assertEqual(list(a), list(b))
        sky = [n for n in a if "bosstenkyu" in n and n.endswith("j")]
        self.assertEqual(len(sky), 3)
        for n in a:
            diff = [(i, x, y) for i, (x, y) in enumerate(zip(a[n], b[n])) if x != y]
            self.assertEqual(len(a[n]), len(b[n]), n)
            if n in sky:                                     # une bande par calotte : le seul bit 0x10
                self.assertEqual([(x ^ y, y & 0x10) for _i, x, y in diff], [(0x10, 0x10)], n)
            else:
                self.assertEqual(diff, [], n)

    def test_chaine(self):
        self.assertIn('"--double-names", "bosstenkyu"', (REPO / "tools/dc/zone173.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
