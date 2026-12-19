"""Tournée des classes créables (phase 160, lot 7) : python3 tests/classes.py [--zones 1,2] ; écrit tests/classes.csv.

Chaque zone est chargée par le jeu lui-même (game_mode_offline_change_floor, fichiers du disque), vidée de ses placements.
Puis, pour chaque fabrique des tables de création (objets 8C2F7920, ennemis 8C2FA308), une fois : une entrée de placement
seule sur l'étage, floor_create_object_sets ou floor_create_enemy_sets, IMAGES images complètes de TMainTask_run_task,
destruction différée, et comptes du tas. Un ennemi est en plus tué (PV à 0, drapeau « mort ») : exp = points reçus / points de sa fiche, butin = demandes /
ennemis qui demandent, annonce = nombre d'entrées déclarées vaincues."""
import argparse
import bisect
import csv
import functools
import pathlib
import struct

import jeu_charge as C
from banc import lib
from common import functions
from essais import _csv
from invariants import noms
from test_donnees_lecture import ENNEMIS, OBJETS, disque, table_creation

RESULTATS = pathlib.Path(__file__).resolve().parent / "classes.csv"
IMAGES, ATTENTE, AGONIE = 60, 10, 450                # vie ; images laissées à la destruction ; durée la plus longue d'une mort
SETS = {"objet": (0x8C47F750, 0x8C47F758, 0x44, 0x10, 0x40, "floor_create_object_sets"),
        "ennemi": (0x8C47F754, 0x8C47F7A0, 0x48, 0x14, 0x44, "floor_create_enemy_sets")}
RACINE, AIGUILLAGE, JOUEURS, TAS, CONTROLE = 0x8C45C9C8, 0x8C4809C0, 0x8C42D92C, 0x8C4EA2E0, 0x8C26C4E0
GARDE_BASSE = (0x8C004000, 0x4000)
BOSS = (11, 12, 13, 14)                              # salles de boss : les places du disque comptent
CHAMPS = ["sorte", "type", "zone", "fabrique", "nom", "vtable", "etat", "blocs", "restes", "scene", "mort", "exp", "butin", "annonce", "note"]


NOTES = 0x8E03E000                                   # ennemis qui ont demandé leur butin, notés par un faux
NOTER = struct.pack("<8HI", 0xD103, 0x6012, 0x7004, 0x2102, 0x2042, 0x000B, 0x0009, 0x0009, NOTES)   # *(*NOTES += 4) = r4


class TasAbime(Exception):
    pass


def blocs(lire, r32, tas, taille):
    """({adresse du bloc: taille} alloués, {adresse: taille} libres) d'un THeap ; TasAbime si la structure est fausse."""
    tete = r32(r32(tas))
    d = lire(tete, taille)
    libres, p = {}, struct.unpack_from("<I", d)[0]
    while p:
        if not tete < p < tete + taille - 7 or p in libres or p & 7:
            raise TasAbime(f"bloc libre {p:08X}")
        n, t = struct.unpack_from("<II", d, p - tete)
        if n and n <= p:
            raise TasAbime(f"liste libre décroissante en {p:08X}")
        libres[p] = t
        p = n
    pris, a = {}, tete + 8
    while a < tete + taille:
        t, = struct.unpack_from("<I", d, a - tete + 4)
        if t < 8 or t & 7 or a + t > tete + taille:
            raise TasAbime(f"bloc {a:08X}, taille {t:X}")
        if a not in libres:
            pris[a] = t
        a += t
    return pris, libres


