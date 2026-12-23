"""Phases 405 à 407 (docs/dc/505-guichet-pnj.md) : recruter des PNJ au guichet de la guilde, en ligne.

  PSO_NEWSERV=../scratch/p263/ns python3 -I tests/jeu/guichet406.py IMAGE.gdi NOM [--ep2] [--ecran 154] [--coeurs 8-9] [--quete 58]

Partie en ligne, seul, en Hard. Au guichet : le premier menu, la liste, trois PNJ recrutés un par un (place, modèle, niveau
du joueur), puis « équipe pleine ». Forêt 1 (ou premier étage Ep2) et retour. « Quests » : la liste d'origine, B. Une quête
commence : les PNJ disparaissent ; au guichet pendant la quête, on en recrute un autre (newserv a libéré les places)."""
import argparse
import math
import pathlib
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import banc_gc_dc as B  # noqa: E402
import enligne  # noqa: E402
import ep2_enligne  # noqa: E402
from appel_local import appeler, installer  # noqa: E402
from enligne import JOUEUR, aller, attendre, moi  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from quete390 import entites, nom  # noqa: E402

EN_QUETE, SEQUENCE, CREER = 0x8C4ED300, 0x8C5154FC, 0x8C25BA98
LISTE = 0x8C516460                                       # quest_list_online
PARAM, STATS, TYPE, PVMAX, CHARGE = 0x5FC, 0x184, 0x308, 0x198, 0xBC4


def joueurs(p):
    """{place : (type, modèle, niveau affiché, PV max)}"""
    r = {}
    for i in range(4):
        j = p.r32(JOUEUR + 4 * i)
        if j:
            t = p.r32(j + TYPE) & 0xFFFF
            r[i] = t, p.r32(j + PARAM) if t == 3 else None, p.r32(p.r32(j + STATS) + 0x18) + 1, p.r32(j + PVMAX) & 0xFFFF
    return r


def parler(p):
    """Devant le guichet, puis A ; sinon, la fonction du jeu que le guichet appelle. Rend le moyen."""
    g = next((o for o in entites(p) if "Cloakroom" in nom(p, o)), None)
    if g:
        x, y, z = struct.unpack("<3f", p.lire(g + B.DC["pos"], 12))
        an = p.r32(g + 0x64)
        t = an * math.pi / 0x8000
        j = moi(p)
        B.dc_ecrire(p, j + B.DC["pos"], struct.pack("<3f", x + 22 * math.sin(t), y, z + 22 * math.cos(t)))
        B.dc_ecrire(p, j + B.DC["angle"], struct.pack("<I", (an + 0x8000) & 0xFFFF))
        p.images(60)
        p.bouton("A", apres=60)
    moyen = "guichet"
    if not p.r32(SEQUENCE):
        moyen = "appel"
        appeler(p, CREER, moi(p))
    attendre(p, lambda: p.r32(SEQUENCE), "guichet ouvert", 10)
    p.images(150)
    p.bouton("A", apres=150)                                  # « Welcome »
    return moyen


def recruter(p, rang, photo=None):
    p.bouton("DOWN", apres=20)
    if photo:
        p.photo(photo + "-menu")
    p.bouton("A", apres=120)
    for _ in range(rang):
        p.bouton("DOWN", apres=15)
    p.images(30)
    if photo:
        p.photo(photo + "-liste")
    p.bouton("A", apres=150)
    if photo:
        p.photo(photo + "-merci")
    fin(p)


