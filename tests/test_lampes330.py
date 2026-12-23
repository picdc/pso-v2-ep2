"""Phase 330 (docs/dc/490-joueur-sombre.md) : lampes des cartes de l'épisode 2 dans le repère du DC."""
import json
import struct
import unittest

from common import REPO
from test_code_machine import USER, Script, needs_build

AREA, SITE, UNIT = 0x8C032B10, 0x8C0EE074, 0x8C388570
VEC = USER + 0x1000
bits = lambda *v: struct.unpack("<%dI" % len(v), struct.pack("<%df" % len(v), *v))            # noqa: E731


class Chaine(unittest.TestCase):
    def test_accroche(self):
        a, b = (json.loads((REPO / "ext/lampes330" / n).read_text(encoding="utf-8")) for n in ("core.json", "ext.json"))
        self.assertEqual(a, b)
        self.assertEqual([(h["kind"], int(h["at"], 16), int(h["expect"], 16)) for h in a["hooks"]], [("word", SITE, UNIT)])
        self.assertIn('"lampes330" / "core.json"', (REPO / "tools/dc/zone169.py").read_text(encoding="utf-8"))


@needs_build
class Direction(unittest.TestCase):
    def test_direction(self):
        """Y et Z retournés dans la zone 0x12 seulement. Vecteurs déjà unitaires : njUnitVector utilise fipr, absent de
        qemu-sh4 (talon)."""
        import test_code_machine as tcm
        ex = tcm.extension("lampes330")
        fn = next(v for k, v in ex["sym"].items() if k.lstrip("_") == "ext330_lamp_direction")
        self.assertIn((SITE, fn), ex["hooks"])
        for area in (0x12, 0, 1, 5, 0xF, 0x11):
            for v in ((0.0, -0.6, -0.8), (0.8, 0.0, 0.6), (-0.6, 0.8, 0.0)):
                m = tcm.Machine(ex["exe"], {AREA: (area, False), UNIT: (0, False)}, {ex["base"]: ex["payload"] + bytes(ex["bss"])})
                s = Script()
                for k, x in enumerate(bits(*v)):
                    s.w32(VEC + 4 * k, x)
                s.call(fn, VEC, keep=False).dump(VEC, 12)
                got = struct.unpack("<3f", m.run(s)[-1])
                k = -1 if area == 0x12 else 1
                for g, w in zip(got, (v[0], k * v[1], k * v[2])):
                    self.assertAlmostEqual(g, w, 6, (area, v))


if __name__ == "__main__":
    unittest.main()
