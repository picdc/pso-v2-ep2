"""Phase 173, lot A (docs/dc/286-barba-ray.md) : Barba Ray sur le DC. Essais qemu, mutations, liaison, données GC."""
import os
import re
import shutil
import struct
import sys
import unittest

from common import REPO, needs, tool
from test_code_machine import WORK_B, extension, needs_build, quiet

SRC = REPO / "ext" / "enemy173"
GC = REPO / "disc" / "extract" / "files"
LAB, PART, BML, DOL = (GC / n for n in ("BattleParamEntry_lab.dat", "particleentrya32.dat", "bm_boss7_de_rol_le_c.bml",
                                        "PsoV3.dol"))


@needs_build
class Essais(unittest.TestCase):
    def setUp(self):                                             # qemu laisse un fichier core là où il est lancé
        old = os.getcwd()
        os.chdir(WORK_B)
        self.addCleanup(os.chdir, old)

    def run_one(self, name, variant="gc", src=SRC, data=None):
        with quiet():
            return tool("enemy173").selftest_one(WORK_B / name, variant, src, data)

    def assert_all(self, r):
        self.assertIsInstance(r, tuple, r)
        cases, _stubs, want = r
        self.assertEqual([c for c, _ok in cases], list(range(1, want + 1)))
        self.assertEqual([c for c, ok in cases if not ok], [])

    def test_selftest(self):
        for v in ("gc", "dc"):
            with self.subTest(v):
                self.assert_all(self.run_one("s173", v))

    @needs(LAB)
    @needs(PART)
    @needs(DOL)
    def test_vraies_donnees(self):
        """Quatre combats simulés avec les scripts, les particules et les paramètres du disque."""
        with quiet():
            text = tool("enemy173").gc_data_source(LAB.read_bytes(), PART.read_bytes(), DOL.read_bytes())
        p = WORK_B / "gc_data173.cpp"
        p.write_text(text)
        self.assert_all(self.run_one("s173r", "real", data=p))

    def test_mutations(self):
        """Une ligne changée dans une copie : au moins un cas échoue (ou l'essai plante)."""
        for k, (name, old, new) in enumerate([
                ("barba.cpp", "    if (t->traveled > t->distance)\n        t->traveled = t->distance;\n", ""),
                ("barba.cpp", "            o->evalflags = saved[i];", "            ;"),
                ("barba.cpp", "quest_flag_set_or_send(0x4C);", ""),
                ("barba.cpp", "    b->body -= (long)((float)damage * 0.5f);", "    b->body -= damage;"),
                ("barba.cpp", "        IntList_dtor(b->hit_list, 1);\n", ""),
                ("barba.cpp", "    use_attack(b, AT_BODY);\n", ""),
                ("barba.cpp", "        b->script_index = 1;\n", "        b->script_index = 0;\n"),
                ("barba_fx.cpp", "    if (l->length >= 500.0f) {", "    if (l->length >= 900.0f) {"),
                ("barba_fx.cpp", "        br_drop(&e->ptcl);\n        br_free(e, del);", "        br_free(e, del);"),
                ("barba.cpp", "        br_fx_release();                            // gouttes libres\n", ""),
                ("crawfish.cpp", "        c->victims |= 1 << i;\n", ""),
                ("crawfish.cpp", "        taken[n] = 1;", "        taken[n] = 0;"),
                ("barba.cpp", "static void set_phase(Barba *b, long p) {\n    if (!leads())\n        return;\n", "static void set_phase(Barba *b, long p) {\n"),
                ("include/chief.h", "    if (chief_slot < 0 || !chief_here(chief_slot))\n", ""),       # phase 366b : le chef revient
                ("barba.cpp", "    b->body = c->body; ", "    "),
                ("barba.cpp", "    b->param = script()[c->rank].param;\n", ""),
                ("barba.cpp", "            br_joint_break(b->joints[i]);\n", "            ;\n"),
                ("barba.cpp", "#define RESEND 150", "#define RESEND 90000"),
                ("barba.cpp", " && p == br_player(p->entity_id)", "")]):
            with self.subTest(old):
                d = WORK_B / f"mut173-{k}"
                shutil.copytree(SRC, d)
                text = (d / name).read_text()
                self.assertEqual(text.count(old), 1)
                (d / name).write_text(text.replace(old, new))
                r = self.run_one(f"s173-{k}", "gc", d)
                if isinstance(r, tuple):
                    self.assertTrue([c for c, ok in r[0] if not ok])
                else:
                    self.assertNotIn("sans bouchon", r)

    def test_liaison(self):
        """Extension seule : elle se lie, sans branchement, avec les fonctions attendues par l'intégration."""
        e = extension("enemy173")
        self.assertEqual(e["hooks"], [])
        for n in ("_ext173_barba_create", "_ext173_barba_load_assets", "_ext173_barba_release_assets"):
            self.assertIn(n, e["sym"])
        self.assertLess(len(e["payload"]) + e["bss"], 0xDC00)


