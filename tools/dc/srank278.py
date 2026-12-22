#!/usr/bin/env python3
"""Phase 278 (docs/dc/399) : spéciaux de rang S du GC (data1[2] = 1 à 16), dans la base des armes de rang S du Ver.2
(TItemWpnOriginalName, 25 classes TItemWpnOn* et les 5 groupes de la phase 275). Toujours lié (ep et gc).

Faits du GC (C décompilé du DOL, hors dépôt) : constructeur 8012AA5C (base des armes de rang S, 19 fabriques).
  - +0x1F8 = data1[2] ; spécial ordinaire posé selon data1[2] (table `ext278_specials` de ext/srank278/srank278.cpp).
  - Jellen (1), Zalure (2) : effet propre sur la cible, {11, 16.0} et {12, 32.0} (8012A6E0) ; drapeau d'effet propre.
  - HP-Revival (3), TP-Revival (4) : une minuterie de regain, 90 (8012A964).
  - 5 à 16 : spécial ordinaire seul ; pas d'effet propre (8012A88C, 8012A7C0 : la base).
  - Pas de tirage au sort ; le Ver.2 tire un effet sur 9 (8C24CB7C, 8C077580). Gardé pour data1[2] = 0 ou > 16.
Code (ext/srank278/core.json) : copies de 8C24C67C (constructeur), 8C24C7A4 (v49), 8C24C710 (v54), 8C24C8BC (v58)
et 8C24C8EC (apply_special) ; le Ver.2 décale les slots de 1 (GC 52, 57, 61 = DC 51, 56, 60).
"""
import pathlib

CORE = pathlib.Path(__file__).resolve().parents[2] / "ext" / "srank278" / "core.json"
NAMES = ["Jellen", "Zalure", "HP-Revival", "TP-Revival", "Burning", "Tempest", "Blizzard", "Arrest", "Chaos", "Hell",
         "Spirit", "Berserk", "Demon's", "Gush", "Geist", "King's"]          # newserv (faits) : data1[2] = 1 à 16


def configure(work, zone154):
    if CORE not in zone154.INCLUDES:
        zone154.INCLUDES.append(CORE)
        print("phase 278 : spéciaux de rang S du GC (5 copies de TItemWpnOriginalName)")


if __name__ == "__main__":
    raise SystemExit(__doc__)
