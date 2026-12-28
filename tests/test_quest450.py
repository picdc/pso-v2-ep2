"""Phase 450 (docs/dc/590) : outil d'inventaire des quêtes GC en ligne. Données inventées, aucun fichier de quête."""
import pathlib
import struct
import tempfile
import unittest

from common import tool


def k():
    return tool("quest450")


class Noms(unittest.TestCase):
    def test_noms_newserv(self):
        s = k().stem
        self.assertEqual(s("q494-gc-e.bin"), ("q494", "gc", "e"))
        self.assertEqual(s("q058-gc-e.bin.txt"), ("q058", "gc", "e"))
        self.assertEqual(s("b88001-gcn.dat"), ("b88001", "gcn", None))
        self.assertEqual(s("q9223-dc-e.bind"), ("q9223", "dc", "e"))
        self.assertEqual(s("q073.json"), ("q073", None, None))
        self.assertIsNone(s("readme.txt"))

    def test_liste(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            for p in ("vr/q1-gc-e.bin", "vr/q1-gc.dat", "vr/q1-dc-e.bin", "vr/q1.json", "vr/q2-dc-e.bin",
                      "hidden/q3-gc-e.bin", "offline-quests/q4-gc-e.bin"):
                (d / p).parent.mkdir(exist_ok=True)
                (d / p).write_bytes(b"")
            got = k().listing(d)
            self.assertEqual(list(got), [("vr", "q1")])
            e = got[("vr", "q1")]
            self.assertEqual((sorted(e["gc"]), sorted(e["dc"]), e["gc_dat"].name, e["json"].name),
                             (["e"], ["e"], "q1-gc.dat", "q1.json"))


class Opcodes(unittest.TestCase):
    TEXT = (".episode Episode2\n\nlabel0001:\n"
            "  0000  090B05000000      leti                            r11, 0x00000005\n"
            "  0006  F8EE              call_image_data                 ...\n"
            "  0008  F946...           sin                             r1, r2\n"
            "  000C  F810              ba_initial_floor                ... 0x0\n"
            "  // commentaire\n")

    def test_releve(self):
        self.assertEqual(k().opcodes(self.TEXT), {0x09: "leti", 0xF8EE: "call_image_data", 0xF946: "sin",
                                                  0xF810: "ba_initial_floor"})
        self.assertEqual(k().episode(self.TEXT), "2")

    def test_classement(self):
        """Hors du traducteur ; absents du DC : F9xx toujours, F8xx si la table de l'image n'a pas l'entrée."""
        fmts = {0x09: ("BL", 0), 0x110: ("L", 0)}
        ops = {**k().opcodes(self.TEXT), 0xF8C0: "gba", 0xF93C: "wrap_item_with_color"}      # phase 446 : F8EE et F946 sont traduits
        hors, absent = k().classify(ops, fmts)
        self.assertEqual(hors, ["F810 ba_initial_floor", "F8C0 gba", "F93C wrap_item_with_color"])
        self.assertEqual(absent, ["F8C0 gba", "F93C wrap_item_with_color"])


class Zones(unittest.TestCase):
    def test_zones_ep1_rendues(self):
        q = k().quest216
        avant = dict(q.GC_AREAS)
        with k().ep1_areas():
            self.assertEqual(q.GC_AREAS[(0x02, 1)], (0x02, 1))
            self.assertEqual(q.GC_AREAS[(0x13, 0)], avant[(0x13, 0)])
        self.assertEqual(q.GC_AREAS, avant)


class Placements(unittest.TestCase):
    def test_capsules(self):
        rec = lambda t: struct.pack("<H", t) + bytes(0x42)                         # noqa: E731
        blocks = [(1, 2, rec(0x229) + rec(0x8B) + rec(0x229)), (2, 2, struct.pack("<H", 0x229) + bytes(0x46))]
        self.assertEqual(k().capsules(blocks), 2)

    def test_classes_absentes(self):
        """Tables par zone : la zone de l'étage vient des désignations, sinon zone = étage."""
        base = 0x8C000000
        rom = bytearray(0x400000)
        o, e = k().OBJ_ROOT - base, k().ENE_ROOT - base
        for root, start in ((o, 0x100000), (e, 0x200000)):
            for z in range(18):
                struct.pack_into("<I", rom, root + 4 * z, base + start + 0x100 * z)
                struct.pack_into("<H", rom, start + 0x100 * z, 0x40 + z)        # zone z : une seule classe, 0x40 + z
        obj = lambda t: struct.pack("<H", t) + bytes(0x42)                         # noqa: E731
        blocks = [(1, 1, obj(0x43) + obj(0x41))]
        self.assertEqual(k().missing_classes(blocks, bytes(rom), {1: 3}), {(1, 1, 0x41)})
        self.assertEqual(k().missing_classes(blocks, bytes(rom), {}), {(1, 1, 0x43)})


if __name__ == "__main__":
    unittest.main()
