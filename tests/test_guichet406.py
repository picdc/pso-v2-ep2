"""Phases 406 et 407 (docs/dc/505-guichet-pnj.md) : recruter un PNJ au guichet de la guilde, PNJ au niveau du joueur."""
import math
import struct
import unittest

from banc import ARENA, needs_banc
from common import BASE, REPO, exe, tool, u32
from test_code_machine import LOG, USER, Script, log_entries, needs_build
from test_code_pnj import DIFF, JOUEURS, MODELES, Scene
from test_regles25x import man, src
from test_regles28x import ext, machine

N = "guichet406"
RECRUES = {10: 0, 11: 1, 12: 2, 13: 3, 14: 4, 37: 5, 16: 6, 17: 7, 42: 8}            # modèle : classe
MENU, AJOUT, DEFIL, CURSEUR, FICHE, FTEXTE, FERMER = (0x8C1A0080, 0x8C1A0148, 0x8C1CE1B0, 0x8C1CE200, 0x8C119A9C, 0x8C119B2C, 0x8C0DCB58)
TEXTE, GUILDE, LIBRE, CHAT = 0x8C22107C, 0x8C2210D4, 0x8C221174, 0x8C02E95C
OUVRIR, LISTE, ANNULER, JOUEUR, NOM = 0x8C208B00, 0x8C209008, 0x8C208DD0, 0x8C021EF8, 0x8C1C7C74
HL_OUVRIR, HL_LISTE, ENVOI = 0x8C1597D4, 0x8C159A50, 0x8C036BEC
GAINS, PMT, RARE = 0x8C025178, 0x8C1C7BC0, 0x8C1C8564          # phase 499 : stats du niveau, ItemPMT (talons : aucune entrée)
NOMBRE = 12                                                    # phase 499 : lignes du menu (avec les classes GC)
SEQ, WIN, MOI = USER, USER + 0x1000, USER + 0x2000


class Forme(unittest.TestCase):
    def test_mots(self):
        for h in man(N)["hooks"]:
            self.assertEqual(h["kind"], "word")
            self.assertEqual(u32(int(h["at"], 16)), int(h["expect"], 16), h["at"])

    def test_un_seul_appel(self):
        """8C110B74 n'est lu que par le traitant 6x69 : les PNJ parlants des quêtes ont leurs propres mots."""
        lit = [a for a in range(0x8C110984, 0x8C110B6A, 2)
               if (v := struct.unpack_from("<H", exe(), a - BASE)[0]) >> 12 == 0xD and (a & ~3) + 4 + 4 * (v & 0xFF) == 0x8C110B74]
        self.assertTrue(lit)

    def test_options(self):
        g, v = tool(N), tool("pnj317")._value
        a = ["x", "--guichet-niveau", "modele", "y"]
        self.assertEqual((g.take(a, v), a), ("modele", ["x", "y"]))
        self.assertEqual(g.take([], v), "joueur")
        self.assertIsNone(g.take(["--guichet=off"], v))
        for bad in (["--guichet", "on"], ["--guichet-niveau", "5"], ["--guichet", "off", "--guichet-niveau", "joueur"]):
            with self.assertRaises(SystemExit):
                g.take(list(bad), v)
        self.assertEqual(src(N).count(g.LIGNE), 1)

    @unittest.skipUnless(MODELES.exists(), "modèles absents")
    def test_recrues(self):
        """Nom et classe de la liste : ceux du fichier de modèles du jeu."""
        b = MODELES.read_bytes()
        noms = "HUmar HUnewearl HUcast RAmar RAcast RAcaseal FOmarl FOnewm FOnewearl".split()
        for m, c in RECRUES.items():
            nom = b[80 * m:80 * m + 16].split(b"\0")[0].decode()
            self.assertEqual(b[80 * m + 0x31], c, nom)
            cf = struct.unpack_from("<I", b, 80 * m + 0x34)[0]
            self.assertRegex(src(N), rf'{{{m}, "{nom.capitalize()}", "{noms[c]}", \d+, {c}, 0x{cf:X}}}')


