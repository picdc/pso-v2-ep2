"""Invariants du moteur (phase 160, lot 7) : tas, tâches, ennemis, cartes.

Les structures sont petites et leur règle est exacte : chaque essai compare le jeu à un modèle Python écrit d'après le
code prouvé (THeap.cpp, tobject.cpp, TSetManager.cpp, TSetEvtDestroy.cpp, str_csnVector.cpp). Les données (arbres,
placements, événements, sols) sont fabriquées. Les vraies classes, elles, sont jouées par tests/classes.py.
Voir docs/dc/274-invariants-moteur.md."""
import math
import random
import struct

import essais as E
import jeu_charge                                    # le module, pas ses noms : il importe lui aussi invariants
from banc import ARENA, ecrits, flottant
from invariants import noms
from invariants_objets import Jeu, regle

TAS_OBJETS, RACINE, TL_01 = 0x8C4EA2E0, 0x8C45C9C8, 0x8C45C988
ETAGE, JOUEURS, MODE = 0x8C45C904, 0x8C42D92C, 0x8C42D600
OBJETS_S, ENNEMIS_S, OBJETS_C, ENNEMIS_C = 0x8C47F750, 0x8C47F754, 0x8C47F758, 0x8C47F7A0
ETATS_O, ETATS_E, ETATS_OC, ETATS_EC = 0x8C47F80C, 0x8C47F810, 0x8C47F814, 0x8C47F818
LISTE, LISTE_N, NB_JOUEURS, NB_ENNEMIS, NB_OBJETS = 0x8C477D40, 0x8C478370, 0x8C478374, 0x8C478378, 0x8C47837C
ETAGE_S = 0x8C47F744                                 # map_d_dat_sets_floor
EVTS, INTERRUPTEURS, CREATION_O, CREATION_E = 0x8C4EC6A0, 0x8C473540, 0x8C2F7920, 0x8C2FA308
TUES = 0x8C480240                                    # enemy_kill_sent_flags, 0x80 cases
CODE, NOTES, DONNEES, MONSTRES = ARENA + 0x8000, ARENA + 0x9000, ARENA + 0x10000, ARENA + 0x20000
BASSE, BASSE_N = 0x8C004000, 0x4000                  # entre la pile et le programme : le jeu n'y écrit jamais
ETATS_MAX, OBJETS_MAX, ENNEMIS_MAX, ETAGES = 0xB50, 0xBA0, 0x5A8, 18


class Banc7(Jeu):
    """Le jeu, avec de petites routines SH-4 posées dans l'arène."""

    def __init__(self, j):
        super().__init__(j)
        self.ici = CODE

    def journal(self, nom, *args):
        """Appels aux fonctions remplacées pendant cet appel (le journal du banc s'allonge d'un appel au suivant)."""
        x = self(nom, *args)
        n, self.lus = getattr(self, "lus", 0), len(x.journal)
        return x.journal[n:]

    def asm(self, *code):
        """Pose une routine : nombres = instructions ; (n, valeur) = mov.l valeur,rn ; rend son adresse."""
        a = self.ici
        bassin = [x[1] for x in code if isinstance(x, tuple)]
        base = (a + 2 * len(code) + 3) & ~3
        out, k = [], 0
        for i, x in enumerate(code):
            if isinstance(x, tuple):
                out.append(0xD000 | x[0] << 8 | (base + 4 * k - ((a + 2 * i + 4) & ~3)) >> 2)
                k += 1
            else:
                out.append(x)
        d = struct.pack(f"<{len(out)}H", *out).ljust(base - a, b"\0") + struct.pack(f"<{k}I", *bassin)
        self.b.poke(a, d)
        self.ici = (a + len(d) + 3) & ~3
        return a

    def l32(self, a, n):
        return struct.unpack(f"<{n}I", self.b.peek(a, 4 * n))

    def notes(self):
        """Mots notés par les routines, puis journal vide."""
        n = self.b.r32(NOTES)
        if n > 0x3F0:
            raise ValueError("journal débordé")
        r = list(self.l32(NOTES + 4, n)) if n else []
        self.b.w32(NOTES, 0)
        return r

    def noteur(self, marque):
        """Routine qui note r4 | marque << 28, sans toucher r4 ni r5."""
        # r1 = NOTES ; r0 = n ; r0 += 1 ; *r1 = r0 ; r0 <<= 2 ; r0 += r1 ; *r0 = (r4 & 0x0FFFFFFF) | marque
        return ((1, NOTES), 0x6012, 0x7001, 0x2102, 0x4008, 0x301C, (2, 0x0FFFFFFF), 0x2249, (3, marque << 28), 0x223B, 0x2022)


# ---- tas ---------------------------------------------------------------------------------------------------------------
class Tas:
    """Modèle de THeap : liste des blocs libres par adresse, premier assez grand."""

    def __init__(self, base, taille, aligne):
        self.base, self.fin, self.al = base, base + taille, aligne
        self.libres, self.pris = [[base + 8, taille - 8]], {}

    def prendre(self, n):
        n = (n + self.al + 7) // self.al * self.al
        for k, (a, t) in enumerate(self.libres):
            if t >= n:
                self.libres[k:k + 1] = [[a + n, t - n]] if t > n else []
                self.pris[a + 8] = n
                return a + 8
        return 0

    def rendre(self, p):
        self.libres = sorted([*self.libres, [p - 8, self.pris.pop(p)]])
        out = []
        for a, t in self.libres:
            if out and sum(out[-1]) == a:
                out[-1][1] += t
            else:
                out.append([a, t])
        self.libres = out


def libres(g, tas):
    """[[adresse, taille]] de la liste libre, lue en mémoire."""
    p, r = g.b.r32(g.b.r32(tas)), []
    while p:
        if len(r) > 500:
            raise ValueError("liste libre sans fin")
        n, t = g.l32(p, 2)
        r.append([p, t])
        p = n
    return r


def tas_neuf(g, taille, aligne):
    h = DONNEES
    if g.r("THeap_ctor", h, taille, aligne) != h or not g.b.r32(h):
        raise ValueError("tas non créé")
    return h, Tas(g.b.r32(h), taille, aligne)


@regle("TAS-1")
def tas_hasard(j):
    """300 demandes et rendus au hasard : mêmes adresses et même liste libre que le modèle, contenu jamais touché."""
    g = Banc7(j)
    for aligne, graine in ((0x10, 1), (0x20, 2), (8, 3)):
        h, m = tas_neuf(g, 0x1800, aligne)
        rng, contenu = random.Random(graine), {}
        for k in range(200):
            if rng.random() < (0.62 if k < 120 else 0.4) or not m.pris:
                n = rng.choice((0, 1, 7, 8, 9, 0x18, 0x30, 0x31, 0xD4, rng.randrange(0x400)))
                p, bon = g.r("THeap_heap_alloc", h, n), m.prendre(n)
                if p != bon:
                    yield f"demande de {n:#x} (alignement {aligne:#x}) : {p:08X} au lieu de {bon:08X}"
                    return
                if p:
                    contenu[p] = rng.randbytes(n)
                    g.b.poke(p, contenu[p])
            else:
                p = rng.choice(list(m.pris))
                if g.b.peek(p, len(contenu[p])) != contenu[p]:
                    yield f"contenu du bloc {p:08X} abîmé"
                    return
                g("THeap_heap_free", h, p)
                m.rendre(p), contenu.pop(p)
            if libres(g, h) != m.libres:
                yield f"étape {k} : liste libre fausse"
                return
        g("THeap_heap_free", h, 0)                   # rendre 0 ne fait rien
        if libres(g, h) != m.libres:
            yield "rendre 0 change le tas"
        for p in list(m.pris):
            if g.b.peek(p, len(contenu[p])) != contenu[p]:
                yield f"contenu du bloc {p:08X} abîmé"
            g("THeap_heap_free", h, p)
        if libres(g, h) != [[m.base + 8, 0x1800 - 8]]:
            yield "tout rendu : le tas n'est pas revenu en un seul bloc"


