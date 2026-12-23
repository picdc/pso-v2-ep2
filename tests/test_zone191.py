"""Phase 191, place dans l'extension : second dossier de fichiers (/PSO/EP2) et sa table."""
import functools
import struct
import unittest

from common import BASE, REPO, tool
from test_code_machine import LOG, USER, Machine, Script, extension, log_entries, needs_build, needs_qemu

CHDIR, CREATE, LOAD, SEARCH, OPEN, INFO = 0x8C376DF8, 0x8C376DEC, 0x8C37769A, 0x8C376A42, 0x8C375FA2, 0x8C375EFC
P = USER + 0x1000


@functools.lru_cache(None)
def built():
    e = extension("zone191")
    exe = bytearray(e["exe"])
    for at, v in e["hooks"]:
        struct.pack_into("<I", exe, at - BASE, v)
    return bytes(exe), {e["base"]: e["payload"] + bytes(e["bss"])}, {k.lstrip("_"): v for k, v in e["sym"].items()}


def text(s):
    b = s.encode() + b"\0"
    return struct.unpack(f"<{(len(b) + 3) // 4}I", b.ljust((len(b) + 3) // 4 * 4, b"\0"))


@needs_qemu
@needs_build
class Dossier(unittest.TestCase):
    STUBS = [CHDIR, LOAD, OPEN, INFO]
    AT = {LOAD: LOAD + 2, OPEN: OPEN + 2}                # le saut du banc veut une adresse multiple de 4

    def machine(self, load=0):
        img, seg, _ = built()
        (base, data), = seg.items()
        for a, b in self.AT.items():
            self.assertEqual(data.count(struct.pack("<I", a)), 1)
            data = data.replace(struct.pack("<I", a), struct.pack("<I", b))
        return Machine(img, {self.AT.get(a, a): (load if a == LOAD else 0x77, False) for a in self.STUBS}, {base: data})

    def script(self, names, ask):
        """Table de /PSO/EP2 remplie à la main (empreinte de nom : celle de 8C3768B6), nom demandé en P."""
        sym, s = built()[2], Script()
        d = sym["ext191_dir"]
        s.w32(d, len(names)).w32(d + 4, 256)
        for i, n in enumerate(names):
            raw = struct.pack("<IIBB34s", 1000 + i, 5000 + i, 0, (0xDA + sum(n.upper().encode()) >> 2) & 0xFF, n.encode())
            for k in range(0, 44, 4):
                s.w32(d + 16 + 44 * i + k, struct.unpack_from("<I", raw, k)[0])
        for k, v in enumerate(text(ask)):
            s.w32(P + 4 * k, v)
        return s, sym

    NAMES = [".", "..", "ZONE154_A.BML", "MAP_SPACE01_00C.REL"]

    def test_mots(self):
        img, _seg, sym = built()
        w = lambda a: struct.unpack_from("<I", img, a - BASE)[0]
        self.assertEqual([w(a) for a in (0x8C01BF28, 0x8C403CA8, 0x8C403CAC, 0x8C403C98)],
                         [sym["ext191_enter_pso"], sym["ext191_open"], sym["ext191_open"], sym["ext191_dir_info"]])
        self.assertEqual((w(0x8C030844), w(0x8C030848)), (0x8C43BA80, 712))

    def test_ouverture(self):
        """Chez nous : notre table, sans égard à la casse ; ailleurs, ou avec un dossier donné : le jeu, inchangé."""
        for ask, given, want in (("zone154_a.bml", 0, "dir"), ("map_space01_00c.rel", 0, "dir"), ("map_city00_00c.rel", 0, 0),
                                 ("zone154_a.bml", P + 0x400, P + 0x400), ("..", 0, 0)):
            s, sym = self.script(self.NAMES, ask)
            log, = self.machine().run(s.call(sym["ext191_open"], P, given, keep=False).dump(LOG, 0x100))
            got = log_entries(log)
            self.assertEqual([(self.STUBS[x[0]], *x[1:3]) for x in got], [(OPEN, P, sym["ext191_dir"] if want == "dir" else want)], ask)

    def test_informations(self):
        s, sym = self.script(self.NAMES, "map_space01_00c.rel")
        r, out, log = self.machine().run(s.call(sym["ext191_dir_info"], P, P + 0x200).dump(P + 0x200, 12).dump(LOG, 0x100))
        self.assertEqual((r, struct.unpack("<2IB", out[:9]), log_entries(log)), (0, (1003 + 96, 5003, 0), []))
        s, sym = self.script(self.NAMES, "player.gsl")
        r, log = self.machine().run(s.call(sym["ext191_dir_info"], P, P + 0x200).dump(LOG, 0x100))
        self.assertEqual((r, [self.STUBS[x[0]] for x in log_entries(log)]), (0x77, [INFO]))

    def test_entree(self):
        """Le retour est celui du jeu ; dossier absent (disque sans EP2) : table vide."""
        for code, num in ((0, 0), (0xFFFFFFF8, 0)):
            s, sym = self.script(self.NAMES, "PSO")
            r, n, size = self.machine(code).run(s.call(sym["ext191_enter_pso"], P).dump(sym["ext191_dir"], 4).dump(sym["ext191_dir"] + 4, 4))
            self.assertEqual((r, size, n), (0x77, 448, num))          # places de la table (phase 373 ; 384 avant)


class Outil(unittest.TestCase):
    def test_places(self):
        """Phase 373 : 448 places dans la table de /PSO/EP2, les mêmes pour l'outil et pour l'extension."""
        import re
        src = (REPO / "ext" / "zone191" / "files191.cpp").read_text(encoding="utf-8")
        self.assertEqual(int(re.search(r"#define MAX (\d+)", src)[1]), tool("zone154").DIR_OURS)
        self.assertEqual(tool("zone154").DIR_OURS, 448)

    def test_noms(self):
        z = tool("zone154")

        class Iso:
            files = {"/PSO/SCENE/MAP_CITY.REL": 0}
        old, z.OURS = z.OURS, "/PSO/EP2"
        try:
            got = z.to_ours({"/PSO/A.BML": b"", "/PSO/SCENE/B.REL": b"", "/PSO/SET/C.DAT": b""}, Iso, lambda s: None)
            self.assertEqual(got, {"/PSO/A.BML": "/PSO/EP2/A.BML", "/PSO/SCENE/B.REL": "/PSO/EP2/B.REL"})
            for add in ({"/PSO/map_city.rel": b""}, {"/PSO/A.BML": b"", "/PSO/SCENE/A.BML": b""}):
                with self.assertRaises(SystemExit):
                    z.to_ours(add, Iso, lambda s: None)
        finally:
            z.OURS = old


if __name__ == "__main__":
    unittest.main()
