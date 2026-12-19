"""Partie à deux contre un newserv local isolé (phase 160, lot 9) : python3 tests/jeu/multi.py GDI NOM [--vmu-hote FICHIER]

Deux Flycast, deux consoles inventées, la même équipe en Hard. Trois questions sur la progression partagée (156) :
rejoindre une équipe n'écrit rien dans la fiche hors ligne ; un boss vaincu sans l'invité ne compte que pour l'hôte ;
un boss vaincu avec l'invité compte pour les deux. --vmu-hote : hôte déjà avancé ; seule la première question est jouée."""
import argparse
import json
import math
import struct
import sys
from concurrent.futures import ThreadPoolExecutor

import boss
import enligne
import visite
from enligne import DRAGON, FORET1, HARD, POS, aller, attendre, drapeaux
from pilote import Panne, Partie
from visite import JOUEUR

DEROLLE = 12


def salon(p):
    p.images(60)
    p.accelerer()
    enligne.menu_mode(p)
    p.accelerer(False)
    enligne.connexion(p)


def rejoindre(p):
    """Du salon au comptoir, « Join a TEAM », première équipe de la liste."""
    enligne.au_comptoir(p)
    for _ in range(4):                                        # comptoir, équipe, rejoindre, équipe A
        p.bouton("A")
        p.images(70)
    attendre(p, lambda: p.r32(visite.ETAGE) == 0 and p.r32(visite.DIFF) == HARD and p.r32(JOUEUR) and p.r32(JOUEUR + 4),
             "équipe rejointe")
    p.images(240)


def vivants(p, diff=HARD):
    """Drapeaux de quête de la partie en cours (et non de la fiche)."""
    b = p.lire(boss.DRAPEAUX + 0x80 * diff, 0x80)
    return [i for i in range(0x400) if b[i >> 3] >> (7 - (i & 7)) & 1]


def ecart_positions(a, b):
    """Les deux consoles placent-elles chaque joueur au même endroit ? Plus grand écart, en unités du jeu."""
    def lieux(p):
        return [struct.unpack("<3f", p.lire(p.r32(JOUEUR + 4 * i) + POS, 12)) for i in range(2)]
    return round(max(math.dist(x, y) for x, y in zip(lieux(a), lieux(b))), 1)


def jouer(gdi, nom, ecrans=(97, 98), coeurs=("0-1", "2-3"), vmu_hote=None):
    r = {}
    with Partie(gdi, nom + "-hote", ecrans[0], coeurs[0], serveur=True, vmu=vmu_hote) as a, \
            Partie(gdi, nom + "-invite", ecrans[1], coeurs[1], chez=a) as b, ThreadPoolExecutor(2) as t:
        def deux(f, *args):
            return [x.result() for x in [t.submit(f, p, *args) for p in (a, b)]]

        def noter(etape):
            r[etape] = dict(zip(("hote", "invite"), deux(drapeaux)), partie_invite=vivants(b))
        try:
            deux(salon)
            enligne.creer_partie(a)
            rejoindre(b)
            r["ecart_ville"] = ecart_positions(a, b)
            noter("arrivee")
            aller(a, FORET1)
            aller(b, FORET1)
            r["ecart_foret"] = ecart_positions(a, b)
            a.photo("foret")
            b.photo("foret")
            noter("foret")
            if not vmu_hote:
                aller(b, 0)
                aller(a, DRAGON, 60)                          # l'hôte seul
                boss.combat(a, DRAGON, HARD)
                a.images(300)
                noter("dragon_sans_invite")
                aller(a, DEROLLE, 0)                          # ensemble ; le premier arrivé mène le combat
                aller(b, DEROLLE, 0)
                a.photo("derolle")
                b.photo("derolle")
                r["etats_derolle"] = boss.combat(a, DEROLLE, HARD)[1]
                a.images(300)
                noter("derolle_ensemble")
            deux(aller, 0)
            noter("retour")
        except Panne as e:
            r["panne"] = str(e)
            for p in (a, b):
                if p.x.poll() is None:
                    p.photo("panne")
        d = b.d
    if "panne" not in r:                                      # la fiche de l'invité, relue hors ligne sur sa console
        with Partie(gdi, nom + "-invite-hl", ecrans[1], coeurs[1], console=2,
                    vmu=d / "data/flycast/MK-51193_vmu_save_A1.bin") as p:
            try:
                p.images(60)
                p.accelerer()
                visite.demarrer(p)
                r["hors_ligne"] = drapeaux(p)
                visite.visiter(p, 0, HARD)
                r["zones"] = enligne.teleporteur(p)
                p.photo("teleporteur")
            except Panne as e:
                r["panne"] = str(e)
                p.photo("panne")
    (d / "resultat.json").write_text(json.dumps(r))
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--vmu-hote")
    ap.add_argument("--ecrans", type=lambda s: [int(x) for x in s.split(",")], default=[97, 98])
    a = ap.parse_args()
    r = jouer(a.gdi, a.nom, a.ecrans, vmu_hote=a.vmu_hote)
    for k, v in r.items():
        print(k, {x: [f"{i:x}" for i in y] for x, y in v.items()} if isinstance(v, dict) else v)
    sys.exit("panne" in r)


if __name__ == "__main__":
    main()
