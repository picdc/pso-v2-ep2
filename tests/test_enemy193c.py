"""Phase 193, lot 193c (docs/dc/313c-olga-demos.md) : démos d'Olga Flow. Essais qemu, mutations, liaison, données GC."""
import os
import re
import shutil
import struct
import sys
import unittest

from common import DECOMP, REPO, needs, tool
from test_code_machine import WORK_B, extension, needs_build, quiet

SRC = REPO / "ext" / "enemy193c"
GC = REPO / "disc" / "extract" / "files"
AREA, COMMON, CAM, DOL = (GC / n for n in ("particleentrya31.dat", "particleentry.dat", "Bo06OpCam.rel", "PsoV3.dol"))
DC_CAM = DECOMP.parent / "scratch" / "p141" / "formats" / "dc" / "PSO" / "BOSSOP_CAM_INT1.BML"     # modèle du format DC


@needs_build
class Essais(unittest.TestCase):
    def setUp(self):                                             # qemu laisse un fichier core là où il est lancé
        old = os.getcwd()
        os.chdir(WORK_B)
        self.addCleanup(os.chdir, old)

    def run_one(self, name, variant="gc", src=SRC):
        with quiet():
            return tool("enemy193c").selftest_one(WORK_B / name, variant, src)

    def assert_all(self, r):
        self.assertIsInstance(r, tuple, r)
        cases, stubs, want = r
        self.assertEqual([c for c, _ok in cases], list(range(1, want + 1)))
        self.assertEqual([c for c, ok in cases if not ok], [])
        self.assertEqual(stubs, 0)                               # toute fonction appelée est imitée par l'essai

    def test_selftest(self):
        for v in ("gc", "dc"):
            with self.subTest(v):
                self.assert_all(self.run_one("s193c", v))

    def test_mutations(self):
        """Une ligne changée dans une copie : au moins un cas échoue (ou l'essai plante)."""
        for k, (old, new) in enumerate([
                ("    if (++d->count > 499 || ext193_state() != 1)", "    if (++d->count > 500 || ext193_state() != 1)"),
                ("        ext193_mag_reequip();\n        ext193_uv_free", "        ext193_uv_free"),
                ("    demo_camera(&org10, 2);", "    demo_camera(&org10, 0);"),
                ("    float a = n < 191 ? 1.0f : n < 204 ? ramp(204, n, 13) : 0.0f;", "    float a = n < 191 ? 1.0f : 0.0f;"),
                ("            emit_keep(&d->emitter, &d->node[win11[i][2]], 0x21F);\n            break;",
                 "            emit_keep(&d->emitter, &d->node[win11[i][2]], 0x21F);"),
                ("        if (njSqrt(dx * dx + dz * dz) <= 25.0f) {", "        if (njSqrt(dx * dx + dz * dz) <= 35.0f) {"),
                ("        if (p == 0 || !ext193_player_targetable(p))", "        if (p == 0)"),
                ("    if (boss_any_player_in_photon_chain())\n        return;\n", ""),
                ("        r.params[0] = 2;\n", ""),
                ("            wall_drop(&d->wall[i]);", "            done(d->wall[i]);"),
                ("    a = n <= 385 ? 0.0f : n < 400 ? ramp(n, 385, 15) : 1.0f;", "    a = n <= 385 ? 0.0f : 1.0f;"),
                ("            njTranslateEx(&d->node[i]);", "            njTranslateEx(&room2);"),
                ("        if (r > 60.0f) {", "        if (r > 80.0f) {"),
                ("        if (p == 0 || i != (long)local_slot || !ext193_player_here(p))", "        if (p == 0 || !ext193_player_here(p))"),
                ("        pts[0] = d->node3[0];\n        pts[2] = d->node3[1];", "        pts[0] = d->node3[1];\n        pts[2] = d->node3[0];"),
                ("    draw21_one(d, 3, n > 427 ? 1.0f : 0.0f, d->nodes3);", "    draw21_one(d, 3, n > 400 ? 1.0f : 0.0f, d->nodes3);"),
                ("    if (n > 299 && n < 442)\n        ptcl(&d->node2[0], 0x22E, 1);", "    if (n > 299 && n < 441)\n        ptcl(&d->node2[0], 0x22E, 1);"),
                ("    if (n > 470 && n < 571)", "    if (n > 470 && n < 572)"),
                ("    return particle_entries + id * EXT193C_PTCL_WORDS;", "    return particle_entries;")]):
            with self.subTest(old):
                d = WORK_B / f"mut193c-{k}"
                if d.exists():
                    shutil.rmtree(d)
                shutil.copytree(SRC, d)
                text = (d / "demos193c.cpp").read_text()
                self.assertEqual(text.count(old), 1)
                (d / "demos193c.cpp").write_text(text.replace(old, new))
                r = self.run_one(f"s193c-{k}", "gc", d)
                if isinstance(r, tuple):
                    self.assertTrue([c for c, ok in r[0] if not ok])
                else:
                    self.assertNotIn("sans bouchon", r)

    def test_liaison(self):
        """Extension seule (repli et doublure des aides) : elle se lie, sans branchement, avec l'interface de olga193.h."""
        e = extension("enemy193c")
        self.assertEqual(e["hooks"], [])
        for n in ("demo10", "demo11", "demo15", "demo15_done", "demo20", "demo21", "load_assets", "release_assets"):
            self.assertIn(f"_ext193c_{n}", e["sym"])
        self.assertLess(len(e["payload"]) + e["bss"], 0x4000)


