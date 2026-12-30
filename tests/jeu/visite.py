"""Visite des zones dans le jeu (phase 160, lot 9) : python3 tests/jeu/visite.py GDI NOM [--ecran 92] [--zones 10] [--diff 3]
                                    python3 tests/jeu/visite.py --juger NOM REFERENCE

Démarre hors ligne par les vrais menus, puis relance une partie dans chaque zone : le jeu a déjà ce mécanisme
(offline_start_area, lu par game_mode_offline_init). Une visite réussie : la zone demandée est chargée, le joueur
existe et le jeu avance. Écrit resultats.csv et une photo par visite dans le dossier de la partie. --juger compare deux
tournées : mêmes zones, mêmes nombres d'objets et d'ennemis, photos proches (un mauvais décor charge sans planter)."""
import argparse
import csv
import sys
import time

from pilote import F, LENT, STRICT, Panne, Partie

MODE, ECRAN_MENU, TRAMES = 0x8C42D600, 0x8C334B78, 0x8C428D44
DEPART, ETAGE, VARIANTE, DIFF, DIFF2 = 0x8C30BC48, 0x8C45C904, 0x8C45C908, 0x8C480EC0, 0x8C480EC4
VARIANTES, JOUEUR, ENNEMIS, OBJETS = 0x8C4F23C0, 0x8C42D92C, 0x8C478378, 0x8C47837C
HORS_LIGNE, EN_LIGNE = 15, 16
NOMS = ["ville", "foret1", "foret2", "grottes1", "grottes2", "grottes3", "mines1", "mines2", "ruines1", "ruines2",
        "ruines3", "dragon", "derolle", "volopt", "falz"]
NB_VARIANTES = [1, 1, 1, 3, 3, 3, 3, 3, 3, 3, 3, 1, 1, 1, 1]      # map_variations_range_table_a et _b : tirées par le jeu
SEUIL = 0.06                                         # entre deux variantes d'une zone : 0,025 ; décor faux : 0,11
DIFFS = ["Normal", "Hard", "VeryHard", "Ultimate"]


def titre(p):
    """Écran titre, START, première entrée du menu ; insiste si START est parti trop tôt (écran 0 : titre et son menu)."""
    for _ in range(200):
        if p.r32(MODE) == 2 and p.r32(ECRAN_MENU) == 0:
            break
        p.images(30)
    p.images(120)
    for _ in range(20):
        p.bouton("START")
        p.images(90)
        p.bouton("A")
        p.images(60)
        if p.r32(ECRAN_MENU) != 0:
            return
    raise Panne("bloqué à l'écran titre")


def demarrer(p, delai=80):
    """Titre, carte mémoire, OFFLINE MODE, jusqu'en ville. Refuse le mode en ligne."""
    titre(p)
    fin = time.time() + delai * LENT
    while time.time() < fin:
        p.images(60)
        mode, ecran = p.r32(MODE), p.r32(ECRAN_MENU)
        if mode == EN_LIGNE:
            raise Panne("mode en ligne demandé : arrêt")
        if mode == HORS_LIGNE:
            return avance(p, 0)
        if ecran == 4:
            p.bouton("DOWN", apres=20)
        if p.r32(ECRAN_MENU) == ecran:
            p.bouton("A")
    raise Panne("la partie hors ligne ne démarre pas")


def avance(p, zone, n=120, delai=60):
    """Attend la zone chargée et n trames de jeu ; Panne si le jeu se fige."""
    delai *= 3 if STRICT else 1                      # images : le chargement strict est plus long, comme sur la console
    return p.lua(f"""
      local fm, M = flycast.memory, {delai * 60}
      return function(k)
        local prete = fm.read32({MODE}) == {HORS_LIGNE} and fm.read32({MODE + 16}) == 0 and fm.read32({ETAGE}) == {zone}
                      and fm.read32({JOUEUR}) ~= 0 and fm.read32({TRAMES}) >= {n}
        if k > M then error("figé : mode " .. fm.read32({MODE}) .. ", étage " .. fm.read32({ETAGE}) .. ", trame " .. fm.read32({TRAMES})) end
        return prete, k
      end""", delai * 3)


