"""Phase 420 (docs/dc/530-armes-gc.md) : gestes des armes du GC, un monstre tenu devant le joueur.

  python3 -I tests/jeu/armes420.py IMAGE.gdi NOM [--ecran 154] [--coeurs 8-9] [--armes 0508,0e04] (codes DC) [--boutons A,X,S]

Pour chaque arme : Forêt 1, un monstre tenu à --distance devant le joueur, une attaque par bouton. Relevés : type d'attaque,
pertes de PV (monstre, image, dégâts), PV du joueur, tas au plus bas ; un film par attaque."""
import argparse
import json
import pathlib
import struct
import subprocess
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import banc_gc_dc as B  # noqa: E402
import campagne as C  # noqa: E402
import scenes  # noqa: E402
from pilote import BOUTONS, Panne, Partie  # noqa: E402
import pilote  # noqa: E402
import tour390  # noqa: E402
from tour390 import LUA_TAS  # noqa: E402

ARMES = {"0508": ("MAHU", "FOnewm"), "050e": ("HITOGATA", "FOnewm"), "050f": ("DANCING HITOGATA", "FOnewm"),
         "0510": ("RAINBOW BATON", "FOmarl"), "0511": ("TALIS", "FOmarl"), "0512": ("GUARDIANNA", "FOmarl"),
         "0518": ("RAPPY'S FAN", "HUnewearl"), "0519": ("GAL WIND", "HUnewearl"), "051a": ("AMORE ROSE", "FOmarl"),
         "0708": ("RED SCORPIO", "RAmar"), "0709": ("GUILTY LIGHT", "RAmar"), "070b": ("PHOTON LAUNCHER", "RAmar"),
         "070c": ("NUG2000-BAZOOKA", "RAcast"), "070d": ("GI GUE BAZOOKA", "RAcast"), "0212": ("DARK FLOW", "HUmar"),
         "0908": ("DARK METEOR", "RAmar"), "030d": ("G-ASSASSIN'S SABERS", "HUmar"), "030b": ("SANGE & YASHA", "HUmar"),
         "0e03": ("PARTISAN of LIGHTNING", "HUmar"), "0e04": ("DEMOLITION COMET", "HUmar"), "0d03": ("RIKA'S CLAW", "HUnewearl"),
         "0d04": ("NEI'S CLAW", "HUnewearl"), "0d05": ("MORNING GLORY", "FOmarl"), "8a00": ("LAUNCHER S", "RAmar"), "0513": ("carte de section", "FOmarl")}
TYPE = 0x754


def monstres(p, j):
    """Pose le joueur sur les objets de l'étage, l'un après l'autre, jusqu'aux vrais ennemis (les oiseaux n'ont pas leur numéro)."""
    vus = set()
    for _q, _v, x, y, z in scenes.entites(p):
        cle = (round(x / 80), round(z / 80))
        if cle in vus or not -1e5 < x < 1e5:
            continue
        vus.add(cle)
        B.dc_ecrire(p, j + B.DC["pos"], struct.pack("<3f", x, y + 2, z))
        p.images(60)
        m = [x for x in B.dc_monstres(p, j) if 0x1000 <= x[1]["id"] < 0x2000 and x[1]["pv"] == x[1]["pvmax"]]
        if m:
            p.images(120)
            return m
    return []


def filmer(ecran, f):
    q = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "x11grab", "-draw_mouse", "0", "-framerate", "30", "-video_size", "640x480", "-i", ecran,
                          "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", str(f)], stdin=subprocess.PIPE)
    time.sleep(0.7)
    return q


