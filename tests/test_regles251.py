"""Phase 251 : règle GC 16, rares en quête hors ligne (ext/regles251, docs/dc/371)."""
import bisect
import csv
import json
import struct
import unittest

from common import tool

R = tool("regles250")
EXT = R.EP2 / "ext" / "regles251"
DEC = R.EP2 / "decomp"


class Rares(unittest.TestCase):
    def test_deux_copies_remplacees(self):
        """8C21A284 et sa copie dépliée 8C21A2E8 : recompilées de la preuve avec la même modification, détournées."""
        man = json.loads((EXT / "core.json").read_text(encoding="utf-8"))
        pf = {p["orig"]: p for p in man["proof_functions"]}
        self.assertEqual(sorted(pf), ["8C21A284", "8C21A2E8"])
        self.assertEqual(pf["8C21A284"]["edits"], pf["8C21A2E8"]["edits"])
        det = {h["at"]: h["target"] for h in man["hooks"] if h["kind"] == "detour"}
        self.assertEqual(det, {k: p["label"] for k, p in pf.items()})
        src = (DEC / pf["8C21A284"]["proof"]).read_text()
        for e in pf["8C21A284"]["edits"]:
            self.assertEqual(src.count(e["find"]), 1, e["find"])
        self.assertIn("ext251_rare_in_quest()", pf["8C21A284"]["edits"][1]["replace"])
        self.assertIn("!item_drop_in_challenge()", pf["8C21A284"]["edits"][1]["replace"])

    def test_pas_de_troisieme_copie(self):
        """cheater_flag (8C4EBD54) n'est lu par le butin que dans 8C21A284 et 8C21A2E8 ; 8C21A284 n'est appelée que par
        8C2199F0 (coffres) et 8C219B04 (ennemis)."""
        img = DEC / "build" / "relink" / "dp_address.relink.bin"
        if not img.exists():
            self.skipTest("relink absent (decomp/tools/relink.sh)")
        d = img.read_bytes()
        f = sorted((int(x["address"], 16), int(x["size"]), x["name"]) for x in csv.DictReader(open(DEC / "symbols" / "functions.csv")))
        st = [a for a, _s, _n in f]

        def owner(x):
            a, s, n = f[bisect.bisect_right(st, x) - 1]
            return n if x < a + s + 0x80 else "?"
        refs = {v: sorted({owner(0x8C010000 + i) for i in range(0, len(d) - 3, 4)
                           if struct.unpack_from("<I", d, i)[0] == v}) for v in (0x8C4EBD54, 0x8C21A284)}
        self.assertEqual(refs[0x8C4EBD54], ["cheat_files_mark_cheater", "item_drop_apply_mode_restrictions",
                                            "item_drop_rare_allowed", "qop_F8B6_check_for_hacking"])
        self.assertEqual(refs[0x8C21A284], ["item_drop_generate_box_item", "item_drop_generate_enemy_item"])

    def test_regle_16_hors_ligne(self):
        """La source lit regle(16) et la séquence hors ligne ; le module est lié par regles250."""
        s = (EXT / "regles251.cpp").read_text(encoding="utf-8")
        self.assertIn("return regle(16) && is_offline_game();", s)
        self.assertIn("// @sym 8C05BE5C is_offline_game", s)
        self.assertTrue((EXT / "include" / "regles.h").resolve() == R.HEADER.resolve())
        self.assertIn("regles251", R.MODULES)
        self.assertIn(16, R.usages()[0])


if __name__ == "__main__":
    unittest.main()
