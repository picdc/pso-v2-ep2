"""Phase 421 : photos des menus (fond, plaque, lignes, carte, listes) dans Flycast, sans fenêtre à l'écran.
  python3 -I tests/jeu/menus421.py GDI NOM [--ecran 154] [--coeurs 8] [--classe FOmarl]
Photos dans la partie NOM. Avec deux images, on compare avant et après."""
import argparse
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parent.parent / "tools")]
import campagne as C  # noqa: E402
import pilote  # noqa: E402
import tour390  # noqa: E402
from pilote import Partie  # noqa: E402

# (nom, touches depuis le menu fermé) ; le jeu retient le curseur de chaque menu : l'ordre compte
VUES = [("start", ["START"]), ("quitter", ["START"] + ["DOWN"] * 5), ("item-pack", ["START", "A"]), ("equip", ["START", "A", "A"]),
        ("items", ["START", "A", "DOWN", "A"]), ("carte", ["START", "A", "DOWN", "DOWN", "A"]),
        ("customize", ["START", "DOWN", "A"]), ("techniques", ["START", "DOWN", "A", "A"]), ("options", ["START", "DOWN", "DOWN", "A"])]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--ecran", type=int, default=154)
    ap.add_argument("--coeurs", default="8")
    ap.add_argument("--classe", default="FOmarl")
    ap.add_argument("--vues", help="noms séparés par des virgules")
    ap.add_argument("--ta", action="store_true", help="pic du TA sur 240 images, menu fermé puis chaque menu ouvert (sonde de la phase 316)")
    a = ap.parse_args()
    if a.ta:
        pilote.CFG = pilote.CFG.replace("[config]\n", "[config]\nDreamcast.RamMod32MB = yes\n")
    with Partie(a.gdi, a.nom, a.ecran, a.coeurs) as p:
        C.demarrer(p)
        p.accelerer()
        f = C.fiche(p)
        C.classe(f, a.classe)
        C.niveau(f, 100, atp=500, ata=200, hp=900, dfp=300, mst=900)
        C.objets(f, [(bytes([0, 1, 0, 0, 5]), b"", True), (bytes([0, 9, 1]), b"", False), (bytes([3, 0, 0, 0, 0, 5]), b"", False)])
        C.poser_fiche(p, f)
        C.aller(p, 1, 0, (0, 2))
        p.images(200)
        if a.ta:
            print("sonde", tour390.dc_sonde(p, pilote))
        for nom, touches in ([("fermé", [])] if a.ta else []) + VUES:
            if a.vues and nom not in a.vues.split(","):
                continue
            for t in touches:
                p.bouton(t, apres=30)
            p.images(40)
            if a.ta:
                tour390.dc_emit(p)
                p.w32(tour390.SONDE + 0xC, 1)
                p.images(240)
                print(nom, tour390.dc_ta(p), flush=True)
            else:
                p.photo(nom)
            for _ in range(5):
                p.bouton("B", apres=12)
            p.images(30)


if __name__ == "__main__":
    main()
