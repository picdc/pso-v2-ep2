"""Phase 421, cadres au style GC : fond et plaque du menu Start, reflet, carte assombrie, flèche du salon (ext/cadre421)."""
import functools
import struct
import unittest

from test_code_machine import LOG, USER, Machine, Script, ext_image, log_entries, needs_build, needs_qemu, extension
from test_carte299 import sym

QUAD, QUAD_END, SET_QUAD = 0x8C397FDE, 0x8C397E52, 0x8C397E62
START, TEXTURE, POLYGON, ROW = 0x8C397DF4, 0x8C38F718, 0x8C39BE6C, 0x8C0DBB64
ADD, ALPHA = 0x8C0C5674, 0x8C0C5690
CLIP = (0x8C0A3094, 0x8C0A30E4)
FONT, PARAMS, SCALE = 0x8C19A908, 0x8C19A8D8, 0x8C0DEB38
WIN, STATE, CMD, LABEL, VT, MENU = (USER + 0x100 * k for k in range(1, 7))


@functools.lru_cache(None)
def machine():
    img, seg = ext_image("carte299")
    img = bytearray(img)
    for a in (QUAD, QUAD_END, SET_QUAD):          # adresses non alignées : « rts ; nop »
        struct.pack_into("<2H", img, a - 0x8C010000, 0x000B, 0x0009)
    stubs = {a: (0, False) for a in (START, TEXTURE, POLYGON, ROW, ADD, ALPHA, SCALE, PARAMS, FONT) + CLIP}
    return Machine(bytes(img), stubs, seg)


def f(v):
    return struct.unpack("<I", struct.pack("<f", v))[0]


def window(s, w, x, y, wd, h):
    for k, v in enumerate((x, y, wd, h)):
        s.w32(w + 0x48 + 4 * k, f(v))
    return s


def calls(raw):
    m = machine()
    return [m.stubs[e[0]][0] for e in log_entries(raw)]


@needs_qemu
@needs_build
class Cadres(unittest.TestCase):
    def shine(self, count, x=100.0, h=120.0):
        """Nombre de traits du reflet, « count » images après son départ."""
        s = Script().fill(WIN, 0, 0x100).fill(STATE, 0, 0x40).w32(STATE + 0x34, f(-10.0))
        window(s, WIN, x, 100.0, 300.0, h)
        s.w32(sym("ext421_shine"), count & 0xFFFFFFFF).clear_log()
        s.call(sym("ext421_frame_row"), WIN, 0, STATE, keep=False)
        s.call(sym("ext421_frame_end"), keep=False).dump(LOG, 32 * 48)
        c = calls(machine().run(s)[0])
        self.assertEqual(c[0], ROW)
        if POLYGON in c:
            self.assertEqual((c[1], c[-1]), (ADD, ALPHA))
        return c.count(POLYGON)

    def test_reflet(self):
        self.assertEqual(self.shine(-5), 0)                    # attente
        self.assertEqual(self.shine(10), 0)                    # pas encore arrivé à la fenêtre
        self.assertEqual(self.shine(80), 24)                   # (120 - 24) / 4 lignes
        self.assertEqual(self.shine(191), 0)                   # déjà passé

    def test_carte_assombrie(self):
        s = Script().clear_log().call(sym("ext421_map_shade"), keep=False).dump(LOG, 64)
        e = log_entries(machine().run(s)[0])
        self.assertEqual([machine().stubs[x[0]][0] for x in e], [POLYGON])
        self.assertEqual(e[0][2:4], (4, 0x60))

    def test_fleche_du_salon(self):
        r = extension("carte299")["report"]                    # un seul modèle, celui du GC (801C70C4), dans la couleur du joueur
        self.assertIn(f"mot 8C03B5C4 après le talon : 8C2EE3B4 -> {sym('ext299_black_object'):08X}", r)

    def menu(self, flags, fade):
        s = Script().fill(MENU, 0, 0x100).w32(MENU + 0x20, flags).w32(MENU + 0x50, 0x0303)
        s.w32(sym("ext421_fade"), f(fade)).clear_log()
        s.call(sym("ext421_menu_render"), MENU, keep=False).dump(sym("ext421_fade"), 8).dump(LOG, 32 * 8)
        after, raw = machine().run(s)
        return struct.unpack("<f", after[:4])[0], calls(raw)

    def test_fond_du_menu(self):
        fade, c = self.menu(3, 0.0)
        self.assertAlmostEqual(fade, 0.09, places=5)
        self.assertEqual((c[0], c[-1]), CLIP)
        fade, c = self.menu(2, 0.05)                           # fermeture : s'efface, puis plus rien
        self.assertEqual((fade, c), (0.0, []))
        self.assertEqual(self.menu(0, 0.0), (0.0, []))
        self.assertEqual(self.menu(3, 0.97)[0], 1.0)

    def ligne(self, state, width=150.0, open_=10):
        s = Script().fill(CMD, 0, 0x100).fill(STATE, 0, 0x40).w32(CMD + 0x18, VT).w32(CMD + 0x6C, LABEL)
        window(s, CMD, 9.0, 129.0, 178.0, 53.0)
        for k in range(12):
            s.w32(VT + 4 * k, sym("ext421_test_state"))
        s.w32(sym("ext421_test_ptr"), STATE).w32(STATE + 0x30, open_).w32(STATE + 0x34, f(-10.0))
        s.w32(STATE + 0x28, f(1.0)).w32(STATE + 0x2C, f(1.0))
        s.w32(LABEL, 0x8C010000).w32(LABEL + 0x10, f(width)).w32(LABEL + 0x14, 0xFF123456).w32(LABEL + 0x18, state)
        s.clear_log().call(sym("ext421_command_render"), CMD, keep=False).dump(LOG, 32 * 8)
        return log_entries(machine().run(s)[0])

    def test_lignes(self):
        m = machine()
        self.assertEqual([m.stubs[e[0]][0] for e in self.ligne(0)], [PARAMS, FONT])
        self.assertEqual([m.stubs[e[0]][0] for e in self.ligne(1)], [START, TEXTURE, SCALE, PARAMS, FONT])
        self.assertEqual(self.ligne(0, open_=0xFFFFFFFF), [])
        self.assertEqual(self.ligne(0)[1][3], 0xFF123456)


if __name__ == "__main__":
    unittest.main()
