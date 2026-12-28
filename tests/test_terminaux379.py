"""Phase 379 : code des scripts de zone GC copié dans les quêtes du Labo (tools/dc/terminaux379.py, docs/dc/585)."""
import pathlib
import struct
import sys
import types
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import REPO, tool  # noqa: E402

GC = REPO / "disc/extract/files"
ROM = REPO / "decomp/build/baserom.bin"
CHANGED = [421, 422, 424, 425, 426, 427, 429, 430, 431, 432, 433, 434, 435, 436, 437]
NONE = 0xFFFFFFFF


def m():
    return tool("terminaux379")


def placement(ty, p4, p5, p6):
    x = bytearray(0x44)
    struct.pack_into("<H", x, 0, ty)
    struct.pack_into("<3i", x, 0x34, p4, p5, p6)
    return bytes(x)


def params(x):
    return struct.unpack_from("<3i", x, 0x34)


class Placements(unittest.TestCase):
    def test_script_vise(self):
        """Zone : capsule hors 100-999, terminal param6 > 0, sphère param5 > 0. Le reste est à la quête, ou muet."""
        t = m().target
        for args, want in (((0x229, -1, 0, 201), (201, None)), ((0x229, 34, 0, 203), (203, 34)), ((0x229, -1, 99, 201), (201, None)),
                           ((0x229, -1, 1000, 201), (201, None)), ((0x229, -1, 100, 201), None), ((0x229, -1, 999, 201), None),
                           ((0x229, -1, 0, 0), None), ((0x8B, 210, 0, 1), (210, None)), ((0x8B, 250, 0, 0), None),
                           ((0x2B8, 270, 1, 0), (270, None)), ((0x2B8, 270, 0, 0), None), ((0x15, 2000, 0, 0), None), ((0x23, 5, 5, 5), None)):
            self.assertEqual(t(placement(*args)), want, args)

    def test_recrit(self):
        """L'objet récrit vise la quête et passe les règles de zone217 ; 0 : muet."""
        r, t = m().retarget, m().target
        self.assertEqual(params(r(placement(0x229, 34, 0, 203), 2045)), (34, 100, 2045))
        self.assertEqual(params(r(placement(0x229, 34, 0, 203), 0)), (34, 0, 0))
        self.assertEqual(params(r(placement(0x8B, 250, 1, 1), 2044)), (2044, 1, 0))
        self.assertEqual(params(r(placement(0x2B8, 270, 1, 0), 2047)), (2047, 0, 0))
        for ty in (0x229, 0x8B, 0x2B8):
            self.assertIsNone(t(r(placement(ty, 210, 1, 1), 2044)))

    def test_zones(self):
        """Une arène a le script de sa région ; Labo, Côte de nuit et Tour : aucun."""
        k = m()
        s = lambda v: k.AREA_SCRIPTS.get(k.DC_TO_GC_AREA[v])  # noqa: E731
        self.assertEqual([s(v) for v in (9, 24, 7)], ["ruin"] * 3)
        self.assertEqual([s(v) for v in (13, 26, 8)], ["space"] * 3)
        self.assertEqual([s(v) for v in (0, 1, 2, 3, 4, 5, 6)], ["jungle"] * 7)
        self.assertEqual([s(v) for v in (18, 19, 20, 21, 22, 28, 29)], ["seabed"] * 7)
        self.assertEqual([s(v) for v in (17, 27)], [None, None])

    def test_registres(self):
        """Suites gardées de suite ; épuisement refusé."""
        free = [10, 12, 13, 14, 15, 20]
        self.assertEqual(m().take(free, 4), [12, 13, 14, 15])
        self.assertEqual(free, [10, 20])
        with self.assertRaises(SystemExit):
            m().take(free, 2)


