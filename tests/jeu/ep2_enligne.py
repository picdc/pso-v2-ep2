"""Partie en ligne de l'épisode 2, créée par la ligne « Ver.2 Episode 2 » du comptoir (phase 196, docs/dc/316-ep2-en-ligne.md).

  PSO_NEWSERV=../scratch/p181 python3 tests/jeu/ep2_enligne.py IMAGE_196.gdi NOM [--ecran 85]

L'image de la phase 196 n'a pas le numéro V2.5 (phase 181) : l'essai l'écrit avant la connexion (8C01534A, mov #0x2A,r6).
Puis : comptoir, création par la ligne 3 ; partie marquée par newserv ; étages Ep2 (zone 0x12) ; $npc ; Temple Alpha ; ville.
--temoin : ligne 2 (Ver.2) ; partie de l'épisode 1, non marquée.
"""
import argparse
import json
import sys

import enligne
from enligne import ZONES_OUVERTES, attendre, boutons, moi
from pilote import Panne, Partie
from version import journal
from visite import ETAGE, JOUEUR

VERSION, MOV2A = 0x8C01534A, 0xE62A
ACTIF, ZONES = 0x8C527F44, 0x8C4F2450


def creer_ep2(p, ligne=3):
    """Comme enligne.creer_partie, avec la ligne 3 du menu de version (2 : Ver.2, témoin)."""
    enligne.au_comptoir(p)
    for b in ("A", "A", "DOWN", "A"):                     # comptoir, équipe, créer
        p.bouton(b)
        p.images(70 if b == "A" else 15)
    p.photo("1-versions")
    boutons(p, *["DOWN"] * (ligne - 2))                  # curseur d'origine sur la ligne 2 (PSO Ver.2)
    p.images(20)
    p.photo(f"2-ligne{ligne}")
    for b in ("A", "A"):                                  # ligne 3, nom
        p.bouton(b)
        p.images(70)
    boutons(p, "A", *["DOWN"] * 5, "RIGHT", "RIGHT", "A")
    p.images(40)
    boutons(p, "UP", "UP", "A")
    p.images(40)
    boutons(p, "DOWN", "A")
    p.images(40)
    p.photo("3-equipe")
    boutons(p, "DOWN", "A")
    attendre(p, lambda: p.r32(ETAGE) == 0 and moi(p), "partie créée")
    p.images(240)


def temoin(gdi, nom, ecran):
    """Ligne 2 (Ver.2) : partie de l'épisode 1, non marquée ; C1 garde l'octet du jeu."""
    r = {}
    with Partie(gdi, nom, ecran, "2-3", serveur=True) as a:
        try:
            a.images(60)
            a.accelerer()
            enligne.menu_mode(a)
            a.accelerer(False)
            a.lua(f"flycast.memory.write16({VERSION}, {MOV2A})")
            enligne.connexion(a, aide=True)
            creer_ep2(a, 2)
            r["marquee"] = bool(journal(a, "Episode 2 game for a modified DC v2 disc"))
            r["actif"] = a.r32(ACTIF)
            enligne.aller(a, 1, 400)
            r["etage1"] = [a.r32(ETAGE), a.r32(ACTIF), a.r32(ZONES + 12)]
            a.photo("5-foret")
        except Panne as e:
            r["panne"] = str(e)
            if a.x.poll() is None:
                a.photo("panne")
        r["c1"] = journal(a, r"command=C1")[:2]
    r["ok"] = "panne" not in r and not r["marquee"] and r["actif"] == 0 and r["etage1"][:2] == [1, 0]
    return r


def jouer(gdi, nom, ecran):
    r = {}
    with Partie(gdi, nom, ecran, "2-3", serveur=True) as a:
        try:
            a.images(60)
            a.accelerer()
            enligne.menu_mode(a)
            a.accelerer(False)
            a.lua(f"flycast.memory.write16({VERSION}, {MOV2A})")   # jeu chargé, TLobby pas encore construit
            r["version"] = hex(int.from_bytes(a.lire(VERSION, 2), "little"))
            r["ecrans"] = enligne.connexion(a, aide=True)  # sans la phase 157 : répond aux écrans du modem
            creer_ep2(a)
            r["marquee"] = bool(journal(a, "Episode 2 game for a modified DC v2 disc"))
            r["actif"] = a.r32(ACTIF)
            r["zones"] = [a.r32(ZONES + 12 * i) for i in range(18)]
            a.photo("4-ville")
            a.ordre("cc $npc 10 1", 10)
            enligne.attendre(a, lambda: a.r32(JOUEUR + 4) or a.r32(JOUEUR + 8) or a.r32(JOUEUR + 12), "PNJ créé", 20)
            r["pnj"] = True
            enligne.aller(a, 1, 600)
            r["etage1"] = [a.r32(ETAGE), a.r32(ACTIF), a.r32(0x8C478370)]
            a.photo("5-temple")
            enligne.aller(a, 0, 400)
            r["masque"] = hex(a.r32(ZONES_OUVERTES))
        except Panne as e:
            r["panne"] = str(e)
            if a.x.poll() is None:
                a.photo("panne")
        r["ignorees"] = journal(a, r"Ignored error in subcommand")[:4]
        r["erreurs"] = journal(a, r"Error (processing|in client)")[:4]
        (a.d / "resultat.json").write_text(json.dumps(r))
    r["ok"] = ("panne" not in r and r["marquee"] and r["actif"] == 3 and r["zones"][1] == 0x12 and r.get("pnj")
               and r["etage1"][:2] == [1, 3] and not r["erreurs"])
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--ecran", type=int, default=93)
    ap.add_argument("--temoin", action="store_true")
    a = ap.parse_args()
    r = (temoin if a.temoin else jouer)(a.gdi, a.nom, a.ecran)
    for k, v in r.items():
        print(k, v)
    sys.exit(not r["ok"])


if __name__ == "__main__":
    main()
