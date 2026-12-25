"""Phase 417 (docs/dc/517) : q204 « Gallon's Shop » servie par newserv, opcodes F8E3 à F8E7."""
import json
import pathlib
import struct
import tempfile
import unittest

from common import REPO, tool
from test_code_machine import Machine, Script, needs_build, needs_qemu
from test_quest320 import FMTS320, QUESTS, ROM
from test_zone216 import GC, L, REGSP, REGS, build

SHOP = QUESTS / "shops" / "q204-gc-e.bin"


def q():
    tool("quest416")
    return tool("quest216")


def traduire(g):
    Q = q()
    keep = Q.RETOUCHES.pop(Q.Q204, None)
    try:
        t = Q.translate(Q.gc_quest(g.bin(Q.Q204)), FMTS320)
    finally:
        if keep:
            Q.RETOUCHES[Q.Q204] = keep
    return bytes(t.code)


class Traducteur(unittest.TestCase):
    def test_objets(self):
        g = GC().label(0).raw(0xF9, 0x2A, 0xF9, 0x2C, 7, 0x48, 7, 0x4A, 20, 0xF9, 0x3A, 0x48, 7, 0xF9, 0x39, 0xF9, 0x1E, 9, 1)
        self.assertEqual(traduire(g), bytes([0xF8, 0xE9, 0, 0xF8, 0xE3, 7, 0xF8, 0xE4, 7, 20, 0xF8, 0xE5, 7, 0xF8, 0xE7, 9, 1]))

    def test_emballage_refuse(self):
        g = GC().label(0).raw(0x48, 7, 0x4A, 20, 0xF9, 0x44, 0x48, 7, 0xF9, 0x3B, 1)
        self.assertEqual(traduire(g), bytes([9, 20]) + L(1) + bytes([1]))

    def test_boutons(self):
        """F8DE lit la manette dans q204 seulement ; ailleurs, 0 comme avant."""
        g = GC().label(0).raw(0xF8, 0xDE, 4, 5, 1)
        self.assertEqual(traduire(g), bytes([0xF8, 0xE6, 4, 5, 1]))
        t = q().translate(q().gc_quest(g.bin(479)), FMTS320)
        self.assertEqual(bytes(t.code), bytes([9, 5]) + L(0) + bytes([1]))

    def test_lots(self):
        c = tool("quest417")
        leti = lambda at, r, v: (at, 9, [r, v])
        table = {b"\x03\x0e\x07": b"\x03\x0e\x6a", b"\x03\x16\x00": b"\x03\x0e\x50"}
        items = lambda d: table[d[:3]] + d[3:]
        ins = [leti(0, 11, 3), leti(6, 12, 14), leti(12, 13, 7), leti(18, 11, 3), leti(24, 12, 0x16), (30, 8, [13, 50]), (33, 1, [])]
        out, n = c.lots(ins, items)
        self.assertEqual(n, 2)
        self.assertEqual([x[2] for x in out], [[11, 3], [12, 14], [13, 0x6A], [16, 0], [11, 3], [12, 14], [13, 50], [13, 0x50], []])
        self.assertEqual(out[7][1], 0x19)

    def test_quantite(self):
        """Phase 428c : un lot qui s'empile arrive par un, les autres gardent 0 ; règle comparée à celle de l'extension."""
        c = tool("quest417")
        for code, n in (("030000", 1), ("030100", 1), ("030602", 1), ("031000", 1), ("030201", 0), ("030a00", 0), ("030e6a", 0),
                        ("030f00", 0), ("01023a", 0), ("008c00", 0)):
            d = bytes.fromhex(code)
            ins = [(6 * k, 9, [11 + k, d[k]]) for k in range(3)]
            out, _n = c.lots(ins, lambda x: x)
            self.assertEqual(out[3:], [(13, 9, [16, n])], code)

    def test_rang_s(self):
        c = tool("quest417")
        ins = [(0, 0x33, [111, 0xA9, 1]), (8, 0x37, [111, 0x89, 1]), (16, 0x33, [111, 0xA4, 1]), (24, 0x33, [112, 0xA9, 1])]
        self.assertEqual([x[2][1] for x in c.srank(ins)[0]], [0x8D, 0x89, 0x88, 0xA9])

    def test_suppression(self):
        """Tous les Photon Drops : boucle comptée, sans pause : tout part dans la même image (phase 428b, doc 538)."""
        c = tool("quest417")
        ins = [(0, 0xB6, [150, 149]), (3, 0x2F, [149, 0xFFFFFFFF, 0x120]), (11, 0x2F, [149, 0xFFFFFFFF, 0x120])]
        out, n = c.suppression(ins)
        self.assertEqual(n, 1)
        self.assertEqual([x[1:] for x in out], [(0xB6, [150, 149]), (0x1B, [141, 1]), (0x33, [141, 0, 0x120]),
                                                (0x2F, [149, 0xFFFFFFFF, 0x120])])

    def test_manifeste(self):
        hooks = {h["at"]: h.get("value", h.get("target")) for h in json.loads((REPO / "ext/quest417/ext.json").read_text())["hooks"]}
        self.assertEqual(len(hooks), 12)
        for op in [*range(0xF8E3, 0xF8E8), 0xF8E9]:
            _n, _f, han, dec = q().NEW_OPS[op]
            a = 0x8C3235C8 + 8 * (0x100 + (op & 0xFF))
            self.assertEqual((hooks[f"{a:08X}"], hooks[f"{a + 4:08X}"]), (f"{dec:08X}", han))


