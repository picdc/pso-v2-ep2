"""Phase 368 (docs/dc/566) : Olga Flow, ses deux formes, à deux consoles en ligne.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/olga368.py IMAGE.gdi NOM [--cas ensemble|tard|part|eteint|rejoint|revient|deux|meurt|seul]
                                                       [--atp 1300] [--forme 1|2]

Même banc que gol365.py, et la scène « meurt » de barba366.py. Chaque console tire au pistolet sur la forme présente ; dans la salle 2, les
deux joueurs vont sur l'âme. Notés : les états du contrôleur (0x300 + état, identifiant 1 sauf l'état 0) et les actions des formes (0x100 ou
0x200 + phase ; « rang » : le tirage envoyé avec l'action). --forme : dans quelle forme le départ, l'arrivée ou l'extinction a lieu (2)."""
import pathlib
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import barba366 as B  # noqa: E402
import gol365 as G  # noqa: E402
import piege  # noqa: E402
from pilote import BOUTONS, Panne  # noqa: E402

D, enligne = G.D, G.enligne                                      # le pistolet de barba366.py : la forme 1 vole
ETAT, HASARD = 0x3DC, {1: 1136, 2: 1168}                         # OlgaPlot ; rnd de Olga1 et Olga2 (ext/enemy193*/include)
G.ARENE, G.VARIANTE, G.DRAPEAU = 13, 18, 0x57
G.INTRO, G.MORT = 0x300, 0x300 + 7                             # état 0 : une arrivée ; qui entre en plein combat ne voit pas la démo
# pas des actions : les états, les attentes et la phase finale, que chaque console date à sa façon
G.HORS = tuple(range(0x300, 0x310)) + (0x100, 0x101, 0x127, 0x128) + (0x200, 0x21B, 0x21C, 0x222, 0x223)
FORME = [2]


