#!/usr/bin/env python3
"""Phase 478 (docs/dc/624-recobox-au-mur.md) : une Recobox posée au mur, sans sol dessous, est-elle atteinte ? GameCube et Dreamcast.

  python3 -I tests/jeu/recobox478.py gc|dc --arme sabre|pistolet|rafoie|razonde --sortie DIR [--gdi DISC.gdi] [--ecran N] [--coeurs 6-8]

Jeu libre, Fonds marins hauts, cartes 0 (celle de q494) et 1 (celle de q502). Les Recobox naturelles de la salle 30 sont frappées sur place
(témoin), puis à la place exacte des quêtes, puis de retour sur le sol. Relevé : drapeaux de la sphère (2 au sol, 4 en l'air) et mort ou non."""
import argparse
import json
import math
import pathlib
import struct
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import banc_gc_dc as B  # noqa: E402
import dolphin  # noqa: E402
import fiche_gc_dc as F  # noqa: E402

P478 = dolphin.REPO.parent / "scratch" / "p478"
ARMES = dict(sabre="000100000000000000000000", pistolet="000600000000000000000000")
TECHNIQUES = dict(rafoie=2, razonde=8)                                   # niveau 15, lancées par le bouton de l'attaque ; classe FOnewearl
# carte : (déclencheur de la vague de la salle 30, [(nom, place dans le monde, salle)])
CARTES = {
    0: ((-574.1, 31.0, -0.7), [("q494 salle 4, fiche 34", (1699.6, -4.0, 990.3), 4), ("q494 salle 4, fiche 35", (1699.6, -4.0, 929.3), 4),
                             ("q494 salle 2, fiche 4 (vaincue au banc)", (-809.8, 26.0, -380.5), 2)]),
    1: ((-79.1, -59.0, 243.2), [("q502 salle 20, fiche 50", (815.0, -90.0, -740.0), 20), ("q502 salle 20, fiche 52", (945.0, -90.0, -740.0), 20)]),
}
TEMOINS = {0: [(-413.3, -83.4)], 1: [(-1234.2, 127.5), (-147.3, 251.1)]}  # Recobox naturelles de chaque carte : disent que la bonne carte est chargée
ECARTS = dict(sabre=(8, 14, 20, 28), pistolet=(30, 45, 60, 80), rafoie=(20, 40, 60), razonde=(8, 16, 30))


class Gc:
    e, c = ">", dict(sphere=0xA4, centre=0x2FC, **B.GC)

    def __init__(self, con):
        self.con, self.m, self.vt = con, con.mem, B.vtables_gc()

    def insister(self, f, *a):                                           # relais : requête refusée de temps en temps (E00)
        for _ in range(20):
            try:
                return f(*a)
            except dolphin.Panne:
                time.sleep(0.5)
        return f(*a)

    def lire(self, a, n):
        return self.insister(self.m.lire, a, n)

    def ecrire(self, z):
        self.insister(self.m.ecrirev, z)

    def r32(self, a):
        return self.insister(self.m.u32, a)

    def boites(self):
        return [o for o, n in self.insister(B.gc_monstres, self.con, self.vt) if n == "TObjEneRecobox"]

    def joueur(self):
        return self.r32(B.GC_JOUEURS)

    def attendre(self, s):
        time.sleep(s)

    def attaquer(self, b):
        self.con.bouton(b, tenu=0.1, apres=0.2)

    def photo(self, f):
        self.con.photo(f)


class Dc:
    e, c = "<", dict(sphere=0xDC, centre=0x324, **B.DC)

    def __init__(self, p, visite):
        self.p, self.v = p, visite

    def lire(self, a, n):
        return self.p.lire(a, n)

    def ecrire(self, z):
        for a, b in z:                                                   # mots entiers : dc_ecrire complète par des zéros
            d = a & ~3
            t = bytearray(self.p.lire(d, (a + len(b) + 3 & ~3) - d))
            t[a - d:a - d + len(b)] = b
            B.dc_ecrire(self.p, d, t)

    def r32(self, a):
        return self.p.r32(a)

    def boites(self):
        r = []
        for k in range(min(self.r32(B.DC_NB), 400)):
            o = self.r32(B.DC_ENTITES + 4 * k)
            if 0x8C010000 <= o < 0x8D000000:
                n = self.r32(o)                                          # nom de classe
                if 0x8C010000 <= n < 0x8D000000 and self.lire(n, 15).split(b"\0")[0] == b"TObjEneRecobox":
                    r.append(o)
        return r

    def joueur(self):
        return self.r32(self.v.JOUEUR)

    def attendre(self, s):
        self.p.images(round(60 * s))

    def attaquer(self, b):
        self.p.bouton(b, tenu=6, apres=12)

    def photo(self, f):
        self.p.photo("recobox478").replace(f)