@needs_build
class Menu(unittest.TestCase):
    """Le menu sous qemu ; fenêtres, textes et envoi remplacés par des talons."""

    @classmethod
    def setUpClass(cls):
        cls.noms = {MENU: "menu", AJOUT: "ligne", DEFIL: "", CURSEUR: "", FICHE: "fiche", FTEXTE: "description", FERMER: "fermer",
                    TEXTE: "texte", GUILDE: "guilde", LIBRE: "", CHAT: "envoi", OUVRIR: "origine:ouvrir", LISTE: "origine:liste",
                    ANNULER: "origine:annuler", NOM: "", HL_OUVRIR: "hl:ouvrir", HL_LISTE: "hl:liste", ENVOI: "6x69",
                    GAINS: "", PMT: "", RARE: ""}
        rend = {MENU: WIN, FICHE: WIN + 0x200, LIBRE: 1}
        cls.m, cls.sym = machine(N, {a: (rend.get(a, 0), a in (CHAT, FTEXTE)) for a in cls.noms})

    def jouer(self, choix, entree="ext406_liste", quete=0, joueurs=(1,), diff=0, niv=1):
        """choix : (curseur, état de la fenêtre) à chaque image après l'ouverture. Rend (journal, texte, état, issue)."""
        m, y, t = self.m, self.sym, Script()
        for a, v in ((DIFF, diff), (0x8C4ED300, quete), (0x8C428D48, 0), (MOI + 0x184, MOI + 0x1000), (MOI + 0x1018, 76),
                     (y["ext407_niveau"], niv), (y["ext406_phase"], 2), (y["ext406_menu"], 0xDEAD0000), (SEQ + 0x34, 9)):
            t.w32(a, v)
        for i, k in enumerate(joueurs):                        # 1 : moi, 2 : humain, 3 : PNJ, 0 : libre
            t.w32(JOUEURS + 4 * i, k and MOI + 0x2000 * i)
            t.w32(MOI + 0x2000 * i + 0x308, k)
        t.w32(SEQ + 0x3C, 9)
        t.call(y["ext408_ouvrir" if entree.startswith("ext408") else "ext406_ouvrir"], SEQ)
        for c, etat in [(0, 0), *choix]:
            t.w32(m.stub(CURSEUR) + 20, c)                     # valeur rendue par le talon
            t.w32(WIN + 0x80, etat)
            t.call(y[entree], SEQ)
        t.dump(LOG, 0x4000)
        t.dump(y["ext406_texte"], 64)
        t.dump(SEQ + 0x24, 0x1C)
        *_r, log, texte, seq = m.run(t)
        noms = list(self.noms.values())
        self.sortie = struct.unpack_from("<I", seq, 0x18)[0]
        return ([noms[e[0]] for e in log_entries(log) if noms[e[0]]], texte.split(b"\0")[0].decode(),
                struct.unpack_from("<I", seq)[0], struct.unpack_from("<I", seq, 0x10)[0])

    def test_quetes(self):
        j, _t, _e, _i = self.jouer([(0, 0), (0, 2)])
        self.assertEqual(j, ["origine:ouvrir", "texte", "menu", "ligne", "ligne", "fermer", "origine:liste"])

    def test_recruter(self):
        for k, m in enumerate(RECRUES):
            j, t, etat, issue = self.jouer([(1, 2), (k, 0), (k, 2)])
            self.assertEqual(j[7:7 + NOMBRE + 3], ["menu"] + ["ligne"] * NOMBRE + ["fiche", "description"])
            self.assertEqual(j[-4:], ["fermer", "fermer", "envoi", "texte"], j)
            self.assertEqual((t.split(" will")[1], etat, issue), ("\njoin your team.", 12, 0))

    def test_fiche(self):
        """Niveau, classe, arme et technique ; niveau du joueur, puis du modèle. Phase 499 : technique selon le niveau (/ 6 pour
        une force, plafond 30 ; / 12 sinon, plafond 15)."""
        for diff, niv, k, attendu in ((0, 1, 0, "HUmar  Lv 77\n\nNo techniques"), (0, 2, 0, "HUmar  Lv 19\n\nNo techniques"),
                                      (3, 2, 7, "FOnewm  Lv 193\n\nZonde Lv 30"), (1, 2, 8, "FOnewearl  Lv 55\n\nFoie Lv 10"),
                                      (2, 2, 6, "FOmarl  Lv 60\n\nBarta Lv 10"), (0, 1, 1, "HUnewearl  Lv 77\n\nZonde Lv 7"),
                                      (0, 1, 10, "RAmarl  Lv 77\n\nBarta Lv 7"), (0, 1, 11, "FOmar  Lv 77\n\nFoie Lv 13"),
                                      (0, 1, 9, "HUcaseal  Lv 77\n\nNo techniques")):
            self.assertEqual(self.jouer([(1, 2), (k, 0)], diff=diff, niv=niv)[1], attendu)

    def test_refus(self):
        for joueurs in ((1, 3, 3, 3), (1, 2, 2, 3), (1, 2)):
            j, _t, etat, issue = self.jouer([(1, 2)], joueurs=joueurs)
            self.assertEqual(j[-2:], ["fermer", "texte"])
            self.assertNotIn("envoi", j)
            self.assertEqual((etat, issue), (12, 0))
        self.assertIn("envoi", self.jouer([(1, 2), (0, 2)], joueurs=(1, 0, 3, 3))[0])

    def test_annuler(self):
        """B dans la liste : premier menu. B au premier menu : au revoir."""
        j, _t, etat, issue = self.jouer([(1, 2), (0, 4), (0, 0), (0, 4)])
        self.assertEqual(j.count("menu"), 3)
        self.assertEqual((j[-1], etat, issue), ("guilde", 12, 0))
        self.assertNotIn("envoi", j)

    def test_prets(self):
        """Membres prêts : un PNJ loin ne compte pas ; un humain loin, ou sur un autre étage, si."""
        def vu(autre, x, etage):
            t = Script().w32(0x8C428D58, 0)
            for i, (k, px, e) in enumerate(((1, 0, 0), (autre, x, etage))):
                t.w32(JOUEURS + 4 * i, MOI + 0x2000 * i)
                for o, v in ((0x308, k), (0x3C, struct.unpack("<I", struct.pack("<f", px))[0]), (0x37C, e)):
                    t.w32(MOI + 0x2000 * i + o, v)
            return self.m.run(t.call(self.sym["ext406_prets"]))[0]
        self.assertEqual([vu(*x) for x in ((3, 40, 0), (3, 900, 0), (3, 0, 1), (2, 40, 0), (2, 60, 0), (2, 0, 1))], [1, 1, 1, 1, 0, 0])

    def test_hors_ligne(self):
        j, _t, etat, _i = self.jouer([(1, 2), (0, 2)], "ext408_liste")
        self.assertEqual((j[0], j[-2:], etat, self.sortie), ("hl:ouvrir", ["6x69", "texte"], 5, 0))
        self.assertNotIn("envoi", j)
        j, *_ = self.jouer([(0, 2), (0, 0)], "ext408_liste")
        self.assertEqual(j[-4:], ["fermer", "guilde", "hl:liste", "hl:liste"])
        j, _t, etat, _i = self.jouer([(1, 2)], "ext408_liste", joueurs=(1, 3, 3, 3))
        self.assertEqual((j[-1], "6x69" in j, etat, self.sortie), ("texte", False, 5, 0))

    def test_en_quete(self):
        j, *_ = self.jouer([(0, 2), (0, 0), (0, 0)], "ext406_annuler", quete=1)
        self.assertEqual(j[-5:], ["fermer", "guilde", "origine:annuler", "origine:annuler", "origine:annuler"])
        self.assertIn("envoi", self.jouer([(1, 2), (2, 2)], "ext406_annuler", quete=1)[0])


