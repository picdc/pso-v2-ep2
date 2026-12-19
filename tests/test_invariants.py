"""Invariants du jeu : tenus par l'original, et chacun voit sa mutation témoin (tests/invariants.csv)."""
import struct
import unittest

from banc import needs_banc
from common import BASE, exe


@needs_banc
class Invariants(unittest.TestCase):
    def test_l_original_les_tient(self):
        import invariants as I
        self.assertEqual(I.verifier(), {})

    def test_registre_et_temoins(self):
        import invariants as I
        reg = I.registre()
        self.assertEqual(list(reg), list(I.REGLES))
        for i, r in reg.items():
            with self.subTest(i):
                a, m = r["temoin"].split(":")
                avant, apres = (int(x, 16) for x in m.split(">"))
                a = int(a, 16)
                self.assertEqual(struct.unpack_from("<H", exe(), a - BASE)[0], avant)
                self.assertIn(i, I.verifier(ids={i}, mutation=(a, struct.pack("<H", apres))))
