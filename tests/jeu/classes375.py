"""Phase 375 : HUcaseal, FOmar et RAmarl en ligne (docs/dc/475-classes-gc-reseau.md).

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/classes375.py IMAGE_V25.gdi DISQUE_ORIGINE NOM 10,9,1 [--ecrans 154,155,156]

Trois consoles au même salon : A et B sur notre image, C sur le disque d'origine. Classes données dans cet ordre, écrites dans
la fiche au menu. Notre image doit annoncer 0x2A seule (phase 378). Puis cartes de guilde
(6x06 injectées par la console de newserv), équipe de A et B, Forêt 1. Affiche ce que chaque console voit."""
import argparse
import pathlib
import re
import struct
import sys
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import banc_gc_dc  # noqa: E402
import enligne  # noqa: E402
import fiche_gc_dc as F  # noqa: E402
import multi  # noqa: E402
import visite  # noqa: E402
from pilote import Partie  # noqa: E402

DRAPEAUX = [0x25, 0x2A, 0x31, 0x45, 0x51, 0x52, 0x86, 0x89, 0x8A, 0x32, 0x85, 0x46]     # par classe
VUE = [0, 1, 2, 3, 4, 5, 6, 7, 8, 2, 7, 3]                                              # ce que voit un disque d'origine
VERSION, MOV2A = 0x8C01534A, 0xE62A


def salon(p, classe, nom, v25):
    p.images(60)
    p.accelerer()
    enligne.menu_mode(p)
    p.accelerer(False)
    f, a = bytearray(p.lire(p.r32(F.PTR_DC), F.TAILLE)), F.APPARENCE
    f[a:a + 16] = nom.encode().ljust(16, b"\0")
    f[a + 0x31] = classe
    struct.pack_into("<I", f, a + 0x34, DRAPEAUX[classe])
    dernier = (0, 0, 0, 0, 0) if classe < 9 else (0, 24, 0, 4, 0) if classe == 9 else (17, 3, 4, 0, 8)
    struct.pack_into("<5H", f, a + 0x38, *dernier)
    f[0] = 0
    f[F.OBJETS:F.OBJETS + F.NB_OBJETS * F.OBJET] = bytes(F.NB_OBJETS * F.OBJET)
    banc_gc_dc.dc_ecrire(p, p.r32(F.PTR_DC), bytes(f))
    if v25:
        if struct.unpack("<H", p.lire(VERSION, 2))[0] != MOV2A:
            sys.exit("l'image n'annonce pas 0x2A (phase 378)")
    enligne.connexion(p, aide=True)
    enligne.attendre(p, lambda: enligne.moi(p), "salon", avant=lambda: p.bouton("A"))
    p.images(700)


def vus(p):
    """{place : drapeaux de classe} des joueurs présents."""
    return {i: p.r32(j + 0x818) & 0xFFFF for i in range(12) if (j := p.r32(visite.JOUEUR + 4 * i))}


def marquees(p):
    """Places des joueurs dont la fiche est marquée (+0x32, bits 2 et 8) : le jeu leur met une robe noire en ligne."""
    return [i for i in range(12) if (j := p.r32(visite.JOUEUR + 4 * i)) and p.lire(j + 0x816, 1)[0] & 10]