@regle("TAS-2")
def tas_plein(j):
    """Un tas plein rend 0 et ne change pas ; la plus grande demande possible est la place libre moins l'en-tête."""
    g = Banc7(j)
    h, m = tas_neuf(g, 0x800 + 8, 0x10)              # place libre : 0x800
    for n, bon in ((0x7F9, 0), (0x7F8, m.base + 16)):
        avant = g.b.peek(m.base, 0x808)
        p = g.r("THeap_heap_alloc", h, n)
        if p != bon:
            yield f"demande de {n:#x} pour 0x800 libres : {p:08X}"
        if not bon and g.b.peek(m.base, 0x808) != avant:
            yield "une demande refusée change le tas"
    for n in (0, 1, 0x100000, 0x7FFFFF00):
        for f in ("THeap_heap_alloc", "THeap_heap_zalloc"):
            avant = g.b.peek(m.base, 0x808)
            if g.r(f, h, n) or g.b.peek(m.base, 0x808) != avant:
                yield f"{f} de {n:#x} sur un tas plein"
    if libres(g, h):
        yield "tas plein : il reste un bloc libre"
    # Défaut d'origine nommé : rendre un bloc placé après le dernier bloc libre ne finit pas (8C122B4C..50 suit la liste
    # sans voir sa fin). Cela n'arrive que si la fin du tas a été prise au juste. Une version corrigée est acceptée aussi.
    x = g.b.run(noms()["THeap_heap_free"], (h, m.base + 16), pas=3000, r15=E.SP, suite=True, ecrits=False)
    if x.issue != "limite" and (x.issue != "retour" or libres(g, h) != [[m.base + 8, 0x800]]):
        yield f"rendre le seul bloc d'un tas plein : {x.issue}"
    h, m = tas_neuf(g, 0x800 + 8, 0x10)              # même chose avec un bloc libre derrière
    p, q, r = (g.r("THeap_heap_alloc", h, n) for n in (0x100, 0x100, 0x400))
    for o in (q, p, r):
        g("THeap_heap_free", h, o)
    if libres(g, h) != [[m.base + 8, 0x800]]:
        yield "les blocs rendus n'ont pas fusionné"


@regle("TAS-3")
def tas_zero(j):
    """heap_zalloc rend un bloc à zéro, et lui seul est effacé."""
    g = Banc7(j)
    h, m = tas_neuf(g, 0x800, 0x10)
    g.b.poke(m.base + 16, b"\xAA" * 0x7F0)           # vieux restes dans la place libre
    for n in (0x10, 0x18, 1, 0x64):
        p, bon = g.r("THeap_heap_zalloc", h, n), m.prendre(n)
        d = g.b.peek(m.base + 16, 0x7F0)
        fin = p - m.base - 16 + n
        if p != bon or d[p - m.base - 16:fin] != bytes(n):
            yield f"bloc de {n:#x} : pas à zéro"
        g.b.poke(p, b"\xBB" * n)
        for q in m.pris:
            if q != p and g.b.peek(q, 1) != b"\xBB":
                yield f"le bloc {q:08X} a été effacé"


@regle("TAS-4")
def repos(j):
    """300 images en ville : le tas reste bien formé ; des tâches naissent et meurent (voitures volantes), mais la mémoire
    qui n'est pas une tâche ne grandit pas ; la mémoire basse reste à zéro."""
    g = Banc7(j)
    g.b.stubs(g.b._stubs | {noms()["snd_play_se_at_pos"]: 0})

    def taches(l):
        return [y for x, enfants in l for y in (x, *taches(enfants))]

    def restes():
        """{bloc: taille} du tas des objets qui ne sont pas des tâches."""
        h = g.b.r32(TAS_OBJETS)
        tete, lib = g.b.r32(h), dict(libres(g, h))
        d, a, pris = g.b.peek(tete, 0x60000), 8, {}
        while a < 0x60000:
            t, = struct.unpack_from("<I", d, a + 4)
            if t < 8 or t & 7:
                raise ValueError(f"bloc faux en {tete + a:08X}")
            if tete + a not in lib:
                pris[tete + a + 8] = t
            a += t
        for o in taches(parcours(g, RACINE)):
            pris.pop(o, None)
        return pris

    if g.b.peek(BASSE, BASSE_N) != bytes(BASSE_N):
        yield "mémoire basse non nulle au départ"
    g("TMainTask_run_task", RACINE)
    avant = restes()
    for k in range(300):
        g("TMainTask_run_task", RACINE)
        if k % 60 == 59 and restes() != avant:
            yield f"image {k} : {len(avant)} blocs hors tâches, puis {len(restes())}"
            break
    if g.b.peek(BASSE, BASSE_N) != bytes(BASSE_N):
        yield "mémoire basse écrite"


# ---- tâches ------------------------------------------------------------------------------------------------------------
def parcours(g, o, parent=0, vus=None):
    """Arbre sous o : [(adresse, [enfants])] ; ValueError si un lien est faux ou si l'arbre boucle."""
    vus = set() if vus is None else vus
    out, p, avant = [], g.b.r32(o + 0x14), None
    premier = p
    while p:
        if p in vus:
            raise ValueError(f"tâche {p:08X} vue deux fois")
        vus.add(p)
        prec, suiv, haut = g.l32(p + 8, 3)
        if haut != o or avant and prec != avant:
            raise ValueError(f"lien faux en {p:08X}")
        out.append((p, parcours(g, p, o, vus)))
        avant, p = p, suiv
    if premier and g.b.r32(premier + 8) != avant:
        raise ValueError(f"le premier enfant de {o:08X} ne connaît pas le dernier")
    return out


class Arbre(Banc7):
    """Tâches à la méthode factice, sous une racine à part. Le modèle est {tâche: [enfants]}."""

    def __init__(self, j):
        super().__init__(j)
        n = noms()
        fin = 0x000B, 0x0009
        dtor = self.asm(*self.noteur(2), (0, n["TObject_dtor"]), 0x402B, 0x0009)                          # note puis continue
        self.vt = {"simple": self.table(dtor, self.asm(*self.noteur(1), *fin))}
        # se détruit pendant son tour : run note, puis saute au destructeur avec r5 = 1
        self.vt["suicide"] = self.table(dtor, self.asm(*self.noteur(1), (0, dtor), 0x402B, 0xE501))
        # demande sa destruction : flags |= 1
        self.vt["demande"] = self.table(dtor, self.asm(*self.noteur(1), 0x8542, 0xCB01, 0x8142, *fin))
        self.b.w32(NOTES, 0)
        self.racine = self.naitre(0)
        self.notes()

    def table(self, dtor, run):
        """vtable : destructeur, exécution (note 1), dessin (note 4) ; puis rien."""
        rien = self.asm(0x000B, 0x0009)
        dessin = self.asm(*self.noteur(4), 0x000B, 0x0009)
        a = self.ici
        self.b.w32(a, 0, 0, dtor, run, dessin, *[rien] * 8)
        self.ici = a + 4 * 13
        return a

    def naitre(self, parent, sorte="simple", drapeaux=0):
        o = self.r("THeap_heap_alloc", self.b.r32(TAS_OBJETS), 0x20)
        self("TObject_ctor", o, parent)
        self.b.w32(o + 0x18, self.vt[sorte])
        self.b.poke(o + 4, struct.pack("<H", drapeaux))
        return o

    def drapeaux(self, o, v=None):
        if v is not None:
            self.b.poke(o + 4, struct.pack("<H", v))
        return self.l16(o + 4, signe=False)

    def tour(self, fn="TObject_run_tasks", o=None):
        self(fn, o or self.racine)
        return [(x >> 28, 0x80000000 | x & 0x0FFFFFFF) for x in self.notes()]

    def attendre(self, modele, o=None):
        """Compare l'arbre en mémoire à {tâche: [enfants]}."""
        def plat(a):
            return [(x, plat(x)) for x in modele.get(a, [])]
        o = o or self.racine
        vu = parcours(self, o)
        return [] if vu == plat(o) else [f"arbre différent du modèle ({len(vu)} sous la racine)"]


def branche(m, o):
    """o et tous ses descendants, parents d'abord."""
    return [o] + [y for x in m.get(o, []) for y in branche(m, x)]


@regle("TACHE-1")
def taches_liens(j):
    """Naître, changer de parent, mourir, au hasard : les listes sont celles du modèle, sans cycle ni oubli."""
    g = Arbre(j)
    rng, m, haut = random.Random(7), {g.racine: []}, {}
    tas = g.b.r32(TAS_OBJETS)
    depart = libres(g, tas)
    for k in range(160):
        x = rng.random()
        vifs = list(haut)
        if x < 0.5 or len(vifs) < 3:
            p = rng.choice([g.racine, g.racine, *vifs])
            o = g.naitre(p)
            m[p].append(o)
            m[o], haut[o] = [], p
        elif x < 0.8:
            o = rng.choice(vifs)
            p = rng.choice([q for q in [g.racine, *vifs] if q not in branche(m, o)])
            g("TObject_set_parent", o, p)
            m[haut[o]].remove(o), m[p].append(o)
            haut[o] = p
        else:
            o = rng.choice(vifs)
            morts = branche(m, o)
            g(g.methode(o, 0), o, 1)
            vu = [a for _m, a in [(v >> 28, 0x80000000 | v & 0x0FFFFFFF) for v in g.notes()]]
            if vu != morts:
                yield f"étape {k} : destructeurs {len(vu)}, attendu {len(morts)} (une fois chacun, parent d'abord)"
                return
            m[haut[o]].remove(o)
            for a in morts:
                del m[a], haut[a]
        yield from g.attendre(m)
    seul = g.naitre(0)                               # sans parent : seule, rattachable
    if g.l32(seul + 8, 4) != (seul, 0, 0, 0):
        yield "une tâche sans parent n'est pas seule"
    g("TObject_set_parent", seul, g.racine)
    m[g.racine].append(seul)
    yield from g.attendre(m)
    g("TObject_set_parent", seul, 0)
    m[g.racine].remove(seul)
    yield from g.attendre(m)
    if g.l32(seul + 8, 4) != (seul, 0, 0, 0):
        yield "une tâche détachée garde un lien"
    g("TObject_dtor", seul, 1)
    g("TObject_delete_children", g.racine)
    if parcours(g, g.racine):
        yield "delete_children laisse des enfants"
    if libres(g, tas) != depart:
        yield "tout détruit : le tas n'est pas revenu"


