"""Phase 421 : la flèche du salon, dans quatre couleurs, sur le newserv local isolé.
  PSO_NEWSERV=../scratch/p263/ns python3 -I tests/jeu/fleche421.py GDI NOM [--ecran 155] [--coeurs 9]"""
import argparse
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parent.parent / "tools")]
import butin_serveur as S  # noqa: E402
import enligne  # noqa: E402
from pilote import Partie  # noqa: E402

COULEUR = 0x8C02C930                 # player_set_lobby_arrow_color(joueur, couleur)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--ecran", type=int, default=155)
    ap.add_argument("--coeurs", default="9")
    a = ap.parse_args()
    with Partie(a.gdi, a.nom, a.ecran, a.coeurs, serveur=True, patch=S.APPEL) as p:
        S.salon(p)
        enligne.attendre(p, lambda: enligne.moi(p), "salon", avant=lambda: p.bouton("A"))
        p.images(240)
        p.photo("salon")
        for c in (1, 2, 4, 5):
            p.appel(COULEUR, enligne.moi(p), c, n=40)
            p.photo(f"fleche{c}")
        print("flèche", hex(p.r32(enligne.moi(p) + 0x358)))
