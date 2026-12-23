"""Phase 373 (docs/dc/473-classes-gc-modeles.md) : modèles et textures de HUcaseal, FOmar et RAmarl (tools/dc/modeles373.py)."""
import functools
import random
import struct
import unittest

from common import CDI, REPO, needs, tool

GC = REPO / "disc" / "extract" / "files"
RELINK = REPO / "decomp" / "build" / "relink" / "dp_address.relink.bin"
donnees = needs(GC / "PsoV3.dol", GC / "plKbdy00.nj", RELINK)


@functools.lru_cache(None)
def outils():
    m = tool("modeles373")
    p = tool("ply243")
    dol = (GC / "PsoV3.dol").read_bytes()
    return m, m.Dol(dol, p.dol_read), dol, p


def triangles(m, x):
    b = m.njcm(x)
    w = m.nj.CnkWalker(b, True)
    w.walk_object(0)
    return [sorted(m.cle(t) for t in tr if m.utile(t)) for o in sorted(v[1] for v in w.seen if isinstance(v, tuple) and v[0] == "p")
            for *_x, tr in m.blocs_bandes(b, o)]


class Bandes(unittest.TestCase):
    def test_au_hasard(self):
        """Mêmes triangles, même sens, quelles que soient les arêtes (fonction qui se contrôle elle-même)."""
        m, r = tool("modeles373"), random.Random(373)
        for _ in range(40):
            n = r.randrange(4, 12)
            t = [tuple((v, v * 7, v * 3) for v in r.sample(range(n), 3)) for _k in range(r.randrange(1, 25))]
            s = m.bandes(t)
            self.assertEqual(sorted(m.cle(x) for neg, v in s for x in m.deplier(v, neg)), sorted(map(m.cle, t)))


