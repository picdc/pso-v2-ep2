"""Phase 352 (docs/dc/462-regles-combat.md) : règles 10 à 14, combat. Vraies fonctions du jeu, détournées, sous qemu-sh4."""
import struct
import unittest

from common import REPO, tool
from test_code_machine import USER, Script, needs_build
from test_regles25x import Base, src
from test_regles28x import machine, s16
from test_regles350 import DIFF, ONLINE, bits

DOL = REPO / "disc" / "extract" / "files" / "PsoV3.dol"
BLOC = 0x8C2B7D40
SEQ, NEXT, AREA, VARIATION = 0x8C01C25C, 0x8C038194, 0x8C032B10, 0x8C45C908
A, T, STATS, ATK, RES, SPH, VT, CODE = (USER + 0x1000 * k for k in range(1, 9))
SITES = {"8C043D18": 10, "8C0477B8": 10, "8C045908": 12, "8C04686C": 13, "8C0FE010": 14}


class Forme(Base):
    def test_fonctions(self):
        self.detours("regles352", list(SITES))
        rows = (REPO / "docs/dc/370-regles-gc.md").read_text(encoding="utf-8").splitlines()
        for n in (10, 11, 12, 13, 14):
            row = [l for l in rows if l.startswith(f"| {n} |")]
            self.assertEqual(len(row), 1)
            self.assertIn("faite", row[0])
            for a in (a for a, r in SITES.items() if r == n):
                self.assertIn(a, row[0])
        self.assertEqual((REPO / "ext/regle236/regle236.cpp").read_text().count("regle(11)"), 1)
        self.assertIn("offline(regle(14))", src("regles352"))


