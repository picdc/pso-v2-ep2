"""Disque « V2.5 » et disque au numéro d'origine sur le même newserv (phase 181, docs/dc/303).

PSO_NEWSERV=../scratch/p181 python3 tests/jeu/version.py V25.gdi ORIGINE.gdi NOM [--inverse | --refus]

Sans option : une V2.5 crée une équipe, une autre V2.5 la rejoint, le disque d'origine ne peut pas.
--inverse : le disque d'origine crée, la V2.5 ne peut pas rejoindre, un deuxième disque d'origine le peut.
--ep2 : l'équipe est une partie « Ver.2 Episode 2 » (phase 347).
--refus : newserv sans la branche V2.5 (sans PSO_NEWSERV) ; la V2.5 doit être refusée à la connexion."""
import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import enligne
import visite
from multi import equipe, rejoindre, salon
from pilote import Panne, Partie
from visite import ETAGE, JOUEUR


def journal(p, motif):
    return [x for x in (p.d / "serveur/newserv.log").read_text(errors="replace").splitlines() if re.search(motif, x)]


def tenter(p):
    """Les mêmes boutons que rejoindre(). Rend (étage, joueurs vus) ; hors d'une équipe, l'étage est celui du salon."""
    enligne.au_comptoir(p)
    for i in range(4):
        p.bouton("A")
        p.images(70)
        p.photo(f"refus-{i}")
    p.images(900)
    return p.r32(ETAGE), [i for i in range(4) if p.r32(JOUEUR + 4 * i)]


def numero(p):
    """Numéro de version que la console annonce (mov #n,r6 de TLobby_ctor, 8C01534A)."""
    return p.r32(0x8C015348) >> 16 & 0xFF


def jouer(hote, ami, exclu, nom, ecrans, creer=enligne.creer_partie):
    r = {}
    with Partie(hote, nom + "-hote", ecrans[0], "0-3", serveur=True) as a, \
            Partie(ami, nom + "-ami", ecrans[1], "0-3", chez=a, console=2) as b, \
            Partie(exclu, nom + "-exclu", ecrans[2], "0-3", chez=a, console=3) as c, ThreadPoolExecutor(3) as t:
        try:
            for x in [t.submit(salon, p, True) for p in (a, b, c)]:
                x.result()
            r["numeros"] = [hex(numero(p)) for p in (a, b, c)]
            creer(a)
            r["exclu"] = tenter(c)
            r["equipe_avant_ami"] = equipe(a)
            rejoindre(b)
            r["equipe"] = [equipe(a), equipe(b)]
            a.photo("equipe")
            b.photo("equipe")
            r["exclu_encore_la"] = c.p.poll() is None and c.r32(visite.MODE) == visite.EN_LIGNE
        except Panne as e:
            r["panne"] = str(e)
            for p in (a, b, c):
                if p.x.poll() is None:
                    p.photo("panne")
        r["erreurs"] = journal(a, r"Error (processing|in client)")[:8]
        (a.d / "resultat.json").write_text(json.dumps(r))
    r["ok"] = ("panne" not in r and r["exclu"][0] != 0 and r["equipe_avant_ami"][2] == [0] and r["exclu_encore_la"]
               and all(e[2] == [0, 1] for e in r["equipe"]) and not r["erreurs"])
    return r


def refus(gdi, nom, ecran):
    with Partie(gdi, nom + "-refus", ecran, "0-3", serveur=True) as p:
        p.images(60)
        p.accelerer()
        enligne.menu_mode(p)
        p.accelerer(False)
        try:
            vus = enligne.connexion(p)
        except Panne as e:
            vus = str(e)
        for _ in range(100):                                  # la connexion au serveur suit, avec ses messages
            p.images(60)
            p.bouton("A")
            if journal(p, "Error processing"):
                break
        p.images(300)
        p.photo("refus")
        r = dict(ecrans=vus, erreurs=journal(p, "unknown sub_version"), joueur=p.r32(JOUEUR))
    r["ok"] = bool(r["erreurs"]) and not r["joueur"]
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("v25")
    ap.add_argument("origine")
    ap.add_argument("nom")
    ap.add_argument("--inverse", action="store_true")
    ap.add_argument("--refus", action="store_true")
    ap.add_argument("--ep2", action="store_true")
    ap.add_argument("--ecrans", type=lambda s: [int(x) for x in s.split(",")], default=[None] * 3)
    a = ap.parse_args()
    if a.refus:
        r = refus(a.v25, a.nom, a.ecrans[0])
    elif a.inverse:
        r = jouer(a.origine, a.origine, a.v25, a.nom, a.ecrans)
    else:
        import ep2_enligne                                    # ici : ce module importe journal() d'un voisin
        r = jouer(a.v25, a.v25, a.origine, a.nom, a.ecrans, ep2_enligne.creer_ep2 if a.ep2 else enligne.creer_partie)
    for k, v in r.items():
        print(k, v)
    sys.exit(not r["ok"])


if __name__ == "__main__":
    main()
