"""Phase 367 (docs/dc/565) : Gal Gryphon à deux consoles en ligne.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/gryphon367.py IMAGE.gdi NOM [--cas ensemble|tard|part|eteint|rejoint|revient|meurt|seul] [--atp 1300]

Même banc que gol365.py, et la scène « meurt » de barba366.py. Chaque console frappe un pied du boss quand il est au sol, et note image par
image ses actions : phase, et entrée suivante du script (phase, durée)."""
import pathlib
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import barba366 as B  # noqa: E402
import gol365 as G  # noqa: E402
import piege  # noqa: E402
from pilote import BOUTONS, Panne  # noqa: E402

D, enligne = G.D, G.enligne
D.objet = B.objet                                                # pas le pistolet de barba366.py
G.ARENE, G.VARIANTE, G.DRAPEAU = 12, 6, 0x52
G.INTRO, G.MORT, G.HORS = 4, 5, (0, 4, 5, 0x21, 0x22)            # 0x21 : entre deux actions
SCRIPT, ALTITUDE = 0x688, 0x4F4                                  # Gry (ext/enemy168/include/gryphon.h)


def images(p, n, frappe=True, vulnerable=False):
    j, a = enligne.moi(p), 1 << BOUTONS["A"]
    r = p.lua(f"""local m = flycast.memory
      local function f32(a) return string.unpack('<f', string.pack('<I4', m.read32(a) & 0xFFFFFFFF)) end
      local function s16(a) return string.unpack('<i2', string.pack('<I2', m.read16(a) & 0xFFFF)) end
      local function w32f(a, x) m.write32(a, string.unpack('<I4', string.pack('<f', x))) end
      GOL = GOL or {{ t = 0, vu = {{}} }}
      local out = {{}}
      return function(k)
        GOL.t = GOL.t + 1
        local id, o = nil, nil
        for i = 0, math.min(m.read32({D.NB_ENTITES}), 396) - 1 do
          local q = m.read32({D.ENTITES} + 4 * i)
          if q >= 0x8C010000 and q < 0x8D000000 and q % 4 == 0 then
            local x = m.read16(q + {D.ID})
            if x >= 0x1000 and x < 0x4000 and (not id or x < id) then id, o = x, q end
          end
        end
        if o then
          local ph, s, rang = m.read16(o + {G.PHASE}), m.read32(o + {SCRIPT}), 0
          if s >= 0x8C010000 and s < 0x8D000000 then rang = m.read16(s) + 64 * (m.read16(s + 4) & 0x3FF) end
          if GOL.vu[0] ~= rang * 256 + ph then
            GOL.vu[0] = rang * 256 + ph
            out[#out + 1] = string.format("%d 0 %d %d %d %.1f %.1f", GOL.t, rang, ph, math.max(0, s16(o + {D.PV})), f32(o + {D.POS}), f32(o + {D.POS + 8}))
          end
        else GOL.vu[0] = nil end
        if m.read32({j + D.DRAPEAUX}) & {D.MORT} == 0 then
          m.write16({j + D.PV}, {1 if vulnerable else f"m.read16({j + G.PV_MAX})"}) m.write16({j + D.EDK}, 100) m.write16({j + D.EDK_BONUS}, 100)
        elseif {str(vulnerable).lower()} then return true, table.concat(out, ";") end
        if {str(frappe).lower()} and o and m.read32(o + {ALTITUDE}) == 0 then
          local x, z, pres = nil, nil, 1e9
          local sp = m.read32(o + {D.SPHERES})
          for i = 1, 4 do                                        -- les quatre pieds ; le plus près du milieu de l'arène
            local w = sp + 0x2C * i + 0x1C
            local u, v = f32(w), f32(w + 8)
            if u * u + v * v < pres then x, z, pres = u, v + 14, u * u + v * v end
          end
          if x and x * x + z * z < 340 ^ 2 then
            m.write16({j + D.SALLE_J}, m.read16(o + {D.SALLE})) m.write16({j + D.SALLE}, m.read16(o + {D.SALLE}))
            if (x - f32({j + D.POS})) ^ 2 + (z - f32({j + D.POS + 8})) ^ 2 > 36 then
              for _, b in ipairs({{{j + D.POS}, {j + D.AVANT}}}) do w32f(b, x) w32f(b + 8, z) end
            end
            m.write32({j + D.ANGLE}, 0x8000)
            if k % 24 == 0 then flycast.input.pressButtons(1, {a}) elseif k % 24 == 6 then flycast.input.releaseButtons(1, {a}) end
          end
        end
        if k >= {n} then flycast.input.releaseButtons(1, {a}) return true, table.concat(out, ";") end
        return false
      end""", 60 + n // 10)
    if piege.lu(p):
        raise Panne(f"exception : {piege.lu(p)}")
    return [tuple(float(x) if "." in x else int(x) for x in q.replace(",", ".").split()) for q in filter(None, r.split(";"))]


def dragons(p):
    v = D.releve(p)["vivants"]
    if not v:
        return {}
    o = v[min(v)]["o"]
    return {0: (struct.unpack("<H", p.lire(o + G.PHASE, 2))[0], struct.unpack("<h", p.lire(o + D.PV, 2))[0], p.r32(o + ALTITUDE))}


B.images, G.dragons = images, dragons
B.MOURANT = [9000, True]                                         # il vole souvent : B se bat au contact jusqu'à sa mort
G.mi_combat = lambda sa: any(y[4] and y[4] < 0.55 * sa[0][4] for y in sa)

if __name__ == "__main__":
    if "meurt" in sys.argv:
        prep = D.preparer

        def preparer(p, *a, **k):
            prep(p, *a, **k)
            if p.d.name.endswith("-a"):
                B.SCENE["demande"] = p
        D.preparer = preparer
    sys.exit(G.main())
