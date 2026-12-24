#!/usr/bin/env python3
"""Phase 342 (docs/dc/541-mesures-quetes-boss.md) : Letter from Lionel (quête 16) jouée du début à la fin (Flycast, hors ligne).

  python3 -I tests/jeu/lionel342.py --image DISC.gdi --sortie DIR [--ecran 95] [--coeurs 4-9]

Aucun registre ni drapeau de la quête n'est écrit : ils sont seulement lus, pour vérifier chaque étape. L'essai pose les conditions
d'ouverture (drapeaux des quêtes 1, 2 et 4), déplace le joueur d'un lieu à l'autre (au lieu de marcher), change d'étage comme un
téléporteur, et abat le Hildebear : à 1 PV avec de vrais coups, sinon (coups dans le vide) par ses PV et son bit « mort ». Dialogues, tableau de quête, objets au sol, PNJ et guichet : boutons du jeu."""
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
from quete390 import EN_QUETE, entites, nom  # noqa: E402
from tour416 import cherche, devant, registre  # noqa: E402

TABLEAU = ["START", "A", "UP", "A"]                         # menu principal, sac, tableau de quête
SUIVIS = (0, 1, 2, 3, 4, 5, 6, 8, 9, 12, 101, 102, 104, 105, 250, 254, 255)


class Essai:
    def __init__(self, p, d):
        self.p, self.d, self.n, self.res, self.ouvert = p, d, 0, [], False

    def photo(self, s):
        self.n += 1
        self.p.photo("x").replace(self.d / f"{self.n:02}-{s}.png")

    def ici(self):
        return struct.unpack("<3f", self.p.lire(self.p.r32(visite.JOUEUR) + B.DC["pos"], 12))

    def poser(self, x, z, y, ang=None):
        j = self.p.r32(visite.JOUEUR)
        B.dc_ecrire(self.p, j + B.DC["pos"], struct.pack("<3f", x, y, z))
        if ang is not None:
            B.dc_ecrire(self.p, j + B.DC["angle"], struct.pack("<I", ang & 0xFFFF))
        self.p.images(60)

    def pres(self, x, z, y, d=12):
        """Joueur à d du point, tourné vers lui, du premier côté où le jeu le laisse (un mur le renvoie ailleurs)."""
        for ang in range(0, 0x10000, 0x2000):
            a = ang * math.pi / 0x8000
            self.poser(x - d * math.sin(a), z - d * math.cos(a), y, ang)
            px, _y, pz = self.ici()
            if math.hypot(px - x, pz - z) < d + 6:
                return
        raise pilote.Panne(f"pas de place près de ({x}, {z}) : {self.ici()}")

    def etage(self, f):
        Q.aller(self.p, f)
        self.ouvert = False                                  # le menu oublie sa position en changeant d'étage

    def lus(self):
        return {r: registre(self.p, r) for r in SUIVIS if registre(self.p, r)}

    def jusque(self, r, quoi, n=60, boutons=("A",)):
        """Appuie jusqu'à ce que la quête pose le registre r."""
        for k in range(n):
            if registre(self.p, r):
                self.res.append((quoi, r, k))
                print("OK", quoi, f"r{r}", self.lus(), flush=True)
                self.photo(quoi)
                return
            if k == 3:
                self.photo(quoi + "-pendant")
            for b in boutons:
                self.p.bouton(b, apres=50 if b == "A" else 10)
        self.photo(quoi + "-echec")
        raise pilote.Panne(f"{quoi} : registre {r} toujours nul ; {self.lus()}")

    def tableau(self, r, quoi, entree=1):
        """Ouvre le tableau de quête et lit une entrée (0 : la lettre, 1 : Lionel) jusqu'à ce que le registre r soit posé ; aux questions, seconde réponse."""
        menu = [b for b in TABLEAU if b != "UP" or not self.ouvert]     # le menu garde sa dernière position
        self.ouvert = True
        for k, b in enumerate(menu + ["RIGHT"] * entree):
            self.p.bouton(b, apres=50)
            self.photo(f"{quoi}-menu{k}")
        self.jusque(r, quoi, 60, ("DOWN", "A"))
        self.fermer()

    def fermer(self):
        for _ in range(5):
            self.p.bouton("B", apres=30)

    def autour(self, rayon=200):
        """[(nom, distance, PV)] des entités proches du joueur."""
        p, out = self.p, []
        x, _y, z = struct.unpack("<3f", p.lire(p.r32(visite.JOUEUR) + B.DC["pos"], 12))
        for o in entites(p):
            a, _b, c = struct.unpack("<3f", p.lire(o + B.DC["pos"], 12))
            r = ((a - x) ** 2 + (c - z) ** 2) ** 0.5
            if r < rayon:
                out.append((round(r), nom(p, o), p.r32(o + B.DC["pv"]) & 0xFFFF))
        return sorted(out)

    def abattre(self, o, ecart=28, images=1200):
        """PV du monstre tenus à 1, joueur tenu devant lui (ecart), coups portés pour de bon (comme tour416.vider)."""
        p, j, a = self.p, self.p.r32(visite.JOUEUR), 1 << pilote.BOUTONS["A"]
        pos, vt = B.DC["pos"], p.r32(o + 0x18)
        return p.lua(f"""local m = flycast.memory
          local function f32(a) return string.unpack('<f', string.pack('<I4', m.read32(a) & 0xFFFFFFFF)) end
          local function w32f(a, x) m.write32(a, string.unpack('<I4', string.pack('<f', x))) end
          return function(k)
            local mort = m.read32({o + 0x18}) ~= {vt} or m.read16({o + B.DC['pv']}) == 0
            if mort or k >= {images} then flycast.input.releaseButtons(1, {a}); return true, mort and "mort" or "non" end
            m.write16({j + B.DC['pv']}, m.read16({j + B.DC['pvmax']}))
            if m.read16({o + B.DC['pv']}) > 1 then m.write16({o + B.DC['pv']}, 1) end
            local x, z = f32({o + pos}), f32({o + pos + 8})
            if (x - f32({j + pos})) ^ 2 + (z + {ecart} - f32({j + pos + 8})) ^ 2 > 9 then w32f({j + pos}, x); w32f({j + pos + 8}, z + {ecart}) end
            m.write32({j + B.DC['angle']}, 0x8000)
            if k % 24 == 0 then flycast.input.pressButtons(1, {a}) elseif k % 24 == 6 then flycast.input.releaseButtons(1, {a}) end
            return false
          end""", 300)

    def hildebear(self):
        p = self.p
        self.poser(216, -351, 15)
        p.images(400)
        self.photo("salle-hildebear")
        for ecart in (28, 36, 22, 0):
            c = [o for o, _f in B.dc_monstres(p, p.r32(visite.JOUEUR)) if proche(p, o, 214, -341, 200) and p.r32(o + B.DC["pv"]) & 0xFFFF]
            if not c or registre(p, 3):
                break
            if not ecart:                                    # repli : PV à 0 et bit « mort », comme boss.py
                B.dc_ecrire(p, c[0] + B.DC["pv"], struct.pack("<H", 0))
                p.w32(c[0] + 0x34, p.r32(c[0] + 0x34) | 0x800)
                self.res.append(("Hildebear abattu par l'outil", 0, 0))
            else:
                print("Hildebear :", nom(p, c[0]), ecart, self.abattre(c[0], ecart), flush=True)
            p.images(200)
        self.photo("hildebear-a-terre")
        p.images(300)
        self.jusque(3, "hildebear-vaincu", 20)


