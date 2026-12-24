"""Phase 354 (docs/dc/464-budget-ta.md) : décor coupé à 800, brouillard court, distance de vue refusée au-delà."""
import json
import struct
import unittest

from common import REPO, tool
from test_code_machine import USER, Script, needs_build

AREA, VARIATION, POINT = 0x8C032B10, 0x8C45C908, 0x8C3CB1C0
flt = lambda v: struct.unpack("<I", struct.pack("<f", v))[0]            # noqa: E731


def cull():
    import sys
    sys.path.insert(0, str(REPO / "tools"))
    from convert import cull as c
    return c


class Distance(unittest.TestCase):
    def nrel(self, view):
        """n.rel réduit à sa racine."""
        return struct.pack("<hhf4I", 0, 0, view, 0, 0, 0, 0) + struct.pack("<4I", 0, 0, 0, 0)

    def test_refus(self):
        c = cull()
        c.check_view("MAP_JUNGLE04_00N.REL", self.nrel(800.0))
        for name, view in (("MAP_JUNGLE06_00N.REL", 801.0), ("MAP_JUNGLE05_00N.REL", 651.0), ("MAP_JUNGLE03_00N.REL", 521.0), ("MAP_JUNGLE05_00N.REL", 3000.0), ("MAP_SPACE01_00N.REL", 1201.0)):
            with self.assertRaises(SystemExit):
                c.check_view(name, self.nrel(view))
        c.check_view("MAP_SPACE01_00N.REL", self.nrel(1200.0))

    def test_chaine(self):
        """Chaque carte de l'image passe par le contrôle, et la conversion reçoit la même limite."""
        self.assertIn("tool.check_view(f.name, data)", (REPO / "tools/dc/zone169.py").read_text(encoding="utf-8"))
        c, z = cull(), tool("zone152")
        self.assertEqual({k and k.upper(): float(v) for k, v in z.VIEW_MAX.items()}, c.VIEW_LIMITS)


class Bandes(unittest.TestCase):
    def test_recouture(self):
        """Mêmes triangles, même sens ; triangles nuls retirés, sommets de même valeur réunis."""
        import collections
        import random
        import sys
        sys.path.insert(0, str(REPO / "tools"))
        from convert import gj2nj
        rnd = random.Random(354)

        def tris(strips):
            out = collections.Counter()
            for x, neg in strips:
                for k in range(len(x) - 2):
                    t = x[k:k + 3] if (k % 2 == 0) != bool(neg) else [x[k + 1], x[k], x[k + 2]]
                    t = tuple(v[0] for v in t)              # valeur du sommet ; v[1] : son indice, sans importance
                    if len(set(t)) == 3:
                        i = t.index(min(t))
                        out[t[i:] + t[:i]] += 1
            return out
        for _ in range(20):
            grid = [((x, y), rnd.random()) for x in range(6) for y in range(6)]
            strips = []
            for x in range(5):
                row = [grid[6 * (x + q) + y] for y in range(6) for q in (0, 1)]
                strips.append((row, rnd.random() < 0.5))
                strips.append(([row[0], row[0], row[1], row[2]], False))
            new = [(s_, False) for s_ in gj2nj._restitch(strips, [], lambda v: v[0])]
            self.assertEqual(tris(new), tris(strips))


