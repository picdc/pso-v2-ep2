"""Phase 184, lot C, Epsilon et ses gardes : essai qemu des classes, tables tirées du disque GC, sources d'accord."""
import pathlib
import re
import struct
import tempfile
import unittest

from common import REPO, tool
from test_code_machine import WORK_B, needs_build, quiet

GC = REPO / "disc" / "extract" / "files"
SRC = REPO / "ext" / "enemy184c"


class Enemy184c(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = tool("enemy184c")

    @needs_build
    def test_selftest(self):
        with quiet():
            res = self.m.selftest_one(WORK_B / "s184c")
        self.assertIsInstance(res, tuple, res)
        cases, _stubs, want = res
        self.assertEqual([c for c, _ok in cases], list(range(1, want + 1)))
        self.assertEqual([c for c, ok in cases if not ok], [])

    def test_sources(self):
        """Ids de sons et indices de combat : lignes lues par l'outil et tables du C++ d'accord."""
        ids = self.m.se_ids()
        text = (SRC / "epsilon.cpp").read_text()
        found = re.findall(r"\(SE_BASE \+ (\d+)\)\s*// GC 0x400([0-9A-F]{5})", text)
        self.assertEqual([(int(k), int(gc, 16)) for k, gc in found], list(enumerate(ids)))
        bp = (SRC / "bp184c.cpp").read_text()
        a = [int(x, 16) for x in re.search(r"@bp184c (.+)", bp).group(1).split()]
        b = [int(x, 16) for x in re.search(r"bp_index\[\w+\] = \{ (.+) \}", bp).group(1).split(",")]
        self.assertEqual(a, b)

    @unittest.skipUnless((GC / "gsl_jungle07.gsl").exists(), "disque GC absent")
    def test_gc_data(self):
        with tempfile.TemporaryDirectory() as d:
            heap, vram = self.m.build_data(pathlib.Path(d), GC, lambda s: None)
            src = (pathlib.Path(d) / "gc_data184c.cpp").read_text()
            from convert import bml
            arc = bml.read((pathlib.Path(d) / self.m.DC_BML).read_bytes(), False)
        self.assertEqual((heap, vram), (41512, 41024))
        names = re.findall(r'"(\w+\.njm?)"', (SRC / "epsilon.cpp").read_text())
        self.assertEqual([e.name for e in arc.entries], names)                # ordre lu par la classe
        _src, shown, pt = self.m.data_source(GC)
        self.assertEqual([(d, s[3], e) for d, k, s, e in shown if k == 0],
                         [(0, 2500, 136), (1, 3715, 116), (2, 4250, 357), (3, 7750, 930)])
        self.assertEqual([struct.pack("<4I", *r[:4]).split(b"\0")[0] for r in pt], [b"ep_bc", b"ep_ff", b"ep_fukkatu"])
        self.assertNotIn(0xBFE3D, [r[5] for r in pt])                         # texture absente du DC
        self.assertIn("ext184c_ptcl_table_gc[114]", src)
        self.assertIn("ext184c_bp_table_gc[328]", src)


if __name__ == "__main__":
    unittest.main()
