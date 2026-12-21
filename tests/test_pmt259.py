"""Phase 259 : ItemPMT, lignes communes reprises du GC selon gc_any() (tools/dc/items176.py, docs/dc/379)."""
import functools
import struct
import sys
import unittest

from common import REPO, needs, tool
from test_donnees_lecture import SOURCE, disque

GC = REPO / "disc" / "extract" / "files"


@functools.lru_cache(None)
def data():
    it = tool("items176")
    sys.path.insert(0, str(REPO / "tools"))
    C = it.w146.converters(REPO)
    gcd = it.w146.GcDisc(str(GC))
    gc = C["itempmt"].parse(C["prs"].decompress(gcd.read("ItemPMT.prs")), True)
    read = lambda n: disque().lire(n.rsplit("/", 1)[1])
    old, pr = read("PSO/ITEMPMT.PRS"), [read(f"PSO/TEXTENGLISH.PR{k}") for k in (2, 3)]
    common = it.common_codes(C, gc, old, pr, gcd.read("TextEnglish.pr2"))
    notes = []
    body_ep = it.build_pmt(C, old, gc, None, notes.append)
    body_gc = it.build_pmt(C, old, gc, common, notes.append)
    return it, C, gc, old, common, body_ep, body_gc, notes


@needs(SOURCE, GC)
class Pmt259(unittest.TestCase):
    def test_ep_sans_changement(self):
        it, C, gc, old, _c, body_ep, _g, _n = data()
        self.assertIn("567 objets du DC identiques", it.check_pmt(C, old, body_ep, gc, None))

    def test_lignes_communes_du_gc(self):
        """Chaque code commun (même nom) a les champs d'équilibrage du GC ; le reste du DC est intact (check_pmt)."""
        it, C, gc, old, common, _e, body, notes = data()
        rep = it.check_pmt(C, old, body, gc, common)
        self.assertIn(f"{len(common)} lignes communes conformes au GC", rep)
        self.assertGreaterEqual(len(common), 490)
        P = C["itempmt"]
        b, g = P._code_index(P.parse(body, False)), P._code_index(gc)
        for c in common:
            for f in it.common_fields(c):
                if f != "stat_boost":
                    self.assertEqual(b[c][f], g[c][f], (c, f))
        diff = sum(1 for c in common if c[0] == 0 and P._code_index(P.parse(_e, False))[c]["atp_max"] != b[c]["atp_max"])
        self.assertGreater(diff, 100)                        # plus de cent armes changent d'ATP max
        self.assertTrue(any("fiches DC partagées gardées : ['001000']" in n for n in notes), notes)

    def test_bonus_et_mst(self):
        """Bonus de stats réindexés par contenu ; MST d'arme en bonus 5 si l'arme n'a pas d'autre bonus."""
        it, C, gc, _o, common, _e, body, _n = data()
        P = C["itempmt"]
        m = P.parse(body, False)
        b, g = P._code_index(m), P._code_index(gc)
        sb, sg = P.blob_elements(m, "stat_boost"), P.blob_elements(gc, "stat_boost")
        n = 0
        for c in common:
            if c[0] != 0:
                continue
            want = (it.MST_BOOST, 0, g[c]["mst"], 0) if g[c]["mst"] and not g[c]["stat_boost"] else sg[g[c]["stat_boost"]]
            self.assertEqual(sb[b[c]["stat_boost"]], want, c)
            n += bool(g[c]["mst"])
        self.assertGreater(n, 0)

    def test_tampon(self):
        it, *_r, body_gc, _n = data()
        self.assertLessEqual(len(body_gc), it.PMT_SIZE)
        self.assertGreater(it.PMT_SIZE - len(body_gc), 4096)

    def test_branche_sur_gc_any(self):
        s = (REPO / "tools" / "dc" / "items176.py").read_text(encoding="utf-8")
        self.assertIn('common_codes(C, gc, old, pr, gcd.read("TextEnglish.pr2")) if _load("equilibrage").gc_any() else None', s)


if __name__ == "__main__":
    unittest.main()
