"""Phase 415 (docs/dc/515-pile-99.md) : photons en piles de 99 et conversion d'une sauvegarde.

  python3 -I tests/jeu/pile415.py IMAGE.gdi NOM pile|banque|conversion [--ecran 154] [--coeurs 8-9]

pile : 98 Photon Drops dans le sac ; place et ramassage (fonctions du jeu), puis menu : lâcher une partie, reprendre au sol.
conversion : trois Photon Drops et deux Spheres à l'ancien code (sac), deux dans la banque ; sauvegarde sur la carte d'essai,
deuxième partie sur cette carte : une pile de 3, une de 2, une de 2 en banque."""
import argparse
import pathlib
import shutil
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import campagne as C  # noqa: E402
import fiche_gc_dc as F  # noqa: E402
from appel_local import TAMPON, appeler, installer  # noqa: E402
from pilote import Panne, Partie  # noqa: E402

TACHE, PART2 = 0x8C4EC5EC, 0x8C4EC4E4
PLACE, RECEVOIR, COMPTOIR = 0x8C022F5C, 0x8C02303C, 0x8C10B500
fautes = []


def attendu(quoi, vu, prevu):
    print("OK   " if vu == prevu else "FAUTE", quoi, vu, "" if vu == prevu else f"attendu {prevu}", flush=True)
    if vu != prevu:
        fautes.append(quoi)


def outil(g, v, n=0):
    return bytes((3, g, v, 0, 0, n)) + bytes(6)


def sauver(p):
    """Sauvegarde par la tâche de fond : la fiche reprend le joueur, puis part sur la carte."""
    p.w32(TACHE, 3)
    for _ in range(100):
        p.images(10)
        if p.r32(TACHE) == 0:
            return
    raise Panne("sauvegarde sans fin")


def outils(p):
    """[(code, quantité)] des outils du sac, dans la fiche."""
    f = C.fiche(p)
    o = [f[F.OBJETS + F.OBJET * k + 8:][:12] for k in range(f[0])]
    return [(x[:3].hex(), x[5]) for x in o if x[0] == 3]


def pile(p):
    f = C.fiche(p)
    C.objets(f, [outil(0x10, 0, 98), outil(0x10, 2, 1), outil(0, 0, 9)])
    C.poser_fiche(p, f)
    C.aller(p, 1, 0, (0, 2))
    p.images(150)
    installer(p)
    j = p.r32(C.JOUEUR)
    for nom, d, place, recevoir in (("Drop, 1", outil(0x10, 0, 1), 1, 1), ("Drop, 2", outil(0x10, 0, 2), 0, 0), ("Crystal, 98", outil(0x10, 2, 98), 98, 1),
                                    ("Sphere, 99", outil(0x10, 1, 99), 99, 1), ("Monomate, 1", outil(0, 0, 1), 1, 1), ("Monomate, 2", outil(0, 0, 2), 0, 0)):
        for i in range(0, 12, 4):
            p.w32(TAMPON + i, struct.unpack_from("<I", d, i)[0])
        attendu(nom, (appeler(p, PLACE, j, TAMPON), appeler(p, RECEVOIR, j, TAMPON)), (place, recevoir))
    # menu : lâcher 22 des 98, fermer, reprendre au sol
    for k, (b, n) in enumerate((("START", 60), ("A", 60), ("DOWN", 30), ("A", 60), ("A", 60), ("A", 60), ("UP", 30), ("LEFT", 30), ("UP", 30), ("UP", 30), ("A", 90))):
        p.bouton(b, apres=n)
        if k in (3, 9, 10):
            p.photo(f"menu{k}")
    for _ in range(3):
        p.bouton("B", apres=40)
    sauver(p)
    attendu("après avoir lâché 22", outils(p), [("031000", 76), ("031002", 1), ("030000", 9)])
    p.photo("sol")
    p.bouton("A", apres=120)
    sauver(p)
    attendu("après avoir repris", outils(p), [("031000", 98), ("031002", 1), ("030000", 9)])
    p.photo("repris")


def en_banque(p):
    """[(code, quantité)] des outils rangés dans la fiche (60 premières places)."""
    a = p.r32(PART2) + 0x244
    b = p.lire(a, 8 + 24 * 60)
    return [(x[:3].hex(), struct.unpack_from("<H", x, 20)[0]) for x in (b[8 + 24 * k:32 + 24 * k] for k in range(60)) if x[22] and x[0] == 3]


