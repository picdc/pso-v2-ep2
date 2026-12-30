"""Phase 483 (docs/dc/629) : chaîne du Gouvernement Ep2 en ligne avec un compte normal (tests/jeu/chaine483.py), dans la suite lente.
Image et serveur d'essai de la phase (hors dépôt) ; sauté s'ils manquent, ou sans Flycast."""
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

import common

REPO = common.REPO
SCRATCH = REPO.parent / "scratch/p483"
GDI = SCRATCH / "gdi5/disc.gdi/disc.gdi"
NS = SCRATCH / "ns"


@unittest.skipUnless(common.SLOW, "lent")
@unittest.skipUnless(shutil.which("flycast") and shutil.which("Xvfb") and GDI.exists()
                     and (NS / "build-newserv/newserv").exists(), "Flycast, Xvfb, image ou serveur de la phase 483 absents")
class Chaine(unittest.TestCase):
    def test_chaine(self):
        """5-1 à 5-3 jouées, reconnexion (OU), hors ligne, à deux (quête cachée), q073 renumérotée, chaîne Ep1 du GC ; aucune faute du
        Flycast strict (phase 484)."""
        q = NS / "newserv/system/quests/government-console-ep2/q9422.json"
        self.assertEqual(json.loads(q.read_text()).get("AvailableIf"), "F_0213", "serveur d'essai sans les conditions de la 483")
        with tempfile.TemporaryDirectory(dir=os.environ.get("PSO_WORK")) as d:
            r = subprocess.run(["timeout", "-s", "INT", str(10 * 3600), sys.executable, "-I", str(REPO / "tests/jeu/chaine483.py"), str(GDI), "suite483",
                                "--coeurs", os.environ.get("PSO_COEURS_JEU", "12-13,14-15"), "--etapes", "1,2,3,4,5,6",
                                "--sortie", d], env={**os.environ, "PSO_NEWSERV": str(NS)}, capture_output=True, text=True,
                               timeout=10 * 3600 + 600)
            res = json.loads((pathlib.Path(d) / "chaine483.json").read_text())
        self.assertEqual(r.returncode, 0, r.stdout[-2000:])
        self.assertEqual(res.get("fautes"), {})
        for k in range(1, 7):
            self.assertTrue(res[f"etape{k}"]["ok"], (k, res[f"etape{k}"]))



if __name__ == "__main__":
    unittest.main()
