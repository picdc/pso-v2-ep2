"""Phase 440 (doc 572) : l'étage, pas la zone, pour reposer les objets au sol et pour le mag en salle de boss. Vraies fonctions sous qemu."""
import json
import struct
import unittest

from common import BASE, REPO
from test_code_machine import LOG, USER, Machine, Script, ext_image, extension, log_entries, needs_qemu
from common import exe

FLOOR, ACTIVE, MAPS = 0x8C45C904, 0x8C527F44, 0x8C4F2450
CREER, REPOSER, TABLE, COMPTE = 0x8C163B1C, 0x8C192BD8, 0x8C4ECDC4, 0x8C4ECDC8
PAR_NUMERO, DEPUIS_SOL = 0x8C073D00, 0x8C1631B4
ENTREES = USER + 0x10000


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


@needs_qemu
class Etage(unittest.TestCase):
    CAS = ((7, 18, 3, 7), (12, 18, 3, 12), (0, 0, 0, 0), (5, 5, 0, 5), (2, 8, 1, 8))      # étage, zone, cartes actives, étage retenu par le mag

    def test_etage_du_mag(self):
        """Au-delà de la zone 0x11, l'étage ; en deçà, la zone, comme le jeu d'origine."""
        e = extension("regles291")
        img, seg = ext_image("regles291")
        for floor, zone, active, veut in self.CAS:
            m = Machine(img, {}, seg)
            self.assertEqual(m.run(monde(Script(), floor, zone, active).call(e["sym"]["ext291_mag_area"])), [veut])


if __name__ == "__main__":
    unittest.main()
