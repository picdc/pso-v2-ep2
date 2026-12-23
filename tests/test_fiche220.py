"""Phase 220 : recopie d'une fiche de personnage GC vers DC (tools/fiche_gc_dc.py), sur des fiches fabriquées ici."""
import struct
import sys
import unittest

from common import REPO

sys.path.insert(0, str(REPO / "tools"))
import fiche_gc_dc as F  # noqa: E402


def fiche(gc, nom=b"Essai", classe=5, section=4, stats=(20, 0, 31, 17, 23, 45, 10, 40), niveau=7, exp=1234, meseta=300,
          objets=(), techniques=None, langue=1):
    e = ">" if gc else "<"
    b = bytearray(F.TAILLE)
    b[0], b[3] = len(objets), langue
    for i, (present, drapeaux, donnees, donnees2) in enumerate(objets):
        o = F.OBJETS + i * F.OBJET
        b[o] = present
        struct.pack_into(e + "I", b, o + 4, drapeaux)
        b[o + 8:o + 0x14] = donnees
        struct.pack_into(e + "I", b, o + 0x14, 0x00010000 + i)
        b[o + 0x18:o + 0x1C] = donnees2
    struct.pack_into(e + "8H2f3I", b, F.STATS, *stats, 16.25, 10.0, niveau - 1, exp, meseta)
    a = F.APPARENCE
    b[a:a + 16] = nom.ljust(16, b"\0")
    struct.pack_into(e + "I", b, a + 0x18, 0xFFFFFFFF if gc else 0xFFFFAE35)
    b[a + 0x30:a + 0x34] = bytes((section, classe, 0, 2))
    struct.pack_into(e + "I", b, a + 0x34, 0x52)
    struct.pack_into(e + "8H2f", b, a + 0x38, 0, 3, 0, 1, 0, 247, 83, 164, 0.25, 0.5)
    b[F.PALETTES:F.PALETTES + 8] = b"\x01\x06\0\0\x02\0\0\x01" if gc else b"\x01\0\0\0\x02\0\0\0"
    b[F.TECHNIQUES:F.TECHNIQUES + F.NB_TECHNIQUES] = bytes(techniques or [0xFF] * F.NB_TECHNIQUES)
    return bytes(b)


HANDGUN = bytes.fromhex("000600000000000000000000")
FRAME = bytes.fromhex("010100000000000000000000")
MAG = bytes.fromhex("02000500f401000000000000")
MONOMATE = bytes.fromhex("030000000004000000000000")
DARK_BRIDGE_GC = bytes.fromhex("009f00030000000000000000")
ABSENT = bytes.fromhex("031300000000000000000000")             # Present, outil GC absent de la Ver.2 et pas porté


