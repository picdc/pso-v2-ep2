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
            self.assertEqual(len(t().configure(w, GC, z)), 17)
            man = json.loads(pathlib.Path(z.INCLUDES[0]).read_text())
            self.assertEqual(man["name"], "tec281")
            self.assertIn("8C310408", [x["at"] for x in man["exe_data"]])

    def test_zone249(self):
        """Branché dans zone249.configure, en gc seulement (après la chaîne : --equilibrage lu)."""
        src = (REPO / "tools/dc/zone249.py").read_text(encoding="utf-8")
        self.assertIn("tec281.configure(work, gc, zone154)", src)
