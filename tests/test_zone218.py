"""Phase 218 : série 7 des quêtes du Labo (tools/dc/zone218.py, traducteur tools/dc/quest216.py étendu, docs/dc/336) ;
récompenses des séries 5 à 8 contre l'ItemPMT du DC."""
import functools
import struct
import unittest

from common import CDI, tool
from test_zone216 import GC, L, ROM, SETS, W
from test_zone217 import FMTS as FMTS217

FMTS = {**FMTS217, 0x08: ("BB", 0), 0x14: ("W", 0), 0x17: ("WB", 0), 0x22: ("BB", 0), 0x12E: ("B", 0), 0xB4: ("BB", 0),
        0x77: ("", 0)}


@functools.lru_cache(None)
def q():
    return tool("quest216")


@functools.lru_cache(None)
def z():
    return tool("zone218")


def translate(g, number=431):
    t = q().translate(q().gc_quest(g.bin(number)), FMTS, None)
    q().check(bytes(t.code), t.labels, FMTS)
    return bytes(t.code), t.labels, t.report


def ops(code, labels):
    return [(op, args) for _a, op, args in q().disasm(code, labels, FMTS)]


class Global:
    """KEYS, ITEMS du traducteur le temps d'un cas."""
    def __init__(self, **kw):
        self.kw = kw

    def __enter__(self):
        self.old = {k: getattr(q(), k) for k in self.kw}
        for k, v in self.kw.items():
            setattr(q(), k, v)

    def __exit__(self, *_a):
        for k, v in self.old.items():
            setattr(q(), k, v)


class Cles(unittest.TestCase):
    def test_gget_lit_le_bouton(self):
        """gget 0x46, r125 (7-1) : le drapeau, ou l'interrupteur 0xF0 de l'étage du bouton (F82E), dans des registres libres."""
        g = GC().label(0).raw(0x02, 0x17, W(0x46), 0x7D, 0x2D, 0x7D, L(0), W(0), 0x01)
        with Global(KEYS={431: {0x46: 7}}):
            code, labels, rep = translate(g)
        got = ops(code, labels)
        t = got[2][1][0]
        self.assertEqual(got[1:6], [(0x17, [0x46, 0x7D]), (0x09, [t, 7]), (0x09, [t + 1, 0xF0]), (0xF82E, [t]),
                                    (0x22, [0x7D, t + 2])])
        self.assertTrue(t + 2 < 0xF0 and not {t, t + 1, t + 2} & set(range(0x7D, 0x85)))
        self.assertEqual(rep["remplacés"], {"gget d'une clé + interrupteur": 1})
        code, labels, _r = translate(g)                  # sans bouton dans le .dat : inchangé
        self.assertEqual(ops(code, labels)[1], (0x17, [0x46, 0x7D]))

    def test_boutons_du_dat(self):
        o = bytearray(0x44 * 2)
        for i, (t, k) in enumerate(((0x205, 2), (0x201, 0))):
            struct.pack_into("<H", o, 0x44 * i, t)
            struct.pack_into("<i", o, 0x44 * i + 0x34, k)
        self.assertEqual(z().keys({(1, 9): bytes(o), (2, 9): b""}), {0x48: 9})


class Defauts(unittest.TestCase):
    def test_7_2_etiquette_0x14(self):
        """7-2 : set_qt_success 0x14, étiquette absente ; la récompense est à 0x00ED de la quête (ici : l'offset donné)."""
        g = GC().label(0).raw(0xA2, W(0x14), 0x01).label(1).raw(0x01)
        with Global(LABEL_ADD={431: {0x14: g.labels[1]}}):
            code, labels, _r = translate(g)
        self.assertEqual(labels[0x14], labels[1])
        with self.assertRaisesRegex(SystemExit, "étiquette vide"):
            translate(g)
        self.assertEqual(q().LABEL_ADD[432], {0x14: 0x00ED})


