"""Phase 217 : séries 5 et 6 des quêtes du Labo (tools/dc/zone217.py, traducteur tools/dc/quest216.py étendu, docs/dc/335)."""
import functools
import pathlib
import struct
import unittest
from unittest import mock

from common import tool
from test_zone216 import FMTS as FMTS216, GC, L, ROM, SETS, W

FMTS = {**FMTS216, 0x02: ("", 0), 0x50: ("LS", 0), 0x51: ("BS", 0), 0x5B: ("S", 0), 0x5C: ("", 0), 0x88: ("BB", 0),
        0x95: ("LL", 0), 0xC0: ("LL", 0), 0x12B: ("LL", 0), 0x128: ("BB", 0), 0x40: ("Bn", 0)}


@functools.lru_cache(None)
def q():
    return tool("quest216")


@functools.lru_cache(None)
def z():
    return tool("zone217")


def translate(g, number=421, end=None):
    t = q().translate(q().gc_quest(g.bin(number)), FMTS, end)
    q().check(bytes(t.code), t.labels, FMTS)
    return bytes(t.code), t.labels, t.report


def ops(code, labels):
    return [(op, args) for _a, op, args in q().disasm(code, labels, FMTS)]


def chat(text):
    """chat_box du GC : cinq L empilés puis le texte."""
    return b"".join(bytes([0x49]) + L(v) for v in (100, 100, 12, 1, 1)) + bytes([0x4E]) + text + b"\0" + bytes([0xF9, 0x30])


class Question(unittest.TestCase):
    """Essai Flycast de la 5-1 : « Skip conversation? » sans les choix. Le DC pose ses questions par une bulle (50, 5C, 51,
    comme les quêtes du disque), pas par une fenêtre 5A."""

    def test_chat_box_puis_choix(self):
        g = GC().label(0).raw(chat(b"Skip conversation?"), 0x5E, 0x4A, 0xC8, 0x4E, b"Yes\nNo\0", 0x51, 0x01)
        code, labels, rep = translate(g)
        self.assertEqual(ops(code, labels), [(0x50, [0, b"Skip conversation?"]), (0x5C, []), (0x51, [0xC8, b"Yes\nNo"]),
                                             (0x01, [])])
        self.assertEqual(rep["remplacés"], {"chat_box avant un choix": 1, "window_msg_end avant un choix": 1})

    def test_fenetre_puis_choix(self):
        """window_msg, add_msg, window_msg_end, list (5-3, 6-3) : la bulle aussi ; add_msg la poursuit."""
        g = GC().label(0).raw(0x4E, b"Hi\0", 0x5A, 0x4E, b"Which?\0", 0x5B, 0x5E, 0x4A, 0x32, 0x4E, b"A\nB\0", 0x51, 0x01)
        code, labels, _r = translate(g)
        self.assertEqual([o for o, _a in ops(code, labels)], [0x50, 0x5B, 0x5C, 0x51, 0x01])

    def test_sans_choix(self):
        """Sans list derrière : la fenêtre 5A reste (« Time Up! », messages de la 5-1)."""
        g = GC().label(0).raw(chat(b"Time Up!"), 0x5E, 0x01)
        code, labels, _r = translate(g)
        self.assertEqual([o for o, _a in ops(code, labels)], [0x5A, 0x5E, 0x01])


class Etages(unittest.TestCase):
    def test_gol_dragon(self):
        """Étage 15 du GC -> 0x10 : map_designate_ex, set_floor_handler, set_switch_flag_sync, leti d'if_zone_clear ; un 15
        qui n'est pas un étage ne bouge pas."""
        g = GC().label(0)
        for k, v in enumerate((15, 0x21, 0, 0, 0)):
            g.raw(0x09, 0x3C + k, L(v))
        g.raw(0xF8, 0x0D, 0x3C)
        g.raw(0x49, L(15), 0x4B, W(1), 0x95)                       # set_floor_handler 15, étiquette 1
        g.raw(0x49, L(15), 0x49, L(0xC9), 0xF8, 0x2B)              # set_switch_flag_sync 15, 0xC9
        g.raw(0x09, 0x0A, L(15), 0x09, 0x0B, L(1), 0x88, 0x0C, 0x0A)   # if_zone_clear r12, r10 (étage), r11 (salle)
        g.raw(0x09, 0xCB, L(15), 0x01).label(1).raw(0x01)          # r203 = 15 : un code d'objet
        code, labels, rep = translate(g, 430)
        got = ops(code, labels)
        regs, des = {}, []
        for op, args in got:
            if op == 0x09:
                regs[args[0]] = args[1]
            elif op == 0xF80D:
                des.append(tuple(regs[0x3C + k] for k in range(5)))
        self.assertEqual(des, [(0x10, 0x12, 0, 8, 0)])
        self.assertIn((0x95, [0x10, 1]), got)
        self.assertIn((0xF82B, [0x10, 0xC9]), got)
        self.assertIn((0x09, [0x0A, 0x10]), got)
        self.assertIn((0x09, [0xCB, 15]), got)
        self.assertEqual(rep["remplacés"]["étage 15 -> 0x10"], 3)

    def test_cartes_02(self):
        """5-3 et 6-3 : variante 2 du GC -> variantes 23 à 26 du DC (phase 233)."""
        for zone, var in ((0x13, 23), (0x14, 24), (0x15, 25), (0x16, 26)):
            self.assertEqual(q().GC_AREAS[(zone, 2)], (0x12, var))


