"""Phase 313 (docs/dc/433-quetes-cote-de-nuit-image.md) : q216 et q239 dans l'image ; Rappy PNJ (0x45), PNJ 0x33 des jungles en
quête, règles d'objets des quêtes."""
import pathlib
import re
import struct
import tempfile
import unittest

from common import REPO, tool
from test_npc280 import TABLES, fake_zone154

SRC = REPO / "ext" / "npc313" / "npc313.cpp"
SRC280 = REPO / "ext" / "npc280" / "npc280.cpp"


class Branchement(unittest.TestCase):
    def test_configure(self):
        z, n = fake_zone154(), tool("npc313")
        with tempfile.TemporaryDirectory() as d:
            (pathlib.Path(d) / "zone154_tables.cpp").write_text(TABLES, encoding="utf-8")
            tool("npc280").configure(z, d)                    # ordre de zone249 : 280, puis 313 (quest320)
            n.configure(z, d)
            s = (pathlib.Path(d) / "zone154_tables.cpp").read_text(encoding="utf-8")
            with self.assertRaises(SystemExit):              # une seule fois
                n.configure(z, d)
        self.assertEqual(z.CREATE[-2:], [(0x33, "ext280_npc_enemy_create", 0), (0x45, "ext313_npc_lappy_create", 0)])
        self.assertEqual(z.ASSETS[-1], "ext313_npc_lappy")
        self.assertIn(0x45, z.TYPES)
        self.assertNotIn(0x45, z.enemy154b.FLYING)            # posé au sol, comme dans la Forêt
        self.assertEqual(z.INCLUDES[-1], n.EXT)
        self.assertIn("ext154_enemy_create[ENE_TEMPLE + 4]", s)
        self.assertIn("ext154_enemy_assets[ASSET_TEMPLE + 4]", s)
        self.assertIn("{ 0x45, (unsigned long)ext313_npc_lappy_create, 250000.0f, 0 },          // TObjNpcLappy", s)
        self.assertLess(s.index("ext313_npc_lappy_create, 250000"), s.index("{ 0xFFFF, 0, 250000.0f, 0 }"))
        self.assertLess(s.index("ext313_npc_lappy_load_assets, "), s.index("    { 0, 0 },"))
        self.assertIn("void ext313_npc_lappy_release_assets(void);", s)

    def test_source(self):
        """Classe du DC (fabrique de la Forêt), modèle du Rag Rappy ; quête et jungles ou Côte de nuit seulement."""
        s = SRC.read_text(encoding="utf-8")
        for a, nm in (("8C15DE84", "TObjNpcLappy_create"), ("8C05028C", "TObjEneLappy_load_assets"),
                      ("8C0503DC", "TObjEneLappy_release_assets"), ("8C4ED300", "is_in_quest")):
            self.assertIn(f"// @sym {a} {nm}", s)
        self.assertIn("v == VAR_NIGHT_COAST || (is_in_quest && v >= 0 && v <= VAR_JUNGLE_LAST)", s)
        self.assertIn("#define VAR_JUNGLE_LAST 5", s)
        self.assertNotIn("hooks", (REPO / "ext" / "npc313" / "ext.json").read_text(encoding="utf-8"))

    def test_pnj_33_jungles(self):
        """Phase 280 étendue : même règle que le Rappy ; le reste du PNJ (vtable, rendu vide) ne change pas."""
        s = SRC280.read_text(encoding="utf-8")
        self.assertIn("on280 = v == VAR_NIGHT_COAST || (is_in_quest && v >= 0 && v <= VAR_JUNGLE_LAST);", s)
        self.assertIn("// @sym 8C4ED300 is_in_quest", s)

    def test_fichiers(self):
        n = tool("npc313")
        self.assertEqual(n.FILES, ["bm_ene_lappy.bml", "re3_b_lappy_base_ao.pvm"])
        self.assertEqual(n.ULTIMATE, ["bm_ene_lappy_ap.bml", "re3_b_lappy_base_niji.pvm"])
        src = (REPO / "decomp" / "build" / "src" / "game" / "units" / "TObjEneLappy.c")
        if src.exists():                                     # noms lus par TObjEneLappy_load_assets
            t = src.read_text(encoding="utf-8", errors="replace")
            for nm in ("bm_ene_lappy_bml", "re3_b_lappy_base_ao_pvm", "bm_ene_lappy_ap_bml", "re3_b_lappy_base_niji_pvm"):
                self.assertIn(nm, t)


class Regles(unittest.TestCase):
    """Les règles de plus ne valent que le temps d'une quête de la phase 320 : le Labo et q201 n'en voient rien."""

    @classmethod
    def setUpClass(cls):
        cls.q = tool("quest320")

    def test_listes(self):
        self.assertEqual(self.q.ORDER[:2], [216, 239])                       # q494 en plus depuis la phase 315
        self.assertEqual(self.q.KEEP_313, [0x0024, 0x000C])
        self.assertEqual(set(self.q.SKIP_313), {0x0001, 0x0085, 0x0220})

    def test_patched_restaure(self):
        q = self.q
        z217, z152, z175, z182 = q.zone217, q.zone152, q.zone175, q.zone182
        before = (z217.Rules, dict(z217.SKIPPED), dict(z152.OBJECTS), dict(z175.RULES), dict(z182.RULES))
        with q.patched():
            self.assertEqual(set(q.SKIP_313) - set(z217.SKIPPED), set())
            with z217.Rules([0xFFFFFFFF] * 300):
                for t in q.KEEP_313:
                    self.assertEqual(z152.OBJECTS[t], (t, "keep"))
                    self.assertEqual(z175.RULES[t], (t, "keep"))
                    self.assertEqual(z182.RULES[t], (t, "keep"))
                self.assertEqual(z175.RULES[z217.COMPUTER][0], z217.COMPUTER)
                x = bytearray(0x44)
                struct.pack_into("<i", x, 0x34, 250)             # étiquette absente du script : 0
                z175.RULES[z217.COMPUTER][1](x)
                self.assertEqual(struct.unpack_from("<i", x, 0x34)[0], 0)
        after = (z217.Rules, dict(z217.SKIPPED), dict(z152.OBJECTS), dict(z175.RULES), dict(z182.RULES))
        self.assertEqual(before, after)

    def test_zone249_branche(self):
        s = (REPO / "tools" / "dc" / "zone249.py").read_text(encoding="utf-8")
        self.assertIn('_load("quest320").configure(work, gc)', s)
        self.assertTrue(re.search(r"carte299\.configure\(work, gc, zone154\).*\n.*\n.*quest320", s))


if __name__ == "__main__":
    unittest.main()