@donnees
class Modeles(unittest.TestCase):
    def test_bandes_du_corps(self):
        """Corps de FOmar : triangles inchangés, sommets inchangés (les proportions les mélangent), fichier plus court."""
        m, _d, _dol, _p = outils()
        x = (GC / "plKbdy00.nj").read_bytes()
        y = m.raccourcir(x)
        self.assertLess(len(m.njcm(y)), len(m.njcm(x)) - 300)
        self.assertEqual(triangles(m, x), triangles(m, y))

        def sommets(z):
            b = m.njcm(z)
            w = m.nj.CnkWalker(b, True)
            w.walk_object(0)
            out = []
            for o in sorted(v[1] for v in w.seen if isinstance(v, tuple) and v[0] == "v"):
                e = o
                while struct.unpack_from(">I", b, e)[0] & 0xFF != 0xFF:
                    e += 4 + 4 * (struct.unpack_from(">I", b, e)[0] >> 16)
                out.append(b[o:e])
            return out
        self.assertEqual(sommets(x), sommets(y))
        self.assertEqual(m.nj.convert(y)[1]["NJCM"]["pointers_not_in_pof0"], 0)

    def test_tranche(self):
        """Toute coiffure ou tête tient dans la tranche de 0x9500 octets d'un joueur."""
        m, _d, _dol, _p = outils()
        k = {f"{n}{i:02}": (GC / f"plK{n}{i:02}.nj").read_bytes() for n in ("hai", "cap") for i in range(10)}
        k.update({n: (GC / f"plK{n}.nj").read_bytes() for n in ("bdy00", "hed00")})
        log = []
        k = m.alleger(k, log.append)
        for i in range(10):
            self.assertLess(sum(m.place(k[n]) for n in ("bdy00", "hed00", f"hai{i:02}", f"cap{i:02}")), m.TRANCHE, i)
        self.assertEqual([x.split(" :")[0].strip() for x in log[:-1]], ["coiffure 8"], "une seule coiffure perd des sommets")

    @needs(CDI)
    def test_smp_rel(self):
        """plAsmp.rel (HUmar) du GC, converti : le fichier du DC à l'octet."""
        m, _d, _dol, _p = outils()
        iso = tool("cdi_iso").CdiIso(str(CDI))
        self.assertEqual(m.smp_rel((GC / "plAsmp.rel").read_bytes()), iso.read_file("/PSO/PLASMP.REL"))

    def test_petits_modeles(self):
        """Les petits modèles pris dans plZsmpnj.afs vont avec les corps et les têtes (sept proportions). Décalés d'un, refusés."""
        m, d, _dol, _p = outils()
        z = m.afs.read((GC / "plZsmpnj.afs").read_bytes()).files
        ligne = m.modeles(d)
        for c, (g, _l) in m.CLASSES.items():
            lire = lambda k: (GC / f"pl{g}{k}.nj").read_bytes()
            tetes = [lire(f"hed{i:02}") for i in range(max(ligne[c]["opt"][3], 1))]
            a, n = m.PETITS_GC[c]
            m.controle_petits(z[a:a + n], tetes, lire("bdy00"), g)
            m.controle_petits(z[a:a + n], tetes, m.raccourcir(lire("bdy00")), g)
            with self.assertRaises(SystemExit):
                m.controle_petits(z[a - 1:a - 1 + n], tetes, lire("bdy00"), g)

    def test_textures_presentes(self):
        """Chaque costume, peau, visage et section demande une texture de l'archive (18 costumes, 25 peaux)."""
        m, d, _dol, _p = outils()
        ligne = m.modeles(d)
        self.assertEqual([ligne[c]["opt"][:5] for c in (9, 10, 11)], [(0, 25, 0, 5, 0), (18, 4, 5, 0, 10), (18, 4, 5, 0, 10)])
        self.assertEqual([len(m.noms_afs(d, c)) for c in (9, 10, 11)], [386, 321, 333])
        for c in (9, 10, 11):
            m.controle_noms(c, ligne[c], m.noms_afs(d, c))

    def test_apparences(self):
        """Phase 400 : Flowen et Elly tiennent dans la tranche ; textures présentes ; dix coiffures et cinq têtes, toutes la même."""
        m, d, dol, p = outils()
        s = m.source(RELINK.read_bytes(), dol, p.dol_read)
        for c, l, n in ((13, "R", 17), (12, "S", 16)):
            noms, g = m.noms_afs(d, c), m.CLASSES[c][0]
            self.assertEqual(len(noms), n)
            m.controle_noms(c, m.modeles(d)[c], noms)
            self.assertLess(sum(m.place((GC / f"pl{g}{k}.nj").read_bytes()) for k in ("bdy00", "hed00", "hai00")), m.TRANCHE)
            for t, k, v in (("hai", 10, "hai00"), ("hed", 5, "hed00")):
                c2 = s.split(f"void *{t}{l}[{k}] = {{")[1].split("};")[0]
                self.assertEqual(c2.count(f'"pl{l}{v}.nj"'), k)

    def test_tables(self):
        """Lignes 0 à 13 : celles du jeu. Lignes neuves : nombres et bases des petits modèles à la suite."""
        m, _d, dol, p = outils()
        exe = RELINK.read_bytes()
        s = m.source(exe, dol, p.dol_read)
        u = lambda a, n: struct.unpack_from(f"<{n}I", exe, a - m.LOAD)

        def table(nom):
            c = s.split(f"void *{nom}[")[1].split("{\n")[1].split("};")[0]
            return [x.strip().removeprefix("(void *)") for x in c.replace("\n", " ").split(",") if x.strip()]
        for nom, a, large in (("ext373_modeles", m.DC_MODELES, 11), ("ext373_platex", m.DC_PLATEX, 4), ("ext373_smp", m.DC_SMP, 1),
                              ("ext373_bml", m.DC_BML, 1), ("ext373_nombres", m.DC_NOMBRES, 1), ("ext373_bases", m.DC_BASES, 1),
                              ("ext373_ptinfo", m.DC_PTINFO, 1), ("ext373_tailles", m.DC_TAILLES, 1)):
            t = table(nom)
            self.assertEqual(len(t), 19 * large, nom)
            self.assertEqual([int(x, 16) for x in t[:14 * large]], list(u(a, 14 * large)), nom)
        self.assertEqual([int(x, 16) for x in table("ext373_nombres")[14:]], [6, 2, 2, 2, 2])
        self.assertEqual([int(x, 16) for x in table("ext373_bases")[14:]], [280, 322, 336, 350, 364])
        self.assertIn("long ext373_nombre = 378;", s)
        ch = table("ext373_cheveux")
        self.assertEqual(len(ch), 4 * (22 + 14 + 1))
        self.assertEqual([int(x, 16) for x in ch[:88]], list(u(m.DC_CHEVEUX, 88)))
        cles = [int(x, 16) & 0xFF for x in ch[::4]]
        self.assertEqual(cles, sorted(cles), "8C07B630 s'arrête à la première classe plus grande")


if __name__ == "__main__":
    unittest.main()
