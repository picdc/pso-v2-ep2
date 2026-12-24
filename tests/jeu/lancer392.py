#!/usr/bin/env python3
"""Lance un essai Flycast de tests/jeu dans le brouillon de la phase 392 (docs/dc/482-test-global-2.md).

  python3 -I tests/jeu/lancer392.py SCRIPT.py ARGS...

Comme console390.py, avec les chemins fixés : console inventée scratch/p392/console (copie de celle de la 390), parties dans
scratch/p392/flycast/parties, et tour390.P390 pointé sur scratch/p392 (quete390.py le lit). Quatre cœurs (4-7) pour tour390.
Le script lui-même n'est pas changé."""
import pathlib
import runpy
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import pilote  # noqa: E402
import tour390  # noqa: E402

P392 = ICI.parents[2] / "scratch" / "p392"
if (P392 / "console").resolve() == (ICI.parents[2] / "scratch/p160/flycast/base").resolve():
    sys.exit("console personnelle refusée")
tour390.P390 = P392
tour390.COEURS = "4-7"
pilote.F = P392 / "flycast"
pilote.BASE = P392 / "console"
pilote.BASES[1] = pilote.BASE
script = pathlib.Path(sys.argv[1]).resolve()
sys.argv = [str(script), *sys.argv[2:]]
runpy.run_path(str(script), run_name="__main__")
