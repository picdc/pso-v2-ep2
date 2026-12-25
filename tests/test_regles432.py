"""Phase 432 (docs/dc/552-soins-gc.md) : règles GC 38 (Resta à MST / 2) et 40 (Anti selon son niveau). Vraies fonctions du jeu, qemu-sh4."""
import struct
import unittest

from common import REPO
from test_code_machine import USER, Script, needs_build
from test_regles25x import Base, man
from test_regles28x import machine, s16
from test_regles350 import ONLINE, bits

BLOC, WINDOW, SEQ = 0x8C2B7D40, 0x8C0DDEA8, 0x8C01C25C
HEAL, CLEAR = 0x8C047E80, 0x8C0470C8                     # TObjAction_receive_attack, TObjAction_clear_status_effects
V_RESTA, V_ANTI = 0x8C271700, 0x8C2712C8                 # tables virtuelles ; la cible touchée est en +0x20
POWER = 0x78                                             # puissance de la technique (TTecResta_on_hit_target)
TEC, O, T, STATS, VT, CODE = (USER + 0x1000 * k for k in range(1, 7))
POISON, PARA, SLOW, GEL, CHOC, CONF, JEL, ZAL = 0x0F, 0x10, 3, 2, 0x11, 0x12, 0x0B, 0x0C


class Forme(Base):
    def test_module(self):
        self.detours("regles432", [])
        self.assertEqual({h["at"]: h["expect"] for h in man("regles432")["hooks"]}, {"8C271720": "8C0B965C", "8C2712E8": "8C0ACA28"})
        rows = (REPO / "docs/dc/370-regles-gc.md").read_text(encoding="utf-8")
        for n in (38, 40):
            self.assertEqual(rows.count(f"\n| {n} |"), 1)


@needs_build
class Soins(unittest.TestCase):
    def scene(self, rule, on, level=0):
        """Lanceur O (MST 301), cible T ; les fonctions virtuelles sont muettes, sauf le coup reçu et le soin des états."""
        s = Script()
        for x in (TEC, O, T, STATS):
            s.fill(x, 0, 0x900)
        s.w32(CODE, 0x0009000B).w8(BLOC + rule, on)      # rts, nop
        for k in range(0, 0x180, 4):
            s.w32(VT + k, CODE)
        s.w32(VT + 0x6C, HEAL).w32(VT + 0xF4, CLEAR)
        for x, ident in ((O, 0), (T, 1)):
            s.w32(x + 0x18, VT).w32(x + 0x20, ident).w32(x + 0x184, STATS).w32(x + 0x308, 1)
        s.w32(STATS, 301 << 16)
        s.w32(TEC + 0x20, O).w32(TEC + 0xBC, level << 16 | level)
        return s

    def soin(self, on, online=0, mst=301):
        m, _sym = machine("regles432", {ONLINE: (online, False), WINDOW: (0, False), SEQ: (1, False)})
        s = self.scene(38, on).w32(STATS, (mst & 0xFFFF) << 16).w32(T + 0x198, 5000).w32(T + 0x2BC, 5000).w32(T + 0x330, 1000)
        s.w32(TEC + POWER, bits(100.0)).w32(CODE + 0x10, V_RESTA)
        r = m.run(s.call(m_word(V_RESTA + 0x20), TEC, T, keep=False).dump(T + 0x330, 4).dump(STATS, 4))
        return s16(r[0]) - 1000, s16(r[1] >> 16)

    def test_resta(self):
        """100 + MST / 2, tronqué ; la MST du lanceur revient. Règle coupée ou en ligne : 100 + MST."""
        self.assertEqual(self.soin(1), (250, 301))
        self.assertEqual(self.soin(0), (401, 301))
        self.assertEqual(self.soin(1, online=1), (401, 301))
        self.assertEqual(self.soin(1, mst=-40), (100, -40))

    def anti(self, on, level, types, online=0):
        """États après un Anti de ce niveau (à partir de 0) ; drapeaux (+0x34) et copie (+0x34C)."""
        m, _sym = machine("regles432", {ONLINE: (online, False), WINDOW: (0, False), SEQ: (1, False)})
        s = self.scene(40, on, level)
        flags = 0x40000
        for k, t in enumerate(types):
            s.w32(T + 0x2C0 + 12 * k, t).w32(T + 0x2C4 + 12 * k, bits(0.0)).w32(T + 0x2C8 + 12 * k, 300 if t else 0)
            flags |= (3, 0x14, 0, 0)[k] if t else 0
        s.w32(T + 0x34, flags).w32(T + 0x34C, flags & 0x3F)
        r = m.run(s.call(m_word(V_ANTI + 0x20), TEC, T, keep=False).dump(T + 0x2C0, 0x30).dump(T + 0x34, 4).dump(T + 0x34C, 4))
        w = struct.unpack("<12I", r[0])
        return [w[k] for k in range(0, 12, 3)], [w[k] for k in range(2, 12, 3)], r[1], r[2]

    def test_anti(self):
        """Chaque état part au niveau du GC, pas avant ; un état gardé l'est en entier."""
        for t, slot, need in ((POISON, 0, 0), (SLOW, 1, 1), (PARA, 0, 2), (CONF, 1, 3), (CHOC, 1, 4), (JEL, 2, 5), (ZAL, 3, 5), (GEL, 1, 6)):
            types = [t if k == slot else 0 for k in range(4)]
            for level in range(7):
                got = self.anti(1, level, types)
                bit = (3, 0x14, 0, 0)[slot]
                if level >= need:
                    self.assertEqual(got, ([0] * 4, [0] * 4, 0x40000, 0), (t, level))
                else:
                    self.assertEqual(got, (types, [300 if x else 0 for x in types], 0x40000 | bit, bit), (t, level))

    def test_anti_melange(self):
        """Poison, choc et Jellen, Anti de niveau 1 : seul le poison part."""
        self.assertEqual(self.anti(1, 0, [POISON, CHOC, JEL, 0]), ([0, CHOC, JEL, 0], [0, 300, 300, 0], 0x40014, 0x14))

    def test_anti_ver2(self):
        for args in ((0, 0), (1, 0)):
            self.assertEqual(self.anti(args[0], 0, [PARA, GEL, JEL, ZAL], online=args[0])[0], [0] * 4)


def m_word(a):
    from common import BASE
    from test_regles28x import ext
    return struct.unpack_from("<I", ext("regles432")[0], a - BASE)[0]


if __name__ == "__main__":
    unittest.main()
