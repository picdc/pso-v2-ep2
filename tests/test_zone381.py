"""Phase 381 (docs/dc/608-seabed-bas-02.md) : map_seabed02_02, variante 29, reçoit partout ce qu'ont les Fonds marins bas."""
import re
import struct
import unittest

from common import REPO, tool

SRC = REPO / "ext"


class Variante(unittest.TestCase):
    def test_carte(self):
        z = tool("zone249")
        self.assertEqual((z.LOWER, z.LOWER_VARIANT, z.LOWER_LIGHT, z.LOWER_RULE), (("map_seabed02", "map_seabed02_02"), 29, 0x1D, 11))
        self.assertEqual(z.quest216.GC_AREAS[(0x1D, 2)], (0x12, 29))

    def test_partout(self):
        """Chaque fichier qui reconnaît les Fonds marins bas par leur variante connaît aussi la 29 ; Deldepth compris, que les cartes 21 et 22 n'ont pas."""
        for d in ("zone199", "zone230", "zone215", "zone231"):
            self.assertRegex((SRC / d / f"{d}.cpp").read_text(encoding="utf-8"), r"\|\| v == VAR_LOWER_02( \|\| ext167_quest_uses\(0xDE\))?;", d)
        self.assertIn("ext166_variant() == VAR_LOWER_02);", (SRC / "zone215" / "zone215.cpp").read_text(encoding="utf-8"))
        self.assertIn("v == 29", (SRC / "terminal335" / "terminal335.cpp").read_text(encoding="utf-8"))
        self.assertIn("v == 29", (SRC / "regles352" / "regles352.cpp").read_text(encoding="utf-8"))
        self.assertIn('ext166_variant() == VAR_LOWER_02 ? "zone336_bas.pvm"', (SRC / "doors336" / "doors336.cpp").read_text(encoding="utf-8"))
        names = (SRC / "zone175" / "zone175.cpp").read_text(encoding="utf-8")
        table = names[names.index("area_names[VAR_NAMES] = {"):]
        self.assertEqual(re.findall(r'"([^"]+)"', table[:table.index("};")])[29], "Seabed Lower")


class Dossier(unittest.TestCase):
    def test_alerte(self):
        """Dossier de nos fichiers : 462 au plus, alerte au-delà de 456."""
        z = tool("zone154")
        old = z.OURS
        try:
            z.OURS = "/PSO/EP2"
            for n, ok, alerte in ((446, True, 0), (456, True, 0), (457, True, 1), (462, True, 1), (463, False, 1)):
                dit = []
                self.assertEqual(z.check_dirs([f"/PSO/EP2/F{i}" for i in range(n)], dit.append), ok, n)
                self.assertEqual(sum("ALERTE" in x for x in dit), alerte, n)
        finally:
            z.OURS = old

    def test_deldepth_cartes_21_22(self):
        """Le modèle de Deldepth n'est chargé en bas que sur la carte _02 ; aux cartes 21 et 22, il reste retiré ou refusé."""
        self.assertEqual(tool("zone215").DELD_LOW, {"map_seabed02_02"})
        self.assertEqual([0xDB in tool("zone219").enemy_skip(v) for v in (19, 20, 21, 22, 28, 29)], [False, False, True, True, False, False])


class Quetes(unittest.TestCase):
    def test_lot7(self):
        q = tool("quest452")
        self.assertEqual({n: q.LIST[n] for n in q.LOT381}, {n: ("events", q.SOURCE_GC2) for n in (497, 498, 499, 500)})
        self.assertFalse(set(q.LOT381) & q.JOINABLE)                          # pas joignables au GC
        self.assertEqual(q.NPCS_381, {(0xFE, 42): 0x1D, (0xF2, 30): 0x01})

    def test_objet_12(self):
        """TObjQuestCol : gardé en terrain et au Labo, seulement si son étiquette est dans la quête."""
        z = tool("zone249").zone217
        self.assertEqual((z.zone216.QUEST_COL, z.zone216.QUEST_COL_CREATE), (0x12, 0x8C034098))
        self.assertIn(0x12, tool("zone194").KEEP)
        o = bytearray(0x88)
        for i, lab in enumerate((1, 2)):
            struct.pack_into("<H", o, 0x44 * i, 0x12)
            struct.pack_into("<i", o, 0x44 * i + 0x34, lab)
        self.assertEqual(z.live_cols(bytes(o), [0, 0x40, 0xFFFFFFFF]), (bytes(o[:0x44]), 1))

    def test_monstres_a_vaincre(self):
        """La quête compte ses monstres : refusée si le .dat servi en a moins."""
        q = tool("quest452")
        ins = [(0, 0x89, [118]), (2, 0x3B, [118, 3, 93]), (9, 0x01, [])]
        self.assertEqual(q.kill_goal(ins), 3)
        self.assertEqual(q.kill_goal([(0, 0x89, [118]), (2, 0x3B, [7, 3, 93])]), 0)
        old = q.zone144.parse_dat
        try:
            q.zone144.parse_dat = lambda n: [(2, 0, bytes(0x48 * 9)), (1, 5, bytes(0x44)), (2, 5, bytes(0x48 * n))]
            q.check_goal(497, ins, 3)
            with self.assertRaises(SystemExit):
                q.check_goal(497, ins, 2)
            q.check_goal(211, ins, 2)                                       # quête d'une autre phase : une alerte seulement
        finally:
            q.zone144.parse_dat = old



class Attentes(unittest.TestCase):
    """Phase 381 : boucles d'attente sans les PNJ recrutés (quest216.human_waits)."""

    def waits(self, ins, labels):
        size = {at: i for i, (at, _o, _x) in enumerate(ins)}
        self.assertEqual(len(size), len(ins))
        table = [0xFFFFFFFF] * 100
        for n, at in labels.items():
            table[n] = at
        return tool("quest216").human_waits(ins, table)

    def test_yes(self):
        """q497 : chaque présent doit avoir dit « Yes », puis compte égal à F809."""
        ins = [(0, 0x02, []), (1, 0x11, [60]), (2, 0xF928, [1]), (3, 0x2D, [1, 0, 11]), (4, 0x2D, [164, 0, 57]), (5, 0x19, [60, 1]),
               (6, 0xF809, [251]), (7, 0x2E, [60, 251, 57]), (8, 0x01, [])]
        self.assertEqual(self.waits(ins, {57: 0, 11: 6}), ({2}, {6: 1}))

    def test_etat(self):
        """q141, q230 : présent et pas prêt, retour ; sans F809."""
        ins = [(0, 0x02, []), (1, 0xF928, [1]), (2, 0x2D, [1, 0, 9]), (3, 0x2D, [241, 1, 9]), (4, 0x28, [63]), (5, 0x01, [])]
        self.assertEqual(self.waits(ins, {63: 0, 9: 5}), ({1}, {}))

    def test_place_libre(self):
        """q230, étiquette 437 : première place libre pour un compagnon ; un PNJ doit y compter."""
        ins = [(0, 0x11, [0]), (1, 0xF928, [1]), (2, 0x2D, [2, 1, 9]), (3, 0x09, [0, 1]), (4, 0x28, [1]), (5, 0x2D, [1, 1, 10]),
               (6, 0x09, [0, 0]), (7, 0x28, [1]), (8, 0x01, [])]
        self.assertEqual(self.waits(ins, {7: 0, 1: 8, 9: 5, 10: 8}), (set(), {}))


if __name__ == "__main__":
    unittest.main()
