"""Phase 316 : témoin du TA, option --temoin-ta (ext/temoin316, tools/dc/temoin316.py, docs/dc/436-budget-ta.md).

Sans l'option, la chaîne ne reçoit rien : l'image est celle d'avant la phase. Avec, un seul mot change (vtable de
TWindowCtrlMain, render) ; le rendu d'origine passe d'abord, puis une ligne « TA n o TAILLE »."""
import functools
import json
import struct
import unittest

from banc import Banc, needs_banc
from common import REPO, tool, u32
from test_code_machine import ext_image, extension, needs_build

VT, FENETRE, TEXTE = 0x8C280B70, 0x8C1BF30C, 0x8C04B58C
ISP_N, OL_N, BUFS = 0x8C5B9294, 0x8C5B9290, 0x8C5B91D8
VERT, ROUGE = 0xFF60FF60, 0xFFFF6060


def man():
    return json.loads((REPO / "ext" / "temoin316" / "ext.json").read_text(encoding="utf-8"))


class Option(unittest.TestCase):
    def test_sans_option_rien(self):
        """Défaut : rien ajouté à la chaîne, ligne de commande intacte."""
        t = tool("temoin316")

        class Z:
            INCLUDES = []
        a = ["build", "--cdi", "x.cdi", "--sauvegarde", "v25", "--work", "w"]
        self.assertFalse(t.configure(None, Z, a))
        self.assertEqual((Z.INCLUDES, a), ([], ["build", "--cdi", "x.cdi", "--sauvegarde", "v25", "--work", "w"]))

    def test_avec_option(self):
        t = tool("temoin316")

        class Z:
            INCLUDES = ["avant"]
        a = ["build", "--temoin-ta", "--work", "w"]
        self.assertTrue(t.configure(None, Z, a))
        self.assertEqual((Z.INCLUDES, a), (["avant", t.EXT], ["build", "--work", "w"]))
        for bad in (["--temoin-ta=1"], ["--temoin-ta", "--temoin-ta"]):
            with self.assertRaises(SystemExit):
                t.configure(None, Z, bad)

    def test_branchee_dans_l_image_commune(self):
        src = (REPO / "tools" / "dc" / "image260.py").read_text(encoding="utf-8")
        self.assertIn("temoin316.configure(work, zone154)", src)

    def test_mot_libre(self):
        """Un seul mot, et aucun autre manifeste de ext/ ne le prend (le chronomètre de la phase 180 n'est pas une extension)."""
        self.assertEqual(man()["hooks"], [{"kind": "word", "at": "8C280B70", "expect": "8C1BF30C", "target": "ext316_window_render"}])
        for f in (REPO / "ext").glob("*/*.json"):
            if f.parent.name == "temoin316":
                continue
            t = f.read_text(encoding="utf-8")
            self.assertNotIn("8C280B70", t.upper(), f)
            self.assertNotIn("temoin316", t, f)
        self.assertEqual(u32(VT), FENETRE)


@functools.lru_cache(None)
def image():
    return ext_image("temoin316")


@needs_build
@needs_banc
class Temoin(unittest.TestCase):
    def ligne(self, isp=0, ol=0, bufs=None):
        img, seg = image()
        b = Banc(img, seg)
        b.w32(ISP_N, isp)
        b.w32(OL_N, ol)
        if bufs:
            for i, (base, lim) in enumerate(bufs):
                b.w32(BUFS + 0x20 * i, base)
                b.w32(BUFS + 0x20 * i + 0x1C, lim)
        b.stubs({FENETRE: 0, TEXTE: 0})
        x = b.run(b.r32(VT), (0x8C001000,), pas=10**6)
        self.assertEqual(x.issue, "retour")
        self.assertEqual([j[0] for j in x.journal], [FENETRE, TEXTE])
        self.assertEqual(x.journal[0][1], 0x8C001000)
        s = b.peek(x.journal[1][1], 48).split(b"\0")[0].decode()
        return s, x.journal[1][2]

    def test_depart(self):
        """Vidage d'origine : zone de 0x10F700 dans les deux bancs, aucun débordement."""
        self.assertEqual(self.ligne(), ("\tETA 0 0 10F700", VERT))

    def test_debordement(self):
        s = self.ligne(isp=3, ol=0, bufs=[(0x400000, 0x400000 + 0x115700), (0, 0x14F700)])
        self.assertEqual(s, ("\tETA 3 0 14F700", ROUGE))
        self.assertEqual(self.ligne(ol=2)[1], ROUGE)

    def test_taille(self):
        """Paquet : code et branchement seuls, à la place des extensions."""
        e = extension("temoin316")
        self.assertEqual(len(e["hooks"]), 1)
        self.assertEqual(e["hooks"][0][0], VT)
        self.assertEqual(e["hooks"][0][1], e["sym"]["_ext316_window_render"])


if __name__ == "__main__":
    unittest.main()
