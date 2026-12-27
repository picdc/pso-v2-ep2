"""Phases 460 et 462 : rares rangés par classe, plusieurs par monstre (tools/dc/sections460.py, docs/dc/602). Lecture refaite ici."""
import collections
import functools
import json
import pathlib
import struct
import sys
import tempfile
import types
import unittest

from common import REPO, needs, tool, u32
from test_donnees_lecture import SOURCE, afs, disque

PLAFONNES = 37                                           # monstres, par épisode et difficulté : somme des meilleurs taux au-dessus de 87,5 %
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
    """({monstre: [(taux, code)]}, [(zone, taux, code)]) d'une entrée ItemRT ; zone 0x80 + monstre : un rare de plus pour lui."""
    m, n, a, b = struct.unpack_from("<4I", d, struct.unpack_from("<I", d, len(d) - 16)[0])
    un = lambda o: (d[o], d[o + 1:o + 4].hex())
    mon = {k: [un(m + 4 * k)] for k in range(0x65) if d[m + 4 * k]}
    caisses = []
    for k in range(n):
        if d[b + 4 * k]:
            if 0x80 <= d[a + k] < 0xE5:
                mon[d[a + k] - 0x80].append(un(b + 4 * k))
            else:
                caisses.append((d[a + k], *un(b + 4 * k)))
    return mon, caisses


def chance(pc):
    return (2 << max(0, (pc >> 3) - 4)) * ((pc & 7) + 7) / 2 ** 32


def taux(d):
    o = struct.unpack_from("<I", d, struct.unpack_from("<I", d, len(d) - 16)[0] + 28)[0]
    return d[o:o + 0x64]


def joignables(tables, lacher, sections):
    return ({c for s in sections for k, v in tables[s][0].items() if k < 0x64 and lacher[k] for _p, c in v}
            | {c for s in sections for _z, _p, c in tables[s][1]})


