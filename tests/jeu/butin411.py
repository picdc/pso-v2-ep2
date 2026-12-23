"""Phase 411 (docs/dc/511-butin-ep1-corrige.md) : butin de l'épisode 1, vraies fonctions et vraies tables du jeu.

  python3 -I tests/jeu/butin411.py IMAGE.gdi NOM [--ecran 154] [--coeurs 8-9]

Image en équilibrage gc. Épisode 1, Ultimate, section Purplenum : les trois rares au nom corrigé sont dans la table des monstres
chargée ; chance forcée au maximum, le tirage d'un monstre les donne. Outils : classe 0x1A seule, le tirage donne Photon Drop."""
import argparse
import pathlib
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import campagne as C  # noqa: E402
from appel_local import appeler, ecrire, installer  # noqa: E402
from pilote import Panne, Partie  # noqa: E402

ITEM_DROP, PT, RT = 0x8C4EB5A8, 0x8C51640C, 0x8C516410
MONSTRE, COMMUN = 0x8C219B04, 0x8C21979C                      # item_drop_generate_enemy_item, _common_variances
RARES = {(1, 2, 0x32): "RICO'S EARRINGS", (3, 13, 4): "C-bringer's Right Arm", (3, 13, 5): "Delsabre's Left Arm"}
PHOTON_DROP, CLASSE = (3, 14, 0x42), 0x1A
OBJET = 0x8C2EC100                                           # tampon du talon (appel_local)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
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
            C.demarrer(p)
            f = C.fiche(p)
            C.classe(f, "HUmar")
            f[0x3A0] = 4                                     # Purplenum
            C.poser_fiche(p, f)
            C.aller(p, 1, 3, (0, 0))
            p.images(150)
            installer(p)
            d, pt, rt = (p.r32(a) for a in (ITEM_DROP, PT, RT))
            monstres = p.r32(rt)
            t = p.lire(monstres, 51 * 4)
            for c, nom in RARES.items():
                types = [k for k in range(1, 51) if tuple(t[4 * k + 1:4 * k + 4]) == c]
                print("     ", nom, "types", types, "chance", [hex(t[4 * k]) for k in types], flush=True)
                if not types:
                    attendu(f"{nom} dans la table", False, True)
                    continue
                k = types[0]
                taux = p.r32(pt + 0x1C)
                m = (taux + k) & ~3
                b = bytearray(p.lire(m, 4))
                b[taux + k - m] = 100
                ecrire(p, m, b)
                ecrire(p, monstres + 4 * k, bytes([0xFF, *c]))
                vus = []
                for _ in range(12):                          # chance 0xFF : 7 sur 8
                    if appeler_monstre(p, d, k) == c:
                        vus.append(c)
                attendu(f"{nom} tiré", bool(vus), True)
            poids = p.r32(pt + 0x3C)
            print("      poids de la classe 0x1A, zone 0 :", struct.unpack("<H", p.lire(poids + 20 * CLASSE, 2))[0], flush=True)
            m = poids & ~3                                   # table de mots : écrite par mots alignés, voisins gardés
            b = bytearray(p.lire(m, 564))
            b[poids - m:poids - m + 560] = b"".join(struct.pack("<10H", *[1 if c == CLASSE else 0] * 10) for c in range(28))
            ecrire(p, m, b)
            ecrire(p, OBJET, bytes([3]) + bytes(19))
            appeler(p, COMMUN, d, 0, OBJET)
            attendu("outil de classe 0x1A", tuple(p.lire(OBJET, 3)), PHOTON_DROP)
        except Panne as e:
            print("FAUTE panne", e, flush=True)
            fautes.append("panne")
    return bool(fautes)


def appeler_monstre(p, d, k):
    appeler(p, MONSTRE, d, k, 0, OBJET)
    return tuple(p.lire(OBJET, 3))


if __name__ == "__main__":
    sys.exit(main())
