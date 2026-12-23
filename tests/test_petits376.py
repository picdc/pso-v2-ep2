"""Phase 376 (docs/dc/476-classes-gc-mesures.md) : state_finish de TObjCMLoadPlDataReq reloge les six petits modèles sur place."""
import json
import struct
import unittest

from common import REPO, tool
from test_code_machine import USER, Script, needs_build
from test_regles28x import machine

LISTES, MELANGE, MALLOC, FREE = 0x8C09B78C, 0x8C09C2F8, 0x8C011E9C, 0x8C011EC0
REQ, VIS, REFS, AFS, FICH = USER, USER + 0x200, USER + 0x300, USER + 0x400, USER + 0x1000


def fichier(mauvais=False):
    """NJTL vide, puis un arbre de deux objets (0x34 octets chacun) ; POF0 : enfant du premier."""
    nj = bytearray(0x68)
    struct.pack_into("<I", nj, 0x2C, 0x34)
    bloc = lambda m, d, pof: m + struct.pack("<I", len(d)) + d + b"POF0" + struct.pack("<I", len(pof)) + pof
    return bloc(b"NJTL", bytes(8), bytes((0x40, 0, 0, 0))) + bloc(b"NJXX" if mauvais else b"NJCM", bytes(nj), bytes((0x4B, 0, 0, 0)))


class Forme(unittest.TestCase):
    def test_lie_partout(self):
        """Hors de --classes-gc : une classe d'origine peut aussi manquer de place."""
        self.assertIn('"petits376"', (REPO / "tools/dc/image260.py").read_text(encoding="utf-8"))
        man = json.loads((REPO / "ext/petits376/core.json").read_text(encoding="utf-8"))
        self.assertEqual([h["at"] for h in man["hooks"]], ["8C1409A0"])


@needs_build
class Requete(unittest.TestCase):
    def essai(self, mauvais=None):
        m, sym = machine("petits376", {LISTES: (0, False), MELANGE: (0, False), MALLOC: (0, False), FREE: (0, False)})
        s = Script().fill(REQ, 0, 0x1000)
        s.w32(REQ + 0x3C, VIS).w32(REQ + 0x40, REFS).w32(REQ + 0x48, REFS + 4).w32(REQ + 0x5C, REFS + 8).w32(REFS, 0x80)
        s.w32(REQ + 0x68, 5000)
        for k in range(6):
            s.w32(REQ + 0x78 + 4 * k, AFS + 0x40 * k).w32(AFS + 0x40 * k + 0x2C, FICH + 0x200 * k).w32(AFS + 0x40 * k + 0x30, 2)
            s.data(FICH + 0x200 * k, fichier(k == mauvais))
        s.call(sym["ext376_petits_modeles"], REQ, keep=False)
        s.dump(REFS, 4).dump(REQ + 0x68, 4).dump(REQ + 4, 4)
        for k in range(6):
            s.dump(FICH + 0x200 * k, len(fichier()))
        return m.run(s)

    def test_sur_place(self):
        """malloc rend 0 (tas plein) : les six arbres sont quand même relogés, une seule fois, et la requête finit."""
        r = self.essai()
        self.assertEqual((r[0], r[1]), (0, 5000))
        self.assertTrue(r[2] & 1)
        o = fichier().index(b"NJCM") + 8
        for k in range(6):
            a = FICH + 0x200 * k + o
            self.assertEqual(struct.unpack_from("<I", r[3 + k], o + 0x2C)[0], a + 0x34)

    def test_fichier_abime(self):
        """Fin à la trame suivante : jamais deux relogements du même fichier."""
        r = self.essai(mauvais=4)
        self.assertEqual((r[0], r[1], r[2] & 1), (0x80, 1, 0))


if __name__ == "__main__":
    unittest.main()
