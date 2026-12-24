#!/usr/bin/env python3
"""Phase 390 (docs/dc/480-test-global-dc-gc.md) : une quête hors ligne de l'épisode 2, prise au guichet du Labo (Flycast).

  python3 -I tests/jeu/quete390.py --sortie DIR [--gdi DISC.gdi] [--ecran 152] [--liste] [--quete event201] [--etage F:V] [--duree 30]

Ville de l'épisode 2 (Labo), personnage posé devant le guichet (objet « Cloakroom », comme cameras305.py), A pour parler.
Phase 426 : le guichet ouvre d'abord « Quests / Recruit a partner » (phase 405) ; la quête est choisie par son nom de fichier dans le menu de
l'image, à son rang parmi les entrées visibles. --liste : photo de la liste, puis rien d'autre. Sinon
la quête est acceptée, le Labo de la quête se charge, puis l'étage F (variante V) comme un téléporteur (AreaDispatch) ;
vidéo de --duree secondes à vitesse normale, le joueur marchant (PV gardés), photos, relevés (étage, ennemis, objets, tas).
Écran :151 à :159 ; console de la phase 390 (scratch/p390/console). Rien n'est écrit sur le disque."""
import argparse
import json
import math
import pathlib
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import banc_gc_dc as B  # noqa: E402
import pilote  # noqa: E402
import tour390 as T  # noqa: E402
import visite  # noqa: E402

EN_QUETE = 0x8C4ED300


def nom(p, o):
    a = p.r32(o)
    return p.lire(a, 24).split(b"\0")[0].decode(errors="replace") if 0x8C010000 <= a < 0x8D000000 else "?"


def entites(p):
    return [o for o in (p.r32(B.DC_ENTITES + 4 * k) for k in range(min(p.r32(B.DC_NB), 600))) if 0x8C010000 <= o < 0x8D000000]


def prendre(p, image, quete, photo, liste=False):
    """Au guichet du Labo ou de la guilde, hors ligne : ouvre la liste, choisit « quete », l'accepte, attend la ville de la quête."""
    import quete341 as Q                                      # il importe ce fichier
    Q.devant(p, Q.cherche(p, "Cloakroom"))
    photo("q0-guichet")
    for _ in range(4):                                        # bienvenue, « Quests », conseil, liste
        p.bouton("A", apres=90)
    for _ in range([x for x, v in Q.menu(image) if v < 0 or Q.lit(p, v)].index(quete)):
        p.bouton("DOWN", apres=12)
    p.images(90)
    photo("q1-liste")
    if liste:
        raise pilote.Panne("liste seulement")
    for k in range(4):
        p.bouton("A", apres=90)
        photo(f"q2-offre-{k}")
    for _ in range(80):
        p.images(60)
        if p.r32(EN_QUETE) and p.r32(visite.MODE + 16) == 0 and p.r32(visite.JOUEUR):
            p.images(300)
            return
    raise pilote.Panne("la quête ne démarre pas")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sortie", required=True)
    ap.add_argument("--gdi", default=str(T.P390 / "gdi/disc.gdi/disc.gdi"))
    ap.add_argument("--ecran", type=int, default=152)
    ap.add_argument("--liste", action="store_true")
    ap.add_argument("--quete", default="event201", help="nom du menu de l'image (QTOFFTITLELIST) : event201, labo421, quest16...")
    ap.add_argument("--etage", default="16:27")
    ap.add_argument("--duree", type=int, default=30)
    a = ap.parse_args()
    if not 151 <= a.ecran <= 159:
        ap.error("écran :151 à :159")
    d = pathlib.Path(a.sortie)
    d.mkdir(parents=True, exist_ok=True)
    pilote.F, pilote.BASE = T.P390 / "flycast", T.P390 / "console"
    pilote.BASES[1] = pilote.BASE
    res = {}

    def photo(n):
        p.photo("x").replace(d / f"{n}.png")

    with pilote.Partie(a.gdi, "p390-quete", a.ecran, T.COEURS) as p:
        try:
            p.images(60)
            p.accelerer()
            B.dc_menu(p, visite, 2)
            p.images(120)
            prendre(p, a.gdi, a.quete, photo, a.liste)
            res["en_quete"] = p.r32(EN_QUETE)
            photo("q5-labo-quete")
            f, v = (int(x) for x in a.etage.split(":"))
            p.lua(f"local fm=flycast.memory; fm.write32(0x8C4809CC,{f}); fm.write32(0x8C4809D8,{v}); fm.write32(0x8C42D640,1)")
            for _ in range(90):
                p.images(60)
                if p.r32(visite.ETAGE) == f and p.r32(visite.MODE + 16) == 0 and p.r32(visite.JOUEUR):
                    break
            p.images(400)
            p.accelerer(False)
            j = p.r32(visite.JOUEUR)
            res |= dict(etage=p.r32(visite.ETAGE), variante=p.r32(0x8C45C908), ennemis=p.r32(T.DC_ENNEMIS),
                        objets=p.r32(T.DC_OBJETS), tas=p.lua(T.LUA_TAS))
            photo("q6-etage")
            film = T.Film([], p.ecran, d / "quete.mp4")
            n = a.duree * 30
            try:
                r = p.lua(f"""local m=flycast.memory; local t0=m.read32(0x8C428D44)
                  return function(_)
                    local k = m.read32(0x8C428D44) - t0
                    m.write16({j + B.DC['pvmax']}, 999); m.write16({j + B.DC['pv']}, 999)
                    if k >= 120 and k < {n // 2} then flycast.input.setAxis(1, 2, -32000)
                    elseif k >= {n // 2} and k < {n // 2 + 60} then flycast.input.setAxis(1, 2, 0); flycast.input.setAxis(1, 1, 32000)
                    elseif k >= {n // 2 + 60} and k < {n} then flycast.input.setAxis(1, 1, 0); flycast.input.setAxis(1, 2, -32000)
                    end
                    if k >= {n} then flycast.input.setAxis(1, 1, 0); flycast.input.setAxis(1, 2, 0); return true, k end
                    return false end""", a.duree * 8 + 60)
            finally:
                res["video"] = dict(mur=film.fin(), pas=int(r) if "r" in dir() else None, pas_par_s=30)
            photo("q7-fin")
            res["ennemis_fin"] = p.r32(T.DC_ENNEMIS)
            res["vivant"] = bool(p.r32(visite.JOUEUR))
            res["tas_fin"] = p.lua(T.LUA_TAS)
        except (pilote.Panne, StopIteration) as e:
            res["panne"] = repr(e)
            if p.p.poll() is None:
                photo("q-panne")
    (d / "quete.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(json.dumps(res, ensure_ascii=False))
    return 0 if "panne" not in res else 1


if __name__ == "__main__":
    sys.exit(main())
