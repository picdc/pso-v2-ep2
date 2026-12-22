#!/usr/bin/env python3
"""Phase 302 (docs/dc/422-pas-des-techniques.md) : puissance des techniques d'attaque lue dans le jeu, contre la formule GC.

Chaque TTec*_create est appelée par le joueur (appel_local) aux niveaux donnés ; la puissance de l'objet créé (après
init_params) est comparée à tec281.power avec les valeurs de PsoV3.dol. Personnage sans bonus de technique.

  python3 -I tests/jeu/puissance302.py --gdi DISC.gdi --gc-files DIR --ecran 93 [--niveaux 1,15,16,30]
"""
import argparse
import pathlib
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools/dc")]
import appel_local as al  # noqa: E402
import campagne as c  # noqa: E402
import pilote  # noqa: E402
import tec281  # noqa: E402

# technique -> (TTec*_create, décalage de la puissance, liste de cibles en 3e argument)
CREATE = {0: (0x8C0B1310, 0xD4, True), 1: (0x8C0B24F4, 0x90, False), 2: (0x8C0B8004, 0x90, True), 3: (0x8C0AD60C, 0xD4, True),
          4: (0x8C0B1E04, 0xD4, True), 5: (0x8C0B79A4, 0x90, False), 6: (0x8C0B1310, 0xD4, True), 7: (0x8C0B2D2C, 0xD4, True),
          8: (0x8C0B8FCC, 0x90, False), 18: (0x8C0B5904, 0xD4, True)}

# TTecZonde_create ne rend pas l'objet : init_params de Zonde est appelée sur un objet de Foie (même base, TTecProjectileBase).
SUR_FOIE = {6}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gdi", required=True)
    ap.add_argument("--gc-files", required=True)
    ap.add_argument("--ecran", type=int, required=True)
    ap.add_argument("--coeurs", default="0-3")
    ap.add_argument("--niveaux", default="1,15,16,30")
    a = ap.parse_args()
    power, forms = tec281.gc_table((pathlib.Path(a.gc_files) / "PsoV3.dol").read_bytes())
    faux = 0
    with pilote.Partie(a.gdi, "puissance302", a.ecran, a.coeurs) as p:
        c.demarrer(p)
        c.aller(p, 1)
        j = p.r32(c.JOUEUR)
        al.installer(p)
        pos, cibles = al.TAMPON, al.TAMPON + 0x10
        for t, (fn, off, liste) in CREATE.items():
            lus = []
            for n in map(int, a.niveaux.split(",")):
                al.ecrire(p, pos, p.lire(j + 0x3C, 12))
                al.ecrire(p, cibles, bytes(0x100))
                o = al.appeler(p, fn, *((j, pos, cibles, n - 1) if liste else (j, pos, n - 1)))
                if t in SUR_FOIE:
                    al.appeler(p, int(tec281.INITS[t], 16), o)
                lu = struct.unpack("<f", p.lire(o + off, 4))[0] if 0x8C000000 <= o < 0x8D000000 else None
                att = tec281.power(*power[t], forms[t], n - 1)
                ok = lu is not None and abs(lu - att) < 0.5
                faux += not ok
                lus.append(f"{n} : {lu} (GC {att:g}){'' if ok else ' ÉCART'}")
                p.images(30)
            print(f"{tec281.NAMES[t]:8}", " ; ".join(lus), flush=True)
        al.retirer(p)
    print("écarts :", faux)
    return 1 if faux else 0


if __name__ == "__main__":
    sys.exit(main())
