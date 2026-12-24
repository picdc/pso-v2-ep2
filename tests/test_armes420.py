"""Phase 420 : gestes des armes du GC (ext/items176/armes420.cpp ; docs/dc/530). Fonctions sous qemu-sh4."""
import re
import struct
import unittest

import test_items176 as I
from common import REPO, needs, tool
from test_code_machine import USER, Machine, Script, needs_build, needs_qemu

VT = 0x18                                                                   # vtable d'un objet du jeu (TObject_ctor)
ARME, JOUEUR, TAS, SPHERES, ENNEMI = USER, USER + 0x240, USER + 0x1240, USER + 0x1340, USER + 0x13C0
POINT, SORTIE, CLASSE = USER + 0x1500, USER + 0x1540, USER + 0x1580
SLICER, BLADE, CLAW, TWIN, RIFLE, SHOT, SWORD = 0x8C26EF54, 0x8C26E6C0, 0x8C27B9C4, 0x8C27BCBC, 0x8C26EB84, 0x8C26F048, 0x8C26F13C
LISTE, JOUEURS, TOTAL, NOEUD = 0x8C477D40, 0x8C478374, 0x8C47837C, 0x8C4794F0
SRC = REPO / "ext/items176/armes420.cpp"
f32 = lambda x: struct.unpack("<I", struct.pack("<f", x))[0]
flot = lambda b, n: struct.unpack(f"<{n}f", b[:4 * n])


