"""Phase 171, interface de combat GC : textures ajoutées, places des parties, plaque de Y, radar."""
import functools
import struct
import unittest

from common import CDI, REPO, needs
from test_code_machine import LOG, USER, Machine, Script, ext_image, extension, log_entries, mod, needs_build, needs_qemu

GC = REPO / "disc" / "extract" / "files"
STATUS, PALETTE, FLAG = 0x8C0E2B18, 0x8C1038E4, 0x8C209C3C
TRIANGLE, SPRITE = 0x8C39EB20, 0x8C38BA5C
W, PARTS, PART = USER, USER + 0x200, USER + 0x400


def part(i):
    return PART + 0x40 * i


def f32(v):
    return struct.unpack("<I", struct.pack("<f", v))[0]


@functools.lru_cache(None)
def machine(flag=0):
    img, seg = ext_image("ui171")
    return Machine(img, {a: (flag, False) for a in (STATUS, PALETTE, FLAG, TRIANGLE, SPRITE)}, seg)


def run(fn, s, flag=0):
    sym = {k.lstrip("_"): v for k, v in extension("ui171")["sym"].items()}
    return machine(flag).run(s.call(sym[fn], W, keep=False).dump(PART, 0x40 * 15).dump(LOG, 1024))


def window(n):
    s = Script().fill(W, 0, 0x800).clear_log().w32(W + 0x2C, n).w32(W + 0x30, PARTS)
    for i in range(n):
        s.w32(PARTS + 4 * i, part(i))
    return s


@needs_qemu
@needs_build
class Fenetres(unittest.TestCase):
    def test_valeurs_alignees_a_droite(self):
        s = window(15).w32(part(5) + 0x10, f32(40)).w32(part(10) + 0x10, f32(30))
        raw = run("ext171_status_run_task", s)[0]
        x = [struct.unpack_from("<f", raw, 0x40 * i + 8)[0] for i in range(15)]
        self.assertEqual(x[3:6], [158, 158, 210])
        self.assertEqual(x[8:11], [168, 168, 210])
        self.assertEqual([v for i, v in enumerate(x) if i not in (3, 4, 5, 8, 9, 10)], [0] * 9)

    def palette(self, ident, flag=0):
        s = window(8).w8(W + 0x68 + 3 * 4 + 1, ident).w32(part(6), 2)
        for i in (6, 7):
            s.w32(part(i) + 0x10, f32(91)).w32(part(i) + 0x14, f32(54))
        raw = run("ext171_palette_run_task", s, flag)[0]
        flags, = struct.unpack_from("<I", raw, 0x40 * 6)
        uv = [tuple(v * 256 for v in struct.unpack_from("<2f", raw, 0x40 * i + 0x1C)) for i in (6, 7)]
        tex, = struct.unpack_from("<I", raw, 0x40 * 6 + 0x34)
        return flags, tex, uv

    def test_plaque_de_y(self):
        for ident, want in ((0, (0, 110)), (8, (92, 110)), (7, (0, 165))):
            flags, tex, uv = self.palette(ident)
            self.assertEqual((flags & 2, tex, uv[0]), (0, 12, want), ident)

    def test_touche_l_ou_r(self):
        self.assertEqual(self.palette(0, 0)[2][1], (152, 0))
        self.assertEqual(self.palette(0, 1)[2][1], (152, 55))

    def test_radar_sans_boussole(self):
        # pas de liste de textures : les deux triangles du fond, aucun sprite
        m = machine()
        log = [m.stubs[e[0]][0] for e in log_entries(run("ext171_radar_frame", window(0))[1])]
        self.assertEqual(log, [TRIANGLE, TRIANGLE])
        s = window(0).w32(W + 0x16C + 0x18, 0x8C000000 | 0x10000)
        log = [m.stubs[e[0]][0] for e in log_entries(run("ext171_radar_frame", s)[1])]
        self.assertEqual(log, [TRIANGLE, TRIANGLE, SPRITE, SPRITE])


@functools.lru_cache(None)
def sheets():
    ui, u9 = mod("ui171"), mod("ui159")
    src = u9.sources(CDI, GC)[2]
    return ui, src[u9.SHEET], ui.build(src[u9.SHEET], GC)


@needs(CDI, GC / "f256_hyouji.prs")
class Planches(unittest.TestCase):
    def test_textures_du_jeu_intactes(self):
        ui, old, new = sheets()
        self.assertEqual(ui.verify(old, new), [])
        self.assertTrue(ui.verify(old, old))

    def test_mutation_vue(self):
        ui, old, new = sheets()
        raw = bytearray(ui.prs.decompress(new))
        raw[0x1000] ^= 0xFF                                     # un texel de la première texture
        self.assertEqual(ui.verify(old, ui.prs.compress(bytes(raw))), ["textures du jeu changées"])

    def test_barres_des_menus(self):
        # même place sur les deux disques : seuls les texels voulus changent, sans perte
        ui, u9 = sheets()[0], mod("ui159")
        _ext, _gb, src, _dec, frame = u9.sources(CDI, GC)
        old, pvp, _n = u9.compose(src[u9.SHEET], src[u9.MAIN_PVP], src[u9.SHOP_PVP], frame)
        new, pvp2, used = ui.build_menus(old, pvp, GC, u9)
        self.assertLessEqual(used, ui.ROOM)
        a, b = u9.Sheet(ui.prs.decompress(old)), u9.Sheet(ui.prs.decompress(new))
        pa, pb, want = u9.read_pvp(pvp), u9.read_pvp(pvp2), ui.menu_pixels(ui.gc_sheets(GC))
        ga, gb = a.grid(1), b.grid(1)
        for y in range(256):
            for x in range(256):
                self.assertEqual(pb[gb[y][x]], want.get((x, y), pa[ga[y][x]]), (x, y))
        self.assertEqual(a.grid(10), b.grid(10))
        self.assertEqual(pa[:16], pb[:16])
        self.assertEqual(want[0, 98] >> 12, 0)                  # coins ronds

    def test_couleurs_des_boutons(self):
        # de gauche à droite : X jaune, A rouge, B bleu ; plus aucun vert du GC
        ui = sheets()[0]
        px = ui.palette_sheet(ui.gc_sheets(GC))
        def loud(x0, x1, test):
            return sum(test(*px[y][x][:3]) and px[y][x][3] > 200 for y in range(107) for x in range(x0, x1))
        self.assertGreater(loud(0, 50, lambda r, g, b: r > 200 and g > 180 and b < 60), 100)
        self.assertGreater(loud(55, 95, lambda r, g, b: r > 200 and g < 80 and b < 80), 100)
        self.assertGreater(loud(100, 150, lambda r, g, b: b > 180 and r < 100 and g < 130), 100)
        self.assertEqual(loud(0, 150, lambda r, g, b: g > 100 and r < 50 and b < 100), 0)


if __name__ == "__main__":
    unittest.main()
