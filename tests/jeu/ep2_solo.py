"""Partie « épisode 2 V2.5 » sur newserv (doc 22, lot 3) : PSO_NEWSERV=../scratch/p181 python3 tests/jeu/ep2_solo.py V25.gdi NOM

Le client ne sait pas encore demander l'épisode 2 en ligne (lots 1 et 2) : l'essai remplace, avant la création de l'équipe,
l'instruction qui lit l'épisode dans TProtocol_send_create_game (8C02F3F0, mov.l @r2,r0) par mov #2,r0.
Puis : une deuxième V2.5 ne peut pas rejoindre ; $npc crée un PNJ ; un 6x0A vers un ennemi inconnu du serveur est relayé, sans erreur.
--temoin : sans le remplacement ; la deuxième console peut rejoindre, et le même 6x0A est une erreur qui ferme la connexion
(comportement d'origine de newserv)."""
import argparse
import json
import re
import sys

import enligne
import visite
from multi import equipe, salon
from pilote import Panne, Partie
from version import journal, tenter
from visite import JOUEUR

EPISODE_LU, MOV2 = 0x8C02F3F0, 0xE002
ENVOI_6X0A, TAMPON = 0x8C012E2C, 0x8C43B9F0            # enemy_send_state_6x0A ; floor_change_packet, libre en partie
INCONNU = 0xFFF                                          # au-delà de toute carte Ep1 (0x7FF existe : E-8D8)


def coup_inconnu(p):
    """enemy_send_state_6x0A(e, s) avec un faux ennemi : entité 0x1000 + 0xFFF, index 0xFFF ; s = des zéros."""
    p.lua(f"local m=flycast.memory; for i = 0, 0x7C, 4 do m.write32({TAMPON} + i, 0) end; "
          f"m.write16({TAMPON + 0x20}, {0x1000 + INCONNU}); m.write16({TAMPON + 0x30}, {INCONNU})")
    p.appel(ENVOI_6X0A, TAMPON, TAMPON + 0x40, n=30)
    p.images(240)
    return p.r32(visite.MODE) == visite.EN_LIGNE and p.r32(JOUEUR) != 0


def jouer(gdi, nom, ecrans, temoin):
    r = {}
    appel = __import__("pathlib").Path(__file__).resolve().parent / "Appel.s"
    with Partie(gdi, nom + "-hote", ecrans[0], "0-1", serveur=True, patch=appel) as a:
        try:
            salon(a)
            if not temoin:
                a.lua(f"flycast.memory.write16({EPISODE_LU}, {MOV2})")
            r["instruction"] = hex(int.from_bytes(a.lire(EPISODE_LU, 2), "little"))
            enligne.creer_partie(a)
            r["marquee"] = bool(journal(a, "Episode 2 game for a modified DC v2 disc"))
            # La deuxième console s'éteint ensuite : les ordres « cc » du serveur exigent un seul client connecté
            with Partie(gdi, nom + "-ami", ecrans[1], "2-3", chez=a, console=2) as b:
                salon(b)
                r["ami"] = tenter(b)
                r["equipe"] = equipe(a)
            a.images(600)
            a.ordre("cc $npc 10 1", 10)
            enligne.attendre(a, lambda: a.r32(JOUEUR + 4) or a.r32(JOUEUR + 8) or a.r32(JOUEUR + 12), "PNJ créé", 20)
            r["pnj"] = True
            a.photo("pnj")
            r["connecte_apres_coup"] = coup_inconnu(a)
            a.photo("apres-coup")
        except Panne as e:
            r["panne"] = str(e)
            if a.x.poll() is None:
                a.photo("panne")
        r["ignorees"] = journal(a, r"Ignored error in subcommand")[:4]
        r["erreurs"] = journal(a, r"Error (processing|in client)")[:4]
        (a.d / "resultat.json").write_text(json.dumps(r))
    if temoin:
        # Le serveur ferme la connexion dans ce cas (GameServer::handle_client_command) ; la console ne le voit pas tout de suite
        r["ok"] = not r.get("marquee") and r["ami"][0] == 0 and bool(r["erreurs"])
    else:
        r["ok"] = ("panne" not in r and r["marquee"] and r["instruction"] == hex(MOV2) and r["ami"][0] != 0 and r["equipe"][2] == [0]
                   and r.get("connecte_apres_coup") and bool(r["ignorees"]) and not r["erreurs"])
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--temoin", action="store_true")
    ap.add_argument("--ecrans", type=lambda s: [int(x) for x in s.split(",")], default=[85, 86])
    a = ap.parse_args()
    r = jouer(a.gdi, a.nom, a.ecrans, a.temoin)
    for k, v in r.items():
        print(k, v)
    sys.exit(not r["ok"])


if __name__ == "__main__":
    main()
