"""Phase 219 : série 8 des quêtes du Labo (tools/dc/zone219.py, traducteur tools/dc/quest216.py étendu, docs/dc/337)."""
import functools
import unittest

from common import tool
from test_zone216 import GC, L, ROM, SETS, W
from test_zone218 import FMTS


@functools.lru_cache(None)
def q():
    return tool("quest216")


@functools.lru_cache(None)
def z():
    return tool("zone219")


def translate(g, number=438):
    t = q().translate(q().gc_quest(g.bin(number)), FMTS, None)
    q().check(bytes(t.code), t.labels, FMTS)
    return [(op, args) for _a, op, args in q().disasm(bytes(t.code), t.labels, FMTS)], t.report


class Traducteur(unittest.TestCase):
    def test_va_call(self):
        """va_start, arguments empilés, va_call L, va_end : r1..rn copiés, posés, call L, puis rendus."""
        g = GC().label(0).raw(0x05, 0x49, L(7), 0x49, L(0x10), 0x07, W(1), 0x06, 0x01).label(1).raw(0x01)
        got, rep = translate(g)
        s = got[0][1][0]
        self.assertEqual(got[:7], [(0x08, [s, 1]), (0x08, [s + 1, 2]), (0x09, [1, 7]), (0x09, [2, 0x10]), (0x29, [1]),
                                   (0x08, [1, s]), (0x08, [2, s + 1])])
        self.assertEqual(rep["remplacés"], {"va_start": 1, "va_call": 1, "va_end": 1})

    def test_olga(self):
        """olga_flow_is_dead r10 -> gget 0x57, r10 ; le gclear 0x56 du départ efface aussi 0x57."""
        g = GC().label(0).raw(0x14, W(0x56), 0xF9, 0x4A, 0x0A, 0x01)
        got, _r = translate(g)
        self.assertEqual(got[:3], [(0x14, [0x56]), (0x14, [0x57]), (0x17, [0x57, 0x0A])])

    def test_fin_de_la_8_3(self):
        """read_counter -> leti r, 0 ; write_counter, add_color_overlay, turn_off_bgm_p2 retirés ; qexit -> p_return_guild."""
        g = GC().label(0).raw(0x48, 0x01, 0x4A, 0x03, 0xF9, 0x25, 0x48, 0x01, 0x48, 0x03, 0xF9, 0x26)
        for v in (0, 0, 0, 0xFF, 0x0F):
            g.raw(0x49, L(v))
        g.raw(0xF9, 0x2D, 0xF8, 0xF0, 0xF8, 0xC6, 0x01)
        got, rep = translate(g)
        self.assertEqual(got, [(0x09, [3, 0]), (0x77, []), (0x01, [])])
        self.assertEqual(rep["retirés"], {"write_counter": 1, "add_color_overlay": 1, "turn_off_bgm_p2": 1})


class Outil(unittest.TestCase):
    def test_regles_par_variante(self):
        """8-2 : étage 12 en variante 22 -> règles de l'étage 11 ; 8-1 : étage 11 en variante 20 -> étage 10."""
        self.assertEqual([z().rule_floor(f, v) for f, v in ((12, 22), (11, 20), (10, 19), (5, 3), (13, 18))], [11, 10, 10, 5, 13])
        z217 = z().zone217
        self.assertFalse(z217.is_boss(0xC, 22))
        self.assertTrue(z217.is_boss(0xE, 7))

    def test_spheres_sans_etiquette(self):
        """8-1, 8-2 : sphère 0x15 visant une étiquette du script de zone du GC (270) : retirée ; celle de la quête gardée."""
        import struct
        o = bytearray(0x44 * 2)
        for i, lab in enumerate((270, 2000)):
            struct.pack_into("<H", o, 0x44 * i, 0x15)
            struct.pack_into("<i", o, 0x44 * i + 0x34, lab)
        labels = [0xFFFFFFFF] * 2001
        labels[2000] = 0x40
        out, n = z().zone217.live_cols(bytes(o), labels)
        self.assertEqual((n, struct.unpack_from("<i", out, 0x34)[0]), (1, 2000))

    def test_deldepth_en_bas(self):
        self.assertIn(0xDB, z().enemy_skip(22))
        self.assertIn(0xDB, z().enemy_skip(21))
        for v in (20, 28, 29):                             # haut, et cartes _02 (phase 381)
            self.assertEqual(z().enemy_skip(v), {})

    def test_menu(self):
        self.assertEqual(z().QUESTS, list(range(421, 439)))
        self.assertEqual(z().zone217.menu_flags(438), (0x233, 0x235))


@unittest.skipUnless((SETS / "q438-gc-e.bin").exists() and ROM.exists(), "copie de newserv ou baserom absente")
class Serie8(unittest.TestCase):
    WANT = {436: [(10, 19), (11, 20)], 437: [(11, 21), (12, 22)], 438: [(10, 20), (11, 22), (13, 18)]}

    def test_trois_quetes(self):
        fmts, z216 = tool("zone144").op_formats(ROM.read_bytes()), tool("zone216")
        for n, want in self.WANT.items():
            t = q().translate(q().gc_quest((SETS / f"q{n}-gc-e.bin").read_bytes()), fmts, q().end_flag(n))
            q().check(bytes(t.code), t.labels, fmts)
            self.assertEqual([(f, v) for f, _z, v in z216.designated(t, fmts)], [(0, 1)] + want, n)


if __name__ == "__main__":
    unittest.main()
