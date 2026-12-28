"""Phase 323 (docs/dc/443) : quête q222 « Seat of the Heart » ; opcodes GC de plus, opcodes neufs F8D7..F8E0 (ext/quest323)."""
import collections
import hashlib
import json
import struct
import unittest
from unittest import mock

from common import DECOMP, REPO, tool
from test_code_machine import LOG, STACK, needs_build, needs_qemu, Machine, Script, log_entries
from test_quest320 import F, FB, FMTS320, QUESTS, ROM
from test_zone216 import GC, L, REGSP, REGS, W, build

Q222 = 477                                               # numéro de l'en-tête GC de q222
# Somme des traductions de master b937796, sans la phase 323 (code, étiquettes, données ; objets de zone218) : q201, q216, q239, q494, Labo
OTHERS = "57bbcab91a8d106d0d8ab1405b1f9de264d14aef"
OTHERS_381 = "a9b0d97b3afdc1d437a5a8e8298ee436f37f191f"     # avec les attentes sans PNJ de la phase 381
FMTS323 = {**FMTS320, 0x08: ("BB", 0), 0x61: ("L", 0), 0x62: ("L", 0), 0x63: ("L", 0), 0x76: ("LL", 0), 0x7E: ("LL", 0),
           0x7F: ("LL", 0), 0x140: ("", 0), 0x141: ("W", 0), 0x15A: ("L", 0), 0x15B: ("LL", 0)}
BACK = QUESTS / "vr" / "q222-gc-e.bin"


def q():
    return tool("quest216")


def translate(g, number=Q222):
    t = q().translate(q().gc_quest(g.bin(number)), FMTS323)
    q().check(bytes(t.code), t.labels, FMTS323, t.data)
    return t