def foret(g, rng, n, sortes=("simple",), drapeaux=(0,)):
    m, etat = {g.racine: []}, {}
    for _ in range(n):
        p = rng.choice([g.racine, g.racine, *etat])
        s, d = rng.choice(sortes), rng.choice(drapeaux)
        o = g.naitre(p, s, d)
        m[p].append(o)
        m[o], etat[o] = [], [s, d]
    return m, etat


def jouer(m, etat, o):
    """Modèle de TObject_run_tasks : notes attendues ; m et etat sont mis à jour."""
    out = []

    def mourir(p, x):
        for a in branche(m, x):
            out.append((2, a))
        for a in branche(m, x):
            del m[a], etat[a]
        m[p].remove(x)

    def tour(p):
        for x in list(m[p]):
            s, d = etat[x]
            if not d & 0xF:
                out.append((1, x))
                if s == "suicide":
                    mourir(p, x)
                    continue
                if s == "demande":
                    etat[x][1] |= 1
                tour(x)
            elif d & 1 and not d & 0x20:
                mourir(p, x)
            elif d & 2:
                for y in list(m[x]):
                    mourir(x, y)
                out.append((1, x))
                if s == "suicide":
                    mourir(p, x)
                    continue
                etat[x][1] = (etat[x][1] | (s == "demande")) & ~2
    tour(o)
    return out


@regle("TACHE-2")
def taches_ordre(j):
    """Une image : chaque tâche une fois, parent avant enfants, dans l'ordre de naissance ; une tâche gelée arrête sa branche."""
    g = Arbre(j)
    for graine in range(4):
        m, etat = foret(g, random.Random(graine), 22, drapeaux=(0, 0, 0, 0, 4, 8, 0x10))
        for _ in range(2):
            bon = jouer(m, etat, g.racine)
            if g.tour() != bon:
                yield f"forêt {graine} : ordre d'exécution différent"
        yield from g.attendre(m)

        def dessins(o):
            return [y for x in m[o] if not etat[x][1] & 0x10 for y in [(4, x), *dessins(x)]]
        if g.tour("TObject_render_nodes") != dessins(g.racine):
            yield f"forêt {graine} : ordre de dessin différent"
        g("TObject_delete_children", g.racine)
        g.notes()


@regle("TACHE-3")
def taches_mort(j):
    """Destruction demandée : faite à l'image suivante, avec tous les enfants, chacun une fois ; rien n'est exécuté après sa mort."""
    g = Arbre(j)
    tas = g.b.r32(TAS_OBJETS)
    depart = libres(g, tas)
    for graine in range(6):
        rng = random.Random(graine + 50)
        m, etat = foret(g, rng, 20, ("simple", "simple", "demande", "suicide"), (0, 0, 0, 1, 2, 4, 5, 3))
        for k in range(3):
            bon = jouer(m, etat, g.racine)
            vu = g.tour()
            if vu != bon:
                yield f"forêt {graine}, image {k} : {len(vu)} appels, attendu {len(bon)}"
                return
            yield from g.attendre(m)
            for o, (_s, d) in etat.items():
                if g.drapeaux(o) != d:
                    yield f"drapeaux de {o:08X} : {g.drapeaux(o):#x} au lieu de {d:#x}"
        g("TObject_delete_children", g.racine)
        g.notes()
        if libres(g, tas) != depart:
            yield f"forêt {graine} : des blocs ne sont pas rendus au tas"


@regle("TACHE-4")
def taches_condamnees(j):
    """Une tâche est dite condamnée dès qu'elle-même ou un de ses parents attend sa destruction."""
    g = Arbre(j)
    m, etat = foret(g, random.Random(9), 16, drapeaux=(0, 0, 0, 1, 2, 0x20))
    haut = {x: p for p, l in m.items() for x in l}
    for o in etat:
        a, bon = o, 1
        while a in haut:
            bon &= ~etat[a][1] & 1
            a = haut[a]
        if g.r("TObject_all_parents_unqueued_for_destruction", o) != bon:
            yield f"{o:08X} : {1 - bon}"
    if g.r("TObject_all_parents_unqueued_for_destruction", 0) != 1:
        yield "sans parent : condamnée"


@regle("TACHE-5")
def couches_gelees(j):
    """Un bit par couche de tâches : la couche gelée ne tourne plus, les autres tournent ; le bit retiré la relance."""
    g = Arbre(j)
    couches = [o for o, _e in parcours(g, RACINE)]
    for o in couches:                                # la ville s'en va : il ne reste que nos tâches
        g.b.w32(o + 0x14, 0)
    nous = [g.naitre(o) for o in couches]
    for bits in (0, 1, 0x200, 0x155, 0x155, 0x2AA, 0x3FF, 0):
        g.b.w32(0x8C45CA48, bits)                    # tl_flags
        bon = [(1, x) for k, x in enumerate(nous) if not bits >> k & 1]
        if g.tour("TMainTask_run_task", RACINE) != bon:
            yield f"couches gelées {bits:#x} : d'autres tâches ont tourné"
        if [g.drapeaux(o) for o in couches] != [8 * (bits >> k & 1) for k in range(len(couches))]:
            yield f"couches gelées {bits:#x} : drapeaux faux"


# ---- ennemis -----------------------------------------------------------------------------------------------------------
def monstre(g, k, ident, index=0, salle=1, vague=1):
    """Un TObjEnemy simple du jeu, posé dans l'arène et inscrit dans la liste des entités."""
    o = MONSTRES + 0x400 * k
    g("TObjEnemy_ctor", o, 0)
    g.b.poke(DONNEES, struct.pack("<hhhHhhhh3f3I5fhh", index, 0, 0, ident, salle, vague, 0, 0, 10, 0, 20, 0, 0, 0, *[0.0] * 5, 0, 0))
    g("TObjEnemy_init_from_enemy_entry", o, DONNEES)
    g.b.poke(o + 0x198, struct.pack("<h", 500)), g.b.poke(o + 0x330, struct.pack("<h", 500))
    return o


@regle("ENN-1")
def etats_bornes(j):
    """L'état d'un ennemi va dans sa case, parmi 0xB50 ; un numéro ou un identifiant hors bornes n'écrit rien."""
    g = Banc7(j)
    n = noms()
    g.b.stubs(g.b._stubs | {n["enemy_send_state_6x0A"]: 0})
    o, t = monstre(g, 0, 0x1001), g.b.r32(ETATS_E)
    g.b.poke(o + 0x330, struct.pack("<h", 380)), g.b.w32(o + 0x34, 0x12345678)
    taille = 12 * ETATS_MAX
    for i in (-32768, -2, -1, 0, 1, 777, ETATS_MAX - 1, ETATS_MAX, ETATS_MAX + 1, 0x7FFF):
        for ident in (0xFFF, 0x1000, 0x3FFF, 0x4000):
            g.b.poke(o + 0x30, struct.pack("<h", i)), g.b.poke(o + 0x20, struct.pack("<H", ident))
            g.b.figer()
            x = g.b.run(n["TObjEnemy_send_state_update"], (o, 0), pas=20000, r15=E.SP)
            if x.issue != "retour":
                yield f"numéro {i} : {x.issue}"
                continue
            vu = {a for a in ecrits(x) if not o <= a < o + 0x390}
            bon = 0 <= i < ETATS_MAX and 0x1000 <= ident < 0x4000
            place = {t + 12 * i + k for k in range(12)} if bon else set()
            if not vu <= place or bool(x.journal) != bon:
                yield f"numéro {i}, identifiant {ident:04X} : {len(vu - place)} octets hors de la case, {len(x.journal)} envoi"
            if bon and struct.unpack("<IHH", g.b.peek(t + 12 * i, 8))[::2] != (0x12345678, 120) or x.r[0] != bon:
                yield f"case {i} : drapeaux ou dégâts faux, rend {x.r[0]}"
    # les états d'attaque (9, 11) et de défense (10, 12) ont chacun leurs deux octets ; le reste de la case est gardé
    case = t + 12 * 5
    g.b.poke(o + 0x30, struct.pack("<h", 5)), g.b.poke(o + 0x20, struct.pack("<H", 0x1001))
    g.b.poke(case, bytes(4) + b"\x77\x66\0\0\1\2\3\4"), g.b.w32(o + 0x2E0, 2400), g.b.w32(o + 0x2EC, 3300)
    m = bytearray(b"\1\2\3\4")
    for kind in (0, 9, 10, 8, 11, 12, 13):
        g("TObjEnemy_send_state_update", o, kind)
        if 9 <= kind <= 12:
            k = (kind - 9) % 2
            m[2 * k], m[2 * k + 1] = kind, int(((3300 if k else 2400) / 30 - 40) * 0.1)
        if g.b.peek(case + 4, 8) != b"\x77\x66\x78\0" + m:
            yield f"état {kind} : case {g.b.peek(case + 4, 8).hex()}"
    if struct.unpack("<I", g.b.peek(t + taille, 4)) != struct.unpack("<I", j.neuve().b.peek(t + taille, 4)):
        yield "la table déborde"


