"""Phase 167, lot B, Mericarol : essai qemu de la classe, réduction des clés, tables tirées du disque GC."""
import pathlib
import re
import struct
import tempfile
import unittest

from common import REPO, tool
from test_code_machine import WORK_B, needs_build, quiet

GC = REPO / "disc" / "extract" / "files"
SRC = REPO / "ext" / "enemy167b"


class Enemy167b(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = tool("enemy167b")

    @needs_build
    def test_selftest(self):
        with quiet():
            res = self.m.selftest_one(WORK_B / "s167b")
        self.assertIsInstance(res, tuple, res)
        cases, _stubs, want = res
        self.assertEqual([c for c, _ok in cases], list(range(1, want + 1)))
        self.assertEqual([c for c, ok in cases if not ok], [])

    def test_reduce_track(self):
        r = self.m.reduce_track
        line = [(k, 10 * k, 0, 0) for k in range(11)]
        self.assertEqual(r(line, 1, True), [line[0], line[-1]])
        self.assertEqual(r(line, 0, True), line)                              # 0 : toutes les clés
        self.assertEqual(r([(0, 5), (4, 5), (9, 5)], 1, False), [(0, 5)])     # piste constante
        bump = line[:5] + [(5, 90, 0, 0)] + line[6:]
        self.assertIn((5, 90, 0, 0), r(bump, 1, True))
        turn = [(k, 0x1800 * k) for k in range(9)]                            # moins de 90 degrés entre deux clés
        kept = r(turn, 1, True)
        self.assertTrue(all(b[1] - a[1] < 0x4000 for a, b in zip(kept, kept[1:])))
        wave = [(k, (k * 37) % 23 * 9) for k in range(30)]
        kept = r(wave, 20, True)
        self.assertLess(len(kept), len(wave))
        for f, v in wave:                                                     # écart tenu à chaque clé retirée
            a = max(x for x in kept if x[0] <= f)
            b = min(x for x in kept if x[0] >= f)
            w = a[1] if a == b else a[1] + (b[1] - a[1]) * (f - a[0]) / (b[0] - a[0])
            self.assertLessEqual(abs(w - v), 20)

    def test_sources(self):
        """Ids de sons et indices de combat : lignes lues par l'outil et tables du C++ d'accord."""
        ids = self.m.se_ids()
        text = (SRC / "mericarol.cpp").read_text()
        for k, gc in re.findall(r"EXT167B_SE \+ (\d+)\)\s*// GC (0x[0-9A-F]+)", text):
            self.assertEqual(ids[int(k)], int(gc, 16))
        bp = (SRC / "bp167b.cpp").read_text()
        a = [int(x, 16) for x in re.search(r"@bp167b (.+)", bp).group(1).split()]
        b = [int(x, 16) for x in re.search(r"bp_index\[\w+\] = \{ (.+) \}", bp).group(1).split(",")]
        self.assertEqual(a, b)

    @unittest.skipUnless((GC / "gsl_jungle03_multi.gsl").exists(), "disque GC absent")
    def test_gc_data(self):
        with tempfile.TemporaryDirectory() as d:
            heap, vram = self.m.build_data(pathlib.Path(d), GC, "low", self.m.KEYS, lambda s: None)
            src = (pathlib.Path(d) / "gc_data167b.cpp").read_text()
            from convert import bml
            arc = bml.read((pathlib.Path(d) / self.m.DC_BML).read_bytes(), False)
        self.assertLess(heap, 200 * 1024)
        self.assertEqual(vram, 129168)
        names = re.findall(r'"(\w+\.nj[m]?)"', (SRC / "mericarol.cpp").read_text())
        self.assertEqual([e.name for e in arc.entries], names)                # ordre lu par la classe
        _src, shown, pt = self.m.data_source(GC)
        self.assertEqual([(s[0], e) for _d, _k, s, e in shown[:3]], [(400, 47), (320, 50), (480, 55)])
        self.assertEqual(struct.pack("<4I", *pt[0][:4]).split(b"\0")[0], b"mericaro_bari")
        self.assertIn("ext167b_ptcl_table_gc[266]", src)
        self.assertIn("ext167b_bp_table_gc[492]", src)


if __name__ == "__main__":
    unittest.main()
