"""Phase 169 : grande porte du Centre de contrôle, repères du radar, brouillard à interrupteur, réglages."""
import functools
import struct
import unittest

from common import BASE, exe, tool
from test_code_machine import LOG, USER, Machine, Script, extension, log_entries, needs_build, needs_qemu

MALLOC, LOAD, FREE, ALLOC = 0x8C011ECC, 0x8C03D954, 0x8C03DF84, 0x8C122AC8
SWITCH, MARKER, PLAYER, DUST = 0x8C03D3C4, 0x8C103148, 0x8C021EF8, 0x8C0A7AE0
SOUND, LOOP, SET, CLEAR = 0x8C05FF54, 0x8C0600D8, 0x8C0545C8, 0x8C0545E8
OBJ_CTOR, DOOR_CTOR, WALL, SPHERES = 0x8C01D1EC, 0x8C0EEF58, 0x8C1A1968, 0x8C0523F4
UPDATE, REGISTER, COLLI_CTOR = 0x8C053FCC, 0x8C054290, 0x8C052214
# njCnkSimpleDrawObject et njCnkSimpleDrawMotion ne sont pas alignées sur 4 : le talon prend la place d'une autre fonction
DRAWS = {0x8C3B7656: 0x8C100798, 0x8C3BAD2A: 0x8C100F14}
DRAW, DRAW_MOTION, TEXTURE, VIEW = *DRAWS.values(), 0x8C38F718, 0x8C01D3B0
MATRIX = (0x8C397D24, 0x8C397DA8, 0x8C397C50, 0x8C38F980, 0x8C38AED0, 0x8C3CB2CC)      # pile de matrices : absente ici
FLOOR, FORCED, CSN = 0x8C45C904, 0x8C480F80, 0x8C4ED0E0
GREEN, RED = 0xFF00FF00, 0xFFFF0000
P, MODEL, ENTRY, MOTION, REC, BOX, CTRL, HERO = (USER + k * 0x1000 for k in range(8))


def record(pos=(0, 0, 0), angle=0, params=(0, 0, 0), kind=0):
    r = bytearray(0x44)
    struct.pack_into("<H", r, 0, kind)
    struct.pack_into("<3f3i3f3i", r, 0x10, *pos, 0, angle, 0, 1, 1, 1, *params)
    return bytes(r)


@functools.lru_cache(None)
def built():
    e = extension("zone169")
    img = bytearray(e["exe"])
    for a, v in e["hooks"]:
        struct.pack_into("<I", img, a - BASE, v)
    code = e["payload"]
    for a, b in DRAWS.items():
        assert code.count(struct.pack("<I", a)) >= 1
        code = code.replace(struct.pack("<I", a), struct.pack("<I", b))
    return bytes(img), {e["base"]: code + bytes(e["bss"])}, {k.lstrip("_"): v for k, v in e["sym"].items()}


@functools.lru_cache(None)
def machine(on=0, there=True, view=1, box=False):
    """box : la vraie boîte TObjMapCsn est construite, à la même adresse que la porte."""
    img, seg, _ = built()
    stubs = {MARKER: (0, False), SWITCH: (on, False), SOUND: (0, False), LOOP: (0, False), DUST: (0, False),
             SET: (0, False), CLEAR: (0, False), PLAYER: (HERO if there else 0, False), ALLOC: (P, False),
             MALLOC: (MODEL, False), LOAD: (0, False), FREE: (0, False), OBJ_CTOR: (0, False),
             DOOR_CTOR: (0, False), WALL: (BOX, False), SPHERES: (0, False), UPDATE: (0, False),
             REGISTER: (0, False), DRAW: (0, False), DRAW_MOTION: (0, False), TEXTURE: (0, False),
             VIEW: (view, False)}
    stubs.update({a: (0, False) for a in MATRIX})
    if box:
        del stubs[WALL]
        stubs[COLLI_CTOR] = (0, False)
    return Machine(img, stubs, seg)


def names(m, raw):
    return [(m.stubs[e[0]][0],) + e[1:4] for e in log_entries(raw)]


