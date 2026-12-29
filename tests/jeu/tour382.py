#!/usr/bin/env python3
"""Phase 382 (docs/dc/617-validation-dc-gc.md) : validation globale de l'image, Dreamcast (Flycast) contre GameCube (Dolphin).

  python3 -I tests/jeu/tour382.py gc|dc|planche --episode 1|2 --sortie DIR [--gdi DISC.gdi] [--arrets CLE,CLE] [--film]

Reprend tests/jeu/tour392.py sans le changer (mêmes options, même méthode : le GC d'abord, sa variante, sa position et son angle
recopiés côté DC). En plus : toutes les zones et tous les boss de l'épisode 1. Brouillon : scratch/p382 ; cœurs 6 à 11,
Dolphin sur 6-8, Flycast sur 9-11 (PSO_COEURS pour changer). Flycast à l'horloge d'origine."""
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tour392 as U  # noqa: E402

T = U.T
P382 = U.REPO.parent / "scratch" / "p382"
U.P392 = T.P390 = P382
U.COEURS = T.COEURS = os.environ.get("PSO_COEURS") or ("6-8" if "gc" in sys.argv[1:2] else "9-11")
U.ARRETS += [
    ("e1-02-foret2", 1, 2, 2, "Forêt 2", "zone"),
    ("e1-04-caves2", 1, 4, 4, "Caves 2", "zone"),
    ("e1-05-caves3", 1, 5, 5, "Caves 3", "zone"),
    ("e1-07-mines2", 1, 7, 7, "Mines 2", "zone"),
    ("e1-09-ruines2", 1, 9, 9, "Ruines 2", "zone"),
    ("e1-0a-ruines3", 1, 10, 10, "Ruines 3", "zone"),
    ("e1-0c-de-rol-le", 1, 12, 12, "De Rol Le", "boss"),
    ("e1-0d-vol-opt", 1, 13, 13, "Vol Opt", "boss"),
    ("e1-0e-dark-falz", 1, 14, 14, "Dark Falz", "boss"),
]
T.ARRETS = U.ARRETS

if __name__ == "__main__":
    sys.exit(U.main())