@needs_build
class Coupe(unittest.TestCase):
    def test_accroches(self):
        man = json.loads((REPO / "ext/zone354/core.json").read_text(encoding="utf-8"))
        self.assertEqual([h["at"] for h in man["hooks"]], ["8C031C98", "8C0319FC", "8C1219E4"])

    def run_(self, area, build):
        m, sym = machine_354({AREA: (area, False)})
        return m.run(build(Script(), sym))

    def test_salle(self):
        """Salle gardée tant que son bord est assez près ; hors de nos cartes à brouillard : centre, comme le jeu."""
        for area, var, dist, want in ((0x12, 4, 1200.0, 0), (0x12, 4, 1301.0, 1), (0x12, 8, 800.0, 1), (1, 4, 800.0, 1), (0x12, 8, 600.0, 0)):
            def build(s, sym, dist=dist, var=var):
                s.w32(VARIATION, var)
                call_floats(s, sym["ext354_begin"], 700.0)
                call_floats(s, sym["ext354_section_far"], dist * dist, 700.0 * 700.0, 600.0)
                return s.dump(OUT, 4)
            self.assertEqual(self.run_(area, build)[0], want, (area, var, dist))

    def test_brouillard(self):
        """Plein à la distance de vue de la carte ; les autres cartes de l'épisode 2 : entrée 47, sans densité, au lieu
        du pointeur lu après la table du jeu (18 entrées)."""
        z = tool("zone152")
        names = {0: "map_jungle04", 2: "map_jungle02", 3: "map_jungle01", 4: "map_jungle03", 5: "map_jungle05", 27: "map_jungle06"}
        for var in range(28):
            def build(s, sym, var=var):
                s.w32(VARIATION, var).w32(0x8C4E9128, ENTRIES).w32(0x8C4E928C, SLOT).w32(0x8C4E929C, 0).w32(SLOT + 0x40, 57)
                s.fill(ENTRIES + 57 * 64, 0, 64)
                return s.call(sym["ext354_fog_area"], 0x8C31D710).dump(ENTRIES + 57 * 64, 64).dump(SLOT + 0x40, 4)
            first, entry, active = self.run_(0x12, build)
            r = [first, *struct.unpack("<16I", entry), active]
            if var in names or var == 1:
                far = struct.unpack("<f", struct.pack("<I", r[3]))[0]
                self.assertEqual((r[0], r[1], r[-1]), (57, 1, 0xFFFFFFFF), var)
                self.assertEqual(far, z.VIEW_MAX.get(names.get(var, "map_jungle04"), z.VIEW_MAX[None]), var)
            else:
                self.assertEqual((r[0], r[-1]), (47, 57), var)
        self.assertEqual(self.run_(9, lambda s, sym: s.w32(VARIATION, 4).call(sym["ext354_fog_area"], 9))[0], 9)


ENTRIES, SLOT, CODE, OUT = USER + 0x1000, USER + 0x3000, USER + 0x4000, USER + 0x4100


def call_floats(s, fn, *v):
    """Appelle fn avec des flottants en fr4, fr5, fr6 ; r0 rendu en OUT."""
    v = list(v) + [0.0] * (3 - len(v))
    # sts.l pr,@-r15 ; mov r4,r1 ; fmov.s @r1+,fr4..fr6 ; mov.l FN,r0 ; jsr @r0 ; nop ; mov.l OUT,r1 ; mov.l r0,@r1 ; lds.l @r15+,pr ; rts ; nop
    code = [0x4F22, 0x6143, 0xF419, 0xF519, 0xF619, 0xD005, 0x400B, 0x0009, 0xD104, 0x2102, 0x4F26, 0x000B, 0x0009, 0x0009]
    at = CODE
    for k in range(0, len(code), 2):
        s.w32(at + 2 * k, code[k] | code[k + 1] << 16)
    s.w32(at + 0x20, fn).w32(at + 0x24, OUT)
    for k, x in enumerate(v):
        s.w32(at + 0x40 + 4 * k, flt(x))
    s.call(at, at + 0x40, keep=False)


def machine_354(stubs):
    import test_code_machine as tcm
    ex = tcm.extension("zone354")                         # ext.json : avec selftest354.cpp, à la place de cull169.cpp
    sym = {k.lstrip("_"): v for k, v in ex["sym"].items()}
    return tcm.Machine(ex["exe"], stubs, {ex["base"]: ex["payload"] + bytes(ex["bss"])}), sym


class Accord(unittest.TestCase):
    def test_distances(self):
        """Phase 340 : la conversion, le contrôle de l'image et le brouillard ont les mêmes distances, et les clés croissent."""
        import re
        limits, view = tool("zone249").zone154.zone152.VIEW_MAX, cull().VIEW_LIMITS
        self.assertEqual({k and k.upper(): float(v) for k, v in limits.items()}, view)
        src = (REPO / "ext" / "zone354" / "coupe354.cpp").read_text(encoding="utf-8")
        far = [float(x) for x in re.findall(r"([0-9.]+)f", re.search(r"ext354_far\[4\] = \{(.*?)\}", src).group(1))]
        self.assertEqual(far, [view[k] for k in (None, "MAP_JUNGLE02", "MAP_JUNGLE03", "MAP_JUNGLE05")])
        keys = [[int(x) for x in k.split(",")] for k in re.findall(r"\{ (\d+(?:, \d+){4}) \}", src)]
        self.assertEqual(len(keys), 4)
        for k in keys:
            self.assertEqual((sorted(set(k)), k[-1]), (k, 127))


if __name__ == "__main__":
    unittest.main()
