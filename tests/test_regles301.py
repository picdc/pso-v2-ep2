"""Phase 301 (docs/dc/421-recul-joueur.md) : règle 5, recul du joueur touché. Sans émulateur."""
import json
import struct
import sys
import unittest

from common import REPO

EXT = REPO / "ext/regles301"
DEC = REPO / "decomp/build/disc/dp_address.dec"
LOAD = 0x8C010000


class Regle5(unittest.TestCase):
    def setUp(self):
        self.m = json.loads((EXT / "core.json").read_text(encoding="utf-8"))

    def test_mots(self):
        """Quatre mots des réserves de constantes des deux mises à jour : vitesse / 2 et passage."""
        h = {x["at"]: (x["target"], x["expect"]) for x in self.m["hooks"]}
        self.assertEqual(h, {"8C1EEB78": ("ext301_halve", "8C0259F8"), "8C1EF0C0": ("ext301_halve", "8C0259F8"),
                             "8C1EEB80": ("ext301_displace_with_collision", "8C025C50"),
                             "8C1EF0C8": ("ext301_displace_with_collision", "8C025C50")})
        if not DEC.exists():
            self.skipTest("exécutable relié absent")
        exe = DEC.read_bytes()
        for at, (_t, exp) in h.items():
            self.assertEqual(struct.unpack_from("<I", exe, int(at, 16) - LOAD)[0], int(exp, 16), at)

    def test_motifs_uniques(self):
        """Chaque motif des copies recompilées est présent une seule fois dans sa preuve."""
        for pf in self.m["proof_functions"]:
            src = (REPO / "decomp" / pf["proof"]).read_text(encoding="utf-8")
            for e in pf["edits"]:
                self.assertEqual(src.count(e["find"]), 1, (pf["func"], e["find"][:60]))

    def test_regle(self):
        src = (EXT / "regles301.cpp").read_text(encoding="utf-8")
        self.assertEqual(src.count("regle(5)"), 3)
        self.assertIn("regles301", (REPO / "tools/dc/regles250.py").read_text(encoding="utf-8"))
        self.assertTrue((EXT / "include/regles.h").is_symlink())
        row = [l for l in (REPO / "docs/dc/370-regles-gc.md").read_text(encoding="utf-8").splitlines()
               if l.startswith("| 5 |")]
        self.assertEqual(len(row), 1)
        self.assertIn("301", row[0])
        self.assertIn("8C1EEB58", row[0])

    def test_sphere_touchee(self):
        """Le sens du contact vient de la sphère touchée (8C052AAC), pas de la position du monstre."""
        r = self.m["proof_functions"][1]["edits"][1]["replace"]
        self.assertIn("&h->world.x, h->flags", r)
        self.assertNotIn("&o->pos);\n", r.split("collision_sphere_list_test")[1])


if __name__ == "__main__":
    unittest.main()
