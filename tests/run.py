#!/usr/bin/env python3
"""Lance la suite : python3 tests/run.py [--slow] [-j N] [motif...]   (motif : test_base, test_patchs...)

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
ap.add_argument("-j", type=int, default=1, metavar="N", help="N processus : un par fichier, un par image reconstruite")
ap.add_argument("-v", action="store_true")
ap.add_argument("--exact", help=argparse.SUPPRESS)
ap.add_argument("motifs", nargs="*")
a = ap.parse_args()
if a.slow:
    os.environ["PSO_SLOW"] = "1"
sys.path.insert(0, str(HERE))
suite = unittest.TestSuite()
noms = [p.stem for p in sorted(HERE.glob("test_*.py")) if not a.motifs or any(m in p.stem for m in a.motifs)]
noms += [m for m in a.motifs if "." in m]                              # nom complet : module.Classe.test
if a.j > 1:
    lots = []
    for n in noms:
        if a.slow and n == "test_image_reconstruction":
            lots += [t.id() for c in unittest.defaultTestLoader.loadTestsFromName(n) for t in c]
        else:
            lots.append(n)

    def lancer(n):
        # un nom complet ne doit choisir que lui : pas de motif court
        return n, subprocess.run([sys.executable, __file__, *(["--slow"] if a.slow else []), "--exact", n],
                                 capture_output=True, text=True)
    total, rc = [0] * 5, 0
    with concurrent.futures.ThreadPoolExecutor(a.j) as ex:
        for n, r in ex.map(lancer, lots):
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
    print("TOTAL : {} tests, {} échecs, {} erreurs, {} sautés, {} défauts connus".format(*total))
    sys.exit(rc if total[0] else 1)
for n in ([a.exact] if a.exact else noms):
    suite.addTests(unittest.defaultTestLoader.loadTestsFromName(n))
r = unittest.TextTestRunner(verbosity=2 if a.v else 1).run(suite)
for t, why in r.skipped:
    print(f"sauté : {t.id()} ({why})")
for t, _ in r.expectedFailures:
    print(f"DÉFAUT CONNU : {t.id()}")
for t in r.unexpectedSuccesses:
    print(f"défaut corrigé, retirer expectedFailure : {t.id()}")
print(f"{r.testsRun} tests, {len(r.failures)} échecs, {len(r.errors)} erreurs, {len(r.skipped)} sautés, "
      f"{len(r.expectedFailures)} défauts connus")
sys.exit(0 if r.wasSuccessful() and r.testsRun else 1)
