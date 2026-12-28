"""Phase 173, arène du Barba Ray : tunnel (défilement, déport, arrêt), zone, placements, caméras, fichiers."""
import functools
import pathlib
import struct
import tempfile
import unittest

from common import REPO, needs, tool
from test_code_machine import LOG, USER, Machine, Script, extension, log_entries, needs_build, needs_qemu

GC = REPO / "disc" / "extract" / "files"
MALLOC, LOAD, RELEASE, ALLOC, FREE = 0x8C011ECC, 0x8C03D954, 0x8C03DF84, 0x8C122AC8, 0x8C122B3C
CTOR, DTOR, COLLI, COLLI_DTOR, SPHERES = 0x8C0330E4, 0x8C03311C, 0x8C052214, 0x8C052284, 0x8C0524A8
REGISTER, REMOVE, CLEARED, SPLASH, DUST, WARP = 0x8C054290, 0x8C0542B0, 0x8C09EB18, 0x8C185E2C, 0x8C1B0F50, 0x8C033FCC
PVM, TEX_FREE, RAND, DEMO = 0x8C118BAC, 0x8C38A474, 0x8C12BD28, 0x8C47FBC8
ZONE = dict(bank=0x8C05FBD8, bgm=0x8C100798, stop=0x8C100894, streams=0x8C100998, shared=0x8C122EC8, unshared=0x8C122F18,
            common=0x8C122F68, light=0x8C013FC8, root=0x8C185CE8, dust=0x8C1B0C88, dustctrl=0x8C1B0DB4)
LISTS = (0x8C1083A0, 0x8C1083EC, 0x8C059EB8, 0x8C059EF8, 0x8C0871E0, 0x8C087448, 0x8C0888CC, 0x8C08892C, 0x8C086184, 0x8C0861E0)
MODEL, ENTRY, MOTIONS, MOTION, OBJ = (USER + k * 0x1000 for k in range(5))
# Tunnel173 : état, rang, x, vitesse, distance, déport… ; les tronçons suivent le profil de vitesse
HEAD, SEG = 0x20, 0x20 + 28 + 0x2C


@functools.lru_cache(None)
def built():
    e = extension("arena173")
    return e["exe"], {e["base"]: e["payload"] + bytes(e["bss"])}, {k.lstrip("_"): v for k, v in e["sym"].items()}


@functools.lru_cache(None)
def machine(cleared=0):
    """Tous les objets sortent de la même adresse."""
    stubs = {a: (0, False) for a in (LOAD, RELEASE, FREE, CTOR, DTOR, COLLI, COLLI_DTOR, SPHERES, REGISTER, REMOVE, SPLASH,
                                     DUST, WARP, PVM, TEX_FREE, *ZONE.values(), *LISTS)}
    stubs.update({MALLOC: (MODEL, False), ALLOC: (OBJ, False), CLEARED: (cleared, False), RAND: (0x4000, False)})
    img, seg, _ = built()
    return Machine(img, stubs, seg)


def names(m, raw):
    return [(m.stubs[e[0]][0],) + e[1:5] for e in log_entries(raw)]


