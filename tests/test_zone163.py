"""Phase 163, objets de la Montagne : porte, barrière infrarouge, fabriques sans modèle, règles de conversion."""
import functools
import struct
import unittest

from common import BASE, tool
from test_code_machine import LOG, USER, Machine, Script, extension, log_entries, needs_build, needs_qemu

SWITCH, SET, CLEAR, FORCED = 0x8C03D3C4, 0x8C0545C8, 0x8C0545E8, 0x8C480F80
PLAYER, HIT, COUNT, FLOOR = 0x8C021EF8, 0x8C047E80, 0x8C478374, 0x8C45C904
PUSH, ROTATE, VECTOR, POP = 0x8C397D24, 0x8C38AED0, 0x8C3CB2CC, 0x8C397C50


@functools.lru_cache(None)
def built():
    e = extension("zone163")
    img = bytearray(e["exe"])
    for a, v in e["hooks"]:
        struct.pack_into("<I", img, a - BASE, v)
    return bytes(img), {e["base"]: e["payload"] + bytes(e["bss"])}, {k.lstrip("_"): v for k, v in e["sym"].items()}


def machine(stubs):
    img, seg, _ = built()
    return Machine(img, stubs, seg)


def words(script, a, vs):
    for i, v in enumerate(vs):
        script.w32(a + 4 * i, v & 0xFFFFFFFF)
    return script


def f32(v):
    return struct.unpack("<I", struct.pack("<f", v))[0]


@needs_qemu
@needs_build
class Objets(unittest.TestCase):
    def door(self, switch, count, forced=0):
        m, p = machine({SWITCH: (switch, False), SET: (0, False), CLEAR: (0, False)}), USER
        s = words(Script(), p + 0x100, [5, 0, 0x100, count]).w32(FORCED, forced).clear_log()
        s.call(built()[2]["ext163_door_update_lock"], p, keep=False).dump(p + 0x108, 4).dump(LOG, 512)
        flags, raw = m.run(s)
        log = log_entries(raw)
        return flags, [e[1] for e in log if e[0] == 0], [(e[0], e[3]) for e in log if e[0]]

    def test_porte(self):
        self.assertEqual(self.door(1, 3), (0x101, [5, 6, 7], [(1, 0x10)]))     # tous posés : ouverte, sans collision
        self.assertEqual(self.door(0, 1), (0x100, [5], [(2, 0x10)]))
        self.assertEqual(self.door(0, 0), (0x101, [], [(1, 0x10)]))            # aucun verrou
        self.assertEqual(self.door(1, 1, 1)[0], 0x100)                         # fermeture forcée

    def test_faisceau(self):
        """qemu-sh4 refuse fsca : la rotation est remplacée par un talon, qui note l'angle ; son sens est vu dans le jeu."""
        img, seg, sym = built()
        relay = struct.pack("<8H3I", 0xD003, 0x406A, 0xC703, 0xF408, 0xD003, 0x402B, 0x0009, 0x0009, 0x00040001,
                            f32(3.0), sym["ext163_saw_touches"])                # pose fpscr (celui du jeu) et le rayon
        m = Machine(img, {a: (0, False) for a in (PUSH, ROTATE, VECTOR, POP)}, {**seg, RELAY: relay})
        p, q, s, want = USER, USER + 0x400, Script().clear_log(), []
        for k, reach in ((0, 18), (1, 38)):
            for along, side, dy in ((10, 0, 0), (1, 0, 0), (reach - 1, 0, 0), (reach + 1, 0, 0), (10, 4, 0), (10, 6, 0),
                                    (10, -4, 0), (10, -6, 0), (-10, 0, 0), (10, 0, 29), (10, 0, 31), (10, 0, -31)):
                words(s, p + 0x3C, [f32(100), f32(5), f32(-50)]).w32(p + 0x64, 0x1000).w32(p + 0x104, 0x234)
                words(s.w32(p + 0x11C, k), q, [f32(100 - along), f32(5 + dy), f32(-50 + side)]).call(RELAY, p, q)
                want.append(int(2 < along < reach and abs(side) < 5 and abs(dy) < 30))
        *got, raw = m.run(s.dump(LOG, 4096))
        self.assertEqual(got, want)
        self.assertEqual({e[2] for e in log_entries(raw) if e[0] == 1}, {0x1234})

    def test_balancement(self):
        p, n, top, step = USER, 900, 0x9000, 0x150
        s = words(Script(), p + 0x104, [0, top, step, 0, 0x6A, 0]).w32(p + 0x90, 1)
        want, a, v, rest = [], 0, step, 0
        for i in range(n):
            if i == 700:
                s.w32(p + 0x118, 1)                                            # alarme : retour au repos
            s.call(built()[2]["ext163_saw_swing"], p, keep=False).dump(p + 0x104, 4)
            if i >= 700:
                a = max(a - abs(v), 0)
            elif rest:
                rest -= 1
            else:
                a += v
                if a < 0:
                    a, v, rest = 0, -v, 30
                if a > top:
                    a, v = top, -v
            want.append(a)
        got = machine({}).run(s)
        self.assertEqual(got, want)
        self.assertEqual((max(got), got[-1]), (top, 0))

    def test_defilement(self):
        """Texture, couleur, bandes : seules les v de la texture voulue bougent, modulo 256, rien n'est écrit ailleurs."""
        def chunks(v7, v1):
            strip = lambda v: [0x41, 18, 2, -3 & 0xFFFF] + [w for i in range(3) for w in (i, 100, v + i)] \
                + [2] + [w for i in range(2) for w in (i, 100, v + i)]
            body = [0x1408, 0x2007, 0x3F11, 2, 0xFFFF, 0xFF7F] + strip(v7) + [0x1408, 1] + strip(v1) + [0xFF]
            return struct.pack(f"<{len(body)}H", *[w & 0xFFFF for w in body])
        base, phase, s, want = chunks(50, 50), USER + 0x800, Script(), []
        s.fill(USER, 0x55, 512).data(USER, base)
        for i in range(1, 41):
            s.call(built()[2]["ext163_scroll_v"], USER, 7, -20 & 0xFFFFFFFF, phase, keep=False)
            s.dump(USER, 512)
            want.append(chunks(50 + (-20 * i) % 256, 50))
        for got, w in zip(machine({}).run(s), want):
            self.assertEqual(got[:len(w)], w)
            self.assertEqual(set(got[len(w):]), {0x55})

    def test_fumee_du_nid(self):
        """Joueur proche, à l'étage du jeu, pas déjà empoisonné : touché par une attaque de genre 15 ; les autres non."""
        e, p, vt = USER, USER + 0x800, USER + 0x1000
        for floor, sick, dist, want in ((0x11, 0, 5, 1), (0x12, 0, 5, 0), (0x11, 1, 5, 0), (0x11, 0, 25, 0)):
            m = machine({PLAYER: (p, False), HIT: (0, False)})
            s = Script().w32(COUNT, 1).w32(FLOOR, 0x11).w32(e + 0x35C, f32(400))
            s.w32(p + 0x18, vt).w32(vt + 8 + 4 * 25, m.stub(HIT)).w32(p + 0x3C, f32(dist)).w32(p + 0x34, sick)
            s.w32(p + 0x37C, floor).clear_log().call(built()[2]["ext163_nest_smoke"], e, keep=False).dump(LOG, 256)
            hits = [x for x in log_entries(m.run(s)[0]) if x[0] == 1]
            self.assertEqual(len(hits), want, (floor, sick, dist))

    def test_sans_modele(self):
        """Fichier absent : la fabrique rend 0, l'objet n'est pas créé."""
        s = Script()
        for n in ("door", "key", "trap", "saw", "box", "box_ex", "nest"):
            s.call(built()[2][f"ext163_{n}_create"], USER)
        self.assertEqual(machine({}).run(s), [0] * 7)