class Donnees(unittest.TestCase):
    def test_interface(self):
        """Les déclarations de olga193.h (lien vers ext/enemy193) sont celles que le lot fournit."""
        h = (SRC / "include" / "olga193.h").read_text()
        for n in ("demo10", "demo11", "demo15", "demo15_done", "demo20", "demo21", "load_assets", "release_assets"):
            self.assertRegex(h, rf"\bext193c_{n}\(")
            self.assertRegex((SRC / "demos193c.cpp").read_text(), rf"(?m)^\w[\w *]* \*?ext193c_{n}\(")

    def test_sons(self):
        m = tool("enemy193c")
        ids = m.se_ids()
        self.assertEqual((len(ids), len(set(ids))), (18, 18))
        self.assertTrue(all(i & 0xBFFF0000 == 0x30000 for i in ids))
        self.assertLessEqual(m.SE_FIRST + len(ids), 0x80)
        h = (SRC / "include" / "demo193c.h").read_text()
        self.assertIn(f"#define EXT193C_SE {0x30000 | m.SE_FIRST:#x}", h)
        self.assertIn(f"#define EXT193C_SE_N {len(ids)}", h)
        enum = re.search(r"enum \{ (S_A105.*?) \};", (SRC / "demos193c.cpp").read_text(), re.S)[1]
        names = [x.strip() for x in enum.split(",")]
        self.assertEqual(names[:-1], [f"S_{i & 0xFFFF:04X}" for i in ids])
        self.assertEqual(names[-1], "S_END")

    def test_genres(self):
        """Les genres du code suivent la ligne @part193c, dans l'ordre."""
        text = (SRC / "demos193c.cpp").read_text()
        kinds = re.search(r"part_kinds\[EXT193C_PTCL_N\] = \{(.*?)\};", text, re.S)[1]
        self.assertEqual([int(x, 16) for x in kinds.replace("\n", " ").split(",")], tool("enemy193c").part_ids())
        self.assertEqual(len(tool("enemy193c").part_ids()), tool("enemy193c").PART_N)

    @needs(AREA, COMMON)
    def test_particules(self):
        rows = tool("enemy193c").particle_rows(AREA.read_bytes(), COMMON.read_bytes())
        self.assertEqual([len(w) for _n, w in rows], [38] * 16)
        self.assertEqual([n for n, _w in rows][:2], ["mizu_tex", "pf01_fly"])
        self.assertEqual(rows[9][0], "pf2_tamasii")            # l'âme de la démo 15

    @needs(CAM)
    def test_camera_gc(self):
        mots = tool("enemy193c").camera_motions(CAM.read_bytes())
        self.assertEqual(tuple(nf for nf, _n in mots), (180, 500, 350, 285))
        # durée des démos à 0,7 image de caméra par image : 257, 714, 500, 407
        self.assertEqual([int(nf / 0.7) for nf, _n in mots], [257, 714, 500, 407])

    @needs(CAM, DC_CAM)
    def test_camera_dc(self):
        with quiet():
            out = tool("enemy193c").cameras(GC, DC_CAM.read_bytes())
        sys.path.insert(0, str(REPO / "tools"))
        from convert import bml
        ents = bml.read(out["/PSO/ZONE193_OPCAM.BML"], False).entries
        self.assertEqual([e.name for e in ents], [f"bo06opcam_{k}.njm" for k in range(4)])
        self.assertTrue(all(e.payload()[:4] == b"NCAM" for e in ents))

    @needs(DOL)
    def test_jeu_de_sons(self):
        self.assertEqual(tool("enemy193c").find_sound_set(GC), 17)


if __name__ == "__main__":
    unittest.main()