def f3(x, a):
    return struct.unpack(x.e + "3f", x.lire(a, 12))


def drapeaux(x, o):
    return x.r32(x.r32(o + x.c["sphere"]) + 0x18)


def pv(x, o):
    return struct.unpack(x.e + "h", x.lire(o + x.c["pv"], 2))[0]


def vivante(x, o, vt, ident):
    return x.r32(o + x.c["vt"]) == vt and x.lire(o + x.c["id"], 2) == ident and pv(x, o) > 0


def deplacer(x, o, q, salle):
    """La salle suit : le verrouillage refuse une cible d'une autre salle que le joueur (8C0DA570)."""
    x.ecrire([(o + x.c["salle"], struct.pack(x.e + "H", salle)), (o + x.c["pos"], struct.pack(x.e + "3f", *q)), (o + x.c["centre"], struct.pack(x.e + "3f", q[0], q[1] + 20, q[2]))])
    x.attendre(2)


def frapper(x, o, arme):
    """Huit directions, trois ou quatre distances, plusieurs coups chacune. Rend la première (direction, distance) qui tue, ou None."""
    j, vt, ident, q = x.joueur(), x.r32(o + x.c["vt"]), x.lire(o + x.c["id"], 2), f3(x, o + x.c["pos"])
    x.ecrire([(o + x.c["pv"], struct.pack(x.e + "h", 1))])
    for d in ECARTS[arme]:
        for k in range(8):
            a = k * 0x2000
            s, c = math.sin(a * math.pi / 0x8000), math.cos(a * math.pi / 0x8000)
            for _ in range(2 if arme in TECHNIQUES else 5):
                x.ecrire([(j + x.c["pos"], struct.pack(x.e + "3f", q[0] - d * s, q[1] + 1, q[2] - d * c)), (j + x.c["angle"], struct.pack(x.e + "I", a)),
                          (j + x.c["salle_joueur"], x.lire(o + x.c["salle"], 2)),
                          (j + x.c["pvmax"], struct.pack(x.e + "H", 999)), (j + x.c["pv"], struct.pack(x.e + "2H", 999, 999))])
                x.attaquer("A" if arme in TECHNIQUES else B.BOUTON_ATTAQUE)
                if arme in TECHNIQUES:
                    x.attendre(1.5)
                if not vivante(x, o, vt, ident):
                    return dict(direction=hex(a), distance=d)
    return None


