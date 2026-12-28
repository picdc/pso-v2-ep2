"""Phase 463 (docs/dc/603) : le banc à quatre n'excuse un écart de dégâts que si deux 6x0A croisés l'expliquent."""
import pathlib
import sys
import tempfile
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

    def filtre(self, *a, envois=((2, 0x1000, 744), (1, 0x1000, 743)), drapeaux=(0x20000600, 0x20000600)):
        coups = {0x1000: [(d, f) for (_c, _e, d), f in zip(envois, drapeaux)]}
        with mock.patch.object(Q.croises463, "messages", return_value=(list(envois), 0)), mock.patch.object(Q, "coups_serveur", return_value=coups):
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

    def test_drapeaux_croises(self):
        """Phase 444, étage 7 : le 6x0A porte aussi les drapeaux ; chaque côté a exactement un des deux derniers paquets."""
        e, r = self.ecarts(flags=0x200000)
        self.assertEqual(self.filtre(e, r, drapeaux=(0x20000600, 0x20200600)), ({}, {"0x1000": [744, 743]}))
        self.assertEqual(self.filtre(e, r, drapeaux=(0x20000600, 0x20400600)), (e, {}))

    def test_arrivant(self):
        """Phase 444, étages 10 et 11 : l'arrivant a copié le total du chef, qui est l'avant-dernier."""
        f = lambda d: dict(drapeaux=0, objet=1, degats=d, effets=0)          # noqa: E731
        r = [dict(ennemis=[f(d)]) for d in (1978, 1964, 1978)]
        e = dict(AB=dict(ennemis=[(0, "0xdf", f(1978), f(1964))], vivants=[("0x1000", "pv", "0x8c", [97, 111])]))
        env = [(2, 0x1000, 1978), (1, 0x1000, 1964)]
        self.assertEqual(self.filtre(e, r, envois=env)[0], {})
        self.assertEqual(self.filtre(e, r, envois=[(3, 0x1000, 1900), *env])[0], e)     # il a déjà frappé : pas une copie
        r[2]["ennemis"][0]["degats"] = 1970
        self.assertEqual(self.filtre(e, r, envois=env)[0], e)

    def test_lecture_du_journal(self):
        """Le total et les drapeaux d'un 6x0A dans un journal de newserv (fabriqué)."""
        with tempfile.NamedTemporaryFile("w", suffix=".log") as h:
            h.write("I 1 2026-12-28 03:08:20 - [Commands] Received from C-1 (x) (version=GC command=60 flag=00)\n"
                    "0000 | 60 00 10 00 0A 03 55 12 55 02 66 07 00 02 B0 20 | `\n")
            h.flush()
            self.assertEqual(Q.coups_serveur(h.name), {0x1255: [(1894, 0x20B00200)]})


if __name__ == "__main__":
    unittest.main()