RELAY = 0x8CFF0000                                                             # relais, après l'extension


class Regles(unittest.TestCase):
    def test_bouton(self):
        z = tool("zone163")
        for k, want in ((0, 0xF0), (1, 0xF1), (2, 0xF2), (9, 0xF2), (-1, 0xF0)):
            x = bytearray(0x44)
            struct.pack_into("<i", x, 0x34, k)
            z.key_rule(x)
            self.assertEqual(struct.unpack_from("<i", x, 0x34)[0], want)

    def test_liste_de_textures(self):
        pvm = b"PVMH" + struct.pack("<IHH", 0, 8, 2) + b"".join(
            struct.pack("<H28s", k, n) for k, n in enumerate((b"abc", b"de")))
        x = tool("zone163").njtl(pvm)
        n = struct.unpack_from("<I", x, 4)[0]
        self.assertEqual((x[:4], x[8 + n:]), (b"NJTL", b"POF0\x04\0\0\0\x40\x42\x43\0"))
        b = x[8:8 + n]
        self.assertEqual(struct.unpack_from("<2I", b), (8, 2))
        got = [b[a:].split(b"\0")[0] for a in (struct.unpack_from("<I", b, 8 + 12 * k)[0] for k in range(2))]
        self.assertEqual(got, [b"abc", b"de"])

    def test_reglages_par_defaut(self):
        """Les images 154 et 161 ne changent pas : aucun ajout tant que zone163.configure n'est pas appelé."""
        z = tool("zone154")
        self.assertEqual((z.OBJ_CREATE, z.OBJ_ASSETS, z.EXTRA_SE, z.EDIT_MLT, z.EXTRA_MODELS), ([], None, [], None, None))


if __name__ == "__main__":
    unittest.main()
