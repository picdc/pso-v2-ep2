"""Phase 446 (docs/dc/610) : opcodes GC des quêtes E en ligne ; opcodes neufs F8EB..F8F2, bouton X de la palette (ext/quest446)."""
import json
import pathlib
import struct
import tempfile
import unittest

from common import REPO, tool
from test_code_machine import LOG, Machine, Script, log_entries, needs_build, needs_qemu
from test_quest320 import FB, FMTS320, L
from test_zone216 import GC, REGS, REGSP, W, build

JOUEURS = 0x8C42D92C
SIN, COS = 0x8C38BA4C, 0x8C399094                         # fsca : pas dans qemu (vu dans Flycast, doc 610)
FMTS446 = {**FMTS320, **{k: ("BB", 0) for k in (0x1A, 0x1C, 0x1E)}}


def q():
    return tool("quest216")


def traduire(g, n=216):
    t = q().translate(q().gc_quest(g.bin(n)), FMTS446)
    return bytes(t.code)


class Traducteur(unittest.TestCase):
    def test_mod(self):
        c = traduire(GC().label(0).raw(0x26, 5, 6, 1))
        r = c[1]
        self.assertEqual(c, bytes([0x08, r, 5, 0x1E, r, 6, 0x1C, r, 6, 0x1A, 5, r, 1]))
        self.assertNotIn(r, (5, 6))

    def test_fdivi(self):
        c = traduire(GC().label(0).raw(0xF9, 0x0F, 5).raw(struct.pack("<f", 2.5)).raw(1))
        self.assertEqual(c, bytes([9, c[1]]) + L(FB(2.5)) + bytes([0xF8, 0xCB, 5, c[1], 1]))

    def test_sinus(self):
        c = traduire(GC().label(0).raw(0x4A, 20, 0x48, 30, 0xF9, 0x46, 0x4A, 21, 0x48, 30, 0xF9, 0x47, 1))
        self.assertEqual(c, bytes([0xF8, 0xF2, 20, 30]) + W(0) + bytes([0xF8, 0xF2, 21, 30]) + W(1) + bytes([1]))

    def test_joueur(self):
        c = traduire(GC().label(0).raw(0xF8, 0xE4, 7, 0xF9, 0x1F, 40, 0xF8, 0xCB, 7, 1))
        self.assertEqual(c, bytes([0xF8, 0xEB, 7, 0xF8, 0xEC, 40, 9, c[7]]) + L(0) + bytes([0xF8, 0xD1, 7, c[7], 1]))

    def test_langue(self):
        self.assertEqual(traduire(GC().label(0).raw(0x4A, 9, 0xF9, 0x3D, 1))[:2], bytes([9, 9]))

    def test_bouton_x(self):
        g = GC().label(0).raw(0x48, 250, 0x4B, W(1), 0xF9, 0x14)
        for op in (0x15, 0x16, 0x17, 0x18):
            g.raw(0x48, 250, 0xF9, op)
        c = traduire(g.raw(1).label(1).raw(1))
        self.assertEqual(c, bytes([0xF8, 0xED, 250]) + L(1) + b"".join(bytes([0xF8, 0xEE, 250]) + L(m) for m in (1, 3, 0x13, 0x12))
                         + bytes([1, 1]))

    def test_mot_tape(self):
        """F940 du joueur local : F8F0 pour les quêtes à mots tapés ; ailleurs, 0 comme avant."""
        g = GC().label(0).raw(0xE6, 250, 0x4A, 11, 0x48, 250, 0x4E, b"pop\0", 0xF9, 0x40, 1)
        self.assertEqual(traduire(g, 485), bytes([0xE6, 250, 0xF8, 0xF0, 11]) + b"pop\0" + bytes([1]))
        self.assertEqual(traduire(g), bytes([0xE6, 250, 9, 11]) + L(0) + bytes([1]))

    def test_particules(self):
        """F8F3 -> F8F1 : registres à la suite tels quels, sinon rangés le temps de l'appel ; position gardée en flottant."""
        f = lambda v: struct.pack("<f", v)                                  # noqa: E731
        g = GC().label(0).raw(0xF9, 4, 100, *f(-598.5), 0x4A, 100, 0x48, 103, 0x48, 104, 0xF8, 0xF3, 1)
        v = struct.unpack("<I", struct.pack("<f", -598.5))[0]
        self.assertEqual(traduire(g, 485), bytes([9, 100]) + L(v) + bytes([0xF8, 0xF1, 100, 1]))
        g = GC().label(0).raw(0x4A, 60, 0x4A, 15, 0x48, 90, 0xF8, 0xF3, 1)
        self.assertEqual(traduire(g, 486), bytes([0xF8, 0xC6, 63]) + L(2) + bytes([9, 63]) + L(15) + bytes([8, 64, 90, 0xF8, 0xF1, 60, 0xF8, 0xC7, 63]) + L(2) + bytes([1]))
        self.assertEqual(traduire(g), bytes([1]))                           # autre quête : retiré, comme avant

    def test_joueur_local(self):
        """En ligne, le numéro du joueur local reste dans son registre (F8D8) ; une autre quête garde le 0 du hors ligne."""
        Q = q()
        fm = {**FMTS446, 0x72: ("L", 0)}
        def code(n):                                                        # noqa: E306
            g = GC().label(0).raw(0xE6, 250, 0x48, 250, 0x72, 1)
            return bytes(Q.translate(Q.gc_quest(g.bin(n)), fm).code)
        self.assertEqual(code(485), bytes([0xE6, 250, 0xF8, 0xD8, 0x72, 250, 1]))
        self.assertEqual(code(216), bytes([0xE6, 250, 0x72]) + L(0) + bytes([1]))

    def test_texte_par_registre(self):
        """« No, … » se décode par hasard (4E) ; c'est un texte, gardé tel quel. Un bloc illisible oblige au découpage."""
        txt = b"No, the technique\0\0\0\0"
        c = traduire(GC().label(0).raw(1).label(1).raw(txt).label(2).raw(b"Gaah!\0\0\0"))
        self.assertEqual(c, bytes([1]) + txt + b"Gaah!\0\0\0")

    def test_manifeste(self):
        hooks = {h["at"]: h.get("value", h.get("target")) for h in json.loads((REPO / "ext/quest446/ext.json").read_text())["hooks"]}
        self.assertEqual(len(hooks), 22)
        for op in range(0xF8EB, 0xF8F3):
            _n, _f, han, dec = q().NEW_OPS[op]
            a = 0x8C3235C8 + 8 * (0x100 + (op & 0xFF))
            self.assertEqual((hooks[f"{a:08X}"], hooks[f"{a + 4:08X}"]), (f"{dec:08X}", han))


