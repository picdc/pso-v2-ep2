"""Phase 415 : photons du GC (031000 à 02) en piles de 99, conversion des sauvegardes (docs/dc/515-pile-99.md).

Fonctions sous qemu-sh4 ; les noms de l'ancien code (030E42 à 44) restent lisibles."""
import struct
import unittest

import test_banque297 as B
import test_items176 as I
from common import REPO, needs
from test_code_machine import USER, Machine, Script, needs_build, needs_qemu

PMT, RACINE = USER + 0x4000, 0x8C4EB5A4
OBJET, SORTIE = USER + 0x200, USER + 0x240


def outil(g, v, n=0):
    return bytes((3, g, v, 0, 0, n)) + bytes(6)


@needs_qemu
@needs_build
class Regles(unittest.TestCase):
    def test_piles(self):
        """En pile : mésètas, groupes 0 à 8 sauf 2, et 0x10. Banque : la même liste, sans les mésètas. Hauteur : 99 ou 10."""
        img, seg, sym = I.built()
        groupes = [*range(0x13), 0xFF]
        s = Script()
        for g in groupes:
            s.call(0x8C074894, 3, g).data(OBJET, outil(g, 0)).call(0x8C1CD090, OBJET).call(sym["ext415_limite"], g)
        s.call(0x8C074894, 4, 0).call(0x8C074894, 0, 0x10).data(OBJET, bytes((0, 0x10))).call(0x8C1CD090, OBJET)
        *r, meseta, arme, arme_b = Machine(img, {}, seg).run(s)
        en_pile = {0, 1, 3, 4, 5, 6, 7, 8, 0x10}
        for k, g in enumerate(groupes):
            self.assertEqual(r[3 * k:3 * k + 3], [g in en_pile, g in en_pile, 99 if g == 0x10 else 10], hex(g))
        self.assertEqual((meseta, arme, arme_b), (1, 0, 0))

    def test_ajout(self):
        """Ajout à une pile (8C0E7714, ramassage) et contrôle de la pile (8C0E78BC), sur un objet fabriqué."""
        img, seg, _sym = I.built()
        o, vt, compte = USER + 0x400, USER + 0x600, 0x8C0E7640
        cas = [(0x10, 76, 22, 98), (0x10, 98, 1, 99), (0x10, 98, 2, None), (0, 9, 1, 10), (0, 9, 2, None), (0x10, 1, 98, 99)]
        s = Script().w32(vt + 0x90, compte).w32(o + 0x18, vt)
        for g, n, plus, _fin in cas:
            s.data(o + 0x134, bytes((3, 0, g, 0))).w32(o + 0x144, (o + 0x144) ^ n).call(0x8C0E7714, o, plus).call(compte, o)
        s.data(o + 0x134, bytes((3, 0, 0x10, 0)))
        for g, n in ((0x10, 99), (0x10, 100), (0, 10), (0, 11)):
            s.data(o + 0x134, bytes((3, 0, g, 0))).w32(o + 0x144, (o + 0x144) ^ n).call(0x8C0E78BC, o, keep=False)
        m = Machine(img, {0x8C075138: (0, 0)}, seg)
        *r, journal = m.run(s.dump(I.LOG, 32 + 32 * 8))
        self.assertEqual([tuple(r[2 * k:2 * k + 2]) for k in range(len(cas))], [(int(f is not None), f or n) for _g, n, _p, f in cas])
        self.assertEqual(len(I.log_entries(journal)), 2)                       # 100 photons, 11 Monomates


