"""Phase 193 (docs/dc/313-olga-flow.md) : contrôleur d'Olga Flow, son arène et l'outil de zone. Liaison et contrôles statiques."""
import re
import unittest

from common import REPO, tool
from test_code_machine import extension, needs_build

SRC = REPO / "ext" / "enemy193"


@needs_build
class Liaison(unittest.TestCase):
    def test_liaison(self):
        """Contrôleur et doublures des lots : ils se lient, sans branchement."""
        e = extension("enemy193")
        self.assertEqual(e["hooks"], [])
        for n in ("_ext193_plot_create", "_ext193_load_assets", "_ext193_release_assets", "_ext193_tube_create"):
            self.assertIn(n, e["sym"])
        self.assertLess(len(e["payload"]) + e["bss"], 0x4000)


class Outil(unittest.TestCase):
    def test_formes(self):
        """Chaque entrée du modèle GC appartient à une forme (ou aux deux), et les deux formes en ont."""
        z = tool("zone193")
        names = z.descriptor("plot193.cpp", "model_names[") + z.descriptor("plot193.cpp", "motion_names[")
        self.assertEqual((len(names), len(set(names))), (76, 76))
        kinds = {z.form_of(n) for n in names}
        self.assertEqual(kinds, {0, 1, 2})
        self.assertEqual(z.form_of("bossgc_pf_mag.nj"), 0)
        self.assertEqual(z.form_of("bssgc_pf01_body.nj"), 0)          # dessiné aussi par les démos 15 et 20
        self.assertEqual(z.form_of("dead_bssgc_pf01_body.njm"), 1)
        self.assertEqual(z.form_of("flow_sord.nj"), 2)

    def test_tube(self):
        z = tool("zone193")
        self.assertEqual(z.descriptor("plot193.cpp", "tube_model_names["),
                         ["boss06_light01.nj", "boss06_light02.nj", "boss06_tube01.nj"])

    def test_etages(self):
        """La ligne de l'étage 0xD que l'outil remplace existe une seule fois dans ext/zone190."""
        s = (REPO / "ext" / "zone190" / "zone190.cpp").read_text(encoding="utf-8")
        self.assertEqual(s.count("{ 6, 1, 1, 9 }, { 0, 0, 0, 10 }, { 7, 1, 1, 3 },"), 1)

    def test_sons(self):
        """Ids du contrôleur : à EXT193_SE, avant ceux des démos (0x30028)."""
        z = tool("zone193")
        h = (SRC / "include" / "plot193.h").read_text(encoding="utf-8")
        self.assertEqual(int(re.search(r"#define EXT193_SE (0x\w+)", h)[1], 16), 0x30000 | z.SE_FIRST)
        self.assertLessEqual(len(z.plot_se()), 8)

    def test_intact(self):
        """Aucune adresse du DOL GC dans le code (8xxxxxxx hors 8C), sauf en commentaire."""
        for p in [*SRC.glob("*.cpp"), *SRC.glob("include/*.h"), *(REPO / "ext" / "arena193").glob("*.cpp")]:
            for line in p.read_text(encoding="utf-8").splitlines():
                code = line.split("//")[0]
                self.assertNotRegex(code, r"0x80[0-5][0-9A-Fa-f]{5}\b", f"{p.name} : {line}")


if __name__ == "__main__":
    unittest.main()
