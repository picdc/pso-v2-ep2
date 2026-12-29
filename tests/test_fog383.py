"""Phase 383 (docs/dc/620-brouillards-ep2.md) : zones de brouillard de la Jungle Est, de la Tour et des Fonds marins."""
import re
import struct
import unittest

from common import REPO, tool


def gc_table(**over):
    out = bytearray()
    for n in range(128):
        color, end, start = over.get(f"e{n}", (0, 4000.0, 100.0))
        out += struct.pack(">2I3f", 1, color, end, start, 0.01) + bytes(44)
    return bytes(out)


EMPTY = struct.pack("<2I2f", 1, 0, 4000.0, 0.01) + bytes(48)


class Table(unittest.TestCase):
    def setUp(self):
        self.f = tool("fog383")

    def density(self, e, table_index):
        """La table que fog_build_density_table (8C122890) tire de l'entrée, à un indice."""
        n, = struct.unpack_from("<I", e, 0x14)
        k = list(zip(e[0x38:0x38 + n], struct.unpack_from(f"<{n}f", e, 0x18)))
        for (a, x), (b, y) in zip(k, k[1:]):
            if a <= table_index <= b:
                return x + (y - x) * (table_index - a) / (b - a)
        self.fail(table_index)

    def test_droite_du_gc(self):
        """À toute profondeur, la densité du DC suit la droite du GC à 0,011 près ; pleine à la fin."""
        for start, end in ((-100.0, 300.0), (0.0, 400.0), (-6000.0, 3600.0), (100.0, 4000.0), (-50.0, 700.0)):
            e = self.f.entry(struct.pack(">2I3f", 1, 0x152935, end, start, 0.01) + bytes(44))
            self.assertEqual(struct.unpack_from("<2I2f", e)[:3], (1, 0x152935, end))
            self.assertEqual(e[0x38:0x40], bytes(sorted(e[0x38:0x40])))
            for j in range(128):
                want = min(1.0, max(0.0, (self.f.depth(j, end) - start) / (end - start)))
                self.assertLess(abs(self.density(e, j) - want), 0.011, (start, end, j))
            self.assertAlmostEqual(self.density(e, 127), 1.0)

    def test_places(self):
        """Seules nos places changent ; une place déjà remplie arrête la construction."""
        dc = EMPTY * 64
        out = self.f.table(dc, gc_table(e69=(0x152935, 300.0, -100.0)))
        self.assertEqual({i // 64 for i in range(len(dc)) if dc[i] != out[i]}, set(self.f.PLACES.values()))
        taken = bytearray(dc)
        taken[53 * 64 + 4] = 1
        with self.assertRaises(SystemExit):
            self.f.table(bytes(taken), gc_table())
        with self.assertRaises(SystemExit):
            self.f.table(dc[:-64], gc_table())

    def test_places_libres(self):
        """Ni celle de ext/zone354, ni celles que le code du jeu nomme (0 à 17 par zone, 10, 11, 62, 63), ni celles de nos règles."""
        src = (REPO / "ext/zone354/coupe354.cpp").read_text(encoding="utf-8")
        used = {int(x) for x in re.findall(r"#define (?:SLOT|NO_FOG) (\d+)", src)} | set(range(18)) | {62, 63}
        used |= set(tool("zone199").FOG_DC.values()) | set(tool("zone184").FOG_DARK.values())
        self.assertFalse(used & set(self.f.PLACES.values()))

    def test_plein_avant_la_coupe(self):
        """Jungle Est : le décor est coupé à 520 ; le brouillard 69 du GC est plein avant (300)."""
        p = REPO / "disc/extract/files" / self.f.SOURCE
        if not p.is_file():
            self.skipTest("fichiers du disque GC absents")
        end = round(struct.unpack_from(">f", p.read_bytes(), 69 * 64 + 8)[0])
        self.assertEqual(end, 300)
        self.assertLess(end, tool("zone249").zone154.zone152.VIEW_MAX["map_jungle03"])

    def test_ultimate_comme_normal(self):
        """Épisode 2 : le GC garde la table normale en Ultimate. Les deux tables du DC reçoivent donc les mêmes entrées."""
        self.assertEqual((self.f.FILES, self.f.SOURCE), (("FOGENTRY.DAT", "FOGENTRY_A.DAT"), "fogentry.dat"))


class Objets(unittest.TestCase):
    def rec(self, n):
        b = bytearray(0x44)
        struct.pack_into("<H", b, 0, 7)
        struct.pack_into("<i", b, 0x34, n)
        return bytes(b)

    def test_tri(self):
        """69 à la Jungle Est, 76 78 79 à la Tour, 101 à 107 aux Fonds marins ; les autres entrées et les autres cartes sont retirées."""
        z = tool("zone307")
        data = b"".join(self.rec(n) for n in (68, 69, 82, 69))
        out, gone = z.keep("map_jungle03_00", data)
        self.assertEqual([struct.unpack_from("<i", out, i + 0x34)[0] for i in range(0, len(out), 0x44)], [53, 53])
        self.assertEqual(dict(gone), {7: 2})
        self.assertEqual(z.keep("map_jungle07_00", b"".join(self.rec(n) for n in (79, 78, 76)))[1], {})
        for name, ns in (("map_seabed01_02", (101, 102, 103)), ("map_seabed02_00", (105, 106, 107))):
            self.assertEqual(z.keep(name, b"".join(self.rec(n) for n in ns))[1], {})
        for name, n in (("map_seabed01_00", 104), ("map_jungle02_00", 71), ("map_jungle04_00", 69)):
            self.assertEqual(z.keep(name, self.rec(n))[0], b"")


if __name__ == "__main__":
    unittest.main()
