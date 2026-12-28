"""Phase 366 (docs/dc/564) : Barba Ray à deux consoles en ligne.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/barba366.py IMAGE.gdi NOM [--cas ensemble|tard|part|eteint|rejoint|meurt|seul] [--atp 1300]

Même banc que gol365.py. Chaque console tire au pistolet depuis le radeau sur la partie du boss la plus proche, et note image par image ses
actions (rang du script, phase) et la sortie de chaque écrevisse (identifiant). meurt : B cesse d'être soigné, le boss le tue, A le ranime
(6x33) ; à sa seconde mort, B rentre en ville, puis revient dans l'arène."""
import pathlib
import struct
import sys
import threading

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import appel_local as L  # noqa: E402
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import gol365 as G  # noqa: E402
import piege  # noqa: E402
import visite  # noqa: E402
from pilote import BOUTONS, Panne  # noqa: E402

G.ARENE, G.VARIANTE, G.DRAPEAU, G.SECONDE = 14, 7, 0x4C, 8
G.INTRO, G.MORT, G.HORS = 1, 0x1C, (0, 1, 0x1C, 0x1D)
PHASE, RANG, CORPS, CARAPACE, NOM = 0x30A, 0x3E0, 0xA90, 0xA94, b"TBoss7DeRolLeC"      # Barba (ext/enemy173/include/barba.h)
ECREVISSE = 100                                                  # « phase » notée quand une écrevisse sort
ENVOI = 0x8C036BEC                                               # send_subcommand : réseau et console locale
objet = D.objet
D.objet = lambda code, *a, **k: objet("000600" if code == "000100" else code, *a, **k)        # pistolet
MOURANT = [3000, False]                                          # cas « meurt » : images au plus, B frappe-t-il encore ?
SCENE = {}                                                       # cas « meurt » : où en est B


