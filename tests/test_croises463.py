"""Phase 463 (docs/dc/603) : le banc à quatre n'excuse un écart de dégâts que si deux 6x0A croisés l'expliquent."""
import pathlib
import sys
import unittest
from unittest import mock

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI / "jeu"), str(ICI.parent / "tools")]
import quatre370 as Q  # noqa: E402
from croises463 import croises  # noqa: E402


class Croises(unittest.TestCase):
    def test_cas_mesures(self):
        """Les trois écarts vus à la phase 462 : (totaux par console, derniers envois)."""
        self.assertTrue(croises([744, 743, 743, 743], [(3, 729), (2, 744), (1, 743)]))
        self.assertTrue(croises([347, 349, 349, 349], [(3, 332), (2, 347), (1, 349)]))
        self.assertTrue(croises([2067, 2066, 2066], [(4, 2071), (3, 2067), (2, 2066)]))

    def test_vraies_fautes(self):
        for v, e in (([744, 743, 743], [(1, 743)]),                     # un seul envoi
                     ([744, 743, 743], [(1, 744), (1, 743)]),           # même console
                     ([744, 740, 740], [(2, 744), (1, 743)]),           # total jamais envoyé
                     ([744, 744, 743], [(2, 744), (1, 743)]),           # deux consoles en retard
                     ([0, 743, 743], [(2, 744), (1, 743)]),             # arrivant sans les dégâts
                     ([76, 76, 76, 56], [(3, 56), (3, 76)]),            # arrivant en retard d'un coup (doc 603 §6 bis)
                     ([744, 743, 742], [(2, 744), (1, 743)])):
            self.assertFalse(croises(v, e), (v, e))

    def ecarts(self, flags=0):
        a, b = (dict(drapeaux=0x20000600, objet=1, degats=d, effets=0) for d in (744, 743))
        b["drapeaux"] ^= flags
        r = [dict(ennemis=[a]), dict(ennemis=[b])]
        return dict(AB=dict(ennemis=[(0, "0xde", a, b)], vivants=[("0x1000", "pv", "0x8c9ae294", [72, 73])])), r

    def filtre(self, *a, envois=((2, 0x1000, 744), (1, 0x1000, 743))):
        with mock.patch.object(Q.croises463, "messages", return_value=(list(envois), 0)):
            return Q.sans_croises(*a, None)

    def test_filtre(self):
        self.assertEqual(self.filtre(*self.ecarts()), ({}, {"0x1000": [744, 743]}))

    def test_filtre_garde_le_reste(self):
        e, r = self.ecarts(flags=0x800)                                 # un autre état diffère : la faute reste
        self.assertEqual(self.filtre(e, r), (e, {}))
        e, r = self.ecarts()
        self.assertEqual(self.filtre(e, r, envois=[(1, 0x1000, 743)]), (e, {}))
        e["AB"]["graine"] = [1, 2]
        self.assertEqual(self.filtre(e, r)[0], dict(AB=dict(graine=[1, 2])))


if __name__ == "__main__":
    unittest.main()
