"""Phase 458 (docs/dc/606) : quêtes à deux. q082 et q295 servies pour un joueur seul ; banc : tous les comptes sans conditions,
quête envoyée vérifiée. Données inventées, aucun fichier de quête."""
import pathlib
import tempfile
import unittest

from common import REPO as EP2, tool


def k():
    return tool("quest452")


class Seules(unittest.TestCase):
    def test_seules(self):
        self.assertEqual(k().SOLO, {82, 295})

    def test_json(self):
        """Seule : « V_NumPlayers == 1 », ajouté à l'AvailableIf du GC s'il y en a un ; les autres ne changent pas."""
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            m = k()
            self.assertEqual(m.meta(82, d), {"ClientCustomizationOnly": True, "Joinable": False, "AvailableIf": "V_NumPlayers == 1"})
            self.assertEqual(m.meta(295, d), {"ClientCustomizationOnly": True, "Joinable": False, "AvailableIf": "V_NumPlayers == 1"})
            (d / "events").mkdir()
            (d / "events" / "q295.json").write_text('{"AvailableIf": "V_Event == 3"}')
            self.assertEqual(m.meta(295, d)["AvailableIf"], "(V_Event == 3) && V_NumPlayers == 1")
            self.assertNotIn("AvailableIf", m.meta(141, d))


class Banc(unittest.TestCase):
    def test_banc(self):
        """Le banc lève les conditions de tous les comptes et refuse une autre quête que celle demandée (q219 à deux : 5-1 jouée)."""
        s = (EP2 / "tests/jeu/quete453.py").read_text()
        self.assertIn("for compte in lu():", s)
        self.assertIn('raise Panne(f"quête envoyée', s)
        self.assertIn("--r255-script", s)
        self.assertIn("--conditions", s)


if __name__ == "__main__":
    unittest.main()
