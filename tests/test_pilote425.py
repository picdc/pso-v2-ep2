"""Phase 425 (docs/dc/535) : écrans et dossiers de partie pris de façon sûre. Xvfb seulement, sans Flycast."""
import concurrent.futures
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "jeu"))
import pilote  # noqa: E402

# un autre processus : prend un écran et la partie « essai », le dit, attend une ligne, rend tout
AUTRE = """import pathlib, sys
sys.path.insert(0, sys.argv[1])
import pilote
pilote.F = pathlib.Path(sys.argv[2])
d = pilote.prendre_dossier("essai", True)
n, x = pilote.ouvrir_ecran()
print(n, d.name, flush=True)
sys.stdin.readline()
x.terminate()
x.wait()
"""


class Dossiers(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.addCleanup(setattr, pilote, "F", pilote.F)
        pilote.F = self.f = pathlib.Path(t.name)

    def test_nom(self):
        a = pilote.prendre_dossier("x")
        with self.assertRaises(pilote.Panne):
            pilote.prendre_dossier("x")                       # déjà ouverte ici
        b = pilote.prendre_dossier("x", True)
        self.assertEqual((a.name, b.name), ("x", "x~2"))
        pilote.OUVERTES.discard(a)
        self.assertEqual(pilote.prendre_dossier("x"), a)      # finie : le même processus reprend son dossier
        pilote.OUVERTES.difference_update((a, b))

    @unittest.skipUnless(shutil.which("Xvfb"), "Xvfb absent")
    def test_parallele(self):
        """Six processus lancés ensemble : six écrans et six dossiers différents ; un écran pris est refusé, puis rendu."""
        ps = [subprocess.Popen([sys.executable, "-c", AUTRE, str(pathlib.Path(pilote.__file__).parent), str(self.f)],
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) for _ in range(6)]
        try:
            with concurrent.futures.ThreadPoolExecutor(6) as ex:
                r = [x.split() for x in ex.map(lambda p: p.stdout.readline(), ps)]
            self.assertEqual([len({x[k] for x in r}) for k in (0, 1)], [6, 6], r)
            self.assertTrue(all(int(n) in pilote.ECRANS for n, _d in r))
            with self.assertRaises(pilote.Panne):
                pilote.ouvrir_ecran(int(r[0][0]))
            with self.assertRaises(pilote.Panne):
                pilote.prendre_dossier("essai")               # tenue par un autre processus
        finally:
            for p in ps:
                p.communicate("\n", timeout=30)
        n, x = pilote.ouvrir_ecran(int(r[0][0]))              # rendu
        x.terminate()
        x.wait()
        self.assertEqual(n, int(r[0][0]))


if __name__ == "__main__":
    unittest.main()
