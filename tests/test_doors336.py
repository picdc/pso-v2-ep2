"""Phase 336 (docs/dc/496-portes-fonds-marins.md) : portes des Fonds marins."""
import collections
import re
import struct
import sys
import unittest

from common import REPO, tool
from test_code_machine import USER, Script, needs_build

sys.path.insert(0, str(REPO / "tools"))
from convert import bml, gsl, pvr  # noqa: E402

SRC = REPO / "ext" / "doors336" / "doors336.cpp"
GC = REPO / "disc" / "extract" / "files"
THICK, THIN = 0x221, 0x222


def bits(x):
    return struct.unpack("<I", struct.pack("<f", x))[0]


def lamps():
    m = re.search(r"ext336_lamps\[2\]\[2 \* LAMPS\] = \{ \{ ([^}]+) \}, \{ ([^}]+) \} \};", SRC.read_text(encoding="utf-8"))
    return [[int(x) for x in m[k].split(",")] for k in (1, 2)]


def nodes(nj):
    """[ensemble des textures] par nœud, fils avant frère."""
    d = nj[nj.index(b"NJCM") + 8:]
    u = lambda a: struct.unpack_from("<I", d, a)[0]                          # noqa: E731
    out = []

    def walk(o):
        while True:
            tex, m, tris = set(), u(o + 4), 0
            if m:
                p = u(m + 4)
                while d[p] != 0xFF:
                    if d[p] < 8:
                        p += 2
                    elif d[p] < 16:
                        tex.add(struct.unpack_from("<H", d, p + 2)[0] & 0x1FFF)
                        p += 4
                    else:
                        if d[p] >= 0x40:
                            q, count = p + 6, struct.unpack_from("<H", d, p + 4)[0]
                            for _ in range(count):
                                n = abs(struct.unpack_from("<h", d, q)[0])
                                tris += n - 2
                                q += 2 + 6 * n
                        p += 4 + 2 * struct.unpack_from("<H", d, p + 2)[0]
            out.append((tex, struct.unpack_from("<3f3i", d, o + 8), bool(m and u(o) & 8), tris))
            if u(o + 0x2C):
                walk(u(o + 0x2C))
            o = u(o + 0x30)
            if not o:
                return
    walk(0)
    return out


