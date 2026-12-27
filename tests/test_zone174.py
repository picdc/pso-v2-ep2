"""Phase 174, arène du Gol Dragon : écrans, colonnes, décor de démo, zone, placements, caméras, fichiers."""
import collections
import functools
import math
import pathlib
import struct
import tempfile
import types
import unittest

from common import REPO, needs, tool
from test_code_machine import LOG, USER, Machine, Script, extension, log_entries, needs_build, needs_qemu

GC = REPO / "disc" / "extract" / "files"
MALLOC, LOAD, RELEASE, ALLOC, FREE = 0x8C011ECC, 0x8C03D954, 0x8C03DF84, 0x8C122AC8, 0x8C122B3C
CTOR, DTOR, CLEARED, RAND, ENEMY, DEMO = 0x8C0330E4, 0x8C03311C, 0x8C09EB18, 0x8C12BD28, 0x8C012A14, 0x8C47FBC8
SCROLL, SET_TEX, DRAW = 0x8C0344F0, 0x8C0345CC, 0x8C3B7642
ZONE = dict(bank=0x8C05FBD8, bgm=0x8C100798, stop=0x8C100894, streams=0x8C100998, shared=0x8C122EC8, unshared=0x8C122F18,
            common=0x8C122F68, light=0x8C013FC8)
LISTS = (0x8C1083A0, 0x8C1083EC, 0x8C059EB8, 0x8C059EF8, 0x8C0871E0, 0x8C087448, 0x8C0888CC, 0x8C08892C, 0x8C086184, 0x8C0861E0)
MODEL, ENTRY, MOTIONS, NODES, OBJ, OBJ2 = (USER + k * 0x1000 for k in range(6))


@functools.lru_cache(None)
def built():
    e = extension("arena174")
    return e["exe"], {e["base"]: e["payload"] + bytes(e["bss"])}, {k.lstrip("_"): v for k, v in e["sym"].items()}


@functools.lru_cache(None)
def machine(cleared=0, rnd=0x4000):
    """Tous les objets sortent de la même adresse."""
    stubs = {a: (0, False) for a in (LOAD, RELEASE, FREE, CTOR, DTOR, SCROLL, SET_TEX, DRAW, *ZONE.values(), *LISTS)}
    stubs.update({MALLOC: (MODEL, False), ALLOC: (OBJ, False), CLEARED: (cleared, False), RAND: (rnd, False),
                  ENEMY: (USER + 0x8000, False)})
    img, seg, _ = built()
    return Machine(img, stubs, seg)


def names(m, raw):
    return [(m.stubs[e[0]][0],) + e[1:5] for e in log_entries(raw)]


def model(s, sym, frames=30):
    """Modèle d'essai : cinq petits écrans, un grand, une colonne, une salle à deux enfants."""
    s.w32(MODEL + 0x42C, ENTRY).w32(MODEL + 0x430, MOTIONS).w32(MOTIONS + 4, NODES + 0xF00).w32(NODES + 0xF04, frames)
    node = lambda k: NODES + 0x40 * k
    for k in range(4):
        s.w32(ENTRY + 16 * k + 8, node(k))
    for k in range(12):
        s.w32(node(k) + 4, NODES + 0xE00)
    chain = [4, 5, 6, 7, 8]
    s.w32(node(0) + 0x2C, node(4)).w32(node(3) + 0x2C, node(9)).w32(node(9) + 0x30, node(10))
    for a, b in zip(chain, chain[1:]):
        s.w32(node(a) + 0x30, node(b))
    return s.w32(sym["ext174_arena_model"], MODEL)


