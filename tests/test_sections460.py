"""Phase 460 : rares de l'épisode 2 rangés par classe (tools/dc/sections460.py, docs/dc/600). Lecture des tables refaite ici."""
import collections
import functools
import struct
import sys
import tempfile
import unittest

from common import REPO, needs, tool
from test_donnees_lecture import SOURCE, afs, disque

GC = REPO / "disc" / "extract" / "files"
SECTIONS = {"H": (2, 3, 7), "R": (0, 1, 4), "F": (5, 6, 8)}               # Skyly Bluefull Oran ; Viridia Greennill Purplenum ; …


@functools.lru_cache(None)
def fichiers(choix, equilibrage="gc"):
    """Fichiers d'objets de l'image (items176.generate) avec --butin-sections CHOIX."""
    it = tool("items176")
    sys.path.insert(0, str(REPO / "tools"))
    s, eq = it._load("sections460"), it._load("equilibrage")
    garde, garde_eq, notes = s.RAW, eq.RAW, []
    s.set_choice(choix)
    eq.set_choice(equilibrage)
    try:
        out = it.generate(lambda n: disque().lire(n.rsplit("/", 1)[1]), GC, notes.append)
    finally:
        s.set_choice(garde)
        eq.set_choice(garde_eq)
    return {k.rsplit("/", 1)[1]: v for k, v in out.items()}, notes


def rares(d):
    """({monstre: (taux, code)}, [(zone, taux, code)]) d'une entrée ItemRT."""
    m, n, a, b = struct.unpack_from("<4I", d, struct.unpack_from("<I", d, len(d) - 16)[0])
    un = lambda o: (d[o], d[o + 1:o + 4].hex())
    return ({k: un(m + 4 * k) for k in range(0x65) if d[m + 4 * k]},
            [(d[a + k], *un(b + 4 * k)) for k in range(n) if d[b + 4 * k]])


def taux(d):
    o = struct.unpack_from("<I", d, struct.unpack_from("<I", d, len(d) - 16)[0] + 28)[0]
    return d[o:o + 0x64]


def joignables(tables, lacher, sections):
    return ({c for s in sections for k, (_p, c) in tables[s][0].items() if k < 0x64 and lacher[k]}
            | {c for s in sections for _z, _p, c in tables[s][1]})


