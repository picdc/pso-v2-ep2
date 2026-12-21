"""Phase 193, lot 193a (docs/dc/313a-olga-forme1.md) : première forme d'Olga Flow sur le DC. Essais qemu, mutations, liaison,
données GC."""
import os
import re
import shutil
import struct
import unittest

from common import REPO, needs, tool
from test_code_machine import WORK_B, extension, needs_build, quiet

SRC = REPO / "ext" / "enemy193a"
GC = REPO / "disc" / "extract" / "files"
LAB, PART = (GC / n for n in ("BattleParamEntry_lab.dat", "particleentrya31.dat"))


@needs_build
class Essais(unittest.TestCase):
    def setUp(self):                                             # qemu laisse un fichier core là où il est lancé
        old = os.getcwd()
        os.chdir(WORK_B)
        self.addCleanup(os.chdir, old)

    def run_one(self, name, variant="gc", src=SRC, data=None):
        with quiet():
            return tool("enemy193a").selftest_one(WORK_B / name, variant, src, data)

    def assert_all(self, r):
        self.assertIsInstance(r, tuple, r)
        cases, _stubs, want = r
        self.assertEqual([c for c, _ok in cases], list(range(1, want + 1)))
        self.assertEqual([c for c, ok in cases if not ok], [])

    def test_selftest(self):
        for v in ("gc", "dc"):
            with self.subTest(v):
                self.assert_all(self.run_one("s193a", v))

    @needs(LAB)
    @needs(PART)
    def test_vraies_donnees(self):
        """Les combats simulés avec les particules et les paramètres du disque."""
        with quiet():
            text = tool("enemy193a").gc_data_source(LAB.read_bytes(), PART.read_bytes())
        p = WORK_B / "gc_data193a.cpp"
        p.write_text(text)
        self.assert_all(self.run_one("s193ar", "real", data=p))

    def test_mutations(self):
        """Une ligne changée dans une copie : au moins un cas échoue (ou l'essai plante)."""
        for k, (name, old, new) in enumerate([
                ("olga1.cpp", "        if (b->phase == PH_FINISHED)\n            b->e.entity_flags |= 0x800;\n", ""),
                ("olga1.cpp", "        ext193_uv_free(&b->uv[1]);\n", ""),
                ("olga1.cpp", "if (!ext193_normal() && ext193_child_ids_left(b->plot) >= 0x20)", "if (ext193_child_ids_left(b->plot) >= 0x20)"),
                ("olga1.cpp", "        timer(b, 90);\n        emit_on(b, 1);", "        timer(b, 60);\n        emit_on(b, 1);"),
                ("olga1.cpp", "                b->csn->flags |= 1;\n", ""),
                ("olga1.cpp", "    b->hist[0] = p;\n", ""),
                ("olga1_fx.cpp", "        if (m->counted)\n            ol_mine_dead();\n", ""),
                ("olga1_fx.cpp", "        for (long i = 0; i < 9; i++)\n            grav_stop(g, i);\n", ""),
                ("zanzo193.cpp", "        if (z->valid)\n            syFree_wrap(z->valid);\n", "")]):
            with self.subTest(old):
                d = WORK_B / f"mut193a-{k}"
                if d.exists():
                    shutil.rmtree(d)
                shutil.copytree(SRC, d)
                text = (d / name).read_text()
                self.assertEqual(text.count(old), 1)
                (d / name).write_text(text.replace(old, new))
                r = self.run_one(f"s193a-{k}", "gc", d)
                if isinstance(r, tuple):
                    self.assertTrue([c for c, ok in r[0] if not ok])
                else:
                    self.assertNotIn("sans bouchon", r)

    def test_liaison(self):
        """Extension seule : elle se lie, sans branchement, avec les fonctions attendues par le contrôleur."""
        e = extension("enemy193a")
        self.assertEqual(e["hooks"], [])
        for n in ("_ext193a_create", "_ext193a_finished", "_ext193a_position", "_ext193a_load_assets",
                  "_ext193a_release_assets", "_ext193_zanzo_create", "_ext193_zanzo_set"):
            self.assertIn(n, e["sym"])
        self.assertLess(len(e["payload"]) + e["bss"], 0xB000)


class Donnees(unittest.TestCase):
    def test_sons(self):
        m = tool("enemy193a")
        ids = m.se_ids()
        self.assertEqual((len(ids), len(set(ids))), (30, 30))
        self.assertLessEqual(m.SE_FIRST + len(ids), 0x80)        # sdShotPlay ignore les numéros au-delà de 0x7F
        h = (SRC / "include" / "olga1.h").read_text()
        self.assertIn(f"#define EXT193A_SE {0x30000 | m.SE_FIRST:#x}", h)
        enum = re.search(r"enum \{ (SE_GLIDE.*?), SE_N \};", h, re.S)[1]
        self.assertEqual(len(enum.split(",")), len(ids))

    def test_genres(self):
        """Ligne @part193a : 0x210 à 0x21E, dans l'ordre de la table propre (indice = genre - 0x210)."""
        m = tool("enemy193a")
        ids = [int(x, 16) for x in m.tag("part193a", "olga1_fx.cpp")]
        self.assertEqual(ids, list(range(0x210, 0x210 + m.PART_N)))
        self.assertIn(f"#define EXT193A_PTCL_N {m.PART_N}", (SRC / "include" / "olga1.h").read_text())

    def test_episode1(self):
        """Aucune adresse ni donnée d'épisode 1 réécrite : pas de branchement, pas de mot écrit dans le jeu."""
        for j in ("core.json", "ext.json", "repli.json"):
            self.assertNotIn("hooks", (SRC / j).read_text())

    @needs(LAB)
    def test_combat(self):
        rows = tool("enemy193a").bp_rows(LAB.read_bytes())
        self.assertEqual([len(r) for r in rows], [94] * 4)
        self.assertEqual([struct.unpack("<9I", struct.pack("<9I", *r[:9])) and struct.unpack("<18H", struct.pack("<9I", *r[:9]))[3]
                          for r in rows], [4900, 6300, 8100, 10000])
        self.assertEqual([struct.unpack("<f", struct.pack("<I", r[58]))[0] for r in rows], [770, 1100, 1690, 2700])
        self.assertEqual([r[64] for r in rows], [210, 240, 300, 300])          # seuil de la descente (0x2B i0)

    @needs(PART)
    def test_particules(self):
        rows = tool("enemy193a").particle_rows(PART.read_bytes())
        self.assertEqual([len(w) for _n, w in rows], [38] * 15)
        self.assertEqual(rows[0][0], "pf01_fly")
        self.assertTrue(all(n.startswith(("pf01_", "pf1_")) for n, _w in rows))


if __name__ == "__main__":
    unittest.main()
