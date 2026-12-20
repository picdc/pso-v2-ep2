"""Phase 170 (docs/dc/290) : PNJ équipiers et patchs de PSO solo enhancement, joués par le vrai code du jeu.

Banc : pso-ram.bin (en ville, hors ligne, un joueur), un PNJ créé par la vraie commande 6x69, puis des images entières
de la tâche principale (TMainTask_run_task). L'original sert de témoin : chaque comportement doit y manquer."""
import functools
import io
import contextlib
import struct
import unittest

from banc import ARENA, Banc, needs_banc
from common import BASE, DECOMP, REPO, exe, u32
from test_code_machine import WORK_B, mod, needs_build, quiet

T69, AI_VT, TACHE, PRINCIPALE = 0x8C2F9178, 0x8C275078, 0x8C03373C, 0x8C45C9C8
JOUEURS, DIFF, ETAGE = 0x8C42D92C, 0x8C480EC0, 0x8C45C904
MODELES = DECOMP.parent / "pso-v2-solo-playground" / "data" / "npcplayerchar.dat"
MATE, FLUID, LUNE = 0, 1, 4
SANS_TECH = 0x40
MORT, DEBOUT = 15, 1


@functools.lru_cache(None)
def outil():
    return mod("npc170")


@functools.lru_cache(None)
def blocs(patchs, atomiseurs=3):
    with contextlib.redirect_stdout(io.StringIO()):
        return outil().blocks(list(patchs), WORK_B / f"npc170-{atomiseurs}", atomiseurs, lambda *_: None)


@functools.lru_cache(None)
def image(*patchs, atomiseurs=3):
    return outil().patched_exe(exe(), blocs(patchs, atomiseurs))


def params(modele):
    return u32(0x8C317898 + 0x28 * modele + 4)


class Scene:
    """Une partie à un joueur, PNJ compris."""

    def __init__(self, img=None, diff=0):
        self.b = Banc(img)
        self.b.materiel_factice()
        self.b.w32(DIFF, diff)
        self.moi = self.b.r32(JOUEURS)

    def run(self, a, *args, fargs=()):
        x = self.b.run(a, args, fargs, pas=10**8, suite=True, ecrits=False)
        assert x.issue == "retour", f"{a:08X} : {x.issue} en {x.ou:08X}"
        return x.r[0]

    def images(self, n=1):
        for _ in range(n):
            self.run(TACHE, PRINCIPALE)

    def s16(self, a):
        return struct.unpack("<h", self.b.peek(a, 2))[0]

    def pnj(self, modele, place=1, mode=0):
        self.b.poke(0x8C4E8C54, MODELES.read_bytes()[80 * modele:80 * modele + 80])
        self.b.w32(0x8C4E8CA4, 1)                            # gabarit déjà lu : pas de disque sur le banc
        self.b.poke(ARENA, struct.pack("<BBHHHhh", 0x69, 3, 0, 0, place, mode, modele))
        self.run(self.b.r32(T69), ARENA)
        p = self.b.r32(JOUEURS + 4 * place)
        self.b.w32(p + 0xBC4, 0)                             # modèle 3D : idem
        return p

    def ia(self):
        """Les TNpcPlayer vivants."""
        m, o, out = self.b.peek(0x8C600000, 0xA00000), 0, []
        while (o := m.find(struct.pack("<I", AI_VT), o)) >= 0:
            a = 0x8C600000 + o - 0x18
            if not o % 4 and self.b.r32(a + 0x10) == self.b.r32(0x8C45C984):
                out.append(a)
            o += 4
        return out

    def nouvelle_ia(self):
        """Comme à chaque arrivée dans une zone : les IA meurent, TNpcPlayerCtrl les recrée."""
        for n in self.ia():
            self.b.poke(n + 4, struct.pack("<H", self.s16(n + 4) | 1))
        self.run(0x8C0331E4, self.b.r32(0x8C45C984))
        self.run(0x8C110BA8, self.run(0x8C18E3B4, 0x100), self.b.r32(0x8C45C984))

    def sac(self, p):
        """{(type, genre, variante): nombre}, sans les identifiants."""
        n = self.run(0x8C16B0F4, self.b.r32(p + 0xBC8), ARENA + 0x1000)
        d = self.b.peek(ARENA + 0x1000, 28 * n)
        return {tuple(d[k + 8:k + 11]): d[k + 13] for k in range(0, len(d), 28)}

    def pile(self, p, genre):
        return next((n for (t, g, _v), n in self.sac(p).items() if (t, g) == (3, genre)), 0)

    def user(self, p, genre, n):
        """Retire n outils du genre, par la vraie fonction (une pile à zéro est détruite)."""
        i = self.run(0x8C02445C, p, 3, genre)
        self.run(0x8C16AEC8, self.b.r32(p + 0xBC8), p, i, n)
        self.run(0x8C0331E4, self.b.r32(self.b.r32(p + 0xBC8) + 0x1AC))

    def sur_le_terrain(self, *pnj, distance=20.0):
        """Étage 1 (le décor reste celui de la ville), PNJ devant le joueur."""
        self.b.w32(ETAGE, 1)
        x, y, z = struct.unpack("<3f", self.b.peek(self.moi + 0x3C, 12))
        self.b.w32(self.moi + 0x37C, 1)
        for p in pnj:
            self.b.w32(p + 0x37C, 1)
            self.b.poke(p + 0x3C, struct.pack("<3f", x, y, z + distance))
            self.b.poke(p + 0x324, struct.pack("<3f", x, y + 8, z + distance))
        self.images(2)

    def tuer(self, p):
        self.run(0x8C1E92F4, p, MORT, 5)                     # player_phase_dispatch(mort, envoi)

    def phase(self, p):
        return self.s16(p + 0x30A)

    def pv(self, p, v=None):
        if v is None:
            return self.s16(p + 0x330)
        self.run(0x8C04AB34, p, v)

    def max_pv(self, p):
        return self.s16(p + 0x198)

    def jusqu_a(self, cond, n=600):
        for k in range(n):
            if cond():
                return k
            self.images()
        return None


