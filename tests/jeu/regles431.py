"""Phases 431 à 435 : règles GC mineures 36 à 43 dans Flycast, hors ligne (docs/dc/551 à 555).

  python3 -I tests/jeu/regles431.py GDI VMU NOM [--ecran 151] [--coeurs 4-7]

Personnage de la carte : un HUmar (classe 0). Dans la zone 1, par appel direct des fonctions du jeu (appel_local.py) :
  bloc d'options ; Resta (39 pas compris : seul), soin avec et sans la règle 38 ; Anti de niveau 1 contre une paralysie, règle 40 ;
  condition de lancer de Shifta et Foie, règle 43 ; les dix-neuf techniques lancées de suite, règles actives.
Rien n'est écrit sur la carte. Sortie : une ligne JSON ; code 1 s'il y a une faute."""
import argparse
import json
import pathlib
import struct
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import visite  # noqa: E402
from appel_local import appeler, installer  # noqa: E402
from pilote import Partie  # noqa: E402

BLOC = 0x8C2B7D40
CREER, CONDITION = 0x8C0AECD4, 0x8C1ECE98                # technique_create_effect, player_tech_cast_conditions_met
RESTA, ANTI, SHIFTA, FOIE = 15, 16, 13, 0


def octet(p, a, v):
    m = p.r32(a & ~3)
    k = 8 * (a & 3)
    p.w32(a & ~3, m & ~(0xFF << k) | (v & 0xFF) << k)


def court(p, a, v=None):
    m = p.r32(a & ~3)
    k = 8 * (a & 2)
    if v is None:
        v = m >> k & 0xFFFF
        return v - 0x10000 if v & 0x8000 else v
    p.w32(a & ~3, m & ~(0xFFFF << k) | (v & 0xFFFF) << k)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for x in ("gdi", "vmu", "nom"):
        ap.add_argument(x)
    ap.add_argument("--ecran", type=int, default=151)
    ap.add_argument("--coeurs", default="4-7")
    a = ap.parse_args()
    r, fautes = {}, []
    with Partie(a.gdi, a.nom, a.ecran, a.coeurs, vmu=a.vmu) as p:
        visite.demarrer(p)
        visite.visiter(p, 1, 0)
        installer(p)
        j = p.r32(visite.JOUEUR)
        b = p.lire(BLOC, 48)
        r["bloc"] = b.hex()
        if b[:32] != bytes([1]) * 32 or b[36:48] != bytes([1]) * 12:
            fautes.append("bloc d'options")
        techs = j + 0x3BC + 0x48
        octet(p, j + 0x3BC, 29)
        for t in range(19):
            octet(p, techs + t, 0)
        mst = court(p, p.r32(j + 0x184) + 2)
        r["mst"] = mst

        def soin(regle):
            octet(p, BLOC + 38, regle)
            court(p, j + 0x330, 1)
            appeler(p, CREER, RESTA, 0, j)
            p.images(30)
            return court(p, j + 0x330) - 1
        r["soins"] = [soin(1), soin(0)]
        octet(p, BLOC + 38, 1)
        if abs(r["soins"][1] - r["soins"][0] - (mst - mst // 2)) > 1:
            fautes.append("Resta")

        def anti(regle):
            octet(p, BLOC + 40, regle)
            p.w32(j + 0x2C4, struct.unpack("<I", struct.pack("<f", 0.0))[0])
            p.w32(j + 0x2C8, 3000)
            p.w32(j + 0x2C0, 0x10)
            p.w32(j + 0x34, p.r32(j + 0x34) | 2)
            appeler(p, CREER, ANTI, 0, j)
            p.images(30)
            return p.r32(j + 0x2C0)
        r["paralysie"] = [anti(1), anti(0)]
        octet(p, BLOC + 40, 1)
        if r["paralysie"] != [0x10, 0]:
            fautes.append("Anti")

        def lance(regle):
            octet(p, BLOC + 43, regle)
            return [appeler(p, CONDITION, j, t) for t in (SHIFTA, FOIE)]
        court(p, j + 0x332, 500)
        r["lancer"] = [lance(1), lance(0)]
        octet(p, BLOC + 43, 1)
        if r["lancer"] != [[0, 1], [1, 1]]:
            fautes.append("techniques interdites")
        for t in range(19):
            if t in (14, 17):                            # Ryuker, Reverser : rien à mesurer seul
                continue
            octet(p, techs + t, 14)
            appeler(p, CREER, t, 0, j)
            p.images(60)
        p.images(120)
        p.photo("fin")
        r["images"] = "ok"
    r["fautes"] = fautes
    print(json.dumps(r, ensure_ascii=False))
    sys.exit(bool(fautes))


if __name__ == "__main__":
    main()
