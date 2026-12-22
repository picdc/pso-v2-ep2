"""Phase 353 (docs/dc/463-gel-choc.md) : règles 15 (gel) et 30 (choc). receive_attack du jeu, sous qemu-sh4."""
import json
import unittest

from common import REPO
from test_code_machine import USER, Script, needs_build
from test_regles25x import Base
from test_regles28x import machine
from test_regles350 import DIFF, ONLINE, bits

BLOC = 0x8C2B7D40
SEQ, NEXT, SEND = 0x8C01C25C, 0x8C038194, 0x8C02F374
FEATURES = 0x8C2EE530
A, T, STATS, VT, CODE = (USER + 0x1000 * k for k in range(1, 6))
FREEZE, SHOCK = 0x20, 4


class Forme(Base):
    def test_fonctions(self):
        """receive_attack n'est ni recompilée ni détournée : les deux mots du lot R2 restent lus."""
        man = json.loads((REPO / "ext/regles353/core.json").read_text(encoding="utf-8"))
        self.assertEqual([(h["kind"], h["at"]) for h in man["hooks"]],
                         [("word", "8C048540"), ("word", "8C048728"), ("detour", "8C046F74")])
        self.assertEqual([f["orig"] for f in man["proof_functions"]], ["8C046F74"])


@needs_build
class Etats(unittest.TestCase):
    def hit(self, kind, draw, on=1, online=0, resist=0, source=0x1000, target=0, attr=1, diff=0, flags=0):
        """Une attaque de glace (2) ou de foudre (3), puissance 0. Rend (drapeaux d'état, images)."""
        m, sym = machine("regles353", {SEQ: (1, False), NEXT: (int(draw * 65536) << 16, False), ONLINE: (online, False)})
        s = Script()
        for x in (A, T):
            s.fill(x, 0, 0x900)
        s.fill(STATS, 0, 0x60).w32(CODE, 0x0009000B)             # rts, nop
        for k in range(0, 0x180, 4):
            s.w32(VT + k, CODE)
        s.w32(VT + 0xEC, 0x8C046DC8).w32(VT + 0xF0, 0x8C046F74)  # places 59 et 60 : fonctions du jeu
        s.w8(BLOC + 15, on).w8(BLOC + 30, on).w32(FEATURES, 0).w32(DIFF, diff)
        for x, ident in ((A, source), (T, target)):
            s.w32(x + 0x18, VT).w32(x + 0x20, ident).w32(x + 0x184, STATS)
        s.w32(T + 0x34, 0x2000000 | flags).w32(T + 0x2BC, attr).w32(T + 0x198, 5000).w32(T + 0x330, 5000)
        s.w32(T + 0x1CC, (resist if kind == 3 else 0) | (resist if kind == 2 else 0) << 16)      # ETH, EIC
        # receive_attack(a, sphère, {type, puissance} sur la pile)
        code = [0x4F22, 0xD106, 0x2F16, 0xD104, 0x2F16, 0xD005, 0x400B, 0x0009, 0x7F08, 0x4F26, 0x000B, 0x0009]
        for k in range(0, len(code), 2):
            s.w32(CODE + 0x20 + 2 * k, code[k] | code[k + 1] << 16)
        s.w32(CODE + 0x38, kind).w32(CODE + 0x3C, bits(0.0)).w32(CODE + 0x40, 0x8C047E80)
        r = m.run(s.call(CODE + 0x20, T, A, 0, keep=False).dump(T + 0x34, 4).dump(T + 0x2C0 + 0xC + 8, 4))
        return r[0] & 0x3C, r[1]

    def test_gel(self):
        self.assertEqual(self.hit(2, 0.74), (FREEZE, 150))
        self.assertEqual(self.hit(2, 0.76)[0], 0)
        self.assertEqual(self.hit(2, 0.44, resist=30), (FREEZE, 150))
        self.assertEqual(self.hit(2, 0.46, resist=30)[0], 0)
        self.assertEqual(self.hit(2, 0.0, resist=80)[0], 0)       # jamais, au-delà de 75
        self.assertEqual(self.hit(2, 0.74, diff=3)[0], FREEZE)    # pas de plafond en Ultimate
        for kw in ({"on": 0}, {"online": 1}, {"source": 1}, {"source": 0x4000}, {"target": 0x1001}):
            self.assertEqual(self.hit(2, 0.13, **kw)[0], 0)       # Ver.2 : 12,5 %
            self.assertEqual(self.hit(2, 0.12, **kw)[0], FREEZE)

    def test_choc(self):
        for attr in (1, 4):                                       # humain, androïde
            self.assertEqual(self.hit(3, 0.74, attr=attr), (SHOCK, 300))
            self.assertEqual(self.hit(3, 0.76, attr=attr)[0], 0)
        self.assertEqual(self.hit(3, 0.44, resist=30)[0], SHOCK)
        self.assertEqual(self.hit(3, 0.46, resist=30)[0], 0)
        for kw in ({"on": 0}, {"online": 1}):
            self.assertEqual(self.hit(3, 0.06, attr=4, **kw), (SHOCK, 210))
            self.assertEqual(self.hit(3, 0.07, attr=4, **kw)[0], 0)
            self.assertEqual(self.hit(3, 0.0, attr=1, **kw)[0], 0)
        self.assertEqual(self.hit(3, 0.06, source=1, target=0x1001, attr=4), (SHOCK, 300))       # monstre : Ver.2, sauf la durée
        self.assertEqual(self.hit(3, 0.07, source=1, target=0x1001, attr=4)[0], 0)
        self.assertEqual(self.hit(3, 0.0, source=1, target=0x1001, attr=1)[0], 0)
        self.assertEqual(self.hit(3, 0.0, source=1, target=0x1001, attr=4, flags=0x1000000)[0], 0)


if __name__ == "__main__":
    unittest.main()
