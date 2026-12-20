"""Phase 184, Tour : téléporteur forcé et son texte, scie à dégâts, aquarium, ressources, placements, quête."""
import functools
import struct
import unittest

import test_zone175 as t
from common import BASE, exe, tool
from test_code_machine import LOG, Machine, Script, extension, needs_build, needs_qemu

WARP_CTOR, WARP_CHECK, SOUND, WIDTH, TEXT = 0x8C088B24, 0x8C088D54, 0x8C0600D8, 0x8C04BC38, 0x8C04B58C
TOBJ, DECOR, PLAYER = 0x8C0330E4, 0x8C0EEC38, 0x8C021EF8
OBJECTS = [(0x8C1BF540, 0x8C1BF5AC), (0x8C1C0000, 0x8C1C007C), (0x8C255CA8, 0x8C255CEC), (0x8C255FE8, 0x8C25602C)]
DIFFICULTY = 0x8C480EC0
f32 = lambda v: struct.unpack("<I", struct.pack("<f", v))[0]             # noqa: E731
asf = lambda v: struct.unpack("<f", struct.pack("<I", v))[0]             # noqa: E731


@functools.lru_cache(None)
def built():
    e = extension("zone184")
    code = e["payload"]
    for a, b in t.DRAWS.items():
        code = code.replace(struct.pack("<I", a), struct.pack("<I", b))
    return bytes(e["exe"]), {e["base"]: code + bytes(e["bss"])}, {k.lstrip("_"): v for k, v in e["sym"].items()}


@functools.lru_cache(None)
def machine(on=0, player=0):
    stubs = {a: (0, False) for a in (t.MFREE, t.LOAD, t.RELEASE, t.SPHERES, t.UPDATE, t.REGISTER, t.TEXTURE, WARP_CTOR, WARP_CHECK,
                                     SOUND, TEXT, TOBJ, DECOR, 0x8C397D24, 0x8C3CB2CC, *t.QUIET, *t.DRAWS.values(), *t.ZONE)}
    for a, b in OBJECTS:
        stubs.update({a: (0, False), b: (0, False)})
    stubs.update({t.SWITCH: (on, False), t.VIEW: (1, False), t.ALLOC: (t.P, False), t.MALLOC: (t.MODEL, False), WIDTH: (30, False),
                  PLAYER: (player, False), t.RELOAD: (0, False)})
    img, seg, _ = built()
    return Machine(img, stubs, seg)


def scene():
    """Zone chargée : modèles avec trois entrées et une animation de 11 images."""
    sym, s = built()[2], Script()
    s.w32(t.MODEL + 0x42C, t.ENTRY).w32(t.MODEL + 0x430, t.ENTRY + 0x100).w32(t.MOTION + 4, 11)
    for k in range(4):
        s.w32(t.ENTRY + 16 * k + 8, 0x100 + k).w32(t.ENTRY + 0x100 + 8 * k + 4, t.MOTION)
    s.w32(sym["ext163_saw_model"], t.MODEL).call(sym["ext184_area_init"], keep=False)
    return s.fill(t.P, 0, 0x200).clear_log()


def saw(scale=(1, 400, 1), p4=0x63, p5=0x40000150, p6=1, difficulty=0):
    r = bytearray(t.record((p4, p5 - (1 << 32) if p5 >> 31 else p5, p6), 0x20F))
    struct.pack_into("<3f", r, 0x28, *scale)
    return scene().w32(DIFFICULTY, difficulty).data(t.REC, bytes(r)).call(built()[2]["ext184_saw_create"], t.REC + 4, keep=False)