def cartes(a, consoles, noms):
    """Chaque joueur envoie sa carte aux deux autres ; rend {(de, à) : classe reçue}."""
    lire = lambda: (a.d / "serveur/newserv.log").read_text(errors="replace")
    session = {m[2]: m[1] for m in re.finditer(r"from (C-\d+) \((\w+) Lv", lire())}
    debut = len(lire())
    for de in noms:
        for p, vers in zip(consoles, noms):
            if de != vers:
                b = bytearray(0x84)
                b[0:2] = b"\x06\x21"
                a.ordre(f"on {session[de]} ss " + (bytes((0x62, p.r32(enligne.EMPLACEMENT), 0x88, 0)) + b).hex(), 90)
    r = {}
    for m in re.finditer(r"Sending to C-\d+ \((\w+)[^\n]*command=6[02] flag=..\)\n((?:[0-9A-F]{4} \|[^\n]*\n)+)", lire()[debut:]):
        d = bytes.fromhex("".join(re.sub(r"[^0-9A-F ]", "", x.split("|")[1]) for x in m[2].splitlines()))
        if len(d) >= 0x88 and d[4] == 6:
            r[d[0x10:0x13].decode(), m[1]] = d[0x84]
    for p in consoles:                                    # « Do you receive Guild Card? » : oui
        p.images(120)
        for _ in range(4):
            p.bouton("A", apres=80)
        for _ in range(3):
            p.bouton("B", apres=60)
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("v25")
    ap.add_argument("origine")
    ap.add_argument("nom")
    ap.add_argument("classes")
    ap.add_argument("--ecrans", default="154,155,156")
    ap.add_argument("--sans-classes", help="image sans les classes GC, pour B : elle doit montrer ce que voit un disque d'origine")
    o = ap.parse_args()
    cl, e, noms = [int(x) for x in o.classes.split(",")], [int(x) for x in o.ecrans.split(",")], ("AAA", "BBB", "CCC")
    if cl[2] > 8:
        ap.error("le disque d'origine n'a que les classes 0 à 8")
    if o.sans_classes and cl[1] > 8:
        ap.error("B, sans les classes GC, n'a que les classes 0 à 8")
    fautes = []

    def attendu(quoi, vu, prevu):
        print("OK   " if vu == prevu else "FAUTE", quoi, vu, "" if vu == prevu else f"attendu {prevu}", flush=True)
        if vu != prevu:
            fautes.append(quoi)
    with Partie(o.v25, o.nom + "-a", e[0], "8-9", serveur=True) as a, Partie(o.sans_classes or o.v25, o.nom + "-b", e[1], "10-11", chez=a) as b, \
            Partie(o.origine, o.nom + "-c", e[2], "8-11", chez=a, console=3) as c, ThreadPoolExecutor(3) as t:
        P = (a, b, c)
        for x in [t.submit(salon, p, k, n, p is not c) for p, k, n in zip(P, cl, noms)]:
            x.result()
        place = [p.r32(enligne.EMPLACEMENT) for p in P]
        for p, n in zip(P, noms):
            attendu(f"salon vu par {n}", vus(p), {q: DRAPEAUX[VUE[k] if p is c or p is b and o.sans_classes else k] for q, k in sorted(zip(place, cl))})
            attendu(f"fiches marquées au salon, chez {n}", marquees(p), [])
            p.photo("1-salon")
        attendu("cartes de guilde", cartes(a, P, noms),
                {(d, v): VUE[k] if v == "CCC" else k for d, k in zip(noms, cl) for v in noms if v != d})
        enligne.creer_partie(a)
        multi.rejoindre(b)
        for etage in (0, 1):
            for p in (a, b):
                if etage:
                    enligne.aller(p, etage)
            for p, n in zip((a, b), noms):
                p.images(200)
                attendu(f"équipe, étage {etage}, vue par {n}", vus(p),
                        {i: DRAPEAUX[VUE[k] if p is b and o.sans_classes else k] for i, k in enumerate(cl[:2])})
                attendu(f"fiches marquées à l'étage {etage}, chez {n}", marquees(p), [])
                p.photo(f"2-etage{etage}")
        attendu("console d'origine toujours au salon", c.r32(visite.MODE), visite.EN_LIGNE)
        attendu("erreurs du serveur", [x for x in (a.d / "serveur/newserv.log").read_text(errors="replace").splitlines()
                                       if re.search(r"Error (processing|in client)", x)], [])
    return bool(fautes)


if __name__ == "__main__":
    sys.exit(main())
