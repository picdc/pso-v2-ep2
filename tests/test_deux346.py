"""Phase 346 (docs/dc/545) : la comparaison de deux consoles, sur des relevés inventés. Ni Flycast ni disque."""
import copy
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "jeu"))
import deux346  # noqa: E402

V = dict(o=1, vt=2, pv=30, mort=False, pos=[0.0, 0.0, 0.0])
E = dict(drapeaux=0, objet=5, degats=0, effets=0)


class Comparer(unittest.TestCase):
    def setUp(self):
        self.a = dict(graine=7, etage=1, fiches=[1], ids=[0x44, 0x1000], ennemis=[dict(E), dict(E)], objets=[0], interrupteurs=[0], variantes=[1, 0],
                      vivants={0x1000: copy.deepcopy(V)})
        self.b = copy.deepcopy(self.a)

    def ecarts(self):
        return set(deux346.comparer(self.a, self.b)[0])

    def test_accord(self):
        self.b["vivants"][0x1000].update(o=9, pos=[3.0, 0.0, 4.0])              # adresse et place : libres
        self.assertEqual(deux346.comparer(self.a, self.b), ({}, 5, 0))

    def test_ecarts(self):
        for k, change in (("graine", lambda b: b.update(graine=8)), ("variantes", lambda b: b.update(variantes=[2, 0])), ("ids", lambda b: b["ids"].append(1)),
                          ("ennemis", lambda b: b["ennemis"][1].update(degats=4)), ("ennemis", lambda b: b["ennemis"].pop()),
                          ("ennemis", lambda b: b["ennemis"][0].update(objet=6)),           # vivant : une faute
                          ("interrupteurs", lambda b: b.update(interrupteurs=[1])), ("vivants", lambda b: b["vivants"].clear()),
                          ("vivants", lambda b: b["vivants"][0x1000].update(pv=1))):
            self.setUp()
            change(self.b)
            self.assertEqual(self.ecarts(), {k})

    def test_etages(self):
        self.b.update(etage=0, vivants={})                                       # pas au même étage : monstres vivants non comparés
        self.assertEqual(self.ecarts(), set())

    def test_butin(self):
        for r in (self.a, self.b):
            r["ennemis"][0]["drapeaux"] = deux346.MORT
        self.b["ennemis"][0]["objet"] = 0xFFFF
        self.assertEqual(deux346.comparer(self.a, self.b), ({}, 0, 1))


if __name__ == "__main__":
    unittest.main()
