"""Phase 300 (docs/dc/420-cadence-booma.md) : outils de relevé de cadence, sans émulateur."""
import subprocess
import sys
import unittest

from common import REPO

sys.path.insert(0, str(REPO / "tests/jeu"))
import dolphin  # noqa: E402

OUTIL = REPO / "tests/jeu/cadence300.py"


class Ecrans(unittest.TestCase):
    def test_plages(self):
        """Dolphin : :141 à :149 par défaut, :94 à :99 donnés explicitement (session Lieux)."""
        self.assertEqual(list(dolphin.ECRANS_LIEUX), list(range(94, 100)))
        self.assertNotIn(93, dolphin.ECRANS_LIEUX)

    def test_refus(self):
        """cadence300 refuse un écran hors des plages, avant de lancer quoi que ce soit."""
        for cote, ecran in (("gc", 141), ("dc", 0), ("gc", 93)):
            r = subprocess.run([sys.executable, "-I", str(OUTIL), "x", "--cote", cote, "--etage", "1", "--variante", "0,2",
                                "--position", "0,0,0", "--ecran", str(ecran), "--dolphin", "/nonexistent",
                                "--sortie", "/nonexistent"], capture_output=True, text=True, timeout=60)
            self.assertEqual(r.returncode, 2, (cote, ecran, r.stderr[-300:]))
            self.assertIn("écran", r.stderr)

    def test_banc_ecran_gc(self):
        src = (REPO / "tests/jeu/banc_gc_dc.py").read_text(encoding="utf-8")
        self.assertIn("ecran=a.ecran_gc", src)
