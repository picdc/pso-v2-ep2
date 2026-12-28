"""Phase 335 (docs/dc/495-terminaux.md) : terminal à écran vert de la Jungle et des Fonds marins."""
import json
import math
import re
import struct
import sys
import unittest

from common import REPO
from test_code_machine import Script, needs_build

sys.path.insert(0, str(REPO / "tools"))
from convert import auto, bml, gj, gsl  # noqa: E402

SRC = REPO / "ext" / "terminal335" / "terminal335.cpp"
FILES = REPO / "disc" / "extract" / "files"
GREEN = {0, 1, 2, 3, 4, 5, 17, 19, 20, 21, 22, 27, 28, 29}


def pack(name):
    return {e.name: e for e in gsl.read((FILES / name).read_bytes())}


class Chaine(unittest.TestCase):
    def test_accroche(self):
        a = json.loads((REPO / "ext/terminal335/core.json").read_text(encoding="utf-8"))
        self.assertEqual([(h["kind"], h["at"], h["expect"]) for h in a["hooks"]], [("word", "8C2703BC", "8C086288")])

    @needs_build
    def test_zones(self):
        import test_code_machine as tcm
        ex = tcm.extension("terminal335")
        fn = next(v for k, v in ex["sym"].items() if k.lstrip("_") == "ext335_green_zone")
        m = tcm.Machine(ex["exe"], {}, {ex["base"]: ex["payload"] + bytes(ex["bss"])})
        s = Script()
        for v in range(-1, 32):
            s.call(fn, v & 0xFFFFFFFF)
        got = [int.from_bytes(x, "little") if isinstance(x, bytes) else x for x in m.run(s)]
        self.assertEqual({v for v, r in zip(range(-1, 32), got) if r}, GREEN)


@unittest.skipUnless((FILES / "gsl_jungle01.gsl").exists(), "fichiers GC absents")
class Modele(unittest.TestCase):
    def setUp(self):
        self.pack = pack("gsl_jungle01.gsl")
        self.arc = bml.read(self.pack["fs_obj_tanmatu02.bml"].payload())

    def test_memes_fichiers(self):
        """Un seul terminal vert pour toutes les zones."""
        for z in ("jungle05", "jungle07", "seabed01", "seabed02"):
            o = pack(f"gsl_{z}.gsl")
            for n in ("fs_obj_tanmatu02.bml", "fs_obj_tanmatu02.gvm"):
                self.assertEqual(o[n].payload(), self.pack[n].payload(), (z, n))

    def test_ordre(self):
        """L'ordre que le jeu attend (8C290498) : le second modèle a un fils, l'écran, sur la seule texture 0."""
        self.assertEqual([e.name for e in self.arc.entries], ["fe_obj_tanmatu02.gj", "fs_obj_tanmatu01.gj"])
        self.assertIsNotNone(gj.read(self.arc.entries[1].payload()).root.child.model)
        pvm = auto.convert_blob(self.pack["fs_obj_tanmatu02.gvm"].payload())[0]
        self.assertEqual(re.findall(rb"ts\d{3}_\w+", pvm[:600])[0], b"ts128_gamen01")

    @needs_build
    def test_defilement(self):
        """Le vrai écran converti défile et se répète : blocage au bord (bits 0x3000) effacé, seuls les v avancent."""
        import test_code_machine as tcm
        conv = auto.convert_blob(self.arc.entries[1].payload())[0]
        d = conv[conv.index(b"NJCM") + 8:]
        u = lambda a: struct.unpack_from("<I", d, a)[0]                      # noqa: E731
        at = u(u(u(0x2C) + 4) + 4)                                           # fils, modèle, liste
        # texture (2 mots), matériau (2 + 2), bande (type, taille, nombre) puis longueur et sommets de trois mots
        old = list(struct.unpack_from("<%dh" % (8 + 32), d, at))
        self.assertEqual((old[0] & 0x30FF, old[1] & 0x1FFF, old[2] & 0xFF, old[6] & 0xFF, old[7]), (0x3008, 0, 0x11, 0x41, 32))
        ex, mem = tcm.extension("warp334"), tcm.USER + 0x1000
        fn = next(v for k, v in ex["sym"].items() if k.lstrip("_") == "ext334_scroll_v")
        pad = d[at:at + 2 * len(old)] + struct.pack("<2H", 0xFF, 0xFF)
        pad += bytes(-len(pad) % 4)
        s = Script()
        for i in range(0, len(pad), 4):
            s.w32(mem + i, struct.unpack_from("<I", pad, i)[0])
        s.call(fn, mem, 0, 1, keep=False).dump(mem, len(pad))
        got = struct.unpack_from("<%dh" % len(old), tcm.Machine(
            ex["exe"], {}, {ex["base"]: ex["payload"] + bytes(ex["bss"])}).run(s)[-1])
        want, p, strips = old[:], 9, old[8] & 0x3FFF
        want[0] &= ~0x3000
        for _ in range(strips):
            n, p = abs(old[p]), p + 1
            for _k in range(n):
                want[p + 2] += 1
                p += 3
        self.assertEqual(p, len(old))
        self.assertEqual(list(got), want)

    def test_sans_lumiere(self):
        """Seul l'écran perd ses normales ; positions gardées, taille du fichier inchangée."""
        from convert import unlit
        for k, want in ((0, 0), (1, 1)):
            nj = auto.convert_blob(self.arc.entries[k].payload())[0]
            new, n = unlit.convert(nj)
            self.assertEqual((n, len(new)), (want, len(nj)))
            if not n:
                self.assertEqual(new, nj)
                continue
            b = nj.index(b"NJCM") + 8
            u = lambda d, a: struct.unpack_from("<I", d, b + a)[0]           # noqa: E731
            v = u(nj, u(nj, u(nj, 0x2C) + 4))
            count = u(nj, v + 4) >> 16
            self.assertEqual((u(new, v) & 0xFF, u(new, v) >> 16), (0x23, 4 * count + 1))
            for i in range(count):
                self.assertEqual(nj[b + v + 8 + 24 * i:][:12], new[b + v + 8 + 16 * i:][:12])
                self.assertEqual(new[b + v + 20 + 16 * i:][:4], b"\xff" * 4)
            self.assertEqual(unlit.convert(new), (new, 0))

    def test_sphere(self):
        src = SRC.read_text(encoding="utf-8")
        mid, rad = (float(re.search(rf"#define TERM_{n} ([\d.]+)f", src)[1]) for n in ("MID", "RADIUS"))
        far = max(math.dist(q, (0, mid, 0)) for e in self.arc.entries for o in gj.walk(gj.read(e.payload()).root)
                  for q in o.model.values[gj.ATTR_POS])
        self.assertLess(far, rad)


if __name__ == "__main__":
    unittest.main()