def tenir(p, j, c, distance, bouton, images, appui=True, pv=None, profil=True, lent=False, autres=()):
    """Tient monstre et joueur face à face pendant tant d'images ; rend (type d'attaque vu, pertes de PV)."""
    a = 1 << BOUTONS["X" if bouton == "S" else bouton]              # S : l'attaque forte, changée en spéciale
    special = f"if m.read16({j + TYPE}) == 1 then m.write16({j + TYPE}, 2) end" if bouton == "S" and appui else ""
    vie = f"m.write16({j + 0x330}, {pv})" if pv else ""
    return p.lua(f"""local m, vus, typ = flycast.memory, {{}}, 0
      PV420 = PV420 or {{}}
      local function f32(a) return string.unpack('<f', string.pack('<I4', m.read32(a) & 0xFFFFFFFF)) end
      local function w32f(a, x) m.write32(a, string.unpack('<I4', string.pack('<f', x))) end
      return function(k)
        if k == 1 then {vie} {'flycast.input.pressButtons(1, %d)' % a if appui else ''} end
        if k == 5 then flycast.input.releaseButtons(1, {a}) end
        for i, o in ipairs({{{','.join(map(str, [c, *autres]))}}}) do
          local pv = m.read16(o + 0x330)
          local avant = PV420[o]
          if avant and pv < avant then vus[#vus + 1] = i .. ":" .. k .. ":" .. (avant - pv) end
          if pv < 900 then pv = 1500; m.write16(o + 0x198, 1500); m.write16(o + 0x330, 1500) end
          PV420[o] = pv
        end
        m.write32({j + B.DC['angle']}, {0xC000 if profil else 0x8000})
        local x, y, z = f32({c + B.DC['pos']}) + {distance if profil else 0}, f32({c + B.DC['pos'] + 4}), f32({c + B.DC['pos'] + 8}) + {0 if profil else distance}
        if (f32({j + B.DC['pos']}) - x) ^ 2 + (f32({j + B.DC['pos'] + 8}) - z) ^ 2 > 64 then
          w32f({j + B.DC['pos']}, x); w32f({j + B.DC['pos'] + 4}, y); w32f({j + B.DC['pos'] + 8}, z)
        end
        {'os.execute("sleep 0.03")' if lent else ''}
        {special}
        local t = m.read16({j + TYPE}); if t < 9 and t > typ then typ = t end
        if k >= {images} then return true, typ .. " " .. table.concat(vus, ",") end
        return false
      end""", 120)


