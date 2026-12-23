#!/usr/bin/env python3
"""Lance un essai Flycast de tests/jeu avec une autre console inventée et un autre dossier de parties (phase 390).

  python3 -I tests/jeu/console390.py CONSOLE PARTIES SCRIPT.py ARGS...

CONSOLE : dossier dc_nvmem.bin, vmu_save_A1.bin, vmu_save_A2.bin (identité inventée ; jamais scratch/p160/flycast/base).
PARTIES : dossier qui reçoit parties/ (et lib/, lien vers les bibliothèques de Flycast). pilote.F, BASE et BASES[1] sont
remplacés avant que le script ne tourne ; le script lui-même n'est pas changé."""
import pathlib
import runpy
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import pilote  # noqa: E402

console, parties, script = (pathlib.Path(x).resolve() for x in sys.argv[1:4])
if console == (ICI.parents[2] / "scratch/p160/flycast/base").resolve():
    sys.exit("console personnelle refusée")
pilote.F = parties
pilote.BASE = console
pilote.BASES[1] = console
sys.argv = [str(script), *sys.argv[4:]]
runpy.run_path(str(script), run_name="__main__")
