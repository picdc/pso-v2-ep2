"""Phase 441 (doc 573) : un objet qui tombe cherche le sol de 300 plus haut, comme au GC. Vraie fonction sous qemu, et cartes de l'épisode 1."""
import struct
import unittest

import test_donnees_lecture as L
from common import exe, needs
from test_code_machine import LOG, STACK, USER, Machine, Script, needs_build
from test_regles28x import ext

TOMBER, SOUS = 0x8C074148, 0x8C011290                        # item_object_drop_to_floor, csnVecterUnder
MASQUE = 0x41
f32 = lambda x: struct.unpack("<I", struct.pack("<f", x))[0]


@needs_build
class Chute(unittest.TestCase):
    def tombe(self, img, seg, y, sol=None):
        """(point de départ de la recherche, masque, hauteur finale) ; sol : hauteur du plancher trouvé."""
        o, hit, tri = USER, USER + 0x400, USER + 0x500
        s = Script().w32(o + 0x3C, f32(120.0)).w32(o + 0x40, f32(y)).w32(o + 0x44, f32(-7.0)).w32(hit + 4, tri)
        s = s.w32(tri + 4, f32(sol or 0.0)).call(TOMBER, o, keep=False)
        s = s.dump(LOG, 0x40).dump(STACK[1] - 0x400, 0x400).dump(o + 0x40, 8)
        log, pile, fin = Machine(img, {SOUS: (0 if sol is None else hit, False)}, seg).run(s)
        _k, r4, r5 = struct.unpack_from("<3I", log, 32)         # log_entries masque les adresses de pile
        return struct.unpack_from("<3f", pile, r4 - STACK[1] + 0x400), r5, struct.unpack_from("<f", fin)[0]

    def test_depart_de_la_recherche(self):
        img, seg, _sym = ext("items176")
        for y in (0.0, 40.0, -12.5):
            self.assertEqual(self.tombe(img, seg, y), ((120.0, y + 300, -7.0), MASQUE, y))
            self.assertEqual(self.tombe(exe(), {}, y), ((120.0, y + 100, -7.0), MASQUE, y))           # le jeu d'origine : un plancher à 120 est manqué

    def test_pose_sur_le_plancher(self):
        img, seg, _sym = ext("items176")
        self.assertEqual(self.tombe(img, seg, 0.0, 120.0)[2], 126.0)


@needs(L.CDI)
class Cartes(unittest.TestCase):
    def test_episode_1_inchange(self):
        """Aucun point des cartes d'origine n'a un second sol entre 100 et 300 : rien n'y change de place."""
        d, vus = L.disque(), 0
        for n in sorted(x for x in d.noms if x.startswith("SCENE/") and x.endswith("C.REL")):
            s = L.Sol(d.lire(n))
            for i, j in s.grille:
                for a in (8, 24, 40, 56):
                    for b in (8, 24, 40, 56):
                        x, z = i * s.PAS + a, j * s.PAS + b
                        vus += 1
                        self.assertEqual(s.sous(x, 100, z, MASQUE), s.sous(x, 300, z, MASQUE), (n, x, z))
        self.assertGreater(vus, 10000)


if __name__ == "__main__":
    unittest.main()