@regle("ENN-2")
def experience(j):
    """L'expérience va une fois au joueur qui a frappé, s'il est vivant et à l'étage ; 80 % s'il n'a pas donné le dernier coup."""
    g = Banc7(j)
    o = monstre(g, 0, 0x1001)
    p = g.joueur
    stats = g.b.r32(p + 0x184)
    g.b.w32(DONNEES + 0x100, *[0] * 16), g.b.w32(o + 0x184, DONNEES + 0x100)
    g.b.w32(ETAGE, 1)
    # Un multiplicateur entier pour tout le jeu est permis (l'extension demo142 donne 10 fois l'expérience) : on le mesure
    # sur une mort simple, puis tout doit le suivre. L'original donne 1.
    g.b.w32(DONNEES + 0x11C, 1000, 1), g.b.w32(stats + 0x1C, 0), g.b.w32(p + 0x37C, 1), g.b.w32(p + 0x34, 0)
    g.b.poke(o + 0x306, bytes(2)), g.b.poke(o + 0x1B6, bytes(2))
    g("enemy_award_experience", o)
    fois, reste = divmod(g.b.r32(stats + 0x1C), 1000)
    if not 1 <= fois <= 100 or reste:
        yield f"1000 points dus, {1000 * fois + reste} reçus"
    for exp in (0, 1, 7, 1000):
        for moi, dernier, mort, etage in ((0, 0, 0, 1), (0, 1, 0, 1), (0, 0xFFFF, 0, 1), (0, 0, 0x800, 1), (0, 0, 0, 2),
                                          (1, 1, 0, 1), (0xFFFF, 0, 0, 1), (12, 12, 0, 1)):
            g.b.w32(DONNEES + 0x11C, exp, 1)
            g.b.w32(stats + 0x1C, 50), g.b.w32(p + 0x37C, etage), g.b.w32(p + 0x34, mort)
            g.b.poke(o + 0x306, struct.pack("<H", moi)), g.b.poke(o + 0x1B6, struct.pack("<H", dernier))
            g("enemy_award_experience", o)
            bon = (exp if moi == dernier else int(exp * 0.8)) * fois if not moi and not mort and etage == 1 else 0
            vu = g.b.r32(stats + 0x1C) - 50
            if vu != bon:
                yield f"{exp} points, frappé par {moi}, achevé par {dernier}, mort {mort:#x}, étage {etage} : {vu} au lieu de {bon}"
    # le compte des ennemis tués ; le multiplicateur ne sert que dans une quête du mode Challenge
    g.b.stubs(g.b._stubs | {noms()["TObjAction_add_kills"]: 0})
    g.b.w32(p + 0x37C, 1), g.b.w32(p + 0x34, 0), g.b.w32(DONNEES + 0x11C, 1000, 3), g.b.poke(o + 0x306, bytes(2))
    g.b.w32(0x8C346BE4, flottant(0.5))               # cmode_exp_multiplier
    for v2, defi, quete, dernier in ((1, 0, 0, 0), (0, 0, 0, 0), (1, 0, 0, 1), (1, 1, 1, 0), (1, 1, 0, 0), (1, 0, 1, 0), (0, 1, 1, 0)):
        g.b.w32(0x8C2EE530, v2), g.b.w32(0x8C527F40, defi), g.b.w32(0x8C4ED300, quete)
        g.b.w32(stats + 0x1C, 50), g.b.poke(o + 0x1B6, struct.pack("<H", dernier))
        morts = [l[2] for l in g.journal("enemy_award_experience", o) if l[0] == noms()["TObjAction_add_kills"]]
        bon = int((800 if dernier else 1000) * (0.5 if v2 and defi and quete else 1)) * fois
        if g.b.r32(stats + 0x1C) - 50 != bon or morts != ([] if dernier else [1 if v2 else 3]):
            yield f"version 2 {v2}, défi {defi}, quête {quete} : {g.b.r32(stats + 0x1C) - 50} points au lieu de {bon}, morts {morts}"


@regle("ENN-3")
def butin_demande(j):
    """Une mort : une seule demande de butin (6x60), au sol sous l'ennemi ; aucune sans sol, sans numéro, ou case marquée -1."""
    g = Banc7(j)
    n = noms()
    note = g.asm(*g.noteur(0), 0x000B, 0x0009)       # note l'adresse du message
    saut = struct.pack("<4HI", 0xD101, 0x412B, 0x0009, 0x0009, note)
    g.b.poke(n["send_to_leader_or_dispatch_offline"], saut)
    o, t = monstre(g, 0, 0x1001), g.b.r32(ETATS_E)
    g.b.w32(ETAGE, 1), g.b.w32(g.joueur + 0x37C, 1)
    g.b.poke(o + 0x38C, struct.pack("<I", 9))
    n_csn = n["csnVecterUnder"]
    for index, sol, marque in ((5, 1, 0), (5, 0, 0), (-1, 1, 0), (5, 1, 0xFFFF), (ETATS_MAX - 1, 1, 0)):
        if index >= 0:
            g.b.poke(t + 12 * index + 4, struct.pack("<H", marque))
        g.b.poke(o + 0x30, struct.pack("<h", index))
        g.b.stubs(dict.fromkeys(E.BIOS, 0) | {n_csn: sol})
        g("enemy_request_item_drop", o)
        vu, bon = g.notes(), index >= 0 and sol and not marque
        if len(vu) != bool(bon):
            yield f"numéro {index}, sol {sol}, case {marque:#x} : {len(vu)} demande"
        elif bon:
            d = g.b.peek(0x80000000 | vu[0], 16)
            if d[:2] != b"\x60\x06" or d[4:8] != struct.pack("<BBh", 1, 9, index) or d[8:16] != struct.pack("<2f", 10, 20):
                yield f"message 6x60 faux : {d.hex()}"


@regle("ENN-4")
def entites(j):
    """La liste des entités reste triée, sans doublon, aux comptes justes ; chaque ennemi se retrouve par son identifiant."""
    g = Banc7(j)
    g.b.w32(LISTE, *[0] * g.b.r32(LISTE_N)), g.b.w32(LISTE_N, 0, 0, 0, 0)
    m = {}
    rng = random.Random(3)
    bornes = [0xFFF, 0x1000, 0x3FFF, 0x4000, 0xFFFF]
    faux = {}
    for k, i in enumerate([*bornes, *rng.sample(range(0x1000, 0x4000), 25), *rng.sample(range(0x4000, 0x8000), 6)]):
        a = DONNEES + 0x800 + 0x40 * k
        g.b.poke(a + 0x20, struct.pack("<H", i))
        faux[a] = i
    for k in range(130):
        a = rng.choice(list(faux))
        i = faux[a]
        if rng.random() < 0.6:
            if m and i == max(m):
                continue                             # défaut d'origine nommé : voir plus bas
            g("entity_list_insert", a)
            if i != 0xFFFF:
                m.setdefault(i, a)
        else:
            g("entity_list_remove", a)
            if m.get(i) == a:
                del m[i]
        n = g.b.r32(LISTE_N)
        if n != len(m) or list(g.l32(LISTE, n)) != [m[x] for x in sorted(m)]:
            yield f"étape {k} : liste différente du modèle ({n} entités)"
            return
        bon = [sum(a <= x < b for x in m) for a, b in ((0, 0x1000), (0x1000, 0x4000), (0x4000, 0x10000))]
        if [g.b.r32(x) for x in (NB_JOUEURS, NB_ENNEMIS, NB_OBJETS)] != bon:
            yield f"étape {k} : comptes faux"
            return
        for i in list(m)[-3:] + rng.sample(list(faux.values()), 3) + [rng.randrange(0x10000)]:
            v = g.r("get_enemy_by_id", i)
            if v != (m.get(i, 0) if 0x1000 <= i < 0x4000 else 0):
                yield f"ennemi {i:04X} : {v:08X}"
                return
    # Défaut d'origine : le doublon du plus grand identifiant n'est pas refusé (8C0541B4 : « plus grand que », pas
    # « au moins égal »). Une version corrigée est acceptée aussi.
    n, i = g.b.r32(LISTE_N), max(m)
    g.b.poke(DONNEES + 0x420, struct.pack("<H", i))
    g("entity_list_insert", DONNEES + 0x400)
    if list(g.l32(LISTE, n + 1)) not in ([m[x] for x in sorted(m)] + [y] for y in (0, DONNEES + 0x400)):
        yield "doublon du dernier : liste abîmée"


