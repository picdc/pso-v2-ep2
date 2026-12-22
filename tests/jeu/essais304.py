#!/usr/bin/env python3
"""Phase 304 (docs/dc/424-essais-coups.md) : règles 3, 5 et 6 en jeu, hors du banc.

  python3 -I tests/jeu/essais304.py solo --gdi DISC.gdi --ecran 93 --sortie F.json     PNJ allié hors ligne, bataille
  python3 -I tests/jeu/essais304.py anti --gdi DISC.gdi --ecran 94 --sortie F.json     en ligne : Anti sur un PNJ, coup sur un PNJ
  python3 -I tests/jeu/essais304.py duo  --gdi DISC.gdi --ecran 95 --ecran2 96 --sortie F.json   deux clients : recul vu par l'autre

« Coup » : vitesse de 10 écrite sur le joueur, puis player_phase_dispatch(joueur, 13 ou 14, 5), l'appel que fait le jeu quand
un coup est reçu (8C1F0170). La difficulté lue par la règle 6 est écrite en mémoire le temps du coup.
"""
import argparse
import json
import math
import pathlib
import struct
import sys
import time
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import appel_local as al  # noqa: E402
import banc_gc_dc as B  # noqa: E402
import campagne as c  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import visite  # noqa: E402
from pilote import Panne, Partie  # noqa: E402

DISPATCH, PNJ_CREER, POISON = 0x8C1E92F4, 0x8C110728, 0x8C046A14
JOUEUR, DIFF, REGLES_BATAILLE = visite.JOUEUR, visite.DIFF, 0x8C42D95C
POS, VIT, PHASE, PV, INV = 0x3C, 0x318, 0x30A, 0x330, 0x5C8
LEGER, FORT, VT_JOUEUR = 13, 14, 0x8C26C83C


def f32(x):
    return struct.unpack("<I", struct.pack("<f", x))[0]


def pos(p, o):
    return struct.unpack("<3f", p.lire(o + POS, 12))


def trace(p, o, images=420):
    """[pas, phase, invincibilité, x, z] à chaque pas du jeu."""
    r = p.lua(f"""local m=flycast.memory; local t={{}}; local t0, der = m.read32({visite.TRAMES}), -1
      return function(k)
        local n = m.read32({visite.TRAMES}) - t0
        if n ~= der then der = n
          t[#t+1] = n..','..m.read16({o + PHASE})..','..m.read16({o + INV})..','..string.format('%08x,%08x', m.read32({o + POS}) & 0xFFFFFFFF, m.read32({o + POS + 8}) & 0xFFFFFFFF)
        end
        if k >= {images} then return true, table.concat(t, ' ') end
        return false end""", 60 + images / 4)
    h = lambda s: struct.unpack("<f", struct.pack("<I", int(s, 16)))[0]  # noqa: E731
    return [[int(a), int(b), int(i), h(x), h(z)] for a, b, i, x, z in (q.split(",") for q in r.split())]


def coup(p, o, phase, diff, vx=10.0, vz=0.0):
    """Donne le coup et rend la phase et l'invincibilité juste après l'entrée. Vitesse, difficulté et appel dans le même ordre
    Lua : une vitesse écrite plus tôt ferait glisser le joueur avant le coup."""
    d0 = p.r32(DIFF)
    n = al.DONNEES + 24
    r = p.lua(f"""local m=flycast.memory; local n0=m.read32({n})
      m.write32({o + VIT},{f32(vx)}); m.write32({o + VIT + 4},0); m.write32({o + VIT + 8},{f32(vz)}); m.write32({DIFF},{diff})
      for i, v in ipairs({{{o},{phase},5,0}}) do m.write32({al.DONNEES} + 4 * i, v) end
      m.write32({al.DONNEES},{DISPATCH})
      return function(k)
        if m.read32({n}) ~= n0 then m.write32({DIFF},{d0}); return true, m.read16({o + PHASE})..' '..m.read16({o + INV}) end
        if k > 600 then error('coup jamais donné') end
        return false end""", 40)
    return list(map(int, r.split()))


