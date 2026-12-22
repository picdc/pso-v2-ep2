"""Phase 257 : option --equilibrage (tools/dc/equilibrage.py, docs/dc/377)."""
import json
import pathlib
import sys
import tempfile
import unittest

from common import tool, TOOLS


class Option(unittest.TestCase):
    def setUp(self):
        self.e = tool("equilibrage")

    def test_valeurs(self):
        p = self.e.parse
        self.assertEqual(p("ep"), frozenset())
        self.assertEqual(p("gc"), frozenset({0, 1, 2, 3}))
        self.assertEqual(p("gc:U"), frozenset({3}))
        self.assertEqual(p("gc:VU"), frozenset({2, 3}))
        self.assertEqual(p("gc:NHVU"), p("gc"))

    def test_valeurs_refusees(self):
        for v in ("", "GC", "gc:", "gc:X", "gc:u", "gc:U,V", "ep:U", "oui"):
            with self.assertRaises(SystemExit, msg=v):
                self.e.parse(v)

    def test_retiree_de_la_ligne(self):
        a = ["image260.py", "build", "--equilibrage", "gc:U", "--work", "w"]
        self.assertEqual(self.e.take(a), "gc:U")
        self.assertEqual(a, ["image260.py", "build", "--work", "w"])
        a = ["x", "--equilibrage=gc"]
        self.assertEqual(self.e.take(a), "gc")
        self.assertEqual(a, ["x"])
        self.assertIsNone(self.e.take(["x", "--work", "w"]))
        with self.assertRaises(SystemExit):
            self.e.take(["x", "--equilibrage", "gc", "--equilibrage", "ep"])
        with self.assertRaises(SystemExit):
            self.e.take(["x", "--equilibrage"])

    def test_gc_et_gc_any(self):
        with tempfile.TemporaryDirectory() as t:
            d = self.e.configure(t, ["x", "--equilibrage", "gc:VU"])
            self.assertEqual(json.loads((pathlib.Path(t) / "equilibrage.json").read_text()), d)
            self.assertEqual([self.e.gc(k) for k in range(4)], [False, False, True, True])
            self.assertTrue(self.e.gc("U") and not self.e.gc("N"))
            self.assertTrue(self.e.gc_any())
            self.e.configure(t, ["x", "--equilibrage", "ep"])
            self.assertEqual([self.e.gc(k) for k in range(4)], [False] * 4)
            self.assertFalse(self.e.gc_any())
            self.assertEqual(json.loads((pathlib.Path(t) / "equilibrage.json").read_text())["option"], "ep")
            self.e.configure(t, ["x"])                                       # absente : gc (phase 287)
            self.assertEqual([self.e.gc(k) for k in range(4)], [True] * 4)
            self.assertEqual(json.loads((pathlib.Path(t) / "equilibrage.json").read_text())["option"], "gc")
        with self.assertRaises(ValueError):
            self.e.gc(4)

    def test_chaine(self):
        """zone216.configure appelle equilibrage.configure ; image260 reprend zone219, donc zone216."""
        z = (TOOLS / "zone216.py").read_text(encoding="utf-8")
        self.assertIn('equilibrage = _load("equilibrage")', z)
        self.assertIn("    equilibrage.configure(work)", z)
        i = (TOOLS / "image260.py").read_text(encoding="utf-8")
        self.assertIn('zone219 = _load("zone219")', i)
        self.assertIn("zone219.configure(work, gc)", i)


if __name__ == "__main__":
    unittest.main()
