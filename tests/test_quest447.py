"""Phase 447 (docs/dc/614) : quêtes déjà servies, joueur local lu à l'exécution, particules, monstres retirés à tort."""
import struct
import unittest

from common import tool
from test_quest320 import L
from test_quest446 import FMTS446
from test_zone216 import GC


def q():
    return tool("quest216")


FM = {**FMTS446, 0x72: ("L", 0)}


def code(n, g):
    return bytes(q().translate(q().gc_quest(g.bin(n)), FM).code)


class Servies(unittest.TestCase):
    def script(self):
        return GC().label(0).raw(0xE6, 250, 0x48, 250, 0x72, 1)

    def test_image_puis_servie(self):
        """L'image garde le joueur 0 ; la version servie lit le registre ; tout est rendu à la sortie."""
        m = tool("quest452")
        Q = m.quest216
        avant = [set(x) for x in (Q.LIVE_CLIENT, Q.LIVE_ONLY, Q.FPARTICLE, Q.FORCE_323)]
        fige, lu = bytes([0xE6, 250, 0x72]) + L(0) + bytes([1]), bytes([0xE6, 250, 0xF8, 0xD8, 0x72, 250, 1])

        def c(n):
            return bytes(Q.translate(Q.gc_quest(self.script().bin(n)), FM).code)
        self.assertEqual(c(421), fige)
        with m.served_exit():
            self.assertEqual([c(n) for n in (421, 471, 477, 494, 220)], [lu] * 5)
            with m.served_exit(0x77):                                       # script de l'image, à comparer
                self.assertEqual(c(421), fige)
            self.assertEqual(c(421), lu)
            self.assertEqual(c(73), fige)                                   # q073 : rien n'en dépend, inchangée
        self.assertEqual(c(421), fige)
        self.assertEqual([set(x) for x in (Q.LIVE_CLIENT, Q.LIVE_ONLY, Q.FPARTICLE, Q.FORCE_323)], avant)

    def test_sauvegarde_gardee(self):
        """Le va_call d'une quête déjà servie garde sa sauvegarde par registres libres : pas de pile de 7 mots."""
        m = tool("quest452")
        Q = m.quest216
        g = GC().label(0).raw(0x05, 0x49, *L(5), 0x07, 1, 0, 0x06, 1).label(1).raw(1)
        c = lambda: bytes(Q.translate(Q.gc_quest(g.bin(471)), {**FM, 0x29: ("W", 0), 0x08: ("BB", 0), 0x09: ("BL", 0)}).code)  # noqa: E731
        image = c()
        with m.served_exit():
            self.assertEqual(c(), image)
        self.assertNotIn(bytes([0xF8, 0xC6]), image)

    def test_listes(self):
        m = tool("quest452")
        self.assertLessEqual(m.IMAGE_LIVE, {n for n, (_d, s) in m.LIST.items() if s not in (m.SOURCE_GC, m.SOURCE_GC2)})
        self.assertFalse(m.LIVE_447 & m.quest216.LIVE_CLIENT)


class Rooms:
    """Carte d'essai : une salle à l'origine, un sol à y = 0 pour x < 100, rien au-delà."""
    @staticmethod
    def rooms(_b):
        return {1: (0.0, 0.0, 0.0, 0)}

    @staticmethod
    def to_world(_r, x, z):
        return x, z

    class Collision:
        def __init__(self, _b):
            pass

        def floor_under(self, x, y, _z):
            return 0.0 if x < 100 and y >= 0 else None


class Poses(unittest.TestCase):
    def poser(self, *fiches):
        import pathlib
        import tempfile
        m = tool("enemy154b")
        e = []
        for t, p1, x, y in fiches:
            b = bytearray(0x48)
            struct.pack_into("<H", b, 0, t)
            struct.pack_into("<H", b, 0xC, 1)
            struct.pack_into("<3f", b, 0x14, x, y, 0)
            struct.pack_into("<f", b, 0x2C, p1)
            e.append(bytes(b))
        with tempfile.TemporaryDirectory() as d:
            for s in "NC":
                (pathlib.Path(d) / f"X{s}.REL").write_bytes(b"")
            r = m.settle(Rooms, pathlib.Path(d), "X", [], e, [(1, (0, 0, 0))])
        return [struct.unpack_from("<f", x, 0x18)[0] for x in e], r

    def test_sous_le_sol(self):
        """Noté 8,5 sous le sol (q235, q438) : posé dessus. Noté 4 sous le sol : déjà trouvé, inchangé."""
        self.assertEqual(self.poser((0xDE, 1, 0, -8.5), (0xDE, 1, 0, -4.0))[0], [0.0, -4.0])

    def test_au_dessus_du_vide(self):
        """Gi Gue venu du ciel (q211, q494) : gardé à sa hauteur ; sans cela, ou d'un autre type, refusé comme avant."""
        self.assertEqual(self.poser((0xDA, 1, 200, -100))[0], [-100.0])
        for f in ((0xDA, 0, 200, -100), (0xDE, 1, 200, -100), (0xDE, 1, 0, -40)):
            with self.assertRaises(SystemExit):
                self.poser(f)


if __name__ == "__main__":
    unittest.main()