@needs_qemu
@needs_build
class Gestes(unittest.TestCase):
    def machine(self, **talons):
        img, seg, sym = I.built()
        return Machine(img, {a: v for a, v in talons.values()}, seg), sym

    def arme(self, s, vt, groupe, variante, attaque=0):
        s.fill(ARME, 0, 0x240).fill(JOUEUR, 0, 0x1000)
        s.w32(ARME + VT, vt).w8(ARME + 0x136, groupe).w8(ARME + 0x138, variante).w32(ARME + 0x13C, JOUEUR)
        s.data(ARME + 0xE4, struct.pack("<h", 2)).w32(ARME + 0x38, 0xAAAA0000).w32(ARME + 0x1D4, 0xBBBB0000)
        return s.data(JOUEUR + 0x754, struct.pack("<h", attaque))

    def test_installation(self):
        """Seules les armes de la table changent de vtable ; la copie garde les autres places ; un second passage ne change rien."""
        m, sym = self.machine()
        for vt, g, v, change in ((SLICER, 5, 8, 1), (SLICER, 5, 0, 0), (SLICER, 5, 13, 1), (BLADE, 3, 13, 1), (BLADE, 3, 8, 0),
                                 (CLAW, 13, 3, 1), (CLAW, 13, 6, 0), (TWIN, 14, 4, 1), (RIFLE, 7, 9, 1), (RIFLE, 7, 10, 0),
                                 (SHOT, 9, 8, 1), (SWORD, 2, 18, 1), (SWORD, 2, 13, 0)):
            s = self.arme(Script(), vt, g, v)
            for _ in range(2):
                s.call(sym["ext420_pret"], ARME, keep=False).dump(ARME + VT, 4)
            a, b = m.run(s)
            self.assertEqual(a, b)
            self.assertEqual(a != vt, bool(change), (g, v))

    def test_place_vtable(self):
        """Le constructeur du jeu range la vtable à +VT, là où le module la cherche."""
        img, seg, _sym = I.built()
        r = Machine(img, {}, seg).run(Script().fill(TAS, 0, 0x40).call(0x8C0330E4, TAS, 0, keep=False).dump(TAS, 0x40))
        self.assertEqual(struct.unpack_from("<I", r[0], VT)[0], 0x8C26CAA4)

    def test_mouvements(self):
        """Repos puis attaque : bornes du GC atteintes, image par image, dans l'ordre pour G-ASSASSIN'S SABERS."""
        img, seg, sym = I.built()
        etats, = Machine(img, {}, seg).run(Script().call(sym["ext420_etats"]))
        for vt, g, v, repos, fin, repos1 in (
                (CLAW, 13, 3, 8, (0x3555, 0, 0), (0x71C, 0, 0)), (CLAW, 13, 4, 8, (-0x78E3, -0x1C71, 0), (-0x2000, -0x71C, 0)),
                (BLADE, 3, 13, 20, (0x4000, 0x4000, 0), (0x71C, 0, 0)), (RIFLE, 7, 9, 9, (4, 0, 0), (0.5, 0, 0)),
                (SHOT, 9, 8, 6, (0x2000, 0, 0), (0x71C, 0, 0)), (RIFLE, 7, 13, 9, (0x1C71, -0x1555, 0x238E), (0x71C, -0x71C, 0x71C))):
            for n, vus in ((1, repos1), (repos, fin)):
                m = Machine(img, {}, seg)
                s = self.arme(Script(), vt, g, v).call(sym["ext420_pret"], ARME, keep=False)
                s.fill(etats, 0, 12)
                for _ in range(n):
                    s.call(sym["ext420_anime"], ARME, 0, keep=False)
                r, = m.run(s.dump(etats, 12))
                self.assertEqual([round(x, 3) for x in flot(r, 3)], [round(x, 3) for x in vus], (g, v, n))
            m = Machine(img, {}, seg)
            s = self.arme(Script(), vt, g, v).call(sym["ext420_pret"], ARME, keep=False)
            for _ in range(repos):
                s.call(sym["ext420_anime"], ARME, 0, keep=False)
            for _ in range(20):
                s.call(sym["ext420_anime"], ARME, 1, keep=False)
            r, = m.run(s.dump(etats, 12))
            self.assertEqual(flot(r, 3), (0, 0, 0), (g, v))

    def ennemi(self, s, x, z, r=5, ident=0x1000):
        s.fill(ENNEMI, 0, 0x100).w32(ENNEMI + 0x20, ident).w32(ENNEMI + 0xDC, SPHERES).w32(ENNEMI + 0xE0, 1)
        s.fill(SPHERES, 0, 0x2C).w32(SPHERES + 0xC, f32(r)).w32(SPHERES + 0x1C, f32(x)).w32(SPHERES + 0x24, f32(z))
        return s.w32(LISTE, JOUEUR).w32(LISTE + 4, ENNEMI).w32(JOUEURS, 1).w32(TOTAL, 2)

    def test_trajet(self):
        """Une carte vole droit à 19 par image ; elle touche ce qu'elle croise, une fois, puis disparaît ; un mur l'arrête ;
        la portée du GC la termine."""
        img, seg, sym = I.built()
        for x, z, mur, images, coups in ((0, 60, 0, 3, 1), (30, 60, 0, 8, 0), (9, 60, 0, 3, 1), (0, 200, 0, 8, 0), (0, 60, 1, 1, 0)):
            m = Machine(img, {0x8C122AC8: (TAS, False), 0x8C021EF8: (JOUEUR, False), 0x8C074838: (ARME, False), 0x8C02B2A4: (0, False),
                              0x8C054510: (ENNEMI, False), 0x8C011214: (SORTIE if mur else 0, False), CLASSE_COUP: (0, True),
                              0x8C0A8024: (0, False), 0x8C1AB024: (0, False), 0x8C38BA4C: (0, False),
                              0x8C399094: (0, False), 0x8C130718: (0, False)}, seg)
            s = self.arme(Script(), SLICER, 5, 8).fill(TAS, 0, 0x100).fill(POINT, 0, 12)
            s.w32(SORTIE + 4, POINT)
            self.ennemi(s, x, z)
            s.call(sym["ext420_pret"], ARME, keep=False).call(sym["ext420_tir"], ARME, POINT, 0x1555, keep=False)
            s.w32(TAS + 0x34, 0).w32(TAS + 0x38, 0).w32(TAS + 0x3C, f32(1)).w32(TAS + 0x4, 0).dump(TAS + 0x40, 12)   # direction : fsca inconnu de qemu
            for _ in range(images):
                s.call(sym["ext420_vol"], TAS, keep=False).dump(TAS + 4, 2)
            tour, *r = m.run(s.dump(I.LOG, 2048))
            self.assertEqual(struct.unpack("<3i", tour)[::2], (0x1555, 0xC000))
            vus = [struct.unpack("<H", d)[0] & 1 for d in r[:images]]
            touches = [e for e in I.log_entries(r[-1]) if m.stubs[e[0]][0] == CLASSE_COUP]
            self.assertEqual(len(touches), coups, (x, z, mur))
            self.assertEqual(vus, [0] * (images - 1) + [1], (x, z, mur))


    def test_colonnes(self):
        """DARK FLOW : cinq ondes au spécial, arme identifiée, sous un huitième des PV. L'image prêtée est rendue à la destruction."""
        img, seg, sym = I.built()
        LISTE_FX, IDS, GENRES, TEXTURES, MIENNES = 0x8C30DEF4, 0x8C47F8A4, 0x8C2FB91C, USER + 0x1600, USER + 0x1A00
        for type_, identifiee, pv, ondes in ((2, 1, 99, 5), (2, 1, 100, 0), (1, 1, 99, 0), (2, 0, 99, 0)):
            m = Machine(img, {0x8C122AC8: (TAS, False), 0x8C1AB024: (type_, False), 0x8C077440: (identifiee, False), 0x8C054510: (0, False),
                              0x8C38BA4C: (0, False), 0x8C399094: (0, False), 0x8C0A729C: (TAS, True), 0x8C0A79B0: (0, False)}, seg)
            s = self.arme(Script(), SWORD, 2, 18).fill(TAS, 0, 0x100).fill(IDS, 0, 55 * 4).w32(IDS + 7 * 4, 752401)
            s.w32(LISTE_FX, TEXTURES).w32(LISTE_FX + 4, 55).fill(TEXTURES, 0, 55 * 12).w32(TEXTURES + 7 * 12 + 8, 0x1111)
            s.w32(GENRES + 7 * 0x28 + 8, 16).w32(GENRES + 7 * 0x28 + 0x10, f32(4))
            s.w32(ARME + 0x28, MIENNES).w32(MIENNES, MIENNES + 8).w32(MIENNES + 4, 2).fill(MIENNES + 8, 0, 24).w32(MIENNES + 28, 0x2222)
            s.data(JOUEUR + 0x198, struct.pack("<h", 800)).data(JOUEUR + 0x330, struct.pack("<h", pv))
            s.call(sym["ext420_pret"], ARME, keep=False).call(sym["ext420_ondes"], ARME, keep=False)
            s.dump(IDS + 28, 4).dump(TEXTURES + 7 * 12 + 8, 4).dump(I.LOG, 2048).call(sym["ext420_rend"], keep=False)
            image, adresse, journal, *r = m.run(s.dump(IDS + 28, 4).dump(TEXTURES + 7 * 12 + 8, 4).dump(GENRES + 7 * 0x28 + 0x10, 4))
            crees = [e for e in I.log_entries(journal) if m.stubs[e[0]][0] == 0x8C0A729C]
            self.assertEqual(len(crees), ondes, (type_, identifiee, pv))
            self.assertEqual([image, adresse, *r], ([785591, 0x2222] if ondes else [752401, 0x1111]) + [752401, 0x1111, f32(4)])


    def test_rayon(self):
        """DARK METEOR : au spécial, une nappe de dix points, longue de 200 en quatre images ; elle touche une fois, puis disparaît."""
        img, seg, sym = I.built()
        talons = {0x8C122AC8: (TAS, False), 0x8C1AB024: (2, False), 0x8C077440: (1, False), 0x8C054510: (ENNEMI, False),
                  0x8C021EF8: (JOUEUR, False), 0x8C074838: (ARME, False), 0x8C02B2A4: (0, False), CLASSE_COUP: (0, True),
                  0x8C38BA4C: (0, False), 0x8C399094: (0, False), 0x8C075BF0: (0, False)}
        m = Machine(img, talons, seg)
        s = self.arme(Script(), SHOT, 9, 8).fill(TAS, 0, 0x200)
        self.ennemi(s, 0, 150)
        s.call(sym["ext420_pret"], ARME, keep=False).call(sym["ext420_ondes"], ARME, keep=False)
        s.w32(TAS + 0x1C + 160 + 60 + 24 + 8, f32(1))                       # direction : fsca inconnu de qemu
        for _ in range(5):
            s.call(sym["ext420_rayon"], TAS, keep=False)
        s.dump(TAS + 0x1C, 160).dump(TAS + 4, 2).dump(I.LOG, 2048)
        for _ in range(40):
            s.call(sym["ext420_rayon"], TAS, keep=False)
        points, vit, journal, mort = m.run(s.dump(TAS + 4, 2))
        self.assertEqual([round(struct.unpack_from("<f", points, 32 * k + 8)[0]) for k in range(5)], [200] * 5)
        self.assertEqual([struct.unpack_from("<I", points, 32 * k + 28)[0] for k in range(5)], [0x408840, 0x5640FF40] * 2 + [0x408840])
        self.assertEqual((vit[0] & 1, mort[0] & 1), (0, 1))
        self.assertEqual(len([e for e in I.log_entries(journal) if m.stubs[e[0]][0] == CLASSE_COUP]), 1)


