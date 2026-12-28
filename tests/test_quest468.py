"""Phase 468 (docs/dc/613) : bloc jamais nommé dont un saut vise une étiquette au-delà de la table -> donnée (q180).
Données inventées, aucun fichier de quête."""
import struct
import types
import unittest

from common import tool


def q216():
    return tool("quest216")


def quest(code, labels):
    return types.SimpleNamespace(code=bytes(code), labels=list(labels), number=1, data={})


class Abimes(unittest.TestCase):
    # étiquette 0 : call 1 ; ret. Étiquette 1 : ret. Étiquette 2 (0x07) : switch_call r1 vers 0x3DB3, puis ret (jamais nommée).
    CODE = bytes([0x29, 1, 0, 0x01, 0x01]) + bytes([0, 0]) + bytes([0x41, 0x01, 0x01]) + struct.pack("<H", 0x3DB3) + bytes([0x01])

    def test_donnee(self):
        m = q216()
        q = quest(self.CODE, [0, 4, 7])
        ins = [(0, 0x29, [1]), (3, 0x01, []), (4, 0x01, []), (5, 0x00, []), (6, 0x00, []), (7, 0x41, [1, [0x3DB3]]), (12, 0x01, [])]
        out = m.broken_blocks(q, ins)
        self.assertEqual(q.broken, {7})
        self.assertEqual(q.data, {7: self.CODE[7:]})
        self.assertEqual([a for a, _o, _x in out], [0, 3, 4, 5, 6])

    def test_nommee_gardee(self):
        """Si une instruction nomme l'étiquette (ici call 2), le bloc reste du code : le contrôle DC le refusera."""
        m = q216()
        q = quest(self.CODE, [0, 4, 7])
        ins = [(0, 0x29, [2]), (3, 0x01, []), (4, 0x01, []), (7, 0x41, [1, [0x3DB3]]), (12, 0x01, [])]
        self.assertEqual(len(m.broken_blocks(q, ins)), 5)
        self.assertEqual(q.broken, set())

    def test_dans_la_table(self):
        """Une étiquette vide de la table (q237) n'est pas un bloc abîmé : void_targets s'en charge."""
        m = q216()
        q = quest(self.CODE, [0, 4, 7, 0xFFFFFFFF])
        ins = [(0, 0x29, [1]), (7, 0x29, [3]), (10, 0x01, [])]
        m.broken_blocks(q, ins)
        self.assertEqual(q.broken, set())


class Relecture(unittest.TestCase):
    def test_cibles(self):
        k = tool("quest452")
        prog = [(0, 0x28, [5]), (3, 0x2C, [1, 2, 7]), (9, 0x41, [1, [3, 4]]), (14, 0x01, [])]
        self.assertEqual(list(k.jump_targets(prog)), [[5], [7], [3, 4]])

    def test_lot(self):
        self.assertIn(180, tool("quest452").LOT7)


if __name__ == "__main__":
    unittest.main()
