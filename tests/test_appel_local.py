"""Phase 310 : talon d'appel hors ligne (tests/jeu/appel_local.py) et aides de campagne (tests/jeu/campagne.py), sans
émulateur. L'assemblage du talon est refait si sh-elf-as est là ; les places sont dans les zones libres du doc 40 de
decomp, hors du bloc des règles ; la fiche écrite garde la disposition de tools/fiche_gc_dc.py."""
import pathlib
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI / "jeu"))
sys.path.insert(0, str(ICI.parent / "tools"))
import appel_local as A  # noqa: E402
import fiche_gc_dc as F  # noqa: E402


class Talon(unittest.TestCase):
    def test_places(self):
        """Talon dans 8C2B7D34..8C2B7E74 après le bloc des règles ; données et tampon dans 8C2EBFE1..8C2EC278."""
        self.assertGreaterEqual(A.TALON, 0x8C2B7D60)
        self.assertLessEqual(A.TALON + len(A.CODE), 0x8C2B7E74)
        self.assertGreaterEqual(A.DONNEES, 0x8C2EBFE1)
        self.assertGreaterEqual(A.TAMPON, A.DONNEES + 28)
        self.assertLessEqual(A.FIN_TAMPON, 0x8C2EC278)
        self.assertEqual(A.SLOT, 0x8C26C848)

    def test_litteraux(self):
        """Les deux mots de la fin : adresse des données, puis TObjPlayer_update ; longueur multiple de 4."""
        self.assertEqual(len(A.CODE) % 4, 0)
        self.assertEqual(struct.unpack_from("<2I", A.CODE, len(A.CODE) - 8), (A.DONNEES, A.UPDATE))
        self.assertIn(f"0x{A.DONNEES:08X}", A.SOURCE)
        self.assertIn(f"0x{A.UPDATE:08X}", A.SOURCE)

    def test_pile(self):
        """Six mots empilés (pr, r4 à r8) : la pile reste alignée sur 8 pendant l'appel ; autant de retraits."""
        self.assertEqual(A.SOURCE.count("@-r15"), 6)
        self.assertEqual(A.SOURCE.count("@r15+"), 6)

    @unittest.skipUnless(shutil.which("sh-elf-as") and shutil.which("sh-elf-objcopy"), "sh-elf-as absent")
    def test_assemblage(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            (d / "a.s").write_text(A.SOURCE)
            subprocess.run(["sh-elf-as", "-little", str(d / "a.s"), "-o", str(d / "a.o")], check=True)
            subprocess.run(["sh-elf-objcopy", "-O", "binary", str(d / "a.o"), str(d / "a.bin")], check=True)
            self.assertEqual((d / "a.bin").read_bytes(), A.CODE)

    def test_trop_d_arguments(self):
        with self.assertRaises(A.Refus):
            A.appeler(None, 0x8C000000, 1, 2, 3, 4, 5)


class Fiche(unittest.TestCase):
    def test_fiche(self):
        import campagne as C
        f = bytearray(F.TAILLE)
        C.classe(f, "FOnewm")
        C.niveau(f, 50, mst=300)
        C.meseta(f, 1234)
        C.objets(f, [bytes.fromhex("030000000005"), (bytes.fromhex("000100"), b"", True)])
        C.techniques(f, {0: 15})
        x = F.lire(bytes(f), False)
        self.assertEqual((F.CLASSES[x["classe"]], x["drapeaux_classe"], x["niveau"]), ("FOnewm", 0x89, 50))
        self.assertEqual((x["stats"]["mst"], x["meseta"], x["techniques"][0]), (300, 1234, 14))
        self.assertEqual([o["donnees"][:3].hex() for o in x["objets"]], ["030000", "000100"])
        self.assertEqual([o["drapeaux"] for o in x["objets"]], [0, 0x4C])
        self.assertEqual(x["objets"][1]["id"], 0x00010001)

    def test_drapeaux_de_classe(self):
        """Neuf classes du Ver.2 ; bits prouvés (arch/31) : 0x20 chasseur, 0x40 tireur, 0x10 androïde, 8 newman, 2 femme."""
        import campagne as C
        self.assertEqual(list(C.DRAPEAUX), F.CLASSES[:F.DC_CLASSES])
        for nom, v in C.DRAPEAUX.items():
            self.assertEqual(bool(v & 0x20), nom.startswith("HU"), nom)
            self.assertEqual(bool(v & 0x40), nom.startswith("RA"), nom)
            self.assertEqual(bool(v & 0x10), nom.endswith(("cast", "caseal")), nom)
            self.assertEqual(bool(v & 8), "new" in nom, nom)
            self.assertEqual(bool(v & 2), nom.endswith(("newearl", "caseal", "marl")), nom)


if __name__ == "__main__":
    unittest.main()
