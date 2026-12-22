"""Phase 314 (docs/dc/434-q494-image.md) : q494 dans l'image ; départs pris au jeu libre, objets gardés ou retirés, la Tour
(étage 0x11) comme destination ; règles valables le temps d'une quête seulement."""
import re
import struct
import unittest

from common import REPO, tool


def rec(t, kind=0, x=0.0):
    b = bytearray(0x44)
    struct.pack_into("<H", b, 0, t)
    struct.pack_into("<f", b, 0x10, x)
    struct.pack_into("<i", b, 0x34, kind)
    return bytes(b)


class Q494(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.q = tool("quest320")

    def test_listes(self):
        q = self.q
        self.assertEqual(q.ORDER, [216, 239, 494])                          # phase 315 : ext197 en quête (doc 435)
        self.assertEqual(q.PENDING, [])
        self.assertEqual(q.KEEP_314, [0x00DE, 0x020F])
        self.assertEqual(set(q.SKIP_314), {0x0225, 0x0226})
        self.assertEqual(q.KEEP, q.KEEP_313 + q.KEEP_314)
        self.assertEqual(q.LIST[494][2][17], 17)
        self.assertEqual(q.TOWER[0], 0x11)

    def test_patched_restaure(self):
        q = self.q
        z190, z217, z152, z182 = q.zone190, q.zone217, q.zone152, q.zone182
        before = (z190.READY, z190.rules, dict(z217.SKIPPED), dict(z152.OBJECTS), dict(z182.RULES))
        self.assertNotIn(0x11, z190.READY)
        with q.patched():
            self.assertIn(0x11, z190.READY)
            self.assertEqual(set(q.SKIP_314) - set(z217.SKIPPED), set())
            with z217.Rules([0xFFFFFFFF] * 300):
                self.assertEqual(z182.RULES[0x00DE], (0x00DE, "keep"))       # Vaisseau
                self.assertEqual(z152.OBJECTS[0x020F], (0x020F, "keep"))     # CCA (règles de la jungle)
                tw = z190.rules(0x11)
                for t in q.zone184.KEPT:
                    self.assertIn(t, tw)
                for t in (q.zone216.QUEST_COL_A, z217.CAPSULE, z217.COMPUTER):
                    self.assertIn(t, tw)
                self.assertEqual(tw[0x0201][0], 0x0002)
                x = bytearray(rec(0x0201))
                struct.pack_into("<i", x, 0x34, 0x11)                       # Fonds marins -> Tour : admis
                z190.rules(10)[0x0201][1](x)
                self.assertEqual(struct.unpack_from("<i", x, 0x34)[0], 0x11)
        after = (z190.READY, z190.rules, dict(z217.SKIPPED), dict(z152.OBJECTS), dict(z182.RULES))
        self.assertEqual(before, after)
        x = bytearray(rec(0x0201))
        struct.pack_into("<i", x, 0x34, 0x11)
        with self.assertRaises(SystemExit):                                   # hors quête : refusé, comme avant
            z190.rules(10)[0x0201][1](x)

    def test_departs(self):
        q, old = self.q, self.q.free_starts
        free = [rec(0, 0, 1.0), rec(0, 0, 2.0)]
        try:
            q.free_starts = lambda var, S: ("libre", free)
            blocks = {(1, 0): rec(0), (1, 2): rec(0x22), (1, 3): rec(0x22) + rec(0, 0, 9.0), (1, 5): rec(0, 1)}
            said = []
            out = q.with_starts(494, blocks, {0: 1, 2: 11, 3: 14, 5: 3}, {}, said.append)
        finally:
            q.free_starts = old
        self.assertEqual(out[(1, 0)], blocks[(1, 0)])                       # Labo : jamais touché
        self.assertEqual(out[(1, 2)], rec(0x22) + b"".join(free))           # sans départ : ceux du jeu libre
        self.assertEqual(out[(1, 3)], blocks[(1, 3)])                       # départ du GC : gardé seul
        self.assertEqual(out[(1, 5)], rec(0, 1) + b"".join(free))           # retour seul (genre 1) : départs ajoutés
        self.assertEqual(len(said), 2)
        self.assertEqual(blocks[(1, 2)], rec(0x22))                         # source inchangée

    def test_jeu_libre_des_variantes(self):
        """Chaque variante de q494 sans départ a un jeu libre (Temple, Vaisseau, jungles)."""
        q = self.q
        where = {v0 + m for f, (v0, maps) in {**q.zone190.MAPS, **q.zone219.zone199.FLOORS}.items() for m in range(len(maps))}
        for f, v in q.LIST[494][2].items():
            if f in (2, 3, 5, 6, 7, 8, 9):
                self.assertIn(v, where, f)


class Scie(unittest.TestCase):
    """0x20F hors de la Tour (CCA de q494) : sans la table de méthodes, la console redémarrait (Flycast, doc 434 §3)."""

    def test_table_remplie_a_la_creation(self):
        s = (REPO / "ext" / "zone184" / "zone184.cpp").read_text(encoding="utf-8")
        body = s[s.index("void *ext184_saw_create(void *rec) {"):]
        body = body[:body.index("\n}\n")]
        self.assertTrue(re.search(r"if \(saw_vt\[2 \+ 1\] == 0\)[^\n]*\n\s+saw_load\(\);", body))
        self.assertLess(body.index("saw_load();"), body.index("e->vt = saw_vt;"))


if __name__ == "__main__":
    unittest.main()
