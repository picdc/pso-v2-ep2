"""Phase 199 : les Fonds marins en jeu libre de l'épisode 2 (tools/dc/zone199.py, ext/zone199, docs/dc/319-fonds-marins.md)."""
import functools
import pathlib
import struct
import tempfile
import unittest

from common import REPO, tool


@functools.lru_cache(None)
def z():
    return tool("zone199")


def enemy(t):
    return struct.pack("<H", t) + bytes(0x46)


def obj(t, p4=0, p6=0):
    x = bytearray(0x44)
    struct.pack_into("<H", x, 0, t)
    struct.pack_into("<i", x, 0x34, p4)
    struct.pack_into("<i", x, 0x3C, p6)
    return x


class Outil(unittest.TestCase):
    def test_ennemis(self):
        """Seuls Delbiter et Recobox restent ; les familles à venir sont retirées ; un type inconnu arrête."""
        e = b"".join(enemy(t) for t in (0xDB, 0xDC, 0xDD, 0xDE, 0xDF, 0xE0, 0xDC))
        self.assertEqual([struct.unpack_from("<H", x)[0] for x in (z().live_only(e)[i:i + 0x48] for i in range(0, 3 * 0x48, 0x48))],
                         [0xDC, 0xDF, 0xDC])
        self.assertEqual(len(z().live_only(e)), 3 * 0x48)
        with self.assertRaises(SystemExit):
            z().live_only(enemy(0x40))

    def test_etages(self):
        """Table des étages : 10 et 11 ouverts (variantes 19 et 21, deux cartes) ; ligne 10 du téléporteur après 0x52 ou 0x53."""
        src = (REPO / "ext" / "zone190" / "zone190.cpp").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "zone190_193.cpp"
            p.write_text(src, encoding="utf-8")
            z().floors(d)
            s = p.read_text(encoding="utf-8")
        self.assertIn("{ 19, 2, 1, 9 }, { 21, 2, 1, 10 },", s)
        self.assertIn("#define READY 0x3FF ", s)
        self.assertIn("if (flag(0x52) || flag(0x53))", s)
        self.assertEqual(z().FLOORS, {10: (19, ["map_seabed01_00", "map_seabed01_01"]), 11: (21, ["map_seabed02_00", "map_seabed02_01"])})

    def test_objets(self):
        """Caisses -> caisse de la jungle, portes -> porte du Temple, aquarium et clé gardés, brouillards du GC traduits."""
        warp = ("warp",)
        base = lambda floor: {0x0200: (0x0200, "box"), 0x0201: (0x0002, warp), 0x0008: (0x0008, "keep")}
        r = z().rules(base)
        t = r(10)
        for g in (0x0088, 0x0091, 0x0092):
            self.assertEqual(t[g], (0x0200, "box"))
        for g in (0x0221, 0x0222):
            self.assertEqual(t[g], (0x01AB, "keep"))
        self.assertEqual((t[0x0223], t[0x00C0]), ((0x0223, "keep"), (0x00C0, "keep")))
        for g in (0x0001, 0x0229, 0x02B8):
            self.assertEqual(t[g], (None, "drop"))
        self.assertEqual(r(5), base(5))
        self.assertNotEqual(r(9)[0x0201][1], warp)                # Côte : le téléporteur du jeu libre, plus celui de la phase 193
        for gc, dc in ((10, 10), (0x1011, 42), (0x106F, 14), (45, 45)):
            x = obj(0x0018, gc)
            t[0x0018][1](x)
            self.assertEqual(struct.unpack_from("<i", x, 0x34)[0], dc)

    def test_extension(self):
        """Init des Fonds marins : variantes 19 à 22 ; ailleurs, celle de la phase 193 ; musique et drapeaux du GC."""
        s = (REPO / "ext" / "zone199" / "zone199.cpp").read_text(encoding="utf-8")
        for k in ("#define VAR_UPPER 19", "#define VAR_LAST 22", "ext193_area_init();", "ext193_area_release();",
                  '"gsl_seabed.gsl"', '"w_n.adx"', "0x54 : 0x55"):
            self.assertIn(k, s)
        init = s.split("void ext199_area_init(void) {")[1].split("\n}\n")[0]
        self.assertTrue(init.endswith('    snd_play_bgm("w_n.adx");                             // en quête aussi, comme au GC (phase 505, doc 651)'))
        names = (REPO / "ext" / "zone175" / "zone175.cpp").read_text(encoding="utf-8")
        self.assertIn('"Tower", "Olga Flow",\n    "Seabed Upper", "Seabed Upper", "Seabed Lower", "Seabed Lower",', names)


if __name__ == "__main__":
    unittest.main()