class Traducteur(unittest.TestCase):
    def test_registre_a_l_execution(self):
        """npc_stop, message, set_player_start_position, joueur dans un registre inconnu -> F8D8, F8DA, F8D9."""
        g = GC().label(0).raw(0x48, 105, 0x61, 0x48, 105, 0x4E, b"Hi\0", 0x50, 0x48, 105, 0x4A, 60, 0x76,
                              0x48, 105, 0x48, 106, 0x7E, 0x49, L(2), 0x62, 0x01)
        c = bytes(translate(g).code)
        self.assertEqual(c[:10], bytes([0xF8, 0xD8, 0x61, 105, 0xF8, 0xDA, 105]) + b"Hi\0")
        tmp = c[11]
        self.assertEqual(c[10:], bytes([0x09, tmp]) + L(60) + bytes([0xF8, 0xD9, 0x76, 105]) + W(tmp)
                         + bytes([0xF8, 0xD9, 0x7E, 105]) + W(106) + bytes([0x62]) + L(2) + bytes([0x01]))

    def test_opcodes_neufs(self):
        """fmuli, course, états, gel, bulle, équipement caché -> F8D7, F8DC, F8DD, F8DF, F8DB, rien."""
        g = GC().label(0).raw(0xF9, 0x0D, 5, F(0.5), 0xF8, 0xC9, 60, 64, 0xF8, 0xCC, 99, 0xF8, 0xD5, 99, 0xF8, 0xE1, 0xF8, 0xE2,
                              0x48, 104, 0x4E, b"Oh\0", 0xF9, 0x31, 0xF9, 0x12, 0xF9, 0x13, 0x01)
        self.assertEqual(bytes(translate(g).code), bytes([0xF8, 0xD7, 5]) + L(FB(0.5)) + bytes(
            [0xF8, 0xDC, 60, 0xF8, 0xDD, 99, 0, 0xF8, 0xDD, 99, 9, 0xF8, 0xDF, 1, 0xF8, 0xDF, 0, 0xF8, 0xDB, 104]) + b"Oh\0\x01")

    def test_camera_suivie(self):
        """fleti_locked_camera : œil dans trois registres flottants -> F8DE ; œil entier refusé."""
        eye = [x for k in range(3) for x in (0xF9, 0x04, 60 + k, F(1.5), 0xF9, 0x0D, 60 + k, F(2.0))]
        g = GC().label(0).raw(*eye, 0x48, 99, 0x4A, 60, 0xF8, 0xD7, 0x01)
        self.assertEqual(bytes(translate(g).code)[-5:], bytes([0xF8, 0xDE, 99, 60, 0x01]))
        with self.assertRaises(SystemExit):
            translate(GC().label(0).raw(0x48, 99, 0x4A, 60, 0xF8, 0xD7, 0x01))

    def test_argument_flottant(self):
        """fleti d'un registre passé par va_call à une fonction flottante : bits du flottant ; à une fonction entière : arrondi."""
        def code(callee):
            g = GC().label(0).raw(0xF9, 0x04, 219, F(-491.0), 0x05, 0x48, 219, 0x07, W(1), 0x06, 0x01)
            return bytes(translate(g.label(1).raw(*callee, 0x01)).code)
        self.assertIn(bytes([0x09, 219]) + L(FB(-491.0)), code([0xF9, 0x0A, 1, 2]))
        self.assertIn(bytes([0x09, 219]) + L(FB(-491.0)), code([0x08, 3, 1, 0xF9, 0x0A, 3, 4]))
        self.assertIn(bytes([0x09, 219]) + L(-491 & 0xFFFFFFFF), code([0x08, 3, 1]))

    def test_repliques_en_donnees(self):
        """npc_text_id : le texte visé est un bloc de données, même s'il se décode (« ( » : jmp)."""
        g = GC().label(0).raw(0xF8, 0xDC, 105, 60, W(1), 0x01).label(1).raw(0x01, 0x00, 0xFE, 0x00).label(2).raw(0x01)
        t = translate(g)
        self.assertEqual(bytes(t.code), bytes([0xF8, 0xE0, 105, 60]) + W(1) + bytes([1, 1, 0, 0xFE, 0, 1]))
        self.assertEqual(t.data, [(7, 4)])

    def test_pile_de_sept(self):
        """va_start au GC sauve r1..r7 : F8C6 1, 7 ; F8C7 1, 7."""
        g = GC().label(0).raw(0x05, 0x49, L(9), 0x07, W(1), 0x06, 0xC3, 0x01).label(1).raw(0x01)
        t = q().translate(q().gc_quest(g.bin(Q222)), {**FMTS323, 0xC3: ("", 0)})
        self.assertEqual(bytes(t.code), bytes([0xF8, 0xC6, 1]) + L(7) + bytes([0x09, 1]) + L(9) + bytes([0x29]) + W(1)
                         + bytes([0xF8, 0xC7, 1]) + L(7) + bytes([0xC3, 1, 1]))

    def test_version_et_etage(self):
        """get_game_version -> 4, étage 15 -> 0xE dans q222 seulement (0xC3 : la quête a un opcode de la phase 323)."""
        body = (0xF8, 0x8C, 1, 0x49, L(15), 0x4B, W(0), 0x95, 0x01)
        fm = {**FMTS323, 0x18C: ("B", 0)}
        t = q().translate(q().gc_quest(GC().label(0).raw(0xC3, *body).bin(Q222)), {**fm, 0xC3: ("", 0)})
        self.assertEqual(bytes(t.code), bytes([0xC3, 0x09, 1]) + L(4) + bytes([0x95]) + L(0xE) + L(0) + bytes([1]))
        self.assertEqual(q().FLOOR_MAPS.get(471, q().FLOOR_MAP), {0xF: 0x10})

    def test_fiche(self):
        """Fiche de PNJ : classe d'épisode 2 remplacée, tenue ramenée dans les bornes de la Ver.2, longueur gardée."""
        b = bytearray(0x54)
        b[0x31], b[0x1C], b[0x32] = 10, 6, 9
        struct.pack_into("<I5H", b, 0x34, 0x85, 15, 1, 3, 2, 9)
        n = q().npc_sheet(b)
        self.assertEqual((len(n), n[0x31], n[0x1C], n[0x32]), (0x54, 7, 0, 0))
        self.assertEqual(struct.unpack_from("<I5H", n, 0x34), (0x89, 6, 1, 3, 0, 2))

    def test_manifeste(self):
        man = json.loads((REPO / "ext" / "quest323" / "ext.json").read_text())
        hooks = {h["at"]: h.get("value", h.get("target")) for h in man["hooks"]}
        ops = [op for op in q().NEW_OPS if 0xF8D7 <= op <= 0xF8E0]     # F8E8 : phase 305
        self.assertEqual(ops, list(range(0xF8D7, 0xF8E1)))
        for op in ops:
            _n, _f, han, dec = q().NEW_OPS[op]
            a = 0x8C3235C8 + 8 * (0x100 + (op & 0xFF))
            self.assertEqual((hooks[f"{a:08X}"], hooks[f"{a + 4:08X}"]), (f"{dec:08X}", han))
        self.assertEqual(hooks["8C10DA00"], "ext323_say_ai_line")
        self.assertEqual(len(hooks), 21)