@needs(I.SOURCE, I.GC)
class Fiches(unittest.TestCase):
    def test_groupe(self):
        """17e table d'outils de l'ItemPMT : les fiches mêmes des rangs 030E42 à 44 ; « ???? » reste la 16e."""
        p = I.pmt()
        r = struct.unpack_from("<I", p.d, I.objets.rel(p.d)[0] + 16)[0]
        n, a = struct.unpack_from("<II", p.d, r + 8 * 0x10)
        self.assertEqual((n, a), (3, p.fiches[(3, 14, 0x42)][1]))
        self.assertIn(r + 8 * 0x10 + 4, I.objets.rel(p.d)[1])
        self.assertEqual([p.fiches[(3, 14, 0x42 + k)][0] for k in range(3)], [0x2FF, 0x300, 0x301])

    @needs_qemu
    @needs_build
    def test_lecture(self):
        """Fiche d'un outil et outil d'après son id, sur l'ItemPMT de l'image : tous les outils, comme le lecteur indépendant."""
        img, seg, _sym = I.built()
        p = I.pmt()
        racine, relogs = I.objets.rel(p.d)
        d = bytearray(p.d)
        for o in relogs:
            struct.pack_into("<I", d, o, PMT + struct.unpack_from("<I", d, o)[0])
        outils = {c: a for c, (i, a) in p.fiches.items() if c[0] == 3 and c[1] != 15}
        outils.update({(3, 0x10, k): p.fiches[(3, 14, 0x42 + k)][1] for k in range(3)})
        inconnu = p.fiches[(3, 15, 0)][1]
        hors = [(3, 0x10, 3), (3, 0x11, 0), (3, 15, 0), (3, 14, 0x6B)]
        s = Script().data(PMT, bytes(d)).w32(RACINE, PMT + racine)
        for _t, g, v in [*outils, *hors]:
            s.call(0x8C158520, g, v)
        ids = {0x2FF: (3, 0x10, 0), 0x300: (3, 0x10, 1), 0x301: (3, 0x10, 2)}
        for c, (i, _a) in p.fiches.items():
            if c[0] == 3 and c[1] != 15:
                ids.setdefault(i, c)
        ids[0x7FFF] = (0, 0, 0)
        for i in ids:
            s.w32(SORTIE, 0).call(0x8C158E08, i, SORTIE, keep=False).dump(SORTIE, 4)
        r = Machine(img, {}, seg).run(s)
        n = len(outils) + len(hors)
        self.assertEqual(r[:n], [PMT + a for a in outils.values()] + [PMT + inconnu] * len(hors))
        self.assertEqual([struct.pack("<I", x)[:3] for x in r[n:]], [bytes(c) for c in ids.values()])

    def test_butin(self):
        """Tables de butin : plus aucun rare à l'ancien code."""
        f = I.fichiers()[0]
        for k, d in enumerate(I.afs(f["ITEMRT.AFS"])):
            for v in (0x42, 0x43, 0x44):
                self.assertNotIn(bytes((3, 14, v)), d, k)


def place(k, code, n=0, drapeaux=0):
    """Place k du sac : octets de service propres à la place, objet d'identifiant 0x100 + k."""
    return struct.pack("<4BI12sII", 1, k + 1, k + 2, k + 3, drapeaux, bytes(code[:3]) + bytes((0, 0, n)), 0x100 + k, 0)


def en_banque(code, n, ident=7, octet5=0):
    return struct.pack("<12sIIHH", bytes(code[:3]) + bytes((0, 0, octet5)), ident, 0, n, 1)


