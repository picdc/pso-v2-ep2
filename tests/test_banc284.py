"""Phase 284 (docs/dc/369-banc-variante-ep1.md) : variante imposée au DC en épisode 1 (tests/jeu/banc_gc_dc.py), sans émulateur."""
import sys
import types
import unittest

from common import REPO

sys.path.insert(0, str(REPO / "tests/jeu"))
import banc_gc_dc as B  # noqa: E402


class Faux:
    """Console factice : garde le Lua envoyé, rend `lu` pour la variante relue."""

    def __init__(self, lu):
        self.code, self.lu = [], lu

    def lua(self, code, delai=30):
        self.code.append(code)
        return "0"

    def r32(self, a):
        n = B.DC_VARIANTES + 8 * 1
        return {n: self.lu[0], n + 4: self.lu[1]}.get(a, 0)


VISITE = types.SimpleNamespace(DIFF=1, DIFF2=2, DEPART=3, TRAMES=4, MODE=5, HORS_LIGNE=6, avance=lambda p, e: None)


class Variante(unittest.TestCase):
    def test_episode1_forcee(self):
        """quest_floor_maps_active vaut 0 en épisode 1 : la variante y est écrite aussi (avant : seulement à 3)."""
        p = Faux([0, 2])
        r = B.dc_aller(p, VISITE, 1, (0, 2), 3)
        self.assertEqual(r["variante_lue"], [0, 2])
        self.assertIn("v==3 or v==0", p.code[0])

    def test_variante_relue(self):
        """Une variante chargée autre que celle demandée arrête le banc (essai vide de la phase 283)."""
        with self.assertRaises(Exception) as e:
            B.dc_aller(Faux([0, 1]), VISITE, 1, (0, 2), 3)
        self.assertIn("variante [0, 1] chargée", str(e.exception))

    def test_ecrans(self):
        src = (REPO / "tests/jeu/banc_gc_dc.py").read_text(encoding="utf-8")
        self.assertIn("93 <= a.ecran_dc <= 99", src)
