"""Phase 248 (docs/dc/363-quete-q201-traduction.md) : q201 « Dream Messenger » ; décodage par étiquettes, opcodes neufs F8BD..F8C4."""
import hashlib
import json
import struct
import unittest

from common import DECOMP, REPO, tool
from test_code_machine import needs_build, needs_qemu, Machine, Script
from test_zone216 import FMTS, GC, L, REGSP, REGS, W, build

QUESTS = DECOMP / "tools" / "external" / "pso-solo-enhancement" / "newserv" / "system" / "quests"
ROM = DECOMP / "build" / "baserom.bin"
# Traduction des 18 quêtes du Labo avant la phase 248 (sha1 du code et des étiquettes, mots LE) : inchangée à l'octet près.
# Phase 285 : q424, q427 et q429 changent (EF du GC traduit en D9, tests/test_quest285.py) ; les 15 autres restent celles d'avant 248.
LABO = {
    421: "7968aebb9d54e9c2a8708af0c8d0ba419ff60c5c", 422: "de2f51bdae3877b89122866ce4ef6ccae8e97f47",
    423: "cdc5729edd5378550a2ad318d330ad4718ea1da6", 424: "cdbc00380014fd38b56c354008c912b33ef83533",
    425: "bd8c35af079da040381d96dbc7b4e3fe8a2f341c", 426: "bec106755da7b33a93bd89744977874b414a170e",
    427: "4f1e2cbbb62bedbe27793d18c060c5ca58db1f51", 428: "13ef03748eb553e2f8a5d4dd875d5825699a6f64",
    429: "1dd528ee11a917f7862a5b2e8fce3465997a9c1a", 430: "6891b52b357505323358ea3d24d54a9b3abb1431",
    431: "9429770ed79bff6ea38a5cdee9d62543e2700f5e", 432: "460a3418adb654497f93ef853d0a52a0280be36c",
    433: "a316ec3fb988503237d0f4f6ae9070c0f239c114", 434: "a616a4046b76c935a12195c62cc0a70512a5692f",
    435: "607effe32240067aa327a0900a7aa302ae398fe4", 436: "c0424fefccc2baf3f97f3e4a438f8999f26fc171",
    437: "55c560ca344301b9b3ce77f0798017884c0b4cd5", 438: "fa89e2aa30437e83da9c91368d7079aa100c9211"}
# q201 : somme changée par la phase 305 (doc 425 : quatre caméras en flottants, trajet F8E8) ; avant : fab7f696467cd58aa9f8335aada34aa67604508a.
Q201 = "7219d6fcbf488651b0b1d3f16dfe6fba39ed0ee1"                 # sans la règle d'attente de la phase 381
Q201_381 = "ebfefa721fe49468b39b01b3598c247bd8cd1083"             # avec
FMTS248 = {**FMTS, 0x08: ("BB", 0), 0xEF: ("LL", 0), 0x6A: ("LL", 0)}
F = lambda v: struct.pack("<f", v)                       # noqa: E731


def q():
    return tool("quest216")


def fmts():
    return tool("zone144").op_formats(ROM.read_bytes())


def digest(t):
    return hashlib.sha1(bytes(t.code) + b"".join(x.to_bytes(4, "little") for x in t.labels)).hexdigest()


def translate(g):
    t = q().translate(q().gc_quest(g.bin(201)), FMTS248)
    q().check(bytes(t.code), t.labels, FMTS248, t.data)
    return t


