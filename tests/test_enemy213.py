"""Phase 213, Sinow Zoa / Sinow Zele : essai qemu de la classe, lignes lues par l'outil, données tirées du disque GC."""
import pathlib
import re
import struct
import tempfile
import unittest

from common import REPO, tool
from test_code_machine import WORK_B, needs_build, quiet

GC = REPO / "disc" / "extract" / "files"
SRC = REPO / "ext" / "enemy213"
MLT = REPO / "../scratch/p141/formats/dc/PSO/SE_DUEL01.MLT"


class Enemy213(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = tool("enemy213")

    @needs_build
    def test_selftest(self):
        with quiet():
            res = self.m.selftest_one(WORK_B / "s213")
        self.assertIsInstance(res, tuple, res)
        cases, _stubs, want = res
        self.assertEqual([c for c, _ok in cases], list(range(1, want + 1)))
        self.assertEqual([c for c, ok in cases if not ok], [])

    @needs_build
    def test_link_size(self):
        out = []
        self.assertTrue(self.m.link(WORK_B / "l213", None, out.append), out)
        size, bss = (int(x) for x in re.search(r"données (\d+) octets, bss (\d+)", out[0]).groups())
        self.assertLess(size + bss, 24 * 1024)

    def test_sources(self):
        """Sons, motions, indices de combat : lignes lues par l'outil et C++ d'accord ; pas de division entière."""
        text = (SRC / "zoa.cpp").read_text()
        head = (SRC / "include" / "zoa.h").read_text()
        ids = self.m.se_ids()
        pairs = re.findall(r"SE_BASE \+ (\d+)\)\s*// GC (0x[0-9A-F]+)", head)
        self.assertEqual([int(k) for k, _ in pairs], list(range(self.m.SE_COUNT)))
        self.assertEqual([int(gc, 16) for _, gc in pairs], ids)
        code = re.sub(r"//.*", "", text)
        self.assertNotRegex(code, r"0x[34]00[0-9A-F]{2}\b")                    # un seul numéro : SE_BASE
        self.assertNotRegex(code, r"\]\s*/\s*\d")                              # pas d'aide de division d'exécution
        self.assertEqual(self.m.tag("bp213", "bp213.cpp"), ["43", "44"])
        bp = (SRC / "bp213.cpp").read_text()
        self.assertEqual([int(re.search(rf"#define BP_{n} (\w+)", bp).group(1), 16) for n in ("ZOA", "ZELE")],
                         [0x43, 0x44])
        self.assertEqual(self.m.tag("bml213")[2], "zone213_zoa.bml")
        self.assertEqual(self.m.DC_BML.lower(), "zone213_zoa.bml")

    @unittest.skipUnless((GC / "gsl_seabed01.gsl").exists(), "disque GC absent")
    def test_gc_data(self):
        with tempfile.TemporaryDirectory() as d:
            heap, vram, facts = self.m.build_data(pathlib.Path(d), GC, self.m.KEYS, lambda s: None)
            src = (pathlib.Path(d) / "gc_data213.cpp").read_text()
        self.assertLess(heap, 115 * 1000)                                       # budget des Fonds marins
        self.assertEqual(vram, 110688)
        self.assertEqual(facts["textures"], 6)                                  # texlist de Zele : 3..5 -> 0..2
        self.assertEqual(facts["nodes"], 63)
        self.assertEqual(facts["colors"], [None, None, None])                   # nœuds 9, 13, 38 sans modèle
        names = re.findall(r'"(\w+\.njm?)"', (SRC / "zoa.cpp").read_text())
        self.assertEqual(facts["names"], names)                                 # ordre lu par la classe
        _src, bp = self.m.data_source(GC)
        hp = [struct.unpack("<H", struct.pack("<I", w[1])[2:])[0] for w in bp]
        self.assertEqual(hp[0::2], [580, 1161, 1562, 2950])
        self.assertEqual(hp[1::2], [665, 1274, 1681, 3163])
        self.assertIn("ext213_bp_table_gc[328]", src)

    @unittest.skipUnless((GC / "sound.bin").exists() and MLT.exists(), "disques absents")
    def test_sounds(self):
        self.m.convert_path()
        from convert import mlt
        raw = MLT.read_bytes()
        rows = self.m.add_sounds(mlt.parse(raw), GC, lambda s: None)
        self.assertEqual(len(rows), 7)
        with self.assertRaises(SystemExit):
            self.m.add_sounds(mlt.parse(raw), GC, lambda s: None, base=0x3007A)      # au-delà de 0x7F


if __name__ == "__main__":
    unittest.main()
