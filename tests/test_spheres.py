"""Phase 367b (docs/dc/313b-olga-forme2.md §Correction) : drapeaux des sphères de collision écrites dans ext/.

Au-dessus des bits 0 et 1, un drapeau GC est décalé d'un rang sur DC (docs/dc/332) : le « touchable » 0x8000 du GC vaut 0x10000 ici. Une
valeur GC laissée telle quelle donne un monstre que rien ne touche, comme la seconde forme d'Olga Flow des phases 193 à 367."""
import pathlib
import re
import unittest

EXT = pathlib.Path(__file__).resolve().parents[1] / "ext"
NOM = re.compile(r"\b\w*Sphere\w*\s+(\w+)\s*(?:\[[^\]]*\])*\s*=\s*(\{.*?\})\s*;", re.S)


def spheres(t):
    """{nom: valeurs hexadécimales} des tables de sphères d'une source, macros comprises."""
    r = {}
    for nom, corps in NOM.findall(t):
        for k in set(re.findall(r"\b([A-Z_]{2,})\(", corps)):
            corps += " ".join(re.findall(r"#define " + k + r"\([^)]*\)(.*(?:\\\n.*)*)", t))
        r[nom] = {int(x, 16) for x in re.findall(r"\b0x([0-9A-Fa-f]{2,8})\b", corps)}
    return r


def gc(valeurs):
    return [hex(x) for x in valeurs if x & 0x8000 and not x & 0x10000]


class Spheres(unittest.TestCase):
    def test_drapeaux(self):
        n = 0
        for f in sorted(EXT.glob("**/*.cpp")):
            for nom, v in spheres(f.read_text(encoding="utf-8")).items():
                n += 1
                self.assertEqual(gc(v), [], f"{f.relative_to(EXT)} : {nom} garde un drapeau GC")
        self.assertGreater(n, 35)

    def test_ancienne_valeur(self):
        """L'ancienne forme 2 : macro avec 0x801B."""
        t = (EXT / "enemy193b/olga2.cpp").read_text(encoding="utf-8")
        self.assertEqual(t.count("0, 0x10033,"), 1)
        self.assertEqual(gc(spheres(t.replace("0, 0x10033,", "0, 0x801B,"))["ob_spheres"]), ["0x801b"])


if __name__ == "__main__":
    unittest.main()
