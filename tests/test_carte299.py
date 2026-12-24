"""Phase 299, carte en grand au style GC : titre, aide sur quatre lignes, boussole (ext/carte299, textes d'essai)."""
import functools
import struct
import unittest

from test_code_machine import LOG, USER, Machine, Script, ext_image, extension, log_entries, mod, needs_build, needs_qemu

AREA, ASSIGN = 0x8C032B10, 0x8C1A9F68
CTOR, INIT, DTOR, MALLOC, NEW, DELETE = 0x8C1D7EC0, 0x8C19A088, 0x8C19A0A8, 0x8C011ECC, 0x8C18E3B4, 0x8C18E370
FONT, PARAMS, QUAD, SPRITE = 0x8C19A908, 0x8C19A8D8, 0x8C397FDE, 0x8C38BA5C
CHALLENGE, DIFFICULTY, LANGUAGE = 0x8C527F40, 0x8C480EC0, 0x8C477C88
TRIANGLE = 0x8C39BE6C
GRAPHICS = (0x8C0A3094, 0x8C0A30E4, 0x8C38F718, 0x8C397DF4, TRIANGLE)
MUTE = (0x8C397E52, 0x8C397E62, QUAD)
W, LABEL, TEXT = USER, USER + 0x300, USER + 0x400


@functools.lru_cache(None)
def machine(area=0x0B, ctor=False, font=False):
    img, seg = ext_image("carte299")
    img = bytearray(img)
    for a in MUTE:                                   # adresses non alignées : pas de talon, « rts ; nop »
        struct.pack_into("<2H", img, a - 0x8C010000, 0x000B, 0x0009)
    img = bytes(img)
    stubs = {AREA: (area, False), ASSIGN: (0, False)}
    if ctor:
        stubs.update({CTOR: (W, False), INIT: (LABEL, False), DTOR: (0, False), MALLOC: (LABEL, False),
                      NEW: (TEXT, False), DELETE: (0, False)})
    if font:
        stubs.update({FONT: (0, True), PARAMS: (0, False)})
    stubs.update({a: (0, False) for a in (SPRITE,) + GRAPHICS})
    return Machine(img, stubs, seg)


def sym(name):
    return {k.lstrip("_"): v for k, v in extension("carte299")["sym"].items()}[name]


def title(area, lang=1, diff=0):
    m = machine(area)
    r0 = m.run(Script().w32(LANGUAGE, lang).w32(DIFFICULTY, diff).call(sym("ext299_map_title")))[0]
    if not r0:
        return None
    return m.run(Script().dump(r0, 8))[0].split(b"\0")[0].decode()


@needs_qemu
@needs_build
class Titre(unittest.TestCase):
    def test_zone_de_l_episode_1(self):
        self.assertEqual(title(0x0B), "T11b")
        self.assertEqual(title(0), "T100")                      # ville, variante 0 : Pioneer 2

    def test_ultimate_comme_le_dc(self):
        self.assertEqual(title(0x0B, diff=3), "T10e")

    def test_langue_inconnue_anglais(self):
        self.assertEqual(title(0x0B, lang=9), "T11b")

    def test_hors_table_titre_du_dc(self):
        self.assertIsNone(title(0x13))
        self.assertIsNone(title(0x12))                          # étage sans variante : titre du DC

    def test_constructeur_remplace_le_titre(self):
        m = machine(0x0B, ctor=True)
        s = (Script().fill(W, 0, 0x100).fill(TEXT, 0x55, 16).w32(W + 0x78, 0x1234).w32(W + 0x7C, 0x5678)
             .w32(CHALLENGE, 0).w32(LANGUAGE, 1).w32(DIFFICULTY, 0).clear_log()
             .call(sym("ext299_map_disp_ctor"), W).dump(W + 0x78, 8).dump(TEXT, 8).dump(LOG, 32 * 8))
        r0, ptrs, text, raw = m.run(s)
        self.assertEqual(r0, W)
        self.assertEqual(struct.unpack("<2I", ptrs), (LABEL, TEXT))
        self.assertEqual(text[:5], b"T11b\0")
        calls = [(m.stubs[e[0]][0], e[1], e[2]) for e in log_entries(raw)]
        self.assertIn((INIT, LABEL, TEXT), calls)
        self.assertIn((DTOR, 0x1234, 1), calls)
        self.assertIn(DELETE, [a for a, _b, _c in calls])
        self.assertEqual([b for a, b, _c in calls if a == DELETE], [0x5678])

    def test_mode_defi_titre_garde(self):
        m = machine(0x0B, ctor=True)
        s = (Script().fill(W, 0, 0x100).w32(W + 0x7C, 0x5678).w32(CHALLENGE, 1).clear_log()
             .call(sym("ext299_map_disp_ctor"), W, keep=False).dump(W + 0x7C, 4).dump(LOG, 64))
        ptr, raw = m.run(s)
        self.assertEqual(ptr, 0x5678)
        self.assertEqual([m.stubs[e[0]][0] for e in log_entries(raw)], [CTOR])