@regle("ENN-5")
def tuer_reseau(j):
    """6x09 marque l'ennemi mort une seule fois. Défaut d'origine nommé : la table « déjà fait » n'a que 0x80 cases pour
    des identifiants de 0x1000 et plus ; le 1 tombe à 8C480240 + 4 x identifiant, jamais ailleurs."""
    g = Banc7(j)
    n = noms()
    for ident in (0, 0x7F, 0x2000, 0x2001, 0x3FFF):      # la ville a déjà 0x1000 et suivants
        o = monstre(g, 0, ident)
        g("entity_list_insert", o)
        g.b.w32(o + 0x34, 0)
        g.b.w32(TUES + 4 * ident, 0)
        g.b.poke(DONNEES, struct.pack("<BBH", 9, 1, ident))
        g.b.figer()
        x = g.b.run(n["sub6x09_handler"], (DONNEES,), pas=5000, r15=E.SP)
        mort = {o + 0x35: 8} if 0x1000 <= ident else {}
        if ecrits(x) != {TUES + 4 * ident: 1} | mort:
            yield f"identifiant {ident:04X} : {len(ecrits(x))} octets écrits"
        g.b.w32(o + 0x34, 0), g.b.w32(TUES + 4 * ident, 1)
        g.b.figer()
        x = g.b.run(n["sub6x09_handler"], (DONNEES,), pas=5000, r15=E.SP)
        if ecrits(x):
            yield f"identifiant {ident:04X} : tué deux fois"
        g("entity_list_remove", o)


# ---- cartes ------------------------------------------------------------------------------------------------------------
class DisqueFactice(dict):
    def lire(self, n):
        return self[n]


def placement_o(typ, salle=0, groupe=0, graine=0):
    return struct.pack("<HHHHHhhh", typ, 0xBEEF, 7, 0x40, 0xAAAA, groupe, salle, 5) + random.Random(graine).randbytes(0x30) + bytes(4)


def placement_e(typ, enfants=0, salle=0, vague=0, graine=0):
    return struct.pack("<HHhhHHhhhh", typ, 0xBEEF, 0, enfants, 3, 0xAAAA, salle, vague, 0, 0) + random.Random(graine).randbytes(0x30) + bytes(4)


TYPES_O, TYPES_E = {0x10: 0, 0x11: 3, 0x12: 1}, {0x40: 0, 0x41: 2, 0x42: 30}          # type: nombre d'enfants de la table


def tables_factices(g, zone, fabrique=0):
    """Tables de création de la zone remplacées : types inventés, enfants connus."""
    for table, types, a in ((CREATION_O, TYPES_O, DONNEES + 0x400), (CREATION_E, TYPES_E, DONNEES + 0x500)):
        mots = [x for t, n in types.items() for x in (t, fabrique, 0, n)]
        g.b.w32(a, *mots, 0xFFFFFFFF, 0, 0, 0)
        g.b.w32(table + 4 * zone, a)


@regle("CARTE-1")
def placements(j):
    """Les vrais lecteurs sur des fichiers fabriqués : entrées recopiées, drapeaux remis à 0, identifiants et numéros qui
    se suivent en laissant la place des enfants ; fichier absent : rien. (Un fichier de plus de 0x8000 octets
    déborde le tampon d'origine : 8C186E1C contrôle la taille après la lecture.)"""
    g = Banc7(j)
    rng = random.Random(4)
    zone = 5
    tables_factices(g, zone)
    objets = [placement_o(rng.choice([*TYPES_O, 0x99]), graine=k) for k in range(23)]
    ennemis = [placement_e(rng.choice([*TYPES_E, 0x99]), rng.choice((0, 0, 0, 4)), k % 3, k % 2, k) for k in range(17)]
    d = DisqueFactice({"SET/MAP_XO.DAT": b"".join(objets), "SET/MAP_XE.DAT": b"".join(ennemis)})
    c = jeu_charge.Jeu(d, banc=g.b)
    nom = DONNEES + 0x600
    g.b.poke(nom, b"map_x\0\0\0map_n\0")
    try:
        for ptr, n in ((OBJETS_S, 0x44 * OBJETS_MAX), (ENNEMIS_S, 0x48 * ENNEMIS_MAX), (ETATS_O, 4 * OBJETS_MAX), (ETATS_E, 12 * ETATS_MAX)):
            g.b.poke(c.r32(ptr), b"\xA5" * n)        # une partie d'avant
        g.b.w32(OBJETS_C, *[7] * ETAGES), g.b.w32(ENNEMIS_C, *[7] * ETAGES), g.b.poke(0x8C47F7E8, b"\7" * 2 * ETAGES)
        c("map_sets_clear")
        for ptr, taille, n in ((OBJETS_S, 0x44, OBJETS_MAX), (ENNEMIS_S, 0x48, ENNEMIS_MAX)):
            if g.b.peek(c.r32(ptr), taille * n) != (b"\xFF\xFF" + bytes(taille - 2)) * n:
                yield "des placements restent après l'effacement"
        etats = b"".join(struct.pack("<HH", 0, 0x100 + k) for k in range(OBJETS_MAX)), \
            b"".join(struct.pack("<IHHI", 0, 0x100 + OBJETS_MAX + k, 0, 0) for k in range(ETATS_MAX))
        if (g.b.peek(c.r32(ETATS_O), 4 * OBJETS_MAX), g.b.peek(c.r32(ETATS_E), 12 * ETATS_MAX)) != etats:
            yield "des états restent après l'effacement"
        if any(c.r32(OBJETS_C, ETAGES) + c.r32(ENNEMIS_C, ETAGES)) or g.b.peek(0x8C47F7E8, 2 * ETAGES) != bytes(2 * ETAGES):
            yield "des comptes restent après l'effacement"
        suivants = struct.unpack("<2H", g.b.peek(0x8C42D682, 4))
        for decale, plein in ((0, True), (8, False)):
            c("map_sets_clear")
            c("map_sets_load_single_area", zone, nom + decale)
            nb = [c.r32(x, ETAGES) for x in (OBJETS_C, ENNEMIS_C)]
            bon = [tuple(n if plein and z == zone else 0 for z in range(ETAGES)) for n in (len(objets), len(ennemis))]
            if nb != bon:
                yield f"comptes par étage : {nb[0][zone]} objets, {nb[1][zone]} ennemis"
                continue
            if c.ouverts:
                yield "fichier resté ouvert"
            if not plein:
                if c.r32(ETATS_OC) or c.r32(ETATS_EC):
                    yield "fichier refusé mais numéros pris"
                continue
            for sorte, l, ptr, taille, base, o_id, types in (("objet", objets, OBJETS_S, 0x44, 0x4000, 8, TYPES_O),
                                                             ("ennemi", ennemis, ENNEMIS_S, 0x48, 0x1000, 0xA, TYPES_E)):
                a, suite = c.r32(ptr), 0
                for k, e in enumerate(l):
                    vu = c.b.peek(a + taille * k, taille)
                    t, enf = struct.unpack_from("<H4xH", e)
                    n = types.get(t, 0) if sorte == "objet" else enf or types.get(t, 0)
                    attendu = bytearray(e)
                    struct.pack_into("<H", attendu, 2, 0)
                    struct.pack_into("<H", attendu, o_id, base + suite)
                    struct.pack_into("<H", attendu, 4, suite)
                    if sorte == "ennemi":
                        struct.pack_into("<H", attendu, 6, n)
                    if vu != bytes(attendu):
                        yield f"{sorte} {k} (type {t:02X}) : entrée différente"
                        break
                    suite += 1 + n
                if c.r32(ETATS_OC if sorte == "objet" else ETATS_EC) != suite:
                    yield f"nombre de cases d'{sorte} : pas {suite}"
                if c.b.peek(a + taille * len(l), 2) != b"\xFF\xFF":
                    yield f"entrée après le dernier {sorte} écrite"
            if not c.r32(0x8C47F74C) & 1 or c.r32(0x8C4EC698, 2) != (0, 0):
                yield "chargement non marqué fini, ou tampon gardé"
            vu = struct.unpack("<2H", g.b.peek(0x8C42D682, 4))
            if [(x - y) % 0x10000 for x, y in zip(vu, suivants)] != [c.r32(ETATS_EC), c.r32(ETATS_OC)]:
                yield "prochains identifiants libres faux"
        # plusieurs étages : chacun numérote ses seules entrées, à la suite des précédents
        c("map_sets_clear")
        a, n = c.r32(ENNEMIS_S), 9
        g.b.poke(a, b"".join(placement_e(0x41, 0, graine=k) for k in range(n)))
        g.b.w32(ENNEMIS_C, *[0] * ETAGES), g.b.w32(ENNEMIS_C, 2, 3), g.b.w32(ENNEMIS_C + 4 * zone, 4)
        g.b.w32(0x8C4EC68C, 100), g.b.w32(0x8C4EC694, 200)
        c("map_enemy_sets_assign_ids", zone)
        vu = [struct.unpack_from("<H2xHH2xH", g.b.peek(a + 0x48 * k, 16)) for k in range(n)]
        bon = [(0x41, 0, 0, 0xAAAA)] * 5 + [(0x41, 100 + 3 * k, 2, 0x1000 + 200 + 3 * k) for k in range(4)]
        if vu != bon:
            yield "étage 5 : identifiants donnés ailleurs"
    except jeu_charge.Plante as e:
        yield f"le chargement ne revient pas : {e.args[0]} {e.args[1]:08X}"


