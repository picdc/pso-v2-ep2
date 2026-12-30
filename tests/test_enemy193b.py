"""Phase 193, lot 193b (docs/dc/313b-olga-forme2.md) : seconde forme d'Olga Flow sur le DC. Essais qemu, mutations,
liaison, données GC."""
import os
import re
import shutil
import struct
import sys
import unittest

from common import REPO, needs, tool
from test_code_machine import WORK_B, extension, needs_build, quiet

SRC = REPO / "ext" / "enemy193b"
GC = REPO / "disc" / "extract" / "files"
LAB, AREA, COMMON, DOL = (GC / n for n in ("BattleParamEntry_lab.dat", "particleentrya31.dat", "particleentry.dat",
                                            "PsoV3.dol"))
ROCK = GC / "boss06_rock_dat.bml"
FUNCS = ("create", "finished", "position", "rewards", "stats", "load_assets", "release_assets")

MUTATIONS = [
    ("olga2.cpp", "r, 0.0f, 0, 0x10033,", "r, 0.0f, 0, 0x801B,"),       # phase 367b : drapeau GC, forme intouchable
    ("olga2_fx.cpp", "30.0f, 0.0f, 0, 0x100F3,", "30.0f, 0.0f, 0, 0x807B,"),
    ("olga2.cpp", "    if (boss_any_player_in_photon_chain())\n        return;\n", ""),
    ("olga2_fx.cpp", "    s.params[0] = 2;\n", ""),
    ("olga2_fx.cpp", "    if (!mag_hittable[m->phase] && h.kind != 0x14)\n        return 0.0f;\n", ""),
    ("olga2_fx.cpp", "        if (p && flat(&p->pos, &m->e.pos) <= 22.5f)", "        if (p && flat(&p->pos, &m->e.pos) <= 2.5f)"),
    ("olga2_fx.cpp", "    if (++c->t > 5) {", "    if (++c->t > 5000) {"),
    ("olga2_fx.cpp", "        ext193b_add_damage(m->olga, m->hp_prev - m->e.current_hp);\n", ""),
    ("olga2_fx.cpp", "(4 - (long)difficulty)", "(4 + (long)difficulty)"),
    ("olga2_fx.cpp", "    if (n >= 0 && n < SE_KEPT)                            // sons omis (RAM son) : rien",
     "    if (n >= 0)"),
    ("olga2.cpp", "    TObjEnemy_init_battle_params(e, ext193b_bp.stats[BP_OLGA],", "    TObjEnemy_init_battle_params(e, 0,"),   # phase 488
    ("olga2_fx.cpp", "ext193b_ptcl_table + i * EXT193B_PTCL_WORDS", "ext193b_ptcl_table"),
]


@needs_build
class Essais(unittest.TestCase):
    def setUp(self):                                             # qemu laisse un fichier core là où il est lancé
        old = os.getcwd()
        os.chdir(WORK_B)
        self.addCleanup(os.chdir, old)

    def run_one(self, name, variant="gc", src=SRC, data=None):
        with quiet():
            return tool("enemy193b").selftest_one(WORK_B / name, variant, src, data)

    def assert_all(self, r):
        self.assertIsInstance(r, tuple, r)
        cases, stubs, want = r
        self.assertEqual([c for c, _ok in cases], list(range(1, want + 1)))
        self.assertEqual([c for c, ok in cases if not ok], [])
        self.assertEqual(stubs, 0)                               # toute fonction appelée est imitée par l'essai

    def test_selftest(self):
        for v in ("gc", "dc"):
            with self.subTest(v):
                self.assert_all(self.run_one("s193b", v))

    @needs(LAB, AREA, COMMON)
    def test_vraies_donnees(self):
        """Les combats simulés avec les paramètres et les particules du disque."""
        with quiet():
            text = tool("enemy193b").gc_data_source(LAB.read_bytes(), AREA.read_bytes(), COMMON.read_bytes())
        p = WORK_B / "gc_data193b.cpp"
        p.write_text(text)
        self.assert_all(self.run_one("s193br", "real", data=p))

    def test_mutations(self):
        """Une ligne changée dans une copie : au moins un cas échoue (ou l'essai plante)."""
        for k, (name, old, new) in enumerate(MUTATIONS):
            with self.subTest(old):
                d = WORK_B / f"mut193b-{k}"
                if d.exists():
                    shutil.rmtree(d)
                shutil.copytree(SRC, d)
                text = (d / name).read_text()
                self.assertEqual(text.count(old), 1)
                (d / name).write_text(text.replace(old, new))
                r = self.run_one(f"s193b-{k}", "gc", d)
                if isinstance(r, tuple):
                    self.assertTrue([c for c, ok in r[0] if not ok])
                else:
                    self.assertNotIn("sans bouchon", r)

    def test_liaison(self):
        """Extension seule (repli et doublure des aides) : elle se lie, sans branchement, avec l'interface de olga193.h."""
        e = extension("enemy193b")
        self.assertEqual(e["hooks"], [])
        for n in FUNCS:
            self.assertIn(f"_ext193b_{n}", e["sym"])
        self.assertLess(len(e["payload"]) + e["bss"], 0xF000)


