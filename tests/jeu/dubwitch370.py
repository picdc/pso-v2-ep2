"""Phase 370 (docs/dc/568) : un Dubwitch détruit pendant qu'un autre joueur n'est pas sur l'étage. Témoin en épisode 1, puis épisode 2.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/dubwitch370.py IMAGE.gdi NOM [--ep1] [--etages 6,7] [--coeurs 4,5]

La destruction est provoquée : le bit « mort » (0x800) est posé sur le Dubwitch de A, puis le jeu fait le reste (TOCtrlDubchik::run_task,
phase 6). Cas « ville » : B est dans la partie, en ville. Cas « présent » : B est sur l'étage. Un Dubchic tué sert de comparaison.
Rend, par cas, ce que B voit ensuite. Aucun verdict : c'est une mesure."""
import argparse
import contextlib
import math
import pathlib
import struct
import sys
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import quatre370 as Q  # noqa: E402
import temple359 as T  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Partie  # noqa: E402

DUBWITCH, DUBCHIC = 0x8C27E23C, 0x8C27227C


def vus(p, vt):
    return {i: v for i, v in D.releve(p)["vivants"].items() if v["vt"] == vt}


def etat(p, i):
    r = D.releve(p)
    v = r["vivants"].get(i)
    return dict(debout=v is not None, pv=v and v["pv"], fiche_vaincue=i in r["vaincus"], etat=r["ennemis"][i - 0x1000])


def chercher(p, etage):
    """A avance et tue, arrêt après arrêt, du plus près au plus loin d'un Dubwitch des placements, jusqu'à ce qu'il en sorte un."""
    nb = struct.unpack("<18i", p.lire(D.FICHES, 72))
    f = p.lire(p.r32(D.ENNEMIS) + 72 * sum(nb[:etage]), 72 * nb[etage])
    f = [(*struct.unpack_from("<2h", f, k + 12), struct.unpack_from("<3f", f, k + 20)) for k in range(0, len(f), 72) if f[k:k + 2] == b"\x85\0"]
    print(f"étage {etage} : placements de Dubwitch (salle, vague, position)", f, flush=True)
    if not f:
        return []
    f.sort(key=lambda x: x[1])
    loin = lambda x: min(math.dist(x, y[2]) for y in f)
    for n, x in enumerate(sorted(T.arrets(p), key=loin)):
        print("    arrêt", n, round(loin(x)), flush=True)
        D.aller_sur(p, *x, 40)
        rates = calme = 0
        while calme < 2 and rates < 3:
            if w := sorted(vus(p, DUBWITCH)):
                return w
            v = [i for i, y in D.releve(p)["vivants"].items() if not y["mort"]]
            if v:
                calme, rates = 0, rates + ((D.frapper(p, v[rates % len(v)], 300) or 0) <= 0)
            else:
                calme += 1
                p.images(60)
    return []


def tuer(p, i):
    o = D.releve(p)["vivants"][i]["o"]
    p.w32(o + D.DRAPEAUX, p.r32(o + D.DRAPEAUX) | D.MORT)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--ep1", action="store_true")
    ap.add_argument("--etages", default="6,7")
    ap.add_argument("--coeurs", default="4,5")
    o = ap.parse_args()
    c = o.coeurs.split(",")
    mesures = 0
    with contextlib.ExitStack() as pile, ThreadPoolExecutor(2) as t:
        a = pile.enter_context(Partie(o.gdi, o.nom + "-a", None, c[0], serveur=True, console=1))
        b = pile.enter_context(Partie(o.gdi, o.nom + "-b", None, c[1], chez=a, console=2))
        ensemble = lambda n: list(t.map(lambda p: p.images(n), (a, b)))
        Q.preparer(a, "RAcaseal", 6000)
        (enligne.creer_partie if o.ep1 else creer_ep2)(a)
        Q.preparer(b, "FOnewm", 1300)
        multi.rejoindre(b)
        for e in map(int, o.etages.split(",")):
            enligne.aller(a, e)
            ensemble(120)
            w = chercher(a, e)
            d = sorted(vus(a, DUBCHIC))
            print(f"étage {e} : Dubwitch {[*map(hex, w)]}, Dubchic {len(d)}", flush=True)
            if not w:
                continue
            tuer(a, w[0])                                  # B est en ville
            ensemble(300)
            print("  ville, A   ", hex(w[0]), etat(a, w[0]), flush=True)
            enligne.aller(b, e)
            ensemble(600)
            print("  ville, B   ", hex(w[0]), etat(b, w[0]), flush=True)
            mesures += 1
            if etat(b, w[0])["debout"]:
                D.aller_sur(b, *D.releve(b)["vivants"][w[0]]["pos"], 120)
                b.photo(f"debout-{e}")
                print("  B tout près", hex(w[0]), etat(b, w[0]), flush=True)
            for i in w[1:2]:                               # B est sur l'étage
                tuer(a, i)
                ensemble(600)
                print("  présent, A ", hex(i), etat(a, i), flush=True)
                print("  présent, B ", hex(i), etat(b, i), flush=True)
            for p in (a, b):
                enligne.aller(p, 0)
    print("MESURÉ" if mesures else "RIEN MESURÉ", mesures)
    return not mesures


if __name__ == "__main__":
    sys.exit(main())