@regle("CARTE-2")
def placements_bornes(j):
    """Le bon fichier de la variante va après les étages déjà là ; au plus 0xBA0 objets et 0x5A8 ennemis en tout : un
    étage de trop est refusé en entier."""
    g = Banc7(j)
    a, tampon = DONNEES + 0x600, DONNEES + 0x1000
    tailles = {"a": 10, "b": 11, "c": 12, "d": 13}   # un nom par (variante, fichier)
    d = DisqueFactice({f"{n.upper()}{x}.DAT": bytes([ord(n)]) * taille * k for n, k in tailles.items() for x, taille in (("O", 0x44), ("E", 0x48))})
    c = jeu_charge.Jeu(d, banc=g.b)
    for k, n in enumerate(tailles):
        g.b.poke(a + 4 * k, n.encode() + bytes(3))
        g.b.w32(a + 0x20 + 12 * k, a + 4 * k, a + 4 * k, 0)
    g.b.w32(a + 0x60, a + 0x20, 2, a + 0x38, 2)      # deux variantes de deux fichiers
    g.b.w32(a + 0x80, *[0, 0] * 3, a + 0x60, 2, 0, 5)
    g.b.w32(0x8C47F860, a + 0x80)                    # set_data_table_entries : seul l'étage 3 en a
    try:
        for fn, ptr, n, maxi, taille in (("load_object_set_file", OBJETS_S, OBJETS_C, OBJETS_MAX, 0x44),
                                         ("load_enemy_set_file", ENNEMIS_S, ENNEMIS_C, ENNEMIS_MAX, 0x48)):
            for deja, etage, variante, fichier in ((0, 3, 0, 0), (5, 3, 0, 1), (0, 3, 1, 0), (7, 3, 1, 1), (maxi - 10, 3, 0, 0),
                                                   (maxi - 9, 3, 0, 0), (maxi, 3, 0, 0), (0, 3, 2, 0), (0, 3, 1, 2), (0, 4, 0, 0)):
                c("map_sets_clear")
                g.b.w32(0x8C4EC698, tampon, 0x8000)
                g.b.w32(n, deja - deja // 2), g.b.w32(n + 4 * 17, deja // 2)
                base = c.r32(ptr)
                fin = base + maxi * taille
                suite = c.b.peek(fin, 64)
                r = c(fn, etage, variante, fichier)
                existe = etage == 3 and variante < 2 and fichier < 2
                nom = "abcd"[2 * variante + fichier] if existe else ""
                bon = tailles.get(nom, 0) if deja + tailles.get(nom, 0) <= maxi else 0
                vu = c.r32(n + 4 * etage)
                if vu != bon or r != existe:
                    yield f"{fn} étage {etage}, variante {variante}, fichier {fichier}, {deja} déjà là : {vu} ajoutés, rend {r}"
                if bon and c.b.peek(base + taille * deja, taille * bon) != nom.encode() * taille * bon:
                    yield f"{fn} : mauvais fichier ou mauvaise place"
                if deja and c.b.peek(base + taille * (deja - 1), 2) != b"\xFF\xFF" or c.b.peek(fin, 64) != suite:
                    yield f"{fn} : écrit avant sa place ou après la table"
    except jeu_charge.Plante as e:
        yield f"le chargement ne revient pas : {e.args[0]} {e.args[1]:08X}"


@regle("CARTE-7")
def drapeaux_reseau(j):
    """6x76 pose ses drapeaux sur l'entrée de cet identifiant à cet étage, objet ou ennemi, et nulle part ailleurs."""
    g = Banc7(j)
    g("map_sets_clear")
    for ptr, n, taille, o_id, base in ((OBJETS_S, OBJETS_C, 0x44, 8, 0x4000), (ENNEMIS_S, ENNEMIS_C, 0x48, 0xA, 0x1000)):
        a = g.b.r32(ptr)
        g.b.w32(n, 2, 0, 3, 4), g.b.w32(n + 4 * 17, 1)
        etages = [0, 0, 2, 2, 2, 3, 3, 3, 3, 17]
        ids = [base + k for k in range(9)] + [base + 0x2FFF if base == 0x1000 else 0xFFFE]
        for k, i in enumerate(ids):
            g.b.poke(a + taille * k + 2, b"\1\0"), g.b.poke(a + taille * k + o_id, struct.pack("<H", i))
        m = [1] * 10
        for ident, etage, d in ((ids[0], 0, 8), (ids[1], 0, 2), (ids[2], 2, 8), (ids[4], 2, 4), (ids[5], 3, 8), (ids[8], 3, 0x108),
                                (ids[9], 17, 8), (ids[3], 3, 8), (ids[5], 1, 8), (base + 9, 3, 8), (0xFFF, 0, 8), (0xFFFF, 17, 8), (ids[2], 2, 1)):
            g.b.poke(DONNEES, struct.pack("<BBHHH", 0x76, 2, ident, etage, d))
            g("sub6x76_handler", DONNEES)
            m = [x | d if i == ident and e == etage else x for x, i, e in zip(m, ids, etages)]
            if [g.l16(a + taille * k + 2) for k in range(10)] != m:
                yield f"6x76 sur {ident:04X}, étage {etage} : drapeaux faux"
                break


class Salle(Banc7):
    """Étage 3 : placements fabriqués et fichier d'événements fabriqué ; les ennemis sont de simples TObjEnemy."""

    def __init__(self, j, vagues, scripts):
        """vagues : [(salle, vague)] des ennemis ; scripts : [(id, salle, vague, délai, octets du script)]."""
        super().__init__(j)
        n = noms()
        self.b.stubs(self.b._stubs | {n["snd_play_adx_effect"]: 0})
        self.b.w32(ETAGE, 3), self.b.w32(ETAGE_S, 3), self.b.w32(MODE, 0xF)
        self.parent = DONNEES + 0x40
        self("TObject_ctor", self.parent, 0)
        self.b.w32(TL_01, DONNEES + 0x60)
        self("TObject_ctor", DONNEES + 0x60, 0)
        self.evt = DONNEES + 0x60
        appel = lambda f: ((0, n[f]), 0x400B)
        fabrique = self.asm(0x4F22, 0x2F86, 0x6843,                                        # r8 = entrée
                            (1, TAS_OBJETS), 0x6412, (5, 0x390), *appel("THeap_heap_alloc"), 0x0009,
                            0x6403, 0x2F06, (5, self.parent), *appel("TObjEnemy_ctor"), 0x0009,
                            0x64F2, 0x6583, *appel("TObjEnemy_init_from_enemy_entry"), 0x0009,
                            0x64F2, *appel("entity_list_insert"), 0x0009,
                            0x60F6, 0x68F6, 0x4F26, 0x000B, 0x0009)
        tables_factices(self, 3, fabrique)
        self("map_sets_clear")
        a = self.b.r32(ENNEMIS_S)
        self.autres = [a, a + 0x48, a + 0x90, a + 0x48 * (3 + len(vagues))]      # étages 0 (deux), 2 et 4 : mêmes salle et vague
        for x in self.autres:
            self.b.poke(x, struct.pack("<HHhhHHhhhh", 0x40, 0, 900, 0, 3, 0x1900, 1, 1, 0, 0) + bytes(0x34))
        self.b.w32(ENNEMIS_C, 2, 0, 1), self.b.w32(ENNEMIS_C + 16, 1)
        a += 0x48 * 3
        for k, (s, v) in enumerate(vagues):
            self.b.poke(a + 0x48 * k, struct.pack("<HHhhHHhhhh", 0x40, 0, k, 0, 3, 0x1000 + k, s, v, 0, 0) + bytes(0x34))
        self.b.w32(ENNEMIS_C + 12, len(vagues))
        self.entrees, self.nb = a, len(vagues)
        corps, pos = b"", []
        for x in scripts:
            pos.append(len(corps))
            corps += x[4]
        f = struct.pack("<4I", 0x10 + 0x14 * len(scripts), 0x10, len(scripts), 0)
        for (i, s, v, delai, _c), p in zip(scripts, pos):
            f += struct.pack("<IHhhhiI", i, 0, 1, s, v, delai, p)
        self.fichier = DONNEES + 0x3000
        self.b.poke(self.fichier, f + corps)
        self.b.w32(EVTS, *[0] * ETAGES), self.b.w32(EVTS + 12, self.fichier)

    def vivants(self):
        """{numéro d'entrée: ennemi} présents sous leur parent."""
        return {self.l16(o + 0x30): o for o, _e in parcours(self, self.parent)}

    def drapeaux(self, k):
        return self.l16(self.entrees + 0x48 * k + 2, signe=False)

    def images(self, n=1):
        for _ in range(n):
            self("TObject_run_tasks", self.evt)

    def tuer(self, k):
        """Ce que font les ennemis en mourant : l'entrée passe à « vaincu », puis l'objet disparaît."""
        o = self.vivants()[k]
        self("entity_send_set_entry_cleared", o)
        self(self.methode(o, 0), o, 1)


@regle("CARTE-3")
def vagues(j):
    """Une vague naît à son événement, après son délai, une seule fois ; la suivante attend que tous ses ennemis soient vaincus."""
    suite = lambda i: struct.pack("<BI", 12, i) + b"\1"
    g = Salle(j, [(1, 1), (1, 1), (1, 2), (2, 1), (1, 1), (1, 2)],
              [(101, 1, 1, 2, suite(102)), (102, 1, 2, 0, struct.pack("<BH", 10, 77) + b"\1"), (103, 2, 1, 0, b"\1")])
    if g.r("set_event_trigger", 3, 999) or g.r("set_event_trigger", 4, 101):
        yield "un événement inconnu se déclenche"
    if g.r("set_event_trigger", 3, 101) != 1 or g.r("set_event_trigger", 3, 101) != 0:
        yield "l'événement 101 ne se déclenche pas une fois et une seule"
    nes = []
    for _ in range(6):
        nes.append(sorted(g.vivants()))
        g.images()
    if nes != [[], [], [], [0, 1, 4], [0, 1, 4], [0, 1, 4]]:
        yield f"vague 1 : {nes}"
    if [g.drapeaux(k) for k in range(6)] != [2, 2, 0, 0, 2, 0]:
        yield "drapeaux « créé » faux"
    for k, reste in ((1, [0, 4]), (0, [4])):
        g.tuer(k)
        g.images(5)
        if sorted(g.vivants()) != reste or g.r("is_room_cleared", 3, 1):
            yield f"la suite part avant la fin de la vague : {sorted(g.vivants())}"
    g.tuer(4)
    if g.vivants():
        yield "ennemis restants après la vague 1"
    g.images(4)                                      # vu vide, script, déclenchement, naissance
    if sorted(g.vivants()) != [2, 5]:
        yield f"vague 2 : {sorted(g.vivants())}"
    if [g.drapeaux(k) for k in range(6)] != [8, 8, 2, 0, 8, 2]:
        yield f"drapeaux après la vague 1 : {[g.drapeaux(k) for k in range(6)]}"
    if g.r("set_event_trigger", 3, 102):
        yield "la vague 2 se déclenche deux fois"
    g.tuer(2)
    g.images(3)
    if g.r("switch_flag_get", 77, 3):
        yield "l'interrupteur s'ouvre avant la fin"
    g.tuer(5)
    g.images(4)
    if g.r("switch_flag_get", 77, 3) != 1:
        yield "l'interrupteur de fin n'est pas posé"
    if g.r("is_room_cleared", 3, 1) != 1 or g.r("is_room_cleared", 3, 2):
        yield "salle 1 vide et salle 2 pleine : lues autrement"
    g("map_enemy_sets_spawn_wave", 1, 1)
    g("map_enemy_sets_spawn_wave", 1, 2)
    if g.vivants():
        yield "des ennemis vaincus renaissent"
    g("map_enemy_sets_spawn_wave", 2, 1)
    g("map_enemy_sets_spawn_wave", 2, 1)
    if sorted(g.vivants()) != [3]:
        yield f"salle 2 : {sorted(g.vivants())}"
    if any(g.b.peek(x + 2, 2) != b"\0\0" for x in g.autres):
        yield "un autre étage a été touché"
    if g.r("is_room_cleared", 2, 1) or g.r("is_room_cleared", 4, 1) or not g.r("is_room_cleared", 2, 7):
        yield "salles des autres étages mal lues"
    # 8 : script joué, 0x10 : vague née et vaincue. Le bit 2 (en cours) part à la fin : l'événement peut être redemandé,
    # mais il ne fait plus rien naître et ne rejoue pas son script
    for fois in range(2):
        vu = [g.l16(g.fichier + 0x14 + 0x14 * k) for k in range(3)]
        if vu != [0x18, 0x18, 0]:
            yield f"événements finis mal marqués : {vu}"
        g("set_event_trigger", 3, 101)
        g("switch_flag_clear", 77, 3)
        g.images(5)
        if sorted(g.vivants()) != [3] or g.r("switch_flag_get", 77, 3):
            yield "un événement fini rejoue"
    if parcours(g, g.evt):
        yield "un événement fini reste dans les tâches"
    g(g.methode(g.vivants()[3], 0), g.vivants()[3], 1)           # parti sans mourir (changement d'étage) : il pourra renaître
    if g.drapeaux(3):
        yield f"ennemi retiré vivant : drapeaux {g.drapeaux(3):#x}"


@regle("CARTE-4")
def interrupteurs(j):
    """256 interrupteurs par étage : chacun a son bit et n'en touche aucun autre ; hors bornes : rien, lu -1."""
    g = Banc7(j)
    rng = random.Random(8)
    m = bytearray(rng.randbytes(0x20 * ETAGES))
    g.b.poke(INTERRUPTEURS, bytes(m))
    garde = g.b.peek(INTERRUPTEURS - 16, 16), g.b.peek(INTERRUPTEURS + len(m), 16)
    cas = [(i, e) for e in (0, 1, 17) for i in (0, 1, 6, 7, 8, 127, 128, 254, 255)] + \
          [(rng.randrange(256), rng.randrange(18)) for _ in range(60)] + [(256, 3), (0xFFFF, 0), (5, 18), (5, -1), (5, 0x7FFF)]
    for i, e in cas:
        bon = i < 256 and 0 <= e < ETAGES
        o, b = 0x20 * e + (i >> 3), 0x80 >> (i & 7)
        for fn in rng.sample(("switch_flag_set", "switch_flag_clear"), 2):
            g(fn, i, e)
            if bon:
                m[o] = m[o] | b if fn.endswith("set") else m[o] & ~b
            if g.b.peek(INTERRUPTEURS, len(m)) != bytes(m):
                yield f"{fn}({i}, {e}) : autre bit touché"
                return
            lu = g.r("switch_flag_get", i, e)
            if lu != ((m[o] & b > 0) if bon else 0xFFFFFFFF):
                yield f"interrupteur {i} de l'étage {e} lu {lu:#x}"
            g.b.w32(ETAGE, e)
            if bon and g.r("switch_flag_is_set_current_floor", i) & 0xFF != (m[o] & b > 0):
                yield f"interrupteur {i} de l'étage courant {e}"
    if garde != (g.b.peek(INTERRUPTEURS - 16, 16), g.b.peek(INTERRUPTEURS + len(m), 16)):
        yield "écrit hors de la table"


@regle("CARTE-5")
def portes(j):
    """Une porte verrouillée ne s'ouvre qu'avec son interrupteur, puis pour un joueur proche ; elle se referme derrière lui."""
    g = Banc7(j)
    n = noms()
    g.b.stubs(dict.fromkeys(E.BIOS, 0) | {n["snd_play_se_at_pos"]: 0, n["snd_play_se_for_owner"]: 0})
    g.b.w32(ETAGE, 1), g.b.w32(g.joueur + 0x37C, 1)
    d, sphere, motion = MONSTRES, MONSTRES + 0x400, MONSTRES + 0x500
    # TODoorBase : mode +0x104 (0 fermée, 1 ouverte, 2 suit l'interrupteur, 3 reste ouverte), interrupteur +0x100, état +0x108
    for mode in range(5):
        g.b.w32(d + 0x104, mode), g.b.w32(d + 0x100, 40), g.b.w32(d + 0x108, 0)
        vu = []
        for pose in (0, 1, 1, 0):
            g("switch_flag_set" if pose else "switch_flag_clear", 40, 1)
            g("TODoorBase_update_lock_state", d)
            vu.append(g.b.r32(d + 0x108))
        if vu != {1: [1] * 4, 2: [0, 1, 1, 0], 3: [0, 1, 1, 1]}.get(mode, [0] * 4):
            yield f"porte de mode {mode} : {vu}"
    # TObjDoor : état +0xE4 (0 verrouillée, 2 fermée, 4 s'ouvre, 5 ouverte, 3 se ferme), interrupteur +0x104
    g.b.poke(d, bytes(0x400)), g.b.poke(sphere, bytes(0x2C)), g.b.w32(motion, 0, 31)
    g.b.w32(0x8C47A724, motion)                      # TObjDoor_motion
    g.b.w32(d + 0xDC, sphere), g.b.w32(d + 0x104, 41), g.b.poke(d + 0x3C, struct.pack("<3f", 0, 0, 0))

    def etape(x, fois=1):
        g.b.poke(g.joueur + 0x3C, struct.pack("<3f", x, 0, 0))
        out = []
        for _ in range(fois):
            g("TObjDoor_update_door_state", d)
            e = g.b.r32(d + 0xE4)
            if not out or out[-1] != e:
                out.append(e)
        return out, g.b.r32(sphere + 0x18) & 1
    # verrou avec scène : la caméra montre la porte (état 1), 0x50 images, puis la porte est fermée mais libre
    camera = {n["camera_set_mode"]: 1, n["camera_set_eye_and_target"]: 0, n["camera_restore_player_mode"]: 0}
    g.b.stubs(g.b._stubs | camera)
    g("switch_flag_set", 41, 1)
    g.b.poke(d + 0xF4, b"\1\0\0\0"), g.b.w32(d + 0xF8, 0x50), g.b.poke(d + 0x6C, struct.pack("<3f", 4, 5, 6))
    g.b.w32(0x8C47A728, motion)                      # door_motion1
    etats, appels = [], []
    for _ in range(0x52):
        appels += [l[0] for l in g.journal("TObjDoor_update_door_state", d) if l[0] in camera]
        etats.append(g.b.r32(d + 0xE4))
    if etats != [1] * 0x50 + [2] * 2 or appels != list(camera):
        yield f"scène d'ouverture : {etats.count(1)} images, {len(appels)} ordres à la caméra"
    g.b.w32(d + 0xE4, 0), g.b.w32(d + 0xF4, 0)
    g("switch_flag_clear", 41, 1)
    for x, fois, bon, pose in ((0, 20, ([0], 1), None), (0, 1, ([2], 1), 1), (71, 20, ([2], 1), None), (69, 1, ([4], 0), None),
                               (69, 40, ([4, 5], 0), None), (99, 20, ([5], 0), None), (101, 1, ([3], 1), None),
                               (101, 40, ([3, 2], 1), None), (0, 1, ([4], 0), 0)):
        if pose is not None:
            g("switch_flag_set" if pose else "switch_flag_clear", 41, 1)
        vu = etape(x, fois)
        if vu != bon:
            yield f"joueur à {x}, {fois} images : états {vu[0]}, obstacle {vu[1]}, attendu {bon}"
    # quelqu'un est-il près ? 12 joueurs possibles, ceux de l'étage seulement
    rng = random.Random(2)
    for _ in range(24):
        places = {k: (rng.choice((10, 60, 90)), rng.choice((1, 1, 2))) for k in rng.sample(range(12), rng.randrange(4))}
        for k in range(12):
            g.b.w32(JOUEURS + 4 * k, DONNEES + 0x400 * k if k in places else 0)
            if k in places:
                g.b.w32(DONNEES + 0x400 * k + 0x37C, places[k][1])
                g.b.poke(DONNEES + 0x400 * k + 0x3C, struct.pack("<3f", places[k][0], 0, 0))
        pres = any(x < 75 and e == 1 for x, e in places.values())
        vu = [g("TObjDoor_check_players_in_radius", d, mode, fargs=(flottant(75),)).r[0] for mode in (0, 1, 2)]
        if vu != [pres, not pres, 0]:
            yield f"joueurs {places} : {vu}"


def triangle(a, b, c, drapeaux):
    """Polygone de collision de 0x44 octets : sommets, normale, centre, rayon, drapeaux."""
    u, v = [y - x for x, y in zip(a, b)], [y - x for x, y in zip(a, c)]
    nrm = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
    l = math.sqrt(sum(x * x for x in nrm))
    nrm = [x / l for x in nrm]
    o = [(x + y + z) / 3 for x, y, z in zip(a, b, c)]
    return (a, b, c, nrm), struct.pack("<16fI", *a, *b, *c, *nrm, *o, max(math.dist(o, p) for p in (a, b, c)) + 0.01, drapeaux)


@regle("CARTE-6")
def sols(j):
    """Un point au-dessus d'un sol fabriqué trouve ce sol, à la bonne hauteur ; sans sol ou sans le bon masque : rien.
    Les genres 4, 8 et 16 (eau, ...) ont leur propre réponse quand on les demande. Deux défauts d'origine, nommés : entre
    plusieurs sols superposés c'est le DERNIER de la liste qui est rendu, pas le plus proche (8C011D4E : la comparaison ne
    saute pas l'écriture) ; un sol en pente dont un sommet est plus bas que le point est trouvé même au-dessus de lui."""
    g = Banc7(j)
    rng = random.Random(6)
    polys, cellules, a = [], [], DONNEES
    f32 = lambda *x: struct.unpack(f"<{len(x)}f", struct.pack(f"<{len(x)}f", *x))
    for c in range(6):
        cx, cz, cr, lot = rng.uniform(-60, 60), rng.uniform(-60, 60), rng.uniform(80, 200), []
        for k in range(8):
            y, pente = rng.choice((0, 0, 50, -80)), rng.choice((0, 0, 15))
            x, z, r = rng.uniform(-150, 150), rng.uniform(-150, 150), rng.uniform(30, 90)
            t = [f32(x + r * math.cos(w), y + rng.uniform(-pente, pente), z - r * math.sin(w)) for w in (0.3, 2.4, 4.5)]
            if k == 5:
                t.reverse()                          # face vers le bas : jamais un sol
            masque = rng.choice((1, 1, 1, 2, 0x100, 5, 9, 0x11, 4))
            lot.append((*triangle(*t, masque), masque, (cx, cz, cr), a + 0x100 + 0x44 * k))
        g.b.poke(a + 0x100, b"".join(p[1] for p in lot)), g.b.w32(a, len(lot), a + 0x100)
        cellules.append(struct.pack("<I4fI", a, cx, 0, cz, cr, 0x11F if c else 1))
        polys += [(*p[:3], 0x11F if c else 1, *p[3:]) for p in lot]
        a += 0x400
    g.b.poke(a, b"".join(cellules) + bytes(0x18))
    g("TObjMapCsn_set_entries_from_table", g.b.r32(0x8C4ED0E0), a)
    trouves = 0
    for k in range(300):
        p = f32(rng.uniform(-200, 200), rng.choice((200, 30, 10, -40, -200)), rng.uniform(-200, 200))
        masque = rng.choice((1, 1, 2, 0x103, 0x40, 5, 9, 0x11, 0x1F))
        bits, place, mieux, rep, bord = 0, None, 2e5, {}, False
        for (s1, s2, s3, nrm), _o, m, mc, (cx, cz, cr), adresse in polys:
            ecart = math.hypot(cx - p[0], cz - p[2]) - cr
            c = [(u[2] - p[2]) * (v[0] - p[0]) - (u[0] - p[0]) * (v[2] - p[2]) for u, v in ((s1, s2), (s2, s3), (s3, s1))]
            bord |= abs(ecart) < 0.01 or min(abs(x) for x in c) < 0.5
            if ecart > 0 or not mc & masque or not m & masque or nrm[1] < 1e-7 or all(s[1] > p[1] for s in (s1, s2, s3)) or min(c) < 0:
                continue
            h = s1[1] + (nrm[0] * (s1[0] - p[0]) + nrm[2] * (s1[2] - p[2])) / nrm[1]
            genre = next((x for x in (4, 8, 16) if x & m & masque), 1)
            if genre > 1:
                bits, place = bits | genre, {4: 1, 8: 3, 16: 3}[genre]
            elif p[1] - h < mieux - 0.02:
                bits, place, mieux = bits | 1, 0, p[1] - h
            elif p[1] - h < mieux + 0.02 and place:
                bord = True                          # même hauteur à l'arrondi près : on ne sait pas qui gagne
            rep[place] = (h, m, nrm, adresse)
        if bord:
            continue
        g.b.poke(DONNEES + 0x8000, struct.pack("<3f", *p))
        r = g.r("csnVecterUnder", DONNEES + 0x8000, masque)
        if bool(r) != bool(bits & 1) or rep and g.b.r32(0x8C428A80) != bits:
            yield f"sous {p}, masque {masque:#x} : genres {g.b.r32(0x8C428A80):#x}, attendu {bits:#x}"
            continue
        trouves += bits & 1
        for place, (h, m, nrm, adresse) in rep.items():
            q = g.b.r32(0x8C428A84) + 0x20 * place
            x, y, z, n1, n2, n3 = struct.unpack("<6f", g.b.peek(q, 24))
            if abs(y - h) > 0.05 or (x, z) != (p[0], p[2]) or math.dist((n1, n2, n3), nrm) > 1e-4 or g.l32(q + 24, 2) != (m, adresse):
                yield f"sous {p}, masque {masque:#x} : sol à {y:.2f}, attendu {h:.2f}"
    if trouves < 40:
        yield f"seulement {trouves} points au-dessus d'un sol"
