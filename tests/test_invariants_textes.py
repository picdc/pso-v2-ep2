"""TEXTE-1 sur les 5 langues du disque : mêmes règles que pour le vidage. Doc : docs/dc/275. Sauté sans l'image de base."""
import sys
import unittest
from pathlib import Path

import test_image_outils as O
from invariants_menus import GROUPES, fautes_textes

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tools.convert import text  # noqa: E402


class Textes(unittest.TestCase):
    def test_langues(self):
        try:
            g = O.gdi("base")
        except (OSError, AssertionError, unittest.SkipTest):
            g = None
        if not g:
            self.skipTest("GDI de base absent")
        tailles = {}
        for langue in ("JAPANESE", "ENGLISH", "GERMAN", "FRENCH", "SPANISH"):
            with self.subTest(langue):
                s, _ = text.read_pair(*(g.lire(f"/PSO/TEXT{langue}.PR{n}") for n in (2, 3)))
                tailles[langue] = [s.count(k) for k in range(GROUPES)]
                self.assertEqual(list(fautes_textes(lambda a, i: s.get_bytes(a, i) if i < s.count(a) and s.is_ptr[a][i] else None,
                                                    langue == "JAPANESE")), [])
        for langue, t in tailles.items():            # seuls les noms d'attaques (9) et les messages 10 varient
            self.assertEqual({k for k in range(GROUPES) if t[k] != tailles["ENGLISH"][k]} - {9, 10}, set(), langue)


if __name__ == "__main__":
    unittest.main()
