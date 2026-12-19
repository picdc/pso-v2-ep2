"""Le vrai jeu dans Flycast (phase 160, lot 9) : Ruines 3 en Ultimate, boss, en ligne. Lent ; sauté sans Flycast, image ou console d'essai."""
import pathlib
import shutil
import sys
import unittest

import common

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "jeu"))
import boss  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import pilote  # noqa: E402
import visite  # noqa: E402

GDI = pilote.REPO.parent / "scratch/p157/gdi/disc.gdi"


@unittest.skipUnless(common.SLOW, "lent")
@unittest.skipUnless(shutil.which("flycast") and shutil.which("Xvfb") and GDI.exists() and pilote.BASE.exists(),
                     "Flycast, Xvfb, image ou console d'essai absents")
class Jeu(unittest.TestCase):
    def test_ruines3_ultimate(self):
        with pilote.Partie(GDI, "test", 97, "0-3") as p:
            p.images(60)
            p.accelerer()
            visite.demarrer(p)
            for v in range(3):
                r = visite.visiter(p, 10, 3, v)
                self.assertEqual((r["zone"], r["difficulte"], r["variante"]), ("ruines3", "Ultimate", v))
                self.assertGreater(r["objets"], 100)

    def test_boss(self):
        """Les quatre boss, de l'apparition au drapeau de victoire ; Dark Falz avec deux formes, puis trois."""
        with pilote.Partie(GDI, "test-boss", 97, "0-3") as p:
            p.images(60)
            p.accelerer()
            visite.demarrer(p)
            for zone, diff, dernier in ((11, 3, 22), (12, 3, 32), (13, 3, None), (14, 0, 9), (14, 3, 14)):
                visite.visiter(p, zone, diff)
                p.lua(f"for i = 0, 127 do flycast.memory.write8({boss.DRAPEAUX + 0x80 * diff} + i, 0) end")
                _, etats = boss.combat(p, zone, diff)
                self.assertEqual(etats[-1] if etats else None, dernier, (zone, diff))

    @unittest.skipUnless((pilote.NEWSERV / "build-newserv/newserv").exists(), "newserv absent")
    def test_annulation(self):
        """B pendant la numérotation, deux fois : retour aux menus, pas de nouvel appel ; puis connexion normale."""
        with pilote.Partie(GDI, "test-annuler", 97, "0-3", serveur=True) as p:
            p.images(60)
            self.assertEqual(enligne.annuler(p), [(enligne.ANNULE, 2)] * 2 + [(0, visite.EN_LIGNE)])

    @unittest.skipUnless((pilote.NEWSERV / "build-newserv/newserv").exists(), "newserv absent")
    def test_progression_en_ligne(self):
        """Connexion rapide (157), puis les quatre boss vaincus en ligne et toutes les zones ouvertes hors ligne (156)."""
        r = enligne.jouer(GDI, "test-enligne", 97, "0-3", tous=True)
        self.assertNotIn("panne", r)
        self.assertEqual((r["avant"], r["foret"]), ([], [0x14]))
        self.assertEqual(r["dragon"], [0x14, 0x16, 0x17, 0x18])
        self.assertEqual(r["hors_ligne"], [0x14, 0x16, 0x17, 0x18, 0x20, 0x21, 0x29, 0x2A, 0x30, *range(0x32, 0x38)])
        self.assertEqual(r["zones"], [1, 3, 6, 8])

    @unittest.skipUnless((pilote.NEWSERV / "build-newserv/newserv").exists(), "newserv absent")
    def test_a_deux(self):
        """Rejoindre n'écrit rien ; boss vaincu sans l'invité : pour l'hôte seul ; avec l'invité : pour les deux (156)."""
        r = multi.jouer(GDI, "test-duo")
        self.assertNotIn("panne", r)
        self.assertEqual(r["arrivee"], dict(hote=[], invite=[], partie_invite=[]))
        self.assertLess(max(r["ecart_ville"], r["ecart_foret"]), 5)
        self.assertEqual(r["dragon_sans_invite"], dict(hote=[0x14, 0x16, 0x17, 0x18], invite=[0x14],
                                                       partie_invite=[0x14, 0x16, 0x17]))
        self.assertEqual(r["derolle_ensemble"]["invite"], [0x14, 0x20, 0x21])
        self.assertEqual((r["hors_ligne"], r["zones"]), ([0x14, 0x20, 0x21], [1, 6]))


if __name__ == "__main__":
    unittest.main()
