"""Combats de boss dans le jeu (phase 160, lot 9) : python3 tests/jeu/boss.py GDI NOM [--ecran 92] [--diff 0,3] [--zones 11,12,13,14]

Hors ligne. Chaque boss est mené de son apparition à son drapeau de victoire : intro, phases, mort. L'essai ne donne pas
les coups : il met les points de vie à 0 et pose le bit « mort » dès que le boss est touchable (De Rol Le : résistance
du corps à 0). Tout le reste (animations, changements de forme, drapeaux) est le code du jeu."""
import argparse
import struct
import sys

import visite
from pilote import Panne, Partie
from visite import DIFFS, JOUEUR, NOMS

ENTITES, NB_ENTITES, DRAPEAUX = 0x8C477D40, 0x8C478370, 0x8C4EC1E0
VT = 0x18                                                    # TObject : pointeur de vtable
MORT, INTOUCHABLE = 0x800, 0x40000                           # entity_flags +0x34
MONUMENT = [struct.unpack("<I", struct.pack("<f", v))[0] for v in (-9860.0, -240.0)]    # 8C1B6BBC, à 30 près
# zone : classes à vaincre, classe dont on suit l'état, champ d'état, drapeaux de victoire (Normal, au-delà)
BOSS = {
    11: ([0x8C26E2E8], 0x8C26E2E8, 0x30A, (0x17, 0x17)),                          # TBoss1Dragon
    12: ([0x8C279480], 0x8C279480, 0x30A, (0x20, 0x20)),                          # TBoss2DeRolLe
    13: ([0x8C278770, 0x8C279E84], None, 0, (0x2A, 0x2A)),                        # TBoss3VoloptCore, VoloptP02
    14: ([0x8C280894, 0x8C280728, 0x8C2805BC, 0x8C2802C8, 0x8C28015C, 0x8C280434],  # Zako, Uro, Bishi, formes 1 à 3
         0x8C27FE18, 0x398, (0x35, 0x37)),                                        # TBoss4DarkFalz
}


def combat(p, zone, diff, delai=7200):
    """Suit le combat jusqu'au drapeau de victoire ; rend les états traversés par le boss."""
    vts, suivi, champ, fins = BOSS[zone]
    fin = fins[diff > 0]
    octet, bit = DRAPEAUX + 0x80 * diff + (fin >> 3), 7 - (fin & 7)
    r = p.lua(f"""
      local fm, vus, dernier = flycast.memory, {{}}, nil
      local vaincre = {{ {", ".join(f"[{v}]=true" for v in vts)} }}
      if fm.read8({octet}) >> {bit} & 1 == 1 then error("drapeau de victoire déjà posé") end
      return function(k)
        for i = 0, math.min(fm.read32({NB_ENTITES}), 396) - 1 do
          local o = fm.read32({ENTITES} + 4 * i)
          if o >= 0x8C010000 and o < 0x8D000000 and o % 4 == 0 then
            local vt, f = fm.read32(o + {VT}), fm.read32(o + 0x34)
            if vt == {suivi or 0} then
              local e = fm.read16(o + {champ})
              if vt == {0x8C27FE18} and e == 1 then            -- Dark Falz, WAIT_CASKET : le joueur va au monument
                local j = fm.read32({JOUEUR})
                fm.write32(j + 0x3C, {MONUMENT[0]}); fm.write32(j + 0x44, {MONUMENT[1]})
              end
              if e ~= dernier then dernier = e; vus[#vus + 1] = e end
            end
            if vaincre[vt] then
              if vt == {0x8C279480} then                       -- De Rol Le : pas pendant l'intro
                local ph = fm.read16(o + 0x30A)
                if ph > 2 and ph < 0x1E then fm.write32(o + 0x6CC, 0) end
              elseif vt == {0x8C26E2E8} then                   -- Dragon : plancher de PV à lever
                fm.write16(o + 0x69E, 0)
                if k > 600 and f & {MORT} == 0 then fm.write16(o + 0x330, 0); fm.write32(o + 0x34, f | {MORT}) end
              elseif f & {MORT | INTOUCHABLE} == 0 then
                fm.write16(o + 0x330, 0); fm.write32(o + 0x34, f | {MORT})
              end
            end
          end
        end
        if fm.read8({octet}) >> {bit} & 1 == 1 then return true, k .. " " .. table.concat(vus, ",") end
        if k > {delai} then return true, "0 " .. table.concat(vus, ",") end
        return false
      end""", delai / 30)
    n, _, etats = r.partition(" ")
    if n == "0":
        raise Panne(f"{NOMS[zone]} {DIFFS[diff]} : pas de victoire en {delai} images, états {etats}")
    return int(n), [int(x) for x in etats.split(",") if x]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--ecran", type=int, default=92)
    ap.add_argument("--coeurs", default="0-1")
    ap.add_argument("--zones", type=lambda s: [int(x) for x in s.split(",")], default=list(BOSS))
    ap.add_argument("--diff", type=lambda s: [int(x) for x in s.split(",")], default=[0, 3])
    a = ap.parse_args()
    fautes = 0
    with Partie(a.gdi, a.nom, a.ecran, a.coeurs) as p:
        p.images(60)
        p.accelerer()
        visite.demarrer(p)
        for z in a.zones:
            for d in a.diff:
                try:
                    visite.visiter(p, z, d)
                    p.lua(f"for i = 0, 127 do flycast.memory.write8({DRAPEAUX + 0x80 * d} + i, 0) end")
                    n, etats = combat(p, z, d)
                    p.images(300)                            # la suite de la victoire ne plante pas
                    print(NOMS[z], DIFFS[d], n, "images, états", etats, flush=True)
                    p.photo(f"{z}-{d}")
                except Panne as e:
                    fautes += 1
                    print("PANNE", NOMS[z], DIFFS[d], e, flush=True)
                    if p.p.poll() is not None or p.x.poll() is not None:
                        sys.exit(1)
                    p.photo(f"{z}-{d}-panne")
    sys.exit(bool(fautes))


if __name__ == "__main__":
    main()