def visiter(p, zone, diff, variante=None):
    """Relance une partie hors ligne dans la zone ; variante : imposée pendant le chargement."""
    force = f"fm.write32({VARIANTES + 8 * zone}, {variante}); fm.write32({VARIANTES + 8 * zone + 4}, 0)" if variante is not None else ""
    p.lua(f"""
      local fm = flycast.memory
      fm.write32({DIFF}, {diff}); fm.write32({DIFF2}, {diff}); fm.write32({DEPART}, {zone})
      fm.write32({TRAMES}, 0); fm.write32({MODE + 4}, {HORS_LIGNE}); fm.write32({MODE + 16}, 1)
      return function(k) {force}
        return k > 5 and fm.read32({DEPART}) == 0xFFFFFFFF or k > 1200 end""", 60)
    images = avance(p, zone)
    return dict(zone=NOMS[zone], difficulte=DIFFS[p.r32(DIFF)], variante=p.r32(VARIANTE), chargement=images,
                ennemis=p.r32(ENNEMIS), objets=p.r32(OBJETS))


def programme(zones, diffs):
    """Toutes les variantes en Normal et en Ultimate (cartes différentes), une seule en Hard et Very Hard."""
    for d in diffs:
        for z in zones:
            n = NB_VARIANTES[z]
            for v in (range(n) if d in (0, 3) else [d % n]):
                yield d, z, v


def ecart(a, b):
    """Écart moyen de deux photos réduites, 0 à 1."""
    from PIL import Image, ImageChops, ImageStat
    a, b = (Image.open(x).convert("RGB").resize((32, 24), Image.Resampling.BOX) for x in (a, b))
    return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3 / 255


def juger(nom, reference):
    a, b = F / "parties" / nom, F / "parties" / reference
    x, y = ({(r["zone"], r["difficulte"], r["variante"]): r for r in csv.DictReader(open(d / "resultats.csv"))} for d in (a, b))
    fautes = [f"{k} : absente de la référence" for k in x.keys() - y.keys()]
    for k in [k for k in x if k in y]:
        for c in ("ennemis", "objets"):
            if x[k][c] != y[k][c]:
                fautes.append(f"{k} : {c} {x[k][c]}, référence {y[k][c]}")
        e = ecart(a / x[k]["photo"], b / y[k]["photo"])
        if e > SEUIL:
            fautes.append(f"{k} : décor différent ({e:.3f})")
    print(f"{len(x)} visites comparées, {len(fautes)} écart(s)")
    print(*fautes, sep="\n")
    return bool(fautes)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--juger", action="store_true")
    ap.add_argument("--ecran", type=int, default=92)
    ap.add_argument("--coeurs", default="0-1")
    ap.add_argument("--zones", type=lambda s: [int(x) for x in s.split(",")], default=list(range(15)))
    ap.add_argument("--diff", type=lambda s: [int(x) for x in s.split(",")], default=[0, 1, 2, 3])
    a = ap.parse_args()
    if a.juger:
        sys.exit(juger(a.gdi, a.nom))
    pannes, res, reste, essais = [], [], list(programme(a.zones, a.diff)), 0
    while reste and essais < 4:                      # après une panne : console relancée, visite suivante
        essais += 1
        with Partie(a.gdi, a.nom + (f"-{essais}" if essais > 1 else ""), a.ecran, a.coeurs) as p:
            if essais == 1:
                d0 = p.d
            try:
                p.images(60)
                p.accelerer()
                demarrer(p)
                while reste:
                    d, z, v = reste.pop(0)
                    r = visiter(p, z, d, v)
                    r["photo"] = f"{d}-{z:02}-{v}.png"
                    p.photo(r["photo"][:-4]).replace(d0 / r["photo"])
                    res.append(r)
                    print(*r.values(), flush=True)
                    with open(d0 / "resultats.csv", "w", newline="") as f:
                        w = csv.DictWriter(f, list(r), lineterminator="\n")
                        w.writeheader()
                        w.writerows(res)
            except Panne as e:
                pannes.append(f"{NOMS[z]} {DIFFS[d]} {v} : {e}" if res else str(e))
                print("PANNE", pannes[-1], flush=True)
                if p.x.poll() is None:
                    p.photo("panne")
    print(f"{len(res)} visites, {len(pannes)} panne(s), {len(reste)} non faites")
    sys.exit(bool(pannes or reste))


if __name__ == "__main__":
    main()
