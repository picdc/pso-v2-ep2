#!/usr/bin/env python3
"""Lance la suite, ou compare une image modifiée à l'original (--image, --extension : voir tests/comparer.py).

Suite : python3 tests/run.py [--slow] [-j N] [motif...]   (motif : test_base, test_patchs...)

Code de sortie 0 seulement si aucun test n'échoue. Les tests sautés sont listés avec leur raison."""
import argparse
import concurrent.futures
import os
import pathlib
import re
import subprocess
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--slow", action="store_true", help="ajoute les constructions d'images")
ap.add_argument("-j", type=int, default=1, metavar="N", help="N processus : un par fichier, un par test pour les plus longs")
ap.add_argument("-v", action="store_true")
g = ap.add_argument_group("comparaison")
g.add_argument("--image", help="exécutable modifié (DP_ADDRESS.JPN décodé)")
g.add_argument("--extension", help="ext.json d'une extension, construite puis comparée")
g.add_argument("--changements", help="manifeste JSON des changements voulus")
ap.add_argument("--exact", help=argparse.SUPPRESS)
ap.add_argument("motifs", nargs="*")
a = ap.parse_args()
if a.slow:
    os.environ["PSO_SLOW"] = "1"
sys.path.insert(0, str(HERE))
if a.image or a.extension:
    if not a.changements or (a.image and a.extension):
        ap.error("donner --changements, et une seule de --image ou --extension")
    import comparer
    try:
        if a.extension:
            import test_code_machine
            img, seg = test_code_machine.ext_image(pathlib.Path(a.extension).resolve().parent.name)
        else:
            img, seg = pathlib.Path(a.image).read_bytes(), {}
        rap = comparer.comparer(img, a.changements, seg, a.j)
    except comparer.Refus as e:
        sys.exit(f"REFUS : {e}")
    comparer.afficher(rap)
    print(f"{len(rap['fautes'])} faute(s)")
    sys.exit(1 if rap["fautes"] else 0)
import prives


class Resultat(unittest.TextTestResult):
    """Un fichier à fournir absent (tests/prives.py) fait sauter le test ; toute autre erreur reste une erreur."""

    def addError(self, test, err):
        why = prives.raison_exc(err[1])
        self.addSkip(test, why) if why else super().addError(test, err)

    def addSubTest(self, test, subtest, err):
        why = err and prives.raison_exc(err[1])
        self.addSkip(subtest, why) if why else super().addSubTest(test, subtest, err)


def charger(n):
    """Tests d'un module. S'il lit dès le chargement un fichier à fournir absent : un seul test, sauté."""
    try:
        return unittest.defaultTestLoader.loadTestsFromName(n)
    except Exception as e:
        why = prives.raison_exc(e)
        if not why:
            raise

        def test(self):
            self.skipTest(f"module entier, {why}")
        return [type(n, (unittest.TestCase,), {"test_module": test, "__module__": n})("test_module")]


suite = unittest.TestSuite()
noms = [p.stem for p in sorted(HERE.glob("test_*.py")) if not a.motifs or any(m in p.stem for m in a.motifs)]
noms += [m for m in a.motifs if "." in m]                              # nom complet : module.Classe.test
if a.j > 1:
    lots, longs = [], []                                                # les plus longs : un lot par test, lancés d'abord
    for n in noms:
        if n in ("test_comparer", "test_enemy173", "test_enemy174") or a.slow and n == "test_image_reconstruction":
            longs += [t.id() for c in charger(n) for t in (c if isinstance(c, unittest.TestSuite) else [c])]
        else:
            lots.append(n)

    def lancer(n):
        # un nom complet ne doit choisir que lui : pas de motif court
        return n, subprocess.run([sys.executable, __file__, *(["--slow"] if a.slow else []), "--exact", n],
                                 capture_output=True, text=True)
    total, rc = [0] * 5, 0
    with concurrent.futures.ThreadPoolExecutor(a.j) as ex:
        for n, r in ex.map(lancer, longs + lots):
            fin = r.stdout.splitlines()[-1] if r.stdout.strip() else ""
            c = re.fullmatch(r"(\d+) tests, (\d+) échecs, (\d+) erreurs, (\d+) sautés, (\d+) défauts connus", fin)
            vide = c and c[1] == "0"                                    # fichier d'outils sans test
            if c:
                total = [x + int(y) for x, y in zip(total, c.groups())]
            if not c or (r.returncode and not vide):
                rc = 1
                print(r.stdout + r.stderr)
            else:
                print("\n".join(r.stdout.splitlines()[:-1] + [f"{n} : {fin}"]))
    if prives.bilan():
        print("\n".join(prives.bilan()))
    print("TOTAL : {} tests, {} échecs, {} erreurs, {} sautés, {} défauts connus".format(*total))
    sys.exit(rc if total[0] else 1)
for n in ([a.exact] if a.exact else noms):
    suite.addTests(charger(n))
r = unittest.TextTestRunner(verbosity=2 if a.v else 1, resultclass=Resultat).run(suite)
for t, why in r.skipped:
    print(f"sauté : {t.id()} ({why})")
for t, _ in r.expectedFailures:
    print(f"DÉFAUT CONNU : {t.id()}")
for t in r.unexpectedSuccesses:
    print(f"défaut corrigé, retirer expectedFailure : {t.id()}")
if not a.exact and prives.bilan():
    print("\n".join(prives.bilan()))
print(f"{r.testsRun} tests, {len(r.failures)} échecs, {len(r.errors)} erreurs, {len(r.skipped)} sautés, "
      f"{len(r.expectedFailures)} défauts connus")
sys.exit(0 if r.wasSuccessful() and r.testsRun else 1)
