"""Phase 167, lot A (docs/dc/277-gi-gue.md) : Gi Gue sur le DC. Essais qemu, mutations, liaison, données GC."""
import os
import shutil
import struct
import unittest

from common import REPO, needs, tool
from test_code_machine import WORK_B, extension, needs_build, quiet

SRC = REPO / "ext" / "enemy167a"
GC = REPO / "disc" / "extract" / "files"
LAB, PART, GSL = GC / "BattleParamEntry_lab.dat", GC / "particleentrya23.dat", GC / "gsl_jungle05.gsl"


@needs_build
class Essais(unittest.TestCase):
    def setUp(self):                                             # qemu laisse un fichier core là où il est lancé
        old = os.getcwd()
        os.chdir(WORK_B)
        self.addCleanup(os.chdir, old)

    def run_one(self, name, variant="gc", src=SRC):
        with quiet():
            return tool("enemy167a").selftest_one(WORK_B / name, variant, src)

    def test_selftest(self):
        for v in ("gc", "dc"):
            with self.subTest(v):
                r = self.run_one("s167a", v)
                self.assertIsInstance(r, tuple, r)
                cases, _stubs, want = r
                self.assertEqual([c for c, _ok in cases], list(range(1, want + 1)))
                self.assertEqual([c for c, ok in cases if not ok], [])

    def test_mutations(self):
        """Une ligne changée dans une copie : au moins un cas échoue (ou l'essai plante)."""
        for k, (old, new) in enumerate([
                ("if (++e->shot_count < 3) {", "if (++e->shot_count < 4) {"),
                ("e->timer = e->attack_frames < 41 ? 40", "e->timer = e->attack_frames < 41 ? 30"),
                ("    e->phase = 0;                                         // le parent", "    // le parent"),
                ("a <= (e->view_angle >> 1)", "a <= e->view_angle"),
                ("e->prev_hp - e->hp > (e->prev_hp >> 2)", "e->prev_hp - e->hp > (e->prev_hp >> 1)")]):
            with self.subTest(old):
                d = WORK_B / f"mut167a-{k}"
                shutil.copytree(SRC, d)
                text = (d / "gigue.cpp").read_text()
                self.assertEqual(text.count(old), 1)
                (d / "gigue.cpp").write_text(text.replace(old, new))
                r = self.run_one(f"s167a-{k}", "gc", d)
                if isinstance(r, tuple):
                    self.assertTrue([c for c, ok in r[0] if not ok])

    def test_liaison(self):
        """Extension seule : elle se lie, sans branchement, avec les fonctions attendues par l'intégration."""
        e = extension("enemy167a")
        self.assertEqual(e["hooks"], [])
        for n in ("_ext167a_gigue_create", "_ext167a_gigue_load_assets", "_ext167a_gigue_release_assets"):
            self.assertIn(n, e["sym"])
        self.assertLess(len(e["payload"]) + e["bss"], 0x5C00)


class Donnees(unittest.TestCase):
    def test_sons(self):
        ids = tool("enemy167a").se_ids()
        self.assertEqual(len(ids), 10)
        self.assertEqual(len(set(ids)), 10)
        self.assertTrue(all(i >> 16 == 3 for i in ids))

    @needs(LAB)
    def test_combat(self):
        rows = tool("enemy167a").bp_rows(LAB.read_bytes())
        self.assertEqual([len(r) for r in rows], [41] * 4)
        self.assertEqual([r[1] >> 16 for r in rows], [880, 1560, 1982, 3700])           # PV
        self.assertEqual([r[35] for r in rows], [399, 720, 1120, 3310])                 # puissance du missile
        self.assertEqual({struct.unpack("<f", struct.pack("<I", r[11]))[0] for r in rows}, {300.0})

    @needs(PART)
    def test_particules(self):
        m = tool("enemy167a")
        rows = m.particle_rows(PART.read_bytes())
        self.assertEqual([len(w) for _n, w in rows], [38] * 6)
        self.assertEqual([w[5] for _n, w in rows], [0xAB02C, 0xAB05F, 0xAB00E, 0xAB077, 0xB71F7, 0xAAFC8])

    @needs(GSL)
    def test_modele(self):
        with quiet():
            out = tool("enemy167a").convert_models(GC, WORK_B)
        self.assertEqual(list(out), ["/PSO/ZONE167A_GIGUE.BML"])
        self.assertEqual(len(out["/PSO/ZONE167A_GIGUE.BML"]), 91296)


if __name__ == "__main__":
    unittest.main()
