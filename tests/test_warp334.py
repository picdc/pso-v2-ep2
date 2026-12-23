"""Phase 334 (docs/dc/494-teleporteurs-jungle.md) : téléporteurs de la Jungle."""
import json
import re
import struct
import sys
import unittest

from common import REPO, tool
from test_code_machine import USER, Script, needs_build

sys.path.insert(0, str(REPO / "tools"))
from convert import auto, bml, gj, gsl  # noqa: E402

SRC = REPO / "ext" / "warp334" / "warp334.cpp"
PACK = REPO / "disc" / "extract" / "files" / "gsl_jungle01.gsl"


def model():
    return bml.read(next(e for e in gsl.read(PACK.read_bytes()) if e.name == "bm_obj_warp_jung.bml").payload())


class Regles(unittest.TestCase):
    def test_jeu_libre_seulement(self):
        """Le téléporteur principal reste au Centre de contrôle, en jeu libre ; les quêtes le retirent comme avant."""
        z = tool("zone190")
        self.assertEqual(z.rules(5)[0x20A], (None, "drop"))
        z.FREE_PLAY = True
        try:
            self.assertEqual(z.rules(5)[0x20A], (0x20A, "keep"))
            self.assertEqual(z.rules(6)[0x20A], (None, "drop"))
        finally:
            z.FREE_PLAY = False

    def test_couleur(self):
        """La couleur du faisceau (6e paramètre) passe en jeu libre dans la Jungle ; ailleurs elle reste à 0, comme avant."""
        z = tool("zone190")
        for free, floor, want in ((True, 6, 1), (False, 6, 0), (True, 1, 0), (True, 10, 0)):
            x = bytearray(0x44)
            struct.pack_into("<3i", x, 0x34, 5, 0, 1)
            z.FREE_PLAY = free
            try:
                z.warp_rule(floor)[0](x)
            finally:
                z.FREE_PLAY = False
            self.assertEqual(struct.unpack_from("<3i", x, 0x34), (5, 0, want), (free, floor))

    def test_accroche(self):
        a = json.loads((REPO / "ext/warp334/core.json").read_text(encoding="utf-8"))
        self.assertEqual([(h["kind"], h["at"], h["expect"]) for h in a["hooks"]], [("word", "8C270598", "8C08996C")])


@unittest.skipUnless(PACK.exists(), "fichiers GC absents")
class Modele(unittest.TestCase):
    def test_textures(self):
        names = gj.read(model().entries[0].payload()).textures
        src = SRC.read_text(encoding="utf-8")
        for tag, want in (("GLOW", "ts032_warp_nakalight"), ("RED", "ts064_beam_aka"), ("BLUE", "ts064_beam_ao")):
            self.assertEqual(names[int(re.search(rf"#define TEX_{tag} (\d+)", src)[1])], want)

    def test_sphere(self):
        """La sphère du test hors écran contient tous les points du téléporteur, à toute image du mouvement (translation et
        rotation autour de y : seules la hauteur et la distance à l'axe comptent)."""
        import math
        src = SRC.read_text(encoding="utf-8")
        mid, rad = (float(re.search(rf"#define WARP_{n} ([\d.]+)f", src)[1]) for n in ("MID", "RADIUS"))
        far = 0.0
        for e in model().entries[:2]:
            for o in gj.walk(gj.read(e.payload()).root):
                if o.model:
                    P = o.model.values[gj.ATTR_POS]
                    far = max([far] + [math.dist((math.hypot(q[0], q[2]), q[1] + o.pos[1]), (0, mid)) for q in P])
        self.assertLess(far, rad)

    def test_forme(self):
        """Forme que find_parts attend : cinq frères sous le premier fils, son frère, puis la lueur deux frères plus loin."""
        root = gj.read(model().entries[1].payload()).root
        o, n = root.child.child, 0
        while o:
            self.assertIsNotNone(o.model)
            o, n = o.sibling, n + 1
        self.assertEqual(n, 5)
        self.assertIsNotNone(root.child.sibling.model)
        self.assertIsNotNone(root.child.sibling.sibling.sibling.model)

    @needs_build
    def test_defilement(self):
        """ext334_scroll_v sur la vraie bande convertie : seuls les v des bandes de la texture demandée avancent."""
        conv = auto.convert_blob(model().entries[1].payload())[0]
        k = conv.index(b"NJCM") + 8
        d = conv[k:k + struct.unpack_from("<I", conv, k - 4)[0]]
        u = lambda a: struct.unpack_from("<I", d, a)[0]                      # noqa: E731
        o = u(u(u(u(u(0x2C) + 0x30) + 0x30) + 0x30) + 4)                     # fils, trois frères, modèle
        plist = d[u(o + 4):]
        want, p, on, count = list(struct.unpack_from("<%dh" % (len(plist) // 2), plist)), 0, 0, 0
        while want[p] & 0xFF != 0xFF:
            t = want[p] & 0xFF
            if t < 8:
                p += 1
            elif t < 16:
                on, p = want[p + 1] & 0x1FFF == 7, p + 2
            else:
                end, q = p + 2 + want[p + 1], p + 3
                if on and t in (0x41, 0x42):
                    for _ in range(want[p + 2] & 0x3FFF):
                        m, q = abs(want[q]), q + 1
                        for _k in range(m):
                            want[q + 2] += 5
                            q, count = q + 3, count + 1
                p = end
        self.assertGreater(count, 0)
        size = 2 * (p + 1)
        import test_code_machine as tcm
        ex, at, pad = tcm.extension("warp334"), USER + 0x1000, plist[:size] + bytes(-size % 4)
        fn = next(v for k, v in ex["sym"].items() if k.lstrip("_") == "ext334_scroll_v")
        m = tcm.Machine(ex["exe"], {}, {ex["base"]: ex["payload"] + bytes(ex["bss"])})
        s = Script()
        for i in range(0, len(pad), 4):
            s.w32(at + i, struct.unpack_from("<I", pad, i)[0])
        s.call(fn, at, 7, 5, keep=False).dump(at, len(pad))
        got = struct.unpack_from("<%dh" % (p + 1), m.run(s)[-1])
        self.assertEqual(list(got), want[:p + 1])


if __name__ == "__main__":
    unittest.main()