class Scene(C.Jeu):
    """Une zone chargée, sans placements, le joueur à son point d'arrivée."""

    def __init__(self, zone, image=None, segments=None, vide=True, faux=None):
        super().__init__(disque(), image, segments, faux)
        self.zone = zone
        self.modeles = {}
        for sorte, (t, n, taille, *_r) in SETS.items():
            a, k = self.r32(t), 0
            self.modeles[sorte] = m = {}
            for z, nb in enumerate(self.r32(n, 18)):
                for _ in range(nb):
                    e = self.b.peek(a + taille * k, taille)
                    m.setdefault(struct.unpack_from("<H", e)[0], {}).setdefault(z, e)
                    k += 1
            if vide:
                self.b.w32(n, *[0] * 18)
        self.aller(zone)

    def aller(self, zone):
        self("area_dispatch_set_floor", AIGUILLAGE, zone, 0)
        self("game_mode_offline_change_floor")
        self.images(20)

    def images(self, n):
        for _ in range(n):
            self("TMainTask_run_task", RACINE, pas=2 * 10**7)

    def depart(self):
        lib().sh4_reset(self.b.c)
        self.ouverts.clear()

    def tas(self, tas=TAS, taille=0x60000):
        return blocs(self.b.peek, self.r32, tas, taille)

    def naitre(self, sorte, typ, enfants):
        """Crée un objet par le chemin du jeu ; rend son adresse (0 : la fabrique n'a rien rendu)."""
        t, n, taille, pos, ptr, fn = SETS[sorte]
        e = self.modeles[sorte].get(typ, {})
        e = bytearray(e.get(self.zone) or next(iter(e.values()), bytes(taille)))
        struct.pack_into("<HHH", e, 0, typ, 0, 0)
        if self.zone not in BOSS:
            x, y, z = struct.unpack("<3f", self.b.peek(self.r32(JOUEURS) + 0x3C, 12))
            struct.pack_into("<3f", e, pos, x + 60, y, z + 20)
        if sorte == "objet":
            struct.pack_into("<HH", e, 8, 0x4000, 0)
        else:
            struct.pack_into("<H", e, 6, struct.unpack_from("<H", e, 6)[0] or enfants)
            struct.pack_into("<HHH", e, 0xA, 0x1000, 0, 0)
        self.entree = self.r32(t)
        self.b.poke(self.entree, bytes(e))
        self.b.w32(n + 4 * self.zone, 1)
        self(fn, self.zone, pas=10**7)
        return self.r32(self.entree + ptr)

    def arbre(self):
        """Adresses de toutes les tâches accrochées."""
        vus, pile = set(), [RACINE]
        while pile:
            o = pile.pop()
            while o and o not in vus:
                vus.add(o)
                o, bas = self.r32(o + 0xC), self.r32(o + 0x14)
                pile.append(bas)
        return vus

    def vivant(self, o, vt):
        return self.r32(o + 0x18) == vt              # un destructeur pose toujours la vtable de TObject


def nom(a):
    f = sorted(functions())
    i = bisect.bisect_right(f, a) - 1
    return f"{functions()[f[i]][0]}+{a - f[i]:X}" if i >= 0 else f"{a:08X}"


@functools.lru_cache(None)
def classes():
    return {int(r["vtable"], 16): r["class"] for r in _csv("class-hierarchy.csv")}


def essayer(s, sorte, typ, fab, enfants, images=IMAGES):
    """Une ligne de résultat."""
    r = dict.fromkeys(CHAMPS, "") | dict(sorte=sorte, type=f"{typ:04X}", zone=s.zone, fabrique=f"{fab:08X}", nom=functions()[fab][0])
    s.depart()
    avant, etape = s.tas()[0], "naissance"
    try:
        o = s.naitre(sorte, typ, enfants)
        if not o:
            r["etat"] = "nulle"
            return r
        vt = s.r32(o + 0x18)
        r["vtable"], r["blocs"] = f"{vt:08X}", len(s.tas()[0].keys() - avant.keys())
        etape = "vie"
        s.images(images)
        vie = s.tas()[0]
        etape = "destruction"
        if s.vivant(o, vt):
            p = s.r32(o + 0x10)
            c = p if p - 8 in vie and s.r32(p + 0x18) == CONTROLE else o
            s.b.poke(c + 4, struct.pack("<H", struct.unpack("<H", s.b.peek(c + 4, 2))[0] | 1))
        else:
            r["note"] = "se détruit seul"
        s.images(ATTENTE)
        def restants():                              # nés avec l'objet, encore là : ni libres, ni tâches de la scène
            tas, arbre = s.tas()[0], s.arbre()
            r = {a for a, t in tas.items() if vie.get(a) == t and avant.get(a) != t}
            return {a for a in r if a + 8 not in arbre}, {a for a in r if a + 8 in arbre}
        restes, scene = restants()
        if restes:                                   # effets en cours : on leur laisse le temps de finir
            s.images(240)
            restes, scene = restants()
        r["restes"] = len(restes)
        r["scene"] = " ".join(sorted({classes().get(s.r32(a + 0x20), "?") for a in scene}))
        r["etat"] = "reste" if restes else "ok"
        if s.b.peek(*GARDE_BASSE) != bytes(GARDE_BASSE[1]):
            r["etat"] = "mémoire basse écrite"
    except C.Plante as e:
        r["etat"], r["note"] = f"plante ({etape})", f"{e.args[0]} {e.args[1]:08X} {nom(e.args[1])}"
    except TasAbime as e:
        r["etat"], r["note"] = f"tas abîmé ({etape})", str(e)
    return r