def fin(p, touche="A"):
    for _ in range(8):
        if not p.r32(SEQUENCE):
            return
        p.bouton(touche, apres=60)
    raise Panne("guichet toujours ouvert")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--ep2", action="store_true")
    ap.add_argument("--ecran", type=int, default=154)
    ap.add_argument("--coeurs", default="8-9")
    ap.add_argument("--quete", type=int, default=58)
    o = ap.parse_args()
    fautes = []

    def attendu(quoi, vu, prevu):
        print("OK   " if vu == prevu else "FAUTE", quoi, vu, "" if vu == prevu else f"attendu {prevu}", flush=True)
        if vu != prevu:
            fautes.append(quoi)
    with Partie(o.gdi, o.nom, o.ecran, o.coeurs, serveur=True) as p:
        try:
            p.images(60)
            p.accelerer()
            enligne.menu_mode(p)
            p.accelerer(False)
            enligne.connexion(p, aide=True)
            (ep2_enligne.creer_ep2 if o.ep2 else enligne.creer_partie)(p)
            installer(p)
            niveau = joueurs(p)[0][2]
            print("      moi", joueurs(p), flush=True)
            for k, (rang, modele, place) in enumerate(((0, 10, 3), (7, 17, 2), (5, 37, 1))):
                print("      par", parler(p), flush=True)
                recruter(p, rang, f"{k + 1}")
                attendre(p, lambda: p.r32(JOUEUR + 4 * place), f"PNJ {modele}", 20)
                attendre(p, lambda: p.r32(p.r32(JOUEUR + 4 * place) + CHARGE) == 0, "modèle du PNJ", 20)
                attendu(f"PNJ {modele}", joueurs(p)[place][:3], (3, modele, niveau))
                x, y = (struct.unpack("<3f", p.lire(q + B.DC["pos"], 12)) for q in (moi(p), p.r32(JOUEUR + 4 * place)))
                attendu("à moins de 50 du joueur", math.dist(x, y) < 50, True)
                print("     ", joueurs(p), round(math.dist(x, y)), flush=True)
            p.photo("4-equipe")
            parler(p)
            p.bouton("DOWN", apres=20)
            p.bouton("A", apres=120)
            p.photo("5-pleine")
            fin(p)
            attendu("toujours quatre", len(joueurs(p)), 4)
            aller(p, 1, 400)
            attendu("étage 1", [v[:3] for v in joueurs(p).values()][1:], [(3, 37, niveau), (3, 17, niveau), (3, 10, niveau)])
            p.photo("6-etage1")
            aller(p, 0, 300)
            attendu("retour", len(joueurs(p)), 4)
            parler(p)
            p.bouton("A", apres=60)
            attendre(p, lambda: p.r32(LISTE) and p.r32(p.r32(LISTE) + 0x44), "liste des quêtes", 20, avant=lambda: p.bouton("A"))
            p.images(120)
            p.photo("7-quetes")
            fin(p, "B")
            attendu("B : pas de quête", [p.r32(EN_QUETE), len(joueurs(p))], [0, 4])
            if o.ep2:                                         # les quêtes de newserv sont de l'épisode 1
                return bool(fautes)
            p.ordre(f"cc $quest {o.quete}", 300)
            attendre(p, lambda: p.r32(EN_QUETE) and moi(p), "quête", 30)
            p.images(400)
            attendu("quête : PNJ détruits", len(joueurs(p)), 1)
            p.photo("8-quete")
            parler(p)
            recruter(p, 2, "9")
            attendre(p, lambda: len(joueurs(p)) == 2, "PNJ en quête", 20)
            attendu("PNJ en quête", [v[:3] for v in joueurs(p).values()][1], (3, 12, niveau))
            parler(p)
            p.bouton("A", apres=120)
            p.photo("10-question")
            p.bouton("A", apres=120)
            p.photo("11-oui-non")
            p.bouton("A", apres=120)                          # « No »
            fin(p)
            attendu("quête gardée", p.r32(EN_QUETE), 1)
        except Panne as e:
            print("FAUTE panne", e, flush=True)
            fautes.append("panne")
            if p.x.poll() is None:
                p.photo("panne")
        j = (p.d / "serveur/newserv.log").read_text(errors="replace")
        print("      erreurs du serveur", [x for x in j.splitlines() if "Error processing" in x][:4])
    return bool(fautes)


if __name__ == "__main__":
    sys.exit(main())
