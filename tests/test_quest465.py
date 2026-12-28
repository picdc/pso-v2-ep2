"""Phase 465 (docs/dc/608) : F8EA quest_exit. qexit du GC -> F8EA dans les quêtes servies (quest452), 77 dans l'image. Deux mots de
la table F8 (ext/quest465), aucun code. Données inventées et ROM (table d'origine) ; aucun fichier de quête."""
import json
import struct
import unittest

from common import DECOMP, REPO, tool

ROM = DECOMP / "build" / "baserom.bin"


def q():
    return tool("quest216")


class Table(unittest.TestCase):
    def test_manifeste(self):
        """Entrée F8EA : décodeur sans argument et sub6x73_handler, sur deux mots vides ; aucune source."""
        man = json.loads((REPO / "ext" / "quest465" / "ext.json").read_text())
        self.assertEqual(man["sources"], [])
        a = 0x8C3235C8 + 8 * (0x100 + 0xEA)
        hooks = {h["at"]: (h["value"], h["expect"]) for h in man["hooks"]}
        self.assertEqual(hooks, {f"{a:08X}": ("8C16C6F0", "00000000"), f"{a + 4:08X}": ("8C2087E0", "00000000")})
        _n, f, han, dec = q().NEW_OPS[0xF8EA]
        self.assertEqual((f, han, dec), ("", 0x8C2087E0, 0x8C16C6F0))

    def test_aucun_autre_manifeste(self):
        """Personne d'autre n'écrit l'entrée F8EA."""
        a = 0x8C3235C8 + 8 * (0x100 + 0xEA)
        for p in (REPO / "ext").glob("*/ext.json"):
            if p.parent.name == "quest465":
                continue
            ats = {h.get("at") for h in json.loads(p.read_text()).get("hooks", [])}
            self.assertFalse({f"{a:08X}", f"{a + 4:08X}"} & ats, p)

    @unittest.skipUnless(ROM.exists(), "ROM absente")
    def test_rom(self):
        """Dans le jeu d'origine : F8EA vide ; 77 et F85C ont le décodeur 8C16C6F0 ; 6x73 -> 8C2087E0."""
        rom = ROM.read_bytes()

        def w(a):
            return struct.unpack_from("<I", rom, a - 0x8C000000)[0]
        a = 0x8C3235C8 + 8 * (0x100 + 0xEA)
        self.assertEqual((w(a), w(a + 4)), (0, 0))
        self.assertEqual((w(0x8C3240A8), w(0x8C3240AC)), (0x8C16C6F0, 0x8C170D54))      # F85C qexit2
        self.assertEqual((w(0x8C323980), w(0x8C323984)), (0x8C16C6F0, 0x8C16F188))      # 77 p_return_guild
        self.assertEqual(w(0x8C2F91F8), 0x8C2087E0)                                      # 6x73


class Traduction(unittest.TestCase):
    def test_defaut(self):
        self.assertEqual(q().QEXIT, 0x77)
        self.assertEqual(q().encode(0xF8EA, "", []), bytes([0xF8, 0xEA]))

    def test_servies(self):
        m = tool("quest452")
        self.assertEqual(m.IMAGE_EXIT, {201, 216, 222, 239, 438, 494})
        old = m.quest216.QEXIT
        with m.served_exit():
            self.assertEqual(m.quest216.QEXIT, 0xF8EA)
        self.assertEqual(m.quest216.QEXIT, old)
        with self.assertRaises(ValueError):
            with m.served_exit():
                raise ValueError
        self.assertEqual(m.quest216.QEXIT, old)


if __name__ == "__main__":
    unittest.main()