class Recompenses(unittest.TestCase):
    def reward(self, data):
        g = GC().label(0)
        for k, v in enumerate(data):
            g.raw(0x09, 0xC8 + k, L(v))
        return g.raw(0xB4, 0xC8, 0xD4, 0x01)

    def test_code_converti(self):
        """Arme d'Ep2 portée : son code DC (MUSASHI, GC 00 89 00 -> DC 00 03 0A) ; le reste de la fiche gardé."""
        g = self.reward([0, 0x89, 0, 0x14] + [0] * 8)
        with Global(ITEMS=z().item_map()):
            code, labels, rep = translate(g, 435)
        got = ops(code, labels)
        self.assertEqual(got[12:14], [(0x09, [0xC9, 0x03]), (0x09, [0xCA, 0x0A])])
        self.assertEqual(got[14], (0xB4, [0xC8, 0xD4]))
        self.assertEqual(rep["remplacés"]["objet GC -> DC (octet)"], 2)

    def test_absent_refuse(self):
        g = self.reward([0, 0x89, 0] + [0] * 9)
        with Global(ITEMS=lambda d: None), self.assertRaisesRegex(SystemExit, "absent du DC"):
            translate(g, 435)

    @unittest.skipUnless(CDI.exists() and (SETS / "q438-gc-e.bin").exists() and ROM.exists(), "CDI, newserv ou baserom absent")
    def test_recompenses_dans_l_itempmt(self):
        """Toutes les récompenses des séries 5 à 8, traduites : leur code est dans l'ItemPMT du DC (d'origine, plus les objets
        portés par items176). Échoue si une récompense est absente."""
        C = tool("weapon146").converters(None)
        iso = tool("cdi_iso").CdiIso(str(CDI))
        P = C["itempmt"]
        have = set(P._code_index(P.parse(C["prs"].decompress(iso.read_file("PSO/ITEMPMT.PRS")), False)))
        have |= set(tool("items176").ids())
        fmts, f, n = tool("zone144").op_formats(ROM.read_bytes()), z().fiche(), 0
        with Global(ITEMS=z().item_map()):
            for num in range(421, 439):
                t = q().translate(q().gc_quest((SETS / f"q{num}-gc-e.bin").read_bytes()), fmts, q().end_flag(num))
                for _at, d in z().rewards(bytes(t.code), t.labels, fmts):
                    c = (3, 2, 0) if d[:2] == b"\3\2" else f.code(d)
                    self.assertIn(c, have, f"q{num} : {d.hex()}")
                    n += 1
        self.assertEqual(n, 36)


class Terminaux(unittest.TestCase):
    def test_terminal_du_gc(self):
        """TObjComputer de la jungle : étiquette du script de zone (220) absente du script de la quête -> 0 (inerte)."""
        labels = [0] * 0xD3 + [0xFFFFFFFF] * 0x20
        rule = tool("zone217").computer_rule(labels)
        for lab, want in ((0xD2, 0xD2), (220, 0), (0x400, 0)):
            x = bytearray(0x44)
            struct.pack_into("<2i", x, 0x34, lab, 1)
            rule(x)
            self.assertEqual(struct.unpack_from("<2i", x, 0x34), (want, 1))


class Outil(unittest.TestCase):
    def test_menu_prolonge(self):
        self.assertEqual(z().QUESTS, list(range(421, 436)))
        self.assertEqual(tool("zone217").menu_flags(431), (0x225, 0x227))
        self.assertEqual(tool("zone217").menu_flags(435), (0x22D, 0x22F))

    def test_jungle(self):
        """Variantes de la jungle (phase 190) : 3 Centre, 2 Nord, 4 Est, 0 et 1 Montagne, 5 Côte."""
        self.assertEqual(z().JUNGLE, {3: "map_jungle01_00", 2: "map_jungle02_00", 4: "map_jungle03_00",
                                      0: "map_jungle04_00", 1: "map_jungle04_01", 5: "map_jungle05_00"})


@unittest.skipUnless((SETS / "q435-gc-e.bin").exists() and ROM.exists(), "copie de newserv ou baserom absente")
class Serie7(unittest.TestCase):
    WANT = {431: [(5, 3), (6, 2), (7, 4)], 432: [(7, 4), (8, 0)], 433: [(8, 1), (9, 5)], 434: [(5, 3)],
            435: [(5, 3), (6, 2), (7, 4), (8, 1), (9, 5), (0xC, 6)]}

    def test_cinq_quetes(self):
        fmts, z216 = tool("zone144").op_formats(ROM.read_bytes()), tool("zone216")
        for n, want in self.WANT.items():
            keys = z().keys(z216.source(n)[1])
            with Global(KEYS={n: keys}, ITEMS=z().item_map()):
                t = q().translate(q().gc_quest((SETS / f"q{n}-gc-e.bin").read_bytes()), fmts, q().end_flag(n))
            q().check(bytes(t.code), t.labels, fmts)
            self.assertEqual([(f, v) for f, _z, v in z216.designated(t, fmts)], [(0, 1)] + want, n)
            self.assertEqual(t.report["remplacés"].get("gget d'une clé + interrupteur", 0), {431: 1, 432: 1, 433: 1, 435: 6}.get(n, 0))


if __name__ == "__main__":
    unittest.main()
