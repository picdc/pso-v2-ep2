#!/usr/bin/env python3
"""Lance la suite : python3 tests/run.py [--slow] [motif...]   (motif : test_base, test_patchs...)

Code de sortie 0 seulement si aucun test n'échoue. Les tests sautés sont listés avec leur raison."""
import argparse
import os
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--slow", action="store_true", help="ajoute les constructions d'images")
ap.add_argument("-v", action="store_true")
ap.add_argument("motifs", nargs="*")
a = ap.parse_args()
if a.slow:
    os.environ["PSO_SLOW"] = "1"
sys.path.insert(0, str(HERE))
suite = unittest.TestSuite()
for p in sorted(HERE.glob("test_*.py")):
    if not a.motifs or any(m in p.stem for m in a.motifs):
        suite.addTests(unittest.defaultTestLoader.loadTestsFromName(p.stem))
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
