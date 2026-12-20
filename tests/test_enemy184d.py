"""Phase 184, lot D : Ill Gill et Del Lily sur le DC. Essais qemu, mutations, liaison, données GC."""
import os
import shutil
import struct
import unittest

from common import REPO, needs, tool
from test_code_machine import WORK_B, extension, needs_build, quiet

SRC = REPO / "ext" / "enemy184d"
GC = REPO / "disc" / "extract" / "files"
LAB, PART, GSL = GC / "BattleParamEntry_lab.dat", GC / "particleentrya35.dat", GC / "gsl_jungle07.gsl"
SOUND = GC / "sound.bin"


@needs_build
class Essais(unittest.TestCase):
    def setUp(self):                                             # qemu laisse un fichier core là où il est lancé
        old = os.getcwd()
        os.chdir(WORK_B)
        self.addCleanup(os.chdir, old)

    def run_one(self, name, variant="gc", src=SRC):
        with quiet():
            return tool("enemy184d").selftest_one(WORK_B / name, variant, src)

    def test_selftest(self):
        for v in ("gc", "dc"):
            with self.subTest(v):
                r = self.run_one("s184d", v)
                self.assertIsInstance(r, tuple, r)
                cases, _stubs, want = r
                self.assertEqual([c for c, _ok in cases], list(range(1, want + 1)))
                self.assertEqual([c for c, ok in cases if not ok], [])

    def test_mutations(self):
        """Une ligne changée dans une copie : au moins un cas échoue (ou l'essai plante)."""
        for k, (name, old, new) in enumerate([
                ("illgill.cpp", "if (e->current_hp < e->max_hp * 0.25f)", "if (e->current_hp < e->max_hp * 0.75f)"),
                ("illgill.cpp", "p -= 50.0f;", "p -= 0.0f;"),
                ("illgill.cpp", "&& !(t->player_flags & 1) ? 4 : 1", "? 4 : 1"),
                ("illgill.cpp", "k * 2.0f);", "k);"),
                ("illgill.cpp", "k->frames = 180;", "k->frames = 90;"),
                ("lily.cpp", "a.hit.kind = 0;", "a.hit.kind = 0x10;"),
                ("lily.cpp", "e->flower_target->entity_id, 1);", "e->flower_target->entity_id, 0);"),
                ("lily.cpp", "(e->spheres[1].flags & ~1) | keep;", "e->spheres[1].flags;")]):
            with self.subTest(old):
                d = WORK_B / f"mut184d-{k}"
                shutil.copytree(SRC, d)
                text = (d / name).read_text()
                self.assertEqual(text.count(old), 1)
                (d / name).write_text(text.replace(old, new))
                r = self.run_one(f"s184d-{k}", "gc", d)
                if isinstance(r, tuple):
                    self.assertTrue([c for c, ok in r[0] if not ok])

    def test_liaison(self):
        """Extension seule : elle se lie, sans branchement, avec les fonctions attendues par l'intégration."""
        e = extension("enemy184d")
        self.assertEqual(e["hooks"], [])
        for c in ("illgill", "lily"):
            for n in ("create", "load_assets", "release_assets"):
                self.assertIn(f"_ext184d_{c}_{n}", e["sym"])
        self.assertLess(len(e["payload"]) + e["bss"] + 4 * 4 * (77 + 41) + 456, 22 * 1024)   # tables GC comprises


class Donnees(unittest.TestCase):
    def test_sons(self):
        m = tool("enemy184d")
        self.assertEqual((len(m.SE_ILL), len(m.SE_LILY), len(set(m.se_ids()))), (12, 9, 21))
        self.assertTrue(all(i >> 16 == 3 for i in m.se_ids()))
        ill, lily = m.se_bases()
        self.assertEqual(lily, ill + len(m.SE_ILL))
        self.assertLess((lily & 0xFFFF) + len(m.SE_LILY), 0x43)          # places libres de la banque 3 de la Tour

    @needs(SOUND)
    def test_sons_du_jeu(self):
        """Chaque id GC a un échantillon dans le jeu de sons de la Tour."""
        m = tool("enemy184d")
        from convert import musyx, sebank
        groups = musyx.read_sound_bin(SOUND.read_bytes())
        gt = musyx.GameTables((GC / "PsoV3.dol").read_bytes())
        self.assertEqual(gt.area_set[m.SE_AREA], m.SE_SET)
        for i in m.se_ids():
            self.assertTrue(len(sebank.gc_sfx_pcm(groups, gt.sfx_id(i, m.SE_SET))[0]), hex(i))

    @needs(LAB)
    def test_combat(self):
        m = tool("enemy184d")
        ill, lily = (m.bp_rows(LAB.read_bytes(), i) for i in (m.BP_ILL, m.BP_LILY))
        self.assertEqual([len(r) for r in ill + lily], [77] * 4 + [41] * 4)
        self.assertEqual([r[1] >> 16 for r in ill], [720, 1348, 1758, 3300])             # PV
        self.assertEqual([r[1] >> 16 for r in lily], [1100, 1853, 2290, 3300])
        self.assertEqual([(r[71], r[72]) for r in ill], [(1, 100), (2, 120), (3, 150), (4, 150)])
        self.assertEqual([struct.unpack("<f", struct.pack("<I", r[29]))[0] for r in lily], [500, 750, 1300, 2500])

    @needs(PART)
    def test_particules(self):
        rows = tool("enemy184d").particle_rows(PART.read_bytes())
        self.assertEqual([n for n, _w in rows], ["ill_tackle", "ill_kage_a", "ill_kage_b"])
        self.assertEqual([len(w) for _n, w in rows], [38] * 3)
        self.assertEqual([w[5] for _n, w in rows], [0xAB02C, 0xB71ED, 0xB71ED])

    @needs(GSL)
    def test_modeles(self):
        with quiet():
            out = tool("enemy184d").convert_models(GC, WORK_B)
        self.assertEqual({k: len(v) for k, v in out.items()},
                         {"/PSO/ZONE184D_ILLGILL.BML": 100416, "/PSO/ZONE184D_LILY.BML": 55904})


if __name__ == "__main__":
    unittest.main()