@needs_qemu
@needs_build
class Decor(unittest.TestCase):
    def test_creation(self):
        """Six écrans ; le décor de démo seulement si le boss n'est pas vaincu."""
        sym = built()[2]
        for cleared in (0, 1):
            m = machine(cleared)
            raw, = m.run(model(Script(), sym).call(sym["ext174_arena_create"], keep=False).dump(LOG, 4096))
            self.assertEqual([e[0] for e in names(m, raw)].count(CTOR), 7 - cleared)

    def test_images_des_ecrans(self):
        """Chaque suite reste dans ses images (0 à 2, 3 à 5, 6 à 10), toutes vues."""
        sym, s = built()[2], Script()
        for image in (1, 2, 3):
            for t in range(0, 270, 1 if image != 2 else 30):
                s.w32(OBJ + 0x24, image).w32(OBJ + 0x28, t).call(sym["ext174_monitor_texture"], OBJ)
        got = iter(machine().run(s))
        for image, n, want in ((1, 270, {0, 1, 2}), (2, 9, {3, 4, 5}), (3, 270, {6, 7, 8, 9, 10})):
            self.assertEqual({next(got) for _ in range(n)}, want)

    def test_changement_d_image(self):
        sym = built()[2]
        for rnd, image, timer in ((0, 1, 300), (0x4000, 2, 450), (0x7FFF, 3, 599)):
            s = Script().w32(OBJ + 0x24, 0).w32(OBJ + 0x28, 2).call(sym["ext174_monitor_run_task"], OBJ, keep=False)
            s.dump(OBJ + 0x24, 8).call(sym["ext174_monitor_run_task"], OBJ, keep=False).dump(OBJ + 0x24, 8)
            a, b = machine(0, rnd).run(s)
            self.assertEqual((struct.unpack("<2l", a), struct.unpack("<2l", b)), ((0, 1), (image, timer)))

    def ring(self, x, z):
        """Points des quatre anneaux autour de (x, z)."""
        sym, s, out = built()[2], Script(), []
        s.data(OBJ, struct.pack("<3f", x, 0.0, z))
        for n in range(4):
            s.call(sym["ext174_ring_points"], OBJ, n, OBJ + 0x100).dump(OBJ + 0x100, 12 * 18)
        got = machine().run(s)
        for n, raw in zip(got[::2], got[1::2]):
            out.append([(p[0], p[2]) for p in list(struct.iter_unpack("<3f", raw))[:n]])
        return out

    def test_anneaux(self):
        """1, 6, 12 puis 18 colonnes ; trame hexagonale de côté 43,3, sans doublon."""
        rings = self.ring(0.0, 0.0)
        self.assertEqual([len(r) for r in rings], [1, 6, 12, 18])
        at = [p for r in rings for p in r]
        self.assertTrue(all(abs((x * x + z * z) ** .5 - 43.3) < .1 for x, z in rings[1]), rings[1])
        self.assertTrue(all(min((x - a) ** 2 + (z - b) ** 2 for a, b in at if (a, b) != (x, z)) ** .5 > 43 for x, z in at))

    def test_pas_des_anneaux(self):
        """Un anneau aux pas 0, 5, 10 et 15, puis l'objet se détruit."""
        sym = built()[2]
        for steps, n in ((1, 1), (5, 1), (6, 7), (11, 19), (16, 37)):
            s = model(Script(), sym)
            s.call(sym["ext174_arena_create"], keep=False).fill(OBJ2, 0, 0x40).clear_log()
            for _ in range(steps):
                s.call(sym["ext174_ring_run_task"], OBJ2, keep=False)
            m = machine()
            raw, o = m.run(s.dump(LOG, 0x4000).dump(OBJ2, 8))
            self.assertEqual([e[0] for e in names(m, raw)].count(CTOR), n, steps)
            self.assertEqual(struct.unpack_from("<H", o, 4)[0] & 1, steps == 16)

    def test_bord(self):
        """Près du bord, les colonnes au-delà de 373 du centre sont omises."""
        at = [p for r in self.ring(360.0, 0.0) for p in r]
        self.assertTrue(0 < len(at) < 37)
        self.assertTrue(all(x * x + z * z <= 373.1 ** 2 for x, z in at))

    def test_colonne(self):
        """Frappe à chaque pas jusqu'à la dernière image, puis se détruit."""
        sym = built()[2]
        for n, calls, dead in ((10, 10, 0), (29, 29, 1)):
            s = model(Script(), sym).w32(OBJ + 0x2C, 0).w32(OBJ + 4, 0)
            for _ in range(n):
                s.call(sym["ext174_pillar_run_task"], OBJ, keep=False)
            c, o = machine().run(s.dump(sym["ext174_test_calls"], 20).dump(OBJ, 8))
            self.assertEqual((struct.unpack("<5l", c)[4], struct.unpack_from("<H", o, 4)[0] & 1), (calls, dead))

    def test_salle_de_demo(self):
        sym = built()[2]
        for over in (0, 1):
            s = model(Script(), sym).w32(sym["ext174_test_intro"], over).w32(OBJ + 4, 0)
            m = machine()
            raw, o = m.run(s.call(sym["ext174_demo_run_task"], OBJ, keep=False).dump(LOG, 1024).dump(OBJ, 8))
            self.assertEqual([e[2:5] for e in names(m, raw) if e[0] == SCROLL], [(0, 1, 3), (0, 0x14, 1)])
            self.assertEqual(struct.unpack_from("<H", o, 4)[0] & 1, over)


