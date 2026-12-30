"""Phase 483 (docs/dc/629) : chaînes du Gouvernement ouvertes peu à peu en ligne (JSON servis) et ext/progress483 (la 155
étendue : tous les drapeaux posés en ligne et les effacements des scripts vont dans la fiche sauvée). Données inventées."""
import json
import tempfile
import pathlib
import unittest

from common import REPO, tool
from test_code_machine import WORK_B, needs_build, quiet


class Chaines(unittest.TestCase):
    def test_ep2(self):
        """5-1 toujours ; q421 + k après la fin de la précédente (0x213 + 2(k - 1)), comme notre guichet hors ligne (zone217)."""
        m = tool("quest452")
        z = tool("zone217")
        self.assertNotIn(421, m.CHAIN_483)
        for n in range(422, 439):
            self.assertEqual(m.CHAIN_483[n], f"F_{z.quest216.END_FLAG + 2 * (n - 1 - 421):04X}")
        self.assertEqual((m.CHAIN_483[422], m.CHAIN_483[438]), ("F_0213", "F_0233"))
        self.assertEqual(z.quest216.END_FIXES, {421: 0x213})

    def test_ep1_gc(self):
        """Case de la chaîne du BB (newserv government-ep1) : 2-1 après 1-3, ..., 4-4 après 4-3."""
        m = tool("quest452")
        cases = {180: "2-1", 181: "2-2", 182: "2-3", 183: "3-1", 184: "3-2", 185: "4-1", 186: "4-2", 187: "4-3", 188: "4-4"}
        order = ["1-1", "1-2", "1-3", "2-1", "2-2", "2-3", "2-4", "3-1", "3-2", "3-3", "4-1", "4-2", "4-3", "4-4", "4-5"]
        for n, case in cases.items():
            k = order.index(case)
            self.assertEqual(m.CHAIN_483[n], f"F_{0x1F5 + 2 * (k - 1):04X}", n)
        self.assertEqual(set(m.LOT7) - set(m.CHAIN_483), set())

    def test_fins_ep1(self):
        """Fin ajoutée à la réussite (décision de l'utilisateur) : le drapeau de la case au BB (q404 à q414, 0x1F5 + 2k), celui que
        demande la case suivante ; 2-4 (0x201) et 3-3 (0x207) restent aux natives DC."""
        m = tool("quest452")
        order = ["1-1", "1-2", "1-3", "2-1", "2-2", "2-3", "2-4", "3-1", "3-2", "3-3", "4-1", "4-2", "4-3", "4-4", "4-5"]
        cases = {180: "2-1", 181: "2-2", 182: "2-3", 183: "3-1", 184: "3-2", 185: "4-1", 186: "4-2", 187: "4-3", 188: "4-4"}
        self.assertEqual(set(m.END_483), set(cases))
        for n, case in cases.items():
            self.assertEqual(m.END_483[n], 0x1F5 + 2 * order.index(case), n)
        for n, f in m.END_483.items():
            nxt = [k for k, c in m.CHAIN_483.items() if c == f"F_{f:04X}"]
            self.assertEqual(nxt, [n + 1] if n + 1 in cases and cases[n + 1] == order[order.index(cases[n]) + 1] else [], n)
        self.assertFalse(set(m.END_483.values()) & tool("drapeaux483").GAME)

    def test_fin_ajoutee(self):
        """add_end_flag : gset juste avant le ret de l'étiquette de réussite ; étiquettes suivantes décalées."""
        q216 = tool("quest216")

        class T:
            fmts = None
            data = []
            report = {"ajoutés": {}}
        code = q216.encode(0x13, "W", [0x50]) + bytes([0x01]) + bytes([0x01])
        labels = [0, len(code) - 1]
        saved = q216.disasm
        q216.disasm = lambda c, lab, f, d=(): [(0, 0x13, [0x50]), (3, 0x01, []), (4, 0x01, [])] if c == code else saved(c, lab, f, d)
        try:
            out, lab = q216.add_end_flag(T, code, labels, 0, 0x1FB)
        finally:
            q216.disasm = saved
        self.assertEqual(out, code[:3] + q216.encode(0x13, "W", [0x1FB]) + code[3:])
        self.assertEqual(lab, [0, len(code) - 1 + 3])
        self.assertEqual(T.report["ajoutés"]["drapeau de fin"], "gset 0x1fb (étiquette 0)")

    def test_meta(self):
        """Condition du GC gardée, chaîne ajoutée ; les autres JSON ne changent pas."""
        m = tool("quest452")
        with tempfile.TemporaryDirectory() as d:
            q = pathlib.Path(d)
            (q / "government-console-ep1").mkdir()
            (q / "government-console-ep1" / "q180.json").write_text('{\n  "AvailableIf": "!V_V1Present",\n}\n')
            (q / "government-console-ep2").mkdir()
            (q / "government-console-ep2" / "q422.json").write_text('{"Joinable": true}')
            self.assertEqual(m.meta(180, d)["AvailableIf"], "(!V_V1Present) && F_01F9")
            self.assertEqual(m.meta(422, d), {"ClientCustomizationOnly": True, "Joinable": True, "AvailableIf": "F_0213"})
            self.assertNotIn("AvailableIf", m.meta(421, d))
            self.assertEqual(m.meta(82, d)["AvailableIf"], "V_NumPlayers == 1")