@needs_qemu
@needs_build
class Tunnel(unittest.TestCase):
    def start(self):
        """Un modèle prêt, un tunnel construit à la main : le tas d'essai n'a qu'une place, la collision l'écraserait."""
        sym, s = built()[2], Script()
        s.call(sym["ext173_area_init"], keep=False)      # lecture ratée : pas de modèle, pas de tunnel
        s.w32(MODEL + 0x42C, ENTRY).w32(MODEL + 0x430, MOTIONS)
        for k in range(3):
            s.w32(MOTIONS + 8 * k + 4, MOTION)
        s.w32(MOTION + 4, 30).w32(sym["ext173_tunnel_model"], MODEL)
        return sym, s

    def go(self, frames, before=(), roll=0):
        sym, s = self.start()
        s.call(sym["ext173_tunnel_setup"], OBJ, 0, keep=False).clear_log()
        if roll:
            s.call(sym["ext173_test_run"], OBJ, roll, keep=False)
        for f in before:
            s.call(sym[f], keep=False)
        s.call(sym["ext173_test_run"], OBJ, frames, keep=False)
        m = machine()
        head, seg, raw = m.run(s.dump(OBJ + HEAD, 28).dump(OBJ + SEG, 56).dump(LOG, 0x10000), 60)
        segs = sorted((round(z, 2), t) for t, z in struct.iter_unpack("<lf", seg) if t >= 0)
        return struct.unpack("<2l3flf", head), segs, names(m, raw)

    def test_depart(self):
        (state, _k, x, speed, _o, _s, _d), segs, _log = self.go(0)
        self.assertEqual((state, x, speed), (0, 0.0, 0.0))
        self.assertEqual(segs, [(-1600.0, 2), (-800.0, 2), (0.0, 0), (800.0, 2), (1600.0, 2), (2400.0, 2)])

    def test_defilement(self):
        """Accélération de 0,05 par trame jusqu'à 9,2593 ; tronçons toujours jointifs, sur toute la portée."""
        self.assertAlmostEqual(self.go(100)[0][3], 5.0, 3)
        for n in (186, 400, 1500):
            head, segs, log = self.go(n)
            self.assertAlmostEqual(head[3], 9.259259, 4)
            zs = [z for z, _t in segs]
            self.assertTrue(all(abs(b - a - 800) < .1 for a, b in zip(zs, zs[1:])), zs)
            self.assertTrue(-2400 < zs[0] <= -1590 and 1590 < zs[-1] <= 2400, zs)
            self.assertEqual(len([e for e in log if e[0] == DUST]), n // 30)

    def test_deport(self):
        """150 unités au plus, dans le sens demandé, puis retour à zéro."""
        for f, sign in (("ext173_tunnel_spin_positive", 1), ("ext173_tunnel_spin_negative", -1)):
            head = self.go(400, [f])[0]
            self.assertEqual(head[5], 2)
            self.assertAlmostEqual(head[2], 150.0 * sign, delta=2)
        sym, s = self.start()
        s.call(sym["ext173_tunnel_setup"], OBJ, 0, keep=False).call(sym["ext173_tunnel_spin_positive"], keep=False)
        s.call(sym["ext173_test_run"], OBJ, 400, keep=False).call(sym["ext173_tunnel_stop_spin"], keep=False)
        s.call(sym["ext173_test_run"], OBJ, 400, keep=False)
        head, = machine().run(s.dump(OBJ + HEAD, 28))
        self.assertEqual(struct.unpack("<2l3flf", head)[2:6:3], (0.0, 0))

    def test_arret(self):
        """Arrêt demandé : le quai (tronçon 4) vient en z = 0, décalé de 50 ; le téléporteur n'apparaît qu'une fois."""
        head, _segs, log = self.go(400, ["ext173_tunnel_stop_scroll"], 300)
        self.assertEqual((head[0], [e for e in log if e[0] == WARP]), (1, []))
        head, segs, log = self.go(2000, ["ext173_tunnel_stop_scroll"], 300)
        self.assertEqual((head[0], head[2], head[3]), (2, -50.0, 0.0))
        dock = [z for z, t in segs if t == 4]
        self.assertEqual(len(dock), 1)
        self.assertLess(abs(dock[0]), 1.0)
        warp = [e for e in log if e[0] == WARP]
        self.assertEqual(len(warp), 1)
        base, data = next(iter(built()[1].items()))          # TObjBase_init_from_set_entry : +8 salle, +0xC position, +0x24 échelle
        rec = data[warp[0][1] - base:]
        self.assertEqual((struct.unpack_from("<h", rec, 8)[0], struct.unpack_from("<3f", rec, 0xC),
                          struct.unpack_from("<3f", rec, 0x24)), (1, (285.0, 25.0, 0.0), (1.0, 1.0, 1.0)))

    def test_creation(self):
        """Collision posée pendant le combat seulement ; boss déjà vaincu : quai en place et téléporteur."""
        for cleared in (0, 1):
            sym, s = self.start()
            m = machine(cleared)
            raw, = m.run(s.clear_log().call(sym["ext173_tunnel_create"], keep=False).dump(LOG, 2048))
            calls = [e[0] for e in names(m, raw)]
            self.assertEqual((calls.count(REGISTER), calls.count(WARP), calls.count(SPLASH)), (1 - cleared, cleared, 2))


@needs_qemu
@needs_build
class Zone(unittest.TestCase):
    def test_chargement_et_liberation(self):
        """La libération suit la carte chargée, même si la variante a changé entre-temps ; caméras selon la carte."""
        sym = built()[2]
        for variant, after in ((7, 0), (6, 7), (0, 7)):
            m, s = machine(), Script().w32(sym["ext173_test_variant"], variant)
            s.call(sym["ext173_area_init"], keep=False).dump(sym["ext173_demo_entries"], 24).dump(DEMO, 12)
            s.w32(sym["ext173_test_variant"], after).call(sym["ext173_area_release"], keep=False)
            entries, demo, calls = m.run(s.dump(sym["ext173_test_calls"], 16))
            boss = variant == 7
            self.assertEqual([f for _d, f in struct.iter_unpack("<2I", entries)], [0x0C, 0x0C, 0x0C if boss else 0x48])
            self.assertEqual([v != 0 for v in struct.unpack("<3I", demo)], [False, boss, boss])
            self.assertEqual(struct.unpack("<4l", calls), (1, 1, 0, 0) if boss else (0, 0, 1, 1))

    def test_relecture(self):
        """Trois passages : autant de libérations que de chargements, dans le même ordre inverse."""
        sym, s, m = built()[2], Script(), machine()
        for _ in range(3):
            s.call(sym["ext173_area_init"], keep=False).call(sym["ext173_area_release"], keep=False)
        raw, = m.run(s.dump(LOG, 0x8000))
        calls = [e[0] for e in names(m, raw)]
        for a, b in ((ZONE["shared"], ZONE["unshared"]), (ZONE["bgm"], ZONE["stop"]), *zip(LISTS[::2], LISTS[1::2])):
            self.assertEqual((calls.count(a), calls.count(b)), (3, 3))


class Fichiers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z = tool("zone173")

    @needs(GC / "map_boss02jmo.dat", GC / "map_boss02jme.dat")
    def test_placements(self):
        o, e = self.z.placements((GC / "map_boss02jmo.dat").read_bytes(), (GC / "map_boss02jme.dat").read_bytes(),
                                 lambda x, z: 12.0)
        rows = [o[i:i + 0x44] for i in range(0, len(o), 0x44)]
        self.assertEqual([struct.unpack_from("<H", x)[0] for x in rows], [0, 0, 0, 0, 8])
        self.assertEqual([struct.unpack_from("<f", x, 0x14)[0] for x in rows[:4]], [12.0] * 4)
        self.assertEqual((struct.unpack_from("<H", e)[0], struct.unpack_from("<H", e, 6)[0], len(e)), (0xCB, 47, 0x48))

    def test_rangs_reserves(self):
        """Les enfants du boss ont leurs rangs d'ennemis : sinon ils marquent l'état des monstres suivants de la quête."""
        z = self.z
        saved = z.zone154.CREATE
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "zone154_tables.cpp"
            p.write_text("struct CE154 {\next154_enemy_create[ENE_TEMPLE + 1]\n    { 0xFFFF, 0, 250000.0f, 0 },\n", encoding="utf-8")
            try:
                z.enemy_table(pathlib.Path(d))
                self.assertEqual(z.zone154.CREATE[-1][::2], (0xCB, 47))
            finally:
                z.zone154.CREATE = saved
            self.assertIn("ext173_barba_create, 250000.0f, 47 },", p.read_text(encoding="utf-8"))

    def test_sortie(self):
        """Le téléporteur du code et la sortie du script sont au même endroit."""
        src = (self.z.EXT / "arena173.cpp").read_text(encoding="utf-8")
        x, y, z = self.z.EXIT
        self.assertIn(f"{{ {x:.1f}f, {y:.1f}f, {z:.1f}f }}", src[src.index("warp_rec = "):][:200])

    @needs(GC / "bo07opcam.rel", GC / "Bo07EnCam.rel")
    def test_cameras(self):
        for src, _name, frames in self.z.CAMS.values():
            data, node = self.z.zone168.camera_njm((GC / src).read_bytes(), frames)
            self.assertEqual(data[:4], b"NCAM")
            self.assertTrue(node[1] and node[0x40])

    @needs(GC / "bm_obj_boss7_common.bml", GC / "obj_boss7_common.GVM")
    def test_tunnel(self):
        z = self.z
        with tempfile.TemporaryDirectory() as d:
            out = z.tunnel(GC, pathlib.Path(d), lambda s: None)
        from convert import bml
        arc = bml.read(out[z.OUT_BML], False)
        self.assertEqual((len(arc.entries), arc.entries[0].payload()[:4]), (23, b"NJTL"))
        self.assertEqual(struct.unpack_from("<H", out[z.OUT_PVM], 10)[0], 56)
        self.assertEqual(struct.unpack_from("<2I", arc.entries[0].payload(), 8), (8, 56))


if __name__ == "__main__":
    unittest.main()
