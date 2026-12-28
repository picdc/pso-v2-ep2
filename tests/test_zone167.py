"""Phase 167, Jungle Est et Côte : deuxième quête, entrée de menu, ressources selon la carte, bois flotté, réglages."""
import functools
import struct
import unittest
from unittest import mock

from common import BASE, exe, tool
from test_code_machine import USER, Machine, Script, extension, needs_build, needs_qemu
import test_zone164

MALLOC, LOAD, FREE = 0x8C011ECC, 0x8C03D954, 0x8C03DF84        # syMalloc, TBinModel_load_bml, TBinModel_release


class Zones(unittest.TestCase):
    run_label = test_zone164.Parcours.run_label

    @classmethod
    def setUpClass(cls):
        cls.z = tool("zone167")
        z4 = cls.z.zone164
        cls.z144 = z4.zone144
        cls.z144.OPS.update(z4.OPS)
        cls.rom = bytes(0x10000) + exe()
        cls.routes = cls.z.EAST + cls.z.COAST
        cls.before = z4.ROUTES
        with cls.z.Second(), mock.patch.object(z4, "guide", cls.z.zone166.guide):
            cls.code, cls.table = z4.script([(100 * k, -5, 7) for k in range(6)])
        cls.labels = {i: v for i, (v,) in enumerate(struct.iter_unpack("<I", cls.table)) if v != 0xFFFFFFFF}

    def floor(self, picks, rand=0):
        out, _regs = self.run_label(110, picks, rand)
        return next((v for n, v in out if n == "étage"), None)

    def test_menu_du_garde(self):
        k = 0
        for area, (_name, n) in enumerate(self.z.AREAS):
            self.choices = n
            for j in range(n):
                self.assertEqual(self.floor([area, j]), self.routes[k][0])
                self.assertEqual(self.floor([area, n], j), self.routes[k][0])
                k += 1
            self.assertIsNone(self.floor([area, n + 1]))
        self.assertEqual(k, 6)
        self.assertIsNone(self.floor([2]))

    def test_reglages_rendus(self):
        """Second() ne laisse rien derrière lui, même après une erreur."""
        z4, z6 = self.z.zone164, self.z.zone166
        self.assertIs(z4.ROUTES, self.before)
        with self.assertRaises(ValueError):
            with self.z.Second():
                self.assertEqual(len(z4.ROUTES), 6)
                raise ValueError
        self.assertIs(z4.ROUTES, self.before)
        self.assertEqual(len(z6.AREAS), 3)

    def test_etages_et_variantes(self):
        floors = [r[0] for r in self.routes]
        self.assertEqual(len(set(floors)), 6)
        self.assertFalse(set(floors) & {0, 11, 12, 13, 14, 15})
        first = len(self.z.zone166.LIGHTS)
        self.assertEqual({r[1] for r in self.routes}, {first, first + 1})
        self.assertEqual(len(self.z.zone166.MAPS) + len(self.z.MAPS) + 1, first + len(self.z.LIGHTS))

    def test_entree_de_menu(self):
        q, first = self.z.QUEST, self.z.zone154.QUEST.name

        def entry(name, tag):
            return bytes([tag]) * 0x1C0 + name.encode().ljust(0x10, b"\0") + struct.pack("<hhI", 3, 4, tag)
        names = ["quest1", first, "quest0"]
        from convert import rel
        body = b"".join(entry(n, i + 1) for i, n in enumerate(names))
        src = rel.build(body + struct.pack("<2I", 0, 3), [len(body)], len(body), False)
        out, k = self.z.append_menu(src, q)
        root, rl = rel.read_relocs(out, False)
        self.assertEqual((k, root, list(rl)), (2, 4 * 0x1D8, [4 * 0x1D8]))
        self.assertEqual(struct.unpack_from("<2I", out, root), (0, 4))
        self.assertEqual(out[:2 * 0x1D8], body[:2 * 0x1D8])
        self.assertEqual(out[3 * 0x1D8:root], body[2 * 0x1D8:])                     # « Download Quest » reste la dernière
        new = out[2 * 0x1D8:3 * 0x1D8]
        self.assertEqual(new[0x1C0:0x1D0].rstrip(b"\0"), q.name.encode())
        self.assertEqual(struct.unpack_from("<hhI", new, 0x1D0), (-1, -1, 0))       # toujours proposée
        with self.assertRaises(SystemExit):
            self.z.append_menu(rel.build(body[:0x1D8] + struct.pack("<2I", 0, 1), [0x1D8], 0x1D8, False), q)

    def test_sons(self):
        ids = self.z.enemy167b.se_ids()
        self.assertEqual(self.z.MERI_BANK, 4)
        self.assertLessEqual(self.z.MERI_FIRST + len(ids) - 1, 0x7F)                # sdShotPlay ignore le reste

    def test_reglages_par_defaut(self):
        z = self.z.zone154
        self.assertEqual((z.EXTRA_MAPS, z.LIGHT_ZONES), ([], []))
        self.assertNotIn(0xD6, z.TYPES)