CLASSE_COUP = 0x8C07669C                                                    # TItemWeapon_apply_hit


@needs(I.SOURCE, I.GC)
class Donnees(unittest.TestCase):
    def test_portees(self):
        """Portées du tableau : celles de l'ItemPMT du GC."""
        it, w = tool("items176"), tool("weapon146")
        C = w.converters(REPO)
        gc = C["itempmt"].parse(C["prs"].decompress((I.GC / "ItemPMT.prs").read_bytes()), True)
        R = C["itempmt"].blob_elements(gc, "weapon_range")
        noms = dict(re.findall(r"\b([A-Z_0-9]+) = (\d+)", SRC.read_text()))
        code = {(g, k): c for c, _v, g, k in it.WEAPONS + it.LATE_WEAPONS + it.MONTAGUE + it.ROSE}
        n = 0
        for g, k, portee in re.findall(r"^    \{ (G_SLICER|G_RIFLE), (\w+), (?:HAND|\d+), \d+, (\d+),", SRC.read_text(), re.M):
            c = code[(5 if g == "G_SLICER" else 7, int(noms.get(k, k)))]
            self.assertEqual(R[c][0], float(portee), (g, k))
            n += 1
        self.assertEqual(n, 12)
        self.assertEqual(R[0x93][0], 150.0)

    def test_fiche_des_colonnes(self):
        """La fiche de particule écrite dans le module est celle du GC (0x1DA)."""
        img, seg, sym = I.built()
        r, = Machine(img, {}, seg).run(Script().dump(sym["ext420_fiche"], 0x98))
        gc = (I.GC / "particleentry.dat").read_bytes()[0x1DA * 0x98:][:0x98]
        self.assertEqual(struct.unpack("<30I", r[16:0x88]), struct.unpack(">30I", gc[16:0x88]))
        self.assertEqual(r[0x88:], gc[0x88:])

    def test_seconds_objets(self):
        """Les armes qui lancent ou tiennent un second objet en ont un dans leur fichier."""
        it = tool("items176")
        self.assertLessEqual({138, 139, 140, 141, 174, 191, 194, 196, 198}, it.SECOND)


if __name__ == "__main__":
    unittest.main()
