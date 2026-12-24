"""Phase 419 (docs/dc/519) : SEALED J-SWORD tirée par newserv pour un disque V2.5 ; ramassée, équipée, elle compte.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/butin_descelle419.py IMAGE.gdi NOM [--ecran 154] [--coeurs 8-9]

DOSSIER : un newserv d'essai dont ItemRT-dc-v25.afs donne toujours 003300. Partie d'épisode 2, $dropmode shared, Temple Alpha :
des demandes de butin (6x60) aux pieds du joueur, ramassage, équipement par le menu, deux monstres tués."""
import argparse
import pathlib
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import butin_serveur as S  # noqa: E402
import campagne as C  # noqa: E402
import descelle419 as D  # noqa: E402
import enligne  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from version import journal  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--ecran", type=int, default=154)
    ap.add_argument("--coeurs", default="8-9")
    o = ap.parse_args()
    with Partie(o.gdi, o.nom, o.ecran, o.coeurs, serveur=True, patch=S.APPEL) as p:
        try:
            p.images(60)
            p.accelerer()
            enligne.menu_mode(p)
            p.accelerer(False)
            p.lua(f"flycast.memory.write16({S.VERSION}, {S.MOV2A})")
            f = C.fiche(p)
            C.classe(f, "HUmar")
            C.niveau_exp(p, f, 200)
            C.niveau(f, 200, atp=1300, ata=1900, hp=1500, dfp=500)
            C.objets(f, [bytes.fromhex("030000000005")])
            C.poser_fiche(p, f)
            enligne.connexion(p, aide=True)
            creer_ep2(p)
            p.accelerer()
            enligne.aller(p, 1, 400)
            p.ordre("cc $dropmode shared", 20)
            j = p.r32(C.JOUEUR)
            for i in range(24):
                x, _y, z = struct.unpack("<3f", p.lire(j + D.POS, 12))
                S.envoyer(p, S.drop60(S.ident(p), 1, 0x34, i, x=x, z=z), n=30, fn=S.AU_CHEF)
            p.images(120)
            p.photo("butin")
            tirees = journal(p, r"SEALED J-SWORD")
            print("serveur :", len(tirees), *tirees[:12], sep="\n  ")
            for _ in range(30):
                p.bouton("A", apres=30)
                if any(x.startswith("003300") for x in D.sac(p)):
                    break
            D.sauver(p)
            s = [x for x in D.sac(p) if x.startswith("003300")]
            print("ramassées :", s)
            D.attendu("troisième place vide", bool(s) and all(x[20:] == "0000" for x in s), True)
            for i, b in enumerate(["START", "A", "A", "A", "A", "B", "B", "B"]):
                p.bouton(b, apres=60)
                p.photo(f"menu{i}")
            vu, k0 = D.arme(p)
            D.attendu("compteur commencé à l'équipement", vu and vu[8:], "8000")
            D.tuer(p, 2)
            vu, k = D.arme(p)
            D.attendu("compteur après des victimes", vu and vu[8:], f"{0x8000 + k - k0:04x}")
            p.photo("fin")
            print("erreurs du serveur :", journal(p, r"Ignored error in subcommand|server inventory not updated|disconnect")[:4])
        except Panne as e:
            p.photo("panne")
            D.attendu("panne", str(e), "")
    sys.exit(bool(D.fautes))


if __name__ == "__main__":
    main()