@needs_banc
@needs_build
class Niveau(unittest.TestCase):
    def test_table_des_stats(self):
        """PNJ créé par la vraie commande 6x69 : modèle seul, puis demandé au guichet."""
        img, extra, sym = ext(N)
        for diff, base in ((0, 0), (1, 25), (3, 150)):
            for m in (10, 17):
                vu = []
                for demande in (0, 1):
                    s = Scene(img, diff)
                    for a, d in extra.items():
                        s.b.poke(a, d)
                    st = s.b.r32(s.moi + 0x184)
                    s.b.w32(st + 0x18, 76)
                    if demande:
                        s.b.w32(sym["ext407_attendu"], m + 1)
                    p = s.pnj(m)
                    if demande:                                # derrière le joueur (place 1 : de côté aussi)
                        a, b = (struct.unpack("<3f", s.b.peek(x + 0x3C, 12)) for x in (s.moi, p))
                        self.assertAlmostEqual(math.dist(a, b), math.hypot(12, 10), 1)
                        self.assertEqual(s.b.r32(sym["ext407_ici"]), 0)
                    self.assertEqual(s.b.r32(sym["ext407_attendu"]), 0)
                    q = s.b.r32(p + 0x184)
                    vu.append((s.b.r32(q + 0x18), s.max_pv(p)))
                modele = min(198, struct.unpack_from("<H", exe(), 0x8C317898 + 0x28 * m + 2 - BASE)[0] + base)
                self.assertEqual([v[0] for v in vu], [modele, 76], (m, diff))
                self.assertEqual(vu[0][1] < vu[1][1], modele < 76, vu)

    def test_hors_ligne(self):
        """Les vraies commandes, sans talon : 6x69 fabriqué par le guichet ; places 3, 2, 1 ; niveau du joueur."""
        img, extra, sym = ext(N)
        s = Scene(img)
        for a, d in extra.items():
            s.b.poke(a, d)
        s.b.w32(s.b.r32(s.moi + 0x184) + 0x18, 76)
        for place, m in ((3, 10), (2, 17), (1, 42)):
            s.b.poke(0x8C4E8C54, MODELES.read_bytes()[80 * m:80 * m + 80])
            s.b.w32(0x8C4E8CA4, 1)
            k = list(RECRUES).index(m)
            for n, v in (("hors_ligne", 1), ("phase", 2), ("curseur", k), ("fiche", 0), ("menu", ARENA)):
                s.b.w32(sym["ext406_" + n], v)
            s.b.w32(ARENA + 0x80, 2)                           # fenêtre validée
            s.b.stubs({CURSEUR: k, FERMER: 0})
            s.run(sym["ext408_liste"], ARENA + 0x1000)
            s.b.stubs({})
            self.assertEqual((s.b.r32(ARENA + 0x1024), s.b.r32(ARENA + 0x103C)), (5, 0))
            p = s.b.r32(JOUEURS + 4 * place)
            self.assertTrue(p, place)
            self.assertEqual((s.s16(p + 0x308), s.b.r32(p + 0x5FC), s.b.r32(s.b.r32(p + 0x184) + 0x18)), (3, m, 76))


if __name__ == "__main__":
    unittest.main()