@needs_qemu
@needs_build
class Objets(unittest.TestCase):
    def test_numero(self):
        """Le niveau s'écrit en base 16 suivi de F, comme sur GC ; fondu, tenue, puis destruction."""
        sym, m = built()[2], machine()
        for n, want in ((2, b"2F\0"), (0x10, b"10F\0"), (0x22, b"22F\0"), (0, b"0F\0"), (0x30, b"30F\0")):
            got = m.run(scene().call(sym["ext184_show_floor"], n, keep=False).dump(t.P + 0x2C, 12))[0]
            self.assertTrue(got.startswith(want), got)
        s = scene().call(sym["ext184_show_floor"], 2, keep=False)
        for _ in range(180):
            s.call(sym["ext184_text_run_task"], t.P, keep=False).dump(t.P + 0x28, 4).dump(t.P + 4, 4)
        got = m.run(s)
        alpha, dead = [asf(v) for v in got[::2]], [v & 1 for v in got[1::2]]
        self.assertEqual(alpha[:27], [0.0] * 25 + [10.0, 20.0])
        self.assertEqual((alpha[50], alpha.count(255.0)), (255.0, 92))
        self.assertEqual((alpha[-1], dead.index(1)), (0.0, 25 + 26 + 91 + 25))

    def test_scie_reglages(self):
        sym = built()[2]
        for d, f in enumerate((1, 2, 3, 6)):
            s = saw(difficulty=d)
            got = machine().run(s.dump(t.P + 0x120, 40))[0]
            swing, top, step, pause, sw, off, k, cool = struct.unpack_from("<8l", got)
            self.assertEqual((swing, top, step, pause, sw, off, k, cool), (0, 0x4000, 0x150, 0, 0x63, 0, 1, 0))
            self.assertEqual(struct.unpack_from("<2f", got, 32), (0.0, 400.0 * f))
        self.assertEqual(machine().run(saw((1, 400, 0)).dump(t.P + 0x138, 4)), [0])

    def test_scie_balancement(self):
        """Aller, retour, pause au repos ; arrêtée, elle rentre et ne repart pas."""
        sym = built()[2]
        s = saw(p5=0x03000100)
        for _ in range(40):
            s.call(sym["ext184_saw_swing"], t.P, keep=False).dump(t.P + 0x120, 4)
        got = machine().run(s)
        self.assertEqual(got[:9], [0x100, 0x200, 0x300, 0x300, 0x200, 0x100, 0, 0, 0])
        self.assertEqual(got[6:40], [0] * 32 + [0x100, 0x200])
        s = saw(p5=0x03000100).w32(t.P + 0x120, 0x280).w32(t.P + 0x134, 1)
        for _ in range(5):
            s.call(sym["ext184_saw_swing"], t.P, keep=False).dump(t.P + 0x120, 4)
        self.assertEqual(machine().run(s), [0x180, 0x80, 0, 0, 0])

    def test_scie_portee(self):
        """Lame vers -X : touche entre 2 et 38 (grande) ou 22 (petite), à moins de 2 + rayon de son axe."""
        sym = built()[2]
        for big, pos, want in ((1, (-30, 0, 0), 1), (0, (-30, 0, 0), 0), (0, (-20, 0, 0), 1), (1, (30, 0, 0), 0), (1, (-10, 0, 9), 1),
                               (1, (-10, 0, 11), 0), (1, (-10, 40, 0), 0)):
            s = saw((1, 400, big)).data(t.BP, struct.pack("<3f", *pos)).w32(t.P + 0x120, 0)
            got = machine().run(s.call(sym["ext184_test_touches"], t.P, t.BP))[0]
            self.assertEqual(got, want, (big, pos))

    def test_aquarium(self):
        sym = built()[2]
        for p4, kind, draw in ((0, 0, t.MOTION_DRAW), (1, 1, t.OBJECT_DRAW), (3, 2, t.OBJECT_DRAW)):
            m = machine()
            s = scene().data(t.REC, t.record((p4, 0, 0), 0x223)).call(sym["ext184_tank_create"], t.REC + 4, keep=False)
            s.dump(t.P + 0x120, 4).clear_log().call(sym["ext184_test_render"], t.P, keep=False)
            k, raw = m.run(s.dump(LOG, 1024))
            self.assertEqual((k, [e[:2] for e in t.names(m, raw) if e[0] in t.DRAWS.values()]), (kind, [(draw, 0x100 + kind)]))


