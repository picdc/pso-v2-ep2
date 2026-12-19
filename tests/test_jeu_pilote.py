"""Le vrai jeu dans Flycast (phase 160, lot 9) : Ruines 3 en Ultimate. Lent ; sauté sans Flycast, image ou console d'essai."""
import pathlib
import shutil
import sys
import unittest

import common

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "jeu"))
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


if __name__ == "__main__":
    unittest.main()