class Regles(unittest.TestCase):
    """tools/dc/quest446.py : règles d'une quête posées puis rendues."""
    def test_rendues(self):
        z249 = tool("zone249")
        q320, m = tool("quest320"), tool("quest446")
        z217, z190 = q320.zone217, q320.zone190
        etat = lambda: (dict(z217.BOSS_FLOORS), dict(z217.MAPS), z190.rules, z190.READY, dict(z190.BOSS_AFTER), z217.RULE_FLOOR)  # noqa: E731
        avant = etat()
        with q320.patched(), m.adapted("q230", q320):
            self.assertTrue(z217.is_boss(6, 7) and z217.is_boss(7, 8))
            self.assertEqual((z217.RULE_FLOOR(3, 9), z217.RULE_FLOOR(4, 11), z190.BOSS_AFTER[2]), (1, 2, 6))
            self.assertEqual(z190.rules(1)[0x01A5], (0x01A5, "keep"))
        with q320.patched(), m.adapted("q236", q320):
            self.assertEqual(z190.rules(0x10)[0x0012], (0x0012, "keep"))
            self.assertIn(z249.SEABED_VARIANT, z217.MAPS)
        self.assertEqual(etat(), avant)

    def test_etage_15(self):
        m = tool("quest446")
        self.assertEqual(m.floors_of("q087", {(1, 15): b"a", (1, 2): b"b"}), {(1, 16): b"a", (1, 2): b"b"})
        self.assertEqual(m.floors_of("q210", {(1, 15): b"a"}), {(1, 15): b"a"})
        with self.assertRaises(SystemExit):
            m.floors_of("q087", {(1, 15): b"a", (1, 16): b"b"})

    def test_affiches(self):
        """Affiches du Labo (0x1A) : gardées pour q211 seulement, la seule quête qui leur donne une image ; règle rendue ensuite."""
        m, q320 = tool("quest446"), tool("quest320")
        z = q320.zone217.zone194
        rec = struct.pack("<H", 0x1A) + bytes(0x42)
        n = lambda: len(z.labo_objects(rec)[0])                             # noqa: E731
        self.assertEqual(n(), 0)
        for nom, veut in (("q211", 1), ("q230", 0)):
            with q320.patched(), m.adapted(nom, q320):
                self.assertEqual(n(), veut, nom)
            self.assertEqual(n(), 0)


