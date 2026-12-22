"""Phases 320 à 322 (docs/dc/440 à 442) : q216, q239, q494 ; opcodes GC de plus, opcodes neufs F8C5..F8D6 (ext/quest320)."""
import hashlib
import json
import struct
import unittest

from common import DECOMP, REPO, tool
from test_code_machine import needs_build, needs_qemu, Machine, Script
from test_zone216 import FMTS, GC, L, REGSP, REGS, W, build

QUESTS = DECOMP / "tools" / "external" / "pso-solo-enhancement" / "newserv" / "system" / "quests"
ROM = DECOMP / "build" / "baserom.bin"
Q201 = "fab7f696467cd58aa9f8335aada34aa67604508a"           # traduction de q201 avant la phase 320 (inchangée)
FMTS320 = {**FMTS, 0x08: ("BB", 0), 0xF1: ("L", 0), 0xB0: ("LL", 0), 0x5A: ("S", 0)}
F = lambda v: struct.pack("<f", v)                       # noqa: E731
FB = lambda v: struct.unpack("<I", F(v))[0]              # noqa: E731


def q():
    return tool("quest216")


def translate(g):
    t = q().translate(q().gc_quest(g.bin(216)), FMTS320)
    q().check(bytes(t.code), t.labels, FMTS320, t.data)
    return t


def digest(t):
    return hashlib.sha1(bytes(t.code) + b"".join(x.to_bytes(4, "little") for x in t.labels)).hexdigest()


class Traducteur(unittest.TestCase):
    def test_calcul_et_pile(self):
        """modi, stack_pushm, stack_popm, itof, fsub, fmul, fdiv -> F8C5..F8CB, arguments en ligne inchangés."""
        g = GC().label(0).raw(0x27, 5, L(7), 0x44, 10, L(3), 0x45, 10, L(3), 0xF9, 0x01, 1, 2, 0xF9, 0x0A, 1, 3,
                              0xF9, 0x0C, 1, 3, 0xF9, 0x0E, 1, 3, 0x01)
        c = bytes(translate(g).code)
        self.assertEqual(c, bytes([0xF8, 0xC5, 5]) + L(7) + bytes([0xF8, 0xC6, 10]) + L(3) + bytes([0xF8, 0xC7, 10]) + L(3)
                         + bytes([0xF8, 0xC8, 1, 2, 0xF8, 0xC9, 1, 3, 0xF8, 0xCA, 1, 3, 0xF8, 0xCB, 1, 3, 0x01]))

    def test_joueur_empile(self):
        """get_player_level (joueur empilé en registre) -> F8CD r, o ; valeur -> leti d'un registre libre ; add_damage_to."""
        g = GC().label(0).raw(0x48, 250, 0x4A, 60, 0xF9, 0x20, 0x49, L(1), 0x4A, 61, 0xF9, 0x22,
                              0x48, 60, 0x48, 61, 0xF9, 0x38, 0x01)
        c = bytes(translate(g).code)
        self.assertEqual(c[:5], bytes([0xF8, 0xCD, 250, 60, 0x09]))
        tmp = c[5]
        self.assertEqual(c[6:], L(1) + bytes([0xF8, 0xCF, tmp, 61, 0xF8, 0xD2, 60, 61, 0x01]))

    def test_sans_effet(self):
        """boutons, animation, mot-clé -> registre à 0 ; trajet de caméra -> 4e registre = 1 ; particle2, statistiques retirés."""
        g = GC().label(0).raw(0xF8, 0xDE, 1, 2, 0xF8, 0xED, 3, 4, 0x4A, 0, 0x48, 250, 0x4E, b"x\0", 0xF9, 0x40,
                              0x49, L(5), 0x49, L(0), 0x49, L(0), 0x49, L(0), 0x4A, 15, 0x4B, W(1), 0xF8, 0xF2,
                              0x48, 1, 0x49, L(2), 0x49, L(0), 0xF8, 0xF3, 0xF9, 0x3F, 0x01).label(1).raw(0x01)
        t = translate(g)
        self.assertEqual(bytes(t.code)[:24], bytes([0x09, 2]) + L(0) + bytes([0x09, 4]) + L(0) + bytes([0x09, 0]) + L(0)
                         + bytes([0x09, 18]) + L(1))
        self.assertEqual(t.report["retirés"], {"particle2": 1, "enable_keyword_detect": 1})

    def test_camera_flottante(self):
        """fleti_fixed_camera sur des registres flottants (phase 320 seulement) -> F8D4 base, masque ; fleti -> bits."""
        g = GC().label(0).raw(0xF9, 0x04, 61, F(-1975.0), 0xF9, 0x0A, 61, 62, 0x4A, 61, 0xF8, 0xD6, 0x01)
        c = bytes(translate(g).code)
        self.assertEqual(c, bytes([0x09, 61]) + L(FB(-1975.0)) + bytes([0xF8, 0xC9, 61, 62, 0xF8, 0xD4, 61, 0b11, 0x01]))

    def test_registre_a_l_execution(self):
        """pl_add_meseta, joueur et somme dans des registres inconnus à la traduction -> F8D5 j, n."""
        g = GC().label(0).raw(0x27, 9, L(2), 0x48, 1, 0x48, 2, 0xB0, 0x01)
        c = bytes(translate(g).code)
        self.assertEqual(c[7:], bytes([0xF8, 0xD5, 1, 2, 0x01]))

    def test_tour(self):
        self.assertEqual(q().GC_AREAS[(0x23, 0)], (0x12, 17))

    def test_manifeste(self):
        man = json.loads((REPO / "ext" / "quest320" / "ext.json").read_text())
        hooks = {h["at"]: h.get("value", h.get("target")) for h in man["hooks"]}
        ops = [op for op in q().NEW_OPS if op >= 0xF8C5]
        self.assertEqual(ops, list(range(0xF8C5, 0xF8D7)))
        for op in ops:
            _n, _f, han, dec = q().NEW_OPS[op]
            a = 0x8C3235C8 + 8 * (0x100 + (op & 0xFF))
            self.assertEqual((hooks[f"{a:08X}"], hooks[f"{a + 4:08X}"]), (f"{dec:08X}", han))
        self.assertEqual(len(hooks), 36)