@needs(SOURCE, GC)
class Sections460(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gc, cls.classe = fichiers("gc")[0], fichiers("classe")[0]
        cls.avant, cls.apres = afs(cls.gc["ITEMRT.AFS"]), afs(cls.classe["ITEMRT.AFS"])
        cls.pt = afs(cls.classe["ITEMPT.AFS"])

    def dix(self, d):
        return [[rares(t[40 + 10 * d + s]) for s in range(10)] for t in (self.avant, self.apres)]

    def test_seul_itemrt_change(self):
        self.assertEqual([n for n in self.gc if self.gc[n] != self.classe[n]], ["ITEMRT.AFS"])
        self.assertEqual(len(self.gc["ITEMRT.AFS"]), len(self.classe["ITEMRT.AFS"]))
        self.assertEqual((self.avant[:40], len(self.apres)), (self.apres[:40], 80))     # épisode 1 intact

    def test_memes_rares_memes_taux(self):
        """Par difficulté : mêmes ensembles ; par monstre et par zone de caisses : mêmes objets et mêmes taux."""
        for d in range(4):
            a, b = self.dix(d)
            t = {taux(self.pt[40 + 10 * d + s]) for s in range(10)}
            self.assertEqual(len(t), 1, d)
            t = t.pop()
            self.assertEqual(joignables(a, t, range(10)), joignables(b, t, range(10)), d)
            for k in range(0x65):
                self.assertEqual(*(collections.Counter(s[0].get(k) for s in x) for x in (a, b)), (d, k))
            self.assertEqual(*(collections.Counter(c for s in x for c in s[1]) for x in (a, b)), d)
            for s in range(10):
                self.assertEqual(*(collections.Counter(c[0] for c in x[s][1]) for x in (a, b)), (d, s))

    def test_chaque_classe_a_ses_armes(self):
        """Une arme qu'une seule classe peut porter tombe dans une des trois sections de cette classe, à chaque difficulté."""
        C = tool("weapon146").converters(REPO)
        P = C["itempmt"]
        idx = P._code_index(P.parse(C["prs"].decompress(self.classe["ITEMPMT.PRS"]), False))
        seule = {1: "H", 2: "R", 4: "F"}
        total = collections.Counter()
        for d in range(4):
            _a, b = self.dix(d)
            t = taux(self.pt[40 + 10 * d])
            for c in joignables(b, t, range(10)):
                k = tuple(bytes.fromhex(c))
                q = seule.get(idx[k]["usability"] & 7) if k[0] == 0 else None
                if q:
                    total[q] += 1
                    self.assertIn(c, joignables(b, t, SECTIONS[q]), (d, q))
        self.assertTrue(all(total[q] > 20 for q in "HRF"), total)

    def test_equilibrage_ep(self):
        """Avec les fiches du disque aussi, l'échange se fait et reste strict (repartir refuse sinon)."""
        f, notes = fichiers("classe", "ep")
        self.assertIn("rares Ep2 par classe (phase 460)", "\n".join(notes))
        self.assertEqual(sorted(x for t in afs(f["ITEMRT.AFS"])[40:] for x in rares(t)[0].items()),
                         sorted(x for t in self.avant[40:] for x in rares(t)[0].items()))

    def test_reproductible(self):
        it = tool("items176")
        C = it.w146.converters(REPO)
        body = C["prs"].decompress(self.gc["ITEMPMT.PRS"])
        s = it._load("sections460")
        garde = s.RAW
        s.set_choice("classe")
        try:
            r = s.repartir(C, self.gc["ITEMRT.AFS"], self.gc["ITEMPT.AFS"], body, lambda _m: None)
        finally:
            s.set_choice(garde)
        self.assertEqual(r, self.classe["ITEMRT.AFS"])


class Outil460(unittest.TestCase):
    def test_option(self):
        s = tool("sections460")
        garde = s.RAW
        try:
            with tempfile.TemporaryDirectory() as d:
                for argv, prevu in ((["x"], "classe"), (["x", "--butin-sections", "gc"], "gc"), (["x", "--butin-sections=gc"], "gc")):
                    self.assertEqual(s.configure(d, argv)["option"], prevu)
                    self.assertEqual(argv, ["x"])
                for argv in (["--butin-sections"], ["--butin-sections", "ep"], ["--butin-sections=gc", "--butin-sections=gc"]):
                    self.assertRaises(SystemExit, s.configure, d, argv)
        finally:
            s.set_choice(garde)

    def test_affectation(self):
        """Coût minimal, contre toutes les permutations."""
        import itertools
        import random
        s, g = tool("sections460"), random.Random(460)
        for _ in range(60):
            n = g.randint(1, 6)
            m = [[g.randint(-9, 30) for _ in range(n)] for _ in range(n)]
            r = s.affecter(m)
            self.assertEqual(sorted(r), list(range(n)))
            self.assertEqual(sum(m[i][j] for i, j in enumerate(r)),
                             min(sum(m[i][j] for i, j in enumerate(p)) for p in itertools.permutations(range(n))))

    def test_faute_vue(self):
        """Le contrôle voit un objet perdu, un taux changé, une caisse déplacée."""
        s = tool("sections460")
        dix = [({1: bytes([9, 0, 1, k])}, [(1, bytes([5, 0, 2, k]))]) for k in range(10)]
        self.assertEqual(s.verifier(dix, dix[::-1]), [])
        for faux in (({1: bytes([8, 0, 1, 0])}, dix[0][1]), ({}, dix[0][1]), (dix[0][0], []), (dix[0][0], [(2, dix[0][1][0][1])])):
            self.assertTrue(s.verifier(dix, [faux] + dix[1:]))


if __name__ == "__main__":
    unittest.main()
