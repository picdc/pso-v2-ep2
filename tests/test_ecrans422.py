"""Phase 422, écrans de titre et de menus du GC : dessin (ext/ecrans422) et images (tools/dc/ecrans422.py)."""
import functools
import pathlib
import struct
import sys
import unittest

from test_code_machine import LOG, USER, Machine, Script, ext_image, log_entries, needs_build, needs_qemu
from test_carte299 import sym

EP2 = pathlib.Path(__file__).resolve().parents[1]
GC = EP2 / "disc" / "extract" / "files"
sys.path[:0] = [str(EP2 / "tools"), str(EP2 / "tools" / "dc")]
import ecrans422 as E                                                                          # noqa: E402

QUAD, QUAD_EX, QUAD_END, SET_QUAD = 0x8C397FDE, 0x8C398090, 0x8C397E52, 0x8C397E62
START, TEXTURE, ADD, ALPHA = 0x8C397DF4, 0x8C38F718, 0x8C0C5674, 0x8C0C5690
WIDTH, TEXT, LINES = 0x8C04BC38, 0x8C04B58C, 0x8C227FC8
SIN, COS = 0x8C38BA4C, 0x8C399094              # fsca : pas dans qemu
END = 0x8C397F70                                 # talon de njQuadTextureEnd, posé dans une fonction qui ne sert pas ici
LANGUAGE, PHASE, NEXT = 0x8C477C80, 0x8C4ECF44, 0x8C334B78
T, TAB, ROW = USER + 0x100, USER + 0x200, USER + 0x300


@functools.lru_cache(None)
def machine():
    img, seg = ext_image("carte299")
    img = bytearray(img)
    for a in (QUAD, QUAD_EX, SET_QUAD):           # adresses non alignées : « rts ; nop »
        struct.pack_into("<2H", img, a - 0x8C010000, 0x000B, 0x0009)
    struct.pack_into("<2H", img, QUAD_END - 0x8C010000, 0xA000 | (END - QUAD_END - 4) >> 1, 0x0009)          # bra END
    return Machine(bytes(img), {a: (0, False) for a in (START, TEXTURE, END, ADD, ALPHA, SIN, COS, WIDTH, TEXT, LINES)}, seg)


def f(v):
    return struct.unpack("<I", struct.pack("<f", v))[0]


@needs_qemu
@needs_build
class Dessin(unittest.TestCase):
    def modes(self, name, *mem):
        """Mélange actif à chaque ouverture d'une série de quads : le jeu le lit à ce moment-là."""
        s = Script()
        for a, v in mem:
            s.w32(a, v)
        s.clear_log().call(name, T, keep=False).dump(LOG, 32 * 24)
        mode, out, ouverte = None, [], False
        for e in log_entries(machine().run(s)[0]):
            a = machine().stubs[e[0]][0]
            if a in (ADD, ALPHA):
                mode = "+" if a == ADD else "a"
            elif a == END:
                ouverte = False
            elif a == START:
                self.assertFalse(ouverte)         # série précédente fermée
                ouverte = True
                out.append((mode, e[1]))
        self.assertFalse(ouverte)
        self.assertEqual(mode, "a")               # rendu au jeu comme au départ
        return out

    def test_fond_des_menus(self):
        self.assertEqual(self.modes(sym("ext422_back_render")), [("a", 0), ("+", 1)])

    def test_titre(self):
        self.assertEqual(self.modes(sym("ext422_title_background")), [("a", 0), ("a", 1), ("+", 1)])

    def test_noms_des_textures(self):
        """Le jeu recopie le nom de chaque texture du PVM (28 octets) dans le tampon : il lui faut sa place (phase 449)."""
        img, seg = ext_image("carte299")
        base, data = next((b, d) for b, d in seg.items() if b <= sym("ext422_title_names") < b + len(d))
        for liste, n in (("ext422_title_names", 21), ("ext422_back_names", 13)):
            for k in range(n):
                nom = struct.unpack_from("<I", data, sym(liste) + 12 * k - base)[0]
                self.assertEqual(data[nom - base:nom - base + 32], b"ext422".ljust(32, b"\0"))

    def titre(self, step, alpha, phase):
        s = Script().fill(T, 0, 0xB0).w32(T + 0x94, f(step)).w32(T + 0xA0, alpha).w32(PHASE, phase)
        s.w32(LANGUAGE, TAB).w32(TAB + 72, ROW).w32(ROW, 0x8C010000).clear_log()
        s.call(sym("ext422_ad_title_run"), T, keep=False).dump(T, 0xAC).dump(LOG, 32 * 4)
        o, log = machine().run(s)
        c = [machine().stubs[e[0]][0] for e in log_entries(log)]
        return struct.unpack_from("<f", o, 0x94)[0], struct.unpack_from("<l", o, 0xA0)[0], struct.unpack_from("<H", o, 4)[0], c.count(LINES)

    def test_titre_des_menus(self):
        self.assertEqual(self.titre(1.0, 0, 0), (2.0, 12, 0, 1))        # première image : les filets partent
        self.assertEqual(self.titre(2.0, 12, 0), (3.0, 24, 0, 0))
        self.assertEqual(self.titre(12.0, 250, 0), (12.0, 255, 0, 0))   # en place
        self.assertEqual(self.titre(12.0, 100, 1), (12.0, 37, 0, 0))    # sortie
        self.assertEqual(self.titre(12.0, 37, 1), (12.0, 0, 1, 0))      # puis destruction

    def test_rangee_du_titre(self):
        """Phase 466 : le choix de l'épisode (écran 24, titre 1) prend la cinquième rangée, gardée quand l'écran suivant est demandé."""
        for mode, screen, row in ((1, 24, 4.0), (1, 2, 1.0), (0, 24, 1.0), (3, 24, 1.0)):
            s = Script().fill(T, 0, 0xB0).w32(T + 0x94, f(1.0)).w32(T + 0x98, f(1.0)).w8(T + 0x9C, mode).w32(NEXT, screen).w32(PHASE, 0)
            s.w32(LANGUAGE, TAB).w32(TAB + 72, ROW).fill(ROW, 0, 32)
            s.call(sym("ext422_ad_title_run"), T, keep=False).w32(NEXT, 5).w32(PHASE, 1).call(sym("ext422_ad_title_run"), T, keep=False)
            self.assertEqual(machine().run(s.dump(T + 0x98, 4))[0], f(row), (mode, screen))