@needs_qemu
@needs_build
class Machine446(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as d:
            m = pathlib.Path(d) / "essai446.json"
            base = json.loads((REPO / "ext/quest446/ext.json").read_text())
            m.write_text(json.dumps({k: base[k] for k in ("base", "limit", "stub_at")} | {
                "name": "essai446", "sources": [], "hooks": [], "include": [str(REPO / "ext/quest446/ext.json")]}))
            cls.img, cls.seg, cls.sym, _h = build(m)
        cls.p = REGS + 0x1000                               # joueur 0, avec ses statistiques à p + 0xC00

    def depart(self):
        p = self.p
        return (Script().w32(REGSP, REGS).fill(REGS, 0, 0x400).fill(p, 0, 0x1000).w32(p + 0x184, p + 0xC00).w32(p + 0xC20, 4321)
                .w32(p + 0x198, 90 << 16).w32(JOUEURS, p).w32(0x8C428D48, 0))

    def run_(self, s, stubs=()):
        return Machine(self.img, {a: (v, False) for a, v in dict(stubs).items()}, self.seg).run(s)

    def test_joueur(self):
        s = self.depart().call(self.sym["ext446_op_restore_tp"], 1, keep=False).call(self.sym["ext446_op_meseta"], 40, keep=False)
        r = self.run_(s.dump(self.p + 0x330, 8).dump(REGS + 160, 8))
        self.assertEqual(struct.unpack("<4H", r[0])[1], 90)
        self.assertEqual(struct.unpack("<2i", r[1]), (4321, -1))

    def test_sinus(self):
        """L'angle passe à njSin (0) ou njCos (1) ; le résultat flottant va dans R[a]."""
        s = self.depart().w32(REGS + 40, 0x2000).call(self.sym["ext446_op_sincos"], 20, 10, 0, keep=False)
        s.call(self.sym["ext446_op_sincos"], 21, 10, 1, keep=False).dump(LOG, 256)
        e = log_entries(self.run_(s, {SIN: 0, COS: 0})[0])
        self.assertEqual([x[:2] for x in e], [(0, 0x2000), (1, 0x2000)])

    def bouton(self, masques, quete=1, page=0, fn="lit"):
        s = self.depart().w32(0x8C4EC020, quete).w32(self.p + 0x4C0, page)
        for m in masques:
            s.call(self.sym["ext446_op_xset"], 1, m, keep=False)
        return self.run_(s.call(self.sym[f"ext446_{fn}"], self.p, 2), {0x8C0261F8: 77, 0x8C025FE8: 2})[0]

    def test_bouton(self):
        self.assertEqual(self.bouton([]), 77)               # pas pris : le jeu
        self.assertEqual(self.bouton([1]), 0)               # pris, pas permis : gris
        self.assertEqual(self.bouton([1, 3]), 1)            # permis : clair
        self.assertEqual(self.bouton([1, 3, 0x12]), 0)
        self.assertEqual(self.bouton([3, 0x13]), 77)        # rendu
        self.assertEqual(self.bouton([3], page=1), 77)      # R tenu : seconde page, au joueur
        self.assertEqual(self.bouton([3], quete=0), 77)     # quête finie
        self.assertEqual((self.bouton([3], fn="type"), self.bouton([], fn="type")), (0, 2))

    def appui(self, masques, verrou=0, terrain=1):
        """Appels faits quand on appuie sur X : (action du joueur, étiquette du fil)."""
        s = self.depart().w32(0x8C4EC020, 1).call(self.sym["ext446_op_xcall"], 1, 400, keep=False)
        for m in masques:
            s.call(self.sym["ext446_op_xset"], 1, m, keep=False)
        s.call(self.sym["ext446_execute"], self.p, 2, 0, keep=False).dump(LOG, 256)
        e = log_entries(self.run_(s, {0x8C028860: 0, 0x8C1739D4: 0, 0x8C026508: verrou, 0x8C02A980: terrain})[0])
        return [x[0] == 0 or x[1] for x in e if x[0] in (0, 1)]

    def test_appui(self):
        self.assertEqual(self.appui([]), [True])
        self.assertEqual(self.appui([3]), [400])
        self.assertEqual(self.appui([1]), [])
        self.assertEqual((self.appui([3], verrou=1), self.appui([3], terrain=0)), ([], []))

    def test_mots(self):
        """Dernier message gardé 120 images ; mot trouvé sans la casse ; le mot s'arrête à un saut de ligne."""
        txt, k1, k2 = REGS + 0x3000, REGS + 0x3100, REGS + 0x3200
        def ecrit(s, a, b):                                                 # noqa: E306
            b += bytes(-len(b) % 4)
            for i in range(0, len(b), 4):
                s.w32(a + i, struct.unpack_from("<I", b, i)[0])
            return s
        for ecoule, veut in ((0, (1, 0)), (119, (1, 0)), (120, (0, 0))):
            s = self.depart().w32(0x8C428D44, 1000).w32(0x8C477C88, 1)
            ecrit(ecrit(ecrit(s, txt, b"Make it POP now\0"), k1, b"pop\nx\0"), k2, b"blam\0")
            s.call(self.sym["ext446_op_keyword"], 9, k1, keep=False).call(self.sym["ext446_chat"], txt, keep=False)
            s.w32(0x8C428D44, 1000 + ecoule)
            s.call(self.sym["ext446_op_keyword"], 10, k1, keep=False).call(self.sym["ext446_op_keyword"], 11, k2, keep=False)
            r = struct.unpack("<3I", self.run_(s.dump(REGS + 36, 12), {0x8C172FB4: 0})[0])
            self.assertEqual(r, (0, *veut), ecoule)

    def test_image(self):
        """Image copiée du script et rangée dans les variables du panneau ; hors de la ville ou déjà là : rien."""
        tas, code, lab = REGS + 0x3000, REGS + 0x4001, REGS + 0x5000
        for zone, deja, veut in ((0, 0, tas), (1, 0, 0), (0, 5, 5)):
            s = self.depart().w32(0x8C4EBF00, code).w32(0x8C4EBF04, lab).w32(lab + 12, 0x20).fill(code + 0x20, 0x5A, 64)
            s.fill(tas, 0, 64).w32(0x8C516DA0, deja).call(self.sym["ext446_op_image"], 48, 3, keep=False)
            r = self.run_(s.dump(0x8C516DA0, 4).dump(tas, 64), {0x8C032B10: zone, 0x8C011E9C: tas, 0x8C38B8E8: 0, 0x8C033C4C: 0})
            self.assertEqual(r[0], veut)
            self.assertEqual(r[1], b"\x5A" * 48 + bytes(16) if veut == tas else bytes(64))