@functools.lru_cache(None)
def built():
    e = extension("zone167")
    img = bytearray(e["exe"])
    for a, v in e["hooks"]:
        struct.pack_into("<I", img, a - BASE, v)
    return bytes(img), {e["base"]: e["payload"] + bytes(e["bss"])}, {k.lstrip("_"): v for k, v in e["sym"].items()}


@needs_qemu
@needs_build
class Ressources(unittest.TestCase):
    """Chaque ennemi n'est chargé que sur sa carte, et libéré si et seulement s'il a été chargé."""
    PAIRS = ("gibbles", "mericarol", "coast")

    def counts(self, variant, after=None, model=True, quest=0, floor=0, types=()):
        img, seg, sym = built()
        m, entry, calls = USER, USER + 0xA00, sym["ext167_test_calls"]
        s = Script().w32(m + 0x42C, entry).w32(sym["ext167_test_variant"], variant)
        for k in range(6):
            s.w32(calls + 4 * k, 0)
        for k in range(3):
            s.w32(entry + 16 * k + 8, 0x8C200000 if model else 0)
        s.w32(0x8C527F44, quest).w32(0x8C45C904, floor).w32(0x8C47F754, m + 0x1000)   # phase 381 : placements, un par étage
        for f in range(18):
            s.w32(0x8C47F7A0 + 4 * f, 1).w32(m + 0x1000 + 0x48 * f, types[f] if f < len(types) else 0xD5)
        for what in ("load", "release"):
            for n in self.PAIRS:
                s.call(sym[f"ext167_{n}_{what}_assets"], keep=False)
            s.dump(calls, 24)
            if what == "load" and after is not None:
                s.w32(sym["ext167_test_variant"], after)                            # la carte change avant la libération
        out = Machine(img, {MALLOC: (m, False), LOAD: (0, False), FREE: (0, False)}, seg).run(s)
        return [list(struct.unpack("<6i", x)) for x in out]

    def test_par_carte(self):
        want = {0: [1, 0, 0], 1: [1, 0, 0], 2: [0, 0, 0], 3: [0, 0, 0], 4: [0, 0, 1], 5: [0, 1, 0]}
        for v, w in want.items():
            self.assertEqual(self.counts(v), [w + [0] * 3, w + w], v)

    def test_carte_changee(self):
        self.assertEqual(self.counts(4, 0), [[0, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 1]])
        self.assertEqual(self.counts(0, 5), [[1, 0, 0, 0, 0, 0], [1, 0, 0, 1, 0, 0]])

    def test_quete(self):
        """Phase 381 : en quête, une espèce placée à l'étage est chargée sur toute carte ; ni ailleurs, ni en jeu libre."""
        t = (0xD8, 0xD6, 0xDA, 0xD5)
        for floor, w in enumerate(([1, 0, 0], [0, 0, 1], [0, 1, 0], [0, 0, 0])):
            self.assertEqual(self.counts(3, quest=2, floor=floor, types=t), [w + [0] * 3, w + w], floor)
            self.assertEqual(self.counts(3, quest=3, floor=floor, types=t), [[0] * 6] * 2, floor)
        self.assertEqual(self.counts(5, quest=2, floor=2, types=t)[1], [0, 1, 0, 0, 1, 0])    # Côte : une seule fois
        self.assertEqual(self.counts(3, quest=2, floor=18, types=t), [[0] * 6] * 2)

    def test_bois_sans_modele(self):
        """Sans modèle (autre carte, ou fichier illisible), la fabrique ne crée rien."""
        img, seg, sym = built()
        self.assertEqual(Machine(img, {}, seg).run(Script().call(sym["ext167_wood_create"], USER)), [0])
        self.assertEqual(self.counts(5, model=False)[1], [0, 1, 0, 0, 1, 0])


if __name__ == "__main__":
    unittest.main()
