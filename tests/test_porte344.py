"""Phase 344 (docs/dc/543-ecarts-392.md) : porte à faisceau 0x0202, lampes et faisceau à deux faces, faisceau sans blocage au bord."""
import pathlib
import subprocess
import sys
import tempfile
import unittest

from common import REPO

sys.path[:0] = [str(REPO / "tools"), str(REPO / "tools/dc")]
from convert import bml, gsl  # noqa: E402
import enemy154b  # noqa: E402
import zone163  # noqa: E402

GC = REPO / "disc/extract/files"


@unittest.skipUnless((GC / enemy154b.GSL).exists(), "fichiers GC absents")
class Porte(unittest.TestCase):
    def conv(self, d, *a):
        d = pathlib.Path(d)
        src = {e.name: e for e in gsl.read((GC / enemy154b.GSL).read_bytes())}["bm_obj_beamdoa.bml"].payload()
        (d / "a.bml").write_bytes(src)
        subprocess.run([sys.executable, "-I", str(REPO / "tools/convert/cli.py"), "conv", str(d / "a.bml"), str(d / "b.bml"), *a],
                       check=True, capture_output=True)
        return [e.payload() for e in bml.read((d / "b.bml").read_bytes(), False).entries]

    def test_modele(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = self.conv(d), self.conv(d, *zone163.DOOR_BOTH)
        self.assertEqual(a[0], b[0])                             # le cadre ne change pas
        self.assertEqual(len(a[1]), len(b[1]))
        diff = [(x ^ y, y & 0x10) for x, y in zip(a[1], b[1]) if x != y]
        self.assertEqual(diff, [(0x10, 0x10)] * 12)              # trois bandes par lampe au plus, une pour le faisceau
        c = zone163.free_beam(b[1])
        self.assertEqual([(x, y) for x, y in zip(b[1], c) if x != y], [(0x34, 0x04)])
        with self.assertRaises(SystemExit):
            zone163.free_beam(c)


if __name__ == "__main__":
    unittest.main()
