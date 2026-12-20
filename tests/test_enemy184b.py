"""Phase 184, lot B, Recobox et Recons : essai qemu des classes, tables et modèle tirés du disque GC."""
import pathlib
import re
import struct
import tempfile
import unittest

from common import REPO, tool
from test_code_machine import WORK_B, needs_build, quiet

GC = REPO / "disc" / "extract" / "files"
SRC = REPO / "ext" / "enemy184b"


class Enemy184b(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = tool("enemy184b")

    @needs_build
    def test_selftest(self):
        with quiet():
            res = self.m.selftest_one(WORK_B / "s184b")
        self.assertIsInstance(res, tuple, res)
        cases, _stubs, want = res
        self.assertEqual([c for c, _ok in cases], list(range(1, want + 1)))
        self.assertEqual([c for c, ok in cases if not ok], [])

    def test_sources(self):
        """Ids de sons et indices de combat : lignes lues par l'outil et tables du C++ d'accord."""
        text = (SRC / "recobox.cpp").read_text()
        ids = [int(x, 16) for x in self.m.tag("se184b")]
        found = re.findall(r"SE_BASE \+ (\d+)\)\s*// GC (0x[0-9A-F]+)", text)
        self.assertEqual([(int(k), int(gc, 16)) for k, gc in found], list(enumerate(ids)))
        self.assertEqual([b - a for a, b in zip(ids, self.m.se_ids())], [0x28] * 10)
        self.assertEqual(self.m.se_base(), 0x30029)
        bp = (SRC / "bp184b.cpp").read_text()
        a = [int(x, 16) for x in re.search(r"@bp184b (.+)", bp).group(1).split()]
        b = [int(x, 16) for x in re.search(r"bp_index\[\w+\] = \{ (.+) \}", bp).group(1).split(",")]
        self.assertEqual(a, b)

    def test_refuses_repo(self):
        with self.assertRaises(SystemExit), quiet():
            import sys
            old, sys.argv = sys.argv, ["enemy184b.py", "--data", str(SRC / "x"), "--gc-files", str(GC)]
            try:
                self.m.main()
            finally:
                sys.argv = old

    @unittest.skipUnless((GC / "gsl_jungle07.gsl").exists(), "disque GC absent")
    def test_gc_data(self):
        with tempfile.TemporaryDirectory() as d:
            heap, vram = self.m.build_data(pathlib.Path(d), GC, lambda s: None)
            src = (pathlib.Path(d) / "gc_data184b.cpp").read_text()
            self.assertTrue((pathlib.Path(d) / self.m.DC_BML).stat().st_size < 64 * 1024)
        self.assertEqual((heap, vram), (32696, 41024))
        _src, shown, pt = self.m.data_source(GC)
        self.assertEqual([(s[3], e) for _d, _k, s, e in shown],                # PV et expérience, boîte puis Recon
                         [(630, 12), (75, 2), (1228, 55), (490, 42), (1632, 109), (855, 100), (3075, 310), (1688, 195)])
        self.assertEqual([struct.pack("<4I", *r[:4]).split(b"\0")[0] for r in pt], list(self.m.PTCL_NAMES))
        self.assertIn("ext184b_ptcl_table_gc[76]", src)
        self.assertIn("ext184b_bp_table_gc[328]", src)


if __name__ == "__main__":
    unittest.main()