def essai(x, arme, d, cote, cartes, aller, forcer):
    r = []

    def noter(**k):
        r.append(k)
        print(json.dumps(k, ensure_ascii=False), flush=True)
        (d / f"{cote}-{arme}.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    for carte in cartes:
        ici, places = CARTES[carte]
        for _ in range(5):
            aller(carte)
            forcer()
            for _ in range(40):
                x.ecrire([(x.joueur() + x.c["pos"], struct.pack(x.e + "3f", *ici))])
                x.attendre(2)
                if len(x.boites()) >= 3:
                    break
            x.attendre(6)
            b = x.boites()
            if any(math.dist(t, f3(x, o + x.c["pos"])[::2]) < 30 for o in b for t in TEMOINS[carte]):
                break
            noter(carte=carte, quoi="autre carte, on recommence", boites=len(b))
        else:
            raise dolphin.Panne(f"carte {carte} jamais obtenue")
        noter(carte=carte, boites=len(b), places=[[round(v, 1) for v in f3(x, o + x.c["pos"])] for o in b])
        if not b:
            continue
        o = b.pop()
        noter(carte=carte, quoi="témoin sur place", drapeaux=hex(drapeaux(x, o)), tuee=frapper(x, o, arme))
        for n, q, salle in places:
            if not b:
                break
            o = b[-1]
            chez, sienne = f3(x, o + x.c["pos"]), struct.unpack(x.e + "H", x.lire(o + x.c["salle"], 2))[0]
            deplacer(x, o, q, salle)
            dr = drapeaux(x, o)
            m = frapper(x, o, arme)
            x.photo(d / f"{cote}-{arme}-c{carte}-{places.index((n, q, salle))}.png")
            noter(carte=carte, quoi=n, drapeaux=hex(dr), tuee=m)
            if m:
                b.pop()
                continue
            deplacer(x, o, chez, sienne)
            noter(carte=carte, quoi="la même, remise sur le sol", drapeaux=hex(drapeaux(x, o)), tuee=frapper(x, o, arme))
            b.pop()
    return r


def fiche(lire, ecrire, q, arme):
    """Arme de départ remplacée ; pour une technique : classe, niveaux, et la technique à la place de l'attaque normale (2, 0)."""
    if arme in ARMES:
        ecrire(q + F.OBJETS + 8, bytes.fromhex(ARMES[arme]))
        return
    ecrire(q + F.APPARENCE + 0x31, bytes([8]))
    ecrire(q + F.TECHNIQUES, bytes([14] * F.NB_TECHNIQUES))
    p = lire(q + F.PALETTES, 0x48)
    for i in range(0, 0x48, 4):
        if p[i:i + 2] == b"\2\0":
            ecrire(q + F.PALETTES + i, bytes([3, TECHNIQUES[arme]]))


def cote_gc(a, d):
    with dolphin.Console(f"p478-{a.arme}", dolphin.P220 / "carte-gc", ecran=a.ecran, coeurs=a.coeurs, dossier=P478 / f"dolphin-{a.arme}") as c:
        bouton = c.bouton

        def b(*x, **k):                                                  # l'arme de départ devient celle voulue, dès que la fiche est là
            q = c.mem.u32(F.PTR_GC)
            if 0x80000000 <= q < 0x81800000 and c.mem.u32(B.GC_MODE) != B.GC_HORS_LIGNE and c.mem.lire(q + F.APPARENCE + 0x31, 1) != b"\0":
                fiche(c.mem.lire, c.mem.ecrire, q, a.arme)
            return bouton(*x, **k)
        c.bouton = b
        B.gc_ville(c, 2)
        c.bouton = bouton
        x = Gc(c)
        essai(x, a.arme, d, "gc", a.cartes, lambda v: B.gc_aller(c, 10, (v, 0)), lambda: B.gc_forcer(c, x.joueur(), 3000, 1500))


def cote_dc(a, d):
    import pilote
    import visite
    pilote.BASES[1] = pilote.BASE = dolphin.P220 / "flycast-base"        # console inventée
    with pilote.Partie(a.gdi, f"p478-{a.arme}", a.ecran, a.coeurs) as p:
        p.images(60)
        p.accelerer()
        B.dc_menu(p, visite, 2)
        q = p.r32(F.PTR_DC)
        x = Dc(p, visite)
        fiche(p.lire, lambda o, b: x.ecrire([(o, b)]), q, a.arme)
        essai(x, a.arme, d, "dc", a.cartes, lambda v: B.dc_aller(p, visite, 10, (19 + v, 0)), lambda: B.dc_forcer(p, x.joueur(), 3000, 1500))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cote", choices=("gc", "dc"))
    ap.add_argument("--arme", choices=(*ARMES, *TECHNIQUES), required=True)
    ap.add_argument("--sortie", type=pathlib.Path, required=True)
    ap.add_argument("--gdi")
    ap.add_argument("--ecran", type=int)
    ap.add_argument("--coeurs", default="6-8")
    ap.add_argument("--cartes", type=lambda s: [int(v) for v in s.split(",")], default=[0, 1])
    a = ap.parse_args()
    a.sortie.mkdir(parents=True, exist_ok=True)
    (cote_gc if a.cote == "gc" else cote_dc)(a, a.sortie)


if __name__ == "__main__":
    sys.exit(main())