@needs(SOURCE, GC)
class Tables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gc, cls.classe = fichiers("gc")[0], fichiers("classe")[0]
        cls.avant, cls.apres = afs(cls.gc["ITEMRT.AFS"]), afs(cls.classe["ITEMRT.AFS"])
        cls.pt = afs(cls.classe["ITEMPT.AFS"])

    def dix(self, d):
        return [[rares(t[10 * d + s]) for s in range(10)] for t in (self.avant, self.apres)]

    def test_seul_itemrt_change(self):
        self.assertEqual([n for n in self.gc if self.gc[n] != self.classe[n]], ["ITEMRT.AFS"])
        self.assertEqual(len(self.gc["ITEMRT.AFS"]), len(self.classe["ITEMRT.AFS"]))
        self.assertEqual((len(self.avant), len(self.apres)), (80, 80))

    def test_taille_des_entrees(self):
        """Le jeu lit un tampon fixe et cherche le pied à la taille donnée au lecteur : entrées de cette taille, exactement."""
        h, = json.loads((REPO / "ext/rares462/core.json").read_text())["hooks"]
        self.assertEqual((h["at"], h["expect"][4:], u32(0x8C218FAC)), ("8C218FAC", "0280", int(h["expect"], 16)))
        self.assertEqual({len(d) for d in self.apres}, {int(h["value"][4:], 16)})
        for d in self.apres:
            r, n, racine = struct.unpack_from("<2I", d, len(d) - 32) + struct.unpack_from("<I", d, len(d) - 16)
            self.assertEqual((n, struct.unpack_from("<3H", d, r)), (3, (racine // 4, 2, 1)))

    def test_gc_sans_liste(self):
        """gc : un rare par monstre, entrées de la taille du jeu, aucune ligne 0x80 et plus (hors 0xFF, place vide)."""
        for d in self.avant:
            self.assertEqual(len(d), 0x280)
            _m, n, a, b = struct.unpack_from("<4I", d, struct.unpack_from("<I", d, len(d) - 16)[0])
            self.assertEqual([d[a + k] for k in range(n) if d[a + k] >= 0x80 and d[b + 4 * k]], [])

    def test_memes_rares(self):
        """Par épisode et difficulté : mêmes rares accessibles, et Whitill les a tous."""
        for d in range(8):
            a, b = self.dix(d)
            self.assertEqual(len({taux(self.pt[10 * d + s]) for s in range(10)}), 1, d)
            t = taux(self.pt[10 * d])
            tous = joignables(a, t, range(10))
            self.assertEqual(tous, joignables(b, t, range(10)), d)
            self.assertEqual(tous, joignables(b, t, [9]), d)
            self.assertEqual(tous, joignables(b, t, range(9)), d)                # et sans Whitill

    def groupes(self, d):
        """(section, ce que c'est, {objet: chance} de chaque section du GC, {objet: chance} chez nous) : monstres et zones de caisses."""
        def somme(paires):
            x = collections.Counter()
            for p, c in paires:
                x[c] += chance(p)
            return x
        a, b = self.dix(d)
        for s in range(10):
            for k in range(0x65):
                yield s, ("monstre", k), [somme(x[0].get(k, [])) for x in a], somme(b[s][0].get(k, []))
            for z in {x[0] for y in a for x in y[1]}:
                yield s, ("caisse", z), [somme((p, c) for y, p, c in x[1] if y == z) for x in a], somme((p, c) for y, p, c in b[s][1] if y == z)

    def test_taux_des_classes(self):
        """Sections de classe : chaque rare a exactement le taux de sa meilleure section du GC. Si la somme passe 87,5 %, le total est à ce
        plafond et chacun garde sa part, à un cran près. Les monstres dans ce cas sont comptés (docs/dc/602)."""
        plafonnes, exacts = set(), 0
        for d in range(8):
            for s, quoi, gc, nous in self.groupes(d):
                self.assertEqual(any(gc), bool(nous), (d, s, quoi))
                if s == 9 or not nous:
                    continue
                voulu = {c: max(x[c] for x in gc) for c in nous}
                total = sum(voulu.values())
                if total <= 0.875:
                    exacts += 1
                    for c in nous:
                        if quoi[0] == "monstre":
                            self.assertEqual(nous[c], voulu[c], (d, s, quoi, c))
                        else:                                                # deux lignes du même objet au GC : cran au-dessus
                            self.assertGreaterEqual(nous[c], voulu[c], (d, s, quoi, c))
                            self.assertLess(nous[c], voulu[c] * 1.15, (d, s, quoi, c))
                else:
                    plafonnes.add((d, quoi))
                    self.assertLessEqual(sum(nous.values()), 0.875, (d, s, quoi))
                    self.assertGreater(sum(nous.values()), 0.80, (d, s, quoi))
                    for c in nous:
                        self.assertLess(abs(nous[c] / (voulu[c] * 0.875 / total) - 1), 0.25, (d, s, quoi, c))
        self.assertEqual({q[0] for _d, q in plafonnes}, {"monstre"})
        self.assertEqual(len(plafonnes), PLAFONNES)
        self.assertGreater(exacts, 3000)

    def test_taux_de_whitill(self):
        """Whitill : tous les rares de chaque monstre ; total égal à la moyenne des dix sections du GC, à 5 % près, 1 % en moyenne."""
        ecarts = []
        for d in range(8):
            for s, quoi, gc, nous in self.groupes(d):
                if s == 9 and nous:
                    self.assertEqual(set(nous), {c for x in gc for c in x}, (d, quoi))
                    voulu = sum(sum(x.values()) for x in gc) / 10
                    self.assertLess(sum(nous.values()), 0.88)
                    ecarts.append(abs(sum(nous.values()) / voulu - 1))
        self.assertLess(max(ecarts), 0.051)
        self.assertLess(sum(ecarts) / len(ecarts), 0.01)

    def test_une_table_par_classe(self):
        for d in range(8):
            e = self.apres[10 * d:10 * d + 10]
            for q in SECTIONS.values():
                self.assertEqual(len({e[s] for s in q}), 1, (d, q))
            self.assertEqual(len(set(e)), 4, d)

    def test_chaque_classe_a_ses_objets(self):
        """Armes qu'une seule classe peut porter : toutes chez elle. Objets neutres : tous chez chaque classe."""
        C = tool("weapon146").converters(REPO)
        P = C["itempmt"]
        idx = P._code_index(P.parse(C["prs"].decompress(self.classe["ITEMPMT.PRS"]), False))
        seule = {1: "H", 2: "R", 4: "F"}
        total = collections.Counter()
        for d in range(8):
            _a, b = self.dix(d)
            t = taux(self.pt[10 * d])
            for c in joignables(b, t, range(10)):
                k = tuple(bytes.fromhex(c))
                q = seule.get(idx[k]["usability"] & 7) if k[0] == 0 else None
                for r in ("HRF" if k[0] else q or ""):
                    total[r] += 1
                    self.assertIn(c, joignables(b, t, SECTIONS[r]), (d, r))
        self.assertTrue(all(total[q] > 100 for q in "HRF"), total)

    def test_disposition(self):
        """Une entrée du jeu aux trente places prises, relue puis réécrite, revient à l'octet."""
        s, n = tool("sections460"), 0
        for d in self.avant:
            cases, lignes = s.lire_rt(d)
            if len(lignes) == 30:
                n += 1
                self.assertEqual(s.ecrire_rt(cases, lignes, 0x280), bytes(d))
        self.assertGreater(n, 20)

    def test_equilibrage_ep(self):
        """Avec les fiches et les tables du disque aussi, les tables se font (repartir refuse sinon)."""
        _f, notes = fichiers("classe", "ep")
        self.assertIn("rares par classe (phase 462)", "\n".join(notes))


class Outil460(unittest.TestCase):
    def test_option(self):
        s = tool("sections460")
        garde = s.RAW
        try:
            with tempfile.TemporaryDirectory() as d:
                for argv, prevu in ((["x"], "classe"), (["x", "--butin-sections", "gc"], "gc"), (["x", "--butin-sections=gc"], "gc")):
                    z = types.SimpleNamespace(INCLUDES=[])
                    self.assertEqual(s.configure(d, z, argv)["option"], prevu)
                    self.assertEqual(z.INCLUDES, [s.EXT] if prevu == "classe" else [])          # gc : lecteur du jeu inchangé
                    self.assertEqual(argv, ["x"])
                for argv in (["--butin-sections"], ["--butin-sections", "ep"], ["--butin-sections=gc", "--butin-sections=gc"]):
                    self.assertRaises(SystemExit, s.configure, d, types.SimpleNamespace(INCLUDES=[]), argv)
        finally:
            s.set_choice(garde)

    def test_reglage(self):
        """taux.json : facteur et plafond appliqués, valeurs absurdes refusées."""
        s = tool("sections460")
        regles, plafond = s.lire_taux()
        self.assertEqual((regles["H"], regles["M"], plafond), (("meilleur", 1.0), ("partage", 1.0), 0.875))
        cases = [[bytes([0x80, 3, 0, 0])], [bytes([0x88, 3, 0, 0])]] + [[]] * 8
        un = s.liste(None, cases, "M", ({"M": ("meilleur", 1.0)}, 0.875))
        deux = s.liste(None, cases, "M", ({"M": ("meilleur", 2.0)}, 0.875))
        self.assertEqual([s.chance(x[0][0]) for x in (un, deux)], [s.chance(0x88), s.chance(0x90)])
        bas = s.liste(None, cases, "M", ({"M": ("meilleur", 1e9)}, 0.25))
        self.assertLessEqual(s.chance(bas[0][0]) / 2 ** 32, 0.25)
        with tempfile.TemporaryDirectory() as d:
            for faux in ('"plafond": 1.0', '"plafond": 0'):
                p = pathlib.Path(d) / "t.json"
                p.write_text(s.TAUX.read_text(encoding="utf-8").replace('"plafond": 0.875', faux), encoding="utf-8")
                self.assertRaises(SystemExit, s.lire_taux, p)

    def test_coder(self):
        """Somme voulue atteinte à un demi-cran près (1/14) ; chaque part à un cran près de la sienne."""
        s = tool("sections460")
        for v in ([1 << 24] * 5, [3 << 28, 1 << 20, 77777], [0.875 * 2 ** 32], [123456789, 987654, 4444444]):
            c = [s.chance(x) for x in s.coder(v)]
            self.assertLess(abs(sum(c) / sum(v) - 1), 1 / 14)
            for x, y in zip(c, v):
                self.assertLess(abs(x / y - 1), 0.25)


if __name__ == "__main__":
    unittest.main()