def scene(*patchs, diff=0, atomiseurs=3):
    return Scene(image(*patchs, atomiseurs=atomiseurs) if patchs else None, diff)


needs = [needs_build, needs_banc, unittest.skipUnless(MODELES.exists(), "absent : npcplayerchar.dat")]


def pret(c):
    for d in needs:
        c = d(c)
    return c


@pret
class Reserve(unittest.TestCase):
    def test_creation(self):
        self.assertEqual(self.creer(scene()), 0)
        self.assertEqual(self.creer(scene("equipiers")), 3)
        self.assertEqual(self.creer(scene("equipiers", atomiseurs=0)), 0)
        self.assertEqual(self.creer(scene("equipiers", atomiseurs=10)), 10)

    def creer(self, s):
        return s.pile(s.pnj(10), LUNE)

    def vider(self, s, p):
        """Mates et fluids épuisés sauf un du premier genre, plus d'atomiseur."""
        for g in (MATE, FLUID, LUNE):
            if n := s.pile(p, g):
                s.user(p, g, n)
            self.assertEqual(s.pile(p, g), 0)

    def test_retour_en_ville(self):
        """Tous les modèles, toutes les difficultés : vidé, puis arrivée en ville : le sac du départ."""
        for diff in range(4):
            s = scene("equipiers", diff=diff)
            for modele in range(64):
                with self.subTest(diff=diff, modele=modele):
                    p = s.pnj(modele)
                    avant = s.sac(p)
                    utiles = {k: n for k, n in avant.items() if n or k[0] != 3}
                    self.vider(s, p)
                    s.nouvelle_ia()
                    s.images(2)
                    apres = s.sac(p)
                    self.assertEqual({k: n for k, n in apres.items() if n or k[0] != 3}, utiles)
                    s.run(0x8C111630)                        # destroy_npc_players
                    s.images(2)

    def test_pile_entamee(self):
        s = scene("equipiers")
        p = s.pnj(10)
        s.user(p, MATE, 7)
        self.assertEqual(s.pile(p, MATE), 3)
        s.nouvelle_ia()
        s.images(2)
        self.assertEqual(s.pile(p, MATE), 10)

    def test_une_fois_par_arrivee(self):
        """Pas de réserve sans fond en ville : seulement à l'arrivée."""
        s = scene("equipiers")
        p = s.pnj(10)
        s.images(2)
        s.user(p, MATE, 7)
        s.images(20)
        self.assertEqual(s.pile(p, MATE), 3)

    def test_pas_sur_le_terrain(self):
        for patchs, zone in (((), 0), (("equipiers",), 1)):
            s = scene(*patchs)
            p = s.pnj(10)
            s.user(p, MATE, 7)
            if zone:
                s.sur_le_terrain(p)
            s.nouvelle_ia()
            s.images(3)
            self.assertEqual(s.pile(p, MATE), 3)


