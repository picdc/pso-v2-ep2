"""Phase 440 (doc 572) : l'étage, pas la zone, pour reposer les objets au sol et pour le mag en salle de boss. Vraies fonctions sous qemu."""
import json
import unittest

from common import REPO, exe
from test_code_machine import LOG, USER, Machine, Script, log_entries, needs_build
from test_regles28x import ext

FLOOR, ACTIVE, MAPS = 0x8C45C904, 0x8C527F44, 0x8C4F2450
CREER, REPOSER = 0x8C163B1C, 0x8C192BD8                      # area_create_item_objects, floor_items_respawn_for_area
APPELES = {0x8C122AC8: 0, 0x8C01C25C: 0, 0x8C219DE0: 0, 0x8C219E60: 0, 0x8C219F28: 0, 0x8C221518: 0, REPOSER: 0}   # tas, séquence, tables, dons


def monde(s, floor, zone, active):
    return s.w32(FLOOR, floor).w32(ACTIVE, active).w32(MAPS + 12 * floor, zone)


def preuve(module, orig):
    m = json.loads((REPO / f"ext/{module}/core.json").read_text(encoding="utf-8"))
    return [f for f in m["proof_functions"] if f["orig"] == orig][0]


class Retouches(unittest.TestCase):
    def test_reposer_par_etage(self):
        e = {x["find"]: x["replace"] for x in preuve("items176", "8C163B1C")["edits"]}
        self.assertEqual(e["    floor_items_respawn_for_area(area);\n"], "    floor_items_respawn_for_area(current_floor);\n")

    def test_mag(self):
        e = {x["find"]: x["replace"] for x in preuve("regles291", "8C07E398")["edits"]}
        self.assertEqual(e["        long area = get_current_map_area();\n"], "        long area = ext291_mag_area();\n")
        self.assertEqual(e["            if (m->equip_area >= 11 && m->equip_area <= 14)\n"], "            if (is_boss_area())\n")


@needs_build
class Etage(unittest.TestCase):
    CAS = ((7, 18, 3), (12, 18, 3), (1, 1, 0), (5, 5, 0), (2, 8, 1))       # étage, zone, cartes de quête actives : épisode 2 deux fois, épisode 1, quête d'épisode 1

    def repose(self, img, seg, floor, zone, active):
        """Ce que area_create_item_objects demande à floor_items_respawn_for_area."""
        stubs = {a: (v, False) for a, v in APPELES.items()}
        m = Machine(img, stubs, seg)
        s = monde(Script(), floor, zone, active).call(CREER, keep=False).dump(LOG, 0x400)
        return [x[1] for x in log_entries(m.run(s)[0]) if x[0] == list(stubs).index(REPOSER)]

    def test_objets_au_sol(self):
        img, seg, _sym = ext("items176")
        for floor, zone, active in self.CAS:
            self.assertEqual(self.repose(img, seg, floor, zone, active), [floor])
            self.assertEqual(self.repose(exe(), {}, floor, zone, active), [zone])                    # le jeu d'origine : la zone, donc rien en épisode 2

    def test_etage_du_mag(self):
        """Au-delà de la zone 0x11, l'étage ; en deçà, la zone, comme le jeu d'origine."""
        img, seg, sym = ext("regles291")
        for floor, zone, active in self.CAS:
            m = Machine(img, {}, seg)
            self.assertEqual(m.run(monde(Script(), floor, zone, active).call(sym["ext291_mag_area"])), [floor if zone > 0x11 else zone])


if __name__ == "__main__":
    unittest.main()