@needs_qemu
@needs_build
class AideEtBoussole(unittest.TestCase):
    def test_aide_sur_quatre_lignes(self):
        m = machine(font=True)
        s = (Script().fill(W, 0, 0x100).w32(W + 0x30, 10).w32(LANGUAGE, 1).clear_log()
             .call(sym("ext299_zoom_help"), W, keep=False).dump(LOG, 32 * 6))
        log = log_entries(m.run(s)[0])
        fonts = [e for e in log if m.stubs[e[0]][0] == FONT]
        self.assertEqual([struct.pack("<2I", e[5], e[6])[:3] for e in fonts], [b"H10", b"H11", b"H12", b"H13"])
        self.assertEqual([e[3] for e in fonts], [0xFFFFFFFF] * 4)

    def boussole(self, tlist):
        m = machine()
        s = Script().fill(W, 0, 0x200).w32(W + 0x16C + 0x18, tlist).clear_log()
        s.call(sym("ext299_full_frame"), W, keep=False).dump(LOG, 32 * 8)
        return [(m.stubs[e[0]][0], e[2]) for e in log_entries(m.run(s)[0])]

    def test_boussole_gc_sans_hexagone(self):
        log = self.boussole(0x8C010000)
        self.assertEqual([n for a, n in log if a == SPRITE], [0, 1])
        self.assertEqual(sum(a == 0x8C397DF4 for a, _n in log), 0)             # phase 421 : plus de bordure
        self.assertEqual(sum(a == TRIANGLE for a, _n in log), 1)               # rectangle assombri

    def test_sans_textures_rectangle_seul(self):
        self.assertEqual([a for a, _n in self.boussole(0) if a == SPRITE], [])


MATERIAL = 0x8C399030
CURSOR_STUBS = (0x8C397DA8, 0x8C397C50, 0x8C0B6638, 0x8C38F998, 0x8C38AED0, 0x8C38F8FC, 0x8C38AF6C, 0x8C39EBD4,
                0x8C39EC04, MATERIAL)
CURSOR_MUTE = (0x8C399026, 0x8C3B7656)                   # njSetConstantAttr, njCnkSimpleDrawObject : non alignées


@functools.lru_cache(None)
def cursor_machine():
    img, seg = ext_image("carte299")
    img = bytearray(img)
    for a in CURSOR_MUTE:
        struct.pack_into("<2H", img, a - 0x8C010000, 0x000B, 0x0009)
    return Machine(bytes(img), {a: (0, False) for a in CURSOR_STUBS}, seg)


@needs_qemu
@needs_build
class Curseur(unittest.TestCase):
    def materials(self, alpha):
        m, cam = cursor_machine(), USER + 0x200
        s = (Script().fill(W, 0, 0x100).w32(W + 0x50, struct.unpack("<I", struct.pack("<f", alpha))[0])
             .w32(0x8C47F980, cam).fill(cam, 0, 0x100).clear_log()
             .call(sym("ext299_main_cursor"), W, keep=False).dump(LOG, 32 * 40))
        return [e[1] for e in log_entries(m.run(s)[0]) if m.stubs[e[0]][0] == MATERIAL]

    def test_liseré_noir_à_pleine_opacité(self):
        black, own = sym("ext299_black"), W + 0x50
        self.assertEqual(self.materials(1.0), [own] + [black, own] * 3)

    def test_pas_de_liseré_en_fondu(self):
        self.assertEqual(self.materials(0.6), [W + 0x50])


class Source(unittest.TestCase):
    """carte299.source : réservoir sans doublons, octets non ASCII en octal (textes inventés, rien du disque)."""

    def test_reservoir(self):
        c = mod("carte299")
        texts = {lang: ([b"Zone %d" % z for z in range(c.ZONES)], [b"L", b"in", b"R", b"out"]) for lang in c.LANGS}
        texts["Japanese"] = ([b"\x82\x50?\\"] * c.ZONES, [b"L", b"in", b"R", b"out"])
        src, n = c.source(texts, [0x1A, 0x22])
        self.assertEqual(n, sum(len(b) + 1 for b in {*texts["English"][0], *texts["Japanese"][0], b"L", b"in", b"R", b"out"}))
        self.assertIn(r'"\202P\077\134\000"', src)
        self.assertIn("ext299_variant_zone[2] = { 0x1a, 0x22 }", src)


if __name__ == "__main__":
    unittest.main()