class Epreuves(unittest.TestCase):
    def test_defilement_et_gel(self):
        """5-4, 6-4 : scroll_text -> leti r, 1 (la boucle qui l'attend sort) ; gel des ennemis retiré."""
        g = GC().label(0).raw(0xF8, 0xE0)
        for v in (470, 180, 20, 5, 2, 0x3F800000):
            g.raw(0x49, L(v))
        g.raw(0x4A, 0x61, 0x4E, b"3 Minutes Remaining\n\0", 0xF9, 0x34, 0xF8, 0xDF, 0x01)
        code, labels, rep = translate(g)
        self.assertEqual(ops(code, labels), [(0x09, [0x61, 1]), (0x01, [])])
        self.assertEqual(rep["retirés"], {"unfreeze_enemies": 1, "toggle_freeze_enemies": 1})

    def test_particule(self):
        """particle : B au GC, « L L » au DC dont le gestionnaire ne lit que le registre de base."""
        code, labels, _r = translate(GC().label(0).raw(0xC0, 0x3C, 0x01))
        self.assertEqual(ops(code, labels)[0], (0xC0, [0x3C, 0]))

    def test_defauts_d_origine(self):
        """5-3 : étiquette 0x8A9 du menu des fiches -> 0x84F ; 6-4 : r115 empilé sans leti -> 0x73. Ailleurs : lu à l'exécution
        (phase 456 : update_switch_flag ; avant : refus)."""
        g = GC().label(0).raw(0x40, 0x32, 2, W(1), W(0x8A9), 0x01).label(1).raw(0x01)
        g.labels[0x84F] = g.labels[1]
        code, labels, _r = translate(g, 423)
        self.assertEqual(ops(code, labels)[0], (0x40, [0x32, [1, 0x84F]]))
        g = GC().label(0).raw(0x49, L(0), 0x48, 0x73, 0xF8, 0x2B, 0x01)
        code, labels, rep = translate(g, 429)
        self.assertEqual(ops(code, labels)[0], (0xF82B, [0, 0x73]))
        self.assertEqual(rep["registres résolus"], {"relevé": 1})
        t = q().translate(q().gc_quest(g.bin(424)), {**FMTS, 0x08: ("BB", 0), 0xEC: ("B", 0)})
        self.assertEqual(t.report["remplacés"], {"set_switch_flag_sync (registre) -> update_switch_flag": 1})


