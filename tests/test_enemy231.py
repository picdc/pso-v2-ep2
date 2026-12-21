"""Phase 231, Morfos : essai qemu de la classe (phases, bras, tir, coups, mort), modèle et particules du disque GC."""
import pathlib
import re
import struct
import sys
import tempfile
import unittest

from common import REPO, tool
from test_code_machine import WORK_B, needs_build, quiet

GC = REPO / "disc" / "extract" / "files"
SRC = REPO / "ext" / "enemy231"


class Enemy231(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = tool("enemy231")

    @needs_build
    def test_selftest(self):
        """Création, fichier absent, chaque phase, coups reçus, mur, toupie, mort, bras, tir, libération."""
        with quiet():
            res = self.m.selftest_one(WORK_B / "s231")
        self.assertIsInstance(res, tuple, res)
        cases, _stubs, want = res
        self.assertEqual(want, 32)
        self.assertEqual([c for c, _ok in cases], list(range(1, want + 1)))
        self.assertEqual([c for c, ok in cases if not ok], [])

    def test_sources(self):
        """Sons : lignes « @se231 » et defines d'accord, une seule base ; manifeste sans branchement."""
        text = (SRC / "morfos.cpp").read_text()
        ids = self.m.se_ids()
        found = re.findall(r"\(SE_BASE \+ (\d+)\)\s*// GC (0x[0-9A-F]+)", text)
        self.assertEqual([(int(k), int(gc, 16)) for k, gc in found], list(enumerate(ids)))
        self.assertEqual(self.m.se_base(), 0x30066)
        self.assertEqual(len(re.findall(r"#define SE_BASE", text)), 1)
        self.assertLessEqual(len(ids), 10)
        self.assertEqual(self.m.ptcl_ids(), [0x212, 0x213, 0x214, 0x21A])
        core = (SRC / "core.json").read_text()
        self.assertNotIn("hooks", core)
        for sym in ("ext231_morfos_create", "ext231_morfos_load_assets", "ext231_morfos_release_assets"):
            self.assertIn(f"{sym}(void", text)

    def test_scroll_walk(self):
        """Parcours de la liste chunk comme morfos.cpp : TID 2 trouvé après matériau et TID 0, bande UVN."""
        s = (0x13, 2, 7, 7, 0x3408, 0, 0x41, 5, 1, 1, 9, 100, 200, 0x3408, 2, 0x41, 8, 1, 2, 3, 10, 20, 4, 30, 40, 0xFF)
        self.assertEqual(self.m.scroll_layout(s, 2), (0x3408, 0x41, 0, 1))
        self.assertIsNone(self.m.scroll_layout(s, 5))
        self.assertIsNone(self.m.scroll_layout((0x09, 2, 0xFF), 2))

    def test_refuses_repo(self):
        with self.assertRaises(SystemExit), quiet():
            old, sys.argv = sys.argv, ["enemy231.py", "--data", str(SRC / "x"), "--gc-files", str(GC)]
            try:
                self.m.main()
            finally:
                sys.argv = old

    @unittest.skipUnless((GC / "gsl_seabed02.gsl").exists(), "disque GC absent")
    def test_gc_data(self):
        with tempfile.TemporaryDirectory() as d, quiet():
            heap, vram = self.m.build_data(pathlib.Path(d), GC, lambda s: None)
            size = (pathlib.Path(d) / self.m.DC_BML).stat().st_size
            src = (pathlib.Path(d) / "gc_data231.cpp").read_text()
        self.assertEqual(size, 113888)
        self.assertEqual((heap, vram), (78648, 76384))
        self.assertLess(heap, 150 * 1024)
        _src, rows = self.m.data_source(GC)
        self.assertEqual([struct.pack("<4I", *r[:4]).split(b"\0")[0] for r in rows], list(self.m.PTCL_NAMES))
        self.assertIn("ext231_ptcl_table_gc[152]", src)


if __name__ == "__main__":
    unittest.main()
