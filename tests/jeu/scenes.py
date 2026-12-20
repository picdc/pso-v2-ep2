"""Scènes chargées : PNJ et monstres, temps par image (phase 180, docs/dc/300).

python3 tests/jeu/scenes.py GDI NOM --zones 2,3 [--pnj 3] [--ecran 94] [--coeurs 0-1] [--vidages DOSSIER]

GDI : disque avec l'afficheur de temps (tools/dc/chrono180.py). Partie en ligne en Hard sur un newserv local, Flycast isolé.
Dans chaque zone, le joueur est posé près de chaque objet : les salles se peuplent. On garde l'endroit qui a le plus de
monstres proches, et on y lit les temps. Flycast ne compte ni les caches ni la puce graphique comme une console."""
import argparse
import csv
import json
import pathlib
import struct
import sys

from enligne import ENTITES, JOUEUR, NB_ENTITES, POS, PV, aller, attendre, connexion, creer_partie, menu_mode, moi
from pilote import Panne, Partie

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from common import BASE, exe, functions                      # noqa: E402

ICI = pathlib.Path(__file__).resolve().parent
ETAT = 0x8C298E80                                            # State de ext/chrono180/chrono180.cpp
SORTES = ("logique", "dessin", "cpu", "attente", "gpu", "image")
MODELES = (10, 4, 20)
PAS = 80.0                                                   # une visite par carré de cette taille
PROCHE = 250.0
BOSS = (11, 12, 13, 14)
PATCHS = [(0x8C2F91F0, 0x8C2F91F4), (0x8C296BA0, 0x8C299674)]   # données changées par nos disques : 156, et la zone libre


def classes():
    with open(ICI.parent / "classes.csv", newline="") as f:
        return {int(r["vtable"], 16): r["nom"] for r in csv.DictReader(f) if r["vtable"] and r["sorte"] != "objet"}


def entites(p):
    """[(adresse, vtable, x, y, z)]"""
    t = p.lua(f"""local m, r = flycast.memory, {{}}
        for i = 0, m.read32({NB_ENTITES}) - 1 do local q = m.read32({ENTITES} + 4 * i)
            if q > 0x8C000000 and q < 0x8D000000 then
                r[#r + 1] = string.format('%d,%d,%d,%d,%d', q, m.read32(q + 0x18), m.read32(q + 0x3C), m.read32(q + 0x40), m.read32(q + 0x44)) end end
        return table.concat(r, ';')""")
    f = lambda v: struct.unpack("<f", struct.pack("<I", v))[0]
    return [(a, v, f(x), f(y), f(z)) for a, v, x, y, z in (map(int, e.split(",")) for e in t.split(";") if e)]


def soigner(p):
    """Personne ne meurt pendant la mesure."""
    p.lua(f"""local m = flycast.memory
        for i = 0, 3 do local q = m.read32({JOUEUR} + 4 * i) if q ~= 0 then m.write16(q + {PV}, m.read16(q + 0x198)) end end""")


def poser(p, x, y, z):
    j = moi(p)
    for k, v in enumerate((x, y + 2, z)):
        p.w32(j + POS + 4 * k, struct.unpack("<I", struct.pack("<f", v))[0])


def temps(p):
    """Dernière seconde mesurée par l'afficheur, en ms ; sans lui, rien."""
    b = struct.unpack("<70I", p.lire(ETAT, 280))
    k = 3 + 12                                               # start, frames, late, sum[6]
    n = b[k]
    if not 0 < n <= 30:
        return {}
    r = {s: [round(b[k + 2 + 2 * i] * 0.00128 / n, 2), round(b[k + 3 + 2 * i] * 0.00128, 2)] for i, s in enumerate(SORTES)}
    return r | {"perdues": b[k + 1], "images": b[k]}


