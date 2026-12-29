"""Phase 304 (docs/dc/424-essais-coups.md §1) : table de sauts ajoutée à une fonction de preuve qui n'en avait pas."""
import pathlib
import tempfile
import unittest

from common import REPO, tool
from test_code_machine import needs_build

PROOF, FUNC, ORIG = "tests/mwshc/units/battle_rules.cpp", "battle_rules_set_hide_target_reticle", "8C2446B4"
EXE = REPO / "decomp/build/disc/dp_address.dec"
CAS = " ".join(f"case {k}: v = {7 * k * k + 3}; break;" for k in range(8))


@unittest.skipUnless(EXE.exists(), "exécutable relié absent")
class TableDeSauts(unittest.TestCase):
    @needs_build
    def test_table_ajoutee(self):
        """Chaque entrée de la table vise la copie, jamais la fonction d'origine."""
        x = tool("extension")
        mp = x.load_module("make_patch")
        head = f'extern "C" void {FUNC}(BattleRules *r, unsigned char v) {{'
        spec = dict(proof=PROOF, func=FUNC, orig=ORIG, edits=[dict(find=head, replace=f"{head} switch (v) {{ {CAS} }}")])
        with tempfile.TemporaryDirectory() as d:
            name, data, rel, _n = x.proof_function(mp, mp.load_mwc(), EXE.read_bytes(), pathlib.Path(d), spec, "essai304")
        table = [r for r in rel if r[3] != 0]
        self.assertEqual(len(table), 8, "pas de table de sauts : l'essai ne prouve rien")
        for off, addr, sym, add in table:
            self.assertIsNone(addr)
            self.assertEqual(sym, "_essai304")
            self.assertLess(add, len(data))


if __name__ == "__main__":
    unittest.main()
