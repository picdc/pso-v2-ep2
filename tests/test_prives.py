"""Phase 479 (docs/dc/625) : seul un fichier à fournir absent en entier fait sauter un test."""
import pathlib
import tempfile
import unittest
import unittest.mock

import prives


class Raison(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = pathlib.Path(t.name)
        (self.d / "la").mkdir()
        p = unittest.mock.patch.object(prives, "FOURNIR", [(self.d / "la", "présent", "x"), (self.d / "absent", "disque", "VAR=…")])
        p.start()
        self.addCleanup(p.stop)

    def erreur(self, chemin):
        try:
            open(chemin)
        except FileNotFoundError as e:
            return e

    def test_absent(self):
        self.assertEqual(prives.raison_exc(self.erreur(self.d / "absent")), "à fournir : disque (VAR=…)")
        self.assertEqual(prives.raison_exc(self.erreur(self.d / "absent" / "f.bin")), "à fournir : disque (VAR=…)")

    def test_reste_une_erreur(self):
        """Fichier absent d'un dossier présent, fichier sans rapport, autre exception."""
        self.assertIsNone(prives.raison_exc(self.erreur(self.d / "la" / "f.bin")))
        self.assertIsNone(prives.raison_exc(self.erreur(self.d / "absent-aussi")))
        self.assertIsNone(prives.raison_exc(ValueError("x")))

    def test_sous_processus(self):
        ligne = "Traceback…\nFileNotFoundError: [Errno 2] No such file or directory: '{}'\n"
        self.assertTrue(prives.raison_sortie(ligne.format(self.d / "absent")))
        self.assertIsNone(prives.raison_sortie(ligne.format(self.d / "la" / "f.bin")))
        self.assertIsNone(prives.raison_sortie(ligne.format(self.d / "absent") + "AssertionError\n"))

    def test_bilan(self):
        self.assertEqual(len(prives.bilan()), 2)


if __name__ == "__main__":
    unittest.main()