def zone(p, etage, monstres, visites=45):
    """Cherche la salle la plus peuplée de l'étage ; rend (nombre de monstres proches, position)."""
    vus, meilleur = set(), (0, None)
    a_voir = [e for e in entites(p) if e[1] not in monstres]
    while a_voir and len(vus) < visites:
        _q, _v, x, y, z = a_voir.pop(0)
        c = (round(x / PAS), round(z / PAS))
        if c in vus or not -1e5 < x < 1e5:
            continue
        vus.add(c)
        poser(p, x, y, z)
        soigner(p)
        p.images(40)
        l = [e for e in entites(p) if e[1] in monstres]
        for m in l:
            n = sum((m[2] - o[2]) ** 2 + (m[4] - o[4]) ** 2 < PROCHE ** 2 for o in l)
            if n > meilleur[0]:
                meilleur = n, m[2:]
    return meilleur


def garder(p, dossier, nom):
    """Copie la mémoire ; le code du jeu y est remis à l'original (patchs du disque). Rend la liste des octets remis."""
    f = pathlib.Path(dossier) / f"{nom}.bin"
    p.copier_memoire(f)
    m, o = bytearray(f.read_bytes()), exe()
    remis = 0
    for a, (_n, taille, *_r) in functions().items():
        k = a - 0x8C000000
        if BASE <= a < BASE + len(o) and m[k:k + taille] != o[a - BASE:a - BASE + taille]:
            m[k:k + taille] = o[a - BASE:a - BASE + taille]
            remis += taille
    for a, b in PATCHS:
        m[a - 0x8C000000:b - 0x8C000000] = o[a - BASE:b - BASE]
    f.write_bytes(m)
    return remis


def jouer(gdi, nom, zones, pnj=3, ecran=94, coeurs="0-1", vidages=None, patch=None, ville=False):
    r, monstres = {}, classes()

    def noter(cle, **k):
        soigner(p)
        p.images(40)
        r[cle] = temps(p) | k | {"monstres": sorted(monstres[x[1]].removesuffix("_create") for x in entites(p) if x[1] in monstres)}
        p.photo(cle)
        if vidages:
            r[cle]["remis"] = garder(p, vidages, f"{cle}-{pnj}pnj")

    try:
        with Partie(gdi, nom, ecran, coeurs, serveur=True, patch=patch) as p:
            p.images(60)
            p.accelerer()
            menu_mode(p)
            p.accelerer(False)
            connexion(p)
            creer_partie(p)
            for k in range(pnj):
                p.ordre(f"cc $npc {MODELES[k]} {k + 1}", 10)
                attendre(p, lambda: p.r32(JOUEUR + 4 * (k + 1)), "PNJ créé", 20)
                p.images(60)
            p.images(150)
            if ville or not zones:
                noter("ville")
            for e in zones:
                p.accelerer()
                if e in BOSS:
                    aller(p, e)
                    for _ in range(30):                      # l'intro passe, le boss attaque
                        soigner(p)
                        p.images(30)
                    p.accelerer(False)
                    noter(f"zone{e}-boss")
                    continue
                aller(p, e)
                p.accelerer(False)
                noter(f"zone{e}-entree")
                p.accelerer()
                n, ou = zone(p, e, monstres)
                p.accelerer(False)
                if ou:
                    poser(p, *ou)
                for _ in range(3):
                    soigner(p)
                    p.images(45)
                noter(f"zone{e}-foule", proches=n)
    except Panne as x:
        r["panne"] = str(x)
        if p.x.poll() is None:
            p.photo("panne")
    (p.d / "resultat.json").write_text(json.dumps(r))
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--zones", default="2")
    ap.add_argument("--pnj", type=int, default=3)
    ap.add_argument("--ecran", type=int, default=94)
    ap.add_argument("--coeurs", default="0-1")
    ap.add_argument("--vidages", help="dossier des copies de la mémoire (hors du dépôt)")
    ap.add_argument("--ville", action="store_true")
    ap.add_argument("--patch", help="patch newserv envoyé d'office : patches/newserv/FrameTimes.s, pour un disque sans l'afficheur")
    a = ap.parse_args()
    r = jouer(a.gdi, a.nom, [int(x) for x in a.zones.split(",") if x], a.pnj, a.ecran, a.coeurs, a.vidages, a.patch, a.ville)
    for k, v in r.items():
        print(f"{k:9}", v)
    sys.exit("panne" in r)


if __name__ == "__main__":
    main()
