#!/usr/bin/env python3
"""Phase 300 (docs/dc/420-cadence-booma.md) : cadence d'attaque d'un monstre, GC et DC, trame par trame.

Même mise en place que le banc (tests/jeu/banc_gc_dc.py, coups reçus) : étage et variante imposés, joueur posé à `--ecart`
de la cible, PV rendus après chaque coup. En plus, chaque relevé note la trame du jeu, la position et les PV du joueur, et
pour chaque monstre sa phase d'IA et sa position. DC : à chaque trame (Lua). GC : aussi vite que le relais lit.

  python3 -I tests/jeu/cadence300.py NOM --cote gc|dc --episode 1 --etage 1 --variante 0,2 --position X,Y,Z
          [--difficulte 3] [--trames 1800] [--gdi DISC.gdi] [--ecran N] --sortie DIR
Sortie : DIR/NOM-COTE.json = {monstres: [...], releves: [[trame, pv, x, y, z, attaquant, [[id, phase, x, y, z], ...], vx, vz, phase, invincibilité], ...]}
"""
import argparse
import json
import math
import pathlib
import struct
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import banc_gc_dc as B  # noqa: E402


def gc(a):
    """Même mise en place que le banc (B.cote_gc, un essai) ; seuls les coups reçus sont remplacés par le relevé."""
    sortie = {}

    def releve(c, j, cible, mons, ecart, trames, pv=B.PV_ESSAI, **_k):
        m, G = c.mem, B.GC
        x, y, z = struct.unpack(">3f", m.lire(cible + G["pos"], 12))
        depart = a.pose or (x + ecart, y + 1, z)
        m.ecrirev([(j + G["pos"], struct.pack(">3f", *depart)), (j + G["pvmax"], struct.pack(">H", pv)),
                   (j + G["salle_joueur"], m.lire(cible + G["salle"], 2)), (j + G["pv"], struct.pack(">H", pv))])
        zones = [(B.GC_TRAMES, 4), (j + G["pv"], 2), (j + G["pos"], 12), (j + G["attaquant"], 2)]
        zones += [(j + G["phase"], 2)]
        fin_z = len(zones) + 3 * len(mons)
        zones += [z for o in mons for z in ((o + G["id"], 2), (o + G["phase"], 2), (o + G["pos"], 12))]
        zones += [(j + 0x644, 4)]             # invincibilité (doc 423)
        t0, k, rel, fin = m.u32(B.GC_TRAMES), 0, [], time.time() + 1500
        while k < trames and time.time() < fin:
            try:
                r = m.lirev(zones)
            except B.dolphin.Panne:
                time.sleep(0.5)
                continue
            k = struct.unpack(">I", r[0])[0] - t0
            hp = struct.unpack(">H", r[1])[0]
            mo = [[struct.unpack(">H", r[5 + 3 * i])[0], struct.unpack(">h", r[6 + 3 * i])[0],
                   *struct.unpack(">3f", r[7 + 3 * i])] for i in range(len(mons))]
            rel.append([k, hp, *struct.unpack(">3f", r[2]), struct.unpack(">H", r[3])[0], mo, 0.0, 0.0,
                        struct.unpack(">H", r[4])[0], struct.unpack(">i", r[fin_z])[0]])
            if hp < pv:
                m.ecrire(j + G["pv"], struct.pack(">H", pv))
            if a.recaler and rel[-1][9] not in (13, 14) and math.dist(depart[::2], rel[-1][2:5:2]) > a.recaler:
                m.ecrire(j + G["pos"], struct.pack(">3f", *depart))
            time.sleep(0.1)                  # le relais arrête Dolphin pendant une lecture : sans pause, le jeu n'avance plus
        sortie["releves"] = rel
        return [[x[0], pv - x[1], f"{x[5]:04x}", None, None] for x in rel if x[1] < pv], k

    B.gc_coups = releve
    if a.hz60:                               # phase 306 : 60 images par seconde, comme le DC
        import pas301
        ville = B.gc_ville
        B.gc_ville = lambda c, e: (pas301.gc_60hz(c), ville(c, e))
    ns = argparse.Namespace(nom=f"cadence-{a.nom}", carte=a.carte, iso=a.iso, coeurs=a.coeurs, dolphin=a.dolphin,
                            ecran_gc=a.ecran, episode=a.episode, etage=a.etage, difficulte=a.difficulte, essais=1, variante=a.variante,
                            position=a.position, joueur=a.joueur, trames=a.trames, frappe=0, ecart=a.ecart, pv=a.pv)
    d = pathlib.Path(a.sortie) / f"{a.nom}-gc"
    d.mkdir(parents=True, exist_ok=True)
    r = B.cote_gc(ns, d)
    return dict(variante=r.get("variante"), monstres=r.get("monstres", []), releves=sortie.get("releves", []))


