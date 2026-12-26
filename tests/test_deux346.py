"""Phase 346 (docs/dc/545) : la comparaison de deux consoles, sur des relevés inventés. Ni Flycast ni disque."""
import copy
import pathlib
import struct
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "jeu"))
import deux346  # noqa: E402
import temple359  # noqa: E402

V = dict(o=1, vt=2, pv=30, mort=False, pos=[0.0, 0.0, 0.0])
E = dict(drapeaux=0, objet=5, degats=0, effets=0)


class Comparer(unittest.TestCase):
    def setUp(self):
        self.a = dict(graine=7, etage=1, fiches=[1], ids=[0x44, 0x1000], vaincus=[], ennemis=[dict(E), dict(E)], objets=[0], interrupteurs=[0], variantes=[1, 0], types=[0x92], nb_objets=[1],
                      vivants={0x1000: copy.deepcopy(V)})
        self.b = copy.deepcopy(self.a)

    def ecarts(self):
        return set(deux346.comparer(self.a, self.b)[0])

    def test_accord(self):
        self.b["vivants"][0x1000].update(o=9, pos=[3.0, 0.0, 4.0])              # adresse et place : libres
        self.assertEqual(deux346.comparer(self.a, self.b), ({}, dict(place=5, connus={})))

    def test_ecarts(self):
        for k, change in (("graine", lambda b: b.update(graine=8)), ("variantes", lambda b: b.update(variantes=[2, 0])), ("ids", lambda b: b["ids"].append(1)),
                          ("ennemis", lambda b: b["ennemis"][1].update(degats=4)), ("ennemis", lambda b: b["ennemis"].pop()),
                          ("ennemis", lambda b: b["ennemis"][0].update(objet=6)),           # vivant : une faute
                          ("interrupteurs", lambda b: b.update(interrupteurs=[1])), ("vivants", lambda b: b["vivants"].clear()),
                          ("vivants", lambda b: b["vivants"][0x1000].update(pv=1))):
            self.setUp()
            change(self.b)
            self.assertEqual(self.ecarts(), {k})

    def test_connus(self):
        """Mêmes écarts, mis à part pour un nid ou un Pan Arms ; un mur : moitié haute seulement."""
        for t in (0x42, 0x65, 0x44, 0xDF):
            self.setUp()
            for r in (self.a, self.b):
                r["ids"] = [t, 0x1000]
            self.b["ennemis"][1]["degats"] = 9                                   # un enfant
            self.b["vivants"][0x1000]["pv"] = 9
            f, info = deux346.comparer(self.a, self.b)
            want = {0x44: ({"ennemis", "vivants"}, 0), 0xDF: ({"vivants"}, 1)}.get(t, (set(), 2))   # Recobox : l'enfant seul
            self.assertEqual((set(f), sum(info["connus"].values())), want, t)
        for t, x, n in ((deux346.MUR, 0x50000, 0), (deux346.MUR, 1, 1), (0x92, 0x50000, 1), (0x92, 0xFFFF0000, 0), (deux346.CIBLE, 1, 0), (deux346.CIBLE, 2, 1), (0x92, 1, 1)):
            self.setUp()
            self.a["types"], self.b["objets"] = [t], [x]
            self.assertEqual(len(self.ecarts()), n, (t, x))

    def test_etages(self):
        self.b.update(etage=0, vivants={})                                       # pas au même étage : monstres vivants non comparés
        self.assertEqual(self.ecarts(), set())

    def test_coups_croises(self):
        """Achevé par les deux à la fois : seuls les bits du dernier coup peuvent différer, et sur un mort."""
        m = deux346.MORT
        for x, y, degats, n in ((m | 0x800000, m | 0xA00000, 0, 0), (0x800000, 0xA00000, 0, 1), (m, m | 0x1000000, 0, 1), (m, 0, 0, 1), (m, m | 0x100000, 1, 1)):
            self.setUp()
            self.a["ennemis"][0]["drapeaux"], self.b["ennemis"][0]["drapeaux"] = x, y
            self.b["ennemis"][0]["degats"] += degats
            self.assertEqual(len(self.ecarts()), n, (x, y, degats))

    def test_etat_croise(self):
        """Mort chez A, « sans dégât » chez B : excusé seulement si les deux l'ont déclaré vaincu et qu'il est absent partout."""
        for vaincus, present, n in (([0x1000], False, 0), ([], False, 1), ([0x1000], True, 1)):
            self.setUp()
            self.a["vaincus"], self.b["vaincus"] = [0x1000], vaincus
            if not present:
                self.a["vivants"], self.b["vivants"] = {}, {}
            self.a["ennemis"][0].update(drapeaux=0xE00, degats=609, objet=0xFFFF)
            self.assertEqual(len(self.ecarts()), n, (vaincus, present))

    def test_modules(self):
        """Table de fonctions dans un module du tas : l'adresse est libre, à 32 octets près. Dans le jeu, non."""
        for x, y, n in ((0x8C997F7C, 0x8C6FF31C, 0), (0x8C997F7C, 0x8C997F8C, 1), (0x8C997F7C, 0x8C26E120, 1), (0x8C26E120, 0x8C26E140, 1)):
            self.setUp()
            self.a["vivants"][0x1000]["vt"], self.b["vivants"][0x1000]["vt"] = x, y
            self.assertEqual(len(self.ecarts()), n, (hex(x), hex(y)))

    def test_rappy(self):
        """En fuite (1 PV) : vaincu, même sans le bit « mort ». Un autre monstre à 1 PV est vivant."""
        for vt, pv, d, want in ((deux346.RAPPY, 1, 0, True), (deux346.RAPPY, 451, 0, False), (deux346.MOTHMANT, 1, 0, False), (deux346.MOTHMANT, 9, deux346.MORT, True)):
            self.assertEqual(deux346.vaincu(vt, pv, d), want)
        self.a["vivants"] = {}
        self.b["vivants"][0x1000].update(vt=deux346.RAPPY, pv=1, mort=True)
        self.assertEqual(deux346.comparer(self.a, self.b), ({}, dict(place=0, connus={"Rappy en fuite chez un seul": 1})))

    def test_butin(self):
        for r in (self.a, self.b):
            r["ennemis"][0]["drapeaux"] = deux346.MORT
        self.b["ennemis"][0]["objet"] = 0xFFFF
        self.assertEqual(deux346.comparer(self.a, self.b), ({}, dict(place=0, connus={"numéro d'objet d'un mort": 1})))