def proche(p, o, x, z, d):
    a, _y, c = struct.unpack("<3f", p.lire(o + B.DC["pos"], 12))
    return (a - x) ** 2 + (c - z) ** 2 < d * d


def jouer(e, image):
    p, n = e.p, 16
    for f in Q.BESOINS[n]:
        Q.pose(p, f)
    devant(p, cherche(p, "Cloakroom"))
    for _ in range(4):
        p.bouton("A", apres=90)
    for _ in range([x for x, v in Q.menu(image) if v < 0 or Q.lit(p, v)].index("quest16")):
        p.bouton("DOWN", apres=12)
    for _ in range(4):
        p.bouton("A", apres=90)
    for _ in range(80):
        p.images(60)
        if p.r32(EN_QUETE) and p.r32(visite.MODE + 16) == 0 and p.r32(visite.JOUEUR):
            break
    p.images(400)
    e.jusque(0, "introduction", 60)
    e.etage(2)
    e.pres(339, 425, 19)
    e.jusque(1, "voleur-de-pieces")
    p.images(200)
    e.pres(330, -105, 8, 4)
    e.jusque(104, "tete")
    e.tableau(2, "lionel-parle")
    e.hildebear()
    e.jusque(105, "bras-droit")
    e.tableau(4, "deux-jambes")
    e.etage(1)
    e.pres(206, -232, 6, 4)
    e.jusque(101, "jambe-droite")
    e.etage(4)
    e.pres(1101, -2160, 1, 4)
    e.jusque(102, "jambe-gauche")
    e.tableau(8, "deux-jambes-trouvees")
    e.tableau(9, "dernier-message")
    e.etage(0)
    e.pres(126, 143, 0)
    e.jusque(254, "corps-rendu", 80)
    p.images(300)
    e.pres(273, 334, 0)
    e.jusque(255, "lionel-repare", 60)
    p.images(200)
    fini = 0x83
    avant = Q.lit(p, fini)
    devant(p, cherche(p, "Cloakroom"))
    for k in range(14):
        p.bouton("A", apres=80)
        if k < 5:
            e.photo(f"guichet-{k}")
    return dict(finie_avant=avant, finie=Q.lit(p, fini), en_quete=p.r32(EN_QUETE))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--image", required=True)
    ap.add_argument("--sortie", required=True, type=pathlib.Path)
    ap.add_argument("--ecran", type=int, default=95)
    ap.add_argument("--coeurs", default="4-9")
    a = ap.parse_args()
    if not 93 <= a.ecran <= 99:
        ap.error("écran :93 à :99")
    a.sortie.mkdir(parents=True, exist_ok=True)
    pilote.F = Q.FLYCAST
    pilote.BASES = {k: Q.FLYCAST / f"base-essai{k if k > 1 else ''}" for k in (1, 2, 3)}      # jamais le dossier personnel « base »
    pilote.BASE = pilote.BASES[1]
    with pilote.Partie(a.image, "lionel342", a.ecran, a.coeurs) as p:
        e, res = Essai(p, a.sortie), {}
        try:
            p.images(60)
            p.accelerer()
            B.dc_menu(p, visite, 1)
            p.images(200)
            res = jouer(e, a.image)
        except (pilote.Panne, StopIteration) as x:
            res["panne"] = repr(x)
            if p.p.poll() is None:
                e.photo("panne")
    res["etapes"] = e.res
    print(json.dumps(res, ensure_ascii=False))
    return 0 if res.get("finie") and "panne" not in res else 1


if __name__ == "__main__":
    sys.exit(main())
