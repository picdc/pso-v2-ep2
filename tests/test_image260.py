"""Phase 260 : image commune (tools/dc/image260.py) ; toutes les règles GC, de Lieux (0 à 4) et d'Objets (16 à 21)."""
import json
import pathlib
import tempfile
import unittest

from common import REPO, tool


class Image(unittest.TestCase):
    def test_copie_rabarta(self):
        """La copie de travail d'ext/items176 (Rabarta, phase 240) garde ses inclusions (regles254) en chemins absolus."""
        m = tool("image260")
        src = REPO / "ext" / "items176" / "core.json"
        saved = list(m.zone154.INCLUDES)
        try:
            if src not in m.zone154.INCLUDES:
                m.zone154.INCLUDES.append(src)
            with tempfile.TemporaryDirectory() as d:
                self.assertIsNotNone(m.regles236.merge_rabarta(d))
                man = json.loads((pathlib.Path(d) / "items176-regle240.json").read_text(encoding="utf-8"))
                for x in man.get("include", []) + man["sources"]:
                    self.assertTrue(pathlib.Path(x).is_absolute() and pathlib.Path(x).exists(), x)
                self.assertIn(str((REPO / "ext" / "regles254" / "core.json").resolve()), man.get("include", []))
        finally:
            m.zone154.INCLUDES[:] = saved

    def test_toutes_les_regles(self):
        """Les deux listes de règles sont dans la même chaîne."""
        m = tool("image260")
        self.assertEqual(sorted(n for n, _d in m.regles236.RULES.values()), [0, 1, 2, 3, 4])
        self.assertIn("regles251", tool("regles250").MODULES)


if __name__ == "__main__":
    unittest.main()
