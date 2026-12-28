"""Phase 194 (docs/dc/314-labo.md) : le Labo, variante 1 de la ville. Liaison, mots détournés, outil."""
import struct
import unittest

from common import REPO, exe, needs, tool, u32
from test_code_machine import extension, needs_build

GC = REPO / "disc" / "extract" / "files"
# mot détourné -> (valeur d'origine, symbole de l'extension)
WORDS = {0x8C0208B0: (0x8C177DDC, "_ext194_intro_flag"), 0x8C122E5C: (0x8C1C1328, "_ext194_air_cars"),
         0x8C122E4C: (0x8C1AA55C, "_ext194_bgm_cols"), 0x8C0215A4: (0x8C2F2FE4, "_ext194_return_point"),
         0x8C0B4E54: (0x8C290B08, "_ext194_pipe_angles"), 0x8C0B4E58: (0x8C290AD8, "_ext194_pipe_points"),
         0x8C0A4D1C: (0x8C290628, "_ext337_talk_views")}


@needs_build
class Liaison(unittest.TestCase):
    def test_mots(self):
        """Sept mots de réserve détournés, chacun vers son symbole ; valeurs d'origine dans le jeu."""
        e = extension("zone194")
        pipe = {a: v for a, v in dict(e["hooks"]).items() if 0x8C0B415C <= a < 0x8C0B4DC4}      # phase 364 : valeurs, test_telepipe364
        self.assertEqual(len(pipe), 7)
        self.assertEqual({a: v for a, v in dict(e["hooks"]).items() if a not in pipe}, {a: e["sym"][s] for a, (_v, s) in WORDS.items()})
        for a, (v, _s) in WORDS.items():
            self.assertEqual(u32(a), v, hex(a))
        for n in ("_ext194_city_pairs", "_ext194_city_pairs_ult"):
            self.assertIn(n, e["sym"])
        self.assertLess(len(e["payload"]) + e["bss"], 0x600)

    def test_mots_uniques(self):
        """Les mots détournés ne sont lus que par leur fonction : aucune autre copie de leur valeur dans la réserve voisine."""
        img = exe()
        for a, (v, _s) in WORDS.items():
            near = [b for b in range(a - 0x400, a + 0x400, 4) if b != a and struct.unpack_from("<I", img, b - 0x8C010000)[0] == v]
            self.assertEqual(near, [], hex(a))


class Vues(unittest.TestCase):
    @needs_build
    @needs(GC / "PsoV3.dol")
    def test_vues_du_labo(self):
        """Phase 337 : les vues des comptoirs du Labo sont celles que le GC choisit, comptoir par comptoir."""
        d = (GC / "PsoV3.dol").read_bytes()
        seg = list(zip(struct.unpack_from(">18I", d, 0), struct.unpack_from(">18I", d, 0x48), struct.unpack_from(">18I", d, 0x90)))

        def gc(fmt, va):
            return struct.unpack_from(">" + fmt, d, next(f + va - a for f, a, n in seg if n and a <= va < a + n))
        city, labo = gc("7i", 0x8044C150), gc("7i", 0x8044C16C)          # par genre de comptoir : vue en ville, vue au Labo
        self.assertEqual(sorted(city), list(range(7)))                   # en ville, mêmes numéros que le DC
        e = extension("zone194")
        at = e["sym"]["_ext337_labo_views"] - e["base"]
        for c, v in zip(city, labo):
            got = struct.unpack_from("<6f", e["payload"], at + 0x18 * c)
            self.assertEqual(got, gc("6f", 0x80437480 + 0x18 * v), c)


class Outil(unittest.TestCase):
    def test_etage0(self):
        """La ligne de l'étage 0 que l'outil remplace existe une seule fois dans ext/zone190."""
        s = (REPO / "ext" / "zone190" / "zone190.cpp").read_text(encoding="utf-8")
        self.assertEqual(s.count("    { 0, 0, 0, 1 },\n"), 1)

    @needs(GC / "gsl_set_object.gsl", GC / "gsl_set_enemy.gsl", GC / "map_labo00d.dat")
    def test_placements(self):
        """Labo : 24 objets gardés sur 52, 19 PNJ tous retypés et muets, 18 lumières."""
        z = tool("zone194")
        import sys
        sys.path.insert(0, str(REPO / "tools"))
        from convert import gsl
        S = {}
        for g in ("gsl_set_object.gsl", "gsl_set_enemy.gsl"):
            for e in gsl.read((GC / g).read_bytes()):
                S[e.name] = e.payload()
        objs, cnt = z.labo_objects(S[z.SET_NAME + "o.dat"])
        self.assertEqual((sum(cnt.values()), len(objs)), (52, 24))
        self.assertEqual({struct.unpack_from("<H", x)[0] for x in objs}, z.KEEP - {0x12})   # 0x12 : quêtes seulement (phase 381)
        npcs = z.labo_npcs(S[z.SET_NAME + "e.dat"])
        self.assertEqual(len(npcs), 19)
        for x in npcs:
            self.assertIn(struct.unpack_from("<H", x)[0], set(z.NPCS.values()))
            self.assertEqual(struct.unpack_from("<II", x, 0x38), (0, 0))
        self.assertEqual(len(z.lights((GC / z.LIGHTS_GC).read_bytes())) // 0x44, 18)


if __name__ == "__main__":
    unittest.main()