class Vagues(unittest.TestCase):
    """temple359.appeles : les vagues que les événements d'un étage peuvent faire sortir (doc 561)."""

    def evt(self, *ev):                                                        # (événement, salle, vague, actions)
        actions, tete = b"", b""
        for i, salle, vague, a in ev:
            tete += struct.pack("<I6HI", i, 0, 1, salle, vague, 1, 0, len(actions))
            actions += a + b"\x01"
        return struct.pack("<4I", 0x10 + len(tete), 0x10, len(ev), 0) + tete + actions

    def test_chaine_et_oubli(self):
        e = self.evt((0x33, 5, 1, b"\x0c" + struct.pack("<I", 0x34)), (0x34, 5, 2, b"\x0a\x05\x00"), (0x35, 5, 4, b"\x0c" + struct.pack("<I", 0x213)), (0x213, 5, 5, b""))
        self.assertEqual(temple359.appeles(e, {0x33}), {(5, 1), (5, 2)})         # 0x35 : personne ne l'appelle, sa suite non plus
        self.assertEqual(len(temple359.appeles(e, {0x33, 0x35})), 4)
        self.assertEqual(len(temple359.appeles(e, {0x33}, {0x35})), 4)           # porté par un autre objet : compté comme appelé

    def test_action_inconnue(self):
        with self.assertRaises(temple359.Panne):
            temple359.appeles(self.evt((1, 1, 1, b"\x7f")), {1})


if __name__ == "__main__":
    unittest.main()
