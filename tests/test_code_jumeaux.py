"""Phase 180, lots 2 et 3 (docs/dc/301) : le filet des optimisations laisse passer l'original et refuse un jeu abîmé."""
import concurrent.futures
import struct
import unittest
from unittest import mock

import jumeaux as J
import profil
from banc import needs_banc
from common import BASE, exe

MURS, SOL = 0x8C011960, 0x8C011B94                           # csn_vector_test_cell_polys, csn_under_test_cell_polys
PLACE = 0x8C298280                                           # zone libre, début d'une page passé
ENTREES = {MURS: dict(ret=1, bruit=((4, 0, 3, 30.0), (5, 0, 3, 30.0), (6, 0x2155, 0, 0)), tours=40),
           SOL: dict(ret=1, bruit=((4, 0, 3, 30.0), (5, 0x1C, 0, 0)), tours=40)}
FOULES = ("zone4-foule-3pnj", "zone8-foule-3pnj", "ville-3pnj", "zone6-foule-3pnj")
TAMPON = (0x8C4FA8F1, 0x8C4FC8F1)                            # copie de la zone libre par la saisie japonaise (docs/dc/290 §5)
PRODUIT = 0x8C391530                                         # njInnerProduct(r4, r5) -> fr0, avec fipr
SOMME = struct.pack("<16H", 0xE004, 0xF048, 0xF458, 0xF146, 0xF556, 0xE008, 0xF246, 0xF656, 0xF042, 0xF152, 0xF010, 0xF262,
                    0xF020, 0x000B, 0x0009, 0x0009)          # le même produit, avec fmul et fadd
needs_scenes = unittest.skipUnless(profil.table() and len(profil.presentes()) == len(profil.table()),
                                   f"scènes absentes : {profil.SCENES}")


def poser(*morceaux):
    i = bytearray(exe())
    for a, b in morceaux:
        i[a - BASE:a - BASE + len(b)] = b
    return bytes(i)


def saut(a):
    return struct.pack("<4HI", 0xD001, 0x402B, 9, 9, a)      # mov.l, jmp @r0, nop, nop, adresse ; en début de fonction alignée


def deplacee(attente=0):
    """MURS copiée dans la zone libre, avec un saut à l'ancienne place ; attente : tours de boucle perdus à chaque appel."""
    boucle = struct.pack("<8HI", 0x9000 | 4, 0x4010, 0x8BFD, 0xD002, 0x402B, 9, attente, 9, PLACE + 32) if attente else b""
    c = boucle + bytes(32 - len(boucle)) + J.copie(MURS) if attente else J.copie(MURS)
    return poser((PLACE, c), (MURS, saut(PLACE)))


def mutant_vu(fn, code):
    try:
        return any(J.ombre(nom, fn, code, images=2, **ENTREES[fn])[1] for nom in FOULES)
    except RuntimeError:                                     # la scène elle-même ne va plus au bout
        return True


@needs_banc
@needs_scenes
class Scenes(unittest.TestCase):
    def test_couts_exacts(self):
        """L'original rend toujours le même coût, au cycle près : sinon les mesures ne valent rien."""
        ref = profil.table()
        for nom, (lo, de) in profil.toutes(list(ref), j=2).items():
            self.assertEqual((lo, de), (int(ref[nom]["logique"]), int(ref[nom]["dessin"])), nom)

    def test_code_d_origine(self):
        """Les scènes contiennent le code vierge aux endroits mesurés."""
        for nom in profil.table():
            r = profil.lire(nom)
            for a in (MURS, SOL, profil.LOGIQUE, profil.DESSIN, 0x8C0529A4, 0x8C10C8C0, 0x8C3C57C0):
                k = a - 0x8C000000
                self.assertEqual(r[k:k + 64], exe()[a - BASE:a - BASE + 64], f"{nom} {a:08X}")

    def test_scenes_variees(self):
        noms = " ".join(profil.table())
        for m in ("ville", "zone2", "zone4", "zone6", "zone8", "boss", "foule", "entree", "0pnj", "3pnj"):
            self.assertIn(m, noms)


