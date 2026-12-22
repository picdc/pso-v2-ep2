#!/usr/bin/env python3
"""Phase 316 (docs/dc/436-budget-ta.md) : option de construction --temoin-ta.

  --temoin-ta   ajoute ext/temoin316 : en jeu, en haut à droite, « TA n o TAILLE » (débordements de la zone de paramètres
                du TA et des listes d'objets comptés par Kamui, taille courante de la zone). Pour un essai sur console.
  (absente)     défaut : rien de la phase 316 dans l'image.

tools/dc/image260.py (donc tools/dc/zone249.py, l'image commune) appelle configure() : l'option est retirée de la ligne de
commande avant les argparse ; le choix est écrit dans le journal et dans DOSSIER_DE_TRAVAIL/temoin-ta.json.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
OPTION = "--temoin-ta"
EXT = EP2 / "ext" / "temoin316" / "ext.json"


def take(argv):
    """Retire --temoin-ta de argv ; rend True si elle y était."""
    if any(a.startswith(OPTION + "=") for a in argv):
        raise SystemExit(f"{OPTION} ne prend pas de valeur")
    n = argv.count(OPTION)
    if n > 1:
        raise SystemExit(f"{OPTION} donnée {n} fois")
    argv[:] = [a for a in argv if a != OPTION]
    return n == 1


def configure(work, zone154, argv=None):
    """Lit l'option ; si elle est là, ajoute ext/temoin316 à la chaîne. Rend le choix."""
    on = take(sys.argv if argv is None else argv)
    if on:
        zone154.INCLUDES.append(EXT)
    if work:
        (pathlib.Path(work) / "temoin-ta.json").write_text(json.dumps({"temoin_ta": on}) + "\n", encoding="utf-8")
    print("phase 316 : témoin du TA " + ("en haut à droite (TA débordements-ISP débordements-OL taille)" if on else "absent (défaut)"))
    return on


if __name__ == "__main__":
    raise SystemExit(__doc__)
