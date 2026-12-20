"""Phase 180, lot 4 (docs/dc/302) : test des murs plus rapide (tools/dc/murs180.py), mêmes résultats que l'original."""
import concurrent.futures
import json
import math
import pathlib
import random
import struct
import tempfile
import unittest
from unittest import mock

import comparer
import jumeaux as J
import profil
import test_donnees_lecture as L
from banc import ARENA, Banc, needs_banc
from common import REPO, exe, functions, tool

M = tool("murs180")
MURS, TRI = 0x8C011960, 0x44
TRAVAIL = [(0x8C4800A0, 0x8C480140)]                         # vecteurs de travail : plus écrits, jamais relus (docs/dc/302 §3)
BRUIT = ((4, 0, 3, 30.0), (5, 0, 3, 30.0), (6, 0x2155, 0, 0))
QUERY = 0x8C428A80
NEUF, CELLULE, LISTE, A, B, OBJ, TRIS = (ARENA + x for x in (0x1000, 0x2000, 0x2100, 0x2200, 0x2210, 0x3000, 0x8000))
ARRONDIS = (0x00040001, 0x00040000)                          # vers zéro, au plus proche
PORTE, BOITE = 0x8C1C29D8, 0x8C1A19AC                        # TObjCityDoor_Lobby_build_geometry, TObjMapCsn_init_shape
needs_scenes = unittest.skipUnless(profil.table() and len(profil.presentes()) == len(profil.table()),
                                   f"scènes absentes : {profil.SCENES}")


def code():
    with tempfile.TemporaryDirectory() as w:
        return M.code(w)


def tri(v, n=None, masque=1, rayon=None):
    """Triangle comme dans c.rel : centre de gravité, rayon jusqu'au sommet le plus loin."""
    u, w = [v[3 + i] - v[i] for i in range(3)], [v[6 + i] - v[i] for i in range(3)]
    if n is None:
        n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        k = math.hypot(*n) or 1.0
        n = [x / k for x in n]
    c = [(v[i] + v[3 + i] + v[6 + i]) / 3 for i in range(3)]
    r = max(math.dist(c, v[i:i + 3]) for i in (0, 3, 6)) if rayon is None else rayon
    return struct.pack("<16fI", *v, *n, *c, r, masque)


class Duel:
    """L'original et la remplaçante, sur les mêmes triangles."""

    def __init__(self, neuf=None):
        self.b = Banc()
        self.b.poke(NEUF, neuf or code())
        self.b.w32(LISTE, CELLULE, 0)
        self.b.w32(CELLULE, CELLULE + 0x20)

    def triangles(self, octets=None, en=TRIS, n=None):
        if octets is not None:
            self.b.poke(en, octets)
        self.n, self.en = len(octets) // TRI if n is None else n, en
        self.b.w32(CELLULE + 0x20, self.n, en)

    def joue(self, a, b, fpscr=ARRONDIS[0], masque=0xFFFFFFFF):
        """(touché, écart) pour le segment a -> b."""
        self.b.poke(A, struct.pack("<3f", *a) + bytes(4) + struct.pack("<3f", *b))
        r = []
        for fn in (MURS, NEUF):
            x = self.b.run(fn, (A, B, masque, LISTE), pas=10 ** 7, ecrits=False, fpscr=fpscr)
            sortie = self.b.r32(QUERY + 4)
            r.append((x.issue, x.r[0], x.r[8:16], x.f[12:16], self.b.r32(QUERY), x.r[0] and self.b.peek(sortie, 32)))
        return r[0][1], None if r[0] == r[1] else r

    def coordonnees(self):
        d = self.b.peek(self.en, TRI * self.n)
        return [struct.unpack_from("<16f", d, TRI * k) for k in range(self.n)]


def vise(f, h, portee, ecart=1.2):
    """Segment qui traverse le plan du triangle f, dans le triangle ou un peu à côté."""
    p, q = h.uniform(-ecart + 1, ecart), h.uniform(-ecart + 1, ecart)
    i = [f[k] + p * (f[3 + k] - f[k]) + q * (f[6 + k] - f[k]) for k in range(3)]
    d = [f[9 + k] + h.uniform(-1, 1) for k in range(3)]
    u, v = h.uniform(0.01, portee), h.uniform(-0.2, 1) * portee
    return [i[k] + u * d[k] for k in range(3)], [i[k] - v * d[k] for k in range(3)]