def tuer(s, r, typ, enfants):
    """Complète la ligne d'un ennemi : durée de sa mort, expérience, butin, annonce."""
    s.depart()
    j = s.r32(JOUEURS)
    stats = s.r32(j + 0x184)
    s.b.w32(NOTES, NOTES)
    try:
        o = s.naitre("ennemi", typ, enfants)
        vt = s.r32(o + 0x18)
        s.images(30)
        if not s.vivant(o, vt):
            return
        s.b.w32(stats + 0x1C, 1000)
        due = s.r32(s.r32(o + 0x184) + 0x1C) if s.r32(o + 0x184) else 0
        s("entity_set_hp_clamped", o, 0)
        annonces = s.suivis
        s.b.poke(o + 0x1B6, bytes(2))
        s.b.poke(o + 0x306, bytes(2))
        s.b.w32(o + 0x34, s.r32(o + 0x34) | 0xA00)
        for k in range(AGONIE):
            s.images(1)
            if k % 10 == 9 and not s.vivant(o, vt):
                break
        r["mort"] = k + 1 if k + 1 < AGONIE else "persiste"
        r["exp"] = f"{s.r32(stats + 0x1C) - 1000}/{due}"
        n = (s.r32(NOTES) - NOTES) // 4
        r["butin"] = f"{n}/{len({s.r32(NOTES + 4 + 4 * i) for i in range(n)})}"
        r["annonce"] = s.suivis - annonces
        if bool(struct.unpack("<H", s.b.peek(s.entree + 2, 2))[0] & 8) != bool(r["annonce"]):
            r["note"] = "vaincue sans message 6x76"
    except C.Plante as e:
        r["mort"], r["note"] = "plante", f"{e.args[0]} {e.args[1]:08X} {nom(e.args[1])}"
    except TasAbime as e:
        r["mort"], r["note"] = "tas abîmé", str(e)


def tournee(zones=range(18), image=None, segments=None, dire=None):
    vus, out = set(), []
    for z in zones:
        a_faire = [(sorte, t, f, n) for sorte, table in (("objet", OBJETS), ("ennemi", ENNEMIS))
                   for t, (f, _d, n) in table_creation(table, z).items() if (sorte, f) not in vus]
        if not a_faire:
            continue
        s = Scene(z, image, segments)
        s.b.poke(noms()["enemy_request_item_drop"], NOTER)
        s.b.suivre(noms()["send_set_entity_set_flags"])
        s.b.figer()
        for sorte, t, f, n in a_faire:
            if (sorte, f) in vus:
                continue
            vus.add((sorte, f))
            r = essayer(s, sorte, t, f, n)
            if sorte == "ennemi" and r["etat"] in ("ok", "reste") and not r["nom"].startswith("TObjNpc"):
                tuer(s, r, t, n)
            out.append(r)
            if dire:
                dire(r, s)
    return out


def aller_retour(a, b, image=None, segments=None):
    """Étages a et b avec leurs vrais placements, visités trois et deux fois : [(étage, blocs, place libre, mémoire système libre)]."""
    s, out = Scene(a, image, segments, vide=False), []
    for z in (b, a, b, a):
        s.aller(z)
        pris, libres = s.tas()
        s("syMallocStat", NOTES, NOTES + 4)
        out.append((z, len(pris), sum(libres.values()), s.r32(NOTES)))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--zones", default=",".join(map(str, range(18))))
    a = ap.parse_args()
    zones = [int(x) for x in a.zones.split(",")]
    out = tournee(zones, dire=lambda r, s: print(*[r[c] for c in CHAMPS], flush=True))
    if zones == list(range(18)):
        with open(RESULTATS, "w", newline="") as f:
            w = csv.DictWriter(f, CHAMPS, lineterminator="\n")
            w.writeheader()
            w.writerows(out)


if __name__ == "__main__":
    main()
