"""Phase 445 (docs/dc/579) : butin de l'épisode 2 tiré par le serveur, à deux consoles.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/serveur445.py etages IMAGE.gdi NOM [--etages 10,11,7] [--mode shared|duplicate] [--rares] [--coeurs 4,5]
  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/serveur445.py olga IMAGE.gdi NOM [--mode shared|duplicate] [--coeurs 4,5]

etages : A et B sont ensemble sur l'étage, tuent et cassent des caisses, puis chacun ramasse deux objets et les sacs sont comparés.
olga : le combat d'olga368.py en Ultimate (ultime442.py), avec $allrare ; à la fin, son objet doit être là.
shared : un objet pour tous, la même liste chez A, chez B et au serveur. duplicate : un exemplaire par joueur ; ce que voient A et B réunis est
la liste du serveur, et les contenus sont les mêmes chez les deux avant tout ramassage.
Dans les deux modes, il faut au moins un objet, et aucun « No Episode 2 drop area » au journal."""
import argparse
import collections
import json
import pathlib
import re
import sys
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import butin438 as B  # noqa: E402
import enligne  # noqa: E402
import ep2_enligne  # noqa: E402
import multi  # noqa: E402

COMPARER = B.Banc.comparer
A_SERVEUR = []


def comparer_duplicate(k):
    """Chaque console contre la partie du serveur qu'elle voit : rien d'inconnu du serveur, et rien au serveur que personne ne voie."""
    f, s, bs, vus = COMPARER(k)
    f = {q: x for q, x in f.items() if q.startswith("fantômes")}
    tous = {}
    for q, (_e, tab, _it) in vus.items():
        tous.update(tab)
        d = [x for x in B.differences(tab, s, (q, "serveur")) if x[0] != "serveur seul"]
        if d:
            f[f"sol {q}/serveur"] = d
    if s.keys() - tous.keys():
        f["au serveur, vu de personne"] = sorted(s.keys() - tous.keys())
    return f, s, bs, vus


def poser_mode(mode, rares):
    creer = ep2_enligne.creer_ep2

    def creer_mode(p):
        creer(p)
        A_SERVEUR.append(p)
        B.mode_serveur(p, mode, rares)
    ep2_enligne.creer_ep2 = B.creer_ep2 = creer_mode
    if mode == "duplicate":
        B.Banc.comparer = comparer_duplicate


def zones(p):
    """Tirages du serveur, par étage et zone, et refus faute de zone."""
    motif = r"Creating item from Episode 2 (enemy|box) \w+ \(area (\w+)"
    c = collections.Counter(" ".join(re.search(motif, x).groups()) for x in B.journal(p, motif))
    return dict(c), len(B.journal(p, r"No Episode 2 drop area"))


def envoyes(p):
    """{client: [(étage, contenu), …]} : les objets que le serveur a créés et envoyés à chacun (6x5F). Le sol ne suffit pas : un joueur qui
    frappe au bouton A ramasse aussi ce qui est à ses pieds."""
    r, t = {}, (p.d / "serveur/newserv.log").read_text(errors="replace")
    for nom, h in re.findall(r"Sending to (C-\w+)[^\n]*\n((?:[0-9A-F]{4} \| [^\n]*\n)+)", t):
        b = bytes(int(x, 16) for l in h.splitlines() for x in l[7:55].split())
        if b[0] in (0x60, 0x62) and b[4] == 0x5F and len(b) >= 0x30:
            r.setdefault(nom, []).append((b[8], b[0x18:0x24].hex(), b[0x28:0x2C].hex()))
    return r


def etages(o):
    c, r, ko = o.coeurs.split(","), {}, []
    with B.Partie(o.gdi, o.nom + "-a", None, c[0], serveur=True) as a, B.Partie(o.gdi, o.nom + "-b", None, c[1], chez=a, console=2) as b, \
            ThreadPoolExecutor(2) as t:
        k = B.Banc(a, b, t)
        k.caisses = set()
        k.deux(B.preparer, B.sac_de_depart(), o.atp)
        B.creer_ep2(a)
        B.L.installer(a)
        multi.rejoindre(b)
        B.L.installer(b)
        k.a_deux = True
        for e in [int(x) for x in o.etages.split(",")]:
            for p in (a, b):
                B.arriver(p, e)
                B.T.sans_mort_subite(p)
            morts, caisses = B.recolte(k, (a, b), e, B.T.arrets(a), 12)
            k.accord(f"étage {e}, à deux")
            vus = [collections.Counter(c for _o, _n, c in B.au_sol(p)) for p in (a, b)]
            if not vus[0] | vus[1] or o.mode == "shared" and vus[0] != vus[1]:
                ko.append(f"étage {e} : objets {vus}")
            pris = [B.prendre(p, n, 5) for p in (a, b) for _o, n, _c in B.au_sol(p)[:2]]
            k.accord(f"étage {e}, ramassé", avec_sacs=True)
            r[e] = dict(morts=morts, caisses=caisses, objets=[dict(v) for v in vus], pris=pris)
            print("  étage", e, r[e], flush=True)
        z, refus = zones(a)
        listes = list(envoyes(a).values())
        print("ENVOYÉS", [len(x) for x in listes], "identiques", len(listes) == 2 and listes[0] == listes[1], flush=True)
        if len(listes) != 2 or listes[0] != listes[1]:
            ko.append("objets envoyés différents")
        serveur = B.journal(a, r"Error (processing|in client)|Ignored error|disconnect")
        r.update(zones=z, sans_zone=refus, serveur=serveur, pas=k.r,
                 crees=[x.split("] ", 1)[-1] for x in B.journal(a, r"created item|Creating item from Episode 2")])
        (a.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False, default=str))
    ko += [x["quoi"] for x in k.r if x["ecarts"]] + serveur
    print("TIRAGES", z, "sans zone", refus)
    print("SERVEUR445", "RATÉ" if ko or refus or not z else "RÉUSSI", o.mode, ko)
    return bool(ko or refus or not z)


def olga(o):
    import ultime442 as U
    sys.argv = ["ultime442", "olga368", o.gdi, o.nom, "--coeurs", o.coeurs, "--tours", "200", "--atp", "3000"]
    faute = U.main()
    objets = [c for x in U.BILAN["butin"] for c in x["objets"]]
    z, refus = zones(A_SERVEUR[0])
    print("TIRAGES", z, "sans zone", refus, "objets", objets)
    ko = faute or refus or not objets or not z
    print("SERVEUR445", "RATÉ" if ko else "RÉUSSI", o.mode, "Olga Flow")
    return bool(ko)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("quoi", choices=("etages", "olga"))
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--etages", default="10,11,7")
    ap.add_argument("--mode", choices=("shared", "duplicate"), default="shared")
    ap.add_argument("--rares", action="store_true")
    ap.add_argument("--atp", type=int, default=6000)
    ap.add_argument("--coeurs", default="4,5")
    o = ap.parse_args()
    poser_mode(o.mode, o.rares or o.quoi == "olga")
    return (olga if o.quoi == "olga" else etages)(o)


if __name__ == "__main__":
    sys.exit(main())
