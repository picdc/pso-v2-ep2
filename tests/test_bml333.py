"""Phase 333 (docs/dc/493-murs-olga-flow.md) : un BML où l'on joint des textures porte le drapeau que le jeu attend."""
import struct
import sys
import unittest

from common import REPO, tool

sys.path.insert(0, str(REPO / "tools"))
from convert import bml, prs  # noqa: E402


def game_read(d):
    """Lecture comme TBinModel_load_bml (8C03D954) : octet 9 -> alignement et blocs de textures."""
    n, tex = struct.unpack_from("<I", d, 4)[0], d[9] != 0
    al, off, out = 0x20 if tex else 0x800, (0x40 + 0x40 * n + 0x7FF) & ~0x7FF, []
    for k in range(n):
        size, _u, _dsize, tsize = struct.unpack_from("<4I", d, 0x60 + 0x40 * k)
        out.append(prs.decompress(d[off:off + size]))
        off = (off + size + al - 1) & -al
        if tex and tsize:
            off = (off + tsize + al - 1) & -al
    return out


class Drapeau(unittest.TestCase):
    def test_textures_jointes(self):
        parts = [bytes([k]) * (300 + 77 * k) for k in range(1, 5)]
        for flags in (b"P\0\0\0", b"P\1\0\0"):
            ents = [bml.BmlEntry(f"m{k}.nj", prs.compress(x), len(x)) for k, x in enumerate(parts)]
            ents[0].tex, ents[0].tex_dsize = prs.compress(b"t" * 5000), 5000
            d = bml.write(bml.BmlArchive(ents, flags))
            self.assertEqual(d[9], 1)
            self.assertEqual(game_read(d), parts)

    def test_sans_textures(self):
        """Sans texture, rien ne change."""
        x = b"abc" * 100
        d = bml.write(bml.BmlArchive([bml.BmlEntry("a.nj", prs.compress(x), len(x)), bml.BmlEntry("b.nj", prs.compress(x), len(x))], b"P\0\0\0"))
        self.assertEqual((d[9], game_read(d)), (0, [x, x]))


GC = REPO / "disc" / "extract" / "files" / "boss06_tube_dat.bml"


@unittest.skipUnless(GC.exists(), "fichiers GC absents")
class Secteurs(unittest.TestCase):
    def test_murs(self):
        """Les morceaux ont les mêmes triangles que l'anneau, aucun déplacé, et des sphères qui n'entourent plus l'axe."""
        from convert import gj
        z = tool("zone193")
        for k, cut in z.SECTORS.items():
            root = gj.read(bml.read(GC.read_bytes()).entries[k].payload()).root
            tris = lambda md: sorted(tuple(sorted(tuple(sorted(v.items())) for v in t)) for me in md.opaque + md.trans
                                     for kind, vs in me.prims for t in gj.prim_triangles(kind, vs))
            parts = z.sectors(root, *cut)
            self.assertEqual(len(parts), cut[0] * cut[1])
            self.assertEqual(sorted(t for o in parts for t in tris(o.model)), tris(root.model))
            for o in parts:
                self.assertEqual(tuple(o.pos), (0.0, 0.0, 0.0))
                self.assertLess(o.model.radius, 430)


if __name__ == "__main__":
    unittest.main()
