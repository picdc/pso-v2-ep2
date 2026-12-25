"""Phase 191, place dans l'extension : second dossier de fichiers (/PSO/EP2) et sa table."""
import functools
import struct
import unittest

from common import BASE, REPO, tool
from test_code_machine import LOG, USER, Machine, Script, extension, log_entries, needs_build, needs_qemu

CHDIR, CREATE, LOAD, SEARCH, OPEN, INFO = 0x8C376DF8, 0x8C376DEC, 0x8C37769A, 0x8C376A42, 0x8C375FA2, 0x8C375EFC
MALLOC, FREE = 0x8C011ECC, 0x8C011EC0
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
    STUBS = [CHDIR, CREATE, LOAD, OPEN, INFO, MALLOC, FREE]
    AT = {LOAD: LOAD + 2, OPEN: OPEN + 2}                # le saut du banc veut une adresse multiple de 4
    NAMES = [".", "..", "ZONE154_A.BML", "MAP_SPACE01_00C.REL"]

    def machine(self, load=0, block=0):
        img, seg, _ = built()
        (base, data), = seg.items()
        for a, b in self.AT.items():
            self.assertEqual(data.count(struct.pack("<I", a)), 1)
            data = data.replace(struct.pack("<I", a), struct.pack("<I", b))
        ret = {LOAD: load, MALLOC: block, FREE: 0}
        return Machine(img, {self.AT.get(a, a): (ret.get(a, 0x77), False) for a in self.STUBS}, {base: data})

    def script(self, names, ask):
        """Table réduite de /PSO/EP2 remplie à la main, nom demandé en P."""
        sym, s = built()[2], Script()
        d = sym["ext191_table"]
        names = [n for n in names if n[0] != "."]
        s.w32(d, len(names))
        for i, n in enumerate(names):
            for k, v in enumerate((tool("zone154").name_hash(n), 1002 + i, 5002 + i)):
                s.w32(d + 4 + 12 * i + 4 * k, v)
        for k, v in enumerate(text(ask)):
            s.w32(P + 4 * k, v)
        return s, sym

    def test_mots(self):
        img, _seg, sym = built()
        w = lambda a: struct.unpack_from("<I", img, a - BASE)[0]
        self.assertEqual([w(a) for a in (0x8C01BF28, 0x8C403CA8, 0x8C403CAC, 0x8C403C98, 0x8C033C30)],
                         [sym["ext191_enter_pso"], sym["ext191_open"], sym["ext191_open"], sym["ext191_dir_info"], sym["ext191_texnames"]])
        self.assertEqual((w(0x8C030844), w(0x8C030848)), (0x8C43BA80, 712))

    def test_ouverture(self):
        """Chez nous : un dossier d'un seul fichier, sans égard à la casse ; ailleurs, ou avec un dossier donné : le jeu, inchangé."""
        for ask, given, want in (("zone154_a.bml", 0, "dir"), ("map_space01_00c.rel", 0, "dir"), ("map_city00_00c.rel", 0, 0),
                                 ("zone154_a.bml", P + 0x400, P + 0x400), ("..", 0, 0)):
            s, sym = self.script(self.NAMES, ask)
            log, = self.machine().run(s.call(sym["ext191_open"], P, given, keep=False).dump(LOG, 0x100))
            got = [(self.STUBS[x[0]], *x[1:3]) for x in log_entries(log)]
            self.assertEqual([x[:2] for x in got], [(OPEN, P)], ask)
            if want != "dir":
                self.assertEqual(got[0][2], want, ask)
            else:
                self.assertNotIn(got[0][2], (0, given), ask)

    def test_vraie_ouverture(self):
        """La vraie gdFsOpenG trouve notre entrée et ouvre à la bonne place : position + 150 et taille, dans la poignée du jeu."""
        img, seg, sym = built()
        s, sym = self.script(self.NAMES, "Map_Space01_00c.rel")
        ctx, h = P + 0x400, P + 0x500                    # contexte GDFS : nombre de poignées, dossier courant, poignées
        s.fill(ctx, 0, 0x300).w32(0x8C40C8D0, ctx).w32(ctx, 2).w32(ctx + 24, h)
        r, fad, size = Machine(img, {}, seg).run(s.call(sym["ext191_open"], P, 0).dump(h + 8, 4).dump(h + 12, 4))
        self.assertEqual((r, fad, size), (h, 1003 + 150, 5003))

    def test_informations(self):
        s, sym = self.script(self.NAMES, "map_space01_00c.rel")
        r, out, log = self.machine().run(s.call(sym["ext191_dir_info"], P, P + 0x200).dump(P + 0x200, 12).dump(LOG, 0x100))
        self.assertEqual((r, struct.unpack("<2IB", out[:9]), log_entries(log)), (0, (1003 + 150, 5003, 0), []))
        s, sym = self.script(self.NAMES, "player.gsl")
        r, log = self.machine().run(s.call(sym["ext191_dir_info"], P, P + 0x200).dump(LOG, 0x100))
        self.assertEqual((r, [self.STUBS[x[0]] for x in log_entries(log)]), (0x77, [INFO]))

    def test_liste_de_textures(self):
        """pvm_texname_buffer_alloc (8C033C18) : la liste de 512 textures arrive à zéro, à la place prévue par le jeu."""
        img, seg, _ = built()
        b = P + 0x800
        s = Script().fill(b, 0xA5, 0x1800).call(0x8C033C18).dump(b, 0x1800).dump(0x8C4603E0, 4)
        _r, data, at = Machine(img, {MALLOC: (b, False)}, seg).run(s)
        self.assertEqual((data, at), (bytes(0x1800), b))

    def lire(self, code, block, names):
        """Entrée dans /PSO, dossier du disque déjà dans le bloc donné par le tas."""
        s, sym = self.script([], "PSO")
        s.w32(sym["ext191_table"], 9)
        if block:
            s.w32(block, len(names))
            for i, n in enumerate(names):
                raw = struct.pack("<IIBB34s", 1000 + i, 5000 + i, 0, 0, n.encode())
                for k in range(0, 44, 4):
                    s.w32(block + 16 + 44 * i + k, struct.unpack_from("<I", raw, k)[0])
        m = self.machine(code, block)
        out = m.run(s.call(sym["ext191_enter_pso"], P).dump(sym["ext191_table"], 4 + 24).dump(LOG, 0x100)
                    .dump(block or P, 16 + 44 * len(names)))
        if block:
            self.assertEqual(out[3], bytes(16 + 44 * len(names)), "bloc rendu sale")
        return out[0], struct.unpack("<7I", out[1]), [(self.STUBS[x[0]], x[1]) for x in log_entries(out[2])]

    def test_entree(self):
        """Le dossier lu dans le tas est réduit sans « . » ni « .. », puis le bloc est rendu ; le retour est celui du jeu."""
        b, z = P + 0x800, tool("zone154")
        r, t, log = self.lire(0, b, self.NAMES)
        self.assertEqual((r, t), (0x77, (2, z.name_hash("ZONE154_A.BML"), 1002, 5002, z.name_hash("MAP_SPACE01_00C.REL"), 1003, 5003)))
        self.assertEqual([x[0] for x in log], [CHDIR, MALLOC, CREATE, LOAD, FREE])
        self.assertEqual((log[1][1], log[4][1]), (16 + 44 * 448, b))
        self.assertEqual(self.lire(0xFFFFFFF8, b, self.NAMES)[1][0], 0)     # disque sans EP2 : table vide
        self.assertEqual(self.lire(0, 0, self.NAMES)[1][0], 0)              # pas de place dans le tas

class Outil(unittest.TestCase):
    def test_places(self):
        """Phase 373 : 448 places dans la table de /PSO/EP2, les mêmes pour l'outil et pour l'extension."""
        import re
        src = (REPO / "ext" / "zone191" / "files191.cpp").read_text(encoding="utf-8")
        self.assertEqual(int(re.search(r"#define MAX (\d+)", src)[1]), tool("zone154").DIR_OURS)
        self.assertEqual(tool("zone154").DIR_OURS, 448)

    def test_condenses(self):
        """Deux noms de même condensé : refus, entre nos fichiers ou avec un fichier du jeu."""
        z = tool("zone154")

        class Iso:
            files = {"/PSO/SCENE/MAP_CITY.REL": 0}
        old, oldh, z.OURS = z.OURS, z.name_hash, "/PSO/EP2"
        try:
            for same in ("B.BML", "MAP_CITY.REL"):
                z.name_hash = lambda n, s=same: 1 if n in ("A.BML", s) else oldh(n)
                with self.assertRaises(SystemExit):
                    z.to_ours({"/PSO/A.BML": b"", "/PSO/B.BML": b""}, Iso, lambda s: None)
        finally:
            z.OURS, z.name_hash = old, oldh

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