@unittest.skipUnless((GC / "gsl_seabed01.gsl").exists(), "fichiers GC absents")
class Fichiers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = tool("doors336")
        cls.files = cls.tool.files(GC, None, lambda *_: None)

    def test_modeles(self):
        """Lampes aux rangs lus par le code, seules sur la texture de lampe, sans déplacement ; aucune texture hors de la liste."""
        for name, rows in zip(("zone336_atui.bml", "zone336_usui.bml"), lamps()):
            arc = bml.read(self.files[name], False)
            got = nodes(arc.entries[0].payload())
            tops = [k for k, (t, *_r) in enumerate(got) if k and not t]       # racines des deux arbres d'une face
            self.assertEqual(len(tops), 4, name)
            got, front, back = got[:tops[0]], got[tops[0] + 1:tops[1]], got[tops[1] + 1:tops[2]]
            self.assertTrue(front and back)
            self.assertFalse(any(self.tool.LAMP in t for t, *_r in front + back))
            self.assertFalse(any(hidden for _t, _p, hidden, _n in got + front + back), name)
            whole = sum(n for *_r, n in got) - 2 * len(rows)
            for side in (front, back):                    # une face : 40 à 55 % des triangles du modèle entier
                self.assertTrue(0.4 < sum(n for *_r, n in side) / whole < 0.55, (name, whole))
            self.assertLessEqual(len(got), int(re.search(r"#define NODES (\d+)", SRC.read_text(encoding="utf-8"))[1]))
            self.assertEqual(sorted(rows), [k for k, (t, *_r) in enumerate(got) if t == {self.tool.LAMP}], name)
            self.assertLessEqual(set().union(*(t for t, *_r in got)), set(range(6)))
            for k in range(len(got)):
                self.assertFalse(any(got[k][1]), (name, k))

    def test_recouture(self):
        """Bandes recousues : mêmes triangles, même sens, moins de sommets."""
        t = [tuple((k, k * 7, k * 11) for k in f) for f in
             ((0, 1, 2), (2, 1, 3), (2, 3, 4), (4, 3, 5), (9, 8, 7), (6, 0, 2))]
        s = self.tool.restrip(t)
        chunk = b"\x41\0\0\0" + struct.pack("<H", len(s)) + b"".join(
            struct.pack("<h", len(x)) + b"".join(struct.pack("<3H", *v) for v in x) for x in s)

        def turn(f):
            return min(f[k:] + f[:k] for k in range(3))
        self.assertEqual(sorted(map(turn, self.tool.triangles(chunk, lambda i: i))), sorted(map(turn, t)))
        self.assertLess(sum(map(len, s)), 3 * len(t) - 5)

    def test_faces(self):
        """Chaque face a exactement les triangles du modèle entier de son côté (position, couleur, texture)."""
        for name in ("zone336_atui.bml", "zone336_usui.bml"):
            d = bml.read(self.files[name], False).entries[0].payload()
            d = d[d.index(b"NJCM") + 8:]
            u = lambda a: struct.unpack_from("<I", d, a)[0]                  # noqa: E731, B023

            def tris(o, brothers):
                out = []
                while o is not None:
                    m = u(o + 4)                         # noqa: B023
                    if m:
                        v, tex = u(m), None              # noqa: B023
                        for t, b in self.tool.polygons(d, u(m + 4)):         # noqa: B023
                            if 8 <= t < 16:
                                tex = struct.unpack_from("<H", b, 2)[0] & 0x1FFF
                            elif t >= 0x40 and tex != self.tool.LAMP:
                                for f in self.tool.triangles(b, lambda i: i):
                                    f = tuple((d[v + 8 + 16 * i:v + 24 + 16 * i], a, c) for i, a, c in f)     # noqa: B023
                                    if len(set(f)) == 3:
                                        out.append((tex, min(f[k:] + f[:k] for k in range(3))))
                    if u(o + 0x2C):                      # noqa: B023
                        out += tris(u(o + 0x2C), True)   # noqa: B023
                    o = u(o + 0x30) if brothers and u(o + 0x30) else None    # noqa: B023
                return out
            whole, front = tris(0, False), u(0x30)
            for root, sign in ((front, 1), (u(front + 0x30), -1)):
                got = tris(root, False)
                zs = [[sign * struct.unpack_from("<f", w[0], 8)[0] for w in f] for _t, f in whole]
                want = [x for x, z in zip(whole, zs) if min(z) > -0.01]
                self.assertEqual(sorted(set(got)), sorted(set(want)), (name, sign))
                self.assertEqual(len(got), len(want))

    def test_de_loin(self):
        """Image de loin : même contour que la face, une bande, juste derrière les lampes, bonne texture ; deux sens opposés."""
        thin = bml.read(self.files["zone336_usui.bml"], False).entries[0].payload()
        hull = self.tool.outline(self.tool.front(thin)[0])
        self.assertEqual(len(hull), 8)
        for k, name in enumerate(("zone336_atui.bml", "zone336_usui.bml")):
            x = bml.read(self.files[name], False).entries[0].payload()
            faces, lamp = self.tool.front(x)
            for sign in (1, -1):
                verts, polys = self.tool.card(x, hull, self.tool.CARD + k, sign)
                chunks = self.tool.polygons(polys, 0)
                self.assertEqual(struct.unpack_from("<H", chunks[0][1], 2)[0] & 0x1FFF, self.tool.CARD + k)
                tris = self.tool.triangles(chunks[2][1], lambda i: i)
                self.assertEqual(len(tris), 6)
                p = [struct.unpack_from("<3f", verts, 8 + 16 * i) for i in range(8)]
                self.assertTrue(all(abs(v[2] - sign * (lamp - self.tool.CARD_BACK)) < 1e-3 for v in p))

                def area(a, b, c):
                    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
                signs = {area(*(p[v[0]] for v in f)) * sign > 0 for f in tris}
                real = sum(area(*(q[0] for q in f)) for _t, _a, f in faces) > 0
                self.assertEqual(signs, {real}, (name, sign))           # même sens que l'ensemble de la vraie face

    def test_textures(self):
        src = SRC.read_text(encoding="utf-8")
        self.assertEqual(int(re.search(r"#define TEX_LIT (\d+)", src)[1]), self.tool.LIT)
        self.assertEqual(int(re.search(r"#define SE_DOOR (0x\w+)", src)[1], 16), 0x40000 | self.tool.SE_DC)
        for n in ("zone336_haut.pvm", "zone336_bas.pvm"):
            t = pvr.read_pvm(self.files[n]).textures()
            self.assertEqual(len(t), self.tool.TEXTURES)
            self.assertNotEqual(t[self.tool.LAMP], t[self.tool.LIT])


@unittest.skipUnless((GC / "gsl_set_object.gsl").exists(), "fichiers GC absents")
class Genre(unittest.TestCase):
    @needs_build
    def test_genre(self):
        """Toutes les portes du GC : le genre retrouvé par la distance est le bon, dans les quatre orientations d'une salle."""
        import test_code_machine as tcm
        seen = collections.defaultdict(set)
        for e in gsl.read((GC / "gsl_set_object.gsl").read_bytes()):
            if "seabed" in e.name and e.name.endswith("o.dat"):
                d = e.payload()
                for i in range(0, len(d) - 0x43, 0x44):
                    t, = struct.unpack_from("<H", d, i)
                    if t in (THICK, THIN):
                        x, _y, z = struct.unpack_from("<3f", d, i + 0x10)
                        for a, b in ((x, z), (z, -x), (-x, -z), (-z, x)):
                            seen[a, b].add(t)
        self.assertTrue(all(len(v) == 1 for v in seen.values()))
        self.assertGreater(len(seen), 30)
        ex = tcm.extension("doors336")
        fn = next(v for k, v in ex["sym"].items() if k.lstrip("_") == "ext336_test_thin")
        s = Script()
        for a, b in seen:
            s.w32(USER + 0x1000, bits(a)).w32(USER + 0x1004, bits(b)).call(fn, USER + 0x1000)
        got = tcm.Machine(ex["exe"], {}, {ex["base"]: ex["payload"] + bytes(ex["bss"])}).run(s)
        got = [int.from_bytes(x, "little") if isinstance(x, bytes) else x for x in got]
        self.assertEqual(got, [int(v == {THIN}) for v in seen.values()])


if __name__ == "__main__":
    unittest.main()
