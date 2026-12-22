"""Phase 309 : grands objets fixes découpés, bande trop grosse refusée avant l'écriture (docs/dc/429-nappe-jungle-est.md)."""
import collections
import functools
import struct
import unittest

from common import REPO, needs, tool
from test_code_machine import LOG, USER, Machine, Script, extension, ext_image, log_entries, needs_build, needs_qemu
from test_tampon308 import AREA, END, N_REL, SPARE, SCENE_SPARE, START, VBUF, setup, word

SCENE = REPO / "disc" / "extract" / "files" / "Scene"
EAST = SCENE / "map_jungle03_00n.rel"
DIRECT = 0x8C0319FC                                     # scene_draw_direct_objects(scène, salle, …)
BUDGET = 0xE0000


def plist(*bands):
    """Liste de polygones : matériau, puis une bande de n points par (type, translucide, n)."""
    w = [0x0011, 2, 0, 0, 0x0008, 0]
    for kind, alpha, n in bands:
        k = 3 if kind in (0x41, 0x42) else 1
        w += [kind | (0x800 if alpha else 0), 2 + k * n, 1, n] + [0] * (k * n)
    w.append(0xFF)
    return struct.pack(f"<{len(w) + len(w) % 2}H", *w, *([0] * (len(w) % 2)))


@needs_qemu
@needs_build
class Refus(unittest.TestCase):
    def fits(self, used, *lists):
        """Un objet par liste : le premier est la racine, les autres sont ses enfants. Rend la réponse et le pointeur."""
        sym = {k.lstrip("_"): v for k, v in extension("zone161")["sym"].items()}
        img, extra = ext_image("zone161")
        s, v, at = setup(Script()), USER + 0x100, USER + 0x1000
        s.w32(v + 8, START + used | 0xA0000000).w32(N_REL, 0).call(word(0x8C031788), 0, keep=False)
        s.w32(sym["ext308_limit"], (END - SCENE_SPARE) & 0x3FFFFFF)
        for i, (kind, alpha, n) in enumerate(lists):            # liste courte : seuls les en-têtes sont lus
            o, m = at + 0x100 * i, at + 0x100 * i + 0x40
            s.w32(o + 4, m).w32(o + 0x2C, 0).w32(o + 0x30, 0).w32(m, 0).w32(m + 4, at + 0x4000 * (i + 1))
            if i:
                s.w32((at if i == 1 else o - 0x100) + (0x2C if i == 1 else 0x30), o)
            k = 3 if kind in (0x41, 0x42) else 1
            p = at + 0x4000 * (i + 1)
            s.w32(p, kind | (0x800 if alpha else 0) | (2 + k * n) << 16).w32(p + 4, 1)
            s.w32((p + 4 + 2 * (2 + k * n)) & ~3, 0x00FF00FF)
        s.call(sym["ext309_fits"], at).dump(v + 8, 4)
        r = Machine(img, {}, extra).run(s)
        self.assertEqual(r[1], START + used | 0xA0000000)       # rien d'écrit
        return r[0]

    def test_bande_trop_grosse(self):
        room = END - START
        size = lambda n: 32 + 32 * n                            # noqa: E731
        top = END - SCENE_SPARE - START                         # pointeur le plus haut pendant le décor
        most = (SCENE_SPARE - 32) // 32
        self.assertEqual(self.fits(0, (0x41, True, 100)), 1)
        self.assertEqual(self.fits(top, (0x40, True, most)), 1)                 # la réserve entière, juste
        self.assertEqual(self.fits(top, (0x40, True, most + 1)), 0)             # au-dessus de 0x24000 : refusée
        self.assertEqual(self.fits(top, (0x40, False, most + 1)), 1)            # opaque : pas dans cette liste
        self.assertGreater(size(9000), SCENE_SPARE)
        self.assertEqual(self.fits(0, (0x41, True, 9000)), 1)                   # grosse, mais la liste est vide
        self.assertEqual(self.fits(room - size(9000) + 32, (0x41, True, 9000)), 0)
        self.assertEqual(self.fits(top, (0x41, True, 10), (0x41, True, 9000)), 0)    # dans un enfant
        self.assertLess(SPARE, SCENE_SPARE)


