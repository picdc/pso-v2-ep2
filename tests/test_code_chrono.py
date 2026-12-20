"""Phase 180, lot 1 (docs/dc/300) : l'afficheur de temps compte juste et ne change rien au jeu.

Banc : on joue des images dont on choisit les temps, par le vrai mot branché dans njWaitVSync, et on relit l'état."""
import contextlib
import functools
import io
import struct
import unittest

from banc import Banc, needs_banc
from common import exe, u32
from test_code_machine import WORK_B, mod, needs_build

KM, VT = 0x8C38D590, 0x8C280B70
TMR, KMRENDER, FENETRE, TEXTE = 0x8C37B636, 0x8C3C57C0, 0x8C1BF30C, 0x8C04B58C
ENTREE, SORTIE, GPU, TEMPS, ETAGE = 0x8C58D144, 0x8C58D148, 0x8C5B92B8, 0x8C45C9E4, 0x8C45C904
US = 1.28                                                    # un pas du compteur


@functools.lru_cache(None)
def outil():
    return mod("chrono180")


@functools.lru_cache(None)
def blocs():
    with contextlib.redirect_stdout(io.StringIO()):
        return outil().blocks(WORK_B / "chrono180", lambda *_: None)


@functools.lru_cache(None)
def image():
    return outil().npc.patched_exe(exe(), blocs())


class Horloge:
    """Images successives : cpu, attente de la puce, gpu, durée entre deux images, en ms."""

    def __init__(self):
        self.b = Banc(image())
        self.b.materiel_factice()
        self.t = 0xFFF80000                                  # le compteur fait un tour pendant l'essai
        self.etat = outil().STATE[0]
        self.km = self.b.r32(KM)

    def appel(self, t):
        self.b.stubs({TMR: t & 0xFFFFFFFF, KMRENDER: 0})
        x = self.b.run(self.km, (1, 2, 3, 4), suite=True)
        assert x.issue == "retour", (x.issue, hex(x.ou))
        return x

    def image(self, cpu=10.0, attente=0.0, gpu=8.0, duree=33.3, logique=2000, dessin=7000):
        p = lambda ms: int(ms * 1000 / US)
        self.t += p(duree)
        self.b.w32(ENTREE, self.t - p(attente))
        self.b.w32(SORTIE, self.t - p(attente) - p(cpu))
        self.b.w32(GPU, p(gpu))
        self.b.poke(TEMPS, struct.pack("<HH", logique, dessin))
        x = self.appel(self.t)
        self.b.figer()
        return x

    def lire(self):
        w = struct.unpack("<34I", self.b.peek(self.etat, 136))
        noms = ("logique", "dessin", "cpu", "attente", "gpu", "image")
        r = {n: (w[17 + 2 * i] * US / 1000 / 30, w[18 + 2 * i] * US / 1000) for i, n in enumerate(noms)}
        return r | {"images": w[15], "perdues": w[16], "pire_image": w[29] * US / 1000 / 30,
                    "pire_cpu": w[30] * US / 1000 / 30, "pire_gpu": w[31] * US / 1000 / 30}


