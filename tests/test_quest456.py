"""Phase 456 (docs/dc/596) : quêtes D du lot 5, règles du traducteur ajoutées par les outils seuls. Scripts inventés, aucun fichier de
quête ; les formats DC viennent de l'image construite (sautés sans elle)."""
import functools
import struct
import unittest

from common import DECOMP, tool

ROM = DECOMP / "build" / "baserom.bin"


@functools.lru_cache(None)
def Q():
    return tool("quest216")


@functools.lru_cache(None)
def fmts():
    return tool("zone144").op_formats(ROM.read_bytes())


def gc_bin(code, labels, number=1):
    """.bin GC non comprimé : en-tête 0x1D4, code, étiquettes."""
    h = struct.pack("<4I", 0x1D4, 0x1D4 + len(code), 0x1D4 + len(code) + 4 * len(labels), 0xFFFFFFFF)
    h += bytes([1, 0]) + struct.pack("<H", number) + b"essai".ljust(0x20, b"\0") + bytes(0x80 + 0x120)
    return h + bytes(code) + b"".join(struct.pack("<I", o) for o in labels)


def leti(r, v):
    return bytes([0x09, r]) + struct.pack("<I", v)


def dc_ops(t):
    full = dict(fmts())
    for op, (_n, f, _h, _d) in Q().NEW_OPS.items():
        full.setdefault(Q().dc_index(op), (f, None))
    return [(op, a) for _at, op, a in Q().disasm(bytes(t.code), t.labels, full, t.data)]


@unittest.skipUnless(ROM.exists(), "image absente")
class Registres(unittest.TestCase):
    def traduire(self, code, labels=(0,), name=None, number=1):
        g = Q().gc_quest(gc_bin(code, list(labels), number), name)
        t = Q().translate(g, fmts())
        Q().check(bytes(t.code), t.labels, fmts(), t.data)
        return t

    def test_interrupteur_registre(self):
        """F82B : étage et interrupteur dans des registres posés par l'appelant -> EC (r interrupteur, r+1 étage, r+2 = 1)."""
        t = self.traduire(bytes([0x48, 1, 0x48, 2, 0xF8, 0x2B, 0x48, 1, 0x48, 2, 0xF8, 0x2C, 0x01]))
        ops = dc_ops(t)
        ec = [a for op, a in ops if op == 0xEC]
        self.assertEqual(len(ec), 2)
        r = ec[0][0]
        self.assertIn((0x08, [r, 2]), ops)
        self.assertIn((0x08, [r + 1, 1]), ops)
        self.assertIn((0x09, [r + 2, 1]), ops)
        self.assertIn((0x09, [r + 2, 0]), ops)
        self.assertNotIn(0xF82B, [op for op, _a in ops])

    def test_interrupteur_connu(self):
        """Valeurs connues dans le bloc : F82B garde ses arguments en ligne, comme avant."""
        t = self.traduire(leti(1, 3) + leti(2, 40) + bytes([0x48, 1, 0x48, 2, 0xF8, 0x2B, 0x01]))
        self.assertIn((0xF82B, [3, 40]), dc_ops(t))

    def test_appel_registre(self):
        """disable_movement1 r250 (registre de l'appelant) -> F8D8 call1 0x72, r250."""
        t = self.traduire(bytes([0x48, 250, 0x72, 0x01]))
        self.assertIn((0xF8D8, [0x72, 250]), dc_ops(t))

    def test_eventflag2(self):
        """E8 : le DC lit la valeur dans un registre ; arg_pushr r -> E8 drapeau, r."""
        t = self.traduire(bytes([0x49]) + struct.pack("<I", 2) + bytes([0x48, 101, 0xE8, 0x01]))
        self.assertIn((0xE8, [2, 101]), dc_ops(t))

    def test_opcodes_communs(self):
        """E7, F855, F856, F873 : même opcode ; F8EF (rien au GC) retiré."""
        t = self.traduire(bytes([0xE7, 5, 0xF8, 0x55, 0xF8, 0x56, 0xF8, 0x73, 6, 0xF8, 0xEF, 0x01]))
        ops = [op for op, _a in dc_ops(t)]
        self.assertEqual(ops[:4], [0xE7, 0xF855, 0xF856, 0xF873])
        self.assertNotIn(0xF8EF, ops)

    def test_etiquette_vide(self):
        """Saut, fil vers une étiquette vide : un ret ajouté en fin de script, que l'étiquette vise."""
        code = bytes([0x2D, 253]) + struct.pack("<IH", 1, 2) + bytes([0xB1]) + struct.pack("<H", 2) + bytes([0x01])
        t = self.traduire(code, (0, 0xFFFFFFFF, 0xFFFFFFFF))
        self.assertNotEqual(t.labels[2], 0xFFFFFFFF)
        self.assertEqual(t.labels[1], 0xFFFFFFFF)                    # non visée : laissée vide
        self.assertEqual(t.code[t.labels[2]], 0x01)

    def test_donnee_orpheline(self):
        """Dernier bloc, flottants de taille courante, étiquette nommée par aucun argument : recopié (forme de q234). Nommé
        (thread_stg), ou sans forme de flottants : toujours refusé."""
        junk = bytes([0x4B, 0xCC, 0x7C, 0x41, 0x60, 0x32, 0xB3, 0x3D, 0, 0])
        with self.assertRaises(Q().Refus):
            self.traduire(bytes([0x01, 0x49, 1, 0, 0, 0, 0xF9, 0x36, 1, 1, 1]), (0, 1))
        t = self.traduire(bytes([0x01]) + junk, (0, 1))
        self.assertEqual(bytes(t.code)[t.labels[1]:t.labels[1] + len(junk)], junk)
        with self.assertRaises(Q().Refus):
            self.traduire(bytes([0xB1, 1, 0, 0x01]) + junk, (0, 4))

    def test_zones_ep1(self):
        """map_designate_ex en zone de l'épisode 1 : même zone, même variante au DC."""
        code = leti(10, 3) + leti(11, 4) + leti(12, 0) + leti(13, 2) + leti(14, 0) + bytes([0xF8, 0x0D, 10, 0x01])
        t = self.traduire(code)
        self.assertIn((3, 4, 2), tool("quest450").designations(t, fmts()))