class Fiche(unittest.TestCase):
    def setUp(self):
        self.dc = fiche(False, nom=b"%%", classe=0, section=1, stats=(912, 594, 585, 511, 422, 829, 10, 40), niveau=200,
                        exp=96349180, meseta=999999, objets=[(2, 0x4C, MAG, b"\0\0\x23\0")] * 9, techniques=[14] * 19, langue=0)

    def test_champs(self):
        gc = fiche(True, nom=b"Tali", objets=[(2, 0x4C, HANDGUN, b"\0" * 4), (2, 0x4C, MAG, bytes.fromhex("28000003")),
                                              (1, 0x50, MONOMATE, b"\0" * 4)], techniques=[0, 4] + [0xFF] * 17)
        out, r = F.convertir(gc, self.dc)
        self.assertEqual(len(out), F.TAILLE)
        f, g = F.lire(out, False), F.lire(gc, True)
        for k in ("nom", "classe", "section", "drapeaux_classe", "apparence", "stats", "niveau", "exp", "meseta", "techniques"):
            self.assertEqual(f[k], g[k], k)
        self.assertEqual((f["nom"], f["niveau"], f["meseta"], f["stats"]["dfp"]), ("Tali", 7, 300, 23))
        self.assertEqual([x["donnees"] for x in f["objets"]], [HANDGUN, bytes.fromhex("02000500f501010000000000"), MONOMATE])
        self.assertEqual([x["drapeaux"] for x in f["objets"]], [0x4C, 0x4C, 0])
        self.assertEqual([x["id"] for x in f["objets"]], [0x00010000, 0x00010001, 0x00010002])
        self.assertEqual(f["objets"][1]["donnees2"], bytes.fromhex("00002800"))      # QI 0, synchro 40 (phase 377)
        self.assertEqual(r, {"retires": [], "changes": []})

    def test_mag(self):
        """Phase 377 : relu comme le fait le DC (8C1C924C), le mag rend les valeurs du GC."""
        for synchro, qi, pb, couleur in ((40, 0, 0, 3), (120, 200, 7, 9), (20, 5, 2, 0), (0, 0, 5, 12), (1, 2, 1, 17)):
            d = bytes((2, 1, 200, 0x15)) + struct.pack("<4H", 5000, 7400, 3200, 4400)
            d, d2 = F.mag_dc(d, bytes((synchro, qi, pb, couleur)))
            w, (v,) = struct.unpack_from("<4H", d, 4), struct.unpack("<I", d2)
            self.assertEqual((v >> 16 & 0x7FFF, v & 0xFFFF), (synchro, qi))
            self.assertEqual(v >> 31 | (w[0] & 0x8000) >> 14 | (w[1] & 0x8000) >> 13, pb)
            self.assertEqual(sum((x & 1) << i for i, x in enumerate(w)), min(couleur, 15))
            self.assertEqual((w[0] & 0x7FFE, w[1] & 0x7FFE, w[2] & 0xFFFE, w[3] & 0xFFFE), (5000, 7400, 3200, 4400))
            self.assertEqual(d[:4], bytes((2, 1, 200, 0x15)))

    def test_gardes_du_dc(self):
        """Langue, couleur du nom, palettes, octets de validation et de version : ceux du DC."""
        out, _r = F.convertir(fiche(True, langue=1), self.dc)
        a = F.APPARENCE
        for o, n in ((3, 1), (a + 0x18, 4), (a + 0x32, 2), (F.PALETTES, 0x48)):
            self.assertEqual(out[o:o + n], self.dc[o:o + n], hex(o))
        self.assertEqual(out[F.TAILLE - 1], self.dc[F.TAILLE - 1])

    def test_codes(self):
        gc = fiche(True, objets=[(1, 0, DARK_BRIDGE_GC, b"\0" * 4), (1, 0, ABSENT, b"\0" * 4), (1, 0, FRAME, b"\0" * 4)])
        out, r = F.convertir(gc, self.dc)
        f = F.lire(out, False)
        self.assertEqual(len(f["objets"]), 2)
        self.assertEqual(f["objets"][0]["donnees"][:4], bytes((0, 0x0B, 7, 3)))           # groupe, variante DC ; grind gardé
        self.assertEqual(f["objets"][1]["donnees"], FRAME)
        self.assertEqual(r["retires"], [ABSENT.hex()])
        self.assertEqual(out[F.OBJETS + 2 * F.OBJET:F.STATS], bytes(F.STATS - F.OBJETS - 2 * F.OBJET))

    def test_classes_absentes(self):
        for c in (9, 10, 11):
            with self.assertRaises(F.Refus):
                F.convertir(fiche(True, classe=c), self.dc)
            out, _r = F.convertir(fiche(True, classe=c), self.dc, classes_gc=True)     # phase 376 : image des classes GC
            self.assertEqual(F.lire(out, False)["classe"], c)
        with self.assertRaises(F.Refus):
            F.convertir(fiche(True, classe=12), self.dc, classes_gc=True)
        with self.assertRaises(F.Refus):
            F.convertir(fiche(True)[:0x400], self.dc)

    def test_tables(self):
        port, absents = F.table_codes()
        self.assertEqual(port[(0, 0x9F, 0)], (0, 0x0B, 7))
        self.assertEqual(F.code_dc((0, 6, 0), (port, absents)), (0, 6, 0))
        self.assertEqual(F.code_dc((0, 0x8E, 1), (port, absents)), (0, 3, 14))                       # portée en 409
        self.assertEqual(F.code_dc((0, 0xA4, 0), (port, absents)), (0, 5, 26))                       # AMORE ROSE, portée en 412
        self.assertIsNone(F.code_dc((3, 0x13, 0), (port, absents)))                              # Present
        self.assertTrue(all(c[0] in (0, 1, 2, 3) for c in absents))


if __name__ == "__main__":
    unittest.main()
