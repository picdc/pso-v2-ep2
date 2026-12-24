"""Phase 425 (docs/dc/535) : écrans et dossiers de partie pris de façon sûre. Xvfb seulement, sans Flycast."""
import concurrent.futures
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "jeu"))
import pilote  # noqa: E402

# un autre processus : prend un écran et la partie « essai », le dit, attend une ligne, rend tout
AUTRE = """import pathlib, sys
sys.path.insert(0, sys.argv[1])
import pilote
pilote.F = pathlib.Path(sys.argv[2])
d = pilote.prendre_dossier("essai", True)
n, x, _v = pilote.ouvrir_ecran()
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
        # un sur deux dans son propre espace réseau, comme une suite lancée en unshare -rn (phase 425b)
        ps = [subprocess.Popen([*(pilote.SANS_RESEAU if k % 2 else []), sys.executable, "-c", AUTRE, str(pathlib.Path(pilote.__file__).parent), str(self.f)],
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) for k in range(6)]
        try:
            with concurrent.futures.ThreadPoolExecutor(6) as ex:
                r = [x.split() for x in ex.map(lambda p: p.stdout.readline(), ps)]
            self.assertEqual([len({x[k] for x in r}) for k in (0, 1)], [6, 6], r)
            self.assertTrue(all(int(n) in pilote.ECRANS for n, _d in r))
            for n, _d in r:                                   # chacun se joint par son fichier, le seul chemin de Flycast isolé
                self.assertTrue(pilote.ecran_servi(int(n)), n)
                with self.assertRaises(pilote.Panne):
                    pilote.ouvrir_ecran(int(n))
            with self.assertRaises(pilote.Panne):
                pilote.prendre_dossier("essai")               # tenue par un autre processus
        finally:
            for p in ps:
                p.communicate("\n", timeout=30)
        n, x, v = pilote.ouvrir_ecran(int(r[0][0]))           # rendu
        x.terminate()
        x.wait()
        v.close()
        self.assertEqual(n, int(r[0][0]))

    def test_pret_en_deux_fois(self):
        """Xvfb écrit son numéro, puis la fin de ligne à part ; fermer le tuyau entre les deux le tue. Faux Xvfb qui attend entre les deux."""
        faux = self.f / "Xvfb"
        faux.write_text(f"""#!{sys.executable}
import os, sys, time
w = int(sys.argv[3])
os.write(w, sys.argv[1][1:].encode())
time.sleep(0.3)
os.write(w, b"\\n")
time.sleep(30)
""")
        faux.chmod(0o755)
        with unittest.mock.patch.dict("os.environ", PATH=f"{self.f}:/usr/bin:/bin"):
            _n, x, v = pilote.ouvrir_ecran()
        try:
            with self.assertRaises(subprocess.TimeoutExpired):
                x.wait(0.5)
        finally:
            x.kill()
            x.wait()
            v.close()


if __name__ == "__main__":
    unittest.main()
