"""Phase 457 (docs/dc/604) : PNJ du Labo de remplacement (tables seules), q000, q210, q502 servies ; épisode du Labo seul. Données
inventées, aucun fichier de quête."""
import unittest

from common import tool
from test_quest452 import FMTS, L, quete


def k():
    return tool("quest452")


class Pnj(unittest.TestCase):
    def test_table(self):
        m = k()
        self.assertEqual(m.NPCS_457[(0x25, 30)], 0x25)
        self.assertEqual(m.NPCS_457[(0xF6, 42)], 0x19)
        self.assertEqual(m.NPCS_457[(0xF7, 42)], 0x01)
        self.assertTrue(all(v < 0x40 for v in m.NPCS_457.values()))           # types du DC (Ver.2) seulement

    def test_ajout_sans_ecraser(self):
        """Les entrées déjà connues de zone216 restent ; les nouvelles s'ajoutent."""
        m = k()
        z = tool("zone216")
        m.sys.modules["zone216"] = z
        saved = dict(z.NPC_TYPES)
        try:
            z.NPC_TYPES[(0x25, 30)] = 0x33
            m.configure_npcs()
            self.assertEqual(z.NPC_TYPES[(0x25, 30)], 0x33)
            self.assertEqual(z.NPC_TYPES[(0xF6, 42)], 0x19)
        finally:
            z.NPC_TYPES.clear()
            z.NPC_TYPES.update(saved)

    def test_lot6(self):
        m = k()
        self.assertEqual(sorted(m.LOT6), [0, 210, 502])
        self.assertEqual(m.served_dir(0), "extermination")
        self.assertEqual({m.LIST[n][1] for n in m.LOT6}, {m.SOURCE_GC2})


class Episode(unittest.TestCase):
    def test_labo_seul(self):
        """Seul le Labo désigné (zone 0, variante 1) : épisode 2, zones par défaut (q210, q295)."""
        code = bytes([9, 10]) + L(0) + bytes([9, 11]) + L(0) + bytes([9, 13]) + L(1) + bytes([0xF8, 0x0D, 10, 1])
        ep, zones = k().v25_fields(quete(code + bytes([0x44, 0x44]), [0, 22]), FMTS)
        self.assertEqual((ep, zones), (2, k().EP2_FLOOR_AREAS))

    def test_ville(self):
        code = bytes([9, 10]) + L(0) + bytes([9, 11]) + L(0) + bytes([9, 13]) + L(0) + bytes([0xF8, 0x0D, 10, 1])
        self.assertEqual(k().v25_fields(quete(code + bytes([0x44, 0x44]), [0, 22]), FMTS), (1, None))


if __name__ == "__main__":
    unittest.main()