def images(p, n, frappe=True, vulnerable=False):
    j, a = enligne.moi(p), 1 << BOUTONS["A"]
    r = p.lua(f"""local m = flycast.memory
      local function f32(a) return string.unpack('<f', string.pack('<I4', m.read32(a) & 0xFFFFFFFF)) end
      local function s16(a) return string.unpack('<i2', string.pack('<I2', m.read16(a) & 0xFFFF)) end
      local function w32f(a, x) m.write32(a, string.unpack('<I4', string.pack('<f', x))) end
      GOL = GOL or {{ t = 0, vu = {{}}, pv = 60000 }}
      local out = {{}}
      return function(k)
        GOL.t = GOL.t + 1
        local base, la = nil, {{}}
        for i = 0, math.min(m.read32({D.NB_ENTITES}), 396) - 1 do
          local o = m.read32({D.ENTITES} + 4 * i)
          if o >= 0x8C010000 and o < 0x8D000000 and o % 4 == 0 then
            local id = m.read16(o + {D.ID})
            if id >= 0x1000 and id < 0x4000 then la[id] = o if not base or id < base then base = id end end
          end
        end
        local o, forme, etat = nil, 0, -1
        if base then
          etat = m.read32(la[base] + {ETAT})
          if la[base + 0x200] then o, forme = la[base + 0x200], 1 elseif la[base + 0x1FF] then o, forme = la[base + 0x1FF], 2 end
          if GOL.o ~= la[base] and etat > 0 then              -- contrôleur neuf : une arrivée, même si l'état 0 est déjà passé
            out[#out + 1] = string.format("%d 0 0 {G.INTRO} 60000 0.0 0.0", GOL.t)
          end
          GOL.o = la[base]
          if GOL.etat ~= etat then
            GOL.etat = etat
            if etat < 2 then GOL.pv = 60000 end
            out[#out + 1] = string.format("%d %d 0 %d %d 0.0 0.0", GOL.t, etat == 0 and 0 or 1, 0x300 + etat, GOL.pv)
          end
        else GOL.etat = nil GOL.o = nil end
        if o then
          local ph = m.read16(o + 0x30A)
          local rang = m.read32(o + (forme == 1 and {HASARD[1]} or {HASARD[2]})) & (forme == 1 and 127 or 7)
          GOL.pv = math.max(0, s16(o + {D.PV})) + (forme == 1 and 30000 or 0)
          local c = forme * 256 + ph
          if GOL.vu[0] ~= c * 256 + rang then
            GOL.vu[0] = c * 256 + rang
            out[#out + 1] = string.format("%d 0 %d %d %d %.1f %.1f", GOL.t, rang, c, GOL.pv, f32(o + {D.POS}), f32(o + {D.POS + 8}))
          end
        else GOL.vu[0] = nil end
        local vivant = m.read32({j + D.DRAPEAUX}) & {D.MORT} == 0
        if vivant then
          m.write16({j + D.PV}, {1 if vulnerable else f"m.read16({j + G.PV_MAX})"}) m.write16({j + D.EDK}, 100) m.write16({j + D.EDK_BONUS}, 100)
          if {str(vulnerable).lower()} then GOL.mort = nil end
        elseif {str(vulnerable).lower()} then return true, table.concat(out, ";") end
        local px, pz, tx, tz
        if etat == 4 and vivant then                            -- l'âme passe au même rayon : attendre sur son cercle
          local s = m.read32(la[base] + 0x3E8) * 54 + 0x6000
          px, pz = -10000 + math.sin(s * 6.2831853 / 65536) * 230, math.cos(s * 6.2831853 / 65536) * 230
        elseif o and {str(frappe).lower()} and vivant then
          local sp, best = m.read32(o + {D.SPHERES}), nil
          if sp >= 0x8C010000 and sp < 0x8D000000 then
            for i = 0, (forme == 1 and 6 or 2) do
              local w = sp + 0x2C * i
              if m.read32(w + 0x18) & 1 == 1 or not best then best = best or w end
            end
            tx, tz = f32(best + 0x1C), f32(best + 0x24)
            local cx = forme == 1 and 0 or -10000
            local dx, dz = cx - tx, 0 - tz
            local d = math.sqrt(dx * dx + dz * dz)
            if d < 1 then dx, dz, d = 0, 1, 1 end
            px, pz = tx + dx / d * 60, tz + dz / d * 60         -- à 60 de la forme, du côté du centre
          end
        end
        if px then
          if o then m.write16({j + D.SALLE_J}, m.read16(o + {D.SALLE})) m.write16({j + D.SALLE}, m.read16(o + {D.SALLE})) end
          if (px - f32({j + D.POS})) ^ 2 + (pz - f32({j + D.POS + 8})) ^ 2 > 900 or etat == 4 then
            for _, b in ipairs({{{j + D.POS}, {j + D.AVANT}}}) do w32f(b, px) w32f(b + 8, pz) end
          end
          if tx then
            m.write32({j + D.ANGLE}, math.floor(math.atan(tx - f32({j + D.POS}), tz - f32({j + D.POS + 8})) * 65536 / 6.2831853) & 0xFFFF)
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
    """{0: (état, 0, 0), forme: (phase, pv, pv max)}"""
    v = D.releve(p)["vivants"]
    if not v:
        return {}
    b = min(v)
    r = {0: (p.r32(v[b]["o"] + ETAT), 0, 0)}
    for f, k in ((1, 0x200), (2, 0x1FF)):
        if b + k in v:
            o = v[b + k]["o"]
            r[f] = (struct.unpack("<H", p.lire(o + 0x30A, 2))[0], *struct.unpack("<h", p.lire(o + D.PV, 2)), *struct.unpack("<h", p.lire(o + G.PV_MAX, 2)))
    return r


def mi_combat(sa):
    """La forme choisie a perdu un dixième de ses points."""
    b = 0x100 * FORME[0]
    y = [x[4] for x in sa if b <= x[3] < b + 0x100]
    socle = 30000 if FORME[0] == 1 else 0
    return bool(y) and y[-1] - socle < 0.9 * (y[0] - socle)


B.images, G.dragons, G.mi_combat = images, dragons, mi_combat
B.MOURANT = [9000, True]
_ecart = G.ecart_pv
G.ecart_pv = lambda a, b: _ecart(*({k: x for k, x in y.items() if k} for y in (a, b)))   # l'état change à quelques images près
_juger = G.juger


def juger(cas, r, sa, sb):
    """Deux actions peuvent manquer d'un côté : celle que la mort d'une forme coupe aussitôt (l'autre console l'a vue morte avant), et celle que
    le chef redit à qui vient d'arriver, si elle finit après la suivante. On essaie avec, puis sans."""
    def garde(s, n):
        fin = [x[0] for x in s if x[3] in (0x128, 0x223)]
        return [x for x in s if x[3] in G.HORS or not any(0 <= f - x[0] < n for f in fin)]
    if cas in ("part", "eteint"):
        sb = sb[:r["avant"][1]]
        r = dict(r, avant=[0, len(sb)])
    neuf = {"revient": 0}.get(cas, 1)
    premier = None
    for redite in (False, True):
        for u, v in ((0, 0), (40, 0), (0, 40), (40, 40)):
            s = [garde(sa, u), garde(sb, v)]
            if redite:
                x = s[neuf]
                i = max((k for k, y in enumerate(x) if y[3] == G.INTRO), default=0)
                k = next((k for k in range(i, len(x)) if 0x100 <= x[k][3] < 0x200 and x[k][3] not in G.HORS), None)
                if k is None or cas not in ("tard", "rejoint", "revient", "meurt"):
                    break
                r["redite"] = x[k]
                s[neuf] = x[:k] + x[k + 1:]
            y = _juger(cas, r, *s)
            premier = premier or y
            if y[1] is None and y[0]:
                return y
    return premier


G.juger = juger

if __name__ == "__main__":
    if "--forme" in sys.argv:
        i = sys.argv.index("--forme")
        FORME[0] = int(sys.argv[i + 1])
        del sys.argv[i:i + 2]
    if "meurt" in sys.argv:
        prep = D.preparer

        def preparer(p, *a, **k):
            prep(p, *a, **k)
            if p.d.name.endswith("-a"):
                B.SCENE["demande"] = p
        D.preparer = preparer
    sys.exit(G.main())
