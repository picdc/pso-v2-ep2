"""Phase 193 (docs/dc/313-olga-flow.md) : contrôleur d'Olga Flow, son arène et l'outil de zone. Liaison et contrôles statiques."""
import re
import struct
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
        for n in ("_ext193_plot_create", "_ext193_load_assets", "_ext193_release_assets", "_ext193_tube_create", "_ext338_effects_load", "_ext338_effects_release"):
            self.assertIn(n, e["sym"])
        self.assertLess(len(e["payload"]) + e["bss"], 0x4800)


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

    def test_particules(self):
        """Phase 338 : quatre images de particules, dans l'ordre des places prêtées, sous le nom que lit le module."""
        z = tool("zone193")
        s = (SRC / "effets338.cpp").read_text(encoding="utf-8")
        lent = re.search(r"ext338_lent\[N\] = \{ ([\d, ]+) \}", s)[1].split(",")
        self.assertEqual((len(lent), len(z.FX_IDS)), (4, 4))
        self.assertEqual(re.search(r'LoadPvmFileTls\("(\w+\.pvm)"\)', s)[1].upper(), z.FX_OUT.rsplit("/", 1)[1])
        gc = REPO / "disc" / "extract" / "files"
        if not (gc / "effect_nt.gvm").exists():
            self.skipTest("fichiers GC absents")
        from convert import pvr
        pvm = pvr.read_pvm(z.effects(gc, lambda *_: None)[z.FX_OUT])
        self.assertEqual([e["gbix"] for e in pvm.entries], z.FX_IDS)
        # genre de la place : planche (…16) ou image entière (…01), sorte (r : tournante), demi-taille d'une vignette
        look = [tuple(float(v) for v in m) for m in re.findall(r"\{ (\d+), (\d), ([\d.]+)f \}", s)]
        want = []
        for e, t in zip(pvm.entries, pvm.textures()):
            name, sheet = e["name"], e["name"].endswith("16")
            size = pvr.to_rgba(pvr.parse_pvrt(t))[0]
            want.append((16.0 if sheet else 1.0, 4.0 if name[-3] == "r" else 3.0, size / (8 if sheet else 2)))
        self.assertEqual(look, want)
        ram = REPO / "decomp" / "dumps" / "pso-ram.bin"
        if ram.exists():                                     # les places prêtées du jeu sont de ce genre
            d = ram.read_bytes()
            ids = struct.unpack_from("<55I", d, 0x47F8A4)
            rows = [struct.unpack_from("<10I", d, 0x2FB91C + 0x28 * ids.index(int(x))) for x in lent]
            self.assertEqual([(r[2], r[8]) for r in rows], [(int(a), int(b)) for a, b, _c in look])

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

    def test_formes_des_demos(self):
        """Phase 488 (doc 634) : ce que dessine une démo est dans le fichier de la forme chargée, pas une doublure sans texture."""
        z = tool("zone193")
        noms, mvts = z.descriptor("plot193.cpp", "model_names["), z.descriptor("plot193.cpp", "motion_names[")
        s = (SRC.parent / "enemy193c" / "demos193c.cpp").read_text(encoding="utf-8")
        parts = re.split(r"^(?:void|void \*)\s*\*?ext193c_demo(\d+)\(void \*plot", s, flags=re.M)
        forme, vus = {"10": 1, "11": 1, "15": 2, "20": 2, "21": 2}, 0
        for n, corps in zip(parts[1::2], parts[2::2]):
            for a, b in re.findall(r"part_set\(&d->[\w\[\]]+, (\d+), (\d+)\);", corps):
                vus += 1
                for nom in (noms[int(a)], mvts[int(b)]):
                    self.assertIn(z.form_of(nom), (0, forme[n]), f"démo {n} : {nom}")
        self.assertEqual(vus, s.count("part_set(&d->"))
        self.assertGreaterEqual(vus, 15)

    def test_experience(self):
        """Phase 488 (doc 634) : qui donne l'expérience a reçu des statistiques ; sinon le jeu la lit à l'adresse 0x1C."""
        donne = re.compile(r"^\s+enemy_award_exp(?:_and_request_drop|erience)\(", re.M)
        recoit = re.compile(r"^\s+(?:TObjEnemy_(?:init|set)_battle_params|ext193b_stats)\(", re.M)
        vus = [f for f in sorted((SRC.parent).glob("*/*.cpp")) if "selftest" not in f.name
               and donne.search(f.read_text(encoding="utf-8"))]
        self.assertGreaterEqual(len(vus), 6)
        for f in vus:
            self.assertRegex(f.read_text(encoding="utf-8"), recoit, str(f))

    def test_intact(self):
        """Aucune adresse du DOL GC dans le code (8xxxxxxx hors 8C), sauf en commentaire."""
        for p in [*SRC.glob("*.cpp"), *SRC.glob("include/*.h"), *(REPO / "ext" / "arena193").glob("*.cpp")]:
            for line in p.read_text(encoding="utf-8").splitlines():
                code = line.split("//")[0]
                self.assertNotRegex(code, r"0x80[0-5][0-9A-Fa-f]{5}\b", f"{p.name} : {line}")


if __name__ == "__main__":
    unittest.main()
