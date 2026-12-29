#!/usr/bin/env python3
"""Phase 276 (docs/dc/397) : fiches des cinq armes de rang S du GC (SWORDS, LAUNCHER, CARDS, KNUCKLE, AXE), groupes 0x89 à
0x8D de la phase 275. Toujours lié (ep et gc) : sans version DC, les stats sont celles du GC dans les deux options.

Données (tools/dc/items176.py) :
  - une fiche par groupe (variante 0 du GC ; les 17 variantes du GC sont identiques), ids à la fin (items(), LAST_ID) ;
    noms et descriptions du GC (build_text), étoiles du GC (12) ;
  - genres : ceux de la phase 275 (GC 15, 17, 18, 0, 1 -> DC 3, 7, 5, 0, 1 ; KINDS) ;
  - portées : celles du GC, en entrées 143 à 147 de la table (après les 6 portées spéciales 137 à 142).
Code (ext/srank276/core.json, copies de unit_8C15838C.cpp) :
  - item_pmt_get_weapon 8C158550 et item_pmt_get_stat_boost 8C158BC8 (8C158550 en ligne) : variante ramenée à 0 pour
    les groupes de rang S 0x70 à 0x8D (au GC, data1[2] porte le spécial de rang S) ; bornes 0x8E ;
  - item_pmt_get_weapon_range 8C1585BC : groupes 0x89 à 0x8D -> portées 143 à 147.
Gardés de la phase 275 : diviseur (le GC n'en a pas au-delà de 0xA4) et sons (codage GC différent), copiés du groupe DC.
"""
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
CORE = EP2 / "ext" / "srank276" / "core.json"
# (groupe GC, variante GC, groupe DC, variante DC), comme items176.WEAPONS
WEAPONS = [(0xA5, 0, 0x89, 0), (0xA6, 0, 0x8A, 0), (0xA7, 0, 0x8B, 0), (0xA8, 0, 0x8C, 0), (0xA9, 0, 0x8D, 0)]
KINDS = {0xA5: (15, 3), 0xA6: (17, 7), 0xA7: (18, 5), 0xA8: (0, 0), 0xA9: (1, 1)}      # genre GC -> genre DC (phase 275)
RANGES_DC, RANGE_AT = 143, 143                  # portées du DC (137 groupes + 6 spéciales) ; les nôtres à la suite


def fail(msg):
    raise SystemExit(f"phase 276 : {msg}")


def add_ranges(P, dc, gc):
    """Portées GC des cinq groupes, à la suite des 143 du DC."""
    d, g = P.blob_elements(dc, "weapon_range"), P.blob_elements(gc, "weapon_range")
    if len(d) != RANGES_DC:
        fail(f"ItemPMT : {len(d)} portées")
    dc.blobs["weapon_range"] = P.blob_v2("weapon_range", d + [g[c] for c, _v, _g, _k in WEAPONS])
    return f"phase 276 : portées GC des groupes {WEAPONS[0][2]:#x}..{WEAPONS[-1][2]:#x} en {RANGE_AT}..{RANGE_AT + len(WEAPONS) - 1}"


def configure(work, zone154):
    if CORE not in zone154.INCLUDES:
        zone154.INCLUDES.append(CORE)
        print("phase 276 : copies de 8C158550, 8C158BC8 et 8C1585BC liées (rang S : variante 0, portées)")


if __name__ == "__main__":
    raise SystemExit(__doc__)
