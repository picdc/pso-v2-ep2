#!/usr/bin/env python3
"""Phase 341 (docs/dc/540-quetes-ep1.md) : une quête hors ligne de l'épisode 1, prise au guichet de la guilde (Flycast).

  python3 -I tests/jeu/quete341.py --image DISC.gdi --sortie DIR --quete 15|16|19|22 [--ecran 95] [--coeurs 4-9] [--liste]

1. Sans les conditions, le drapeau « visible » de la quête doit rester nul ; avec elles (posées en mémoire), le guichet le pose.
2. Au guichet, la quête est choisie à son rang (entrées visibles du menu de l'image) et acceptée. --liste s'arrête là.
3. Quête prise : ville, puis chaque étage du .dat ; relevés (tas, ennemis, objets) et photos.
Écran :93 à :99, console d'essai. Rien n'est écrit sur le disque."""
import argparse
import json
import pathlib
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import banc_gc_dc as B  # noqa: E402
import pilote  # noqa: E402
import tour390 as T  # noqa: E402
import visite  # noqa: E402
from quete390 import EN_QUETE, entites, nom  # noqa: E402
from tour416 import REGISTRES, cherche, devant  # noqa: E402

FLYCAST = ICI.parents[2] / "scratch" / "p160" / "flycast"
DRAPEAUX, DIFFICULTE = 0x8C4EC1E0, 0x8C480EC0              # quest_flags[4][0x80], difficulty
BESOINS = {15: (0x77, 0x79, 0x7F, 0x85), 16: (0x65, 0x67, 0x6B, 0x21), 19: (0x65, 0x67, 0x6B, 0x30), 22: (0x8D, 0x91, 0x30)}
ETAGES = {15: (1, 2, 3, 4, 5, 11), 16: (1, 2, 3, 4), 19: (2, 10), 22: (7, 10)}


def bit(p, f):
    """Adresse de l'octet et masque du drapeau f (quest.cpp de decomp)."""
    q, r = divmod(f + 1, 8)
    a = DRAPEAUX + 0x80 * p.r32(DIFFICULTE)
    return (a + q, 1 << (8 - r)) if r else (a + q - 1, 1)


def lit(p, f):
    a, m = bit(p, f)
    return int(bool(p.lire(a, 1)[0] & m))


def pose(p, f):
    a, m = bit(p, f)
    B.dc_ecrire(p, a, bytes([p.lire(a, 1)[0] | m]))


def menu(image):
    """[(nom, drapeau « visible »)] du menu anglais de l'image."""
    sys.path.insert(0, str(ICI.parents[1] / "tools" / "dc"))
    import gdi_build
    rel = gdi_build.open_image(image).read_file("PSO/QTOFFTITLELIST_E.REL")
    return [(rel[e + 0x1C0:e + 0x1D0].split(b"\0")[0].decode(), struct.unpack_from("<h", rel, e + 0x1D0)[0])
            for e in range(0, len(rel) - 0x1D7, 0x1D8) if rel[e + 0x1C0:e + 0x1C1].isalpha()]


def aller(p, f):
    """Change d'étage comme un téléporteur ; attend les objets de l'étage (la ville : son guichet), puis la fin de l'arrivée."""
    p.lua(f"local fm=flycast.memory; fm.write32(0x8C4809CC,{f}); fm.write32(0x8C4809D8,0); fm.write32(0x8C42D640,1)")
    p.images(120)
    for _ in range(120):
        p.images(60)
        if p.r32(visite.ETAGE) == f and p.r32(visite.MODE + 16) == 0 and p.r32(visite.JOUEUR):
            if any("Cloakroom" in nom(p, o) for o in entites(p)) if f == 0 else p.r32(T.DC_OBJETS):
                p.images(900)
                return
    raise pilote.Panne(f"étage {f} non chargé")


def dialogues(p, n=110):
    for _ in range(n):
        p.bouton("A", apres=45)