class Images(unittest.TestCase):
    @unittest.skipUnless((GC / "f512_midashi_eng.prs").exists(), "fichiers du GC absents")
    def test_titres(self):
        """Cinq rangées de 40 points, chacune prise dans la planche du GC ; la dernière est celle du choix de l'épisode."""
        gc = E.lire_gvm(GC / "f512_midashi_eng.prs")
        a = E.pvr.new_pvm([(n, E.pvr.encode_16(8, 8, bytes(256), E.F4444), k) for k, (n, _p, _r) in enumerate(E.TITRES)], 0x109)
        _b, t = E.lire_pvm(E.titres_menus(E.pvr.write_pvm(a), GC))
        im = E.Image(512, 256).pose(t["f256_midashi0"], 0, 0).pose(t["f256_midashi1"], 256, 0)
        for i, (p, r) in enumerate([x[1:] for x in E.TITRES] + [E.EPISODE]):
            x, y = bytes(im.coupe(0, 40 * i, 512, 40).d), bytes(gc[p].coupe(0, 40 * r, 512, 40).d)
            self.assertLessEqual(max(abs(u - v) for u, v in zip(x, y)), 17, i)
        self.assertFalse(any(im.coupe(0, 200, 512, 56).d))

    def test_edition(self):
        w, h, d = E.motif()
        self.assertEqual(len(d), w * h)
        im = E.edition_logo(E.Image(512, 256))
        a = [y for y in range(256) if any(im.d[4 * 512 * y + 3:4 * 512 * (y + 1):4])]
        self.assertEqual((a[0], a[-1]), (E.EDITION[1], E.EDITION[1] + h + 1))
        self.assertLess(E.LOGO_Y + a[-1], 338)                          # au-dessus du menu du titre

    @unittest.skipUnless((GC / "AdDrawLineTask.prs").exists(), "fichiers du GC absents")
    def test_filets(self):
        lignes, suite, table = 0x40, 0x40 + 13 * E.LIGNE, 0x40 + 13 * E.LIGNE + 13 * 8       # un fichier DC factice : le jeu 3 seul
        avant = bytes(b"\x55" * table + bytes(36) + struct.pack("<3I", 13, suite, lignes) + bytes(16) + struct.pack("<8I", 0, 0, 1, 0, table, 0, 0, 0))
        b = E.prs.decompress(E.filets(E.prs.compress(avant), (GC / "AdDrawLineTask.prs").read_bytes()))
        n = E.jeux(b, "<")(3)[0]
        self.assertEqual((len(b), n), (len(avant), 13))
        ch = [i for i in range(len(b)) if b[i] != avant[i]]             # seul le jeu 3 change
        self.assertGreaterEqual(ch[0], min(suite, lignes))
        self.assertLess(ch[-1], max(suite + 8 * n, lignes + E.LIGNE * n))
        self.assertEqual(struct.unpack_from("<3f", b, lignes + 4), (640.0, 33.0, -20.0))
        idx = [struct.unpack_from("<2i", b, suite + 8 * i) for i in range(n)]
        self.assertEqual(sorted(i for _, i in idx), list(range(13)))
        self.assertTrue(all(a < i for a, i in idx))


if __name__ == "__main__":
    unittest.main()
