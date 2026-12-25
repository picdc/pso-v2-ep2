"""Phase 426 (docs/dc/536) : q201 « Dream Messenger » hors ligne, jouée jusqu'à la récompense (Flycast).

  python3 -I tests/jeu/reve426.py IMAGE.gdi --sortie DIR [--ecran 156] [--coeurs 8-9] [--tours 200]

Guichet du Labo, enfant et père, Côte de nuit (étage 16), NiGHTS, puis les quatre billes suivies jusqu'à lui. Le joueur est posé près de
la bille la moins avancée ; ses PV sont gardés. Registres du script relevés à chaque pas."""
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
import quete341 as Q  # noqa: E402
import visite  # noqa: E402
from quete390 import EN_QUETE, entites, nom, prendre  # noqa: E402
import tour416 as T416  # noqa: E402
from tour416 import REGISTRES  # noqa: E402

SUIVIS = (1, 2, 3, 4, 5, 6, 44, 45, 110, 117, 180, 181, 182, 183, 208, 209, 210, 230, 243, 253, 254, 255)
# Faits lus dans le script (at_coords_call de l'étage 16) : pour chaque bille, étape -> zone où le joueur doit passer.
ZONES = [
        {0: (-130, 10, 160), 1: (-130, 10, 160), 2: (-196, 4, 262), 3: (-323, 2, 314), 4: (-535, -3, 469), 5: (-567, -5, 568), 6:
     (-612, -2, 402), 7: (-744, 10, 192), 10: (-1097, 2, 78), 11: (-1185, 10, -46), 12: (-1260, 9, 12), 13: (-1350, 26, -100), 20: (-1404,
     10, -157), 21: (-1491, 10, -280), 30: (-1932, 10, -529), 31: (-2040, 10, -506), 32: (-1938, 10, -354), 38: (-2034, 10, -356), 40:
     (-1997, 10, -121), 50: (-1270, 2, 151)},
        {11: (-1064, 10, -29), 12: (-1225, 0, 112), 13: (-1183, 3, 227), 14: (-1270, -1, 151), 15: (-1336, 26, -100), 20: (-1485, 10,
     -404), 30: (-2002, 10, -533), 31: (-1911, 10, -417), 38: (-2054, 10, -356), 40: (-2030, 10, -109), 50: (-1239, 10, -26)},
        {21: (-1625, 10, -339), 30: (-1946, 10, -450), 38: (-2034, 10, -376), 40: (-2012, 10, -72), 50: (-1230, 5, 51), 51: (-1226, -3,
     220)},
        {30: (-1642, 10, -538), 31: (-1707, 10, -634), 32: (-2046, 10, -630), 38: (-2054, 10, -376), 40: (-2058, 10, -138), 50: (-1310,
     -1, 262)}]
# Rendez-vous des billes : (étape de chacune, zone) ; les deux derniers attendent aussi une porte ouverte par les combats.
GROUPES = [((8, 0, 0, 0), (-890, 10, 100)), ((13, 15, 0, 0), (-1343, 10, -80)), ((28, 28, 28, 0), (-1550, 10, -360)),
           ((48, 48, 48, 48), (-2080, 10, -90)), ((58, 58, 58, 58), (-1120, -5, 310))]

# Le point d'un rendez-vous est cerné de rochers jusqu'à ce que sa salle soit vidée : y entrer avant y enferme le joueur.
# Portes : étapes des billes -> salles à vider d'abord (déclencheur de la première vague : événements 91, 111, 131),
# positions lues en mémoire (TObjEvtCollision vivants).
SALLES = {(28, 28, 28): [(-1382, 10, -153)], (48, 48, 48): [(-1675, 10, -606), (-2014, 10, -268)]}
ETIQUETTE = 0x3C4                   # TObjNpcBase.quest_label
INTERRUPTEUR = (-2084, -148)        # TLazerFenceSw de la salle 13


def registres(p):
    v = p.lua(f"""local m, t = flycast.memory, {{}}; local b = m.read32({REGISTRES})
      for i = 0, 255 do t[#t+1] = string.format("%x", m.read32(b + 4*i) & 0xFFFFFFFF) end return table.concat(t, " ")""")
    r = [int(x, 16) for x in v.split()]
    return [x - (1 << 32) if x >> 31 else x for x in r]