@needs_qemu
@needs_build
class Zone(unittest.TestCase):
    def test_chargement_et_liberation(self):
        """La libération suit la carte chargée, même si la variante a changé entre-temps ; caméras selon la carte."""
        sym = built()[2]
        for variant, after in ((8, 0), (7, 8), (0, 8)):
            m, s = machine(), Script().w32(sym["ext174_test_variant"], variant)
            s.call(sym["ext174_area_init"], keep=False).dump(sym["ext174_demo_entries"], 24).dump(DEMO, 12)
            s.w32(sym["ext174_test_variant"], after).call(sym["ext174_area_release"], keep=False)
            entries, demo, calls = m.run(s.dump(sym["ext174_test_calls"], 16))
            boss = variant == 8
            self.assertEqual([f for _d, f in struct.iter_unpack("<2I", entries)], [0x0C, 0x0C, 0x48 if boss else 0x0D])
            self.assertEqual([v != 0 for v in struct.unpack("<3I", demo)], [False, boss, boss])
            self.assertEqual(struct.unpack("<4l", calls), (1, 1, 0, 0) if boss else (0, 0, 1, 1))

    def test_relecture(self):
        """Trois passages : autant de libérations que de chargements."""
        sym, s, m = built()[2], Script(), machine()
        for _ in range(3):
            s.call(sym["ext174_area_init"], keep=False).call(sym["ext174_area_release"], keep=False)
        raw, = m.run(s.dump(LOG, 0x8000))
        calls = [e[0] for e in names(m, raw)]
        for a, b in ((ZONE["shared"], ZONE["unshared"]), (ZONE["bgm"], ZONE["stop"]), *zip(LISTS[::2], LISTS[1::2])):
            self.assertEqual((calls.count(a), calls.count(b)), (3, 3))


def rec(t, x, z, group=0):
    b = bytearray(0x44)
    struct.pack_into("<H", b, 0, t)
    struct.pack_into("<2H", b, 0xA, group, 1)
    struct.pack_into("<3f", b, 0x10, x, 0.0, z)
    return bytes(b)


class Sol(unittest.TestCase):
    """Grands triangles du sol recoupés (gj.split_triangles) : le DC jette ceux qui passent derrière la caméra."""

    def setUp(self):
        tool("zone174")
        from convert import gj
        self.gj = gj

    def edges(self, md, lo, hi):
        P = md.values[1]
        for _me, t in self.gj.model_triangles(md):
            v = [P[x[1]] for x in t]
            if all(lo <= p[1] <= hi for p in v):
                yield from ((v[i], v[(i + 1) % 3]) for i in range(3))

    def test_eventail(self):
        """Disque en éventail : arêtes bornées, aire gardée, aucun bord ouvert à l'intérieur, murs intacts."""
        gj, n = self.gj, 12
        md = types.SimpleNamespace()
        ring = [(400 * math.cos(2 * math.pi * k / n), 0.0, 400 * math.sin(2 * math.pi * k / n)) for k in range(n)]
        md.values = {1: [(0.0, 0.0, 0.0)] + ring + [(0.0, 300.0, 0.0)], 3: [(0, 0, 0, 255), (255, 255, 255, 255)]}
        fan = [{1: 0, 3: 0}] + [{1: 1 + k % n, 3: 1} for k in range(n + 1)]
        wall = [{1: 1, 3: 0}, {1: 2, 3: 0}, {1: n + 1, 3: 0}]
        md.opaque, md.trans = [types.SimpleNamespace(prims=[(0xA0, fan), (0x90, wall)])], []
        area = lambda: sum(abs((b[0] - a[0]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[0] - a[0])) / 2
                           for a, b, c in ([md.values[1][x[1]] for x in t] for _m, t in gj.model_triangles(md)))
        before = area()
        self.assertGreater(gj.split_triangles(md, 60, -20, 20), 0)
        self.assertAlmostEqual(area(), before, 3)
        self.assertEqual(md.opaque[0].prims[1], (0x90, wall))
        count = collections.Counter(frozenset(tuple(round(c, 3) for c in p) for p in e) for e in self.edges(md, -20, 20))
        self.assertTrue(all(math.dist(*e) <= 60.01 for e in self.edges(md, -20, 20)))
        rim = lambda e: all(math.hypot(p[0], p[2]) > 380 for p in e)
        self.assertTrue(all(c == 2 or rim(e) for e, c in count.items()))

    @needs(GC / "Scene" / "map_boss08n.rel")
    def test_carte(self):
        r, _out, _rel = self.gj.read_map_nrel((GC / "Scene" / "map_boss08n.rel").read_bytes())
        edge, lo, hi = (float(x) for x in self.z().SPLIT.split(","))
        long = lambda: sum(math.dist(*e) > edge + .01 for m in r.models.values() for e in self.edges(m, lo, hi))
        self.assertGreater(long(), 100)
        for m in r.models.values():
            self.gj.split_triangles(m, edge, lo, hi)
        self.assertEqual(long(), 0)

    @staticmethod
    def z():
        return tool("zone174")


