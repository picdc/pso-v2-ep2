"""Phase 307 (docs/dc/427-decors.md) : décors d.dat des cartes de l'épisode 2."""
import struct
import unittest

from common import tool
from test_code_machine import LOG, RELINK, USER, Machine, Script, extension, log_entries, needs_build

FILE_SIZE, LOAD_FILE, NEW, LOAD_SETS = 0x8C105118, 0x8C1050C8, 0x8C18E3B4, 0x8C09D8D8
TABLE = 0x8C47F860
SETS, COUNT = 0x8C47F840, 0x8C47F844


def rec(t, x=0.0, flags=0, tail=0):
    b = bytearray(0x44)
    struct.pack_into("<HH", b, 0, t, flags)
    struct.pack_into("<f", b, 0x28, x)
    struct.pack_into("<I", b, 0x40, tail)
    return bytes(b)


class Tri(unittest.TestCase):
    def test_classes(self):
        z = tool("zone307")
        data = b"".join([rec(0x01, 92.0, 2, 0x80123456), rec(0x01, 548.0), rec(0x04), rec(0x06), rec(0x07), rec(0x220), rec(0x213)])
        out, gone = z.keep("map_jungle04_00", data)
        self.assertEqual([struct.unpack_from("<H", out, i)[0] for i in range(0, len(out), 0x44)], [0x01, 0x04])
        self.assertEqual(out[:0x44], rec(0x01, 92.0))                       # état et pointeur du fichier effacés
        self.assertEqual(dict(gone), {0x01: 1, 0x06: 1, 0x07: 1, 0x220: 1, 0x213: 1})
        self.assertIn(0x06, z.allowed("map_ruins01_00"))
        self.assertIn(0x213, z.allowed("map_jungle05"))

    def test_modele_charge(self):
        """Le bois flotté n'a son modèle qu'à la Côte et à la Côte de nuit (ext/zone167)."""
        z = tool("zone307")
        self.assertEqual([m for m in ("map_jungle01", "map_jungle02", "map_jungle03", "map_jungle04_00", "map_jungle05", "map_jungle06",
                                      "map_jungle07") if 0x213 in z.allowed(m)], ["map_jungle05", "map_jungle06"])

    def test_taille(self):
        with self.assertRaises(SystemExit):
            tool("zone307").keep("map_x", bytes(0x45))


@needs_build
class Charge(unittest.TestCase):
    def run_(self, area, variant, size):
        ex = extension("zone307")
        sym = {k.lstrip("_"): v for k, v in ex["sym"].items()}
        m = Machine(ex["exe"], {FILE_SIZE: (size, False), LOAD_FILE: (0, False)}, {ex["base"]: ex["payload"] + bytes(ex["bss"])})
        s = Script().w32(SETS, 0).w32(COUNT, 0)
        return m.run(s.call(sym["ext307_load"], variant).dump(COUNT, 4))

    def test_noms(self):
        """Variante sans décor, hors de la table ou sans fichier : rien n'est chargé."""
        for variant, size in ((1, 0x440), (3, 0x440), (0xFFFFFFFF, 0x440), (0, 0xFFFFFFFF), (0, 0x43)):
            self.assertEqual(tuple(self.run_(0x12, variant, size)), (0, 0), (variant, size))

    def test_charge(self):
        """Un nom : taille lue, place prise dans le tas, fichier lu à cette place."""
        ex = extension("zone307")
        sym = {k.lstrip("_"): v for k, v in ex["sym"].items()}
        m = Machine(ex["exe"], {FILE_SIZE: (0x44 * 5, False), LOAD_FILE: (0, False), NEW: (0x8CE00000, False)},
                    {ex["base"]: ex["payload"] + bytes(ex["bss"])})
        s = Script().w32(SETS, 0).w32(COUNT, 0).call(sym["ext307_sets_load"], 0x12, 2, 0).dump(SETS, 8).dump(LOG, 256)
        rend, etat, journal = m.run(s)
        self.assertEqual((rend, struct.unpack("<2I", etat)), (1, (0x8CE00000, 5)))
        log = log_entries(journal)
        self.assertEqual([x[0] for x in log], [0, 2, 1])
        self.assertEqual((log[1][1], log[2][2]), (0x44 * 5, 0x8CE00000))
        self.assertEqual(log[0][1], log[2][1])                                    # le même nom
        nom = log[0][1] - ex["base"]
        self.assertEqual(ex["payload"][nom:nom + 11], b"troisD.dat\0")

    def test_episode1(self):
        """Les autres zones : même résultat que la fonction d'origine, table de placements factice."""
        ex = extension("zone307")
        T = USER + 0x100
        new = next(v for k, v in ex["sym"].items() if k.lstrip("_") == "ext307_sets_load")
        res = []
        for exe, seg, fn in ((RELINK.read_bytes(), {}, LOAD_SETS),
                             (ex["exe"], {ex["base"]: ex["payload"] + bytes(ex["bss"])}, new)):
            m = Machine(exe, {FILE_SIZE: (0x44 * 7, False), LOAD_FILE: (0, False), NEW: (0x8CE00000, False)}, seg)
            s = Script().w32(TABLE, T)
            for i in range(18):                          # une variante de carte, une de placements par zone
                s.w32(T + 8 * i, T + 0x200).w32(T + 8 * i + 4, 1)
            s.w32(T + 0x200, T + 0x220).w32(T + 0x204, 1).w32(T + 0x228, T + 0x240)
            s.w32(T + 0x240, 0x5F70616D).w32(T + 0x244, 0x00006161)               # "map_aa"
            for a, b, c in ((0, 0, 0), (1, 0, 0), (17, 0, 0), (1, 1, 0), (1, 0, 1)):
                s.w32(SETS, 0).w32(COUNT, 0).call(fn, a, b, c).dump(SETS, 8)
            r = m.run(s.dump(LOG, 512))
            res.append((r[:-1], log_entries(r[-1])))
        self.assertEqual(res[0], res[1])
        self.assertEqual(res[0][0][0::2], [1, 1, 1, 0, 0])


if __name__ == "__main__":
    unittest.main()