def marche(p, n=12):
    """Avance et tourne ; rend le plus petit tas (texte de tour390) et le plus d'ennemis vus. PV gardés."""
    tas, ennemis = [], 0
    for k in range(n):
        j = p.r32(visite.JOUEUR)
        p.lua(f"""local m=flycast.memory; return function(k) m.write16({j + B.DC['pv']}, 999)
          flycast.input.setAxis(1, 2, k < 150 and -32000 or 0); flycast.input.setAxis(1, 1, k >= 100 and k < 130 and 32000 or 0)
          return k >= 160 end""", 60)
        tas.append(p.lua(T.LUA_TAS))
        ennemis = max(ennemis, p.r32(T.DC_ENNEMIS))
    return min(tas, key=lambda t: int(t.split()[-1])), ennemis


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--image", required=True)
    ap.add_argument("--sortie", required=True, type=pathlib.Path)
    ap.add_argument("--quete", type=int, required=True, choices=sorted(BESOINS))
    ap.add_argument("--ecran", type=int, default=95)
    ap.add_argument("--coeurs", default="4-9")
    ap.add_argument("--liste", action="store_true")
    a = ap.parse_args()
    if not 93 <= a.ecran <= 99:
        ap.error("écran :93 à :99")
    n, d = a.quete, a.sortie
    d.mkdir(parents=True, exist_ok=True)
    pilote.F = FLYCAST
    pilote.BASES = {k: FLYCAST / f"base-essai{k if k > 1 else ''}" for k in (1, 2, 3)}      # jamais le dossier personnel « base »
    pilote.BASE = pilote.BASES[1]
    vu, fini = 0x62 + 2 * n, 0x63 + 2 * n
    res = dict(quete=n)

    def photo(s):
        p.photo("x").replace(d / f"q{n}-{s}.png")

    with pilote.Partie(a.image, f"p341-{n}", a.ecran, a.coeurs) as p:
        try:
            p.images(60)
            p.accelerer()
            B.dc_menu(p, visite, 1)
            p.images(200)
            res["drapeaux_avant"] = [lit(p, f) for f in (*BESOINS[n], vu, fini)]
            g = cherche(p, "Cloakroom")
            devant(p, g)
            photo("0-guichet")
            for f in BESOINS[n]:
                pose(p, f)
            for k in range(4):                               # bienvenue, « Quests », conseil, liste
                p.bouton("A", apres=90)
            res["visible_apres"], res["finie_apres"] = lit(p, vu), lit(p, fini)
            rang = [x for x, v in menu(a.image) if v < 0 or lit(p, v)].index(f"quest{n:02}")
            for _ in range(rang):
                p.bouton("DOWN", apres=12)
            p.images(90)
            res["rang"] = rang
            photo("1-liste")
            if a.liste:
                raise pilote.Panne("liste seulement")
            for k in range(4):
                p.bouton("A", apres=90)
                photo(f"1-offre-{k}")
            for _ in range(80):
                p.images(60)
                if p.r32(EN_QUETE) and p.r32(visite.MODE + 16) == 0 and p.r32(visite.JOUEUR):
                    break
            p.images(400)
            photo("2-debut")
            dialogues(p)
            res["en_quete"] = p.r32(EN_QUETE)
            photo("2-ville")
            res["pnj"] = sorted({nom(p, o) for o in entites(p)})
            res["etages"] = {}
            for f in ETAGES[n]:
                aller(p, f)
                res["etages"][f] = dict(etage=p.r32(visite.ETAGE), variante=p.r32(0x8C45C908), ennemis=p.r32(T.DC_ENNEMIS),
                                        objets=p.r32(T.DC_OBJETS), tas=p.lua(T.LUA_TAS), en_quete=p.r32(EN_QUETE))
                photo(f"3-etage{f:02}")
                res["etages"][f]["tas_marche"], res["etages"][f]["ennemis_marche"] = marche(p)
                photo(f"3-etage{f:02}-marche")
            # fin : registre 255 posé (quête réussie), retour en ville, guichet -> étiquette 250 : récompense et drapeau de fin
            p.w32(p.r32(REGISTRES) + 4 * 255, 1)
            aller(p, 0)
            devant(p, cherche(p, "Cloakroom"))
            for k in range(14):
                p.bouton("A", apres=80)
                if k < 6:
                    photo(f"4-fin-{k:02}")
            res["finie_apres_fin"], res["en_quete_fin"] = lit(p, fini), p.r32(EN_QUETE)
        except (pilote.Panne, StopIteration) as e:
            res["panne"] = repr(e)
            if p.p.poll() is None:
                photo("9-panne")
    (d / f"q{n}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(json.dumps(res, ensure_ascii=False))
    return 0 if "panne" not in res else 1


if __name__ == "__main__":
    sys.exit(main())