class Donnees(unittest.TestCase):
    def test_interface(self):
        """Les déclarations de olga193.h (lien vers ext/enemy193) sont celles que le lot fournit."""
        h = (SRC / "include" / "olga193.h").read_text()
        code = (SRC / "olga2.cpp").read_text()
        for n in FUNCS:
            self.assertRegex(h, rf"\bext193b_{n}\(")
            self.assertRegex(code, rf"(?m)^\w[\w *]* \*?ext193b_{n}\(")

    def test_sons(self):
        m = tool("enemy193b")
        ids = m.se_ids()
        omis = [int(x, 0) for x in m.tag("se193b_omis")]
        self.assertEqual((len(ids), len(set(ids + omis))), (25, 40))
        self.assertEqual({i >> 16 & 0xBFFF for i in ids + omis}, {0, 3, 6})           # banques GC des sons
        self.assertLessEqual(m.SE_FIRST + len(ids) + len(omis), 0x80)
        h = (SRC / "include" / "olga193b.h").read_text()
        self.assertIn(f"#define EXT193B_SE {0x30000 | m.SE_FIRST:#x}", h)
        enum = re.search(r"enum \{ (SE_STEP.*?) \};", h, re.S)[1]
        names = [x.strip() for x in enum.split(",")]
        self.assertEqual(names.index("SE_KEPT"), len(ids))
        self.assertEqual(len(names) - 2, len(ids) + len(omis))  # SE_KEPT et SE_N en plus

    def test_genres(self):
        """Les genres du code suivent la ligne @part193b, dans l'ordre."""
        text = (SRC / "olga2_fx.cpp").read_text()
        kinds = re.search(r"part_kinds\[EXT193B_PTCL_N\] = \{(.*?)\};", text, re.S)[1]
        m = tool("enemy193b")
        self.assertEqual([int(x, 16) for x in kinds.replace("\n", " ").split(",")], m.part_ids())
        self.assertEqual(len(m.part_ids()), m.PART_N)

    def test_episode1(self):
        """Aucune adresse ni donnée d'épisode 1 réécrite : pas de branchement, pas de mot écrit dans le jeu."""
        for j in ("core.json", "ext.json", "repli.json"):
            self.assertNotIn("hooks", (SRC / j).read_text())

    def test_rochers(self):
        self.assertEqual(tool("enemy193b").rock_names(), ["b_iwa_p_ori.nj", "b_iwa_p_p01.nj", "b_iwa_p_p02.nj",
                         "b_iwa_p_p03.nj", "waste_koware_ori.nj", "waste_koware_p01.nj", "waste_koware1_p02.nj"])

    @needs(LAB)
    def test_combat(self):
        rows = tool("enemy193b").bp_rows(LAB.read_bytes())
        self.assertEqual([len(r) for r in rows], [135] * 4)
        self.assertEqual([struct.unpack("<18H", struct.pack("<9I", *r[:9]))[3] for r in rows], [6500, 6300, 9700, 14500])
        self.assertEqual([struct.unpack("<f", struct.pack("<I", r[87]))[0] for r in rows], [850, 1200, 1900, 3200])

    @needs(AREA, COMMON)
    def test_particules(self):
        rows = tool("enemy193b").particle_rows(AREA.read_bytes(), COMMON.read_bytes())
        self.assertEqual([len(w) for _n, w in rows], [38] * 33)
        self.assertEqual([n for n, _w in rows][:3], ["riverser_fukkatu", "eall_bakuhatu1", "eall_bakuhatu2"])
        self.assertEqual(rows[-1][0], "pf2_sibuki4")

    @needs(ROCK)
    def test_rochers_gc(self):
        sys.path.insert(0, str(REPO / "tools"))
        from convert import bml
        names = [e.name[:-3] + ".nj" for e in bml.read(ROCK.read_bytes(), True).entries]
        self.assertEqual(names, tool("enemy193b").rock_names())

    @needs(DOL)
    def test_jeu_de_sons(self):
        self.assertEqual(tool("enemy193c").find_sound_set(GC), tool("enemy193b").SE_SET)


if __name__ == "__main__":
    unittest.main()
