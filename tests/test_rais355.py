"""Phase 355 (docs/dc/465-rais-de-lumiere.md) : rais de lumière 0x85 des jungles de l'épisode 2."""
import struct
import unittest

from common import tool
from test_code_machine import BASE, LOG, USER, Machine, Script, extension, log_entries, needs_build
from test_decors307 import rec

MALLOC, LOAD_BML, RELEASE, CREATE, VTABLE = 0x8C011ECC, 0x8C03D954, 0x8C03DF84, 0x8C081AEC, 0x8C26F9E8
SCALE, DRAW, ROTATE = 0x8C38B224, 0x8C3B638A, 0x8C38B008
QUIET = [0x8C39EBD4, 0x8C39EC04, 0x8C38F718, 0x8C397DA8, 0x8C397C50, 0x8C38F980]
MODEL, FRAME, CAMERA = 0x8C47A6E4, 0x8C428D44, 0x8C47F980
P, W = USER + 0x2400, USER + 0x2600
M, E, V, O, N = USER + 0x1000, USER + 0x2000, USER + 0x2100, USER + 0x2200, USER + 0x2300
f32 = lambda x: struct.unpack("<I", struct.pack("<f", x))[0]


def liste(dv):
    """Liste de blocs comme celle du modèle converti : texture, matière, bandes 0x41 (dont une à l'envers), fin."""
    v = [(3, 254, 1), (4, 2, 125), (5, 254, 253)]
    band = [2] + [x for n in (3, -3) for x in [n] + [y for i, a, b in v for y in (i, a, b + dv)]]
    return struct.pack("<10h", 0x3408, 0x4000, 0x2111, 2, -1, -1, 0x0A41, len(band), *band[:2]) + struct.pack(
        f"<{len(band) - 2}h", *band[2:]) + struct.pack("<hh", 0xFF, 0)[:4 - 2 * (len(band) % 2)]


LISTE = liste(0)


class Tri(unittest.TestCase):
    def test_garde(self):
        z = tool("zone307")
        for name, n in (("map_jungle02", 1), ("map_jungle03", 1), ("map_jungle04_01", 1), ("map_jungle05", 1), ("map_jungle01", 0),
                        ("map_jungle06", 0), ("map_seabed01_00", 0)):
            self.assertEqual(len(z.keep(name, rec(0x85))[0]) // 0x44, n, name)

    def test_masque(self):
        z = tool("zone355")
        self.assertEqual(z.maps_mask(["a", None, "b", "a"], lambda n: n == "a"), 0b1001)
        with self.assertRaises(SystemExit):
            z.maps_mask(["a"] * 33, bool)


@needs_build
class Code(unittest.TestCase):
    def setUp(self):
        self.ex = extension("zone355")
        self.sym = {k.lstrip("_"): v for k, v in self.ex["sym"].items()}
        self.view, = struct.unpack_from("<I", self.ex["exe"], VTABLE - BASE + 4 * 13)      # slot 11 : objet à l'écran
        self.stubs = [(MALLOC, M), (LOAD_BML, 0), (RELEASE, 0), (CREATE, E), (self.view, 1), (SCALE, 0), (ROTATE, 0)] + [(a, 0) for a in QUIET]

    def machine(self):
        exe = bytearray(self.ex["exe"])
        struct.pack_into("<2H", exe, DRAW - BASE, 0x000B, 0x0009)       # rts ; nop : adresse mal alignée pour un talon
        return Machine(exe, {a: (r, False) for a, r in self.stubs},
                       {self.ex["base"]: self.ex["payload"] + bytes(self.ex["bss"])})

    def calls(self, raw):
        return [(self.stubs[x[0]][0],) + x[1:5] for x in log_entries(raw)]

    def test_carte_sans_rais(self):
        """Variante hors du masque : rien n'est chargé, rien n'est créé."""
        for v in (3, 32, -1):
            s = Script().w32(self.sym["ext355_test_variant"], v).call(self.sym["ext355_shaft_load_assets"], keep=False)
            r = self.machine().run(s.call(self.sym["ext355_shaft_create"], USER).dump(LOG, 64))
            self.assertEqual((r[0], self.calls(r[1])), (0, []), v)

    def loaded(self, variant=4):
        ent = USER + 0x1800                # modèle factice : une liste de deux sommets
        return (Script().w32(self.sym["ext355_test_variant"], variant).w32(O + 4, N).w32(N, W).w32(W + 4, 2 << 16).w32(W + 32, 0x7DFFFFFF).w32(W + 60, 0x00FFFFFF)
                .w32(M + 0x42C, ent).w32(ent + 8, O).w32(MODEL, 0)
                .call(self.sym["ext355_shaft_load_assets"], keep=False).dump(MODEL, 4)
                .call(self.sym["ext355_shaft_create"], USER))

    def test_vie(self):
        for variant, grey in ((2, 0x202020), (4, 0x505050)):                      # Jungle Nord plus sombre, comme sur GC
            with self.subTest(variant):
                self.vie(variant, grey)

    def vie(self, variant, grey):
        s = self.loaded(variant).call(self.sym["ext355_shaft_release_assets"], keep=False).dump(MODEL, 4)
        s.call(self.sym["ext355_shaft_create"], USER)
        s.dump(W + 32, 4).dump(W + 60, 4)
        r = self.machine().run(s.dump(LOG, 256))
        self.assertEqual(r[4:6], [0x7D000000 | grey, grey])     # teinte, transparence gardée
        self.assertEqual(r[:4], [M, E, 0, 0])
        self.assertEqual([c[0] for c in self.calls(r[-1])], [MALLOC, LOAD_BML, CREATE, RELEASE])

    def test_dessin(self):
        """La texture glisse une fois par image, d'un pas, et revient à 0 après 256 ; rien n'est dessiné à moins de 40."""
        s = self.loaded().w32(E + 0x38, O).w32(O + 4, N).w32(N + 4, P).w32(CAMERA, V)
        s.w32(E + 0x6C, f32(1.5)).w32(E + 0x70, f32(2.5)).w32(E + 0x74, f32(3.0)).w32(V + 0x90, f32(100.0)).w32(E + 0x3C, 0)
        draw = self.sym["ext355_shaft_render"]
        for i in range(0, len(LISTE), 4):
            s.w32(P + i, struct.unpack_from("<I", LISTE, i)[0])
        for frame in (1, 1, 2):
            s.w32(FRAME, frame).call(draw, E, keep=False)
        s.w32(E + 0x6C, f32(254.0)).w32(FRAME, 3).call(draw, E, keep=False)
        s.w32(V + 0x90, f32(30.0)).w32(FRAME, 4).call(draw, E, keep=False)
        r = self.machine().run(s.dump(P, len(LISTE)).dump(LOG, 0xA00))
        got = self.calls(r[-1])
        self.assertEqual(sum(c[0] == SCALE for c in got), 4)
        self.assertEqual(r[-2], liste(1 + 1 + 254 - 256))


if __name__ == "__main__":
    unittest.main()