def images(p, n, frappe=True, vulnerable=False):
    j, a = enligne.moi(p), 1 << BOUTONS["A"]
    r = p.lua(f"""local m = flycast.memory
      local function f32(a) return string.unpack('<f', string.pack('<I4', m.read32(a) & 0xFFFFFFFF)) end
      local function s32(a) return string.unpack('<i4', string.pack('<I4', m.read32(a) & 0xFFFFFFFF)) end
      local function w32f(a, x) m.write32(a, string.unpack('<I4', string.pack('<f', x))) end
      local function born(x) return math.max(-55, math.min(55, x)) end
      GOL = GOL or {{ t = 0, vu = {{}} }}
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
        local cible, pres = nil, 1e9
        for id, o in pairs(la) do
          local i, s = id - base, 1
          if i == 0 then s = m.read32(o + {RANG}) * 256 + m.read16(o + {PHASE}) end
          if (i == 0 or i > 10) and GOL.vu[id] ~= s then
            GOL.vu[id] = s
            local b = la[base]
            out[#out + 1] = string.format("%d %d %d %d %d %.1f %.1f", GOL.t, i, i == 0 and m.read32(b + {RANG}) or 0, i == 0 and s % 256 or {ECREVISSE},
              math.max(0, s32(b + {CORPS})) + s32(b + {CARAPACE}), f32(o + {D.POS}), f32(o + {D.POS + 8}))
          end
          local sp = m.read32(o + {D.SPHERES})
          if sp >= 0x8C010000 and sp < 0x8D000000 and m.read32(sp + 0x18) & 0x4000001 == 1 and f32(o + {D.POS + 4}) > -20 then
            local x, z = f32(o + {D.POS}), f32(o + {D.POS + 8})
            local d = (x - born(x)) ^ 2 + (z - born(z)) ^ 2
            if d < pres then cible, pres = o, d end
          end
        end
        for id in pairs(GOL.vu) do if not la[id] then GOL.vu[id] = nil end end
        if m.read32({j + D.DRAPEAUX}) & {D.MORT} == 0 then
          m.write16({j + D.PV}, {1 if vulnerable else f"m.read16({j + G.PV_MAX})"}) m.write16({j + D.EDK}, 100) m.write16({j + D.EDK_BONUS}, 100)
          if {str(vulnerable).lower()} then GOL.mort = nil end
        elseif {str(vulnerable).lower()} then return true, table.concat(out, ";") end
        if {str(frappe).lower()} and cible and pres < 250 ^ 2 then
          local x, z = f32(cible + {D.POS}), f32(cible + {D.POS + 8})
          local px, pz = born(x), born(z)
          if (px - x) ^ 2 + (pz - z) ^ 2 < 400 then pz = pz > 0 and pz - 25 or pz + 25 end
          m.write16({j + D.SALLE_J}, m.read16(cible + {D.SALLE})) m.write16({j + D.SALLE}, m.read16(cible + {D.SALLE}))
          if (px - f32({j + D.POS})) ^ 2 + (pz - f32({j + D.POS + 8})) ^ 2 > 400 then
            for _, b in ipairs({{{j + D.POS}, {j + D.AVANT}}}) do w32f(b, px) w32f(b + 8, pz) end
          end
          m.write32({j + D.ANGLE}, math.floor(math.atan(x - f32({j + D.POS}), z - f32({j + D.POS + 8})) * 65536 / 6.2831853) & 0xFFFF)
          if k % 24 == 0 then flycast.input.pressButtons(1, {a}) elseif k % 24 == 6 then flycast.input.releaseButtons(1, {a}) end
        end
        if k >= {n} then flycast.input.releaseButtons(1, {a}) return true, table.concat(out, ";") end
        return false
      end""", 60 + n // 10)
    if piege.lu(p):
        raise Panne(f"exception : {piege.lu(p)}")
    return [tuple(float(x) if "." in x else int(x) for x in q.replace(",", ".").split()) for q in filter(None, r.split(";"))]


def mort(p):
    return bool(p.r32(enligne.moi(p) + D.DRAPEAUX) & D.MORT)


def tranche(p, n, frappe=True):
    """300 images de combat ; dans le cas « meurt », les étapes de B se jouent à la place des siennes."""
    s, n0 = SCENE, n
    if not s or s["tour"][p is s.get("b")] < 0:
        return images(p, n, frappe)
    est_b = p is s["b"]
    s["tour"][est_b] += 1
    if not est_b:
        if s["etat"] == "à ranimer":                             # A, encore debout : un Reverser sur B
            j = s["ids"]
            p.lua("local m = flycast.memory return function(k) " + " ".join(f"m.write32({s['tampon'] + 4 * i}, {w})" for i, w in enumerate(struct.unpack("<2I", struct.pack("<BB3H", 0x33, 2, j[0], j[1], 0)))) + " return true end", 30)
            L.appeler(p, ENVOI, s["tampon"])
            s["etat"] = "ranimé ?"
        out = images(p, n, frappe)
        while s["fin"] < s["tour"][0] and s["fil"].is_alive():  # B n'a pas fini sa scène : A note toujours les actions
            out += images(p, 30, frappe)
        return out
    s["fil"] = threading.current_thread()
    try:
        return scene_b(p, s) + images(p, n0, frappe)
    finally:
        s["fin"] += 1


def scene_b(p, s):
    out = []
    if s["etat"] in ("debout", "debout, ranimé") and s["tour"][1] >= (3 if s["etat"] == "debout" else s["suite"]):
        q = images(p, *MOURANT, True)                            # plus de soins : le boss le tue
        out += q
        if not mort(p):
            raise Panne(f"B n'est pas mort en {MOURANT[0]} images")
        print("   B mort,", s["etat"], flush=True)
        p.photo("mort-1" if s["etat"] == "debout" else "mort-2")
        out += images(p, 150, False)
        s["etat"] = "à ranimer" if s["etat"] == "debout" else "ville"
    elif s["etat"] == "ranimé ?":
        for _ in range(8):
            out += images(p, 60, False)
            if not mort(p):
                s["etat"], s["suite"] = "debout, ranimé", s["tour"][1] + 4
                print("   B ranimé par A", flush=True)
                p.photo("ranime")
                break
        else:
            raise Panne("B pas ranimé")
    elif s["etat"] == "ville":
        for k in range(40):                                      # « retourner en ville » : le menu du jeu
            if p.r32(visite.ETAGE) == 0:
                break
            p.bouton("UP", apres=10)                           # « Do you wish to return to Pioneer 2? » : NO est choisi d'abord
            p.bouton("A", apres=40)
        enligne.attendre(p, lambda: p.r32(visite.ETAGE) == 0 and enligne.moi(p) and not mort(p), "B en ville", 100)
        print("   B en ville", flush=True)
        p.images(300)
        p.photo("ville")
        enligne.aller(p, G.ARENE, 0)
        s["etat"], s["retour"] = "revenu", True
        print("   B revenu dans l'arène", flush=True)
    return out


def boss(p):
    v = D.releve(p)["vivants"]
    if not v:
        return {}
    b = min(v)
    o = v[b]["o"]
    c, k = struct.unpack("<2i", p.lire(o + CORPS, 8))
    m = p.lire(o + PHASE, 2)
    return {0: (struct.unpack("<H", m)[0], c, k), **({"e": sorted(i - b for i in v if i - b > 10)} if any(i - b > 10 for i in v) else {})}


G.tranche, G.dragons = tranche, boss
_juger, _rejoindre = G.juger, G.multi.rejoindre


def rangs(p):
    """{étage: (premier identifiant, enfants de la première fiche)}, lus dans le jeu."""
    base, comptes = p.r32(D.ENNEMIS), struct.unpack("<18I", p.lire(D.FICHES, 72))
    r, k = {}, 0
    for e, n in enumerate(comptes):
        if n:
            x = struct.unpack("<8H", p.lire(base + 0x48 * k, 16))
            r[e] = (hex(x[5]), x[3])
        k += n
    return r


def rejoindre(p):
    _rejoindre(p)
    print("RANGS", rangs(p), flush=True)
    if SCENE.get("demande"):
        a = SCENE["demande"]
        SCENE.update(a=a, b=p, ids=(a.r32(enligne.EMPLACEMENT), p.r32(enligne.EMPLACEMENT)),
                     tampon=L.DONNEES + 0x40, etat="debout", tour={False: 0, True: 0}, fin=0, fil=threading.current_thread())
        L.installer(a)


def juger(cas, r, sa, sb):
    if cas == "meurt":                                           # l'arène est vide pour B pendant la ville : la fin commune, et le début jusqu'à la première mort
        cas = "tard"
        x = [i for i in range(1, len(sb)) if sb[i][3] == G.INTRO]      # sa seconde démo d'entrée
        if not x:
            return 0, "B n'est jamais revenu", 0, None, []
        u, v = ([y for y in s if y[1] == 0 and y[3] not in G.HORS] for s in (sa, sb[:x[-1]]))
        essais = [G.comparer(u[:len(v) + k], v) for k in (0, 1, 2, 3, -1, -2) if len(v) + k > 0]     # A peut avoir vu quelques actions brèves de plus, ou de moins
        r["avant_ville"] = y = next((y for y in essais if y[1] is None), essais[0])
        print("avant la ville", y)
        if y[1]:
            return y
        sb = sb[x[-1]:]
    return _juger(cas, r, sa, sb)


G.juger, G.multi.rejoindre = juger, rejoindre

if __name__ == "__main__":
    if "meurt" in sys.argv:
        prep = D.preparer

        def preparer(p, *a, **k):
            prep(p, *a, **k)
            if p.d.name.endswith("-a"):
                SCENE["demande"] = p
        D.preparer = preparer
    sys.exit(G.main())