def banque(p):
    """Dépôt et retrait au comptoir : 98 dans le sac, 40 en banque ; la fenêtre s'arrête à 59."""
    f = C.fiche(p)
    C.objets(f, [outil(0x10, 0, 98), outil(0, 0, 9)])
    C.poser_fiche(p, f)
    C.aller(p, 0)
    p.images(150)
    b = p.r32(PART2) + 0x244
    p.w32(b, 1)
    for i, v in enumerate(struct.unpack("<6I", outil(0x10, 0, 40) + struct.pack("<IIHH", 0x20000, 0, 40, 1))):
        p.w32(b + 8 + 4 * i, v)
    installer(p)
    appeler(p, COMPTOIR, p.r32(C.JOUEUR))
    p.images(150)
    p.photo("b0")
    depot = (("A", 60), ("DOWN", 30), ("A", 90), ("A", 60), ("DOWN", 30), ("A", 60), ("A", 60))      # « bas » depuis 1 : le plus grand nombre
    retrait = (("B", 90), ("DOWN", 30), ("A", 60), ("DOWN", 30), ("A", 90), ("A", 60), ("DOWN", 30), ("A", 60), ("A", 150))       # 99 : refusé
    encore = (("A", 60), ("DOWN", 30), ("A", 60), ("DOWN", 30), ("A", 90), ("A", 60), ("LEFT", 30), *[("UP", 20)] * 5, ("A", 60), ("A", 90))      # 51
    for nom, suite, voulu in (("depot", depot, (39, 99)), ("refus", retrait, (39, 99)), ("retrait", encore, (90, 48))):
        for k, (b, n) in enumerate(suite):
            p.bouton(b, apres=n)
            p.photo(f"{nom}{k}")
        sauver(p)
        attendu(nom, (outils(p), en_banque(p)), ([("031000", voulu[0]), ("030000", 9)], [("031000", voulu[1])]))


def conversion(o):
    with Partie(o.gdi, o.nom + "-1", o.ecran, o.coeurs) as p:
        C.demarrer(p)
        f = C.fiche(p)
        C.objets(f, [outil(14, 0x42), outil(14, 0x43), outil(14, 0x42), outil(0, 0, 5), outil(14, 0x42), outil(14, 0x45), outil(14, 0x43)])
        C.poser_fiche(p, f)
        C.aller(p, 1, 0, (0, 2))
        b = p.r32(PART2) + 0x244
        p.w32(b, 3)
        for k, code in enumerate((outil(14, 0x42), outil(1, 0, 3), outil(14, 0x42))):
            for i, v in enumerate(struct.unpack("<6I", code + struct.pack("<IIHH", 0x20000 + k, 0, 3 if k == 1 else 1, 1))):
                p.w32(b + 8 + 24 * k + 4 * i, v)
        sauver(p)
        p.images(120)
        attendu("sac avant", outils(p), [("030e42", 0), ("030e43", 0), ("030e42", 0), ("030000", 5), ("030e42", 0), ("030e45", 0), ("030e43", 0)])
        d = p.d
    vmu = d / "carte.bin"
    shutil.copy(d / "data/flycast/MK-51193_vmu_save_A1.bin", vmu)
    for tour in (2, 3):
        with Partie(o.gdi, f"{o.nom}-{tour}", o.ecran, o.coeurs, vmu=vmu) as p:
            C.demarrer(p)
            attendu("sac après", outils(p), [("031000", 3), ("031001", 2), ("030000", 5), ("030e45", 0)])
            p.images(60)
            for k, (b, n) in enumerate((("START", 60), ("A", 60), ("DOWN", 30), ("A", 60))):
                p.bouton(b, apres=n)
            p.photo("sac")
            for _ in range(3):
                p.bouton("B", apres=30)
            installer(p)
            appeler(p, COMPTOIR, p.r32(C.JOUEUR))                    # la table convertie repart dans la fiche à la fermeture
            p.images(150)
            for b, n in (("DOWN", 30), ("A", 60), ("DOWN", 30), ("A", 90)):
                p.bouton(b, apres=n)
            p.photo("banque")
            for _ in range(4):
                p.bouton("B", apres=60)
            attendu("banque après", en_banque(p), [("031000", 2), ("030100", 3)])
            sauver(p)
            p.images(120)
            vmu = p.d / "carte.bin"
            d = p.d
        shutil.copy(d / "data/flycast/MK-51193_vmu_save_A1.bin", vmu)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("quoi", choices=("pile", "banque", "conversion"))
    ap.add_argument("--ecran", type=int, default=154)
    ap.add_argument("--coeurs", default="8-9")
    o = ap.parse_args()
    try:
        if o.quoi == "conversion":
            conversion(o)
        else:
            with Partie(o.gdi, o.nom, o.ecran, o.coeurs) as p:
                try:
                    C.demarrer(p)
                    (pile if o.quoi == "pile" else banque)(p)
                except Panne:
                    if p.x.poll() is None:
                        p.photo("panne")
                    raise
    except Panne as e:
        print("FAUTE panne", e, flush=True)
        fautes.append("panne")
    return bool(fautes)


if __name__ == "__main__":
    sys.exit(main())