def calme(p, o, n=40):
    """Attend la fin de la phase et de l'invincibilité."""
    for _ in range(n):
        if c.u16(p, o + PHASE) == 1 and not p.r32(o + INV):
            return
        p.images(30)


def pnj(p):
    al.appeler(p, PNJ_CREER, p.r32(enligne.EMPLACEMENT), 10)      # meneur : ce joueur ; modèle 10
    enligne.attendre(p, lambda: p.r32(JOUEUR + 4), "PNJ créé", 20)
    p.images(240)


def au_menu(p):
    p.images(60)
    p.accelerer()
    enligne.menu_mode(p)
    p.accelerer(False)


def connecter(p):
    try:
        enligne.connexion(p)
    except Panne:                                         # fenêtre restée sur « No » (comme la phase 312)
        p.bouton("UP", apres=15)
        enligne.connexion(p, True)


def salon(p):
    au_menu(p)
    connecter(p)


def solo(a, r):
    with Partie(a.gdi, "essais304-solo", a.ecran, a.coeurs) as p:
        c.demarrer(p)
        c.aller(p, 1, 3, (0, 2))                          # relance la partie : le PNJ se crée après
        al.installer(p)
        pnj(p)
        enligne.attendre(p, lambda: p.r32(JOUEUR + 4) and p.r32(p.r32(JOUEUR + 4) + 0xBC4) == 0, "modèle du PNJ", 20)
        j, q = p.r32(JOUEUR), p.r32(JOUEUR + 4)
        r["types"] = [c.u16(p, j + 0x308), c.u16(p, q + 0x308)]
        for nom, o in (("joueur", j), ("pnj", q)):
            for regle in (1, 0):
                c.regle(p, 6, regle)
                for d in range(4):
                    calme(p, o)
                    r[f"{nom} règle6={regle} difficulté {d}"] = coup(p, o, LEGER, d)
        c.regle(p, 6, 1)
        c.w8(p, REGLES_BATAILLE, 1)
        r["is_battle_mode"] = al.appeler(p, 0x8C02B2A4)
        for d in (0, 3):
            for nom, o in (("joueur", j), ("pnj", q)):
                calme(p, o)
                r[f"bataille, {nom}, difficulté {d}"] = coup(p, o, LEGER, d)
        c.w8(p, REGLES_BATAILLE, 0)
        # vrais coups de Booma sur le PNJ : joueur à l'écart, PNJ posé contre le monstre
        B.dc_ecrire(p, j + POS, struct.pack("<3f", 530, 14, -336))
        B.dc_attendre_monstres(p, j, 60)                  # joueur posé dans le déclencheur
        for _ in range(30):
            mons = [x for x in B.dc_monstres(p, j) if p.r32(x[0] + 0x18) != VT_JOUEUR]        # le PNJ est dans la liste
            if mons:
                break
            p.images(60)
        r["monstres"] = len(mons)
        if mons:
            x, y, z = pos(p, mons[0][0])
            B.dc_ecrire(p, j + POS, struct.pack("<3f", x + 200, y + 1, z))
            c.w16(p, q + B.DC["salle_joueur"], c.u16(p, mons[0][0] + B.DC["salle"]))
            mo = mons[0][0]
            etat = lambda: dict(monstre_pv=c.s16(p, mo + PV), monstre_phase=c.u16(p, mo + PHASE), monstre=[round(v) for v in pos(p, mo)],  # noqa: E731
                                pnj_pv=c.s16(p, q + PV), pnj=[round(v) for v in pos(p, q)], joueur_pv=c.s16(p, j + PV),
                                joueur=[round(v) for v in pos(p, j)], salles=[c.u16(p, x + B.DC["salle_joueur"]) for x in (j, q)],
                                salle_monstre=c.u16(p, mo + B.DC["salle"]), vt=hex(p.r32(mo + 0x18)))
            for regle in (1, 0):
                c.regle(p, 6, regle)
                t = p.lua(f"""local m=flycast.memory; local t={{}}; local der, hp, av = -1, nil, 0; local t0=m.read32({visite.TRAMES})
              return function(k)
                local n = m.read32({visite.TRAMES}) - t0
                if n ~= der then der = n
                  if n % 60 == 0 then m.write32({q + POS}, {f32(x + 12)}); m.write32({q + POS + 4}, {f32(y + 1)}); m.write32({q + POS + 8}, {f32(z)}) end
                  local h, v = m.read16({q + PV}), m.read16({q + INV})
                  if hp and h < hp then t[#t+1] = 'c'..n..','..(hp - h) end
                  if v > av then t[#t+1] = 'i'..n..','..v..','..m.read16({q + PHASE}) end
                  av = v
                  if h < 500 then m.write16({q + PV}, m.read16({q + 0x198})) end
                  m.write16({j + PV}, m.read16({j + 0x198})); hp = m.read16({q + PV})
                end
                if n >= 1500 then return true, table.concat(t, ' ') end
                return false end""", 400)
                r[f"vrais coups de Booma sur le PNJ, règle6={regle} (c : pas, dégâts ; i : pas, invincibilité, phase)"] = t
            c.regle(p, 6, 1)
            r["après"] = etat()
            r["PNJ, distance finale au monstre"] = round(math.dist(pos(p, q), pos(p, mons[0][0])), 1)
            p.photo("pnj").replace(pathlib.Path(a.sortie).with_suffix(".png"))


