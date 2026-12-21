"""Phase 261 : corrections du banc GC ↔ DC (tests/jeu/banc_gc_dc.py ; doc 343 §4, doc 380), sans émulateur."""
import sys
import unittest

from common import REPO

sys.path.insert(0, str(REPO / "tests/jeu"))
import banc_gc_dc as B  # noqa: E402

TABLE_GC, TABLE_DC = (21, 35, 990), (21, 33, 940)     # RAcaseal avec Handgun (doc 343 §3)


def joueur(cote, champ_atp, table, **k):
    r = dict(pvmax=31, evp=36, dfp=33, ata=k.pop("ata", 103), atp=champ_atp, pos=[0, 0, 0], bp=dict(atp=20))
    return r | B.atp_egal(cote, champ_atp, 20, table)


class Atp(unittest.TestCase):
    def test_perimetre_egal(self):
        """Le champ GC +0x2C8 (20) n'a pas le min de la table ; le DC +0x1AA (41) l'a : même base, 41."""
        g, d = B.atp_egal("gc", 20, 20, TABLE_GC), B.atp_egal("dc", 41, 20, TABLE_DC)
        self.assertEqual((g["atp_base"], d["atp_base"]), (41, 41))
        self.assertEqual((g["atp_affiche"], d["atp_affiche"]), (55, 53))

    def test_ecarts_joueur(self):
        """Plus d'écart « ATP 20 contre 41 » ; l'écart réel (table, ATP affiché) reste signalé."""
        gc = dict(joueur=joueur("gc", 20, TABLE_GC), monstres=[])
        dc = dict(joueur=joueur("dc", 41, TABLE_DC, ata=98), monstres=[])
        e = B.ecarts(gc, dc)
        self.assertFalse([x for x in e if x.startswith("joueur atp_base")])
        self.assertTrue([x for x in e if x.startswith("joueur atp_affiche")])
        self.assertTrue([x for x in e if x.startswith("joueur table")])
        same = dict(joueur=joueur("dc", 41, TABLE_GC), monstres=[])
        self.assertEqual(B.ecarts(gc, same), [])

    def test_stats_forcees(self):
        """Mêmes stats forcées : champs de combat par la règle de chaque côté."""
        g, d = B.champs_force("gc", 1500, 2000, TABLE_GC), B.champs_force("dc", 1500, 2000, TABLE_GC)
        self.assertEqual((g["atp"], d["atp"]), (1500, 1521))
        self.assertEqual(g["ata"], d["ata"])
        self.assertEqual(g["ata"], 299)


class Liste(unittest.TestCase):
    def test_sans_doublons(self):
        l = [(0x80A00000, "TObjEneBm5GibonU"), (0x80A10000, "TObjEneMerillLia"), (0x80A00000, "TObjEneBm5GibonU")]
        self.assertEqual(B.sans_doublons(l), l[:2])


class Essais(unittest.TestCase):
    def test_resume_et_cible(self):
        cote = dict(essais=[dict(coups=[[10, 31, "1001", 12, 3], [50, 26, "1002", 20, 11]], frappe=[[5, 200, "1001", "g"]],
                                 cible=dict(pos=[1, 2, 3])),
                            dict(coups=[[7, 31, "1001", 12, 3]], frappe=[[9, 210, "1001", "g"], [20, 190, "1001", "g"]])])
        r = B.resume(cote)
        self.assertEqual(r["recus"], [2, 1])
        self.assertEqual(r["degats_phase"], {"31<-12": 2, "26<-20": 1})
        self.assertEqual(r["frappe"]["g"], dict(n=3, min=190, max=210, moyenne=200))
        self.assertEqual(B.cible_gc(cote, 0), dict(pos=[1, 2, 3]))
        self.assertIsNone(B.cible_gc(cote, 5))
        self.assertIsNone(B.cible_gc(None, 0))

    def test_ecarts_degats_sur_essais(self):
        m = dict(classe="g", pos=[0, 0, 0], pvmax=1, atp=1, evp=1, dfp=1, ata=1)
        gc = dict(joueur=joueur("gc", 20, TABLE_GC), monstres=[m], essais=[dict(coups=[[1, 31, "1", 12, 3]])])
        dc = dict(joueur=joueur("dc", 41, TABLE_GC), monstres=[dict(m, vt="0x1")], essais=[dict(coups=[[1, 62, "1", 12, 3]])])
        self.assertEqual(B.ecarts(gc, dc), ["dégâts reçus : GC [31], DC [62]"])


if __name__ == "__main__":
    unittest.main()
