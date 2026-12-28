"""Phase 467 (docs/dc/611) : quêtes du Gouvernement de l'épisode 1 servies. Classes tolérées, get_player_room en registre,
set_qt_success vers la récompense de q185. Données inventées, aucun fichier de quête."""
import types
import unittest

from common import tool


def k():
    return tool("quest452")


class Lot(unittest.TestCase):
    def test_lot7(self):
        """Seules les quêtes sans fichier DC d'origine ; q180 reste dehors."""
        m = k()
        self.assertEqual(set(m.LOT7), {181, 182, 183, 184, 185, 186, 188})
        self.assertTrue(all(v == ("government-console-ep1", m.SOURCE_GC) for v in m.LOT7.values()))
        self.assertNotIn(180, m.LIST)
        for n in (59, 60, 61, 101, 104, 119, 144, 151, 153, 165, 238):
            self.assertNotIn(n, m.LIST)

    def test_tolerees(self):
        self.assertEqual(k().TOLERATED, {(1, 0, 0x57), (2, 8, 0xA2), (2, 8, 0xA3)})

    def test_filtre(self):
        """gc_classes retire les tolérées, par la zone désignée de l'étage (étage non désigné : sa zone par défaut)."""
        m = k()
        q450 = m._load("quest450")
        vrai = q450.missing_classes, q450.dat_blocks
        try:
            q450.dat_blocks = lambda dat: []
            q450.missing_classes = lambda blocks, rom, area: {(1, 0, 0x57), (2, 8, 0xA2), (2, 3, 0xA2), (2, 9, 0xA3)}
            self.assertEqual(m.gc_classes(b"", {}, b""), {(2, 3, 0xA2), (2, 9, 0xA3)})
            self.assertEqual(m.gc_classes(b"", {9: (8, 0)}, b""), {(2, 3, 0xA2)})
        finally:
            q450.missing_classes, q450.dat_blocks = vrai


class Traducteur(unittest.TestCase):
    def test_registre(self):
        q216 = tool("quest216")
        self.assertEqual(q216.REG_ALWAYS, {0xF923})
        self.assertEqual(q216.REG_OPS[0xF923], 0xF8D6)

    def test_succes_absent(self):
        """q185 (4-1) : set_qt_success vise 0x14, absente ; la récompense est à 0x00F9, comme 7-2 (phase 218)."""
        q216 = tool("quest216")
        self.assertEqual(q216.LABEL_ADD["q185"], {0x14: 0x00F9})
        self.assertEqual(q216.FILE_KEYS[("q185", 161)], "q185")


if __name__ == "__main__":
    unittest.main()
