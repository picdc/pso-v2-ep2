"""Phase 469 (docs/dc/616) : q504 (PNJ de la ville, PNJ 0x33 aux Fonds marins) et q501 (arrivées de boss, étage 15 du GC à 0x10).
Données inventées, aucun fichier de quête."""
import unittest

from common import tool


class Q504(unittest.TestCase):
    def test_pnj(self):
        m = tool("quest452")
        for k in ((0x26, 30), (0x19, 40), (0x26, 80), (0x28, 80)):
            self.assertEqual(m.NPCS_457[k], k[0])
        self.assertEqual(m.SEABED_LIVE, {0x33: "TObjNpcEnemy"})
        self.assertEqual(m.LOT8, {504: ("events", m.SOURCE_GC2), 501: ("vr", m.SOURCE_GC2)})

    def test_fonds_marins(self):
        """0x33 gardé seulement si la quête l'ajoute (QUEST_LIVE) ; l'image garde la liste d'avant."""
        import struct
        z = tool("zone199")
        rec = lambda t: struct.pack("<H", t) + bytes(0x46)               # noqa: E731
        self.assertEqual(z.QUEST_LIVE, {})
        with self.assertRaisesRegex(SystemExit, "0x33"):
            z.live_only(rec(0x33))
        z.QUEST_LIVE[0x33] = "TObjNpcEnemy"
        self.assertEqual(z.live_only(rec(0x33) + rec(0xDB)), rec(0x33))


class Q501(unittest.TestCase):
    def test_regles(self):
        m = tool("quest446")
        self.assertEqual(m.BOSS_AFTER["q501"], {1: 0xE, 3: 0x10})
        self.assertNotIn("q501", m.NAMES)
        self.assertIn("q501", m.OTHERS)
        self.assertEqual(m.floors_of("q501", {(1, 0xF): b"a", (2, 3): b"b"}), {(1, 0x10): b"a", (2, 3): b"b"})
        self.assertEqual(m.floors_of("q502", {(1, 0xF): b"a"}), {(1, 0xF): b"a"})


if __name__ == "__main__":
    unittest.main()