def anti(a, r):
    with Partie(a.gdi, "essais304-anti", a.ecran, a.coeurs, serveur=True) as p:
        au_menu(p)
        f = c.fiche(p)
        c.classe(f, "FOmarl")
        c.niveau_exp(p, f, 100)
        c.techniques(f, {16: 2})
        c.poser_fiche(p, f)
        connecter(p)
        enligne.creer_partie(p)
        al.installer(p)
        pnj(p)
        enligne.aller(p, 1)
        enligne.attendre(p, lambda: p.r32(p.r32(JOUEUR + 4) + 0xBC4) == 0, "modèle du PNJ", 20)

        def lancer(regle, niveau, distance):
            j, q = p.r32(JOUEUR), p.r32(JOUEUR + 4)
            c.regle(p, 3, regle)
            c.w8(p, j + 0x404 + 16, niveau - 1)
            al.appeler(p, POISON, q)
            al.appeler(p, POISON, j)
            c.w8(p, j + 0x4CC, 3)                          # palette, emplacement 2 : Anti
            c.w8(p, j + 0x4CD, 16)
            p.images(60)
            x, y, z = pos(p, q)
            B.dc_ecrire(p, j + POS, struct.pack("<3f", x + distance, y, z))
            p.images(10)
            avant = [p.r32(o + 0x34) & 1 for o in (j, q)]
            d = math.dist(pos(p, j), pos(p, q))
            tp = c.s16(p, j + 0x332)
            p.bouton("X", tenu=6, apres=4)
            cibles = 0
            for _ in range(36):
                p.images(4)
                cibles = max(cibles, c.u16(p, j + 0x3BC + 6))
            r[f"Anti {niveau}, règle3={regle}, distance {d:.0f}"] = dict(
                pt=tp - c.s16(p, j + 0x332), cibles=cibles, empoisonnes_avant=avant, apres=[p.r32(o + 0x34) & 1 for o in (j, q)])
        for regle, niveau, dist in ((1, 2, 12), (0, 2, 12), (1, 2, 50), (1, 1, 12), (1, 3, 50), (0, 3, 50), (0, 3, 12)):
            lancer(regle, niveau, dist)
        c.regle(p, 3, 1)
        p.photo("anti").replace(pathlib.Path(a.sortie).with_suffix(".png"))
        for d in range(4):
            q = p.r32(JOUEUR + 4)
            calme(p, q)
            r[f"en ligne, PNJ, difficulté {d}"] = coup(p, q, LEGER, d)