class Traducteur(unittest.TestCase):
    def test_donnees_entre_fonctions(self):
        """Un bloc d'étiquette qui ne se décode pas (table de flottants) est recopié tel quel, étiquette gardée."""
        table = F(1.5) + F(-2.0) + b"".join(F(k * 10.5) for k in range(6)) + bytes([0xF5, 0x47, 0x0E])      # 8 au moins (phase 341)
        g = GC().label(0).raw(0x09, 3, L(7), 0x01).label(1).raw(table).label(2).raw(0x01)
        t = translate(g)
        self.assertEqual(t.data, [(t.labels[1], len(table))])
        self.assertEqual(bytes(t.code)[t.labels[1]:t.labels[1] + len(table)], table)
        self.assertEqual(t.report["recopiés"], {"bloc de données": 1})

    def test_flottants(self):
        """fleti d'un registre lu par un opcode flottant : bits du flottant ; F909, F90B, F902 -> F8C1, F8C2, F8BF."""
        g = GC().label(0).raw(0xF9, 0x04, 5, F(0.5), 0xF9, 0x09, 5, F(0.1), 0xF9, 0x0B, 5, F(0.2), 0xF9, 0x02, 6, 5,
                              0xF9, 0x04, 7, F(2.6), 0x01)
        c = bytes(translate(g).code)
        self.assertEqual(c, bytes([0x09, 5]) + F(0.5) + bytes([0xF8, 0xC1, 5]) + F(0.1) + bytes([0xF8, 0xC2, 5]) + F(0.2)
                         + bytes([0xF8, 0xBF, 6, 5, 0x09, 7]) + L(3) + bytes([0x01]))

    def test_pile_let_presence(self):
        """0x42, 0x43 -> F8BD, F8BE ; F903 -> let ; F928 -> F8C3 ; F8DB (trajet) -> F8E8 a, o, étiquette."""
        g = GC().label(0).raw(0x42, 9, 0x43, 10, 0xF9, 0x03, 11, 12, 0xF9, 0x28, 20, 0x48, 1, 0x48, 2, 0x48, 3, 0x48, 4,
                              0x4A, 95, 0x4B, W(0), 0xF8, 0xDB, 0x01)
        t = translate(g)
        self.assertEqual(bytes(t.code), bytes([0xF8, 0xBD, 9, 0xF8, 0xBE, 10, 0x08, 11, 12, 0xF8, 0xC3, 20,
                                                 0xF8, 0xE8, 1, 95, 0, 0, 0x01]))
        self.assertEqual(t.report["neufs"]["camera_path_point"], 1)

    def test_registres_a_l_execution(self):
        """sync_register2 n, registre -> EF n, r ; p_dead r, registre -> F8C4 r, q."""
        g = GC().label(0).raw(0x4A, 5, 0x48, 60, 0xEF, 0x4A, 7, 0x48, 1, 0x6A, 0x01)
        c = bytes(translate(g).code)
        self.assertEqual(c, bytes([0xEF]) + L(5) + L(60) + bytes([0xF8, 0xC4, 7, 1, 0x01]))

    def test_cote_de_nuit(self):
        self.assertEqual(q().GC_AREAS[(0x22, 0)], (0x12, 27))

    def test_manifeste(self):
        man = json.loads((REPO / "ext" / "quest248" / "ext.json").read_text())
        hooks = {h["at"]: h.get("value", h.get("target")) for h in man["hooks"]}
        for op, (_n, f, han, dec) in q().NEW_OPS.items():
            if op == 0xF8BC or 0xF8C4 < op != 0xF8E8:          # F8C5.. : ext/quest320 (tests/test_quest320.py) ; F8E8 : phase 305
                continue
            a = 0x8C3235C8 + 8 * (0x100 + (op & 0xFF))
            self.assertEqual((hooks[f"{a:08X}"], hooks[f"{a + 4:08X}"]), (f"{dec:08X}", han))
        self.assertEqual(len(hooks), 18)


@unittest.skipUnless((QUESTS / "events" / "q201-gc-e.bin").exists() and ROM.exists(), "quêtes newserv ou image absentes")
class Quetes(unittest.TestCase):
    def test_labo_inchange(self):
        f = fmts()
        for n, h in LABO.items():
            g = q().gc_quest(next((QUESTS / "government-console-ep2").glob(f"q{n}-gc-e.bin")).read_bytes())
            self.assertEqual(digest(q().translate(g, f, q().end_flag(n))), h, n)

    def test_q201(self):
        """q201 : 6 blocs de données, relue sans opcode inconnu ; opcodes neufs et retirés attendus."""
        f = fmts()
        t = q().translate(q().gc_quest((QUESTS / "events" / "q201-gc-e.bin").read_bytes()), f)
        self.assertGreater(q().check(bytes(t.code), t.labels, f, t.data), 5000)
        self.assertEqual(len(t.data), 6)
        self.assertEqual(set(t.report["neufs"]), {"fadd", "faddi", "fsubi", "ftoi", "get_players_present", "stack_pop",
                                                  "stack_push", "p_dead (joueur dans un registre)", "fixed_camera_f",
                                                  "camera_path_point"})
        self.assertEqual((t.report["neufs"]["fixed_camera_f"], t.report["neufs"]["camera_path_point"]), (4, 2))
        self.assertNotIn("fleti_fixed_camera", t.report["remplacés"])
        self.assertEqual(digest(t), Q201_381)
        m = q()
        m.human_waits = lambda ins, labels: (set(), {})      # la règle d'attente est le seul écart
        self.assertEqual(digest(m.translate(m.gc_quest((QUESTS / "events" / "q201-gc-e.bin").read_bytes()), f)), Q201)


# ---------------------------------------------------------------------------------------------
# ext/quest248 sous qemu-sh4
# ---------------------------------------------------------------------------------------------

PLAYER = 0x8C021EF8


