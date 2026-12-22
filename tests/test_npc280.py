"""Phase 280 (docs/dc/365-pnj-cote-de-nuit.md) : TObjNpcEnemy (0x33) dans la zone 0x12 ; les PNJ équipiers (npc170) intacts."""
import json
import re
import types
import unittest

from common import REPO, tool

SRC = REPO / "ext" / "npc280" / "npc280.cpp"
TABLES = """struct CE154 { unsigned long type; unsigned long create; float distance; unsigned long children; };
struct AE154 { unsigned long load; unsigned long release; };
CE154 ext154_enemy_create[ENE_TEMPLE + 2] = {
    { 0xD4, (unsigned long)ext154b_berill_create, 250000.0f, 4 },
    { 0xFFFF, 0, 250000.0f, 0 },
};
AE154 ext154_enemy_assets[ASSET_TEMPLE + 2] = {
    { (unsigned long)ext154b_berill_load_assets, (unsigned long)ext154b_berill_release_assets },
    { 0, 0 },
};
"""


def n():
    return tool("npc280")


def fake_zone154():
    return types.SimpleNamespace(CREATE=[(0xD4, "ext154b_berill_create", 4)], ASSETS=["ext154b_berill"], TYPES={},
                                 VARIANTS={}, INSTANCE={}, INCLUDES=[], enemy154b=types.SimpleNamespace(FLYING={0xD9}))


class Branchement(unittest.TestCase):
    def test_configure(self):
        import tempfile
        import pathlib
        z = fake_zone154()
        with tempfile.TemporaryDirectory() as d:
            (pathlib.Path(d) / "zone154_tables.cpp").write_text(TABLES, encoding="utf-8")
            n().configure(z, d)
            s = (pathlib.Path(d) / "zone154_tables.cpp").read_text(encoding="utf-8")
            with self.assertRaises(SystemExit):              # une seule fois
                n().configure(z, d)
        self.assertEqual(z.CREATE[-1], (0x33, "ext280_npc_enemy_create", 0))
        self.assertEqual(z.ASSETS[-1], "ext280_npc_enemy")
        self.assertIn(0x33, z.TYPES)
        self.assertIn(0x33, z.enemy154b.FLYING)
        self.assertEqual(z.INCLUDES, [n().EXT])
        self.assertIn("ext154_enemy_create[ENE_TEMPLE + 3]", s)
        self.assertIn("ext154_enemy_assets[ASSET_TEMPLE + 3]", s)
        self.assertIn("{ 0x33, (unsigned long)ext280_npc_enemy_create, 250000.0f, 0 },", s)
        self.assertIn("{ (unsigned long)ext280_npc_enemy_load_assets, (unsigned long)ext280_npc_enemy_release_assets },", s)
        self.assertLess(s.index("ext280_npc_enemy_create, 250000"), s.index("{ 0xFFFF, 0, 250000.0f, 0 }"))
        self.assertLess(s.index("ext280_npc_enemy_load_assets, "), s.index("    { 0, 0 },"))

    def test_source(self):
        """Fabrique de la ville (TObjNpcMaleBase), vtable recopiée (100 mots), rendu et ombres vides ; Côte de nuit seulement."""
        s = SRC.read_text(encoding="utf-8")
        self.assertIn("// @sym 8C11FBC0 TObjNpcMaleBase_create", s)
        self.assertIn("// @sym 8C275D38 vtable_TObjNpcMaleBase", s)
        self.assertIn("#define VT_WORDS 100", s)
        self.assertIn("vt280[2 + 2] = (void *)nothing280;", s)
        self.assertIn("vt280[2 + 3] = (void *)nothing280;", s)
        self.assertIn("#define VAR_NIGHT_COAST 27", s)
        self.assertNotIn("vtable_TObjNpcMaleBase[i] =", s)        # la vtable du jeu n'est jamais écrite

    def test_zone249_branche(self):
        s = (REPO / "tools" / "dc" / "zone249.py").read_text(encoding="utf-8")
        self.assertIn("npc280.configure(zone154, work)", s)
        self.assertNotIn("ENEMY_SKIP", s)                           # les deux PNJ de q201 sont gardés


class Equipiers(unittest.TestCase):
    """Les PNJ équipiers de la phase 170 (TNpcPlayer) ne partagent rien avec la phase 280."""

    def test_aucun_mot_commun(self):
        m = json.loads(n().EXT.read_text(encoding="utf-8"))
        self.assertEqual(m.get("hooks", []), [])                   # aucun mot du jeu : seulement les tables de la zone 0x12
        npc170 = tool("npc170")
        words = {a for a, *_ in npc170.HOOKS}
        self.assertTrue(words)
        s = SRC.read_text(encoding="utf-8")
        syms = {int(a, 16) for a in re.findall(r"// @sym ([0-9A-F]{8})", s)}
        self.assertFalse(words & syms)
        self.assertNotIn(0x8C275D38, words)                         # vtable de TObjNpcMaleBase : celle de TNpcPlayer est ailleurs
        self.assertTrue(all(not (0x8C275D38 <= a < 0x8C275D38 + 400) for a in words))

    def test_code_a_part(self):
        """Le code de 170 est dans la page 0 (CODE_AT) ; celui de 280 dans l'extension (8CF80000..8CFFFC00)."""
        npc170 = tool("npc170")
        m = json.loads(n().EXT.read_text(encoding="utf-8"))
        self.assertLess(npc170.CODE_AT, int(m["base"], 16))


if __name__ == "__main__":
    unittest.main()
