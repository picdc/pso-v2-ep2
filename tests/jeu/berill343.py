#!/usr/bin/env python3
"""Phase 343 (docs/dc/542-charge-memoire.md) : Sinow Berill en combat sans les ressources de Sinow Beat (Flycast, un joueur).

  python3 -I tests/jeu/berill343.py --image DISC.gdi --sortie DIR [--quete labo434] [--etage 5] [--ecran 95] [--coeurs 4-9]

Prend la quête, va à l'étage, vérifie que le modèle de Sinow Beat n'est pas chargé, pose le joueur sur les déclencheurs de vagues,
puis suit deux Sinow Berill : phases jouées, coups portés, mort. Les PV du joueur sont tenus au plus haut."""
import argparse
import json
import pathlib
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools"), str(ICI.parents[1] / "tools" / "dc")]
import ta340 as T  # noqa: E402

MODELE_BEAT, PHASE, MORT = 0x8C4808AC, 0x30A, 15             # doc 542 ; phase 15 : mort en morceaux


def berills(m):
    from quete390 import entites, nom
    return [o for o in entites(m.p) if nom(m.p, o) == "TObjEneMe3StelthReal"]


def suivre(m, o, images, pv=None):
    """Joueur devant le Berill, coups d'épée ; rend les phases vues et s'il a disparu. pv : PV du Berill, ramenés à ce plafond."""
    import pilote
    p, j, a, d = m.p, m.joueur(), 1 << pilote.BOUTONS["A"], m.B.DC
    plafond = f"if m.read16({o + d['pv']}) > {pv} then m.write16({o + d['pv']}, {pv}) end" if pv else ""
    r = p.lua(f"""local m, vus, ordre = flycast.memory, {{}}, {{}}
      local function f32(a) return string.unpack('<f', string.pack('<I4', m.read32(a) & 0xFFFFFFFF)) end
      local function w32f(a, x) m.write32(a, string.unpack('<I4', string.pack('<f', x))) end
      return function(k)
        local fini = m.read32({o + 0x18}) ~= {p.r32(o + 0x18)}
        if not fini then
          local f = m.read16({o + PHASE})
          if not vus[f] then vus[f] = true; ordre[#ordre + 1] = f end
          {plafond}
          m.write16({j + d['pv']}, m.read16({j + d['pvmax']}))
          local x, z = f32({o + d['pos']}), f32({o + d['pos'] + 8})
          if (x - f32({j + d['pos']})) ^ 2 + (z + 12 - f32({j + d['pos'] + 8})) ^ 2 > 100 then
            w32f({j + d['pos']}, x); w32f({j + d['pos'] + 8}, z + 12) end
          m.write32({j + d['angle']}, 0x8000)
          if k % 24 == 0 then flycast.input.pressButtons(1, {a}) elseif k % 24 == 6 then flycast.input.releaseButtons(1, {a}) end
        end
        if fini or k >= {images} then flycast.input.releaseButtons(1, {a}); return true, table.concat(ordre, " ") .. (fini and " parti" or "") end
        return false
      end""", 600)
    return str(r)


def jouer(m, etage):
    import quete341
    p, res = m.p, {}
    m.prendre(m.a.quete)
    quete341.aller(p, etage)
    p.images(300)
    res["tas"] = int(float(p.lua(T.LUA_TAS)))
    res["modele_beat"] = hex(p.r32(MODELE_BEAT))
    v = p.r32(m.V.VARIANTE)
    nom = T.CARTES_QUETE.get(v) or next(c for e in range(len(m.img.table)) for w, _r, _n, _e, c in m.img.jeux(e) if e and w == v)
    salles, tris = T.carte(m.img, nom)
    objets, ennemis = T.placements_quete(m.img.lire(f"/PSO/EP2/{m.a.quete.upper()}_J.DAT"), etage)
    res["places"] = sum(e[0] == 0xD4 for e in ennemis)
    voulues = {e[1] for e in ennemis if e[0] == 0xD4}
    n, suivis = 0, []
    for f in sorted((f for f in objets if f[0] == T.DECLENCHEUR and f[1] in salles), key=lambda f: f[1] not in voulues):
        q = T.poser_au_sol(tris, T.monde(salles[f[1]], *f[2:]))
        if not q:
            continue
        m.B.dc_ecrire(p, m.joueur() + m.B.DC["pos"], struct.pack("<3f", q[0], q[1] + 1, q[2]))
        p.images(400)
        for o in berills(m):
            if len(suivis) == 2:
                break
            r = dict(phases=suivre(m, o, 2400))
            n += 1
            pathlib.Path(p.photo("x")).replace(m.a.sortie / f"berill{n}-combat.png")
            if "parti" not in r["phases"]:
                r["fin"] = suivre(m, o, 2400, 1)
                pathlib.Path(p.photo("x")).replace(m.a.sortie / f"berill{n}-fin.png")
            suivis.append(r)
            print(r, flush=True)
        if len(suivis) == 2:
            break
    p.images(300)
    res.update(suivis=suivis, tas_fin=int(float(p.lua(T.LUA_TAS))), modele_beat_fin=hex(p.r32(MODELE_BEAT)))
    quete341.aller(p, 0)
    p.images(200)
    res["retour_ville"] = p.r32(m.V.ETAGE) == 0
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--image", required=True, type=pathlib.Path)
    ap.add_argument("--sortie", required=True, type=pathlib.Path)
    ap.add_argument("--quete", default="labo434")
    ap.add_argument("--etage", type=int, default=5)
    ap.add_argument("--ecran", type=int, default=95)
    ap.add_argument("--coeurs", default="4-9")
    a = ap.parse_args()
    if not 93 <= a.ecran <= 99:
        ap.error("écran :93 à :99")
    a.sortie.mkdir(parents=True, exist_ok=True)
    a.image, a.nom, a.equipe, a.plan = a.image.resolve(), "berill343", "seul", None
    m = T.Mesure(a, T.Image(a.image))
    m.sonde = T.construire(a.sortie / "sonde")
    with m.P.Partie(str(a.image), "berill343", a.ecran, a.coeurs) as p:
        m.ouvrir(p)
        try:
            res = jouer(m, a.etage)
        except m.P.Panne as e:
            res = dict(panne=str(e))
    print(json.dumps(res, ensure_ascii=False))
    return 0 if "panne" not in res and res["retour_ville"] and int(res["modele_beat"], 16) == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
