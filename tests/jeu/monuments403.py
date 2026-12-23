"""Phase 403 : règle 31, les trois monuments touchés sans avoir vaincu Vol Opt (docs/dc/503-monuments.md).

  python3 -I tests/jeu/monuments403.py IMAGE.gdi NOM [ECRAN] [COEURS]

Hors ligne, drapeaux 42 et 44 à 47 effacés. Règle coupée : le monument de la Forêt 2 reste éteint. Règle active : le joueur est posé
devant chaque monument (Forêt 2, Grottes 2, Mines 2) et presse A ; drapeaux 44, 45, 46, puis 47, sans le 42. Puis la salle de Vol Opt :
le combat commence, Vol Opt est vaincu, la porte des Ruines n'a plus de sceau et le joueur entre aux Ruines 1."""
import pathlib
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import banc_gc_dc as B  # noqa: E402
import boss  # noqa: E402
import campagne  # noqa: E402
import enligne  # noqa: E402
import visite  # noqa: E402
from pilote import Partie  # noqa: E402

DRAPEAUX = 0x8C4EC1E0
ETAT, SCEAUX = 0xE4, 0x104
SUIVIS = (0x2A, 0x2C, 0x2D, 0x2E, 0x2F, 0x30)


def drapeaux(p):
    b = p.lire(DRAPEAUX, 0x80)
    return [hex(i) for i in SUIVIS if b[i >> 3] >> (7 - (i & 7)) & 1]


def effacer(p):
    b = bytearray(p.lire(DRAPEAUX, 0x80))
    for i in SUIVIS:
        b[i >> 3] &= ~(1 << (7 - (i & 7))) & 0xFF
    B.dc_ecrire(p, DRAPEAUX, bytes(b))


def objets(p, nom):
    r = []
    for k in range(min(p.r32(B.DC_NB), 600)):
        o = p.r32(B.DC_ENTITES + 4 * k)
        if 0x8C010000 <= o < 0x8D000000:
            n = p.r32(o)
            if 0x8C010000 <= n < 0x8D000000 and p.lire(n, 24).split(b"\0")[0].decode(errors="replace") == nom:
                r.append(o)
    return r


def etage(p, n):
    p.lua(f"local m=flycast.memory; m.write32({enligne.AIGUILLAGE + 12},{n}); m.write32({enligne.AIGUILLAGE + 24},0); m.write32({enligne.DEMANDE},1)")
    enligne.attendre(p, lambda: p.r32(enligne.ETAGE) == n and not p.r32(enligne.DEMANDE) and p.r32(visite.JOUEUR), f"étage {n}")
    p.images(240)


def devant(p, o, d=9):
    x, y, z = struct.unpack("<3f", p.lire(o + B.DC["pos"], 12))
    j = p.r32(visite.JOUEUR)
    B.dc_ecrire(p, j + B.DC["pos"], struct.pack("<3f", x, y + 1, z + d))
    B.dc_ecrire(p, j + B.DC["angle"], struct.pack("<I", 0x8000))
    p.images(60)


def main():
    gdi, nom = sys.argv[1:3]
    fautes = []

    def attendu(quoi, vu, prevu):
        print("OK   " if vu == prevu else "FAUTE", quoi, vu, "" if vu == prevu else f"attendu {prevu}", flush=True)
        if vu != prevu:
            fautes.append(quoi)
    with Partie(gdi, nom, int(sys.argv[3]) if len(sys.argv) > 3 else 154, sys.argv[4] if len(sys.argv) > 4 else "8-9") as p:
        campagne.demarrer(p, 1)
        p.accelerer(False)
        effacer(p)
        attendu("drapeaux au départ", drapeaux(p), [])
        attendu("octet de la règle 31", campagne.regle(p, 31), 1)
        campagne.regle(p, 31, 0)
        etage(p, 2)
        m = objets(p, "TOMonumentAncient02")
        attendu("règle coupée : état du monument", [p.r32(o + ETAT) for o in m], [0])
        campagne.regle(p, 31, 1)
        p.images(10)
        attendu("règle active : état", [p.r32(o + ETAT) for o in m], [1])
        pose = []
        for n, d in ((2, 0x2C), (4, 0x2D), (7, 0x2E)):
            if n != 2:
                etage(p, n)
            m = objets(p, "TOMonumentAncient02")
            attendu(f"étage {n} : un monument prêt", [p.r32(o + ETAT) for o in m], [1])
            devant(p, m[0])
            p.photo(f"{n}-avant")
            for dist in (9, 14, 20, 6):
                p.bouton("A", apres=150)
                if p.r32(m[0] + ETAT) == 2:
                    break
                devant(p, m[0], dist)
            p.photo(f"{n}-apres")
            pose.append(hex(d))
            attendu(f"étage {n} : drapeaux", drapeaux(p), pose + (["0x2f"] if len(pose) == 3 else []))
        etage(p, 13)
        p.photo("13-vol-opt")
        print('      combat', boss.combat(p, 13, 0), flush=True)
        p.images(600)
        p.photo("13-apres")
        attendu("Vol Opt vaincu", "0x2a" in drapeaux(p), True)
        attendu("porte des Ruines : sceaux", [p.r32(o + SCEAUX) & 0xE for o in objets(p, "TODoorVoShip")], [0])
        etage(p, 8)
        attendu("Ruines 1 atteintes", "0x30" in drapeaux(p), True)
        p.photo("8-ruines")
    return bool(fautes)


if __name__ == "__main__":
    sys.exit(main())
