"""Phase 194 (docs/dc/314-labo.md) : le Labo, variante 1 de la ville. Liaison, mots détournés, outil."""
import struct
import unittest

from common import REPO, exe, needs, tool, u32
from test_code_machine import extension, needs_build

GC = REPO / "disc" / "extract" / "files"
ROM = REPO / "decomp" / "build" / "baserom.bin"
# mot détourné -> (valeur d'origine, symbole de l'extension)
WORDS = {0x8C0208B0: (0x8C177DDC, "_ext194_intro_flag"), 0x8C122E5C: (0x8C1C1328, "_ext194_air_cars"),
         0x8C122E4C: (0x8C1AA55C, "_ext194_bgm_cols"), 0x8C0215A4: (0x8C2F2FE4, "_ext194_return_point"),
         0x8C0B4E54: (0x8C290B08, "_ext194_pipe_angles"), 0x8C0B4E58: (0x8C290AD8, "_ext194_pipe_points"),
         0x8C0A4D1C: (0x8C290628, "_ext337_talk_views"), 0x8C173790: (0x8C173104, "_ext490_zone_script")}


@needs_build
class Liaison(unittest.TestCase):
    def test_mots(self):
        """Huit mots de réserve détournés, chacun vers son symbole ; valeurs d'origine dans le jeu."""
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
        """Labo : 24 objets gardés sur 52, 19 PNJ retypés, dont 12 qui parlent (phase 490), 18 lumières."""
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
            self.assertEqual(struct.unpack_from("<H", x, 0xE)[0], 0)
        gc = S[z.SET_NAME + "e.dat"]
        want = [struct.unpack_from("<2f", gc, i + 0x38) for i in range(0, len(gc) - 0x47, 0x48)]
        self.assertEqual([struct.unpack_from("<2f", x, 0x38) for x in npcs], want)      # mêmes dialogues qu'au GC
        self.assertEqual(sorted(int(m) for m, _l in want if m), list(range(1050, 1062)))
        self.assertEqual([struct.unpack_from("<f", x, 0x38)[0] for x in npcs if struct.unpack_from("<f", x, 0x30)[0] == 1009.0], [1055.0])
        self.assertEqual(len(z.lights((GC / z.LIGHTS_GC).read_bytes())) // 0x44, 18)

    @needs(*(GC / f"map_labo_off_{x}.bin" for x in "jegfs"), ROM)
    def test_scripts(self):
        """Phase 490 : cinq scripts de zone traduits ; chaque étiquette d'un PNJ existe ; mêmes textes et mêmes drapeaux qu'au GC."""
        z = tool("zone194")
        q = z._load("quest216")
        files = z.zone_scripts(GC, ROM.read_bytes(), lambda _s: None)
        self.assertEqual(len(files), 5)
        fmts = z._load("zone144").op_formats(ROM.read_bytes())
        for path, b in files.items():
            src = q.gc_quest((GC / path.rsplit("/", 1)[1].lower()).read_bytes())
            dc = q.Quest(b)
            for lab in (500, 501, 520, 540, 560, 580, 600, 620, 640, 660, 680, 700, 720):
                self.assertNotEqual(dc.labels[lab], 0xFFFFFFFF, (path, lab))
            ins = q.decode(src)
            gc_text = [a[0] for _p, op, a in ins if op == 0x4E]
            out = q.disasm(bytes(dc.code), dc.labels, fmts)
            self.assertEqual([x for _p, op, a in out for x in a if op in (0x50, 0x5B) and isinstance(x, bytes)], gc_text)
            for op in (0x13, 0x17):                              # gset, gget
                self.assertEqual([a[0] for _p, o, a in out if o == op], [a[0] for _p, o, a in ins if o == op])
        self.assertTrue(all(len(p.rsplit("/", 1)[1]) == len("map_city_off_e.bin") for p in files))


if __name__ == "__main__":
    unittest.main()
