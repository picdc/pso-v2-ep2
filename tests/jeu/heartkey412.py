"""Phase 412 (docs/dc/512-heart-key.md) : magic rock "Heart Key" et AMORE ROSE, par le vrai menu.

  python3 -I tests/jeu/heartkey412.py IMAGE.gdi NOM [--ecran 154] [--coeurs 8-9]

FOnewearl : « Use » sur Heart Key avec Wand +15, SPIRIT GARMENT puis INVISIBLE GUARD équipés. AMORE ROSE en main d'une force et d'un
ranger, au repos et pendant un coup (photos)."""
import argparse
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import campagne as C  # noqa: E402
from pilote import Panne, Partie  # noqa: E402

STATS = dict(atp=600, mst=1200, evp=500, hp=400, dfp=300, ata=160, lck=10, esp=40)
CLE = (3, 14, 0x6A)
CAS = [("Wand +15 -> MAGICAL PIECE", (0, 0x0C, 0, 15, 0, 0, 1, 30), 6, (0x24, 0)),
       ("SPIRIT GARMENT -> LOVE HEART", (1, 1, 0x1C, 0, 0, 3), 2, (1, 0x2D)),
       ("INVISIBLE GUARD -> SAFETY HEART", (1, 2, 0x15), 3, (2, 0x2A))]
ROSE = (0, 5, 26)


def porte(p, place):
    """(groupe, variante) de l'objet équipé à cette place."""
    w = p.r32(p.r32(C.JOUEUR) + 0xBCC + 4 * place)
    return (p.lire(w + 0x136, 1)[0], p.lire(w + 0x138, 1)[0]) if w else None


def fiche(p, classe, objets):
    f = C.fiche(p)
    C.classe(f, classe)
    C.niveau(f, 1, **STATS)
    C.objets(f, objets)
    C.poser_fiche(p, f)
    C.aller(p, 1, 0, (0, 2))
    p.images(150)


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
            for k, (nom, piece, place, voulu) in enumerate(CAS):
                fiche(p, "FOnewearl", [(bytes(piece), b"", True), (bytes((*CLE, 0, 0, 1)), b"", False)])
                attendu(f"{nom} : pièce équipée", porte(p, place), piece[1:3])
                for b, n in (("START", 60), ("A", 60), ("DOWN", 30), ("A", 60), ("DOWN", 30)):
                    p.bouton(b, apres=n)
                p.photo(f"{k}-cle")
                p.bouton("A", apres=60)
                p.photo(f"{k}-use")
                p.bouton("A", apres=120)
                p.photo(f"{k}-apres")
                for _ in range(4):
                    p.bouton("B", apres=40)
                p.images(60)
                attendu(nom, porte(p, place), voulu)
                p.photo(f"{k}-fin")
            for classe in ("FOnewearl", "RAmar"):
                fiche(p, classe, [(bytes(ROSE), b"", True)])
                attendu(f"AMORE ROSE, {classe}", porte(p, 6), ROSE[1:])
                p.photo(f"rose-{classe}-repos")
                for k in range(6):
                    p.bouton("A", apres=6)
                    p.photo(f"rose-{classe}-coup{k}")
        except Panne as e:
            print("FAUTE panne", e, flush=True)
            fautes.append("panne")
            if p.x.poll() is None:
                p.photo("panne")
    return bool(fautes)


if __name__ == "__main__":
    sys.exit(main())
