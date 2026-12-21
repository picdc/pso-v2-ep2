"""Phase 214, Deldepth : essai qemu de la classe et de sa mine, lignes lues par l'outil, données tirées du disque GC."""
import pathlib
import re
import struct
import tempfile
import unittest

from common import REPO, tool
from test_code_machine import WORK_B, needs_build, quiet

GC = REPO / "disc" / "extract" / "files"
SRC = REPO / "ext" / "enemy214"


class Enemy214(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = tool("enemy214")

    @needs_build
    def test_selftest(self):
        with quiet():
            res = self.m.selftest_one(WORK_B / "s214")
        self.assertIsInstance(res, tuple, res)
        cases, _stubs, want = res
        self.assertEqual([c for c, _ok in cases], list(range(1, want + 1)))
        self.assertEqual([c for c, ok in cases if not ok], [])

    @needs_build
    def test_link_size(self):
        out = []
        self.assertTrue(self.m.link(WORK_B / "l214", None, out.append), out)
        size, bss = (int(x) for x in re.search(r"données (\d+) octets, bss (\d+)", out[0]).groups())
        self.assertLess(size + bss, 16 * 1024)

    def test_sources(self):
        """Sons, indice de combat, noms du BML : lignes lues par l'outil et C++ d'accord."""
        text = (SRC / "deldepth.cpp").read_text()
        head = (SRC / "include" / "deldepth.h").read_text()
        gc = sorted(set(int(x, 16) for x in re.findall(r"SE_BASE \+ \d\)\s*// GC (0x[0-9A-F]+)", head)))
        self.assertEqual(gc, sorted(int(x, 16) for x in self.m.tag("se214")))
        code = re.sub(r"//.*", "", text)
        self.assertNotRegex(code, r"0x300[0-9A-F]{2}\b")                       # sons : seulement par les SE_*
        bp = (SRC / "bp214.cpp").read_text()
        self.assertEqual(int(self.m.tag("bp214", "bp214.cpp")[0], 16),
                         int(re.search(r"#define BP_INDEX (\w+)", bp).group(1), 16))
        names = self.m.class_names()
        self.assertEqual(len(names), 3 + 12)
        self.assertEqual(self.m.tag("bml214")[2], "zone214_deld.bml")

    @unittest.skipUnless((GC / "gsl_seabed01.gsl").exists(), "disque GC absent")
    def test_gc_data(self):
        with tempfile.TemporaryDirectory() as d:
            heap, vram = self.m.build_data(pathlib.Path(d), GC, "full", (0, 0.0), lambda s: None)
            src = (pathlib.Path(d) / "gc_data214.cpp").read_text()
            self.m.convert_path()
            from convert import bml
            arc = bml.read((pathlib.Path(d) / self.m.DC_BML).read_bytes(), False)
        self.assertEqual([e.name for e in arc.entries], self.m.class_names())   # ordre lu par la classe
        self.assertEqual(heap, 79572)
        self.assertEqual(vram, 51280)
        self.assertIn("ext214_bp_table_gc[164]", src)
        _src, rows = self.m.data_source(GC)
        self.assertEqual([struct.unpack("<H", struct.pack("<I", w[1])[2:])[0] for w in rows], [270, 749, 1128, 2175])
        self.assertEqual([w[29 + 6] for w in rows], [3, 6, 9, 12])               # niveau des techniques
        frames = {e.name: self.m.motion_frames(e.payload()) for e in arc.entries if e.name.endswith(".njm")}
        self.assertEqual(frames["changea_swim_body.njm"], frames["changeb_swim_body.njm"])   # durée - 1 statique


if __name__ == "__main__":
    unittest.main()