@pret
class Reanimation(unittest.TestCase):
    def jouer(self, s, *pnj, distance=20.0, n=600):
        s.sur_le_terrain(*pnj, distance=distance)
        s.tuer(s.moi)
        self.assertIsNotNone(s.jusqu_a(lambda: s.phase(s.moi) == MORT, 5))
        return s.jusqu_a(lambda: s.phase(s.moi) == DEBOUT, n)

    def test_original(self):
        s = scene()
        self.assertIsNone(self.jouer(s, s.pnj(10)))
        self.assertEqual(s.pv(s.moi), 0)

    def test_ranime(self):
        s = scene("equipiers")
        p = s.pnj(10)
        self.assertIsNotNone(self.jouer(s, p))
        self.assertEqual(s.pv(s.moi), s.max_pv(s.moi))
        self.assertEqual(s.pile(p, LUNE), 2)
        self.assertEqual(s.b.r32(0x8C42D82C), 0, "fenêtre de retour encore là")
        self.assertFalse(s.b.r32(s.moi + 0x350) & 0x200, "commandes du joueur encore bloquées")

    def test_de_loin(self):
        """Il court vers le meneur tombé avant de se servir de l'atomiseur."""
        s = scene("equipiers")
        p = s.pnj(10)
        self.assertIsNotNone(self.jouer(s, p, distance=110.0, n=900))
        x, _y, z = struct.unpack("<3f", s.b.peek(p + 0x3C, 12))
        u, _v, w = struct.unpack("<3f", s.b.peek(s.moi + 0x3C, 12))
        self.assertLess((x - u) ** 2 + (z - w) ** 2, 46.0 ** 2)

    def test_ultime(self):
        """Règle du jeu gardée : 1 PV en Ultimate hors quête."""
        s = scene("equipiers", diff=3)
        self.assertIsNotNone(self.jouer(s, s.pnj(10)))
        self.assertEqual(s.pv(s.moi), 1)

    def test_trois_pnj_un_atomiseur(self):
        s = scene("equipiers")
        pnj = [s.pnj(m, k + 1) for k, m in enumerate((10, 4, 20))]
        self.assertIsNotNone(self.jouer(s, *pnj))
        self.assertEqual(sorted(s.pile(p, LUNE) for p in pnj), [2, 3, 3])

    def test_jusqu_au_dernier(self):
        s = scene("equipiers", atomiseurs=2)
        p = s.pnj(10)
        for reste in (1, 0):
            self.assertIsNotNone(self.jouer(s, p))
            self.assertEqual(s.pile(p, LUNE), reste)
            s.images(70)
        self.assertIsNone(self.jouer(s, p, n=400))

    def test_cas_refuses(self):
        def pnj_mort(s, p):
            s.tuer(p)

        def pnj_arrete(s, p):
            s.b.poke(p + 0x5F8, b"\xff\xff")

        def retour_demande(s, _p):
            s.b.w32(s.moi + 0x350, s.b.r32(s.moi + 0x350) | 0x4000)

        for quoi in (pnj_mort, pnj_arrete, retour_demande):
            with self.subTest(quoi.__name__):
                s = scene("equipiers")
                p = s.pnj(10)
                s.sur_le_terrain(p)
                s.tuer(s.moi)
                s.images(3)
                quoi(s, p)
                self.assertIsNone(s.jusqu_a(lambda: s.phase(s.moi) == DEBOUT, 300))
                self.assertEqual(s.pile(p, LUNE), 3)


