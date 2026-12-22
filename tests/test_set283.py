"""Phase 283 (docs/dc/368-placements-hors-ligne.md) : placements hors ligne de l'épisode 1 du GC (tools/dc/set283.py)."""
import functools
import os
import pathlib
import sys
import types
import unittest

from common import CDI, REPO, needs, tool

GC = REPO / "disc" / "extract" / "files"
GSL = GC / "gsl_set_enemy.gsl"
V2 = pathlib.Path(os.environ.get("PSO_CDI_V2", "~/disques/IVES_PSOV2_US_R2/IVES_PSOV2_US_R2.cdi")).expanduser()
# Ennemis par zone (entrées de 0x48 octets) : disque (Enhancement Pack) et GC, sur les 12 fichiers d'ennemis
EP = {"FOREST01": 192, "FOREST02": 274, "CAVE01": 479, "CAVE02": 338}
GCN = {"FOREST01": 101, "FOREST02": 170, "CAVE01": 227, "CAVE02": 177}


def t():
    return tool("set283")


@functools.lru_cache(None)
def iso(p):
    return tool("cdi_iso").CdiIso(str(p))


class Liste(unittest.TestCase):
    def test_noms(self):
        self.assertEqual(len(t().FILES), 13)
        self.assertEqual(sum(n.endswith("E.DAT") for n in t().FILES), 12)
        self.assertEqual({t().zone(n) for n in t().FILES}, set(EP))

    def test_comptes(self):
        self.assertEqual(t().enemies({"MAP_FOREST01_04_OFFE.DAT": bytes(0x48 * 3), "X_OFF.EVT": b"1"}), {"FOREST01": 3})
        with self.assertRaises(ValueError):
            t().enemies({"MAP_FOREST01_04_OFFE.DAT": bytes(5)})


@needs(CDI, GSL)
class Disque(unittest.TestCase):
    def test_fichiers(self):
        """Les 13 fichiers diffèrent sur le disque ; remplacés, les ennemis par zone sont ceux du GC."""
        new = t().files(iso(CDI), GC)
        self.assertEqual(len(new), 13)
        name = lambda n: n.split("/")[-1]  # noqa: E731
        self.assertEqual(t().enemies({name(n): iso(CDI).read_file("/" + n) for n in new}), EP)
        self.assertEqual(t().enemies({name(n): b for n, b in new.items()}), GCN)
        self.assertEqual(len(new["PSO/SET/MAP_FOREST01_04_OFFE.DAT"]), 2376)

    def test_reste_identique(self):
        """Hors de ces 13 fichiers, les ennemis et événements hors ligne du disque sont ceux du GC."""
        gc = t().gc_sets(GC)
        for f in iso(CDI).files:
            n = f.upper().split("/")[-1]
            if f.upper().startswith("/PSO/SET/") and "_OFF" in n and n not in t().FILES and n in gc:
                self.assertEqual(iso(CDI).read_file(f), gc[n], n)

    @needs(V2)
    def test_ver2_origine(self):
        """Les fichiers du GC sont ceux de la Ver.2 d'origine, octet pour octet."""
        new = t().files(iso(CDI), GC)
        for n, b in new.items():
            self.assertEqual(iso(V2).read_file("/" + n), b, n)


class Branchement(unittest.TestCase):
    def setUp(self):
        tool("equi242")
        self.eq = sys.modules["equilibrage"]
        self.old = (self.eq.CHOICE, self.eq.RAW)

    def tearDown(self):
        self.eq.CHOICE, self.eq.RAW = self.old

    def test_ep(self):
        self.eq.set_choice("ep")
        z = types.SimpleNamespace(PATCH_FILES=None)
        self.assertFalse(t().configure(GC, z))
        self.assertIsNone(z.PATCH_FILES)

    @needs(CDI, GSL)
    def test_gc(self):
        """Une seule difficulté en gc suffit : les fichiers ne dépendent pas de la difficulté."""
        self.eq.set_choice("gc:U")
        z = types.SimpleNamespace(PATCH_FILES=lambda i, s: {"PSO/X.DAT": b"x"})
        self.assertTrue(t().configure(GC, z))
        out = z.PATCH_FILES(iso(CDI), lambda m: None)
        self.assertEqual(len(out), 14)
        self.assertEqual(out["PSO/X.DAT"], b"x")

    @needs(CDI, GSL)
    def test_conflit(self):
        self.eq.set_choice("gc")
        z = types.SimpleNamespace(PATCH_FILES=lambda i, s: {"PSO/SET/MAP_FOREST01_04_OFFE.DAT": b"x"})
        t().configure(GC, z)
        with self.assertRaises(SystemExit):
            z.PATCH_FILES(iso(CDI), lambda m: None)

    def test_zone249(self):
        src = (REPO / "tools/dc/zone249.py").read_text(encoding="utf-8")
        self.assertIn("set283.configure(gc, zone154)", src)