@needs_qemu
@needs_build
class Machine417(unittest.TestCase):
    def test_cartes_et_manette(self):
        with tempfile.TemporaryDirectory() as d:
            m = pathlib.Path(d) / "essai417.json"
            base = json.loads((REPO / "ext/quest417/ext.json").read_text())
            m.write_text(json.dumps({k: base[k] for k in ("base", "limit", "stub_at")} | {
                "name": "essai417", "sources": [], "hooks": [], "include": [str(REPO / "ext/quest417/ext.json")]}))
            img, seg, sym, _h = build(m)
        cartes = REGS + 0x1000
        s = Script().w32(REGSP, REGS).fill(REGS, 0, 0x400).fill(cartes, 0, 0x3314).w32(0x8C4EC4E8, cartes).w32(0x8C42D6C0, 0x204)
        for k in (0, 5, 99):
            s.fill(cartes + 4 + 0x80 * k + 0x79, 1, 1)
        s.fill(cartes + 4 + 0x80 * 7 + 0x79, 2, 1)
        fen = REGS + 0x5000                                  # F8E3 : liste ouverte -> le fil revient sur l'opcode
        s.fill(fen, 0, 0x90).w32(0x8C4EBF14, fen).w32(0x8C4EBF20, 100).w32(0x8C4EBF28, 0).w32(REGS + 44, 7)
        s.call(sym["ext417_op_pick"], 11, keep=False).call(sym["ext417_op_cards"], 9, keep=False).call(sym["ext417_op_pad"], 1, 10, keep=False)
        regs = Machine(img, {}, seg).run(s.dump(REGS + 36, 12).dump(0x8C4EBF20, 12))
        self.assertEqual(struct.unpack("<3I", regs[0]), (3, 0x204, 7))
        self.assertEqual(struct.unpack("<IxxxxI", regs[1]), (97, 1))


@unittest.skipUnless(SHOP.exists() and ROM.exists(), "quêtes newserv ou image absentes")
class Quete(unittest.TestCase):
    def test_q204(self):
        z, c, fmts = tool("zone218"), tool("quest417"), tool("zone144").op_formats(ROM.read_bytes())
        Q = c.quest216
        keep = Q.ITEMS, Q.RETOUCHES.get(Q.Q204)
        Q.ITEMS, Q.RETOUCHES[Q.Q204] = z.item_map(), c.retoucher
        try:
            g = Q.gc_quest(SHOP.read_bytes())
            t = Q.translate(g, fmts)
        finally:
            Q.ITEMS = keep[0]
            Q.RETOUCHES.pop(Q.Q204)
            if keep[1]:
                Q.RETOUCHES[Q.Q204] = keep[1]
        self.assertEqual(g.number, Q.Q204)
        self.assertGreater(Q.check(bytes(t.code), t.labels, fmts, t.data), 2900)
        n = t.report["neufs"]
        self.assertEqual((n["read_counter"], n["write_counter"], n["get_chosen_item_id"], n["get_pressed_buttons"]), (24, 15, 4, 2))
        self.assertNotIn(b"Wrap an item", bytes(t.code))


class Echange(unittest.TestCase):
    """Contrôle du lot dans l'essai Flycast (phase 424, docs/dc/534)."""

    def setUp(self):
        src = (REPO / "tests/jeu/boutique417.py").read_text()
        a, b = src.index('DROPS = "'), src.index("def attendre_lot")
        self.m = {}
        exec(src[a:b], self.m)                    # sans importer pilote : il demande Flycast

    def test_lot(self):
        lot = self.m["lot_recu"]
        depart = ["031000000063", "030000000005", "007000000000"]
        self.assertIsNone(lot(depart, ["031000000012", *depart[1:]]))           # échange en cours : 18 pièces
        self.assertEqual(lot(depart, depart[1:]), [])                           # pièces prises, rien reçu
        self.assertEqual(lot(depart, [*depart[1:], "01023d000000"]), ["01023d000000"])
        self.assertEqual(lot(depart, [*depart[1:], depart[2]]), [depart[2]])    # lot pareil à un objet du sac


if __name__ == "__main__":
    unittest.main()