def carte(nom, b, graine, tirs, neuf):
    """Segments de toutes longueurs dans une carte entière du disque, en une seule cellule."""
    h, o = random.Random(graine), []
    q = struct.unpack_from("<I", b, L.rel(b)[0])[0]
    while struct.unpack_from("<I", b, q)[0]:
        n, p = struct.unpack_from("<2I", b, struct.unpack_from("<I", b, q)[0])
        o += [b[p + TRI * k:p + TRI * (k + 1)] for k in range(n)]
        q += 0x18
    o = h.sample(o, min(len(o), 1500))
    d = Duel(neuf)
    d.triangles(b"".join(o))
    c, touches = d.coordonnees(), 0
    for k in range(tirs):
        t, e = d.joue(*vise(h.choice(c), h, h.choice((5, 60, 900))), fpscr=ARRONDIS[k % 2], masque=h.choice((0xFFFFFFFF, 0x100, 0x55)))
        if e:
            return nom, touches, e
        touches += t != 0
    return nom, touches, None


@needs_banc
class Murs(unittest.TestCase):
    def test_tient_dans_l_original(self):
        c = code()
        self.assertLessEqual(len(c), M.END - M.FN)
        self.assertEqual(M.blocks(tempfile.mkdtemp(), say=lambda s: None)[0][0], MURS)

    def duel(self, d, h, tirs, portee):
        touches = 0
        for k in range(tirs):
            t, e = d.joue(*vise(h.choice(d.coordonnees()), h, portee), fpscr=ARRONDIS[k % 2])
            self.assertIsNone(e)
            touches += t != 0
        self.assertGreater(touches, tirs // 10)

    def test_porte_du_salon(self):
        """Construite par le jeu : rayon deux fois trop petit. Le rejet par cercle la traverserait."""
        h, d = random.Random(1), Duel()
        court = 0
        for angle in (0, 0x2000, 0x9234):
            d.b.poke(OBJ, bytes(0x400))
            d.b.poke(OBJ + 0x3C, struct.pack("<3f", 12.5, 3.0, -240.0))
            d.b.w32(OBJ + 0x64, angle)
            self.assertEqual(d.b.run(PORTE, (OBJ,), pas=10 ** 6).issue, "retour")
            d.b.figer()
            d.triangles(en=OBJ + 0xB4, n=8)
            court += sum(max(math.hypot(f[i] - f[12], f[i + 2] - f[14]) for i in (0, 3, 6)) > f[15] + 1 for f in d.coordonnees())
            self.duel(d, h, 600, 80)
        c = code()                                           # sans l'exception des petites cellules, la porte fuit
        self.assertEqual(c.count(b"\x08\xe2"), 1)
        x = Duel(c.replace(b"\x08\xe2", b"\xff\xe2"))
        x.triangles(d.b.peek(OBJ + 0xB4, 8 * TRI))
        self.assertTrue(any(x.joue(*vise(h.choice(x.coordonnees()), h, 80))[1] for _ in range(600)))
        self.assertGreater(court, 0, "le rayon de la porte est juste : l'exception des petites cellules ne sert plus")

    def test_boites(self):
        """Boîtes TObjMapCsn construites par le jeu, de 0,1 à 200 unités."""
        h, d = random.Random(2), Duel()
        for taille in (0.1, 0.7, 1.5, 3, 20, 200):
            d.b.poke(OBJ, bytes(0x400))
            d.b.poke(OBJ + 0x3C, struct.pack("<3f", 100.0, 0.0, 50.0))
            d.b.w32(OBJ + 0x64, h.randrange(0x10000))
            d.b.poke(OBJ + 0x6C, struct.pack("<3f", taille, 15.0, taille * h.uniform(0.2, 5)))
            d.b.w32(OBJ + 0x8C, 0xDE0)
            self.assertEqual(d.b.run(BOITE, (OBJ,), pas=10 ** 6).issue, "retour")
            d.b.figer()
            d.triangles(en=OBJ + 0xE4, n=8)
            self.duel(d, h, 300, 40)

    def test_cas_limites(self):
        """Segments verticaux, nuls, au bord ; cellule vide ; impact juste à l'arrivée."""
        d, h = Duel(), random.Random(3)
        sol = [tri((x, 0, z, x, 0, z + 10, x + 10, 0, z)) for x in range(0, 50, 10) for z in range(0, 50, 10)]
        mur = [tri((x, 0, 20, x + 10, 0, 20, x, 10, 20)) for x in range(0, 50, 10)]
        d.triangles(b"".join(sol + mur))
        touches = 0
        for k in range(3000):
            a = [h.choice((0, 5, 10, 20, h.uniform(0, 50))) for _ in range(3)]
            b = [h.choice((a[i], a[i], 0, 20, h.uniform(-50, 50))) for i in range(3)]
            t, e = d.joue(a, b, fpscr=ARRONDIS[k % 2])
            self.assertIsNone(e, (a, b))
            touches += t != 0
        self.assertGreater(touches, 100)
        d.triangles(b"", n=0)
        self.assertEqual(d.joue((0, 5, 0), (9, 5, 9)), (0, None))

    @unittest.skipUnless(L.CDI.exists(), "CDI absent")
    def test_cartes_du_disque(self):
        """Toutes les cartes : tirs vers leurs triangles, et cercle assez grand pour chacun d'eux."""
        disque = L.disque()
        noms = sorted(n for n in disque.noms if n.startswith("SCENE/MAP_") and n.endswith("C.REL"))
        self.assertGreater(len(noms), 100)
        neuf = code()
        with concurrent.futures.ProcessPoolExecutor(4, profil.FORK) as ex:
            for nom, touches, e in ex.map(carte, noms, map(disque.lire, noms), range(len(noms)), [60] * len(noms), [neuf] * len(noms)):
                self.assertIsNone(e, nom)
                self.assertGreater(touches, 0, nom)
        for nom in noms:
            b = disque.lire(nom)
            q = struct.unpack_from("<I", b, L.rel(b)[0])[0]
            while struct.unpack_from("<I", b, q)[0]:
                n, p = struct.unpack_from("<2I", b, struct.unpack_from("<I", b, q)[0])
                for f in struct.iter_unpack("<16fI", b[p:p + TRI * n]):
                    for i in (0, 3, 6):
                        self.assertLess(math.hypot(f[i] - f[12], f[i + 2] - f[14]), f[15] + 0.01, nom)
                q += 0x18


@needs_banc
class Manifeste(unittest.TestCase):
    """Les fonctions qui s'écartaient de l'original, avec tests/changements/180-murs.json (suite entière : tests/run.py --image)."""
    NOMS = ("npc_raycast_wall", "npc_ctrl_has_line_of_sight", "TObjHotEyeLine_find_ground_point", "TItemWpnDoubleCanon_fire")

    def fautes(self, **change):
        d = json.loads((REPO / "tests" / "changements" / "180-murs.json").read_text())
        d["changements"][0].update(change.pop("changement", {}))
        d.update(change)
        with tempfile.TemporaryDirectory() as w:
            i = M.npc.patched_exe(exe(), M.blocks(w, say=lambda s: None))
        with mock.patch("invariants.verifier", return_value={}):
            return comparer.comparer(i, d, fns=[a for a, (n, _k) in functions().items() if n in self.NOMS])["fautes"]

    def test_declare(self):
        self.assertEqual(self.fautes(), [])

    def test_refus(self):
        """Sans les déclarations, ou avec une de trop, le comparateur se plaint."""
        self.assertEqual(len(self.fautes(changement={"lectures": False})), 3)
        self.assertEqual(len(self.fautes(admis=[])), 2)
        trop = [{"fonction": "npc_raycast_wall", "variante": 9999, "raison": "x"}]
        self.assertTrue(any("admis pour rien" in x for x in self.fautes(admis=trop)))


@needs_banc
@needs_scenes
class Scenes(unittest.TestCase):
    def test_ombre(self):
        c = code()
        for nom in ("ville-0pnj", "zone11-boss-3pnj", "zone2-foule-3pnj", "zone4-foule-3pnj", "zone6-foule-3pnj", "zone8-foule-3pnj"):
            cas, ecarts, premier = J.ombre(nom, MURS, c, 1, BRUIT, 40, 2, TRAVAIL)
            self.assertGreater(cas, 200)
            self.assertEqual((ecarts, premier or None), (0, None), nom)

    def test_jumeaux_et_budget(self):
        """Toutes les scènes : même jeu ; aux Ruines avec 3 PNJ, au moins 15 % de temps gagné."""
        with tempfile.TemporaryDirectory() as w:
            i = M.npc.patched_exe(exe(), M.blocks(w, say=lambda s: None))
        lignes = []
        self.assertEqual(J.verifier(i, list(profil.table()), images=60, ignorer=TRAVAIL, dire=lignes.append), 0, "\n".join(lignes))
        gain = next(float(x.split()[2]) for x in lignes if "zone8-foule-3pnj" in x)
        self.assertLess(gain, -15)


if __name__ == "__main__":
    unittest.main()
