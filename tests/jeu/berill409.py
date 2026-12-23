"""Phase 409 (docs/dc/509-berill-photon.md) : S-BERILL'S HANDS #1, par le vrai menu.

  python3 -I tests/jeu/berill409.py IMAGE.gdi NOM [--ecran 154] [--coeurs 8-9]

#0 équipée et un Berill Photon : « Use » donne #1 équipée, attributs gardés, grind perdu, outil consommé. Au repos l'arme est
camouflée, visible pendant le coup. La boutique d'outils (vraie fonction de tirage) vend Berill Photon une fois sur 30."""
import argparse
import pathlib
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import banc_gc_dc as B  # noqa: E402
import campagne as C  # noqa: E402
from appel_local import appeler, installer  # noqa: E402
from pilote import Panne, Partie  # noqa: E402

STATS = dict(atp=1300, mst=900, evp=500, hp=400, dfp=300, ata=210, lck=10, esp=40)
ZERO, UN, PHOTON = (0, 3, 12), (0, 3, 14), (3, 14, 0x69)
TIRAGE, LISTE, NOMBRE, DEJA = 0x8C190068, 0x8C4ECC20, 0x8C4ECD88, 0x8C4ECD90


def arme(p):
    """(code, grind, premier attribut) de l'arme en main."""
    w = p.r32(p.r32(C.JOUEUR) + 0xBE4)
    return (0, p.lire(w + 0x136, 1)[0], p.lire(w + 0x138, 1)[0]), p.lire(w + 0x1E4, 1)[0], tuple(p.lire(w + 0x1E8, 2))


def sac(p):
    s = p.r32(p.r32(C.JOUEUR) + 0xBC8)
    return p.r32(s + 0x20)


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
            C.niveau(f, 1, **STATS)
            C.objets(f, [(bytes((*ZERO, 7, 0, 0, 1, 30)), b"", True), (bytes((*PHOTON, 0, 0, 1)), b"", False)])
            C.poser_fiche(p, f)
            C.aller(p, 1, 0, (0, 2))
            p.images(150)
            print("      avant", arme(p), "table", B.dc_joueur(p, p.r32(C.JOUEUR))["table"], flush=True)
            attendu("#0 en main", arme(p), (ZERO, 7, (1, 30)))
            p.photo("1-avant")
            p.bouton("START", apres=60)
            p.photo("2-menu")
            p.bouton("A", apres=60)
            p.photo("3-objets")
            p.bouton("DOWN", apres=30)
            p.bouton("A", apres=60)
            p.bouton("DOWN", apres=30)
            p.photo("4-photon")
            p.bouton("A", apres=60)
            p.photo("5-use")
            p.bouton("A", apres=120)
            p.photo("6-apres")
            for _ in range(4):
                p.bouton("B", apres=40)
            p.images(90)
            print("      après", "table", B.dc_joueur(p, p.r32(C.JOUEUR))["table"], "objets", sac(p), flush=True)
            attendu("#1 en main, grind perdu, attributs gardés", arme(p), (UN, 0, (1, 30)))
            attendu("un objet dans le sac", sac(p), 1)
            p.photo("7-repos")
            for k in range(4):
                p.bouton("A", apres=8)
                p.photo(f"8-coup{k}")
            p.images(120)
            p.photo("9-repos")
            C.aller(p, 0)
            p.images(200)
            installer(p)
            vus = []
            for _ in range(30):
                p.w32(DEJA, 0)
                appeler(p, TIRAGE)
                n = p.r32(NOMBRE)
                b = p.lire(LISTE, 20 * n)
                vus.append((n, any(tuple(b[20 * k:20 * k + 3]) == PHOTON for k in range(n))))
            attendu("Berill Photon en boutique, sur 30 tirages", sum(v for _n, v in vus), 1)
            attendu("jamais plus de 18 outils", max(n for n, _v in vus) <= 18, True)
        except Panne as e:
            print("FAUTE panne", e, flush=True)
            fautes.append("panne")
            if p.x.poll() is None:
                p.photo("panne")
    return bool(fautes)


if __name__ == "__main__":
    sys.exit(main())