def dc(a):
    import pilote
    import visite
    pilote.BASES[1] = pilote.BASE = pathlib.Path(a.console)
    D = B.DC
    with pilote.Partie(a.gdi, f"cadence-{a.nom}", a.ecran, a.coeurs) as p:
        p.images(60)
        p.accelerer()
        B.dc_menu(p, visite, a.episode)
        if a.fiche:                          # personnage du GC recopié, comme le banc (fiche_gc_dc)
            f = p.r32(B.fiche_gc_dc.PTR_DC)
            fiche, _r = B.fiche_gc_dc.convertir(pathlib.Path(a.fiche).read_bytes(), p.lire(f, B.fiche_gc_dc.TAILLE))
            B.dc_ecrire(p, f, fiche)
        charge = B.dc_aller(p, visite, a.etage, a.variante, a.difficulte)
        j = p.r32(visite.JOUEUR)
        B.dc_ecrire(p, j + D["pos"], struct.pack("<3f", *a.position))
        mons = B.dc_attendre_monstres(p, j, 1800)
        if a.joueur:
            B.dc_forcer(p, j, *a.joueur)
        if not mons:
            return dict(charge=charge, monstres=[], releves=[])
        cible = mons[0][0]
        x, y, z = struct.unpack("<3f", p.lire(cible + D["pos"], 12))
        depart = a.pose or (x + a.ecart, y + 1, z)
        B.dc_ecrire(p, j + D["pos"], struct.pack("<3f", *depart))
        dep = ",".join(str(v) for v in struct.unpack("<3I", struct.pack("<3f", *depart)))
        for w in a.essai_mot or []:          # essai seulement : mot de 16 bits du code écrit en mémoire (ADR=VAL)
            adr, val = (int(x, 16) for x in w.split("="))
            p.lua(f"flycast.memory.write16({adr},{val})")
        g = "{" + ",".join(str(o) for o, _x in mons) + "}"
        r = p.lua(f"""local m=flycast.memory; local t={{}}; local av={a.pv}; local G={g}
          {B.LUA_FLOTTANT}
          if {1 if a.pvmax else 0} == 1 then m.write16({j + D['pvmax']},av) end; if av > 0 then m.write16({j + D['pv']},av) end
          m.write16({j + D['salle_joueur']}, m.read16({cible + D['salle']}))
          local t0, der = m.read32({visite.TRAMES}), -1
          return function(_)
            local k = m.read32({visite.TRAMES}) - t0
            if k ~= der then
              der = k
              local hp = m.read16({j + D['pv']})
              local s = k..';'..hp..';'..f32({j + D['pos']})..';'..f32({j + D['pos'] + 4})..';'..f32({j + D['pos'] + 8})
              s = s..';'..m.read16({j + D['attaquant']})..'/'..f32({j + 0x318})..'/'..f32({j + 0x320})..'/'..m.read16({j + D['phase']})..'/'..m.read16({j + 0x5C8})
              for _,o in ipairs(G) do
                local f = m.read16(o + {D['phase']}); if f >= 0x8000 then f = f - 0x10000 end
                s = s..';'..m.read16(o + {D['id']})..','..f..','..f32(o + {D['pos']})..','..f32(o + {D['pos']} + 4)..','..f32(o + {D['pos']} + 8)
              end
              t[#t+1] = s
              local ph, dx, dz = m.read16({j + D['phase']}), f32({j + D['pos']}) - ({depart[0]}), f32({j + D['pos'] + 8}) - ({depart[2]})
              if {a.recaler} > 0 and ph ~= 13 and ph ~= 14 and dx * dx + dz * dz > {a.recaler} ^ 2 then
                for i, v in ipairs({{{dep}}}) do m.write32({j + D['pos']} + 4 * (i - 1), v) end
              end
              if av > 0 and hp < {a.soin} then m.write16({j + D['pv']}, av) end
            end
            if k >= {a.trames} then return true, table.concat(t, ' ') end
            return false
          end""", 60 + a.trames // 3)
        p.photo(f"cadence-{a.nom}").replace(pathlib.Path(a.sortie) / f"{a.nom}-dc.png")
        rel = []
        for ligne in r.split():
            q = ligne.split(";")
            mo = [[int(w[0]), int(w[1]), *map(float, w[2:])] for w in (x.split(",") for x in q[6:])]
            att, vx, vz, ph, inv = q[5].split('/')
            rel.append([int(q[0]), int(q[1]), float(q[2]), float(q[3]), float(q[4]), int(att), mo, float(vx), float(vz), int(ph), int(inv)])
        poids = struct.unpack("<f", p.lire(p.r32(j + D["stats"]) + 0x14, 4))[0]
        return dict(charge=charge, stats_14=poids, monstres=[dict(o=o, pvmax=x["pvmax"], vt=x["vt"]) for o, x in mons], releves=rel)


def main():
    ap = argparse.ArgumentParser()
    liste = lambda t: lambda s: [t(x) for x in s.split(",")]  # noqa: E731
    ap.add_argument("nom")
    ap.add_argument("--cote", choices=("gc", "dc"), required=True)
    ap.add_argument("--episode", type=int, default=1)
    ap.add_argument("--etage", type=int, required=True)
    ap.add_argument("--variante", type=liste(int), required=True)
    ap.add_argument("--position", type=liste(float), required=True)
    ap.add_argument("--difficulte", type=int, default=3)
    ap.add_argument("--trames", type=int, default=1800)
    ap.add_argument("--ecart", type=float, default=25.0)
    ap.add_argument("--pv", type=int, default=9999)
    ap.add_argument("--pvmax", type=int, default=1, help="DC : 0 = PV max du personnage gardés (seuls les PV courants sont forcés)")
    ap.add_argument("--soin", type=int, default=2000, help="DC : PV rendus seulement sous ce seuil (le banc les rend à chaque coup)")
    ap.add_argument("--joueur", type=liste(int))
    ap.add_argument("--gdi")
    ap.add_argument("--essai-mot", action="append", help="DC, essai : ADR=VAL (hex), mot de 16 bits écrit en RAM avant le relevé")
    ap.add_argument("--pose", type=liste(float), help="position du joueur face aux monstres (défaut : cible + ecart)")
    ap.add_argument("--recaler", type=float, default=0, help="remet le joueur au départ quand il s'en éloigne de plus (0 : jamais)")
    ap.add_argument("--hz60", action="store_true", help="GC : mode 60 Hz, choisi au démarrage")
    ap.add_argument("--fiche", help="DC : fiche-gc.bin du banc, recopiée sur le personnage")
    ap.add_argument("--iso", default=str(B.dolphin.ISO))
    ap.add_argument("--carte", default=str(B.P220 / "carte-gc"))
    ap.add_argument("--console", default=str(B.P220 / "flycast-base"))
    ap.add_argument("--dolphin", required=True, help="dossier des réglages Dolphin et du verrou")
    ap.add_argument("--coeurs", default="4-7")
    ap.add_argument("--ecran", type=int, required=True)
    ap.add_argument("--sortie", required=True)
    a = ap.parse_args()
    if a.cote == "dc" and not (93 <= a.ecran <= 99 or 151 <= a.ecran <= 159):
        ap.error("écran Flycast : :93 à :99")
    if a.cote == "gc" and not 94 <= a.ecran <= 99:
        ap.error("écran Dolphin : :94 à :99")
    pathlib.Path(a.sortie).mkdir(parents=True, exist_ok=True)
    r = gc(a) if a.cote == "gc" else dc(a)
    out = pathlib.Path(a.sortie) / f"{a.nom}-{a.cote}.json"
    out.write_text(json.dumps(r) + "\n")
    print(f"{a.cote} : {len(r['monstres'])} monstres, {len(r['releves'])} relevés -> {out}")


if __name__ == "__main__":
    main()
