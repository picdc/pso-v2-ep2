"""L'exécutable de référence et les points d'accroche d'origine."""
import unittest

from common import EXE, EXE_SHA1, functions, needs, sha1, u32


@needs(EXE)
class Base(unittest.TestCase):
    def test_sha1(self):
        self.assertEqual(sha1(EXE), EXE_SHA1)

    def test_table_0x75(self):
        self.assertEqual(u32(0x8C2F91F0), 0x8C1A75E4)
        self.assertEqual(functions()[0x8C1A75E4][0], "sub6x75_handler")
