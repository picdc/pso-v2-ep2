"""Phase 168, lot A (docs/dc/280-gal-gryphon.md) : Gal Gryphon sur le DC. Essais qemu, mutations, liaison, données GC."""
import os
import shutil
import struct
import sys
import unittest

from common import REPO, needs, tool
from test_code_machine import WORK_B, extension, needs_build, quiet

SRC = REPO / "ext" / "enemy168"
GC = REPO / "disc" / "extract" / "files"
LAB, PART, BML, DOL = (GC / n for n in ("BattleParamEntry_lab.dat", "particleentrya30.dat", "bm_boss5_gryphon.bml",
                                        "PsoV3.dol"))


@needs_build
class Essais(unittest.TestCase):
    def setUp(self):                                             # qemu laisse un fichier core là où il est lancé
        old = os.getcwd()
        os.chdir(WORK_B)
        self.addCleanup(os.chdir, old)

    def run_one(self, name, variant="gc", src=SRC, data=None):
        with quiet():
            return tool("enemy168").selftest_one(WORK_B / name, variant, src, data)

    def assert_all(self, r):
        self.assertIsInstance(r, tuple, r)
        cases, _stubs, want = r
        self.assertEqual([c for c, _ok in cases], list(range(1, want + 1)))
        self.assertEqual([c for c, ok in cases if not ok], [])

    def test_selftest(self):
        for v in ("gc", "dc"):
            with self.subTest(v):
                self.assert_all(self.run_one("s168", v))

    @needs(LAB)
    @needs(PART)
    @needs(DOL)
    def test_vraies_donnees(self):
        """Quatre combats simulés avec les scripts, les particules et les paramètres du disque."""
        with quiet():
            text = tool("enemy168").gc_data_source(LAB.read_bytes(), PART.read_bytes(), DOL.read_bytes())
        p = WORK_B / "gc_data168.cpp"
        p.write_text(text)
        self.assert_all(self.run_one("s168r", "real", data=p))

    def test_mutations(self):
        """Une ligne changée dans une copie : au moins un cas échoue (ou l'essai plante)."""
        for k, (name, old, new) in enumerate([
                ("gryphon.cpp", "e->pos.y = 180.0f - f * f * 115.0f / 484.0f;", "e->pos.y = 190.0f - f * f * 115.0f / 484.0f;"),
                ("gryphon.cpp", "gry_desc(&d, 0, 10.0f, 35.0f, 10.0f);", "return;"),
                ("gryphon.cpp", "n = gry_horns[lv] <= gry_rand() ? 5 : 7;", "n = gry_horns[lv] >= gry_rand() ? 5 : 7;"),
                ("gryphon.cpp", "quest_flag_set_or_send(0x52);", ""),
                ("gryphon.cpp", "s[0].r0 = 110.0f;", "s[0].r0 = 10.0f;"),
                ("gryphon.cpp", "        gry_drop((void **)&e->horns[1]);\n", ""),
                ("gryphon_fx.cpp", "    if (len < 0.5f)", "    if (len < 0.0f)"),
                ("gryphon_fx.cpp", "    tornado_create(s->boss, &s->at, s->target_id);\n", ""),
                ("gryphon_fx.cpp", "    entity_list_remove(c);\n", ""),
                ("gryphon.cpp", "    e->rnd = c->seed;\n", ""),                             # phase 367 : deux consoles
                ("gryphon.cpp", "        if (e->target_id != e->net_target)          // en", "        if (0)          // en"),
                ("gryphon.cpp", "        e->pos.x = x;\n        e->pos.z = z;\n", ""),
                ("gryphon.cpp", "e->action >= &e->actions[1] && leads())", "e->action >= &e->actions[1])"),
                ("gryphon.cpp", "            gry_set_intro_end(e);                   // la", "            // la"),
                ("gryphon.cpp", "        long mine = e->phase != 4 && leads();", "        long mine = leads();"),
                ("gryphon.cpp", "        if (mine && ++net_beat >= NET_BEAT)\n            gry_send(e, 0, GC_TARGET);\n", ""),
                ("include/chief.h", "    if (chief_slot < 0 || !chief_here(chief_slot))\n", "")]):
            with self.subTest(old):
                d = WORK_B / f"mut168-{k}"
                shutil.copytree(SRC, d)
                text = (d / name).read_text()
                self.assertEqual(text.count(old), 1)
                (d / name).write_text(text.replace(old, new))
                r = self.run_one(f"s168-{k}", "gc", d)
                if isinstance(r, tuple):
                    self.assertTrue([c for c, ok in r[0] if not ok])
                else:
                    self.assertNotIn("sans bouchon", r)

    def test_liaison(self):
        """Extension seule : elle se lie, sans branchement, avec les fonctions attendues par l'intégration."""
        e = extension("enemy168")
        self.assertEqual(e["hooks"], [])
        for n in ("_ext168_gryphon_create", "_ext168_gryphon_load_assets", "_ext168_gryphon_release_assets", "_ext168_arena",
                  "_ext168_gryphon_get", "_ext168_gryphon_get_camera_points"):
            self.assertIn(n, e["sym"])
        self.assertLess(len(e["payload"]) + e["bss"], 0xB800)


