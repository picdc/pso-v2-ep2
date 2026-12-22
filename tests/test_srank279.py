"""Phase 279 : stats des armes de rang S selon --equilibrage (tools/dc/srank279.py, docs/dc/399 §3)."""
import unittest

from common import needs, tool
from test_donnees_lecture import SOURCE
from test_pmt259 import GC, data


@needs(SOURCE, GC)
class Stats(unittest.TestCase):
    def test_ep_et_gc(self):
        """ep : stats du groupe du Ver.2 de même genre ; gc : celles du GC. Classe, photon, id : du GC dans les deux."""
        it, C, gc, old, common, body_ep, body_gc, _n = data()
        P, s = C["itempmt"], tool("srank279")
        dc = P.parse(C["prs"].decompress(old), False)
        orig = P._code_index(dc)
        ep, gcb = P._code_index(P.parse(body_ep, False)), P._code_index(P.parse(body_gc, False))
        for c, v, g, k in it.SRANK:
            r, base = it.gc_weapon(gc, c, v), s.base_group(g)
            for f in s.STATS:
                self.assertEqual(ep[(0, g, k)][f], orig[(0, base, 0)][f], (hex(g), f))
                self.assertEqual(gcb[(0, g, k)][f], r[f], (hex(g), f))
            for f in ("usability", "photon", "id"):
                self.assertEqual(ep[(0, g, k)][f], gcb[(0, g, k)][f], (hex(g), f))
            self.assertEqual(gcb[(0, g, k)]["usability"], r["usability"])
        self.assertIn("nouveaux conformes au GC", it.check_pmt(C, old, body_ep, gc, None))
        self.assertIn("nouveaux conformes au GC", it.check_pmt(C, old, body_gc, gc, common))

    def test_ver2_de_meme_niveau(self):
        """En ep, nos cinq types ont le niveau des 25 du Ver.2 : besoin du Ver.2 (ATP 520, MST 500 ou ATA 130), ATP max > 600."""
        it, C, _gc, _old, _common, body_ep, _b, _n = data()
        P = C["itempmt"]
        ep = P._code_index(P.parse(body_ep, False))
        for _c, _v, g, k in it.SRANK:
            e = ep[(0, g, k)]
            self.assertGreater(e["atp_max"], 600, hex(g))
            self.assertTrue(e["atp_req"] == 520 or e["mst_req"] == 500 or e["ata_req"] == 130, hex(g))   # besoins du Ver.2


if __name__ == "__main__":
    unittest.main()
