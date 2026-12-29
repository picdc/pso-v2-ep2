#!/usr/bin/env python3
"""Phase 476 (docs/dc/623) : les cinq armes de rang S du GC au menu de prix du mode Défi, et KNUCKLE à mains nues.

Menu (TObjItemNameSelect 8C17464C, opcode F866) : award_item_text_ids (8C291B88, « NO TYPE » puis 25 types) copiée avec 31
entrées ; les cinq nouvelles sont les numéros de fiche de la phase 276 (0x338 à 0x33C : le texte porte le même numéro). Borne de la
boucle 26 -> 31, et capacité du menu 25 -> 31. Défaut du Ver.2 d'origine corrigé au passage : 26 lignes pour 25 places, le type 0x88
n'était jamais proposé (TWindowMenu_add_item refuse au-delà). Le numéro choisi (26 à 30) est celui de srank_weapon_build (phase 275), par F867.
Écart voulu au GC (décision de l'utilisateur, 2026-12-29, doc 622 § 9) : le GC réserve ces cinq types au Défi de l'épisode 2.
KNUCKLE : ext/srank476, appelée par la table de la phase 275.
"""
import pathlib
import struct

CORE = pathlib.Path(__file__).resolve().parents[2] / "ext" / "srank476" / "core.json"
OLD, NEW = 26, 31
FIRST_TEXT = 0x338                              # SWORDS, LAUNCHER, CARDS, KNUCKLE, AXE (srank276 : ids des fiches)
EDITS = [{"at": "8C17466A", "expect": "E519", "value": "E51F",
          "comment": "phase 476 : capacité du menu, 25 -> 31 lignes (à 25, le jeu perdait déjà sa 26e ligne, le type 0x88)"},
         {"at": "8C1746CE", "expect": "E01A", "value": "E01F",
          "comment": "phase 476 : TObjItemNameSelect_ctor 8C17464C, 30 types de rang S"}]
TABLE = {"name": "award_item_text_ids", "at": "8C291B88", "entry": 4, "count": OLD, "new_count": NEW,
         # mots de pool vers ses voisins : le texte « ERROR » (8C291B80) avant, des flottants du Dragon (8C291BF0) après
         "ignore": ["8C173898", "8C175790"],
         "entries": {str(OLD + k): {"hex": struct.pack("<I", FIRST_TEXT + k).hex()} for k in range(NEW - OLD)},
         "comment": "phase 476 : textes des types de rang S du menu de prix (F866), de la confirmation (F86C) et de <award item>"}


def configure(work, zone154):
    if CORE in zone154.INCLUDES:
        return
    zone154.INCLUDES.append(CORE)
    zone154.EDITS = list(zone154.EDITS) + EDITS
    zone154.TABLES = list(zone154.TABLES) + [TABLE]
    print("phase 476 : menu de prix de rang S à 30 types ; KNUCKLE à mains nues liée")


if __name__ == "__main__":
    raise SystemExit(__doc__)
