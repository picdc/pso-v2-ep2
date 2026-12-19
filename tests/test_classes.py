"""Tournée des classes créables, rejouée sur l'original : le résultat est tests/classes.csv (docs/dc/274). Environ 90 secondes."""
import csv
import unittest

from banc import needs_banc
from test_donnees_lecture import SOURCE


@needs_banc
@unittest.skipUnless(SOURCE.exists(), "absent : image du disque")
class Classes(unittest.TestCase):
    def test_tournee(self):
        import classes as K
        with open(K.RESULTATS, newline="") as f:
            bon = list(csv.DictReader(f))
        vu = [{k: str(v) for k, v in r.items()} for r in K.tournee()]
        self.assertEqual([(r["sorte"], r["type"], r["zone"]) for r in vu], [(r["sorte"], r["type"], r["zone"]) for r in bon])
        for a, b in zip(vu, bon):
            with self.subTest(a["nom"]):
                self.assertEqual(a, b)
                self.assertEqual(a["etat"], "ok")                    # ni faute, ni fuite, ni mémoire basse écrite

    def test_aller_retour(self):
        """Changer d'étage avec les vrais placements ne laisse rien dans les deux tas."""
        import classes as K
        for a, b in ((1, 2), (3, 11), (6, 8)):
            with self.subTest((a, b)):
                r = K.aller_retour(a, b)
                self.assertEqual(r[:2], r[2:])


if __name__ == "__main__":
    unittest.main()
