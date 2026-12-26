"""Phase 174, lot A (docs/dc/288-gol-dragon.md) : Gol Dragon sur le DC. Essais qemu, mutations, liaison, données GC."""
import os
import re
import shutil
import struct
import sys
import unittest

from common import REPO, needs, tool
from test_code_machine import WORK_B, extension, needs_build, quiet

SRC = REPO / "ext" / "enemy174"
GC = REPO / "disc" / "extract" / "files"
LAB, PART, BML = (GC / n for n in ("BattleParamEntry_lab.dat", "particleentrya33.dat", "bm_boss8_dragon.bml"))


@needs_build
class Essais(unittest.TestCase):
    def setUp(self):                                             # qemu laisse un fichier core là où il est lancé
        old = os.getcwd()
        os.chdir(WORK_B)
        self.addCleanup(os.chdir, old)

    def run_one(self, name, variant="gc", src=SRC, data=None, cpu=120):
        with quiet():
            return tool("enemy174").selftest_one(WORK_B / name, variant, src, data, cpu)

    def assert_all(self, r):
        self.assertIsInstance(r, tuple, r)
        cases, _stubs, want = r
        self.assertEqual([c for c, _ok in cases], list(range(1, want + 1)))
        self.assertEqual([c for c, ok in cases if not ok], [])

    def test_selftest(self):
        for v in ("gc", "dc"):
            with self.subTest(v):
                self.assert_all(self.run_one("s174", v))

    @needs(LAB)
    @needs(PART)
    def test_vraies_donnees(self):
        """Les combats simulés avec les particules et les paramètres du disque."""
        with quiet():
            text = tool("enemy174").gc_data_source(LAB.read_bytes(), PART.read_bytes())
        p = WORK_B / "gc_data174.cpp"
        p.write_text(text)
        self.assert_all(self.run_one("s174r", "real", data=p))

    def test_mutations(self):
        """Une ligne changée dans une copie : au moins un cas échoue (ou l'essai plante, ou ne finit plus : un essai sain prend 3 s de processeur)."""
        for k, (name, old, new) in enumerate([
                ("goldragon.cpp", "    if (b->e.phase != p)\n        TObjEnemy_set_phase(b, p);", "    TObjEnemy_set_phase(b, p);"),
                ("goldragon.cpp", "quest_flag_set_or_send(0x4F);", ""),
                ("goldragon.cpp", "STAGE_SECOND : 0) + 1;", "STAGE_SECOND : 0);"),
                ("goldragon.cpp", "    if (crowded(b, 1) && crowded(b, 0))\n        b->e.pos = old;\n", ""),
                ("goldragon.cpp", "    s[3] += (short)i; ", "    s[3] += 1; "),
                ("goldragon.cpp", "    advance(&b->mouth, &d, 1.0f);\n    advance(&b->breath_fx, &d, 1.0f);\n    for", "    if (0) for"),
                ("goldragon.cpp", "    e->phase = b == gd_boss ? PH_INTRO : PH_NEXT;", "    if (b == gd_boss)\n        e->phase = PH_INTRO;"),
                ("goldragon.cpp", "    b->e.pos.x = njSin(a) * 320.0f;", "    b->e.pos.x = njSin(a) * 300.0f;"),
                ("goldragon.cpp", "    use_stats(b, AT_BODY);\n", ""),
                ("goldragon.cpp", "        gd_tail_delete(b->tail);\n", ""),
                ("goldragon.cpp", "        if (b->demo)\n            b->demo->boss = 0;\n        gd_list_delete", "        gd_list_delete"),
                ("goldragon.cpp", "    case PH_FLY_OUT: ph_fly_out(b, step); break;", "    case PH_FLY_OUT: ph_takeoff(b, step); break;"),
                ("goldragon.cpp", "barrage_shot(b);\n            }", "}"),
                ("goldragon.cpp", "    b->rnd = seed;\n", ""),                               # phase 365 : deux consoles
                ("goldragon.cpp", "    b->e.angle_y = c->angle;\n", ""),
                ("goldragon.cpp", "        } else if (leads()) {", "        } else {"),
                ("goldragon.cpp", "                gol_run_phase(b, p, 9);\n", "                check(b);\n"),           # phase 366b : le chef revient
                ("goldragon.cpp", "                announce(b);\n", "                ;\n"),
                ("include/chief.h", "    if (chief_slot < 0 || !chief_here(chief_slot))\n", ""),
                ("goldragon.cpp", "    b->stage = c->stage;\n", ""),
                ("goldragon.cpp", "        b = copy_new(i, at.x, at.z, c->angle); ", "        ;"),
                ("goldragon_fx.cpp", "            v = s->length - (s->done - v);\n", ""),
                ("goldragon_fx.cpp", "    t->vel.z = -njSin(a) * k;", "    t->vel.x = -t->vel.x;"),
                ("goldragon_fx.cpp", "        bullet_drop(s);\n        gd_free(s, del);", "        gd_free(s, del);")]):
            with self.subTest(old):
                d = WORK_B / f"mut174-{k}"
                shutil.copytree(SRC, d)
                text = (d / name).read_text()
                self.assertEqual(text.count(old), 1)
                (d / name).write_text(text.replace(old, new))
                r = self.run_one(f"s174-{k}", "gc", d, cpu=20)
                if isinstance(r, tuple):
                    self.assertTrue([c for c, ok in r[0] if not ok])
                else:
                    self.assertNotIn("sans bouchon", r)

    def test_chef(self):
        """La règle « qui mène » est la même pour tous les boss en ligne."""
        texts = [p.read_text() for p in sorted((REPO / "ext").glob("enemy*/include/chief.h"))]
        self.assertGreater(len(texts), 1)
        self.assertEqual(len(set(texts)), 1)

    def test_liaison(self):
        """Extension seule : elle se lie, sans branchement, avec les fonctions attendues par l'intégration."""
        e = extension("enemy174")
        self.assertEqual(e["hooks"], [])
        for n in ("_ext174_dragon_pillar_strike", "_ext174_dragon_intro_over", "_ext174_dragon_create", "_ext174_dragon_load_assets", "_ext174_dragon_release_assets"):
            self.assertIn(n, e["sym"])
        self.assertLess(len(e["payload"]) + e["bss"], 0xB000)