class Cles(unittest.TestCase):
    def test_cle_par_fichier(self):
        """q210 et q219 portent le numéro 459 de q204 : clé du fichier ; les autres gardent le numéro."""
        b = gc_bin(bytes([0x01]), [0], Q().Q204)
        self.assertEqual(Q().gc_quest(b).key, Q().Q204)
        self.assertEqual(Q().gc_quest(b, "q204").key, Q().Q204)
        self.assertEqual(Q().gc_quest(b, "q219").key, "q219")
        self.assertEqual(Q().gc_quest(b, "q210").key, "q210")
        self.assertEqual(Q().gc_quest(gc_bin(bytes([0x01]), [0], 7), "q219").key, 7)

    def test_q219_regles(self):
        c = tool("quest417")
        q, z = c.quest216, tool("zone154")
        saved = (dict(q.RETOUCHES), set(q.COUNTERS), set(q.FORCE_323), set(q.SHOPS), list(z.INCLUDES))
        try:
            c.configure(z)
            self.assertIn("q219", q.RETOUCHES)
            self.assertTrue({"q219"} <= q.COUNTERS & q.FORCE_323 & q.SHOPS)
            self.assertNotIn("q210", q.RETOUCHES)
        finally:
            q.RETOUCHES.clear()
            q.RETOUCHES.update(saved[0])
            for s, v in zip((q.COUNTERS, q.FORCE_323, q.SHOPS), saved[1:4]):
                s.clear()
                s.update(v)
            z.INCLUDES[:] = saved[4]


class Servies(unittest.TestCase):
    def test_lot5(self):
        k = tool("quest452")
        self.assertEqual(sorted(k.LOT5), [73, 82, 125, 141, 147, 219, 220, 237, 295])
        self.assertEqual(k.served_dir(82), "retrieval")
        self.assertEqual(k.served_dir(73), "events")
        self.assertEqual((k.LIST[295][1], k.LIST[219][1]), (k.SOURCE_GC2, k.SOURCE_GC2))
        self.assertEqual(k.LANGS[219], "e")


if __name__ == "__main__":
    unittest.main()
