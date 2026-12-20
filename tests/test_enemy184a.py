"""Phase 184, lot A, Delbiter : essai qemu de la classe, lignes lues par l'outil, données tirées du disque GC."""
import pathlib
import re
import struct
import tempfile
import unittest

from common import REPO, tool
from test_code_machine import WORK_B, needs_build, quiet

GC = REPO / "disc" / "extract" / "files"
SRC = REPO / "ext" / "enemy184a"


class Enemy184a(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = tool("enemy184a")

    @needs_build
    def test_selftest(self):
        with quiet():
            res = self.m.selftest_one(WORK_B / "s184a")
        self.assertIsInstance(res, tuple, res)
        cases, _stubs, want = res
        self.assertEqual([c for c, _ok in cases], list(range(1, want + 1)))
        self.assertEqual([c for c, ok in cases if not ok], [])

    @needs_build
    def test_link_size(self):
        out = []
        self.assertTrue(self.m.link(WORK_B / "l184a", None, out.append), out)
        size, bss = (int(x) for x in re.search(r"données (\d+) octets, bss (\d+)", out[0]).groups())
        self.assertLess(size + bss, 22 * 1024)

    def test_sources(self):
        """Sons, particules, indice de combat : lignes lues par l'outil et C++ d'accord."""
        text = (SRC / "delbiter.cpp").read_text()
        ids = self.m.se_ids()
        pairs = re.findall(r"SE_BASE \+ (\d+)\)\s*// GC (0x[0-9A-F]+)", text)
        self.assertEqual([int(k) for k, _ in pairs], list(range(self.m.SE_COUNT)))
        self.assertEqual([int(gc, 16) for _, gc in pairs], ids)
        code = re.sub(r"//.*", "", text)
        self.assertNotRegex(code, r"0x[34]00[0-9A-F]{2}\b")                    # un seul numéro : SE_BASE
        self.assertEqual(len(self.m.tag("ptcl184a")),
                         int(re.search(r"EXT184A_PTCL_N (\d+)", (SRC / "include" / "enemy184a.h").read_text()).group(1)))
        bp = (SRC / "bp184a.cpp").read_text()
        self.assertEqual(int(self.m.tag("bp184a", "bp184a.cpp")[0], 16),
                         int(re.search(r"#define BP_INDEX (\w+)", bp).group(1), 16))

    @unittest.skipUnless((GC / "gsl_seabed01_multi.gsl").exists(), "disque GC absent")
    def test_gc_data(self):
        with tempfile.TemporaryDirectory() as d:
            heap, vram = self.m.build_data(pathlib.Path(d), GC, "low", self.m.KEYS, lambda s: None)
            src = (pathlib.Path(d) / "gc_data184a.cpp").read_text()
            from convert import bml
            arc = bml.read((pathlib.Path(d) / self.m.DC_BML).read_bytes(), False)
        self.assertLess(heap, 130 * 1000)
        self.assertEqual(vram, 49744)
        names = re.findall(r'"(\w+\.njm?)"', (SRC / "delbiter.cpp").read_text())
        self.assertEqual([e.name for e in arc.entries], names)                # ordre lu par la classe
        _src, bp, pt = self.m.data_source(GC)
        self.assertEqual([struct.unpack("<H", struct.pack("<I", w[1])[2:])[0] for w in bp], [1264, 2071, 2520, 4660])
        self.assertTrue(all(self.m.ptcl_name(r).startswith(("biter_", "recon_")) for r in pt))
        self.assertIn("ext184a_ptcl_table_gc[380]", src)
        self.assertIn("ext184a_bp_table_gc[164]", src)

    @unittest.skipUnless((GC / "sound.bin").exists() and (REPO / "../scratch/p141/formats/dc/PSO/SE_DUEL01.MLT").exists(),
                         "disques absents")
    def test_sounds(self):
        self.m.convert_path()
        from convert import mlt
        raw = (REPO / "../scratch/p141/formats/dc/PSO/SE_DUEL01.MLT").read_bytes()
        rows = self.m.add_sounds(mlt.parse(raw), GC, lambda s: None, base=0x40022)      # la Tour les place dans la banque 3
        self.assertEqual(len(rows), 9)
        with self.assertRaises(SystemExit):
            self.m.add_sounds(mlt.parse(raw), GC, lambda s: None, base=0x40078)      # au-delà de 0x7F


if __name__ == "__main__":
    unittest.main()