@needs_qemu
@needs_build
class Zone(unittest.TestCase):
    def run_zone(self, v):
        sym, m = built()[2], machine()
        s = Script().w32(t.MODEL + 0x42C, 0).w32(sym["ext184_test_variant"], v).call(sym["ext184_area_init"], keep=False)
        s.w32(sym["ext184_test_variant"], 0).call(sym["ext184_area_release"], keep=False)
        raw, calls = m.run(s.dump(LOG, 0x2000).dump(sym["ext184_test_calls"], 24))
        return [e[0] for e in t.names(m, raw)], struct.unpack("<6l", calls)

    def test_tour(self):
        """Chaque chargeur a sa libération ; l'archive est fermée ; les fiches de l'épisode I reviennent à la sortie."""
        calls, n = self.run_zone(17)
        self.assertEqual(n, (0, 0, 1, 1, 1, 0x101))
        for a, b in OBJECTS + [(t.OPEN, t.CLOSE), (t.SHARED, t.UNSHARED)]:
            self.assertEqual((calls.count(a), calls.count(b)), (1, 1), hex(a))
            self.assertLess(calls.index(a), calls.index(b))
        self.assertEqual((calls.count(t.BANK), calls.count(t.RELOAD)), (1, 1))

    def test_autres_cartes(self):
        for v in (0, 5, 9, 16):
            self.assertEqual(self.run_zone(v), ([], (1, 1, 0, 0, 0, 0)))


class Fichiers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z = tool("zone184")

    def setUp(self):
        if not (self.z.SETS / "q223-gc.dat").exists():
            self.skipTest("copie locale de newserv absente")

    def test_fabriques(self):
        rom = exe()
        for a, f in self.z.OBJ_CREATE:
            if isinstance(f, int):
                self.assertTrue(any(struct.unpack_from("<2I", rom, k) == (a, f) for k in range(0x2E0000, 0x2EB000, 4)), hex(a))

    def test_placements(self):
        z = self.z
        for _f, _v, _m, name in z.TOWER:
            S = z.blocks(name)
            objs, top = z.convert(S[name + "o.dat"])
            self.assertEqual(top, [(30, (-130.0, 0.0, 0.0))])
            fogs = [struct.unpack_from("<i", x, 0x34)[0] for x in objs if struct.unpack_from("<H", x)[0] == z.FOG]
            self.assertTrue(all(v == 42 for v in fogs))
            # chaque téléporteur forcé mène à un niveau de la carte (centres à 10 000 unités les uns des autres)
            for x in objs:
                if struct.unpack_from("<H", x)[0] == z.FORCE_WARP:
                    a, _b, c = struct.unpack_from("<3f", x, 0x28)
                    self.assertTrue(all(abs(v - 10000 * round(v / 10000)) < 1200 for v in (a, c)), (name, a, c))

    def test_sortie(self):
        """Seul l'événement de l'Epsilon change : il crée le groupe 1 du dernier niveau, puis pose l'interrupteur 10."""
        z = self.z
        for _f, _v, _m, name in z.TOWER:
            e = z.blocks(name)[name + ".evt"]
            a, b = z.zone152.evt_check(e), z.zone152.evt_check(z.with_exit(e))
            self.assertEqual([x for x in a if x[0] != z.BOSS_EVENT], [x for x in b if x[0] != z.BOSS_EVENT])
            self.assertEqual([x[4] for x in b if x[0] == z.BOSS_EVENT],
                             [[(8, struct.pack("<2H", 30, 1)), (10, struct.pack("<H", 10)), (1, b"")]])


if __name__ == "__main__":
    unittest.main()
