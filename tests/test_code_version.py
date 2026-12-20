"""Phase 181 (docs/dc/303) : le disque « V2.5 » annonce 0x2A au serveur. Un seul octet change, au seul endroit possible."""
import re
import struct
import unittest

from common import BASE, exe, functions, tool

V = tool("version181")


def instr(a):
    return struct.unpack_from("<H", exe(), a - BASE)[0]


class Version(unittest.TestCase):
    def test_un_octet(self):
        (a, old, new, _quoi), = V.blocks()
        self.assertEqual(exe()[a - BASE:a - BASE + 2], old)
        self.assertEqual(instr(a), 0xE626)                   # mov #0x26,r6 : deuxième paramètre de TProtocol_ctor
        self.assertEqual(struct.unpack("<H", new)[0], 0xE62A)
        self.assertEqual([i for i in range(2) if old[i] != new[i]], [0])

    def test_seul_endroit(self):
        """TProtocol_ctor n'est cité que par TLobby_ctor : aucun autre code ne choisit le numéro."""
        at = {n: (a, s) for a, s, n in ((int(f[0], 16) if isinstance(f[0], str) else f[0], int(f[1]), f[2]) for f in liste())}
        ctor, (lobby, taille) = at["TProtocol_ctor"][0], at["TLobby_ctor"]
        self.assertTrue(lobby <= V.AT < lobby + taille)
        mots = [m.start() + BASE for m in re.finditer(re.escape(struct.pack("<I", ctor)), exe())]
        self.assertTrue(mots)
        for m in mots:
            self.assertTrue(lobby <= m < lobby + taille + 0x100, hex(m))

    def test_numero_libre(self):
        """0x20 à 0x29 et 0x30 à 0x43 sont pris par les vrais jeux (newserv, faits)."""
        self.assertNotIn(V.OURS, [*range(0x20, 0x2A), *range(0x30, 0x44)])


def liste():
    import csv
    from common import DECOMP
    with open(DECOMP / "symbols" / "functions.csv") as f:
        return [r for r in csv.reader(f) if re.match(r"[0-9A-F]{8}$", r[0])]


if __name__ == "__main__":
    unittest.main()