def duo(a, r):
    with Partie(a.gdi, "essais304-hote", a.ecran, a.coeurs, serveur=True) as h, \
            Partie(a.gdi, "essais304-invite", a.ecran2, a.coeurs2, chez=h) as i, ThreadPoolExecutor(2) as t:
        for x in [t.submit(salon, p) for p in (h, i)]:
            x.result()
        enligne.creer_partie(h)
        multi.rejoindre(i)
        for p in (h, i):
            enligne.aller(p, 1)
        r["écart en forêt"] = multi.ecart_positions(h, i)
        al.installer(h)
        n = h.r32(enligne.EMPLACEMENT)
        jh, ji = h.r32(JOUEUR + 4 * n), i.r32(JOUEUR + 4 * n)            # le joueur de l'hôte, vu par chacun
        r["types"] = [c.u16(h, jh + 0x308), c.u16(i, ji + 0x308)]
        # l'hôte s'écarte à pied : l'autre client suit (une position écrite en mémoire ne lui serait pas envoyée)
        h.touche("keydown", "i")
        h.images(45)
        h.touche("keyup", "i")
        h.images(240)
        sens = 10.0
        for nom, r5h, r5i in (("règle 5 des deux côtés", 1, 1), ("invité sans la règle 5", 1, 0), ("aucun des deux", 0, 0)):
            c.regle(h, 5, r5h)
            c.regle(i, 5, r5i)
            for phase, mot in ((LEGER, "léger"), (FORT, "fort")):
                calme(h, jh)
                h.images(60)
                dh, di = pos(h, jh), pos(i, ji)
                ti = t.submit(trace, i, ji, 600)
                time.sleep(1)
                entree = coup(h, jh, phase, 3, sens)
                th = trace(h, jh, 420)
                vu = ti.result()
                k = next((n for n, x in enumerate(vu) if x[1] == phase), None)
                m = max((n for n, x in enumerate(vu) if x[1] == phase), default=0)
                r[f"{nom}, coup {mot}"] = dict(
                    entree=entree, ecart_depart=round(math.dist(dh, di), 2), recul_hote=round(th[-1][3] - dh[0], 2),
                    invite_phase_vue=k is not None, recul_invite_pendant=round(vu[m][3] - di[0], 2) if k is not None else None,
                    recul_invite_final=round(vu[-1][3] - di[0], 2), ecart_final=round(math.dist(pos(h, jh), pos(i, ji)), 2))
                r.setdefault("traces", {})[f"{nom}, {mot}"] = dict(hote=th, invite=vu)
                sens = -sens
        c.regle(h, 5, 1)
        c.regle(i, 5, 1)
        for d in range(4):
            calme(h, jh)
            r[f"en ligne, joueur, difficulté {d}"] = coup(h, jh, LEGER, d)
        i.photo("duo").replace(pathlib.Path(a.sortie).with_suffix(".png"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cas", choices=("solo", "anti", "duo"))
    ap.add_argument("--gdi", required=True)
    ap.add_argument("--ecran", type=int, required=True)
    ap.add_argument("--ecran2", type=int)
    ap.add_argument("--coeurs", default="0-3")
    ap.add_argument("--coeurs2", default="4-7")
    ap.add_argument("--sortie", required=True)
    a = ap.parse_args()
    r = {}
    try:
        globals()[a.cas](a, r)
    finally:
        pathlib.Path(a.sortie).write_text(json.dumps(r, ensure_ascii=False, indent=1))
        for k, v in r.items():
            if k != "traces":
                print(k, ":", v)


if __name__ == "__main__":
    main()