@needs_qemu
@needs_build
class Repere(unittest.TestCase):
    def marker(self, params, on, angle=0x5000):
        m, sym = machine(on), built()[2]
        s = Script().data(REC, record((200, 20, -145), angle, params, 0x27))
        s.call(sym["ext169_icon_create"], REC + 4).clear_log().call(sym["ext169_icon_run_task"], P, keep=False)
        made, raw = m.run(s.dump(LOG, 1024))
        self.assertEqual(made, P)
        log = names(m, raw)
        return [e[1] for e in log if e[0] == SWITCH], [e[1:] for e in log if e[0] == MARKER]

    def test_interrupteurs(self):
        """Les valeurs du jeu GC : param5 = 0x10000 | interrupteur. L'enregistrement est lu par la fonction du jeu."""
        self.assertEqual(self.marker((0, 65636, 0), 0), ([100], [(P + 0x3C, RED, 0x5000)]))
        self.assertEqual(self.marker((0, 65636, 0), 1), ([100], [(P + 0x3C, GREEN, 0x5000)]))
        self.assertEqual(self.marker((0, 3 << 16 | 7, 0), 1)[0], [7, 8, 9])

    def test_couleur_fixe(self):
        self.assertEqual(self.marker((1, 65636, 0xFF123456 - (1 << 32)), 0), ([], [(P + 0x3C, 0xFF123456, 0x5000)]))

    def test_bornes(self):
        self.assertEqual(self.marker((0, 0x7FFF << 16 | 0xFFFF, 0), 1)[0], list(range(243, 255)))


@needs_qemu
@needs_build
class Porte(unittest.TestCase):
    def script(self, params=(0, 0, 0), hero=(0, 0, 40), variant=3, models=True, frames=301):
        sym, s = built()[2], Script()
        s.w32(sym["ext169_test_variant"], variant).w32(MODEL + 0x42C, ENTRY).w32(MODEL + 0x430, ENTRY + 0x100)
        for k in range(4):
            s.w32(ENTRY + 16 * k + 8, 0x1000 + k if models else 0)
        s.w32(ENTRY + 0x104, MOTION).w32(MOTION + 4, frames)
        s.w32(FLOOR, 5).w32(HERO + 0x37C, 5).data(HERO + 0x3C, struct.pack("<3f", *hero))
        s.w32(CSN, CTRL).w32(CTRL + 0x20, BOX + 0x30C).w32(CTRL + 0x24, 0)     # la boîte est dans la liste
        s.call(sym["ext169_main_door_load_assets"], keep=False)
        s.data(REC, record((0, 0, 75), 0, params, 0x204))
        return s.call(sym["ext169_door_create"], REC + 4)

    def steps(self, n, on=0, there=True, forced=0, render=False, **kw):
        """n trames ; rend (état ouvert, image, boîte demandée détruite, journal de la dernière)."""
        m, sym, s = machine(on, there), built()[2], self.script(**kw).w32(FORCED, forced)
        for _ in range(n):
            s.clear_log().call(sym["ext169_door_run_task"], P, keep=False)
        if render:
            s.clear_log().call(sym["ext169_door_render"], P, keep=False)
        s.dump(P + 0x108, 4).dump(P + 0xE8, 4).dump(BOX + 4, 4).dump(LOG, 1024)
        _made, flags, frame, box, raw = m.run(s)
        return flags & 1, struct.unpack("<f", struct.pack("<I", frame))[0], box & 1, names(m, raw)

    def test_approche(self):
        """Sans verrou (placements du GC) : fermée de loin, ouverte à moins de 50 unités."""
        for hero, want in (((0, 0, -80), 0), ((0, 0, 24), 0), ((0, 0, 26), 1), ((0, 0, 120), 1)):
            o, frame, box, log = self.steps(1, hero=hero)
            self.assertEqual((o, frame, box), (want, float(want), 0), hero)
            self.assertEqual([e[2] for e in log if e[0] == MARKER], [GREEN if want else RED])
            self.assertEqual([e[2:4] for e in log if e[0] == CLEAR], [] if want else [(0, 0x10)])
        self.assertEqual(self.steps(1, hero=(0, 0, 40), forced=1)[0], 0)

    def test_absent(self):
        self.assertEqual(self.steps(1, there=False)[0], 0)

    def test_ouverture(self):
        """301 images : le passage est libre quand il en reste moins de 70 ; ensuite la porte se tait."""
        self.assertEqual(self.steps(230)[1:3], (230.0, 0))
        _o, frame, box, log = self.steps(231)
        self.assertEqual((frame, box), (231.0, 1))
        self.assertEqual([e[2:4] for e in log if e[0] == SET], [(0, 0x10)])
        self.assertEqual([e[1] for e in log if e[0] == LOOP], [0x40022])
        o, frame, _box, log = self.steps(303)
        self.assertEqual((o, frame, {e[0] for e in log} & {LOOP, SET, DUST}), (1, 300.0, set()))

    def test_poussiere(self):
        self.assertEqual([e[2] for e in self.steps(30)[3] if e[0] == DUST], [0xF0, 0xF0])
        self.assertEqual([e for e in self.steps(29)[3] if e[0] == DUST], [])

    def test_verrous(self):
        """Verrous par interrupteurs : param5 = nombre, param4 = premier."""
        o, _f, _b, log = self.steps(1, on=0, params=(20, 3, 0))
        self.assertEqual((o, [e[1] for e in log if e[0] == SWITCH]), (0, [20, 21, 22]))
        o, _f, _b, log = self.steps(1, on=1, params=(20, 3, 0))
        self.assertEqual((o, [e[1] for e in log if e[0] == SOUND]), (1, [0x40023]))
        self.assertEqual([e for e in self.steps(2, on=1, params=(20, 3, 0))[3] if e[0] == SOUND], [])

    def test_dessin(self):
        draw = lambda **kw: [e[:2] for e in self.steps(1, render=True, **kw)[3] if e[0] in (DRAW, DRAW_MOTION)]   # noqa: E731
        self.assertEqual(draw(params=(20, 3, 0)), [(DRAW, 0x1003), (DRAW, 0x1002), (DRAW, 0x1001), (DRAW, 0x1000)])
        self.assertEqual(draw(hero=(0, 0, -80)), [(DRAW, 0x1003)])
        self.assertEqual(draw(), [(DRAW_MOTION, 0x1003)])

    def test_boite(self):
        """Boîte GC : 160 x 100 x 40, sorte 2, à la place de la porte."""
        _p, scale, pos, kind = machine(box=True).run(self.script().dump(P + 0x6C, 12).dump(P + 0x3C, 12).dump(P + 0x8C, 4))
        self.assertEqual(struct.unpack("<3f", scale), (160.0, 100.0, 40.0))
        self.assertEqual((struct.unpack("<3f", pos), kind), ((0.0, 0.0, 75.0), 0x60000900))

    def test_ailleurs(self):
        """Autre carte ou modèle illisible : rien n'est créé, rien n'est libéré deux fois."""
        for kw, freed in ((dict(variant=2), 0), (dict(models=False), 1), ({}, 1)):
            m, sym, s = machine(), built()[2], self.script(**kw)
            s.call(sym["ext169_main_door_release_assets"], keep=False)
            s.call(sym["ext169_main_door_release_assets"], keep=False)
            made, again, raw = m.run(s.call(sym["ext169_door_create"], REC + 4).dump(LOG, 1024))
            self.assertEqual((made, again), (0 if kw else P, 0))
            self.assertEqual(len([e for e in names(m, raw) if e[0] == FREE]), freed, kw)


