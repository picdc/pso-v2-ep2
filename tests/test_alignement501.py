"""Phase 501 (docs/dc/647-alignement-statique.md) : accès 16 et 32 bits de l'extension toujours alignés ; fiche de PNJ (F841) à toute adresse."""
import json
import pathlib
import struct
import subprocess
import tempfile
import unittest

from common import REPO, TOOLS, tool
from test_code_machine import Machine, Script, needs_build, needs_qemu
from test_zone216 import REGS, build

CHAMP, LABELS, FICHE = 0x8C4EBF00, 0x8C4EBF04, 0x8C4E8C54
TETE = '#define FIELD(p, t, o) (*(t *)((char *)(p) + (o)))\nextern "C" {\n'
JUSTES = """long essai_juste(char *p, long i) { return FIELD(p, long, 0x1C) + FIELD(p, short, 0x1E) + ((long *)p)[i] + p[0x1D]; }
long essai_octets(unsigned char *p) { return p[1] | p[2] << 8 | p[3] << 16; }
"""
FAUTES = {"faux": "long essai(char *p) { return FIELD(p, long, 0x1D); }\n",
          "faux 16": "long essai(char *p) { return FIELD(p, short, 0x21); }\n",
          "somme": "extern long essai_t[]; long essai_t[4];\nlong essai(char *p, long i) { return *(long *)(p + essai_t[i]); }\n",
          "inconnu": "long essai(char *p) { return *(long *)(p + (unsigned char)p[3]); }\n"}

DEPOT = """arena172 banque297 carte299 enemy145 enemy154a enemy154b enemy167a enemy167b enemy173 enemy184a enemy184b enemy184c enemy184d enemy193a
enemy213 enemy214 enemy231 lampes330 npc280 npc313 quest248 quest320 quest323 quest341 quest416 quest417 quest446 quest501 regle236 regle237
regle238 regle239 regle240 voile449 zone152 zone161 zone163 zone191 zone192 zone194""".split()


@needs_build
class Controle(unittest.TestCase):
    def lier(self, texte):
        """Dossier d'une extension d'essai faite de cette seule source."""
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        d = pathlib.Path(d.name)
        (d / "essai.cpp").write_text(TETE + texte + "}\n")
        base = json.loads((REPO / "ext/quest501/ext.json").read_text(encoding="utf-8"))
        (d / "essai.json").write_text(json.dumps({k: base[k] for k in ("base", "limit", "stub_at")} | {
            "name": "essai501", "sources": ["essai.cpp"], "hooks": []}))
        r = subprocess.run(["python3", "-I", str(TOOLS / "extension.py"), str(d / "essai.json"), "--out", str(d / "o")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr[-600:])
        return d / "o"

    def test_source_juste(self):
        vus, f = tool("alignement501").controle(self.lier(JUSTES), jeu=False)
        self.assertEqual(f, [])
        self.assertGreaterEqual(vus, 3)

    def test_fautes_plantees(self):
        m = tool("alignement501")
        for sorte, texte in FAUTES.items():
            with self.subTest(sorte):
                _n, f = m.controle(self.lier(JUSTES + texte), jeu=False)
                self.assertEqual(len(f), 1, f)
                self.assertTrue(f[0].startswith(sorte.split()[0]) and "essai.cpp" in f[0], f)
        with self.assertRaises(SystemExit):
            m.verifier(self.lier(FAUTES["faux"]))

    def test_extensions_du_depot(self):
        """Les sources du dépôt qui se lient sans fichier du disque, ensemble. L'extension entière et ses modules sont contrôlés à
        chaque image, par zone154.build_code."""
        base = json.loads((REPO / "ext/quest501/ext.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as d:
            m, o = pathlib.Path(d) / "depot.json", pathlib.Path(d) / "o"
            m.write_text(json.dumps({k: base[k] for k in ("base", "limit", "stub_at")} | {
                "name": "depot501", "sources": [], "hooks": [], "include": [str(REPO / "ext" / x / "ext.json") for x in DEPOT]}))
            r = subprocess.run(["python3", "-I", str(TOOLS / "extension.py"), str(m), "--out", str(o)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr[-600:])
            vus, f = tool("alignement501").controle(o)
        self.assertEqual(f, [])
        self.assertGreater(vus, 10000)


class Relogements(unittest.TestCase):
    def test_decalage(self):
        m = tool("alignement501")
        with tempfile.TemporaryDirectory() as d:
            (pathlib.Path(d) / "modules").mkdir()
            for nom, rel in (("A", (4, 8)), ("B", (4, 10))):
                (pathlib.Path(d) / "modules" / f"{nom}.BIN").write_bytes(struct.pack("<8I2I2I", m.MAGIE, 1, 64, 32, 0, 1, 2, 0, 0, 0, *rel))
            self.assertEqual(m.relogements(d), (4, [("B", 10)]))


class Traducteur(unittest.TestCase):
    def test_lecture_par_mots(self):
        """F892 à F895 : étiquette refusée hors d'un multiple de 4 ; F841 : acceptée partout."""
        q = tool("quest216")
        fm = {1: ("", 0), q.dc_index(0xF841): ("W", 0), q.dc_index(0xF892): ("W", 0)}
        for op, at, juste in ((0xF892, 8, True), (0xF892, 7, False), (0xF841, 7, True)):
            code = struct.pack(">H", op) + struct.pack("<H", 1) + b"\1" * (at - 4) + bytes(36)
            essai = lambda: q.check(code, [0, at], fm, [(at, 36)])           # noqa: E731
            if juste:
                essai()
            else:
                self.assertRaises(q.Refus, essai)


@needs_qemu
@needs_build
class F841(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as d:
            m = pathlib.Path(d) / "essai501.json"
            base = json.loads((REPO / "ext/quest501/ext.json").read_text(encoding="utf-8"))
            m.write_text(json.dumps({k: base[k] for k in ("base", "limit", "stub_at")} | {
                "name": "essai501m", "sources": [], "hooks": [], "include": [str(REPO / "ext/quest501/ext.json")]}))
            cls.img, cls.seg, cls.sym, cls.hooks = build(m)

    def copie(self, f, reste):
        """Ce que la fonction f range en 8C4E8C54 pour une fiche à l'adresse 4n + reste, et les quatre octets d'après."""
        src, lab = REGS + 0x1000, REGS + 0x2000
        b = bytes(reste) + bytes(range(1, 0x51)) + b"\xEE" * 8
        b += bytes(-len(b) % 4)
        s = Script().fill(FICHE, 0x77, 0x54)
        for i in range(0, len(b), 4):
            s.w32(src + 0x20 + i, struct.unpack_from("<I", b, i)[0])
        s.w32(CHAMP, src).w32(LABELS, lab).w32(lab + 4 * 3, 0x20 + reste).call(f, 0x10003, keep=False)
        return Machine(self.img, {}, self.seg).run(s.dump(FICHE, 0x54))[0]

    def test_toute_adresse(self):
        veut = bytes(range(1, 0x51)) + b"\x77" * 4
        self.assertEqual(self.copie(0x8C170958, 0), veut)                    # le jeu d'origine, fiche alignée
        for reste in range(4):
            self.assertEqual(self.copie(self.sym["ext501_op_npc_data"], reste), veut, reste)

    def test_table(self):
        self.assertIn((0x8C323FD4, self.sym["ext501_op_npc_data"]), self.hooks)


if __name__ == "__main__":
    unittest.main()
