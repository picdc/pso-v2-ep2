"""Phase 484 (docs/dc/630-gel-console.md) : dans une liste de polygones, chaque matériau commence à un multiple de 4 octets."""
import struct
import sys
import unittest

from common import REPO, tool

sys.path.insert(0, str(REPO / "tools"))
from convert import alignement, gj2nj  # noqa: E402

TEX, MAT, FIN = [8, 0x4001], [0x2511, 2, 0xFFFF, 0xFFFF], [0xFF]


def bande(n):
    """Bande sans texture de n sommets : 4 + n mots."""
    return [64, n + 2, 1, n, *range(n)]


def octets(*blocs):
    w = [x for b in blocs for x in b]
    return struct.pack(f"<{len(w)}H", *w)


class Liste(unittest.TestCase):
    def fautes(self, b):
        return [o for o, _t in alignement.materiaux(b, 0) if o & 3]

    def test_align_list(self):
        faux = octets(TEX, MAT, bande(3), TEX, MAT, bande(4), MAT, bande(3), FIN)
        self.assertEqual(len(self.fautes(faux)), 2)
        juste = gj2nj.align_list(faux)
        self.assertEqual(self.fautes(juste), [])
        self.assertEqual(juste, octets(TEX, MAT, bande(3), [0], TEX, MAT, bande(4), MAT, bande(3), FIN))
        self.assertEqual(gj2nj.align_list(juste), juste)

    def test_nul_en_trop(self):
        self.assertEqual(gj2nj.align_list(octets(MAT, bande(4), [0], MAT, bande(4), FIN)), octets(MAT, bande(4), MAT, bande(4), FIN))

    def test_convertisseur(self):
        """add_head : une suite impaire est complétée devant la texture, jamais entre la texture et sa bande."""
        class B:
            add_head = gj2nj._ModelBuilder.add_head
        b = B()
        b.rep, b.cur = {}, gj2nj._Part()
        for n in (3, 4, 5):
            b.add_head(TEX + MAT)
            b.cur.pw += bande(n)
        self.assertEqual(self.fautes(octets(b.cur.pw, FIN)), [])
        self.assertEqual(b.rep["null_words"], 1)


class Outil(unittest.TestCase):
    def test_carte299(self):
        c = tool("carte299")
        b = octets(TEX, MAT, bande(3), [0], TEX, MAT, bande(4), FIN)
        self.assertEqual(c._plist(b, 0, False)[:len(b)], b)
        self.assertEqual([o for o, _t in alignement.materiaux(c._plist(b, 0, True), 0) if o & 3], [])


if __name__ == "__main__":
    unittest.main()