class Outil(unittest.TestCase):
    def test_menu_en_chaine(self):
        self.assertEqual(z().menu_flags(421), (-1, -1))
        self.assertEqual(z().menu_flags(422), (0x213, 0x215))
        self.assertEqual(z().menu_flags(426), (0x21B, 0x21D))         # 6-1 après 5-5
        self.assertEqual(z().menu_flags(430), (0x223, 0x225))
        self.assertEqual(z().QUESTS, list(range(421, 431)))

    def test_capsule(self):
        """Capsule -> TObjComputer. L'étiquette ne vise le script de la quête que si param5 est entre 100 et 999 ; sinon c'est celle
        du script de zone, absent au DC : 0 (q429 figeait, doc 583). Étiquette absente du script : 0."""
        labels = [0] * 0xD0 + [0xFFFFFFFF] * 0x10
        rule = z().capsule_rule(labels)
        for message, lab, want in ((100, 0xC9, 0xC9), (999, 0xC9, 0xC9), (0, 0xC9, 0), (99, 0xC9, 0), (1000, 0xC9, 0), (-1, 0xC9, 0),
                                   (100, 0xD5, 0), (100, 0, 0), (100, 0x7D0, 0)):
            x = bytearray(0x44)
            struct.pack_into("<3f3i", x, 0x28, 1.0, 1.0, 1.0, -1, message, lab)
            rule(x)
            self.assertEqual(struct.unpack_from("<3i", x, 0x34), (want, 0, 0), (message, hex(lab)))

    def test_capsules_des_quetes(self):
        """Quêtes du GC : la règle de param5 ne change un terminal que dans q424 et q429 (LABO424_J.DAT, LABO429_J.DAT)."""
        zz, changed, seen = z(), set(), set()
        root = pathlib.Path(zz.zone216.SETS).parent
        for n in (*range(421, 439), 201, 216, 222, 239, 494):
            at = next(iter(root.glob(f"*/q{n}-gc.dat")), None)
            try:
                q_, blocks = zz.zone216.source(n, at and at.parent)
            except (OSError, SystemExit) as e:
                self.skipTest(f"quêtes du GC absentes : {e}")
            q().add_labels(q_)
            for (a, _f), b in blocks.items():
                for x in zz.objects(b) if a == 1 else ():
                    if struct.unpack_from("<H", x)[0] != zz.CAPSULE:
                        continue
                    seen.add(n)
                    lab, new = struct.unpack_from("<i", x, 0x3C)[0], bytearray(x)
                    zz.capsule_rule(q_.labels)(new)
                    if struct.unpack_from("<i", new, 0x34)[0] != (lab if zz.defined(q_.labels, lab) else 0):
                        changed.add(n)
        self.assertGreater(len(seen), 15)
        self.assertEqual(changed, {424, 429})

    def test_brouillard_et_arene(self):
        o = bytearray(0x44 * 3)
        for i, (t, p4) in enumerate(((0x18, 126), (0x18, 0x1005), (0x280, 0))):
            struct.pack_into("<H", o, 0x44 * i, t)
            struct.pack_into("<i", o, 0x44 * i + 0x34, p4)
            struct.pack_into("<I", o, 0x44 * i + 0x3C, 1)
        out, n = z().no_fog(bytes(o))
        self.assertEqual((n, len(out)), (1, 0x88))                   # 126 >= 64 retiré ; 0x1005 -> entrée 5, gardé
        a = z().arena_exit(bytes(o))
        self.assertEqual((struct.unpack_from("<H", a, 0x88)[0], struct.unpack_from("<I", a, 0x88 + 0x3C)[0]), (0x201, 0))

    def test_regles_rendues(self):
        """Le contexte des règles rend zone175 / zone182 / zone152.OBJECTS tels quels."""
        z175, z182, z152 = z().zone175, z().zone182, z().zone152
        before = (list(z175.KEPT), list(z175.DROPPED), dict(z175.RULES), list(z182.DROPPED), z152.OBJECTS.get(0x229))
        with z().Rules([0]):
            self.assertNotIn(0x229, z175.DROPPED)
            self.assertIn(0x18, z175.DROPPED)
            self.assertNotIn(0x18, z182.DROPPED)
            self.assertEqual(z182.RULES[0x229][0], 0x8B)
        self.assertEqual(before, (z175.KEPT, z175.DROPPED, z175.RULES, z182.DROPPED, z152.OBJECTS.get(0x229)))


@unittest.skipUnless((SETS / "q430-gc-e.bin").exists() and ROM.exists(), "copie de newserv ou baserom absente")
class Series56(unittest.TestCase):
    WANT = {421: [(1, 9)], 422: [(2, 11)], 423: [(1, 23), (2, 24)], 424: [(1, 9), (2, 11)], 425: [(1, 10), (2, 12), (0xE, 7)],
            426: [(3, 13)], 427: [(4, 15)], 428: [(3, 25), (4, 26)], 429: [(3, 13), (4, 16)],
            430: [(3, 14), (4, 16), (0x10, 8)]}

    def test_dix_quetes(self):
        """Les dix scripts se traduisent et se relisent ; étages et variantes ; une seule question, en bulle."""
        fmts = tool("zone144").op_formats(ROM.read_bytes())
        z216 = tool("zone216")
        for n, want in self.WANT.items():
            t = q().translate(q().gc_quest((SETS / f"q{n}-gc-e.bin").read_bytes()), fmts, q().end_flag(n))
            q().check(bytes(t.code), t.labels, fmts)
            got = [(f, v) for f, _z, v in z216.designated(t, fmts)]
            self.assertEqual(got, [(0, 1)] + want, n)
            self.assertGreaterEqual(t.report["remplacés"].get("window_msg_end avant un choix", 0), 1, n)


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


if __name__ == "__main__":
    unittest.main()