@needs_qemu
@needs_build
class Conversion(unittest.TestCase):
    def setUp(self):
        self.img, self.seg, self.sym = B.built()

    def lancer(self, s):
        return Machine(self.img, {}, self.seg).run(s)

    def sac(self, places, tours=1):
        f = USER + 0x800
        s = Script().data(f, (bytes((len(places), 0, 0, 0)) + b"".join(places)).ljust(4 + 30 * 0x1C, b"\0"))
        for _ in range(tours):
            s.call(self.sym["_ext296_sac"], f, keep=False)
        r, = self.lancer(s.dump(f, 4 + 30 * 0x1C))
        return r[0], [r[4 + 0x1C * k:0x20 + 0x1C * k] for k in range(30)]

    def test_sac(self):
        """Sac de 30 : photons convertis et regroupés ; ordre, équipement et identifiants gardés, octets de service à leur place."""
        epee, mono = (0, 1, 0), (3, 0, 0)
        avant = [place(0, epee, 0, 8), place(1, (3, 14, 0x42)), place(2, (3, 14, 0x43)), place(3, (3, 14, 0x42)), place(4, mono, 7),
                 place(5, (3, 14, 0x42)), place(6, (3, 14, 0x45)), place(7, (3, 14, 0x44)), place(8, (3, 14, 0x41)), place(9, (3, 14, 0x43))]
        avant += [place(k, epee) for k in range(10, 30)]
        for tours in (1, 2):
            n, apres = self.sac(avant, tours)
            self.assertEqual(n, 27)
            vus = [(x[8:11], x[13], struct.unpack_from("<I", x, 20)[0], x[4]) for x in apres[:n]]
            self.assertEqual(vus[:7], [(bytes(epee), 0, 0x100, 8), (b"\3\x10\0", 3, 0x101, 0), (b"\3\x10\1", 2, 0x102, 0),
                                       (bytes(mono), 7, 0x104, 0), (b"\3\x0e\x45", 0, 0x106, 0), (b"\3\x10\2", 1, 0x107, 0),
                                       (b"\3\x0e\x41", 0, 0x108, 0)])
            self.assertEqual([x[2] for x in vus[7:]], [0x100 + k for k in range(10, 30)])
            self.assertEqual([x[1:4] for x in apres], [bytes((k + 1, k + 2, k + 3)) for k in range(30)])
            self.assertEqual([x[0] for x in apres], [1] * 27 + [0] * 3)
            self.assertFalse(any(any(x[4:]) for x in apres[27:]))

    def test_sac_pile_pleine(self):
        """Jamais plus de 99 : 60 + 50 restent deux piles. Sac sans photon : rien ne change. Nombre faux : rien n'est touché."""
        n, r = self.sac([place(0, (3, 0x10, 0), 60), place(1, (3, 0x10, 0), 50), place(2, (3, 14, 0x42))])
        self.assertEqual((n, r[0][13], r[1][13]), (2, 61, 50))
        l = [place(k, (3, k, 0), 3) for k in range(5)]
        n, r = self.sac(l)
        self.assertEqual((n, r[:5]), (5, l))
        s = Script().data(USER, bytes((31, 0, 0, 0)) + place(0, (3, 14, 0x42))).call(self.sym["_ext296_sac"], USER, keep=False)
        self.assertEqual(self.lancer(s.dump(USER, 0x20)), [bytes((31, 0, 0, 0)) + place(0, (3, 14, 0x42))])

    def charger(self, objets):
        q = B.Qemu("test_tri")
        q.setUp()
        s = q.remplir(q.depart(), objets).call(0x8C15B6C4, keep=False).call(0x8C15B640, keep=False).call(0x8C15B640, keep=False)
        t, n = q.lancer(s.dump(q.table, 4800).dump(B.N, 4))
        return n, [t[k:k + 24] for k in range(0, 4800, 24)]

    def test_banque(self):
        """Banque pleine, photons dans les deux moitiés : regroupés, les autres objets dans l'ordre ; 150 donnent 99 et 51."""
        l = [B.obj(k) for k in range(200)]
        for k in (3, 70, 199):
            l[k] = en_banque((3, 14, 0x42), 1, k)
        l[10] = en_banque((3, 14, 0x44), 1, 10)
        n, r = self.charger(l)
        self.assertEqual(n, 198)
        self.assertEqual((r[3], r[10]), (en_banque((3, 0x10, 0), 3, 3, 1), en_banque((3, 0x10, 2), 1, 10, 1)))
        self.assertEqual([x for k, x in enumerate(r[:198]) if k not in (3, 10)], [l[k] for k in range(200) if k not in (3, 10, 70, 199)])
        n, r = self.charger([en_banque((3, 14, 0x42), 1, k) for k in range(150)])
        self.assertEqual((n, [struct.unpack_from("<H", x, 20)[0] for x in r[:3]]), (2, [99, 51, 0]))

    def test_banque_sans_photon(self):
        """Aucun photon : table identique à l'octet, trous compris."""
        l = [B.obj(k) for k in range(20)]
        l[5] = B.VIDE
        n, r = self.charger(l)
        self.assertEqual((n, r[:20]), (19, l))

    def test_place(self):
        """Dépôt : 99 moins la pile pour un photon, 99 s'il n'y en a pas ; 10 pour un autre outil."""
        q = B.Qemu("test_tri")
        q.setUp()
        s = q.remplir(q.depart(), [en_banque((3, 0x10, 0), 40), en_banque((3, 0, 0), 4)])
        for c in ((3, 0x10, 0), (3, 0x10, 1), (3, 0, 0), (3, 1, 0)):
            s.data(B.D, bytes(c).ljust(20, b"\0")).call(0x8C15BCB0, B.D)
        # la banque liée seule n'a pas le détour de 8C1CD090 : talon qui rend 1
        r = Machine(q.img, {0x8C1CD090: (1, 0)}, q.seg).run(s)
        self.assertEqual(r, [59, 99, 6, 10])


class Partage(unittest.TestCase):
    def test_entete(self):
        """Un seul en-tête, partagé par liens."""
        for m in ("items176", "banque297", "sauve296"):
            p = REPO / "ext" / m / "include/pile415.h"
            self.assertTrue(p.is_symlink())
            self.assertEqual(p.resolve(), REPO / "ext/pile415/include/pile415.h")


if __name__ == "__main__":
    unittest.main()