def portes(p, etage=16):
    """Interrupteurs posés de l'étage (floor_switch_flags, 0x20 octets par étage)."""
    d = p.lire(0x8C473540 + 0x20 * etage, 0x20)
    return [n for n in range(256) if d[(n + 1) // 8 - (0 if (n + 1) % 8 else 1)] >> ((8 - (n + 1) % 8) % 8) & 1]


def poser(p, x, z, y):
    B.dc_ecrire(p, p.r32(visite.JOUEUR) + B.DC["pos"], struct.pack("<3f", x, y, z))
    p.images(30)
    return math.dist((x, z), struct.unpack("<f4xf", p.lire(p.r32(visite.JOUEUR) + B.DC["pos"], 12))) < 12


def entrer(p, x, z, y):
    """Pose le joueur dans le rayon (30) d'un déclencheur ; le jeu refuse un point pris dans un mur ou une porte : on essaie autour."""
    for r in (0, 12, 24, 40):
        for k in range(8 if r else 1):
            q = (x + r * math.cos(k * math.pi / 4), z + r * math.sin(k * math.pi / 4))
            if poser(p, *q, y):
                return [round(c) for c in q]
    return None


def meseta(p):
    """player_add_meseta : player->stats + 0x20."""
    return p.r32(p.r32(p.r32(visite.JOUEUR) + 0x184) + 0x20)


def vie(p):
    j = p.r32(visite.JOUEUR)
    if j:
        B.dc_ecrire(p, j + B.DC["pv"], p.lire(j + B.DC["pvmax"], 2))


def abattre(p):
    """Monstres présents, abattus par l'outil (PV 0 et bit « mort », comme boss.py) : les vagues ouvrent les portes."""
    vus = [o for o, _f in B.dc_monstres(p, p.r32(visite.JOUEUR)) if p.r32(o + B.DC["pv"]) & 0xFFFF]
    noms = [nom(p, o) for o in vus]
    for o in vus:
        B.dc_ecrire(p, o + B.DC["pv"], struct.pack("<H", 0))
        p.w32(o + 0x34, p.r32(o + 0x34) | 0x800)
    p.images(120)
    return noms


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("--sortie", required=True, type=pathlib.Path)
    ap.add_argument("--ecran", type=int, default=156)
    ap.add_argument("--coeurs", default="8-9")
    ap.add_argument("--tours", type=int, default=200)
    a = ap.parse_args()
    a.sortie.mkdir(parents=True, exist_ok=True)
    res = {}

    def photo(n):
        p.photo("x").replace(a.sortie / f"{n}.png")

    with pilote.Partie(a.gdi, "reve426", a.ecran, a.coeurs) as p:
        try:
            p.images(60)
            p.accelerer()
            B.dc_menu(p, visite, 2)
            p.images(120)
            prendre(p, a.gdi, "event201", photo)
            for _ in range(20):
                p.bouton("A", apres=45)
            photo("r0-labo")
            print("pnj", sorted({nom(p, o) for o in entites(p)}), flush=True)
            Q.aller(p, 16)
            photo("r1-cote")
            r = registres(p)
            print("arrivée", {k: r[k] for k in SUIVIS if r[k]}, flush=True)
            poser(p, -22, 140, 10)
            for k in range(40):
                p.bouton("A", apres=50)
                if k % 8 == 0:
                    photo(f"r2-nights-{k:02}")
            fige, faites = 0, set()
            for k in range(a.tours):
                r = registres(p)
                vie(p)
                vu = {n: r[n] for n in SUIVIS if r[n] and n != 230}
                fige = fige + 1 if res.get("dernier") == vu else 0
                if not fige:
                    print(k, vu, "portes", portes(p), flush=True)
                res["dernier"] = vu
                if k % 10 == 0:
                    photo(f"s{k:03}")
                if r[253] or r[254] or r[25] and r[3] & 0x800:
                    break
                e = r[180:184]
                for g, salles in SALLES.items():
                    if g in faites or tuple(e[:3]) != g:
                        continue
                    faites.add(g)
                    for n, (x, y, z) in enumerate(salles):
                        vagues, vides = [], 0
                        print("   entré en", entrer(p, x, z, y + 1), flush=True)
                        while vides < 8:
                            p.images(60)
                            v = abattre(p)
                            vides = 0 if v else vides + 1
                            vagues += [v] if v else []
                        print("   salle", (x, z), [f"{len(v)} {sorted(set(v))}" for v in vagues], "entités", p.r32(B.DC_NB), "joueur",
                              [round(c) for c in struct.unpack("<3f", p.lire(p.r32(visite.JOUEUR) + B.DC["pos"], 12))], flush=True)
                        photo(f"salle-{g[0]}-{n}")
                    print("   portes", portes(p), flush=True)
                    if g[0] == 48:                            # interrupteur de la barrière laser (0x92), à presser avec A
                        x, z = INTERRUPTEUR
                        for i in range(24):
                            if 0x92 in portes(p):
                                break
                            c, s = math.cos(i * math.pi / 4), math.sin(i * math.pi / 4)
                            B.dc_ecrire(p, p.r32(visite.JOUEUR) + B.DC["angle"], struct.pack("<I", int(math.atan2(-c, -s) * 32768 / math.pi) & 0xFFFF))
                            poser(p, x + 12 * c, z + 12 * s, 11)
                            p.bouton("A", apres=60)
                        print("   interrupteur : essais", i, "portes", portes(p), flush=True)
                        photo("interrupteur")
                but = [z[x] for z, x in zip(ZONES, e) if x in z]
                if fige > 12:
                    raise pilote.Panne(f"rien n'avance ; portes {portes(p)}")
                if fige > 2 or not but:
                    but = [z for g, z in GROUPES if all(x >= y for x, y in zip(e, g))][-1:] or but
                if but:
                    x, y, z = but[k % len(but)]
                    if fige:                                  # une zone ne se déclenche qu'à l'entrée (TObjQuestCol_check_trigger)
                        poser(p, x + 45, z + 30, y + 1)
                    poser(p, x, z, y + 1)
                p.images(40)
                p.bouton("A", apres=30)
            photo("t-trouve")
            for k in range(110):                              # le dialogue de NiGHTS et le réveil
                p.bouton("A", apres=50)
                if k % 10 == 0:
                    photo(f"u{k:03}")
            res["fin"] = {n: registres(p)[n] for n in (253, 254)}
            Q.aller(p, 0)
            for k in range(60):                               # au Lab : la scène du père et de l'enfant s'ouvre seule
                p.bouton("A", apres=50)
                if k % 6 == 0:
                    photo(f"v{k:03}")
            res["labo"] = {n: registres(p)[n] for n in (253, 254, 255)}
            print("labo", res["labo"], "pnj", sorted({nom(p, o) for o in entites(p) if "Npc" in nom(p, o)}), flush=True)
            p.w32(p.r32(p.r32(visite.JOUEUR) + 0x184) + 0x20, 1000)          # la bourse d'essai est au plafond
            pnj = {p.r32(o + ETIQUETTE): o for o in entites(p) if "Npc" in nom(p, o)}
            print("étiquettes", {hex(k): nom(p, o) for k, o in pnj.items()}, flush=True)
            for qui, o in (("enfant", pnj.get(0xC8)), ("pere", pnj.get(0xCD)), ("guichet", T416.cherche(p, "Cloakroom"))):
                if o is None:
                    raise pilote.Panne(f"{qui} introuvable")
                T416.devant(p, o, d=22 if qui == "guichet" else 12)        # l'enfant et le père ne répondent que de près
                avant = meseta(p)
                for k in range(30):
                    p.bouton("A", apres=60)
                    if k % 3 == 0:
                        photo(f"w-{qui}-{k:02}")
                    if qui == "guichet" and meseta(p) != avant:
                        p.images(120)
                        photo("w-recompense")
                        break
                res[f"meseta {qui}"] = [avant, meseta(p)]
                print(qui, avant, "->", meseta(p), "en quête", p.r32(T416.EN_QUETE), "r255", registres(p)[255], flush=True)
            if meseta(p) <= 1000:
                raise pilote.Panne("aucune récompense")
        except (pilote.Panne, StopIteration) as e:
            res["panne"] = repr(e)
            print("PANNE", e, flush=True)
            if p.p.poll() is None:
                photo("panne")
    (a.sortie / "reve.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return int("panne" in res)


if __name__ == "__main__":
    sys.exit(main())