@unittest.skipUnless((QUESTS / "events" / "q216-gc-e.bin").exists() and ROM.exists(), "quêtes newserv ou image absentes")
class Quetes(unittest.TestCase):
    def setUp(self):
        self.f = tool("zone144").op_formats(ROM.read_bytes())

    def test_q201_inchangee(self):
        t = q().translate(q().gc_quest((QUESTS / "events" / "q201-gc-e.bin").read_bytes()), self.f)
        self.assertEqual(digest(t), Q201)

    def test_trois_quetes(self):
        """Relues sans opcode inconnu ; blocs de données ; opcodes du GC seul tous traduits."""
        for path, data in (("events/q216", 9), ("events/q239", 2), ("vr/q494", 2)):
            t = q().translate(q().gc_quest((QUESTS / f"{path}-gc-e.bin").read_bytes()), self.f)
            self.assertGreater(q().check(bytes(t.code), t.labels, self.f, t.data), 2000, path)
            self.assertEqual(len(t.data), data, path)


PLAYER = 0x8C021EF8
COUNT = 0x8C16A950
P = 0x8C400000


@needs_qemu
@needs_build
class Gestionnaires(unittest.TestCase):
    def setUp(self):
        self.img, self.seg, self.sym, _h = build(REPO / "ext" / "quest320" / "ext.json")

    def f(self, n):
        return self.sym["ext320_op_" + n]

    def run_(self, s, player=P):
        return Machine(self.img, {PLAYER: (player, False), COUNT: (7, False)}, self.seg).run(s)

    def test_calcul_pile(self):
        s = Script().w32(REGSP, REGS).fill(REGS, 0, 0x400)
        s.w32(REGS + 4 * 5, 23).call(self.f("modi"), 5, 7, keep=False)                      # r5 = 2
        s.w32(REGS + 4 * 10, 1).w32(REGS + 4 * 11, 2).w32(REGS + 4 * 12, 3)
        s.call(self.f("pushm"), 10, 3, keep=False).fill(REGS + 40, 0, 12).call(self.f("popm"), 10, 3, keep=False)
        s.w32(REGS + 4 * 20, 3).call(self.f("itof"), 21, 20, keep=False)                     # r21 = 3.0
        s.data(REGS + 4 * 22, F(1.5)).call(self.f("fmul"), 21, 22, keep=False)               # 4.5
        s.call(self.f("fsub"), 21, 22, keep=False).call(self.f("fdiv"), 21, 22, keep=False)  # 2.0
        s.dump(REGS, 0x400)
        r = self.run_(s)[0]
        self.assertEqual(struct.unpack_from("<i", r, 4 * 5)[0], 2)
        self.assertEqual(struct.unpack_from("<3i", r, 4 * 10), (1, 2, 3))
        self.assertAlmostEqual(struct.unpack_from("<f", r, 4 * 21)[0], 2.0, places=5)

    def test_joueur(self):
        s = Script().w32(REGSP, REGS).fill(REGS, 0, 0x400).fill(P, 0, 0xC80)
        s.data(P + 0x198, struct.pack("<hh", 500, 80)).data(P + 0x330, struct.pack("<hh", 120, 40))
        s.w32(P + 0xC18, 49).w8(P + 0x814, 3).data(P + 0x3C, F(10.0) + F(0.0) + F(20.0))
        s.call(self.f("level"), 0, 30, keep=False).call(self.f("section"), 0, 31, keep=False)
        s.call(self.f("hp_tp"), 0, 32, keep=False)
        s.call(self.f("damage"), 0, 40, keep=False)                                          # R[40] = 0 : rien
        s.w32(REGS + 4 * 41, 1000).call(self.f("damage"), 0, 41, keep=False).dump(P + 0x330, 2)   # PV 0
        s.call(self.f("restore_hp"), 0, keep=False).dump(P + 0x330, 2)                       # PV 500
        s.w32(REGS + 4 * 50, 12).w32(REGS + 4 * 51, 18).w32(REGS + 4 * 52, 5).call(self.f("detect"), 50, 60, keep=False)
        s.w32(REGS + 4 * 70, 1).call(self.f("invincible"), 0, 70, keep=False).dump(P + 0x5C8, 4)
        s.call(self.f("item_count"), 0, 80, keep=False).dump(REGS, 0x400)
        hp0, hp1, inv, r = self.run_(s)
        self.assertEqual(struct.unpack("<h", hp0)[0], 0)
        self.assertEqual(struct.unpack("<h", hp1)[0], 500)
        self.assertEqual(inv, 0x3FFFFFFF)
        self.assertEqual(struct.unpack_from("<6i", r, 4 * 30), (50, 3, 500, 120, 80, 40))
        self.assertEqual(struct.unpack_from("<4i", r, 4 * 60), (1, 1, 1, 1))              # même joueur pour 0..3
        self.assertEqual(struct.unpack_from("<i", r, 4 * 80)[0], 7)

    def test_sans_joueur(self):
        s = Script().w32(REGSP, REGS).fill(REGS, 0, 0x400).call(self.f("level"), 0, 30, keep=False)
        s.call(self.f("hp_tp"), 0, 32, keep=False).call(self.f("detect"), 50, 60, keep=False).dump(REGS, 0x400)
        r = self.run_(s, 0)[0]
        self.assertEqual(struct.unpack_from("<5i", r, 4 * 30), (-1, 0, -1, -1, -1))
        self.assertEqual(struct.unpack_from("<4i", r, 4 * 60), (0, 0, 0, 0))


if __name__ == "__main__":
    unittest.main()
