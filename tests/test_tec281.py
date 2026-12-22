"""Phase 281 (docs/dc/366-puissance-techniques.md) : puissance des techniques du GC (tools/dc/tec281.py)."""
import json
import pathlib
import struct
import tempfile
import types
import unittest

from common import EXE, REPO, needs, tool

GC = REPO / "disc" / "extract" / "files"
DOL = GC / "PsoV3.dol"


def t():
    return tool("tec281")


class Regle(unittest.TestCase):
    def test_puissance(self):
        """Niveau < 15 : base + pas × niveau ; au-delà : forme."""
        p = t().power
        self.assertEqual(p(200.0, 22, (-30, 38), 0), 200.0)
        self.assertEqual(p(200.0, 22, (-30, 38), 14), 508.0)
        self.assertEqual(p(200.0, 22, (-30, 38), 15), 540)

    def test_ul_gibbon(self):
        """Gi Zonde de l'Ul Gibbon (niveau 0, MST 560, ETH 0) : 104 sur DC, 96 sur GC (banc p261, montagne-u)."""
        f = lambda base: int((base + 560 * 0.5) * (100 - 0) * 0.002)  # noqa: E731  TObjAction_receive_attack, cas 3
        self.assertEqual((f(240.0), f(200.0)), (104, 96))


@needs(EXE)
class Executable(unittest.TestCase):
    def test_pas_du_dc(self):
        """Chaque mot de DC_STEPS est un mov #pas dans le TTec*_init_params de sa technique."""
        exe = EXE.read_bytes()
        for tech, (a, step) in t().DC_STEPS.items():
            w = struct.unpack_from("<H", exe, a - 0x8C010000)[0]
            self.assertEqual((w >> 12, w & 0xFF), (0xE, step), t().NAMES[tech])

    def test_table_du_dc(self):
        base, forms = t().dc_table(EXE.read_bytes())
        self.assertEqual((base[7], forms[7]), (240.0, (-300, 55)))


@needs(EXE, DOL)
class Gc(unittest.TestCase):
    def test_gizonde(self):
        power, forms = t().gc_table(DOL.read_bytes())
        self.assertEqual((power[7], forms[7]), ((200.0, 22), (-30, 38)))

    def test_ecarts(self):
        its = t().items(EXE.read_bytes(), DOL.read_bytes())
        at = {a: b for a, b, _s, _w in its}
        self.assertEqual(at[0x8C310408], struct.pack("<f", 200.0))      # GiZonde, base
        self.assertEqual(at[0x8C0B3344][0], 22)                          # GiZonde, pas (mot aligné)
        self.assertEqual(at[0x8C0B90C8][2], 16)                          # RaZonde : mov en +2
        self.assertTrue(all(a % 4 == 0 and len(b) % 4 == 0 for a, b in at.items()))
        self.assertEqual(len(at[0x8C310708]), 76)
        self.assertNotIn(0x8C310248 + 0x40 * 9, at)                      # Grants : même base


class Branchement(unittest.TestCase):
    def setUp(self):
        import sys
        tool("equi242")
        self.eq = sys.modules["equilibrage"]
        self.old = (self.eq.CHOICE, self.eq.RAW)

    def tearDown(self):
        self.eq.CHOICE, self.eq.RAW = self.old

    def test_ep(self):
        self.eq.set_choice("ep")
        z = types.SimpleNamespace(INCLUDES=[])
        with tempfile.TemporaryDirectory() as w:
            self.assertEqual(t().configure(w, GC, z), [])
        self.assertEqual(z.INCLUDES, [])

    @needs(EXE, DOL)
    def test_gc(self):
        self.eq.set_choice("gc:U")
        z = types.SimpleNamespace(INCLUDES=[])
        with tempfile.TemporaryDirectory() as w:
            self.assertEqual(len(t().configure(w, GC, z)), 17)       # aucune copie recompilée : pas écrits dans l'exécutable
            man = json.loads(pathlib.Path(z.INCLUDES[0]).read_text())
            self.assertEqual(man["name"], "tec281")
            self.assertIn("8C310408", [x["at"] for x in man["exe_data"]])

    def test_zone249(self):
        """Branché dans zone249.configure, en gc seulement (après la chaîne : --equilibrage lu)."""
        src = (REPO / "tools/dc/zone249.py").read_text(encoding="utf-8")
        self.assertIn("tec281.configure(work, gc, zone154)", src)


@needs(EXE, DOL)
class Copies(Branchement):
    """Phase 302 (docs/dc/422-pas-des-techniques.md) : chaque pas du GC arrive dans la fonction réellement appelée."""

    def manifeste(self, w):
        """Chaîne réelle : items176 (copies des init_params), retouche de la 240, puis tec281."""
        self.eq.set_choice("gc")
        z = types.SimpleNamespace(INCLUDES=[REPO / "ext/items176/core.json", REPO / "ext/eq273/core.json"])
        z.INCLUDES = [p for p in z.INCLUDES if p.exists()]
        t().configure(w, GC, z)
        return [json.loads(pathlib.Path(p).read_text(encoding="utf-8")) for p in z.INCLUDES]

    def test_valeurs_dans_les_copies(self):
        with tempfile.TemporaryDirectory() as w:
            mans = self.manifeste(w)
        power, _f = t().gc_table(DOL.read_bytes())
        for tech, addr in t().INITS.items():
            specs = [f for m in mans for f in m.get("proof_functions", []) if f["orig"] == addr]
            det = [h["target"] for m in mans for h in m.get("hooks", []) if h["at"] == addr and h["kind"] == "detour"]
            if tech == 9 and not specs:                              # Grants : même pas (75) sur les deux jeux
                self.assertEqual(power[9][1], t().DC_STEPS[9][1])
                continue
            self.assertEqual(len(specs), 1, t().NAMES[tech])
            self.assertEqual(det, [specs[0]["label"]])               # le détour mène à cette copie
            src = (REPO / "decomp" / specs[0]["proof"]).read_text(encoding="utf-8")
            for e in specs[0]["edits"]:
                self.assertEqual(src.count(e["find"]), 1, (t().NAMES[tech], e["find"]))
                src = src.replace(e["find"], e["replace"])
            self.assertIn(f"params.power += (float)(level * {power[tech][1]});", src, t().NAMES[tech])

    def test_plus_d_ecriture_morte(self):
        with tempfile.TemporaryDirectory() as w:
            mans = self.manifeste(w)
        at = {int(x["at"], 16) for m in mans for x in m.get("exe_data", [])}
        self.assertFalse(at & {a & ~3 for a, _s in t().DC_STEPS.values()})


class GardeFou(unittest.TestCase):
    def test_dead_writes(self):
        d = tool("extension").dead_writes
        starts = {0x1000: 0x40, 0x1040: 0x20}
        self.assertEqual(d(starts, [0x1000], [(0x1020, 4), (0x1040, 4), (0x0FFC, 4)]), [(0x1020, 0x1000)])
        self.assertEqual(d(starts, [0x1000], [(0x1000, 4)]), [])
        self.assertEqual(d(starts, [], [(0x1020, 4)]), [])