class Fichiers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z = tool("zone174")

    def test_placements(self):
        o = rec(2, -237, -42, 1) + rec(0x92, 0, 0, 1) + b"".join(rec(0, 100 + k, 300) for k in range(4)) + rec(8, 128, 319)
        e = struct.pack("<H", 0xC0) + bytes(0x46)
        objs, boss, warp = self.z.placements(o, e, lambda x, z: 2.0)
        self.assertEqual([struct.unpack_from("<H", x)[0] for x in objs], [0, 0, 0, 0, 8])
        self.assertEqual([struct.unpack_from("<f", x, 0x14)[0] for x in objs], [2.0] * 4 + [0.0])
        self.assertEqual((struct.unpack_from("<H", boss)[0], struct.unpack_from("<3f", warp, 0x10)), (0xCC, (-237.0, 2.0, -42.0)))
        with self.assertRaises(SystemExit):
            self.z.placements(o, e, lambda x, z: None)                              # hors du sol
        with self.assertRaises(SystemExit):
            self.z.placements(o[0x44:], e, lambda x, z: 2.0)                        # pas de téléporteur

    def test_rangs_reserves(self):
        """Les enfants du boss ont leurs rangs d'ennemis : sinon ils marquent l'état des monstres suivants de la quête."""
        z = self.z
        saved = z.zone154.CREATE
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "zone154_tables.cpp"
            p.write_text("struct CE154 {\next154_enemy_create[ENE_TEMPLE + 1]\n    { 0xFFFF, 0, 250000.0f, 0 },\n", encoding="utf-8")
            try:
                z.enemy_table(pathlib.Path(d))
                self.assertEqual(z.zone154.CREATE[-1][::2], (0xCC, 5))
            finally:
                z.zone154.CREATE = saved
            self.assertIn("ext174_dragon_create, 250000.0f, 5 },", p.read_text(encoding="utf-8"))

    @needs(GC / "Bo08OpCam.rel", GC / "Bo08EnCam.rel")
    def test_cameras(self):
        for src, _name, _n in self.z.CAMS.values():
            rel = (GC / src).read_bytes()
            frames = self.z.camera_frames(rel)
            data, node = self.z.zone168.camera_njm(rel, frames)
            self.assertTrue(30 < frames < 2000)
            self.assertEqual(data[:4], b"NCAM")
            self.assertTrue(node[1] and node[0x40])

    @needs(GC / "bm_obj_boss8_monitor.bml", GC / "bm_obj_boss8_piller.bml", GC / "bm_obj_boss8_demoroom.bml")
    def test_decor(self):
        with tempfile.TemporaryDirectory() as d:
            out = self.z.decor(GC, pathlib.Path(d), lambda s: None)
        from convert import bml
        e = bml.read(out[self.z.OUT_BML], False).entries
        self.assertEqual([struct.unpack_from("<H", x.texture(), 10)[0] for x in e if x.tex], [11, 2, 4])


if __name__ == "__main__":
    unittest.main()