@unittest.skipUnless(GC.is_dir() and ROM.is_file(), "disque GC ou image DC absents")
class Quetes(unittest.TestCase):
    """Les dix-huit quêtes du Labo, lues sur les sources locales."""
    @classmethod
    def setUpClass(cls):
        z, k = tool("zone217"), m()
        cls.z, cls.fmts, cls.quests, cls.floors, zones = z, z.zone144.op_formats(ROM.read_bytes()), {}, {}, {}
        for n in range(421, 439):
            try:
                q, blocks = z.zone216.source(n)
            except SystemExit as e:
                raise unittest.SkipTest(str(e))
            t = z.quest216.translate(q, cls.fmts, z.quest216.end_flag(n))
            old = types.SimpleNamespace(code=bytes(t.code), labels=list(t.labels), data=list(t.data))
            floors = {f: v for f, _z, v in z.zone216.designated(t, cls.fmts)}
            new = k.attach(n, t, blocks, floors, cls.fmts, z.gc_floor, lambda *_a: None, zones)
            cls.floors[n] = {z.gc_floor(f) for f in floors}
            cls.quests[n] = (old, t, blocks, new)
        cls.zones = zones

    def test_seules_les_quetes_a_terminaux(self):
        """q423, q428 et q438 identiques ; ailleurs le code et les étiquettes d'origine gardés en tête, à l'octet."""
        for n, (old, t, blocks, new) in self.quests.items():
            with self.subTest(n):
                same = bytes(t.code) == old.code and t.labels == old.labels and new == blocks
                self.assertEqual(same, n not in CHANGED)
                self.assertEqual(bytes(t.code[:len(old.code)]), old.code)
                self.assertEqual(t.labels[:len(old.labels)], old.labels)

    def test_placements_changes(self):
        """Seuls changent les trois paramètres des objets visant un script de zone ; aucun n'y reste, chacun vise du code copié ou rien."""
        k = m()
        for n, (old, t, blocks, new) in self.quests.items():
            self.assertEqual(set(new), set(blocks))
            for key, b in blocks.items():
                if key[0] != 1 or key[1] not in self.floors[n]:            # étage non désigné : jamais livré (q422, q427)
                    self.assertEqual(new[key], b)
                    continue
                for x, y in zip(k.objects(b), k.objects(new[key]), strict=True):
                    self.assertEqual((x[:0x34], x[0x40:]), (y[:0x34], y[0x40:]))
                    if x == y:
                        self.assertIsNone(k.target(x), (n, key))
                        continue
                    p, ty = params(y), struct.unpack_from("<H", y)[0]
                    lab = p[2] if ty == k.CAPSULE else p[0]
                    self.assertIsNone(k.target(y))
                    if lab:
                        self.assertGreaterEqual(t.labels[lab], len(old.code))
                        self.assertNotEqual(t.labels[lab], NONE)
                    else:
                        self.assertEqual((n, params(x)), (424, (-1, 0, 2000)))      # posée sur la sphère de fin, muette au GC aussi

    def test_registres_et_sauts(self):
        """Le code ajouté n'écrit et ne lit aucun registre nommé par la quête, et ne saute que chez lui."""
        k, f = m(), m()._formats(self.fmts)
        for n in CHANGED:
            old, t, _b, _n = self.quests[n]
            free = set(k.free_registers(old, self.fmts))
            ins = [i for i in self.z.quest216.disasm(bytes(t.code), t.labels, f, t.data) if i[0] >= len(old.code)]
            for _a, op, args in ins:
                regs, lk = k.OPS[op] if op not in (k.READ_SWITCH, k.GET_CLIENT_ID, k.GET_DIFFICULTY) else ((0,), None)
                for r in regs:
                    v = args[r] if isinstance(args[r], list) else [args[r]]
                    v = v + [w + 1 for w in v] if op == k.READ_SWITCH else v
                    v = [v[0] + i for i in range(4)] if op == 0xCD else v
                    self.assertLessEqual(set(v), free, (n, hex(op)))
                if lk is not None:
                    for lab in args[lk] if isinstance(args[lk], list) else [args[lk]]:
                        self.assertGreaterEqual(t.labels[lab], len(old.code), n)

    def test_deconnexion_pour_tous(self):
        """Phase 380 : « Disconnect VR link » vise le joueur local ; l'étage reste 0, et le numéro n'est lu nulle part ailleurs."""
        k, f, faites = m(), m()._formats(self.fmts), []
        for n in CHANGED:
            old, t, _b, _n = self.quests[n]
            ins = [i for i in self.z.quest216.disasm(bytes(t.code), t.labels, f, t.data) if i[0] >= len(old.code)]
            go = [i for i, x in enumerate(ins) if x[1] == k.GO_FLOOR]
            self.assertEqual([i - 1 for i in go], [i for i, x in enumerate(ins) if x[1] == k.GET_CLIENT_ID], n)
            for i in go:
                joueur, etage = ins[i][2]
                self.assertEqual([x[1:] for x in ins[i - 3:i]], [(k.LETI, [joueur, 0]), (k.LETI, [etage, 0]), (k.GET_CLIENT_ID, [joueur])])
                self.assertNotIn(ins[i][0], t.labels)      # personne ne saute entre les deux
            faites += [n] * bool(go)
        self.assertEqual(faites, [421, 422, 424, 425, 426, 427, 429, 430])

    def test_drapeaux(self):
        """Drapeaux posés : 0x191 à 0x1D6 seulement, libres sur Dreamcast (doc 315a)."""
        k, f, posed = m(), m()._formats(self.fmts), set()
        for n in CHANGED:
            old, t, _b, _n = self.quests[n]
            posed |= {a[0] for at, op, a in self.z.quest216.disasm(bytes(t.code), t.labels, f, t.data) if at >= len(old.code) and op == 0x13}
        self.assertTrue(posed)
        self.assertTrue(all(0x191 <= v <= 0x1D6 for v in posed), sorted(posed))

    def test_interrupteur(self):
        """Capsule à interrupteur : lit le bon, sort s'il n'est pas mis, sinon va au même code que sans interrupteur."""
        k, f = m(), m()._formats(self.fmts)
        old, t, blocks, new = self.quests[421]
        ins = {i[0]: i for i in self.z.quest216.disasm(bytes(t.code), t.labels, f, t.data)}
        order = sorted(ins)
        done = 0
        for x, y in zip(k.objects(blocks[(1, 1)]), k.objects(new[(1, 1)])):
            if x == y or params(x)[0] < 0:
                continue
            i = order.index(t.labels[params(y)[2]])
            a, b, c, d, e, g = (ins[order[i + j]] for j in range(6))
            self.assertEqual((a[1], a[2][1]), (k.LETI, params(x)[0]))
            self.assertEqual((b[1], b[2]), (k.READ_SWITCH, [a[2][0]]))
            self.assertEqual((c[1], c[2][:2]), (k.JMPI_EQ, [a[2][0] + 1, 0]))
            self.assertEqual(ins[t.labels[c[2][2]]][1], k.RET)
            self.assertEqual((d[1], d[2], e[1], e[2][:2], g[1]), (k.GET_DIFFICULTY, [a[2][0]], k.JMPI_EQ, [a[2][0], k.ULTIMATE], k.JMP))   # phase 466
            done += 1
        self.assertEqual(done, 2)

    def test_textes_ultimate(self):
        """Phase 466 : chaque entrée donne, en Ultimate, les textes du script _u du GC, et ceux du script normal sinon."""
        k, f, doubles = m(), m()._formats(self.fmts), []
        texts = lambda ins: {bytes(a) for _p, op, args in ins for a in args if isinstance(a, bytes)}  # noqa: E731
        for n in CHANGED:
            old, t, blocks, new = self.quests[n]
            ins = self.z.quest216.disasm(bytes(t.code), t.labels, f, t.data)
            at = {i[0]: j for j, i in enumerate(ins)}

            def walk(lab, ultimate):
                todo, seen = [at[t.labels[lab]]], set()
                while todo:
                    j = todo.pop()
                    if j in seen:
                        continue
                    seen.add(j)
                    _a, op, args = ins[j]
                    if op == k.JMPI_EQ and ins[j - 1][1] == k.GET_DIFFICULTY:
                        todo.append(at[t.labels[args[2]]] if ultimate else j + 1)
                        continue
                    lk = None if op in (k.READ_SWITCH, k.GET_CLIENT_ID, k.GET_DIFFICULTY) else k.OPS[op][1]
                    if lk is not None:
                        todo += [at[t.labels[v]] for v in (args[lk] if isinstance(args[lk], list) else [args[lk]])]
                    if op not in (k.RET, k.JMP):
                        todo.append(j + 1)
                return texts(ins[j] for j in seen)
            differ = False
            for (_kind, floor), b in blocks.items():
                if floor not in self.floors[n] or _kind != 1:
                    continue
                for x, y in zip(k.objects(b), k.objects(new[_kind, floor])):
                    if x == y or not k.target(x):
                        continue
                    lab = params(y)[2] if struct.unpack_from("<H", y)[0] == k.CAPSULE else params(y)[0]
                    if not lab:
                        continue
                    got = [walk(lab, u) for u in (False, True)]
                    want = []
                    for name in ("ruin", "space", "jungle", "seabed"):
                        zs = self.zones.get(name), self.zones.get(name + "_u")
                        if zs[0] and k._defined(zs[0].labels, k.target(x)[0]):
                            want.append([texts(z.ins[i] for i in z.reach([k.target(x)[0]])[1]) for z in zs])
                    self.assertIn(got, want, (n, floor, lab))
                    differ |= got[0] != got[1]
            doubles += [n] * differ
        self.assertEqual(doubles, [421, 422, 424, 425, 426, 427, 429, 430])

    def test_refus(self):
        """Opcode hors liste ou étiquette absente : refus, jamais de code à moitié copié."""
        z = next(iter(self.zones.values()))
        with self.assertRaises(SystemExit):
            z.reach([len(z.labels) + 5])
        fake = types.SimpleNamespace(name="x", labels=[NONE, 0], ins=[(0, 0xF80D, [5]), (3, 1, [])], at={0: 0, 3: 1})
        with self.assertRaises(SystemExit):
            m().Zone.reach(fake, [1])


if __name__ == "__main__":
    unittest.main()