class Donnees(unittest.TestCase):
    def test_sons(self):
        m = tool("enemy168")
        ids = m.se_ids()
        self.assertEqual(len(ids), 20)
        self.assertEqual(len(set(ids)), 20)
        self.assertTrue(all(i >> 16 == 0x4003 for i in ids))
        self.assertLessEqual(m.SE_FIRST + len(ids), 0x80)        # sdShotPlay ignore les numéros au-delà de 0x7F
        self.assertIn(f"#define EXT168_SE {0x30000 | m.SE_FIRST:#x}", (SRC / "include" / "enemy168.h").read_text())

    @needs(LAB)
    def test_combat(self):
        rows = tool("enemy168").bp_rows(LAB.read_bytes())
        self.assertEqual([len(r) for r in rows], [113] * 4)
        self.assertEqual([r[1] >> 16 for r in rows], [7000, 9500, 11500, 13600])        # PV
        self.assertEqual([struct.unpack("<f", struct.pack("<I", r[-12]))[0] for r in rows], [579, 1100, 1440, 3200])
        self.assertEqual([r[-2] for r in rows], [0, 2, 4, 6])                           # niveau des scripts

    @needs(PART)
    def test_particules(self):
        rows = tool("enemy168").particle_rows(PART.read_bytes())
        self.assertEqual([len(w) for _n, w in rows], [38] * 38)
        self.assertNotIn(0xBFDF7, [w[5] for _n, w in rows])                             # effet absent du DC

    @needs(DOL)
    def test_scripts(self):
        first, rows = tool("enemy168").script_rows(DOL.read_bytes())
        self.assertEqual((len(first), len(rows)), (29, 188))
        self.assertEqual([r[0] for r in rows[first[0x1B]:first[0x1C]]], [0x1E, 6, 5, 0x22])     # mort très haut
        self.assertEqual(rows[first[0x10]][1], 150 << 16 | 270)                         # marche : 270 images + 0..150

    @needs(BML)
    def test_modele(self):
        with quiet():
            out = tool("enemy168").convert_models(GC, WORK_B)
        self.assertEqual(list(out), ["/PSO/ZONE168_GRYPHON.BML", "/PSO/ZONE168_GRINTRO.BML"])
        sys.path.insert(0, str(REPO / "tools"))
        from convert import bml
        ents = [bml.read(d, False).entries for d in out.values()]
        self.assertEqual([len(e) for e in ents], [28, 1])
        self.assertLessEqual(max(x.dsize for x in ents[0]), 0x40000)                    # tampon du chargeur DC
        self.assertEqual([(x.name, x.dsize) for x in ents[1]], [("op_boss5_s_body.njm", 448996)])


if __name__ == "__main__":
    unittest.main()
