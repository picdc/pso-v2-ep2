#!/usr/bin/env python3
"""Phase 390 (docs/dc/480-test-global-dc-gc.md) : une quête hors ligne de l'épisode 2, prise au guichet du Labo (Flycast).

  python3 -I tests/jeu/quete390.py --sortie DIR [--gdi DISC.gdi] [--ecran 152] [--liste 8] [--nup N] [--etage F:V] [--duree 30]

Ville de l'épisode 2 (Labo), personnage posé devant le guichet (objet « Cloakroom », comme cameras305.py), A pour parler.
--liste N : N photos de la liste en montant d'une ligne à chaque fois, puis rien d'autre. Sinon : NUP fois UP dans la liste,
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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sortie", required=True)
    ap.add_argument("--gdi", default=str(T.P390 / "gdi/disc.gdi/disc.gdi"))
    ap.add_argument("--ecran", type=int, default=152)
    ap.add_argument("--liste", type=int, default=0)
    ap.add_argument("--nup", type=int, default=1)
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
            g = next(o for o in entites(p) if "Cloakroom" in nom(p, o))
            x, y, z = struct.unpack("<3f", p.lire(g + B.DC["pos"], 12))
            an = p.r32(g + 0x64)
            t = an * math.pi / 0x8000
            j = p.r32(visite.JOUEUR)
            B.dc_ecrire(p, j + B.DC["pos"], struct.pack("<3f", x + 22 * math.sin(t), y, z + 22 * math.cos(t)))
            B.dc_ecrire(p, j + B.DC["angle"], struct.pack("<I", (an + 0x8000) & 0xFFFF))
            p.images(60)
            photo("q0-guichet")
            p.bouton("A", apres=90)
            for _ in range(2):
                p.bouton("A", apres=60)
            photo("q1-liste")
            if a.liste:
                for k in range(a.liste):
                    p.bouton("UP", apres=20)
                    photo(f"q1-liste-{k + 1}")
                raise pilote.Panne("liste seulement")
            for _ in range(a.nup):
                p.bouton("UP", apres=20)
            photo("q2-choix")
            p.bouton("A", apres=60)
            photo("q3-offre")
            p.bouton("A", apres=60)
            photo("q4-acceptee")
            for _ in range(4):
                p.bouton("A", apres=60)
            for _ in range(60):
                p.images(60)
                if p.r32(visite.MODE + 16) == 0 and p.r32(visite.JOUEUR):
                    break
            p.images(300)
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