class Extension(unittest.TestCase):
    def test_manifeste(self):
        man = json.loads((REPO / "ext" / "progress483" / "ext.json").read_text())
        self.assertEqual(man["sources"], ["progress483.cpp"])
        self.assertEqual([(h["at"], h["expect"], h["target"]) for h in man["hooks"]],
                         [("8C2F91F0", "8C1A75E4", "ext483_sub6x75"), ("8C16CF2C", "8C177CB0", "ext483_clear"),
                          ("8C16CF5C", "8C177CB0", "ext483_clear"), ("8C16CF94", "8C177CB0", "ext483_clear")])

    def test_image(self):
        """Dans l'image commune ; la 155 n'y est pas (même mot 8C2F91F0)."""
        m = tool("image260")
        src = (REPO / "tools" / "dc" / "image260.py").read_text()
        self.assertIn("progress483.configure(zone154)", src)
        self.assertNotIn("progress155", src)

        class Z:
            INCLUDES = []
        p = tool("progress483")
        p.configure(Z)
        p.configure(Z)
        self.assertEqual(Z.INCLUDES, [REPO / "ext" / "progress483" / "ext.json"])
        del m

    @needs_build
    def test_faits(self):
        with quiet():
            self.assertTrue(tool("progress483").image_checks(lambda s="": None))

    @needs_build
    def test_essai(self):
        p = tool("progress483")
        with quiet():
            st = p.selftest(WORK_B / "s483")
        self.assertIsInstance(st, list, st)
        self.assertEqual([c for c, ok in st if ok], list(range(p.NCASES)))

    @needs_build
    def test_mutations(self):
        """Une ligne changée dans une copie : les cas prévus échouent, et eux seuls."""
        import shutil
        p = tool("progress483")
        src = REPO / "ext" / "progress483"
        self.addCleanup(setattr, p, "EXT", src)
        for k, (old, new, failing) in enumerate([
                ("} else if (cmd->action == 1 && cmd->flag >= KEEP_BELOW) {", "} else if (cmd->action == 1) {", [3]),
                ("if (!dispatching_local_subcommand) return;", "", [3, 7]),
                ("send_quest_flag_6x75(flag, 1);", "quest_flag_clear(flag);", [10, 12, 14, 16]),
                ("if (p) *p &= ~bit;", "", [3, 10, 12, 15, 16])]):
            d = WORK_B / f"mut483-{k}"
            if d.exists():
                shutil.rmtree(d)
            shutil.copytree(src, d)
            text = (d / "progress483.cpp").read_text()
            self.assertEqual(text.count(old), 1, old)
            (d / "progress483.cpp").write_text(text.replace(old, new))
            p.EXT = d
            with self.subTest(old), quiet():
                st = p.selftest(WORK_B / f"s483-mut{k}")
            self.assertEqual(sorted(c for c, ok in st if not ok), failing, old)


