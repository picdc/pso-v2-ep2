"""Phase 277 : modèles, photons et traînées des armes de rang S du GC (items176 : table, archives ; docs/dc/398)."""
import sys
import unittest

from common import REPO, needs, tool
from test_code_machine import Machine, Script, needs_build, needs_qemu
from test_items176 import built

GC = REPO / "disc" / "extract" / "files"


@needs(GC)
class Table(unittest.TestCase):
    def setUp(self):
        it = self.it = tool("items176")
        sys.path.insert(0, str(REPO / "tools"))
        C = it.w146.converters(REPO)
        self.gc = C["itempmt"].parse(C["prs"].decompress(it.w146.GcDisc(str(GC)).read("ItemPMT.prs")), True)

    def test_lignes(self):
        """Quatre lignes : SWORDS, LAUNCHER, CARDS sur des modèles déjà portés, AXE sur le modèle GC 31 ajouté en fin ; pas
        de KNUCKLE (pas de modèle au GC)."""
        it, gc = self.it, self.gc
        rows = {r[0]: r for r in it.weapon_table(gc)[-4 - len(it.MONTAGUE + it.BERILL + it.ROSE):-len(it.MONTAGUE + it.BERILL + it.ROSE)]}
        self.assertEqual(sorted(rows), [0x89, 0x8A, 0x8B, 0x8D])
        old = {(r[2], r[3]) for r in it.weapon_table(gc)[:len(it.WEAPONS)]}
        for g in (0x89, 0x8A, 0x8B):
            self.assertIn(rows[g][2:4], old)
        n = len(it.archive_list(gc)) - len(it.MONTAGUE + it.ROSE)
        self.assertEqual(it.srank_models(gc), [(31, 31)])
        self.assertEqual(it.archive_list(gc)[n - 1], (31, 31))
        self.assertEqual(rows[0x8D][2:4], (it.w146.DC_MODELS + n - 1, it.w146.DC_TEXTURES + n - 1))
        self.assertEqual(rows[0x8A][10], 3)                                   # nœud du canon du GC

    def test_mags_inchanges(self):
        """Les mags et les boucliers à modèle ne bougent pas : l'entrée du rang S vient après les armes tardives."""
        it, gc = self.it, self.gc
        self.assertEqual(it.late_at(gc) + len(it.LATE_WEAPONS), len(it.archive_list(gc)) - 1 - len(it.MONTAGUE) - len(it.ROSE))
        self.assertEqual(it.mag_table(gc)[0], (0x11F, 0x126))
        self.assertEqual(it.modeled_table(gc)[0][1:3], (0x119, 0x120))


@needs_qemu
@needs_build
class Recherche(unittest.TestCase):
    def test_variante_ignoree(self):
        """ext176_find : rang S neuf trouvé quelle que soit la variante (spécial) ; KNUCKLE et les autres, comme avant."""
        img, seg, sym = built()
        s = Script()
        cas = [(0x89, 0), (0x89, 5), (0x8A, 16), (0x8B, 1), (0x8D, 9), (0x8C, 0), (0x8C, 3), (0x70, 0), (0x02, 18), (0x02, 19)]
        for g, v in cas:
            s.call(sym["ext176_find"], g, v)
        r = Machine(img, {}, seg).run(s)
        self.assertEqual(r[0], r[1])
        self.assertTrue(all(r[:5]) and len(set(r[:5])) == 4)
        self.assertEqual(r[5:8], [0, 0, 0])
        self.assertTrue(r[8])
        self.assertEqual(r[9], 0)


if __name__ == "__main__":
    unittest.main()