@unittest.skipUnless(BACK.exists() and ROM.exists(), "quêtes newserv ou image absentes")
class Quete(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fmts = tool("zone144").op_formats(ROM.read_bytes())
        z = tool("zone218")
        cls.quest216 = z.quest216
        cls.items, z.quest216.ITEMS = z.quest216.ITEMS, z.item_map()
        cls.gc = z.quest216.gc_quest(BACK.read_bytes())
        cls.t = z.quest216.translate(cls.gc, cls.fmts)

    @classmethod
    def tearDownClass(cls):
        cls.quest216.ITEMS = cls.items

    def test_q222(self):
        Q, t = self.quest216, self.t
        self.assertEqual(self.gc.number, Q222)
        self.assertGreater(Q.check(bytes(t.code), t.labels, self.fmts, t.data), 21000)
        self.assertEqual(len(t.data), 30)                # 15 fiches de PNJ, 15 répliques
        used = collections.Counter(op for _a, op, _x in Q.decode(Q.gc_quest(BACK.read_bytes())))
        self.assertEqual({o for o in Q.OPS_323 if not used[o]}, set())
        self.assertEqual((used[0x61], used[0x63], used[0xF931], used[0xF8DC]), (155, 99, 63, 16))

    def test_etages(self):
        self.assertEqual({f: v for f, _z, v in tool("zone216").designated(self.t, self.fmts)}, tool("quest323").WANT)

    def test_aucun_etage_quinze(self):
        """Le salon (étage 15) n'est plus nommé : set_floor_handler, if_zone_clear, go_floor."""
        regs = {}
        full = {**self.fmts, **{self.quest216.dc_index(o): (f, None) for o, (_n, f, _h, _d) in self.quest216.NEW_OPS.items()}}
        for _at, op, a in self.quest216.disasm(bytes(self.t.code), self.t.labels, full, self.t.data):
            if op == 0x09:
                regs[a[0]] = a[1]
            if op == 0x95:
                self.assertNotEqual(a[0], 15)
            if op in (0x88, 0xF828):
                self.assertNotEqual(regs[a[1]], 15)

    def test_autres_quetes(self):
        """q201, q216, q239, q494 et le Labo : aucune instruction de la phase 323, traductions sans opcode F8D7 et plus."""
        Q = self.quest216
        jobs = [("events/q201", 201), ("events/q216", 216), ("events/q239", 239), ("vr/q494", 494)]
        jobs += [(f"government-console-ep2/q{n}", n) for n in range(421, 439)]
        def somme():
            h = hashlib.sha1()
            for path, n in jobs:
                t = Q.translate(Q.gc_quest((QUESTS / f"{path}-gc-e.bin").read_bytes()), self.fmts, Q.end_flag(n))
                h.update(bytes(t.code) + b"".join(x.to_bytes(4, "little") for x in t.labels) + repr(t.data).encode())
            return h.hexdigest()
        self.assertEqual(somme(), OTHERS_381)
        with mock.patch.object(Q, "human_waits", lambda ins, labels: (set(), {})):      # la règle d'attente (phase 381) est le seul écart
            self.assertEqual(somme(), OTHERS)


class SectionsVides(unittest.TestCase):
    def test_aucune_section_vide(self):
        """Une section de 0 octet fait redémarrer la console au chargement (8C1501D4) : elle n'est pas écrite."""
        z = tool("zone217")
        blocks = {(1, 0): b"", (2, 0): b"", (1, z.gc_floor(2)): b"", (1, z.gc_floor(4)): b""}
        sets = {2: ([b"o" * 0x44], [], b"e" * 16), 4: ([b"o" * 0x44], [b"m" * 0x48], b"e" * 16)}
        with mock.patch.object(z.zone194, "labo_objects", lambda b: ([b"o" * 0x44], {})), \
                mock.patch.object(z.zone216, "labo_npcs", lambda b: ([b"m" * 0x48], [])), \
                mock.patch.object(z, "is_boss", lambda *a: False), \
                mock.patch.object(z, "field", lambda n, b, floor, *a: sets[floor]):
            dat = z.quest_dat(0, blocks, {0: 1, 2: 0, 4: 0}, None, [], lambda *a: None)
        self.assertEqual([(k, f, len(d)) for k, f, d in tool("zone144").parse_dat(dat)],
                         [(1, 0, 0x44), (2, 0, 0x48), (1, 2, 0x44), (3, 2, 16), (1, 4, 0x44), (2, 4, 0x48), (3, 4, 16)])
        self.assertEqual(dat[-16:], bytes(16))


@unittest.skipUnless(BACK.exists(), "quêtes newserv absentes")
class Placements(unittest.TestCase):
    def test_regles_rendues(self):
        """patched : arène à 0xE, téléporteur de boss du Vaisseau vers elle, Tour admise ; tout est rendu à la sortie."""
        z = tool("quest323")
        z17, z19 = z.zone217, z.zone190
        old = (dict(z17.BOSS_FLOORS), dict(z19.BOSS_AFTER), z19.READY, z19.rules, dict(z17.MAPS))
        with z.patched():
            self.assertTrue(z17.is_boss(0xE, 8))
            self.assertEqual(z19.BOSS_AFTER[4], 0xE)
            self.assertIn(0x11, z19.READY)
            for f, types in z.KEEP.items():
                self.assertTrue(all(z19.rules(f)[t] == (t, "keep") for t in types), hex(f))
        self.assertEqual(old, (dict(z17.BOSS_FLOORS), dict(z19.BOSS_AFTER), z19.READY, z19.rules, dict(z17.MAPS)))

    def test_source(self):
        z = tool("quest323")
        q222, blocks = z.source()
        self.assertEqual({f for _k, f in blocks}, set(z.WANT))
        self.assertEqual(struct.unpack_from("<H", blocks[(2, 0xE)])[0], 0xCC)        # Gol Dragon
        o, n = z.without(blocks[(1, 2)], z.DROP[2])
        self.assertEqual((n, len(o)), ({0x153: 7}, len(blocks[(1, 2)]) - 7 * 0x44))

    def test_scie(self):
        """0x20F à la CCA : retiré tant que quest320 n'a pas KEEP_314 (ext/zone184 de la phase 314)."""
        z = tool("quest323")
        self.assertEqual(0x20F in z.DROP.get(5, {}), 0x20F not in getattr(z.quest320, "KEEP_314", ()))

    def test_chaine(self):
        s = (REPO / "tools" / "dc" / "zone249.py").read_text()
        self.assertLess(s.index('_load("quest320").configure(work, gc)'), s.index('_load("quest323").configure(work, gc)'))


PLAYER, MSG, WIN, SPEAKER = 0x8C021EF8, 0x8C16D6E8, 0x8C0DDF34, 0x8C0DE150
SEND, CAMERA, SAY = 0x8C036B84, 0x8C0A4E4C, 0x8C110680
P, NPC, CTRL, OBJ, TXT, BYTE, LAB = (0x8C400000 + 0x1000 * k for k in range(7))
TEXTS, TABLE, TL = 0x8C318298, 0x8C3235C8, 0x8C45C990


@needs_qemu
@needs_build
class Gestionnaires(unittest.TestCase):
    def setUp(self):
        self.img, self.seg, self.sym, _h = build(REPO / "ext" / "quest323" / "ext.json")

    def f(self, n):
        return self.sym["ext323_op_" + n]

    def go(self, s, player=P, **stubs):
        st = {PLAYER: (player, False), MSG: (0, False), WIN: (0, False), SEND: (0, False), CAMERA: (0, False)}
        m = Machine(self.img, st, self.seg)
        out = m.run(s.dump(LOG, 0x400))
        names = ("player", "msg", "win", "send", "cam")
        return out[:-1], [(names[e[0]],) + e[1:] for e in log_entries(out[-1])]

    def script(self):
        return Script().w32(REGSP, REGS).fill(REGS, 0, 0x400).fill(P, 0, 0x400)

    def test_calcul(self):
        s = self.script().data(REGS + 20, F(3.0)).call(self.f("fmuli"), 5, FB(0.5), keep=False).dump(REGS + 20, 8)
        self.assertEqual(struct.unpack("<f", self.go(s)[0][0][:4])[0], 1.5)

    def test_appels(self):
        """call1, call2 : le gestionnaire de la table reçoit les valeurs des registres (ici remplacé par le message)."""
        s = self.script().w32(TABLE + 8 * 0x61 + 4, MSG).w32(TABLE + 8 * 0x76 + 4, MSG)
        s.w32(REGS + 4 * 105, 3).w32(REGS + 4 * 200, 77)
        s.call(self.f("call1"), 0x61, 105, keep=False).call(self.f("call2"), 0x76, 105, 200, keep=False)
        s.call(self.f("message"), 105, TXT, keep=False)
        log = self.go(s)[1]
        self.assertEqual([e[0] for e in log], ["msg"] * 3)
        self.assertEqual([log[0][1], log[1][1:3], log[2][1:3]], [3, (3, 77), (3, TXT)])

    def test_bulle(self):
        s = self.script().w32(REGS + 4 * 104, 1).w32(REGS + 4 * 9, 100)
        s.call(self.f("bubble"), 104, TXT, keep=False).call(self.f("bubble"), 9, TXT, keep=False)
        self.assertEqual([e[:4] for e in self.go(s)[1]], [("win", 1, TXT, 0x0F)])

    def test_etats_et_gel(self):
        s = self.script().w32(REGS + 4 * 99, 0).w32(P + 0x34, 0x100)
        for k in range(6):
            s.call(self.f("status"), 99, k, keep=False)
        s.dump(P + 0x34, 8)
        for k in range(6):
            s.w32(TL + 4 * k, OBJ + 0x20 * k).w32(OBJ + 0x20 * k + 4, 0x40)
        s.call(self.f("freeze"), 1, keep=False).dump(OBJ, 0xC0).call(self.f("freeze"), 0, keep=False).dump(OBJ, 0xC0)
        s.call(self.f("status"), 99, 8, keep=False)
        (fl, on, off), log = self.go(s)
        self.assertEqual(struct.unpack("<I", fl[:4])[0], 0x13F)
        self.assertEqual({struct.unpack_from("<H", on, 0x20 * k + 4)[0] for k in range(6)}, {0x48})
        self.assertEqual({struct.unpack_from("<H", off, 0x20 * k + 4)[0] for k in range(6)}, {0x40})
        self.assertEqual([e[0] for e in log].count("send"), 1)

    def test_sans_joueur(self):
        s = self.script().call(self.f("status"), 99, 0, keep=False).call(self.f("run"), 60, keep=False)
        s.call(self.f("lockcam"), 99, 60, keep=False)
        self.assertEqual([e[0] for e in self.go(s, 0)[1]], ["player"] * 3)

    def test_course_et_camera(self):
        """run : 6x42 {joueur, x, z} (y ignoré) ; lockcam : caméra fixe."""
        s = self.script()
        for k, v in enumerate((-160, 0, 15, 2)):
            s.w32(REGS + 4 * (60 + k), v)
        s.call(self.f("run"), 60, keep=False).dump(STACK[1] - 0x400, 0x3F0).call(self.f("lockcam"), 99, 60, keep=False)
        (stack,), log = self.go(s)
        self.assertEqual([e[0] for e in log], ["player", "send", "player", "cam"])
        self.assertIn(bytes([0x42, 3, 2, 0]) + F(-160.0) + F(15.0), stack)

    def line(self, s, who, state, label):
        s.w32(REGS + 4 * 104, who).w32(REGS + 4 * 60, state)
        return s.call(self.f("npc_line"), 104, 60, label, keep=False)

    def texts(self):
        s = self.script().fill(TEXTS, 0, 25 * 64).w32(0x8C4EBF00, BYTE).w32(0x8C4EBF04, LAB)
        for k, t in enumerate((b"Yes!\0", b"Hmph.\0", b"x" * 70 + b"\0")):
            s.data(BYTE + 0x100 * k, t).w32(LAB + 4 * k, 0x100 * k)
        return s

    def test_repliques(self):
        """Deux PNJ, même état : chacun son texte ; six au plus ; un état d'un autre se tait ; texte général sinon."""
        s = self.texts()
        self.line(s, 1, 4, 0)
        self.line(s, 3, 4, 1)
        self.line(s, 3, 5, 2)
        s.dump(TEXTS + 4 * 64, 128)
        s.w32(NPC + 0x7C, CTRL).w32(CTRL + 0x94, P)
        for who, state in ((1, 4), (3, 4), (1, 5)):
            s.w32(P + 0x20, who).w32(NPC + 0x28, state).call(self.sym["ext323_say_ai_line"], NPC, keep=False)
        s.dump(TEXTS + 4 * 64, 128)
        m = Machine(self.img, {PLAYER: (P, False), 0x8C1696A4: (0, False), WIN: (0, True)}, self.seg)
        a, b, log = m.run(s.dump(LOG, 0x400))
        self.assertEqual(a, b)                           # table générale rendue
        self.assertEqual(a[:6], b"Hmph.\0")
        self.assertEqual(a[64:128], b"x" * 63 + b"\0")
        win = [(e[1], e[3], struct.pack("<2I", *e[5:7])) for e in log_entries(log) if e[0] == 2]
        self.assertEqual([(who, fl, t.split(b"\0")[0]) for who, fl, t in win], [(1, 27, b"Yes!"), (3, 27, b"Hmph.")])

    def test_septieme_replique(self):
        s = self.texts()
        for state in range(1, 8):
            self.line(s, 0, state, 0)
        s.dump(TEXTS, 8 * 64)
        self.assertEqual([self.go(s)[0][0][64 * k] != 0 for k in range(8)], [False] + [True] * 6 + [False])


if __name__ == "__main__":
    unittest.main()