@needs_qemu
@needs_build
class Gestionnaires(unittest.TestCase):
    def setUp(self):
        self.img, self.seg, self.sym, _h = build(REPO / "ext" / "quest248" / "ext.json")

    def run_(self, s, player=0):
        return Machine(self.img, {PLAYER: (player, False)}, self.seg).run(s)

    def test_flottants_pile_presence(self):
        s = Script().w32(REGSP, REGS).fill(REGS, 0, 0x400)
        f = lambda n: self.sym["ext248_op_" + n]                                     # noqa: E731
        s.data(REGS + 4 * 5, F(0.5)).data(REGS + 4 * 6, F(1.25))
        s.call(f("faddi"), 5, struct.unpack("<I", F(0.1))[0], keep=False)          # r5 = 0.6
        s.call(f("fadd"), 5, 6, keep=False)                                          # r5 = 1.85
        s.call(f("fsubi"), 5, struct.unpack("<I", F(0.25))[0], keep=False)         # r5 = 1.6
        s.call(f("ftoi"), 7, 5, keep=False)                                          # r7 = 1
        s.w32(REGS + 4 * 8, 42).call(f("push"), 8, keep=False).w32(REGS + 4 * 8, 0).call(f("pop"), 9, keep=False)
        s.call(f("pop"), 10, keep=False)                                             # pile vide : 0
        s.call(f("players"), 20, keep=False).dump(REGS, 0x400)
        r = self.run_(s)[0]
        self.assertAlmostEqual(struct.unpack_from("<f", r, 4 * 5)[0], 1.6, places=5)
        self.assertEqual(struct.unpack_from("<5i", r, 4 * 7)[:4], (1, 0, 42, 0))
        self.assertEqual(struct.unpack_from("<4i", r, 4 * 20), (0, 0, 0, 0))
        s2 = Script().w32(REGSP, REGS).fill(REGS, 0, 0x400).call(f("players"), 20, keep=False).dump(REGS, 0x400)
        self.assertEqual(struct.unpack_from("<4i", self.run_(s2, 0x8C400000)[0], 4 * 20), (1, 1, 1, 1))

    def test_presence_sans_pnj(self):
        """Phase 381 : la marque HUMANS ne retire que le type 3 ; sans elle, un PNJ compte (q230 cherche une place libre)."""
        for mark, kind, want in ((0, 3, 1), (q().HUMANS, 3, 0), (q().HUMANS, 1, 1), (q().HUMANS, 2, 1), (1, 3, 1)):
            s = Script().w32(REGSP, REGS).fill(REGS, 0, 0x400).w32(REGS + 4 * 20, mark).w32(0x8C400308, kind)
            s.call(self.sym["ext248_op_players"], 20, keep=False).dump(REGS, 0x400)
            self.assertEqual(struct.unpack_from("<4i", self.run_(s, 0x8C400000)[0], 4 * 20), (want,) * 4, (mark, kind))

    def path(self, pts, speed, time, loop, off=1):
        """F8E8 sur la table pts, posée à une adresse non alignée : (point, fin)."""
        code, labels = 0x8C500000, 0x8C510000
        s = Script().w32(REGSP, REGS).fill(REGS, 0, 0x400).w32(0x8C4EBF00, code).w32(0x8C4EBF04, labels).w32(labels + 4 * 7, off)
        s.data(code + off, b"".join(struct.pack("<4f", *p) for p in pts))
        s.data(REGS + 4 * 91, struct.pack("<iffi", len(pts), speed, time, loop)).w32(REGS + 4 * 98, 9)
        s.call(self.sym["ext248_op_path"], 91, 95, 7, keep=False).dump(REGS + 4 * 95, 16)
        r = struct.unpack("<3fi", self.run_(s)[0])
        return r[:3], r[3]

    def near(self, a, b):
        for x, y in zip(a, b):
            self.assertAlmostEqual(x, y, delta=0.02)

    def test_305_trajet(self):
        """Point à la distance vitesse x temps ; au bout : dernier point et 1 ; en boucle : retour au premier point."""
        pts = [(0, 0, 0, 10), (10, 0, 0, 20), (10, 20, 0, 22.3607)]
        for t, want, end in ((0, (0, 0, 0), 0), (16, (8, 0, 0), 0), (40, (10, 10, 0), 0), (59, (10, 19.5, 0), 0), (60, (10, 20, 0), 1),
                             (500, (10, 20, 0), 1)):
            p, e = self.path(pts, 0.5, t, 0)
            self.near(p, want)
            self.assertEqual(e, end, t)
        p, e = self.path(pts, 1.0, 30 + 11.18035, 1)             # temps tronqué à 41 : 11 sur le segment de retour
        self.near(p, (10 - 10 * 11 / 22.3607, 20 - 20 * 11 / 22.3607, 0))
        self.assertEqual(e, 0)
        self.assertEqual(self.path(pts[:1], 1.0, 1, 0), ((0, 0, 0), 0))

    @unittest.skipUnless((QUESTS / "events" / "q201-gc-e.bin").exists(), "quêtes newserv absentes")
    def test_305_tables_q201(self):
        """Les deux trajets de q201 : le 4e mot est bien la longueur du segment suivant ; parcours jusqu'au bout."""
        g = q().gc_quest((QUESTS / "events" / "q201-gc-e.bin").read_bytes())
        for label in (756, 773):
            pts = list(struct.iter_unpack("<4f", bytes(g.code[g.labels[label]:g.labels[label] + 24 * 16])))
            for a, b in zip(pts, pts[1:]):
                self.assertAlmostEqual(a[3], sum((x - y) ** 2 for x, y in zip(a[:3], b)) ** 0.5, delta=0.05)
            self.near(self.path(pts, 0.25, 0, 0)[0], pts[0][:3])
            p, e = self.path(pts, 0.25, 1e5, 0)
            self.near(p, pts[-1][:3])
            self.assertEqual(e, 1)


if __name__ == "__main__":
    unittest.main()