@needs_build
class Combat(unittest.TestCase):
    def run_(self, script, online=0, draw=0, module="regles352", area=1):
        m, sym = machine(module, {SEQ: (1, False), NEXT: (draw << 16, False), ONLINE: (online, False), AREA: (area, False)})
        return m.run(script(sym) if callable(script) else script)

    def scene(self, s, rule, on, shifta=0.0, pct=0):
        """Attaquant : ATP propre 600, arme 400 (écart 0). Cible : 5 000 PV, sans défense, muette (0x2000000)."""
        for x in (A, T):
            s.fill(x, 0, 0x900)
        for x in (STATS, ATK, RES, SPH):
            s.fill(x, 0, 0x60)
        s.w8(BLOC + rule, on).w32(STATS, 600).w32(ATK, 400 | 400 << 16).w32(CODE, 0x0009000B)          # rts, nop
        for k in range(0, 0x180, 4):
            s.w32(VT + k, CODE)
        for x, ident in ((A, 1), (T, 0x1000)):
            s.w32(x + 0x18, VT).w32(x + 0x20, ident).w32(x + 0x184, STATS).w32(x + 0x33C, ATK).w32(x + 0x340, RES)
        s.w32(A + 0x2C0 + 0x18 + 4, bits(shifta)).w32(A + 0x2FC, 1 | pct << 8)
        s.w32(T + 0x34, 0x2000000).w32(T + 0xDC, SPH).w32(T + 0xE0, 1).w32(SPH + 0x18, 0x8000000)
        s.w32(T + 0x2BC, 1).w32(T + 0x198, 5000).w32(T + 0x330, 5000)
        return s

    def hit(self, on, online=0, **kw):
        s = self.scene(Script(), 10, on, **kw)
        s.call(0x8C043D18, A, 0, 0, 0, keep=False).dump(A + 0x1A8 + 2, 4)
        call_f(s, 0x8C0477B8, 1.0, T, A).dump(T + 0x330, 4)
        atp, hp = self.run_(s, online)
        return s16(atp), 5000 - s16(hp)

    def test_mise_en_place(self):
        """Sans Shifta ni bonus : même coup, règle active ou coupée."""
        self.assertEqual(self.hit(1), self.hit(0))
        self.assertEqual(self.hit(0)[0], 1000)

    def test_bonus_et_shifta(self):
        near = lambda got, want: self.assertAlmostEqual(got, want, delta=1)          # noqa: E731
        near(self.hit(0)[1], 200)                               # 1000 x 0,2
        near(self.hit(0, pct=50)[1], 300)                       # Ver.2 : 1000 x 1,5
        near(self.hit(1, pct=50)[1], 240)                       # GC : 600 + 400 x 1,5
        self.assertEqual(self.hit(0, shifta=0.5)[0], 1500)
        self.assertEqual(self.hit(1, shifta=0.5)[0], 1300)      # GC : 600 x 1,5 + 400
        self.assertEqual(self.hit(1, online=1, shifta=0.5, pct=50), self.hit(0, shifta=0.5, pct=50))

    def critique(self, on, diff, online=0, ident=1, module="regles352"):
        """Coup de 1000 d'ATP, chance 50, tirage 0,15 : 30 sur 200 (critique), 75 sur 500 (non). Rend (dégâts, coups critiques)."""
        from test_code_machine import LOG, log_entries
        CRIT, stubs = 0x8C0A00B0, {SEQ: (1, False), NEXT: (int(0.15 * 65536) << 16, False), ONLINE: (online, False), AREA: (1, False)}
        stubs.update({a: (0, False) for a in (CRIT, 0x8C0A0980, 0x8C05FF54, 0x8C0A7B4C)})
        m, _sym = machine(module, stubs)
        s = self.scene(Script(), 36, on).w32(DIFF, diff).w32(STATS + 0xC, 50)
        s.w32(A + 0x20, ident).w32(T + 0x34, 0).call(0x8C043D18, A, 0, 0, 0, keep=False)
        call_f(s, 0x8C0477B8, 1.0, T, A).dump(T + 0x330, 4).dump(LOG, 0x200)
        hp, log = m.run(s)
        return 5000 - s16(hp), sum(list(stubs)[e[0]] == CRIT for e in log_entries(log))

    def test_critique(self):
        """Règle 36 : un joueur tire sur 500 partout ; un monstre toujours sur 200 ; en ligne, le Ver.2."""
        for d in range(4):
            self.assertEqual(self.critique(1, d), (200, 0), d)
            self.assertEqual(self.critique(1, d, ident=0x1000), (300, 1), d)
            for args in ((0, d), (1, d, 1)):
                self.assertEqual(self.critique(*args), (200, 0) if d == 3 else (300, 1), args)

    def poison(self, on, hp, diff, online=0):
        s = self.scene(Script(), 12, on).w32(DIFF, diff).w32(T + 0x34, 0x2000001).w32(T + 0x330, hp).w32(T + 0x2C0 + 8, 44)
        for off in (0, 4, 8):
            s.w32(T + 0x2C0 + off, 44)
        return hp - s16(self.run_(s.call(0x8C045908, T, keep=False).dump(T + 0x330, 4), online)[0])

    def test_poison(self):
        for d, add in enumerate((0, 2, 5, 10)):
            self.assertEqual(self.poison(1, 1500, d), 10 + add)
            self.assertEqual(self.poison(0, 1500, d), 3)
            self.assertEqual(self.poison(1, 1500, d, online=1), 3)
        self.assertEqual(self.poison(1, 5, 3), 4)               # ne tue pas : reste 1 PV

    def test_distance(self):
        """Perte par unité : 1/300, Rangers aucune, monstres comme les autres ; Ver.2 : 1/500."""
        def loss(on, ident, flags, online=0):
            fn = "ext352_distance_loss"
            m, sym = machine("regles352", {ONLINE: (online, False)})
            s = self.scene(Script(), 13, on).w32(A + 0x20, ident).w32(A + 0x818, flags)
            # sts.l pr,@-r15 ; mov.l FN,r0 ; jsr @r0 ; nop ; mov.l OUT,r1 ; fmov.s fr0,@r1 ; lds.l @r15+,pr ; rts ; nop
            code = [0x4F22, 0xD004, 0x400B, 0x0009, 0xD103, 0xF10A, 0x4F26, 0x000B, 0x0009, 0x0009]
            for k in range(0, len(code), 2):
                s.w32(CODE + 0x20 + 2 * k, code[k] | code[k + 1] << 16)
            s.w32(CODE + 0x34, sym[fn]).w32(CODE + 0x38, CODE + 0x40)
            r = m.run(s.call(CODE + 0x20, A, keep=False).dump(CODE + 0x40, 4))[0]
            return struct.unpack("<f", struct.pack("<I", r))[0]
        self.assertAlmostEqual(loss(1, 1, 0x20), 1 / 300, 7)
        self.assertEqual(loss(1, 1, 0x40), 0.0)
        self.assertAlmostEqual(loss(1, 0x1000, 0x40), 1 / 300, 7)
        for args in ((0, 1, 0x40), (1, 1, 0x40, 1)):
            self.assertAlmostEqual(loss(*args), 0.002, 7)

    def trap(self, on, area, variation, level, online=0, diff=0):
        m, sym = machine("regles352", {ONLINE: (online, False), AREA: (area, False)})
        s = self.scene(Script(), 14, on).w32(VARIATION, variation).w32(STATS + 0x18, level).w32(DIFF, diff)
        r = m.run(call_f(s, sym["ext352_trap"], 1234.0, A).dump(CODE + 0x50, 4))[0]
        return struct.unpack("<f", struct.pack("<I", r))[0]

    def test_piege(self):
        for area, var, zone in ((1, 0, 1.0), (4, 0, 1.15), (7, 0, 1.3), (10, 0, 1.45), (11, 0, 0.0), (0x12, 0, 1.3), (0x12, 5, 1.3),
                                (0x12, 7, 0.0), (0x12, 10, 1.0), (0x12, 14, 1.15), (0x12, 17, 1.45), (0x12, 20, 1.45), (0x12, 27, 1.45)):
            for level in (0, 199):
                self.assertAlmostEqual(self.trap(1, area, var, level), 1400 * zone * (0.1 + 0.01 * level), delta=0.1)
        self.assertEqual(self.trap(0, 1, 0, 199), 1234.0)
        self.assertEqual(self.trap(1, 1, 0, 199, online=1), 1234.0)
        for on, online in ((1, 1), (0, 0)):                     # phase 369 : règle du Ver.2, facteur de l'épisode 2
            for var, zone in ((0, 1.3), (10, 1.0), (14, 1.15), (17, 1.45), (20, 1.45), (7, 0.0), (18, 0.0)):
                for d in range(4):
                    self.assertAlmostEqual(self.trap(on, 0x12, var, 199, online, d), 700 * zone * (1 + 2 * d), delta=0.1)

    @unittest.skipUnless(DOL.exists(), "disque GC absent")
    def test_piege_zones_gc(self):
        """Chaque variante de carte de l'épisode 2 prend le facteur de sa zone dans la table du GC (80441F90)."""
        d = DOL.read_bytes()
        h = struct.unpack(">54I", d[:0xD8])
        at = next(h[i] + 0x80441F90 - h[18 + i] for i in range(18) if h[36 + i] and h[18 + i] <= 0x80441F90 < h[18 + i] + h[36 + i])
        gc = struct.unpack_from(">36f", d, at)
        zones = {v: z for (z, _gv), (dz, v) in tool("quest216").GC_AREAS.items() if dz == 0x12}
        self.assertEqual(set(zones), set(range(max(zones) + 1)))
        for v, z in sorted(zones.items()):
            self.assertAlmostEqual(self.trap(1, 0x12, v, 100), 1400 * gc[z] * 1.1, delta=0.1, msg=f"variante {v}, zone {z:#x}")

    def test_jellen(self):
        """8C047288 et 8C0473EC : Jellen et Zalure, puissance 29 : -47,7 % (GC) ou -39 % (Ver.2)."""
        import test_code_machine as tcm
        ex = tcm.extension("regle236")
        sym = {k.lstrip("_"): v for k, v in ex["sym"].items()}
        for fn, slot, kind in (("ext236_apply_attack_status", 2, 11), ("ext236_apply_defense_status", 3, 12)):
            for on, want in ((1, -0.477), (0, -0.39)):
                m, _s = regle236(ONLINE)
                s = self.scene(Script(), 11, on).w8(BLOC, 1)
                got = m.run(call_attack(s, sym[fn], T, kind, 29.0).dump(T + 0x2C0 + 12 * slot + 4, 4))[0]
                self.assertAlmostEqual(struct.unpack("<f", struct.pack("<I", got))[0], want, 4)