@needs_qemu
@needs_build
class Ordre(unittest.TestCase):
    def rooms(self, area, rows):
        """Ordre des salles dessinées et drapeaux après ; rows : (position, rayon, drapeaux)."""
        img, extra = ext_image("zone161")
        m = Machine(img, {AREA: (area, False), DIRECT: (0, False)}, extra)
        nrel, secs = USER + 0x1000, USER + 0x1100
        s = setup(Script()).call(0x8C391484, USER + 0x8000, 0x10, 0, keep=False)       # njInitMatrix : l'identité
        s.w32(N_REL, nrel).w32(nrel, len(rows)).w32(nrel + 8, secs).w32(nrel + 12, 0)
        for i, (pos, r, fl) in enumerate(rows):
            for k in range(0, 0x3C, 4):
                s.w32(secs + 0x3C * i + k, 0)
            for k, x in enumerate((*pos, 0, 0, 0, r)):
                s.w32(secs + 0x3C * i + 4 + 4 * k, struct.unpack("<I", struct.pack("<f", x))[0] if x else 0)
            s.w32(secs + 0x3C * i + 0x38, fl)
        s.clear_log().call(word(0x8C031788), 0, keep=False).dump(LOG, 4096)
        for i in range(len(rows)):
            s.dump(secs + 0x3C * i + 0x38, 4)
        out = m.run(s)
        self.assertEqual(out[1:], [r[2] for r in rows])
        return [(e[2] - secs) // 0x3C for e in log_entries(out[0]) if e[0] == 1]

    def test_plus_proche_d_abord(self):
        rows = [((0, 0, 800), 100.0, 0x1000), ((300, 0, 0), 400.0, 0x1000), ((10, 0, 20), 100.0, 0), ((0, 5, 90), 300.0, 0x1000),
                ((0, 0, -700), 350.0, 0x1001)]
        self.assertEqual(self.rooms(0x12, rows), [3, 1, 4, 0])          # la salle 2 n'est pas visible
        self.assertEqual(self.rooms(0x11, rows), [0, 1, 3, 4])          # zones d'origine : ordre du jeu
        self.assertEqual(self.rooms(0x12, []), [])
        many = [((0, 0, 1000 - 10 * i), 100.0, 0x1000) for i in range(49)]
        self.assertEqual(self.rooms(0x12, many), list(range(49)))       # trop de salles visibles : ordre du jeu
        self.assertEqual(self.rooms(0x12, many[:48]), list(range(47, -1, -1)))


class Decoupe(unittest.TestCase):
    @functools.lru_cache(None)
    def maps(self):
        tool("zone168")
        from convert import cull, maps
        d = EAST.read_bytes()
        return cull, [maps.convert_nrel(d, opts=maps.Opts(direct_budget=BUDGET, split_big=s)) for s in (None, (1200, 400))]

    @needs(EAST)
    def test_plus_grande_bande(self):
        cull, (a, b) = self.maps()
        self.assertEqual(cull.biggest_band(a[0]), 0x1ED00)
        self.assertLess(cull.biggest_band(b[0]), 0x6000)
        self.assertEqual(a[1], b[1])                            # d.rel inchangé
        self.assertLess(cull.biggest_band(b[0]), cull.BAND_MAX)

    def triangles(self, d):
        """Triangles des objets fixes d'un seul nœud : positions dans la salle, à 1/100 près, sans ordre de départ."""
        words = {34: 3, 35: 4, 41: 6, 42: 7}
        root, = struct.unpack_from("<I", d, len(d) - 16)
        count, _v, secs = struct.unpack_from("<hxxfI", d, root)
        out = collections.Counter()
        for i in range(count):
            st, _a, _m, ns = struct.unpack_from("<4I", d, secs + 0x3C * i + 0x20)
            todo = [(struct.unpack_from("<I", d, st + 0x30 * k)[0], (0.0, 0.0, 0.0)) for k in range(ns)]
            while todo:
                o, base = todo.pop()
                if not o:
                    continue
                fl, model, *pos = struct.unpack_from("<2I3f", d, o)
                here = base if fl & 1 else tuple(x + y for x, y in zip(base, pos))
                child, sib = struct.unpack_from("<2I", d, o + 0x2C)
                todo += [(child, here), (sib, base)]
                if not model:
                    continue
                vl, pl = struct.unpack_from("<2I", d, model)
                if d[vl] == 0xFF:
                    continue
                head, cnt = struct.unpack_from("<2I", d, vl)
                w = words[head & 0xFF]
                pts = [tuple(x + y for x, y in zip(struct.unpack_from("<3f", d, vl + 8 + 4 * w * k), here)) for k in range(cnt >> 16)]
                while d[pl] != 0xFF:
                    h, = struct.unpack_from("<H", d, pl)
                    t = h & 0xFF
                    if t < 0x10:
                        pl += 2 if t < 8 else 4
                        continue
                    size, = struct.unpack_from("<H", d, pl + 2)
                    if t >= 0x40:
                        n, q, s = struct.unpack_from("<H", d, pl + 4)[0] & 0x3FFF, pl + 6, 3 if t > 0x40 else 1
                        for _ in range(n):
                            ln, = struct.unpack_from("<h", d, q)
                            ix = [struct.unpack_from("<H", d, q + 2 + 2 * s * j)[0] for j in range(abs(ln))]
                            q += 2 + 2 * s * abs(ln)
                            for j in range(len(ix) - 2):
                                tri = [tuple(round(x, 1) for x in pts[k]) for k in ix[j:j + 3]]
                                if (j & 1) ^ (ln < 0):
                                    tri[0], tri[1] = tri[1], tri[0]
                                k = tri.index(min(tri))
                                out[i, t, h & 0x800, *tri[k:], *tri[:k]] += 1
                    pl += 4 + 2 * size
        return out

    @needs(EAST)
    def test_memes_triangles(self):
        _cull, (a, b) = self.maps()
        x, y = self.triangles(a[0]), self.triangles(b[0])
        self.assertEqual(sum(x.values()), sum(y.values()))
        self.assertGreater(sum(x.values()), 10000)
        lost = sum((x - y).values())                            # arrondi du recentrage au dixième
        self.assertLess(lost, sum(x.values()) * 0.02)


if __name__ == "__main__":
    unittest.main()