@needs_banc
@needs_scenes
class Jumeaux(unittest.TestCase):
    def test_fonction_deplacee_acceptee(self):
        """Un changement sans effet passe : la même fonction, ailleurs en mémoire."""
        for nom in FOULES[:2]:
            self.assertIsNone(J.jumeaux(nom, deplacee(), 60, [TAMPON]))

    def test_defauts_vus(self):
        """Une instruction changée : déplacement, animation, choix de cible, caméra, dessin."""
        for a, avant, apres in ((0x8C044804, None, None), (0x8C021934, None, None), (0x8C0A1D62, None, None), (0x8C031722, None, None)):
            w = struct.unpack_from("<H", exe(), a - BASE)[0]
            m = w ^ 0x0200 if w >> 8 in (0x89, 0x8B, 0x8D, 0x8F) else w ^ 1 if w >> 12 == 0xF else w ^ 4
            self.assertIsNotNone(J.jumeaux(FOULES[0], poser((a, struct.pack("<H", m))), 25), f"{a:08X}")

    def test_dernier_bit_vu(self):
        """Le cas le plus fin : njInnerProduct sans fipr, donc un arrondi différent d'un bit."""
        self.assertIsNotNone(J.jumeaux("zone2-foule-3pnj", poser((PLACE, SOMME), (PRODUIT, saut(PLACE))), 25, [TAMPON]))

    def test_budget(self):
        """Même résultat mais plus lent : refusé."""
        dit = []
        ref = {FOULES[0]: profil.table()[FOULES[0]]}
        with mock.patch.object(profil, "table", lambda: ref):
            self.assertEqual(J.verifier(deplacee(), list(ref), 10, [TAMPON], 1, dit.append), 0, dit)
            self.assertEqual(J.verifier(deplacee(20000), list(ref), 10, [TAMPON], 1, dit.append), 1, dit)
        self.assertIn("trames égales", dit[1])


@needs_banc
@needs_scenes
class Ombre(unittest.TestCase):
    def test_copie_acceptee(self):
        for fn, k in ENTREES.items():
            for nom in FOULES:
                cas, ecarts, premier = J.ombre(nom, fn, J.copie(fn), images=2, **k)
                self.assertGreater(cas, 150)
                self.assertEqual(ecarts, 0, premier)

    def test_mutations(self):
        """Chaque instruction abîmée est vue, sauf celles qui ne changent rien avec les cartes du jeu (docs/dc/301 §5)."""
        sans_effet = {MURS: {0x8C011992, 0x8C011A22}, SOL: {0x8C011BF2, 0x8C011C62, 0x8C011D1C, 0x8C011D36, 0x8C011DA4}}
        for fn, k in ENTREES.items():
            l = list(J.mutants(fn, J.executees(FOULES[0], fn, **k)))
            n = len(l)
            with concurrent.futures.ProcessPoolExecutor(2, profil.FORK) as ex:
                vus = list(ex.map(mutant_vu, [fn] * n, [c for _d, c in l]))
            survit = {fn + d for (d, _c), vu in zip(l, vus) if not vu}
            self.assertGreater(n, 50)
            self.assertLessEqual(survit, sans_effet[fn], {f"{x:08X}" for x in survit})

    def test_fipr_remplacee_vue(self):
        """fipr changée en rien d'autre qu'une somme ordinaire : arrondi différent sur console, donc refusé (docs/dc/301 §4)."""
        cas, ecarts, _p = J.ombre(FOULES[0], PRODUIT, SOMME, ret=2, images=1)
        self.assertGreater(cas, 1000)
        self.assertGreater(ecarts, cas // 2)
        self.assertEqual(J.ombre(FOULES[0], PRODUIT, J.copie(PRODUIT), ret=2, images=1)[1], 0)


if __name__ == "__main__":
    unittest.main()