def call_f(s, fn, fr4, *args):
    """Appelle fn avec un flottant en fr4 ; fr0 rendu en CODE + 0x50."""
    code = [0x4F22, 0xC706, 0xF408, 0xD006, 0x400B, 0x0009, 0xD105, 0xF10A, 0x4F26, 0x000B, 0x0009, 0x0009]
    for k in range(0, len(code), 2):
        s.w32(CODE + 0x20 + 2 * k, code[k] | code[k + 1] << 16)
    s.w32(CODE + 0x3C, bits(fr4)).w32(CODE + 0x40, fn).w32(CODE + 0x44, CODE + 0x50)
    return s.call(CODE + 0x20, *args, keep=False)


def regle236(online):
    import test_code_machine as tcm
    ex = tcm.extension("regle236")
    return tcm.Machine(ex["exe"], {online: (0, False)}, {ex["base"]: ex["payload"] + bytes(ex["bss"])}), None


def call_attack(s, fn, target, kind, power):
    """Attack est passé par valeur, sur la pile : deux mots poussés avant l'appel."""
    code = [0x4F22, 0xD106, 0x2F16, 0xD104, 0x2F16, 0xD005, 0x400B, 0x0009, 0x7F08, 0x4F26, 0x000B, 0x0009]
    for k in range(0, len(code), 2):
        s.w32(CODE + 0x20 + 2 * k, code[k] | code[k + 1] << 16)
    s.w32(CODE + 0x38, kind).w32(CODE + 0x3C, bits(power)).w32(CODE + 0x40, fn)
    return s.call(CODE + 0x20, target, keep=False)


if __name__ == "__main__":
    unittest.main()