class Reglages(unittest.TestCase):
    def test_brouillard(self):
        z = tool("zone169")
        for gc, want in ((4111, 15), (9, 9)):                    # les deux valeurs des quêtes
            x = bytearray(record(params=(gc, 0, 102), kind=0x18))
            z.fog_rule(x)
            self.assertEqual(struct.unpack_from("<3i", x, 0x34), (want, 0, 102))
        with self.assertRaises(SystemExit):
            z.fog_rule(bytearray(record(params=(0x1040, 0, 0))))

    def test_fabrique_du_brouillard(self):
        """8C136F18 est bien la fabrique du type 0x18 dans une table de création du DC."""
        rom, at = exe(), 0x8C2F47F0 - BASE
        rows = dict(struct.unpack_from("<I", rom, at + 16 * k)[0:1] + struct.unpack_from("<I", rom, at + 16 * k + 4)
                    for k in range(60))
        self.assertEqual(rows.get(0x18), dict(tool("zone169").CREATE)[0x18])

    def test_par_defaut(self):
        """Les images 166 à 168 ne changent pas tant que zone169.configure n'est pas appelé."""
        z = tool("zone169")
        self.assertEqual(z.zone167.ASSETS, ["ext167_mericarol", "ext167_coast"])
        self.assertFalse({0x18, 0x27, 0x204, 0x229} & set(z.zone152.OBJECTS))
        self.assertEqual(z.SE_FIRST, z.zone167.enemy167b.SE_FIRST + len(z.zone167.enemy167b.se_ids()))


if __name__ == "__main__":
    unittest.main()