def seul(p, j, bouton, images, angle, pv, lent=True):
    """Sans monstre, au point de départ : tourné vers angle, une attaque."""
    a, forte = 1 << BOUTONS["X" if bouton == "S" else bouton or "A"], bouton == "S"
    p.lua(f"""local m = flycast.memory
      return function(k)
        if k == 1 then m.write16({j + 0x330}, {pv}); {f'flycast.input.pressButtons(1, {a})' if bouton else ''} end
        if k == 5 then flycast.input.releaseButtons(1, {a}) end
        {f'if m.read16({j + TYPE}) == 1 then m.write16({j + TYPE}, 2) end' if forte else ''}
        m.write32({j + B.DC['angle']}, {angle})
        {'os.execute("sleep 0.03")' if lent else ''}
        return k >= {images}
      end""", 120)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--ecran", type=int, default=154)
    ap.add_argument("--coeurs", default="8-9")
    ap.add_argument("--armes", default=",".join(ARMES))
    ap.add_argument("--boutons", default="A,X,S")
    ap.add_argument("--distance", type=float, default=60)
    ap.add_argument("--images", type=int, default=170)
    ap.add_argument("--seul", type=int, metavar="ATTENTE", help="sans monstre, de profil, après tant d'images (poupées : 900)")
    ap.add_argument("--profil", action="store_true")
    ap.add_argument("--pv", type=int, default=1000)
    ap.add_argument("--sonde", action="store_true", help="pic du TA pendant chaque attaque (sonde de la phase 316)")
    o = ap.parse_args()
    res, sonde = {}, None
    if o.sonde:
        pilote.CFG = pilote.CFG.replace("[config]\n", "[config]\nDreamcast.RamMod32MB = yes\n")
    with Partie(o.gdi, o.nom, o.ecran, o.coeurs) as p:
        C.demarrer(p)
        for code in o.armes.split(","):
            nom, classe = ARMES[code]
            r = res[code] = {"nom": nom}
            try:
                p.accelerer()
                f = C.fiche(p)
                C.classe(f, classe)
                C.niveau_exp(p, f, 200)
                C.niveau(f, 200, atp=1300, ata=1900, hp=1500, dfp=500, mst=1500)
                C.objets(f, [(bytes([0]) + bytes.fromhex(code) + bytes([0, 8]), b"", True), bytes.fromhex("030000000005")])
                C.poser_fiche(p, f)
                if o.seul is not None:
                    C.aller(p, 1, 0, (0, 2))
                    j = p.r32(C.JOUEUR)
                    p.images(200 + o.seul)
                    p.accelerer(False)
                    for b in o.boutons.split(","):
                        seul(p, j, "", 60, 0xC000 if o.profil else 0x8000, o.pv, False)
                        film = filmer(p.ecran, p.d / f"{code}-{b}.mkv")
                        seul(p, j, b, 110, 0xC000 if o.profil else 0x8000, o.pv)
                        film.communicate(b"q", timeout=30)
                    print(code, nom, "filmée", flush=True)
                    continue
                for _ in range(4):
                    C.aller(p, 1, 0, (0, 2))
                    p.images(120)
                    j = p.r32(C.JOUEUR)
                    m = monstres(p, j)
                    if m:
                        break
                if not m:
                    raise Panne("aucun monstre")
                x, _y, z = struct.unpack("<3f", p.lire(j + B.DC["pos"], 12))    # le plus proche : les vagues suivantes attendent ailleurs
                m.sort(key=lambda o: (o[1]["pos"][0] - x) ** 2 + (o[1]["pos"][2] - z) ** 2)
                print("  monstres", [(o[1]["id"], o[1]["pos"], o[1].get("phase")) for o in m], flush=True)
                c, g = m[0][0], [o[0] for o in m[1:]]
                p.accelerer(False)
                tenir(p, j, c, o.distance, "A", 240, appui=False, profil=False, autres=g)
                p.photo(f"{code}-repos")
                r["tas"] = [p.lua(LUA_TAS)]
                nb = p.r32(c + 0xE0)
                print("  cible", hex(c), "PV", C.s16(p, c + 0x330), C.s16(p, c + 0x198), "lieu", struct.unpack("<3f", p.lire(c + B.DC["pos"], 12)),
                      "sphères", [struct.unpack("<11f", p.lire(p.r32(c + 0xDC) + 0x2C * k, 0x2C))[3:10] for k in range(min(nb, 4))], flush=True)
                if o.sonde and not sonde:
                    sonde = tour390.dc_sonde(p, pilote)
                    print("  sonde :", sonde, flush=True)
                for b in o.boutons.split(","):
                    tenir(p, j, c, o.distance, b, 100, appui=False, autres=g)
                    film = filmer(p.ecran, p.d / f"{code}-{b}.mkv")
                    if o.sonde:
                        tour390.dc_emit(p)
                        p.w32(tour390.SONDE + 0xC, 1)
                    typ, _, vus = tenir(p, j, c, o.distance, b, o.images, pv=o.pv, lent=True, autres=g).partition(" ")
                    film.communicate(b"q", timeout=30)
                    r[b] = dict(type=int(typ), coups=vus.split(",") if vus else [], pv=C.s16(p, j + 0x330))
                    if o.sonde:
                        r[b]["ta"] = tour390.dc_ta(p)["ta"]
                    r["tas"].append(p.lua(LUA_TAS))
                    tenir(p, j, c, o.distance, "A", 90, appui=False, profil=False, autres=g)
            except Panne as e:
                r["panne"] = str(e)
                if p.p.poll() is not None:
                    print(json.dumps(r, ensure_ascii=False), flush=True)
                    break
                p.photo(f"{code}-panne")
            print(code, json.dumps(r, ensure_ascii=False), flush=True)
    (p.d / "armes.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    sys.exit(any("panne" in r for r in res.values()))


if __name__ == "__main__":
    main()
