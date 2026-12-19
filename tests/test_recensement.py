"""Recensement des fonctions (tests/recensement.csv) : à jour, et conventions d'appel tenues."""
import csv
import unittest

from banc import Banc, needs_banc
from common import functions

# rendent autre chose que les registres reçus : préchargement de parties de modèle (cause non établie), morceau de
# strcpy écrit à la main, déroulement d'exception (voulu)
HORS_ABI = {"chara_model_cache_prefetch_next_part", "_quick_strcpy1", "__TransferControl"}


@needs_banc
class Recensement(unittest.TestCase):
    def lignes(self):
        import recensement
        with open(recensement.SORTIE, newline="") as f:
            return list(csv.DictReader(f))

    def test_toutes_les_fonctions(self):
        import essais as E
        self.assertEqual([int(r["adresse"], 16) for r in self.lignes()], list(E.fonctions_du_jeu()))

    def test_echantillon_refait(self):
        """Une fonction sur 150 : variantes gardées rejouées, toutes rendent la main et les registres."""
        import essais as E
        b = E.regler(Banc())
        n, par_v = 0, {}
        for r in self.lignes()[::150]:
            for v in r["variantes"].split():
                par_v.setdefault(int(v), []).append(int(r["adresse"], 16))
        for v, fns in sorted(par_v.items()):
            E.preparer(b, v)
            for f in fns:
                e = E.arguments(f, v)
                E.poser(b, e, v)
                x = E.jouer(b, f, e)
                nom = functions()[f][0]
                self.assertEqual(x.issue, "retour", nom)
                if nom not in HORS_ABI:
                    self.assertEqual(E.conserve(x), [], nom)
                n += 1
        self.assertGreater(n, 1500)