class Donnees(unittest.TestCase):
    def test_intact(self):
        """Aucune référence au code ni aux données du Dragon d'origine."""
        for p in [*SRC.glob("*.cpp"), *SRC.glob("include/*.h")]:
            for line in p.read_text().splitlines():
                if line.lstrip().startswith("// @sym"):
                    self.assertNotRegex(line, "(?i)TBoss1|boss1|dragon")

    def test_sons(self):
        m = tool("enemy174")
        ids = m.se_ids()
        self.assertEqual((len(ids), len(set(ids))), (15, 15))
        self.assertTrue(all(i >> 16 == 0x4003 for i in ids))
        self.assertLessEqual(m.SE_FIRST + len(ids), 0x80)        # sdShotPlay ignore les numéros au-delà de 0x7F
        self.assertIn(f"#define EXT174_SE {0x30000 | m.SE_FIRST:#x}", (SRC / "include" / "enemy174.h").read_text())
        enum = re.search(r"enum \{ (SE_STEP.*?) \};", (SRC / "include" / "goldragon.h").read_text(), re.S)[1]
        self.assertEqual(len(enum.split(",")), len(ids))

    def test_genres(self):
        """Les genres de particules du code suivent la ligne @part174, dans l'ordre."""
        text = (SRC / "goldragon_fx.cpp").read_text()
        enum = re.search(r"enum \{ (P_200.*?) \};", text, re.S)[1].replace("= 0x200", "")
        names = [x.strip() for x in enum.split(",")]
        self.assertEqual([f"P_{x}" for x in tool("enemy174").tag("part174", "goldragon_fx.cpp")] + ["P_END"], names)
        self.assertEqual(len(names) - 1, tool("enemy174").PART_N)

    @needs(LAB)
    def test_combat(self):
        rows = tool("enemy174").bp_rows(LAB.read_bytes())
        self.assertEqual([len(r) for r in rows], [113] * 4)
        self.assertEqual([tuple(r[86:88]) for r in rows], [(900, 1), (1200, 1), (1500, 2), (1800, 2)])   # copies : PV, nombre
        self.assertEqual([struct.unpack("<f", struct.pack("<I", r[77]))[0] for r in rows], [210, 850, 1300, 2040])
        self.assertEqual([struct.unpack("<f", struct.pack("<I", r[103]))[0] for r in rows], [60, 60, 50, 50])

    @needs(PART)
    def test_particules(self):
        rows = tool("enemy174").particle_rows(PART.read_bytes())
        self.assertEqual([len(w) for _n, w in rows], [38] * 21)
        self.assertEqual({w[5] for _n, w in rows}, {0xAAE93, 0xAAEF7, 0xB71ED, 0xB71F7, 0xB72F1})   # tous dans EFFECT_NT.PVM

    @needs(BML)
    def test_modele(self):
        with quiet():
            out = tool("enemy174").convert_models(GC, WORK_B)
        self.assertEqual(list(out), ["/PSO/ZONE174_GOLDRAGON.BML"])
        sys.path.insert(0, str(REPO / "tools"))
        from convert import bml
        ents = bml.read(next(iter(out.values())), False).entries
        self.assertEqual(len(ents), 19)
        self.assertLessEqual(max(max(x.dsize, x.tex_dsize) for x in ents), 0x40000)      # tampon du chargeur DC


if __name__ == "__main__":
    unittest.main()
