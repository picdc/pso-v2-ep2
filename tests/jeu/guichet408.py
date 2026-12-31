"""Phase 408 (docs/dc/508-guichet-hors-ligne.md) : recruter des PNJ au guichet de la guilde, hors ligne.

  python3 -I tests/jeu/guichet408.py IMAGE.gdi NOM [--ep2] [--ecran 154] [--coeurs 8-9]

Trois PNJ recrutés un par un (places 3, 2, 1 ; niveau du joueur), « équipe pleine », étage 1 et retour. « Quests » : la liste
d'origine ; la première quête est prise : les PNJ partent. Phase 492 (doc 638) : au guichet pendant la quête, notre menu ; la
recrue arrive en place 2, la seule que « Magnitude of Metal » ne prend pas (1 : ELENOR, 3 : DACCI)."""
import argparse
import math
import pathlib
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import banc_gc_dc as B  # noqa: E402
import campagne  # noqa: E402
import guichet406 as G  # noqa: E402
from appel_local import installer  # noqa: E402
from enligne import JOUEUR, aller, attendre, moi  # noqa: E402
from pilote import Panne, Partie  # noqa: E402

G.SEQUENCE = 0x8C4EB5F0                                      # guild_offline_busy


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--ep2", action="store_true")
    ap.add_argument("--ecran", type=int, default=154)
    ap.add_argument("--coeurs", default="8-9")
    o = ap.parse_args()
    fautes = []

    def attendu(quoi, vu, prevu):
        print("OK   " if vu == prevu else "FAUTE", quoi, vu, "" if vu == prevu else f"attendu {prevu}", flush=True)
        if vu != prevu:
            fautes.append(quoi)
    with Partie(o.gdi, o.nom, o.ecran, o.coeurs) as p:
        try:
            campagne.demarrer(p, 2 if o.ep2 else 1)
            p.accelerer(False)
            p.images(200)
            installer(p)
            niveau = G.joueurs(p)[0][2]
            print("      moi", G.joueurs(p), flush=True)
            for k, (rang, modele, place) in enumerate(((0, 10, 3), (7, 17, 2), (5, 37, 1))):
                print("      par", G.parler(p), flush=True)
                G.recruter(p, rang, f"{k + 1}")
                attendre(p, lambda: p.r32(JOUEUR + 4 * place), f"PNJ {modele}", 20)
                attendre(p, lambda: p.r32(p.r32(JOUEUR + 4 * place) + G.CHARGE) == 0, "modèle du PNJ", 20)
                attendu(f"PNJ {modele}", G.joueurs(p)[place][:3], (3, modele, niveau))
                x, y = (struct.unpack("<3f", p.lire(q + B.DC["pos"], 12)) for q in (moi(p), p.r32(JOUEUR + 4 * place)))
                attendu("à moins de 50 du joueur", math.dist(x, y) < 50, True)
            p.photo("4-equipe")
            G.parler(p)
            p.bouton("DOWN", apres=20)
            p.bouton("A", apres=120)
            p.photo("5-pleine")
            G.fin(p)
            attendu("toujours quatre", len(G.joueurs(p)), 4)
            aller(p, 1, 400)
            attendu("étage 1", [v[:3] for v in G.joueurs(p).values()][1:], [(3, 37, niveau), (3, 17, niveau), (3, 10, niveau)])
            p.photo("6-etage1")
            aller(p, 0, 300)
            attendu("retour", len(G.joueurs(p)), 4)
            G.parler(p)
            p.photo("7-menu")
            p.bouton("A", apres=200)
            p.photo("8-message")
            p.bouton("A", apres=200)
            p.photo("9-quetes")
            for _ in range(8):                                # première quête, « oui », puis les messages
                if p.r32(G.EN_QUETE):
                    break
                p.bouton("A", apres=120)
            attendre(p, lambda: p.r32(G.EN_QUETE) and p.r32(JOUEUR), "quête", 40)
            p.images(500)
            en_quete = G.joueurs(p)                           # la quête peut avoir créé son propre équipier
            print("      en quête", en_quete, [G.nom(p, p.r32(JOUEUR + 4 * i)) for i in en_quete], flush=True)
            attendu("quête : recrutés détruits", [v for v in en_quete.values() if v[:3] in ((3, 10, niveau), (3, 17, niveau), (3, 37, niveau))], [])
            G.parler(p)
            p.photo("10-menu")
            G.recruter(p, 0, "11")
            attendre(p, lambda: p.r32(JOUEUR + 8), "recrue en place 2", 20)
            attendu("guichet en quête : recrue en place 2", {k: v[:2] for k, v in G.joueurs(p).items() if k not in en_quete}, {2: (3, 10)})
            attendu("guichet en quête : places de la quête intactes", {k: G.joueurs(p)[k] for k in en_quete}, en_quete)
        except Panne as e:
            print("FAUTE panne", e, flush=True)
            fautes.append("panne")
            if p.x.poll() is None:
                p.photo("panne")
    return bool(fautes)


if __name__ == "__main__":
    sys.exit(main())
