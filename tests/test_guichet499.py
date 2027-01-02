"""Phase 499 (docs/dc/645-pnj-equipement.md) : équipement et techniques des PNJ du guichet selon leur niveau ; douze PNJ, dont trois
modèles réécrits (HUcaseal, RAmarl, FOmar)."""
import re
import struct
import unittest

from banc import needs_banc
from common import BASE, REPO, exe, tool, u32
from test_code_machine import needs_build
from test_code_pnj import MODELES, Scene
from test_regles25x import src
from test_regles28x import ext

N = "guichet406"
DOL = REPO / "disc" / "extract" / "files" / "PsoV3.dol"
RACINE, STATS = 0x8C4EB5A4, 0x8C025178
REGLAGES = 0x8C317898


class Outil(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.G = tool(N)

    def test_source(self):
        """12 lignes avec les classes GC, 9 sans ; les noms de la table (ou de l'option) dans le menu."""
        G = self.G
        self.assertEqual(src(N).count(G.NOMBRE), 1)
        self.assertIn(G.NOMBRE, G.source("joueur"))
        self.assertIn("long ext406_nombre = 9;", G.source("joueur", None, False))
        t = G.source("joueur", None, True, {9: "ROSA", 11: "LIN", 10: "OSCAR"})
        for m, n in ((46, "Rosa"), (55, "Lin"), (57, "Oscar")):
            self.assertIn(f'{{{m}, "{n}", ', t)

    def test_noms(self):
        G, v = self.G, tool("pnj317")._value
        a = ["x", "--guichet-noms", "A,B C,D"]
        self.assertEqual((G.noms(a, v), a), ({9: "A", 11: "B C", 10: "D"}, ["x"]))
        self.assertEqual(G.noms([], v), G.NOMS)
        for bad in ("A,B", "A,B,C,D", "A,,C", "A,B,TROP-LONG-NOM1", 'A,"B,C', "A,É,C"):
            with self.assertRaises(SystemExit):
                G.noms(["--guichet-noms", bad], v)

    def test_familles(self):
        """Familles de la source = celles de la référence Python ; toutes dans 01..0C."""
        rows = re.findall(r'\{(\d+), "\w+", "(\w+)", (\d+), (\d+), 0x([0-9A-F]+)\}', src(N))
        self.assertEqual(len(rows), 12)
        self.assertEqual({int(m): int(f) for m, _c, f, _k, _x in rows}, self.G.FAMILLES)
        self.assertTrue(all(1 <= int(f) <= 12 for _m, _c, f, _k, _x in rows))
        nouveaux = {int(m): (c, int(k), int(x, 16)) for m, c, _f, k, x in rows if int(m) in (46, 55, 57)}
        self.assertEqual({m: c for m, (c, _k, _x) in nouveaux.items()}, {v[0]: self.G.CLASSES[c] for c, v in self.G.NOUVEAUX.items()})
        self.assertEqual(sorted(k for _c, k, _x in nouveaux.values()), [9, 10, 11])

    def test_modeles_libres(self):
        """Les modèles réécrits : aucune quête servie ne les emploie (SERVIES_MODELES, relu par test_pnj492)."""
        P = tool("pnj492")
        for c, (m, s, _sec, _r) in self.G.NOUVEAUX.items():
            self.assertNotIn(m, P.SERVIES_MODELES)
            self.assertTrue(0 <= m < 64 and 0 <= s < 64)
        self.assertNotIn(self.G.NOUVEAUX[9][0], (10, 11, 12, 13, 14, 37, 16, 17, 42))

    def test_mots(self):
        """Mots des réglages d'IA et des tables d'objets : valeurs attendues de l'exécutable ; tables prêtées = celles du modèle source."""
        h = self.G.mots()
        for x in h:
            self.assertEqual(u32(int(x["at"], 16)), int(x["expect"], 16), x)
        regl = {x["at"]: int(x["value"], 16) for x in h if "réglage" in x["comment"]}
        base = REGLAGES + 0x28 * 55
        self.assertEqual(regl[f"{base + 4:08X}"], 0x08)                             # Barta, sans le bit 0x80
        self.assertEqual(regl[f"{base + 0x20:08X}"] >> 24, 25)                      # 25 % de techniques
        objets = [x for x in h if "objets" in x["comment"]]
        self.assertEqual(len(objets), 8)
        for x in objets:
            m = int(x["comment"].split("modèle ")[1].split()[0])
            s = int(x["comment"].split("ceux du ")[1].split(",")[0])
            self.assertEqual(int(x["value"], 16), u32(int(x["at"], 16) + 4 * (s - m)))

    def test_technique(self):
        G = self.G
        self.assertEqual([G.technique(0x86, lv) + 1 for lv in (0, 5, 6, 29, 59, 173, 174, 198)], [1, 1, 2, 5, 10, 29, 30, 30])
        self.assertEqual([G.technique(0x45, lv) + 1 for lv in (0, 11, 12, 76, 167, 168, 198)], [1, 1, 2, 7, 14, 15, 15])

    def test_portable(self):
        """Même table de vérité que 8C163760 (réécrite d'après tests/mwshc, areas_8C1630BC.cpp)."""
        def jeu(c, f):
            if not f & (1 if c & 0x20 else 2 if c & 0x40 else 4):
                return False
            if c & 0x10:
                if not f & 0x10:
                    return False
            elif c & 8:
                if not f & 0x20:
                    return False
            elif c & 4 and not f & 8:
                return False
            if c & 1:
                return bool(f & 0x40)
            return not (c & 2) or bool(f & 0x80)
        for c in (0x25, 0x2A, 0x31, 0x45, 0x51, 0x52, 0x86, 0x89, 0x8A, 0x32, 0x46, 0x85):
            for f in range(256):
                self.assertEqual(self.G.portable(c, f), jeu(c, f), (c, f))

    @unittest.skipUnless(MODELES.exists() and DOL.exists(), "modèles ou disque GC absents")
    def test_fichier(self):
        """npcplayerchar.dat réécrit : 61 modèles identiques ; les trois autres à la classe GC, nom et section de la table."""
        G, b = self.G, MODELES.read_bytes()
        n = G.modeles(b, DOL.read_bytes(), {9: "CASEAL", 11: "MARL", 10: "FOMAR"})
        pris = {v[0] for v in G.NOUVEAUX.values()}
        for m in range(64):
            e, o = n[80 * m:80 * m + 80], b[80 * m:80 * m + 80]
            if m not in pris:
                self.assertEqual(e, o, m)
        cf = {9: 0x32, 10: 0x85, 11: 0x46}
        for c, (m, _s, sec, _r) in G.NOUVEAUX.items():
            e = n[80 * m:80 * m + 80]
            self.assertEqual((e[:0x18].rstrip(b"\0").decode(), e[0x30], e[0x31], e[0x32], e[0x33]), (G.NOMS[c], sec, c, 0, 0))
            self.assertEqual(struct.unpack_from("<I", e, 0x34)[0], cf[c])
            self.assertIn(f'"{G.CLASSES[c]}", {G.FAMILLES[m]}, {c}, 0x{cf[c]:X}}}', src(N))
        with self.assertRaises(SystemExit):
            G.modeles(b[:-1], DOL.read_bytes())


class Pmt:
    """ItemPMT lu dans la mémoire du banc (racine 8C4EB5A4), pour la référence Python (guichet406.meilleur)."""

    def __init__(self, b):
        self.b = b
        self.root = b.r32(RACINE)

    def _table(self, off, g):
        t = self.b.r32(self.root + off) + 8 * g
        return self.b.r32(t), self.b.r32(t + 4)

    def armes(self, g):
        n, p = self._table(4, g)
        out = []
        for k in range(n):
            e = self.b.peek(p + 0x18 * k, 0x18)
            out.append(dict(id=struct.unpack_from("<I", e)[0], equip=e[4], atp_max=struct.unpack_from("<H", e, 8)[0],
                            atp_req=struct.unpack_from("<H", e, 0xA)[0], mst_req=struct.unpack_from("<H", e, 0xC)[0],
                            ata_req=struct.unpack_from("<H", e, 0xE)[0]))
        return out

    def armures(self, g):
        n, p = self._table(8, g - 1)
        out = []
        for k in range(n):
            e = self.b.peek(p + 0x18 * k, 0x18)
            out.append(dict(id=struct.unpack_from("<I", e)[0], dfp=struct.unpack_from("<H", e, 4)[0],
                            evp=struct.unpack_from("<H", e, 6)[0], equip=e[0xA], niveau=e[0xC]))
        return out

    def entree(self, c):
        t, g, k = c
        liste = self.armes(g) if t == 0 else self.armures(g)
        return liste[k] if k < len(liste) else None

    def rare(self, c):
        e = self.entree(c)
        i = e["id"] - 78 if e else -1
        return 0 <= i <= 0x214 - 78 and self.b.peek(self.b.r32(self.root + 0x30) + i, 1)[0] >= 9

    def force(self, c):
        e = self.entree(c)
        return -1 if e is None else e["atp_max"] if c[0] == 0 else e["dfp"] + e["evp"]


@needs_banc
@needs_build
@unittest.skipUnless(MODELES.exists(), "modèles absents")
class Banc(unittest.TestCase):
    """Le vrai 6x69 sur le banc (pso-ram.bin : ItemPMT et tables du Ver.2 d'origine), PNJ demandé au guichet ou non."""

    @classmethod
    def setUpClass(cls):
        cls.img, cls.extra, cls.sym = ext(N)
        cls.G = tool(N)

    def scene(self, diff, niv):
        s = Scene(self.img, diff)
        for a, d in self.extra.items():
            s.b.poke(a, d)
        s.b.w32(s.b.r32(s.moi + 0x184) + 0x18, niv)
        return s

    def stats(self, s, cls, lv):
        s.run(STATS, cls, lv, 0x8C7F0000)
        a, m, _e, _h, _d, t, _l = struct.unpack("<7h", s.b.peek(0x8C7F0000, 14))
        return a, m, t

    def inventaire(self, s, p):
        """{0 : arme, 1 : armure, 2 : bouclier} (codes type, groupe, cran)."""
        out = {}
        for c in s.sac(p):
            if c[0] == 0:
                out[0] = c
            elif c[0] == 1 and c[1] in (1, 2):
                out[c[1]] = c
        return out

    def test_equipement(self):
        """Arme, armure, bouclier : ceux de la référence Python (ItemPMT et stats du banc), pour 9 PNJ, 3 niveaux, 2 difficultés."""
        vus = set()
        for diff in (0, 3):
            for niv in (0, 40, 198):
                for m in (10, 11, 12, 13, 14, 37, 16, 17, 42):
                    s = self.scene(diff, niv)
                    table = self.inventaire(s, s.pnj(m, place=2))        # témoin : modèle seul (table du jeu)
                    s.b.w32(self.sym["ext407_attendu"], m + 1)
                    vu = self.inventaire(s, s.pnj(m, place=1))
                    tpl = MODELES.read_bytes()[80 * m:80 * m + 80]
                    cls, cf = tpl[0x31], struct.unpack_from("<I", tpl, 0x34)[0]
                    st, pmt = self.stats(s, cls, niv), Pmt(s.b)
                    self.assertEqual(sorted(vu), sorted(table))
                    for k, c in table.items():
                        a = self.G.meilleur(pmt, c, 0 if k == 0 else 1, self.G.FAMILLES[m] if k == 0 else k, cf, niv, st)
                        self.assertEqual(vu[k], a, (m, diff, niv, k))
                        vus.add((m, niv, k, a != c))
        self.assertTrue(any(ch for *_x, ch in vus))                          # au moins un objet changé…
        self.assertIn((13, 198, 0, False), vus)                              # … mais Flame Visit (rare, plus forte) gardée
        self.assertIn((10, 198, 0, True), vus)                               # Ash : une meilleure épée au niveau 199

    def test_techniques(self):
        """Niveaux d'attaque et de soutien du constructeur de TNpcPlayer : selon le niveau ; puis ceux du modèle pour un autre PNJ."""
        for m, niv in ((17, 76), (16, 198), (11, 20), (13, 0)):
            tpl = MODELES.read_bytes()[80 * m:80 * m + 80]
            cf = struct.unpack_from("<I", tpl, 0x34)[0]
            s = self.scene(1, niv)
            orig = s.b.peek(REGLAGES + 0x28 * m + 0x20, 2)
            s.b.w32(self.sym["ext407_attendu"], m + 1)
            s.pnj(m, place=1)
            t = self.G.technique(cf, niv)
            self.assertEqual(tuple(s.b.peek(REGLAGES + 0x28 * m + 0x20, 2)), (t, t), m)
            n = s.ia()
            self.assertTrue(n)
            self.assertIn((t, t), [tuple(s.b.peek(a + 0x54, 2)) for a in n])
            s.nouvelle_ia()                                                   # changement d'étage : mêmes niveaux
            self.assertIn((t, t), [tuple(s.b.peek(a + 0x54, 2)) for a in s.ia()])
            s.pnj(m, place=2)                                                 # « $npc » au clavier, quête : ceux du modèle
            self.assertEqual(s.b.peek(REGLAGES + 0x28 * m + 0x20, 2), orig)

    def test_sans_technique(self):
        """Modèle sans technique (0x40) : réglages inchangés."""
        s = self.scene(0, 150)
        orig = s.b.peek(REGLAGES + 0x28 * 12, 0x28)
        s.b.w32(self.sym["ext407_attendu"], 13)
        s.pnj(12)
        self.assertEqual(s.b.peek(REGLAGES + 0x28 * 12, 0x28), orig)


if __name__ == "__main__":
    unittest.main()