@pret
class Empoisonne(unittest.TestCase):
    """État posé par la vraie fonction du jeu ; le poison retire des PV tout seul."""
    ETATS = {"poison": (0x8C046A14, 1), "paralysie": (0x8C046AD8, 2), "confusion": (0x8C046CE0, 0x10)}

    def jouer(self, s, modele, etat="poison", pv=None, pt=None, n=240):
        """Rend (PNJ, mates pris, fluids pris, plus bas PV vu, état encore là)."""
        p = s.pnj(modele)
        s.sur_le_terrain(p)
        fn, bit = self.ETATS[etat]
        s.run(fn, p)
        self.assertTrue(s.b.r32(p + 0x34) & bit, f"{etat} non posé")
        if pv is not None:
            s.pv(p, max(2, int(s.max_pv(p) * pv)))
        if pt is not None:
            s.b.poke(p + 0x332, struct.pack("<h", int(s.s16(p + 0x19A) * pt)))
        mates, fluids = s.pile(p, MATE), s.pile(p, FLUID)
        s.images(n)
        return mates - s.pile(p, MATE), fluids - s.pile(p, FLUID), bool(s.b.r32(p + 0x34) & bit)

    def test_sans_technique(self):
        """Modèles sans Anti : l'original ne prend rien, le patch prend ses mates et reste en vie."""
        for modele in (0, 10):
            self.assertTrue(params(modele) & SANS_TECH, modele)
            for etat in self.ETATS:
                with self.subTest(modele=modele, etat=etat):
                    self.assertEqual(self.jouer(scene(), modele, etat, pv=0.5), (0, 0, True))
                    mates, _f, reste = self.jouer(scene("equipiers"), modele, etat, pv=0.5)
                    self.assertGreater(mates, 0)
                    self.assertTrue(reste)

    def test_lanceurs(self):
        """Modèle qui connaît Anti mais pas au niveau de la paralysie : l'original relance Anti sans fin."""
        self.assertEqual(self.jouer(scene(), 8, "paralysie", pv=0.2), (0, 0, True))
        self.assertGreater(self.jouer(scene("equipiers"), 8, "paralysie", pv=0.2)[0], 0)
        # plus assez de PT pour Anti : le fluid d'abord, puis Anti guérit le poison
        self.assertEqual(self.jouer(scene(), 3, pt=0.1), (0, 0, True))
        self.assertEqual(self.jouer(scene("equipiers"), 3, pt=0.1), (0, 1, False))

    def test_bonne_sante(self):
        """PV pleins : aucun mate gaspillé."""
        for patchs in ((), ("equipiers",)):
            self.assertEqual(self.jouer(scene(*patchs), 10, "paralysie")[0], 0)