class Renumerotes(unittest.TestCase):
    """Collisions renumérotées (décision de l'utilisateur) : q073 0x73 -> 0x3E0 ; q222 0x87 -> 0x3E2, 0xD9 -> 0x3E4."""

    def test_table(self):
        m = tool("quest216")
        self.assertEqual(m.FLAG_REMAP, {73: {0x73: 0x3E0}, 477: {0x87: 0x3E2, 0xD9: 0x3E4}})
        d = tool("drapeaux483")
        news = {v for x in m.FLAG_REMAP.values() for v in x.values()}
        self.assertFalse(news & d.GAME)
        self.assertTrue({0x73, 0x87} <= d.GAME)            # 0xD9 : posé par q613 (newserv), vu dans test_servies

    def test_remplacement(self):
        """Pose, effacement, inversion, affectation et lecture ; autres opcodes et autres quêtes intacts."""
        m = tool("quest216")
        ins = [(0, 0x13, [0x87]), (3, 0x14, [0xD9]), (6, 0x15, [0x87]), (9, 0x16, [0x87, 5]), (13, 0x17, [0xD9, 6]),
               (17, 0x09, [0x87, 0]), (23, 0x13, [0x88])]
        self.assertEqual(m.remap_flags(477, ins),
                         [(0, 0x13, [0x3E2]), (3, 0x14, [0x3E4]), (6, 0x15, [0x3E2]), (9, 0x16, [0x3E2, 5]),
                          (13, 0x17, [0x3E4, 6]), (17, 0x09, [0x87, 0]), (23, 0x13, [0x88])])
        self.assertEqual(m.remap_flags(73, [(0, 0x13, [0x73])]), [(0, 0x13, [0x3E0])])
        self.assertEqual(m.remap_flags(74, ins), ins)

    def test_extensions(self):
        """Aucune de nos extensions ne vise un drapeau de quête de ces numéros (sources : appels aux fonctions des drapeaux)."""
        import re
        for p in (REPO / "ext").rglob("*.cpp"):
            for line in p.read_text(errors="replace").splitlines():
                if re.search(r"quest_flag|gset|gclear|_flag\(", line):
                    self.assertNotRegex(line, r"0x3[eE][024]\b", f"{p.name} : {line}")

    def test_servies(self):
        """Les 160 quêtes DC du serveur d'essai : nouveaux numéros employés par leur quête seule, anciens absents. Hors dépôt."""
        import os
        q = pathlib.Path(os.environ.get("PSO_NEWSERV", REPO.parent / "scratch/p483/ns")) / "newserv/system/quests"
        if not (q / "vr" / "q9222.json").exists():
            self.skipTest(f"serveur d'essai absent : {q}")
        d = tool("drapeaux483")
        inv = d.inventory(q)
        self.assertGreaterEqual(len(inv), 160)
        self.assertEqual(d.check(inv), [])
        self.assertEqual(d.check_fins(inv), [])
        k = "government-console-ep1/q9181"                # mutation : la fin de 2-2 retirée, puis posée par une autre quête
        sans = {**inv, k: {**inv[k], "gset": [f for f in inv[k]["gset"] if f != 0x1FD]}}
        self.assertEqual(d.check_fins(sans), [f"{k} : fin 0x1fd non posée"])
        autre = {**inv, "vr/q9999": {"numero": 9999, "gset": [0x1FD]}}
        self.assertEqual(d.check_fins(autre), ["0x1fd employé aussi par ['vr/q9999']"])


if __name__ == "__main__":
    unittest.main()