@needs_build
@needs_banc
class Chrono(unittest.TestCase):
    def serie(self, h, n=30, **k):
        for _ in range(n):
            h.image(**k)

    def test_moyennes(self):
        h = Horloge()
        h.image()                                            # la première n'a pas de départ connu
        self.serie(h, 29, cpu=20.0, attente=3.0, gpu=25.0)
        h.image(cpu=26.0, attente=0.0, gpu=31.0, duree=50.0, logique=8000, dessin=15000)
        r = h.lire()
        self.assertEqual((r["images"], r["perdues"]), (30, 1))
        for nom, moyenne, pire in (("cpu", 20.2, 26), ("attente", 2.9, 3), ("gpu", 25.2, 31), ("image", 33.857, 50),
                                   ("logique", 2.2, 8), ("dessin", 7.267, 15)):
            self.assertAlmostEqual(r[nom][0], moyenne, delta=0.02, msg=nom)
            self.assertAlmostEqual(r[nom][1], pire, delta=0.02, msg=nom)

    def test_pire_et_zone(self):
        """WORST garde la pire seconde, et repart à zéro en changeant d'étage."""
        h = Horloge()
        h.image()
        self.serie(h, 30, cpu=40.0, gpu=12.0, duree=50.0)
        self.serie(h, 30, cpu=10.0, gpu=20.0)
        r = h.lire()
        self.assertAlmostEqual(r["pire_cpu"], 40, delta=0.02)
        self.assertAlmostEqual(r["pire_gpu"], 20, delta=0.02)
        self.assertAlmostEqual(r["pire_image"], 50, delta=0.02)
        self.assertEqual(r["perdues"], 0)
        h.b.w32(ETAGE, h.b.r32(ETAGE) + 1)
        self.serie(h, 30, cpu=11.0)
        self.assertAlmostEqual(h.lire()["pire_cpu"], 11, delta=0.02)

    def test_chargement_ignore(self):
        h = Horloge()
        h.image()
        self.serie(h, 10)
        h.image(duree=4000.0, cpu=3900.0)
        self.serie(h, 30)
        r = h.lire()
        self.assertEqual((r["images"], r["perdues"]), (30, 0))
        self.assertLess(r["pire_cpu"], 11)

    def test_kmrender_recoit_ses_arguments(self):
        x = Horloge().image()
        self.assertEqual([tuple(j[1:]) for j in x.journal if j[0] == KMRENDER], [(1, 2, 3, 4)])

    def test_texte(self):
        h = Horloge()
        dessine = h.b.r32(VT)
        h.b.stubs({FENETRE: 0, TEXTE: 0})
        x = h.b.run(dessine, (0x8C001000,), pas=10**6, suite=True)
        self.assertEqual([j[0] for j in x.journal], [FENETRE])   # rien à montrer : seul le rendu d'origine
        h.image()
        self.serie(h, 30, cpu=21.5, gpu=30.2, duree=40.0)
        avant = len(h.image().journal)                       # figer garde le journal des images jouées
        h.b.stubs({FENETRE: 0, TEXTE: 0})
        x = h.b.run(dessine, (0x8C001000,), pas=10**6, suite=True)
        j = x.journal[avant:]
        self.assertEqual((x.issue, [k[0] for k in j]), ("retour", [FENETRE] + [TEXTE] * 4))
        self.assertEqual(j[0][1], 0x8C001000)
        s = h.b.peek(j[-1][1], 64).split(b"\0")[0]           # les quatre lignes passent par le même tampon
        self.assertRegex(s.decode(), r"^\tEWORST  FPS 2[45]\.\d  CPU 21\.[45]  GPU 30\.[12]$")

    def test_n_ecrit_que_son_etat(self):
        """Le jeu ne voit rien : hors pile, une image ne change que l'état de l'afficheur."""
        h = Horloge()
        for _ in range(31):
            h.image()
        a = h.b.peek(0x8C000000, 0xFE0000)
        h.b.stubs({TMR: (h.t + 26000) & 0xFFFFFFFF, KMRENDER: 0})
        h.b.run(h.km, (1, 2, 3, 4), suite=True, ecrits=False)
        b = h.b.peek(0x8C000000, 0xFE0000)
        lo, hi = (x - 0x8C000000 for x in outil().STATE)
        self.assertNotEqual(a[lo:hi], b[lo:hi])
        self.assertTrue(a[:lo] == b[:lo] and a[hi:] == b[hi:])

    def test_place(self):
        o = outil()
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(o.npc.checks(exe(), blocs()))
        a, _v, code, _ = blocs()[0]
        self.assertLessEqual(a + len(code), o.STATE[0])
        self.assertTrue(o.npc.page_starts_empty(o.STATE[0], b"\1" * (o.STATE[1] - o.STATE[0])))
        for x, vieux, neuf, _q in blocs()[1:]:
            self.assertEqual(u32(x), struct.unpack("<I", vieux)[0])
            self.assertTrue(a <= struct.unpack("<I", neuf)[0] < a + len(code))

    def test_patch_newserv_a_jour(self):
        ns = outil().npc._load("newserv_patch")
        d = ns.parse_blob_multi(ns.read_s(outil().NEWSERV_S)[0], WORK_B / "ns180")
        self.assertEqual(d["payload"], blocs()[0][2], "à refaire : tools/dc/chrono180.py newserv")
        self.assertEqual([tuple(h) for h in d["hooks"]],
                         [(x, struct.unpack("<I", v)[0], struct.unpack("<I", n)[0]) for x, v, n, _ in blocs()[1:]])


if __name__ == "__main__":
    unittest.main()
