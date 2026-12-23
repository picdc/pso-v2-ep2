"""Phase 400 : Flowen et Elly en ligne (docs/dc/500-flowen-elly.md).

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/apparences400.py IMAGE_V25.gdi DISQUE_ORIGINE NOM 0,8,1 [--pnj flowen,elly] [--ecrans 154,155,156]

Trois consoles au même salon : A et B sur notre image, C sur le disque d'origine, avec les classes données. A et B prennent
chacun une apparence par « $edit npc ». Chaque console doit afficher la bonne ligne de modèles : 17 ou 18 sur notre image, la
classe sur le disque d'origine, qui doit refuser le nom. Puis A et B quittent (sauvegarde), reviennent, et font équipe jusqu'en
Forêt 1. --retour : à la place, « $edit npc none »."""
import argparse
import pathlib
import re
import sys
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import enligne  # noqa: E402
import fiche_gc_dc as F  # noqa: E402
import multi  # noqa: E402
import visite  # noqa: E402
from classes375 import VUE, salon  # noqa: E402
from pilote import Partie  # noqa: E402

PNJ = {"ninja": (0, "J"), "rico": (1, "K"), "sonic": (2, "L"), "knuckles": (3, "M"), "tails": (4, "N"), "flowen": (5, "R"), "elly": (6, "S")}
LETTRE = "ABCDEFGHIOPQ"                                   # par classe, sur notre image
APPARENCE = 0x7E4                                        # dans le joueur


def lettres(p):
    """{place : lettre du modèle}, d'après les noms des textures du corps de chaque joueur (« pxtTb_... » : lettre du GC)."""
    r = {}
    for i in range(12):
        j = p.r32(visite.JOUEUR + 4 * i)
        if j:
            b = p.lire(j + 0xA98, 0x12C)                  # corps : 8 noms de 24 octets à +4, nombre à +0x128 ; le reste est ancien
            m = {x[1].decode() for x in re.finditer(rb"pxt([A-Y])b_", b[4:4 + 24 * b[0x128]])}
            r[i] = "".join(sorted(m))
    return r


def quitter_revenir(p):
    """« Quit Game » au salon, qui sauvegarde, puis retour au salon. En Ver.2, sans cela, l'apparence se perd en entrant en équipe."""
    for b in ("START", "UP", "A", "UP", "A"):
        p.bouton(b, apres=60)
    p.accelerer()
    enligne.attendre(p, lambda: p.r32(visite.MODE) not in (visite.EN_LIGNE, 27), "départ du salon")
    enligne.menu_mode(p)
    p.accelerer(False)
    fiche = p.r32(F.PTR_DC) + F.APPARENCE
    vu = p.lire(fiche + 0x1C, 1)[0], p.lire(fiche + 0x32, 1)[0] & 10
    enligne.connexion(p, aide=True)
    enligne.attendre(p, lambda: enligne.moi(p), "salon", avant=lambda: p.bouton("A"))
    p.images(700)
    return vu


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for x in ("v25", "origine", "nom", "classes"):
        ap.add_argument(x)
    ap.add_argument("--pnj", default="flowen,elly")
    ap.add_argument("--ecrans", default="154,155,156")
    ap.add_argument("--retour", action="store_true")
    o = ap.parse_args()
    cl, e, noms, pnj = [int(x) for x in o.classes.split(",")], [int(x) for x in o.ecrans.split(",")], ("AAA", "BBB", "CCC"), o.pnj.split(",")
    fautes = []

    def attendu(quoi, vu, prevu):
        print("OK   " if vu == prevu else "FAUTE", quoi, vu, "" if vu == prevu else f"attendu {prevu}", flush=True)
        if vu != prevu:
            fautes.append(quoi)
    with Partie(o.v25, o.nom + "-a", e[0], "8-9", serveur=True) as a, Partie(o.v25, o.nom + "-b", e[1], "10-11", chez=a) as b, \
            Partie(o.origine, o.nom + "-c", e[2], "8-11", chez=a, console=3) as c, ThreadPoolExecutor(3) as t:
        P = (a, b, c)
        for x in [t.submit(salon, p, k, n, p is not c) for p, k, n in zip(P, cl, noms)]:
            x.result()
        journal = lambda: (a.d / "serveur/newserv.log").read_text(errors="replace")
        session = {m[2]: m[1] for m in re.finditer(r"from (C-\d+) \((\w+) Lv", journal())}
        place = [p.r32(enligne.EMPLACEMENT) for p in P]
        GC = {"O": "J", "P": "K", "Q": "L", "R": "T", "S": "S"}         # les noms de textures gardent la lettre du GC
        normal = [LETTRE[k] for k in cl]
        nom = lambda l: GC.get(l, l)

        def voir(quoi, corps, qui=P):
            for p in qui:
                prevu = {q: nom(l) for q, l in corps(p)}
                attendu(f"{quoi}, vu par {noms[P.index(p)]}", lettres(p), prevu)
                p.photo(quoi.replace(" ", "-"))

        def p_numero(p):
            return p.lire(enligne.moi(p) + APPARENCE + 0x1C, 1)[0]

        def changer(n, x):
            a.ordre(f"on {session[n]} cc $edit npc {x}", 60)
            for p in P:
                p.images(500)
        origine = [LETTRE[VUE[k]] for k in cl]
        voir("1 salon", lambda p: sorted(zip(place, origine if p is c else normal)))
        for n, x in zip(noms, pnj):
            changer(n, x)
        vu = [PNJ[x][1] for x in pnj] + [normal[2]]
        voir("2 apparences", lambda p: sorted(zip(place, [origine[i] if PNJ[pnj[i]][0] > 4 else vu[i] for i in range(2)] + [origine[2]] if p is c else vu)))
        for p, n in zip(P, noms):
            print("     ", n, {i: p.lire(p.r32(visite.JOUEUR + 4 * i) + APPARENCE + 0x1C, 1)[0] for i in place}, flush=True)
        changer("CCC", "flowen")
        attendu("disque d'origine, flowen refusé", p_numero(c), 0)
        if o.retour:
            for n in noms[:2]:
                changer(n, "none")
            voir("3 retour", lambda p: sorted(zip(place, origine if p is c else normal)))
        else:
            attendu("fiches sauvegardées", [x.result() for x in [t.submit(quitter_revenir, p) for p in (a, b)]], [(PNJ[x][0], 2) for x in pnj])
            c.images(300)
            enligne.creer_partie(a)
            multi.rejoindre(b)
            for etage in (0, 1):
                for p in (a, b):
                    if etage:
                        enligne.aller(p, etage)
                for p in (a, b):
                    p.images(200)
                voir(f"4 etage {etage}", lambda p: list(enumerate(vu[:2])), (a, b))
        attendu("console d'origine toujours au salon", c.r32(visite.MODE), visite.EN_LIGNE)
        attendu("erreurs du serveur", [x for x in journal().splitlines() if re.search(r"Error (processing|in client)", x)], [])
    return bool(fautes)


if __name__ == "__main__":
    sys.exit(main())
