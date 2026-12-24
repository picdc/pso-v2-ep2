#!/usr/bin/env python3
"""Phase 423 (docs/dc/533-code-froid.md) : images dessinées pendant des combats chargés, équipe de quatre (épisode 2, jeu libre).

  python3 -I tests/jeu/cadence423.py --image DISC.gdi --sortie DIR --nom N [--ecran 154] [--coeurs 8] ETAGE:VARIANTE:PLACEMENTS ...

Reprend ta340.py : partie relancée à l'étage, trois équipiers, points tirés des placements. À chaque point retenu, l'équipe tient
600 trames ; les équipiers se battent contre la vague. On compte les images dessinées ; 0,5 image par trame = 30 images par seconde, la
cadence normale. La sonde de la phase 316 donne le pic du TA."""
import argparse
import json
import pathlib
import statistics
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI)]
import ta340 as T  # noqa: E402

TRAMES, POINTS = 600, 6


class Cadence(T.Mesure):
    def compter(self, q, ang, n):
        """tenir() pendant n trames de l'émulateur ; rend le nombre d'images du jeu (_nj_vsync_count_ avance d'un par image)."""
        lua, vu = self.p.lua, []

        def compte(code, delai=30):
            fin = f"return k>={n} end"
            if not code.endswith(fin):                        # simple lecture
                return lua(code, delai)
            code = code[:-len(fin)] + (f"if k==1 then a0=m.read32({T.CADENCE}) end; if k>{n} then "
                                       f"return true, m.read32({T.CADENCE})-a0 end; return false end")
            vu.append(int(float(lua("local a0; " + code, delai))))
            return ""
        self.p.lua = compte
        try:
            self.tenir(q, ang, n)
        finally:
            del self.p.lua
        return vu[0]

    def vues(self, pts, angles, passe):
        p, out = self.p, []
        for i in range(0, len(pts), max(1, len(pts) // POINTS)):
            q = pts[i]
            self.B.dc_ecrire(p, self.joueur() + self.B.DC["pos"], struct.pack("<3f", q[0], q[1] + 1, q[2]))
            p.images(30)
            self.tenir(q, 0, 150)
            ennemis = len(self.B.dc_monstres(p, self.joueur()))
            images = 0
            for k in range(TRAMES // 60):
                images += self.compter(q, k * 0x2000 & 0xFFFF, 60)
            w = struct.unpack("<176I", p.lire(T.ETAT, 0x2C0))
            r = dict(quoi="cadence", plan=self.plan, pt=list(q), ang=0, trames=TRAMES, images=images, part=round(images / TRAMES, 4),
                     ta=round(w[0x268 // 4] / T.TA, 4), monstres=ennemis, equipe=sum(bool(self.joueur(n)) for n in range(4)))
            self.noter(**r)
            print(json.dumps(r), flush=True)
            out.append(r)
        self.tas.append(p.lua(T.LUA_TAS))
        print(self.plan, "images par trame, moyenne :", round(statistics.mean(r["part"] for r in out), 4), flush=True)
        return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("plans", nargs="+")
    ap.add_argument("--image", type=pathlib.Path, required=True)
    ap.add_argument("--sortie", type=pathlib.Path, required=True)
    ap.add_argument("--nom", default="cadence")
    ap.add_argument("--ecran", type=int, default=154)
    ap.add_argument("--coeurs", default="8")
    a = ap.parse_args()
    a.equipe, a.points, a.fin, a.distance, a.comparer, a.photos = "lourde", None, 0, None, None, False
    a.sortie.mkdir(parents=True, exist_ok=True)
    Cadence(a, T.Image(a.image)).tout([tuple(map(int, x.split(":"))) for x in a.plans])


if __name__ == "__main__":
    main()