@pret
class Anciens(unittest.TestCase):
    def test_octets_du_fork(self):
        """Mêmes adresses et mêmes mots que les patchs du serveur : les deux peuvent se suivre."""
        img = image("equipiers", "experience", "armes", "ranimer", "infini")
        for a, h in ((0x8C012980, "01D02B4009000900A06B298C"), (0x8C02BBA0, "0B0001E0"), (0x8C0D9EE8, "00000700"),
                     (0x8C03B94E, "7F88"), (0x8C1EF654, "806C298C"), (0x8C1EF5C4, "806C298C"),
                     (0x8C0E76D4, "01D02B4009000900006C298C")):
            self.assertEqual(img[a - BASE:a - BASE + len(h) // 2].hex().upper(), h)

    def test_infini(self):
        for patchs, reste in (((), 3), (("infini",), 10)):
            s = scene(*patchs)
            p = s.pnj(10)
            s.user(p, MATE, 7)
            self.assertEqual(s.pile(p, MATE), reste)
        # le joueur, lui, consomme toujours
        s = scene("infini")
        s.b.poke(ARENA, bytes([3, 0, 0, 0, 0, 5]) + bytes(6) + struct.pack("<II", 0x10000, 0))
        s.run(0x8C0230E4, s.moi, s.run(0x8C1635AC, ARENA))
        avant = s.pile(s.moi, MATE)
        s.user(s.moi, MATE, 1)
        self.assertEqual(s.pile(s.moi, MATE), avant - 1)

    def test_experience(self):
        """Ennemi achevé par le PNJ seul : 0 d'origine, 80 % avec le patch ; coup du joueur : 100 %, inchangé."""
        gain = 0x8C02B258                                    # TObjPlayer_add_exp
        for patchs, attaquant, tueur, attendu in (((), 0xFFFF, 1, None), (("experience",), 0xFFFF, 1, 80),
                                                  ((), 0, 0, 100), (("experience",), 0, 0, 100),
                                                  ((), 0, 1, 80), (("experience",), 0, 1, 80)):
            with self.subTest(patchs=patchs, attaquant=attaquant, tueur=tueur):
                s = scene(*patchs)
                o, st = ARENA, ARENA + 0x2000
                s.b.poke(o, bytes(0x1000))
                s.b.w32(o + 0x184, st)
                s.b.poke(o + 0x306, struct.pack("<H", attaquant))
                s.b.poke(o + 0x1B6, struct.pack("<H", tueur))
                s.b.w32(st + 0x1C, 100)
                s.b.stubs({gain: 0})
                x = s.b.run(0x8C012884, (o,), pas=10**7)
                self.assertEqual(x.issue, "retour")
                appels = [l for l in x.journal if l[0] == gain]
                self.assertEqual([l[2] for l in appels], [] if attendu is None else [attendu])

    def test_arme_gardee(self):
        for patchs, v in (((), 0), (("armes",), 1)):
            s = scene(*patchs)
            self.assertEqual(s.run(0x8C02BBA0, s.moi), v)

    def test_ranimer_un_pnj(self):
        """Le curseur accepte un PNJ mort (masque) et la lueur est créée quand il tombe."""
        for patchs, n in (((), 0), (("ranimer",), 1)):
            s = scene(*patchs)
            p = s.pnj(10)
            s.sur_le_terrain(p)
            s.b.suivre(0x8C03B9AC)                           # TRevivableEffect_ctor
            s.tuer(p)
            for _ in range(120):
                vus = s.b.run(TACHE, (PRINCIPALE,), pas=10**8, suite=True, ecrits=False).suivis
            self.assertEqual(vus, n)
            s.run(0x8C0D9ED0, 4, 9, ARENA)
            self.assertEqual(s.b.r32(ARENA + 0x10), 0x78000 if not n else 0x70000)


@pret
class Dictionnaire(unittest.TestCase):
    """La zone libre est un dictionnaire japonais vide, que le jeu lit vraiment (docs/dc/290 §5)."""
    NOEUDS = (0x8C4F97A0, 0x8C4FA8F1 - 0x8C4F97A0)           # nœuds, table de hachage, pointeurs de page

    def test_pages_vides(self):
        t = outil()
        img = image("equipiers")
        for p in range(t.PAGES, t.ZONE[1], t.PAGE):
            self.assertEqual(img[p - BASE:p - BASE + 4], bytes(4), hex(p))
        self.assertFalse(t.page_starts_empty(0x8C297600, b"\x01" * 0x100))
        self.assertTrue(t.page_starts_empty(0x8C297680, b"\x01" * 0x300))

    def test_lecture(self):
        """comkan_init ne prend pas notre code pour des mots appris : mêmes tables que l'original."""
        vus = []
        for s in (scene(), scene("equipiers", "experience", "armes", "ranimer", "infini")):
            s.run(0x8C1F912A)
            vus.append(s.b.peek(*self.NOEUDS))
        self.assertEqual(*vus)


@pret
class Newserv(unittest.TestCase):
    S = REPO / "patches" / "newserv" / "NpcCompanions.s"

    def test_fichier(self):
        ns = mod("newserv_patch")
        info = ns.parse_blob_multi(ns.read_s(self.S)[0], WORK_B / "ns170")
        self.assertEqual(info["payload"], blocs(("equipiers",))[0][2], "à refaire : tools/dc/npc170.py newserv")

    def test_chargeur(self):
        """Le .s, exécuté sous qemu-sh4, laisse l'exécutable patché ; deux fois : pareil ; mot pris : rien."""
        ns = mod("newserv_patch")
        blob = ns.read_s(self.S)[0]
        w = WORK_B / "ns170-run"
        r, une = ns.run_loader(w, blob, exe(), BASE)
        self.assertEqual((r, une == image("equipiers")), (1, True))
        self.assertEqual(ns.run_loader(w, blob, une, BASE), (1, une))
        for a, v, code in ((0x8C2F9178, 0x8CF80000, 3), (0x8C275084, 1, 3), (0x8C2F9174, 0, 2), (0x8C297700, 7, 4)):
            img = bytearray(exe())
            struct.pack_into("<I", img, a - BASE, v)
            self.assertEqual(ns.run_loader(w, blob, bytes(img), BASE), (code, bytes(img)), hex(a))


if __name__ == "__main__":
    unittest.main()
