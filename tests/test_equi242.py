"""Phases 242 à 244 : branchement sur --equilibrage (tools/dc/equi242.py, chaîne de tools/dc/image260.py)."""
import json
import tempfile
import pathlib
import types
import unittest

from common import EXE, REPO, needs, tool

GC = REPO / "disc" / "extract" / "files"


class Branchement(unittest.TestCase):
    def setUp(self):
        self.e = tool("equi242")
        self.old = (self.e.eq.CHOICE, self.e.eq.RAW)

    def tearDown(self):
        self.e.eq.CHOICE, self.e.eq.RAW = self.old

    def z(self):
        return types.SimpleNamespace(INCLUDES=[], PATCH_FILES=None)

    def test_ep(self):
        """En ep, rien n'est ajouté à la chaîne."""
        self.e.eq.set_choice("ep")
        z = self.z()
        with tempfile.TemporaryDirectory() as w:
            self.assertEqual(self.e.configure(w, GC, z), [])
        self.assertEqual((z.INCLUDES, z.PATCH_FILES), ([], None))

    @needs(EXE, GC / "PlyLevelTbl.cpt", GC / "PsoV3.dol")
    def test_gc(self):
        """En gc : fichiers de combat et manifeste exe_data (trois plages, sommes de l'exécutable d'origine)."""
        self.e.eq.set_choice("gc")
        z = self.z()
        with tempfile.TemporaryDirectory() as w:
            self.assertEqual(self.e.configure(w, GC, z), ["242", "243", "244", "351"])
            self.assertIsNotNone(z.PATCH_FILES)
            man = json.loads(pathlib.Path(z.INCLUDES[0]).read_text())
            self.assertEqual([x["at"] for x in man["exe_data"]], ["8C32A148", "8C2937F0", "8C2933C8"])
            self.assertEqual(z.INCLUDES[1:], [REPO / "ext/plafonds351/core.json"])
            for x in man["exe_data"]:
                self.assertTrue(pathlib.Path(x["file"]).exists())

    def test_ultimate_seul(self):
        """gc:U : la 242 ne prend que l'Ultimate ; les tables des joueurs suivent gc_any()."""
        self.e.eq.set_choice("gc:U")
        self.assertEqual([d for d in range(4) if self.e.eq.gc(d)], [3])
        self.assertTrue(self.e.eq.gc_any())


if __name__ == "__main__":
    unittest.main()