class Donnees(unittest.TestCase):
    def test_intact(self):
        """Aucune référence au code ni aux données de De Rol Le, sauf la case d'objet rare."""
        for p in [*SRC.glob("*.cpp"), *SRC.glob("include/*.h")]:
            for line in p.read_text().splitlines():
                if line.lstrip().startswith("// @sym"):
                    self.assertNotIn("TBoss2", line)
                    self.assertNotIn("boss2", line)

    def test_sons(self):
        m = tool("enemy173")
        ids = m.se_ids()
        self.assertEqual(len(ids), 21)
        self.assertEqual(len(set(ids)), 21)
        self.assertTrue(all(i >> 16 == 0x4003 for i in ids))
        self.assertLessEqual(m.SE_FIRST + len(ids), 0x80)        # sdShotPlay ignore les numéros au-delà de 0x7F
        self.assertIn(f"#define EXT173_SE {0x30000 | m.SE_FIRST:#x}", (SRC / "include" / "enemy173.h").read_text())
        enum = re.search(r"enum \{ (SE_SPARK.*?) \};", (SRC / "include" / "barba.h").read_text(), re.S)[1]
        self.assertEqual(len(enum.split(",")), len(ids))

    @needs(LAB)
    def test_combat(self):
        rows = tool("enemy173").bp_rows(LAB.read_bytes())
        self.assertEqual([len(r) for r in rows], [164] * 4)
        self.assertEqual([tuple(r[134:137]) for r in rows],                              # corps, articulation, carapace
                         [(2000, 950, 1600), (3200, 1800, 2400), (5500, 2700, 3600), (7700, 3200, 5000)])
        self.assertEqual([struct.unpack("<f", struct.pack("<I", r[128]))[0] for r in rows], [250, 720, 1300, 2400])

    @needs(PART)
    def test_particules(self):
        rows = tool("enemy173").particle_rows(PART.read_bytes())
        self.assertEqual([len(w) for _n, w in rows], [38] * 22)
        self.assertTrue(all(n.startswith(("boss7_", "boss07_")) for n, _w in rows))

    @needs(DOL)
    def test_scripts(self):
        first, rows, forms, places = tool("enemy173").script_rows(DOL.read_bytes())
        self.assertEqual((first, len(rows)), ([0, 68, 155, 243, 340], 340))

        for a, b in zip(first, first[1:]):                       # une entrée de démo, puis une boucle fermée
            self.assertEqual(rows[a][0], 1)
            self.assertIn(0x45, [r[0] for r in rows[a:b]])
            self.assertNotIn(1, [r[0] for r in rows[a + 1:b]])
        self.assertEqual((len(forms), [len(p) for p in places]), (10, [9] * 4))
        self.assertTrue(all(min(x for x, _z in p) > 0 for p in places[:1]))

    @needs(BML)
    def test_modele(self):
        with quiet():
            out = tool("enemy173").convert_models(GC, WORK_B)
        self.assertEqual(list(out), ["/PSO/ZONE173_BARBA.BML", "/PSO/ZONE173_CRAWFISH.BML"])
        sys.path.insert(0, str(REPO / "tools"))
        from convert import bml
        ents = [bml.read(d, False).entries for d in out.values()]
        self.assertEqual([len(e) for e in ents], [27, 8])
        self.assertLessEqual(max(max(x.dsize, x.tex_dsize) for e in ents for x in e), 0x40000)   # tampon du chargeur DC


if __name__ == "__main__":
    unittest.main()
