#!/usr/bin/env python3
"""Phase 340 (docs/dc/520-mesures-variantes.md) : volume du TA et tas à quatre personnages, étage par étage (épisode 2, jeu libre).

  python3 -I tests/jeu/ta340.py --image DISC.gdi --sortie DIR --nom N --ecran 95 [--coeurs 4-9] ETAGE:VARIANTE:PLACEMENTS ...
      [--equipe lourde|mixte] [--points FICHIER.json] [--fin N] [--distance D] [--comparer D] [--photos]
  python3 -I tests/jeu/ta340.py --image DISC.gdi --liste          jeux de placements de chaque étage
  python3 -I tests/jeu/ta340.py --image DISC.gdi --sortie DIR --quete labo423 1 2      étages d'une quête hors ligne (phase 342)
  python3 -I tests/jeu/ta340.py --image DISC.gdi --sortie DIR --combat 60 12:6:0       boss : le volume suit le combat, pas la place
  python3 -I tests/jeu/ta340.py --bilan DIR/N.jsonl ...

La partie est relancée à l'étage, carte et placements imposés ensemble (banc_gc_dc.dc_aller). Forcer la variante d'une partie
déjà ouverte ne change que la carte : les placements sont choisis au début (doc 499 §3). Les objets chargés sont comparés aux
fichiers SET de l'image ; un autre jeu que celui demandé est une panne.
Points : déclencheurs de vagues, monstres et objets de ces placements, centres des salles, posés sur le sol de la carte. Huit
directions par point, caméra tenue derrière le joueur ; puis balayage fin autour des --fin pires points.
Volume : sonde de la phase 316 (sonde_ta/), part de la zone du TA (0x10F700). Flycast isolé, 32 Mo ; rien n'est écrit sur le disque."""
import argparse
import collections
import importlib.util
import json
import math
import os
import pathlib
import re
import shutil
import struct
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parents[1]
sys.path[:0] = [str(ICI), str(REPO / "tools"), str(REPO / "tools" / "dc")]
FLYCAST = REPO.parent / "scratch" / "p160" / "flycast"
TA, ETAT, CODE = 0x10F700, 0x8DF80000, 0x8DF00000
CADENCE, CAMERA, CAMERA_OBJ, NREL = 0x8C58C960, 0x8C47F980, 0x8C30ED28, 0x8C45C90C
DECLENCHEUR = 0x08
# Classe, puis apparence spéciale (-1 : aucune). « lourde » : deux Flowen, deux Elly (doc 468 §3).
EQUIPES = {"lourde": [("RAcast", 5), ("HUmar", 6), ("RAmar", 5), ("FOnewm", 6)],
           "seul": [("RAcast", 5)],                          # hors ligne : pour le tas
           "mixte": [("RAmarl", -1), ("HUcaseal", -1), ("FOmar", -1), ("FOmarl", -1)]}
# Le garde-fou de la phase 308 prend la liste opaque détournée pour la translucide : mots d'origine remis, pour la mesure seulement.
EMISSION = {0x8C3CEFA0: 0x8C39A068, 0x8C3CEFB0: 0x8C39A252, 0x8C3CF070: 0x8C39A252, 0x8C3CF068: 0x8C39A2C0, 0x8C3CF06C: 0x8C39A522}
LUA_TAS = """local m = flycast.memory
local function r(x) return m.read32(x) & 0xFFFFFFFF end
local a, fin = 0x8C5DDC20, 0x8CF80000
while a < fin do local u = r(a + 4); if u == 0 or u * 32 > fin - a then return -1 end; a = a + u * 32 end
local b, t, k = r(0x8C57820C), 0, 0
while b ~= 0x8C57820C do if b < 0x8C5DDC20 or b >= fin or k > 3000 then return -1 end; t = t + r(b + 4) * 32; b = r(b); k = k + 1 end
return t"""


# --- image ---------------------------------------------------------------------------------------------------------------

class Image:
    def __init__(self, gdi):
        import gdi_build
        import zone190
        self.g, self.i = gdi_build, gdi_build.open_image(str(gdi))
        self.table = zone190.read_table(self.lire("/PSO/EP2/SETDATAE2.REL"))

    def lire(self, nom):
        f = self.i.files[nom]
        return self.i.data(f["lba"], self.g._sectors(f["size"]))[:f["size"]]

    def jeux(self, etage):
        """[(variante, rang, placements, ennemis, carte)] de l'étage."""
        return [(v, r, n, e, m) for v, l in enumerate(self.table[etage]) for r, (n, e, m) in enumerate(l)]


def monde(s, x, y, z):
    """Position dans la salle s -> position dans la carte."""
    a = s["ang"][1] * math.pi / 0x8000
    return (s["pos"][0] + x * math.cos(a) + z * math.sin(a), s["pos"][1] + y, s["pos"][2] - x * math.sin(a) + z * math.cos(a))


def fiches(data, ennemis):
    """[(type, salle, x, y, z)] d'un fichier SET (objets : 0x44 octets, ennemis : 0x48)."""
    taille, pos = (0x48, 0x14) if ennemis else (0x44, 0x10)
    return [(*struct.unpack_from("<H", data, i), *struct.unpack_from("<H", data, i + 0xC), *struct.unpack_from("<3f", data, i + pos))
            for i in range(0, len(data) - taille + 1, taille)]


# Cartes que seules les quêtes désignent (zone 0x12) ; les autres variantes sont dans la table du jeu libre.
CARTES_QUETE = {17: "map_jungle07_00", 23: "map_ruins01_02", 24: "map_ruins02_02", 25: "map_space01_02", 26: "map_space02_02",
                27: "map_jungle06_00", 28: "map_seabed01_02", 29: "map_seabed02_02"}


def placements_quete(data, etage):
    """(objets, ennemis) d'un étage dans un fichier de placements de quête : mêmes fiches que les fichiers SET."""
    import zone144
    blocs = zone144.parse_dat(data)
    return tuple([x for k, f, b in blocs if (k, f) == (genre, etage) for x in fiches(b, genre == 2)] for genre in (1, 2))


def sols(tris, x, z):
    out = []
    for t in tris:
        a, b, c = t[0:3], t[3:6], t[6:9]
        d = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
        if abs(d) < 1e-6:
            continue
        l = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / d
        k = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / d
        if min(l, k, 1 - l - k) >= 0:
            out.append(l * a[1] + k * b[1] + (1 - l - k) * c[1])
    return out


def carte(img, nom):
    from convert import maps
    salles = {s["id"]: s for s in maps.read_dc_nrel(img.lire(f"/PSO/EP2/{nom.upper()}N.REL"))["sections"]}
    tris = [t for c in maps.read_dc_crel(img.lire(f"/PSO/EP2/{nom.upper()}C.REL")) for t in c["T"]]
    return salles, tris


def poser_au_sol(tris, p, ecart=25.0):
    g = [y for y in sols(tris, p[0], p[2]) if abs(y - p[1]) < ecart]
    return (round(p[0], 1), round(min(g, key=lambda y: abs(y - p[1])), 1), round(p[2], 1)) if g else None


def points(salles, tris, objets, ennemis):
    """Tous les déclencheurs ; par salle, deux points éloignés (monstres d'abord) ; les centres."""
    par, out = collections.defaultdict(list), []

    def ajouter(p, loin):
        if p and all(math.dist(p, q) > loin for q in out):
            out.append(p)
    for t, s, *q in objets:
        if t == DECLENCHEUR and s in salles:
            ajouter(poser_au_sol(tris, monde(salles[s], *q)), 40)
    for t, s, *q in ennemis + objets:
        if s in salles:
            p = poser_au_sol(tris, monde(salles[s], *q))
            if p:
                par[s].append(p)
    for l in par.values():
        ajouter(l[0], 20)
        ajouter(max(l, key=lambda p: math.dist(p, l[0])), 60)
    for s in salles.values():
        ajouter(poser_au_sol(tris, s["pos"], 45.0), 60)
    return out


def voisins(tris, p):
    """Balayage fin : 12 points à 13 et 25 unités."""
    q = [(p[0] + r * math.cos(a), p[1], p[2] + r * math.sin(a)) for r, n, d in ((13, 4, math.pi / 4), (25, 8, 0))
         for a in (d + 2 * math.pi * k / n for k in range(n))]
    return [x for x in (poser_au_sol(tris, y, 12.0) for y in q) if x]


def accord(attendus, vus):
    """Part des placements attendus retrouvés parmi les objets chargés (à 2 unités près, plan horizontal)."""
    if not attendus:
        return 0.0
    cases = {(round(x / 2) + i, round(z / 2) + j) for x, z in vus for i in (-1, 0, 1) for j in (-1, 0, 1)}
    return sum((round(x / 2), round(z / 2)) in cases for x, z in attendus) / len(attendus)


def reconnu(notes, cle):
    """Le jeu demandé ressort : au moins un quart de ses objets (dehors, tous ne sont pas créés d'emblée), deux fois le suivant."""
    if len(notes) == 1:                                    # arène de boss : un seul jeu, dont des objets n'arrivent qu'en combat
        return notes[cle] > 0
    return notes[cle] >= 0.25 and all(notes[cle] >= 2 * n for k, n in notes.items() if k != cle)


def constant(a, b, seuil=8):
    """Part des pixels dont toutes les valeurs de a s'écartent de toutes celles de b, du même côté, de plus de seuil."""
    from PIL import ImageChops
    import functools
    haut, bas = (lambda l: functools.reduce(ImageChops.lighter, l)), (lambda l: functools.reduce(ImageChops.darker, l))
    n = sum(sum(ImageChops.subtract(bas(x), haut(y)).histogram()[seuil + 1:]) for x, y in ((a, b), (b, a)))
    return n / (a[0].width * a[0].height)


# --- sonde ---------------------------------------------------------------------------------------------------------------

def construire(dossier):
    """Compile sonde_ta/ (mwshc, sh-elf) en CODE ; (octets, adresse de l'entrée)."""
    w = pathlib.Path(dossier) / "sonde"
    shutil.rmtree(w, ignore_errors=True)
    w.mkdir(parents=True)
    os.environ.setdefault("EXT_TMP", str(w))
    spec = importlib.util.spec_from_file_location("extension", REPO / "tools" / "dc" / "extension.py")
    ext = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ext)
    src = ICI / "sonde_ta" / "sonde.cpp"
    defs = ext.at_syms(src.read_text(encoding="utf-8"))
    ext.load_module("make_patch").load_mwc().compile_source(src, [], str(w))
    asm, glob, undef = ext.object_to_asm((w / "out.o").read_bytes(), "c")
    if set(undef) - set(glob) - set(defs) - {"_sq_copy", "_purger"}:
        raise SystemExit(f"sonde : symboles manquants {sorted(undef)}")
    (w / "c.s").write_text(asm)
    ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(w / "c.o"), str(w / "c.s")])
    ext.run(["sh-elf-as", "--isa=sh4", "-little", "-o", str(w / "sq.o"), str(ICI / "sonde_ta" / "sq.s")])
    (w / "c.ld").write_text("OUTPUT_FORMAT(elf32-shl)\nOUTPUT_ARCH(sh)\nSECTIONS {\n" + f"  . = {CODE:#x};\n"
                            "  .code : { *(.text*) *(.rodata*) *(.data*) . = ALIGN(4); } =0\n  __code_end = .;\n"
                            "  .nobss (NOLOAD) : { *(.bss*) }\n  __bss_end = .;\n}\n" + "".join(f"{n} = {v:#x};\n" for n, v in defs.items()))
    ext.run(["sh-elf-ld", "-EL", "-T", str(w / "c.ld"), "-o", str(w / "c.elf"), str(w / "c.o"), str(w / "sq.o")])
    ext.run(["sh-elf-objcopy", "-O", "binary", "-j", ".code", str(w / "c.elf"), str(w / "sonde.bin")])
    nm = {l.split()[2]: int(l.split()[0], 16) for l in ext.run(["sh-elf-nm", str(w / "c.elf")]).splitlines() if len(l.split()) == 3}
    if nm["__bss_end"] != nm["__code_end"]:
        raise SystemExit("sonde : bss inattendu")
    code = (w / "sonde.bin").read_bytes()
    return code + bytes(-len(code) % 4), nm["_s316_km_render"]


def poser_sonde(p, code, entree):
    mots = "{" + ",".join("{%d,%d}" % (CODE + i, struct.unpack_from("<I", code, i)[0]) for i in range(0, len(code), 4)) + "}"
    return p.lua(f"""local m=flycast.memory; local A={mots}; local pose=false
      return function(k)
        if not pose and m.read32(0x8C38D590)==0x8C3C57C0 then
          local d=0; for a=0,252,4 do if m.read32(0x8D000000+a)~=m.read32(0x8C000000+a) then d=d+1 end end
          if d==0 then error('pas de 32 Mo') end
          for a={ETAT},{ETAT + 0x400},4 do m.write32(a,0) end
          for _,x in ipairs(A) do m.write32(x[1],x[2]) end
          m.write32({ETAT},0x53333136); m.write32({ETAT + 4},1); m.write32(0x8C38D590,{entree}); pose=k end
        if pose and k>pose+600 then return true, pose end
        return false end""", 600)


# --- mesure --------------------------------------------------------------------------------------------------------------

class Mesure:
    def __init__(self, a, img):
        import appel_local
        import banc_gc_dc
        import campagne
        import fiche_gc_dc
        import pilote
        import visite
        self.a, self.img = a, img
        self.B, self.V, self.C, self.F, self.L, self.P = banc_gc_dc, visite, campagne, fiche_gc_dc, appel_local, pilote
        pilote.F = FLYCAST
        pilote.BASES = {n: FLYCAST / f"base-essai{n if n > 1 else ''}" for n in (1, 2, 3)}      # jamais le dossier personnel « base »
        if "RamMod32MB" not in pilote.CFG:
            pilote.CFG = pilote.CFG.replace("[config]\n", "[config]\nDreamcast.RamMod32MB = yes\n")
        self.equipe = EQUIPES[a.equipe]
        self.classes = fiche_gc_dc.CLASSES[:9] + ["HUcaseal", "FOmar", "RAmarl"]
        self.drapeaux = dict(campagne.DRAPEAUX, HUcaseal=0x32, FOmar=0x85, RAmarl=0x46)
        self.out = open(a.sortie / f"{a.nom}.jsonl", "a", encoding="utf-8")

    def noter(self, **k):
        self.out.write(json.dumps(k, ensure_ascii=False) + "\n")
        self.out.flush()

    def joueur(self, k=0):
        return self.p.r32(self.V.JOUEUR + 4 * k)

    def pos(self, o):
        return struct.unpack("<3f", self.p.lire(o + self.B.DC["pos"], 12))

    def visuel(self, b, e):
        b = bytearray(b)
        b[0x31] = self.classes.index(e[0])
        struct.pack_into("<I5H", b, 0x34, self.drapeaux[e[0]], 0, 0, 0, 0, 0)
        if e[1] >= 0:
            b[0x1C] = e[1]
            b[0x32] |= 2
        return b

    def ouvrir(self, p):
        self.p = p
        poser_sonde(p, *self.sonde)
        p.w32(0x8C034CE4, 0xE001000B)                    # apparences spéciales admises hors ligne, pour l'essai seulement
        p.w32(0x8C034CE8, 0x00090009)
        p.images(60)
        p.accelerer()
        self.B.dc_menu_ep2(p, self.V)
        f, a = self.C.fiche(p), self.F.APPARENCE
        f[a:a + 0x50] = self.visuel(f[a:a + 0x50], self.equipe[0])
        self.C.poser_fiche(p, f)

    def equipiers(self):
        p, base = self.p, self.p.lire(self.joueur() + 0x7E4, 0x50)
        self.L.installer(p)
        for k, e in enumerate(self.equipe[1:], 1):
            if self.joueur(k):
                continue
            self.L.ecrire(p, 0x8C4E8C54, self.visuel(base, e))
            p.w32(0x8C4E8CA4, 1)
            self.L.ecrire(p, self.L.TAMPON, struct.pack("<BBH4H", 0x69, 3, 0, 0, k, 0, 1))
            self.L.appeler(p, 0x8C110984, self.L.TAMPON)
            p.images(60)
        p.images(200)

    def tenir(self, q, ang, n):
        """Joueur en q, équipiers devant la caméra, caméra derrière le joueur, tenus n images."""
        f = lambda t: struct.unpack("<I", struct.pack("<f", t))[0]                         # noqa: E731
        al, pos, j = ang * math.pi / 0x8000, self.B.DC["pos"], self.joueur()
        e = [(j, q[0], q[2])]
        for k in range(1, 4):
            if self.joueur(k):
                e.append((self.joueur(k), q[0] + 16 * math.sin(al) + (k - 2) * 9 * math.cos(al),
                          q[2] + 16 * math.cos(al) - (k - 2) * 9 * math.sin(al)))
        w = " ".join(f"m.write32({o + 0x64},{ang}); m.write32({o + pos},{f(x)}); m.write32({o + pos + 8},{f(z)});" for o, x, z in e)
        w += " ".join(f"m.write32({o + pos + 4}, m.read32({j + pos + 4}));" for o, _x, _z in e[1:])
        w += " ".join(f"m.write16({o + self.B.DC['pvmax']},999); m.write16({o + self.B.DC['pv']},999);" for o, _x, _z in e)
        w += f" m.write32({self.p.r32(CAMERA_OBJ) + 0x34},{(ang + 0x8000) & 0xFFFF});"
        self.p.lua(f"local m=flycast.memory; return function(k) {w} return k>={n} end", 60)

    def vues(self, pts, angles, passe):
        p, out = self.p, []
        for i, q in enumerate(pts):
            self.B.dc_ecrire(p, self.joueur() + self.B.DC["pos"], struct.pack("<3f", q[0], q[1] + 1, q[2]))
            p.images(30)
            for k, ang in enumerate(angles if isinstance(angles, (list, tuple)) else angles(i)):
                self.tenir(q, ang, 45 if k else 150)
                p.w32(ETAT + 0xC, 1)
                self.tenir(q, ang, 15)
                w = struct.unpack("<176I", p.lire(ETAT, 0x2C0))
                r = dict(quoi="vue", plan=self.plan, passe=passe, pt=list(q), ang=ang, ta=round(w[0x268 // 4] / TA, 4), images=w[0x26C // 4],
                         listes=[round(w[(0x1D0 + 48 * n + 8) // 4] / TA, 3) for n in range(3)],     # opaque, translucide, percée
                         loin=[round(x / TA, 3) for x in w[0x2A0 // 4:0x2C0 // 4]],                  # par distance : 50, 100, 200 ... 3200
                         rates=w[5], equipe=sum(bool(self.joueur(n)) for n in range(4)))
                self.noter(**r)
                out.append(r)
            self.tas.append(p.lua(LUA_TAS))
        return out

    def comparer(self, pts, nrel, d0, d1):
        """Photos à d0 et d1 en alternance : part des pixels qui changent à chaque fois. Caméra, effets et monstres, qui bougent
        sans suivre l'alternance, ne comptent pas. Garde les paires au-dessus de 0,3 %."""
        from PIL import Image as Img
        p, notes = self.p, []

        def photo(d, n, q, ang):
            self.B.dc_ecrire(p, nrel + 4, struct.pack("<f", d))
            self.tenir(q, ang, n)
            f = pathlib.Path(p.photo("ta340"))
            im = Img.open(f).convert("L").crop((0, 0, 640, 480)).resize((320, 240), Img.Resampling.BOX)
            f.unlink()
            return im
        for q in pts:
            self.B.dc_ecrire(p, self.joueur() + self.B.DC["pos"], struct.pack("<3f", q[0], q[1] + 1, q[2]))
            p.images(30)
            for k in range(8):
                ang = k * 0x2000
                a, b = [photo(d0, 45 if k else 150, q, ang)], [photo(d1, 6, q, ang)]
                e = constant(a, b)
                while e > 0.003 and len(b) < 4:
                    a.append(photo(d0, 6, q, ang))
                    b.append(photo(d1, 6, q, ang))
                    e = constant(a, b)
                notes.append((round(e, 4), q, ang))
                self.noter(quoi="aspect", plan=self.plan, pt=list(q), ang=ang, d0=d0, d1=d1, ecart=round(e, 4), paires=len(b))
                if e > 0.003:
                    for nom, im in (("a", a[-1]), ("b", b[-1])):
                        im.save(self.a.sortie / f"{self.a.nom}-{self.plan.replace(':', '-')}-{e:.3f}-{len(notes)}{nom}.png")
        notes.sort(reverse=True)
        print(self.plan, f"aspect {d0:.0f} -> {d1:.0f} :", len(notes), "vues ; écart > 0,3 % :", sum(n[0] > 0.003 for n in notes), "; pires", notes[:6], flush=True)

    def prendre(self, nom):
        """Prend la quête au guichet du Labo, à son rang parmi les entrées visibles. Seul son drapeau est posé : au Labo, le
        drapeau « visible » d'une quête est aussi celui qui dit la précédente finie."""
        import quete341
        import tour416
        p, menu = self.p, quete341.menu(self.a.image)
        v = dict(menu)[nom]
        if v >= 0:
            quete341.pose(p, v)
        tour416.devant(p, tour416.cherche(p, "Cloakroom"))
        for _ in range(4):
            p.bouton("A", apres=90)
        for _ in range([n for n, v in menu if v < 0 or quete341.lit(p, v)].index(nom)):
            p.bouton("DOWN", apres=12)
        p.images(90)
        pathlib.Path(p.photo("ta340")).replace(self.a.sortie / f"{self.a.nom}-{nom}-choix.png")
        for _ in range(4):
            p.bouton("A", apres=90)
        for _ in range(80):
            p.images(60)
            if p.r32(quete341.EN_QUETE) and p.r32(self.V.MODE + 16) == 0 and p.r32(self.V.JOUEUR):
                break
        else:
            raise self.P.Panne(f"{nom} : quête non commencée")
        p.images(400)
        quete341.dialogues(p)

    def etage_quete(self, etage):
        """Étage d'une quête : la carte et les placements sont ceux que la quête désigne."""
        import quete341
        p, t0 = self.p, time.time()
        self.plan, self.tas = f"{self.a.quete}@{etage}", []
        quete341.aller(p, etage)
        v = p.r32(self.V.VARIANTE)
        nom = CARTES_QUETE.get(v) or next(m for l in range(len(self.img.table)) for w, _r, _n, _e, m in self.img.jeux(l) if l and w == v)
        salles, tris = carte(self.img, nom)
        objets, ennemis = placements_quete(self.img.lire(f"/PSO/EP2/{self.a.quete.upper()}_J.DAT"), etage)
        vus = self.positions()
        note = round(accord([monde(salles[f[1]], *f[2:])[::2] for f in objets if f[1] in salles], vus), 3)
        self.noter(quoi="placements", plan=self.plan, jeu=self.a.quete, carte=nom, accord=note, objets=len(vus))
        print(self.plan, nom, "variante", v, "; placements retrouvés :", note, flush=True)
        if note < 0.25:
            raise self.P.Panne(f"{self.plan} : ce ne sont pas les placements de la quête ({note})")
        self.mesurer(salles, tris, objets, ennemis, t0)

    def positions(self):
        p = self.p
        return [self.pos(o)[::2] for o in (p.r32(self.B.DC_ENTITES + 4 * k) for k in range(min(p.r32(self.B.DC_NB), 600)))
                if 0x8C010000 <= o < 0x8D000000]

    def etage(self, etage, variante, rang):
        p, t0 = self.p, time.time()
        self.plan, self.tas = f"{etage}:{variante}:{rang}", []
        jeu = next((x for x in self.img.jeux(etage) if x[:2] == (variante, rang)), None)
        if not jeu:
            raise SystemExit(f"{self.plan} : absent de l'image ; voir --liste")
        self.B.dc_aller(p, self.V, etage, (variante, rang))
        p.images(300)
        if (p.r32(self.V.ETAGE), p.r32(self.V.VARIANTE)) != (etage, variante):
            raise self.P.Panne(f"{self.plan} : étage {p.r32(self.V.ETAGE)}, variante {p.r32(self.V.VARIANTE)} chargés")
        salles, tris = carte(self.img, jeu[4])
        vus, notes = self.positions(), {}
        for v, r, n, _e, m in self.img.jeux(etage):
            s = salles if m == jeu[4] else carte(self.img, m)[0]
            objs = fiches(self.img.lire(f"/PSO/SET/{n.upper()}O.DAT"), False)
            notes[f"{v}:{r}"] = round(accord([monde(s[f[1]], *f[2:])[::2] for f in objs if f[1] in s], vus), 3)
        self.noter(quoi="placements", plan=self.plan, jeu=jeu[2], accord=notes, objets=len(vus))
        print(self.plan, jeu[2], "placements retrouvés :", notes, flush=True)
        if not reconnu(notes, f"{variante}:{rang}"):
            raise self.P.Panne(f"{self.plan} : ce ne sont pas les placements demandés : {notes}")
        self.mesurer(salles, tris, fiches(self.img.lire(f"/PSO/SET/{jeu[2].upper()}O.DAT"), False),
                     fiches(self.img.lire(f"/PSO/SET/{jeu[3].upper()}E.DAT"), True), t0)

    def mesurer(self, salles, tris, objets, ennemis, t0):
        p = self.p
        for w, o in EMISSION.items():
            if p.r32(w) != o:
                p.w32(w, o)
        nrel = p.r32(NREL)
        distance = struct.unpack("<f", p.lire(nrel + 4, 4))[0]
        if self.a.distance:
            self.B.dc_ecrire(p, nrel + 4, struct.pack("<f", self.a.distance))
            distance = self.a.distance
        self.equipiers()
        if self.a.combat:
            return self.combat(salles, t0, distance)
        if self.a.points:
            pts = [tuple(x) for x in json.loads(self.a.points.read_text())]
        else:
            pts = points(salles, tris, objets, ennemis)
        if self.a.photos:
            for i, q in enumerate(pts):
                self.B.dc_ecrire(p, self.joueur() + self.B.DC["pos"], struct.pack("<3f", q[0], q[1] + 1, q[2]))
                for k in range(4):
                    self.tenir(q, k * 0x4000, 45 if k else 150)
                    pathlib.Path(p.photo("ta340")).replace(self.a.sortie / f"{self.a.nom}-{self.plan.replace(':', '-')}-{i}-{k}.png")
            return None
        if self.a.comparer:
            return self.comparer(pts, nrel, distance, self.a.comparer)
        grille = self.vues(pts, [k * 0x2000 for k in range(8)], "grille")
        pires, gardes = sorted(grille, key=lambda r: -r["ta"]), []
        for r in pires:
            if len(gardes) < self.a.fin and all(math.dist(r["pt"], g["pt"]) > 30 for g in gardes):
                gardes.append(r)
        fins = [(q, g["ang"]) for g in gardes for q in voisins(tris, g["pt"])]
        angles = lambda i: [(fins[i][1] + d) & 0xFFFF for d in (-0x1000, 0, 0x1000)]        # noqa: E731
        fin = self.vues([q for q, _a in fins], angles, "fin") if fins else []
        a = p.r32(CADENCE)
        p.images(60)
        pire = max(grille + fin, key=lambda r: r["ta"])
        bilan = dict(quoi="bilan", plan=self.plan, distance=distance, equipe=self.a.equipe, points=len(pts), vues=len(grille + fin), ta=pire["ta"],
                     pt=pire["pt"], ang=pire["ang"], grille=pires[0]["ta"], au_dela=sum(r["ta"] > 0.9 for r in grille + fin),
                     tas=min(int(float(x)) for x in self.tas), quatre=min(r["equipe"] for r in grille + fin), cadence=p.r32(CADENCE) - a,
                     duree=round(time.time() - t0))
        self.noter(**bilan)
        print(json.dumps(bilan, ensure_ascii=False), flush=True)

    def user(self, part):
        """Retire part des PV de chaque ennemi touchable ; à zéro, pose le bit « mort » comme boss.py. Rend les PV restants."""
        p, reste, moi = self.p, [], {self.joueur(k) for k in range(4)}
        for o, f in self.B.dc_monstres(p, self.joueur()):
            if o in moi:
                continue
            pv, e = p.r32(o + self.B.DC["pv"]) & 0xFFFF, p.r32(o + 0x34)
            n = max(0, pv - max(1, int(f["pvmax"] * part)))
            if e & 0x40800:                                  # déjà mort, ou intouchable pour l'instant
                n = pv
            elif n == 0 and not self.plan.startswith("13:"):     # Olga Flow : le contrôleur finit lui-même chaque forme (doc 313)
                p.w32(o + 0x34, e | 0x800)
            if n != pv:
                self.B.dc_ecrire(p, o + self.B.DC["pv"], struct.pack("<H", n))
            reste.append(n)
        return reste

    def salle2(self):
        """Olga Flow, forme 1 morte : laisser le jeu emmener l'équipe en salle 2, toucher l'âme qui tourne (190 à 270 du centre,
        doc 313c), attendre la forme 2. Sans prise de vue : tenir le joueur le ramènerait en salle 1."""
        p = self.p
        p.images(900)
        for k in range(60):
            if self.pos(self.joueur())[0] > -5000:
                p.images(120)
                continue
            if any(p.r32(o + self.B.DC["pv"]) & 0xFFFF for o, _f in self.B.dc_monstres(p, self.joueur())
                   if o not in {self.joueur(n) for n in range(4)}):
                self.noter(quoi="forme2", plan=self.plan, essais=k)
                p.images(600)
                return
            self.B.dc_ecrire(p, self.joueur() + self.B.DC["pos"], struct.pack("<3f", -10000.0, 10.0, 190.0 + 20 * (k % 5)))
            p.images(200)
        raise self.P.Panne("Olga Flow : la forme 2 n'est pas venue")

    def combat(self, salles, t0, distance):
        """Le combat du début à la fin : à chaque tour, huit directions, de l'endroit où le jeu a mis le joueur ou du centre de la
        salle la plus proche ; les PV des ennemis baissent de tour en tour. Une photo à chaque record au-dessus de 0,6."""
        p, vues, record = self.p, [], 0.6
        base = tenu = self.pos(self.joueur())
        for t in range(self.a.combat):
            p.images(60)
            ici = self.pos(self.joueur())
            if math.dist(ici[::2], tenu[::2]) > 100:
                base = ici
            q = (base[0], ici[1], base[2])
            if t % 3 == 2:
                c = min((s["pos"] for s in salles.values()), key=lambda c: math.dist(c[::2], q[::2]))
                q = (c[0], q[1], c[2]) if math.dist(c[::2], q[::2]) < 600 else q
            tenu = q
            pv = self.user(0 if t < 4 else 2.5 / self.a.combat if self.plan.startswith("13:") else 1.5 / self.a.combat)
            if self.plan.startswith("13:") and pv and not any(pv) and q[0] > -5000:
                self.salle2()
                continue
            for v in self.vues([q], [k * 0x2000 for k in range(8)], f"tour {t}"):
                vues.append(v)
            m = max(vues[-8:], key=lambda v: v["ta"])
            self.noter(quoi="tour", plan=self.plan, tour=t, ta=m["ta"], pv=pv, pt=list(q))
            if m["ta"] > record:
                record = m["ta"]
                self.tenir(q, m["ang"], 30)
                pathlib.Path(p.photo("ta340")).replace(self.a.sortie / f"{self.a.nom}-{self.plan.replace(':', '-')}-tour{t:02}-{record:.3f}.png")
            if p.r32(self.V.ETAGE) != int(self.plan.split(":")[0]):
                break
        pire = max(vues, key=lambda v: v["ta"])
        bilan = dict(quoi="bilan", plan=self.plan, distance=distance, equipe=self.a.equipe, points=len(vues) // 8, vues=len(vues), ta=pire["ta"],
                     pt=pire["pt"], ang=pire["ang"], grille=pire["ta"], au_dela=sum(v["ta"] > 0.9 for v in vues), tas=min(int(float(x)) for x in self.tas),
                     quatre=min(v["equipe"] for v in vues), duree=round(time.time() - t0))
        self.noter(**bilan)
        print(json.dumps(bilan, ensure_ascii=False), flush=True)

    def tout(self, plans):
        self.sonde = construire(self.a.sortie / self.a.nom)
        with self.P.Partie(str(self.a.image), f"ta340-{self.a.nom}", self.a.ecran, self.a.coeurs) as p:
            self.ouvrir(p)
            if self.a.quete:
                self.prendre(self.a.quete)
            for q in plans:
                try:
                    (self.etage_quete if self.a.quete else self.etage)(*q)
                except self.P.Panne as e:
                    self.noter(quoi="panne", plan=self.plan, erreur=str(e))
                    print("PANNE", self.plan, e, flush=True)


def bilan(noms):
    for n in noms:
        for l in open(n, encoding="utf-8"):
            r = json.loads(l)
            if r["quoi"] == "bilan":
                print(f"{r['plan']:11} {r['equipe']:7} TA {r['ta']:.3f} (grille {r['grille']:.3f}) en {r['pt']} angle {r['ang']:#x} ; > 0,9 : {r['au_dela']}"
                      f"/{r['vues']} ; tas {r['tas'] // 1024} Ko ; distance {r['distance']:.0f} ; {r['quatre']} personnages")
            elif r["quoi"] == "panne":
                print(f"{r['plan']:11} PANNE {r['erreur']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plans", nargs="*")
    ap.add_argument("--image", type=pathlib.Path)
    ap.add_argument("--sortie", type=pathlib.Path)
    ap.add_argument("--nom", default="ta")
    ap.add_argument("--ecran", type=int, default=95)
    ap.add_argument("--coeurs", default="4-9")
    ap.add_argument("--equipe", choices=EQUIPES, default="lourde")
    ap.add_argument("--points", type=pathlib.Path)
    ap.add_argument("--fin", type=int, default=5)
    ap.add_argument("--distance", type=float)
    ap.add_argument("--comparer", type=float, metavar="D", help="photos à la distance de la carte et à D, au lieu du volume")
    ap.add_argument("--photos", action="store_true", help="une photo par point et par quart de tour, au lieu du volume")
    ap.add_argument("--combat", type=int, default=0, metavar="N", help="arène de boss : N tours pendant le combat")
    ap.add_argument("--quete", help="quête hors ligne de l'épisode 2 (nom du menu, ex. labo423) ; les plans sont alors ses étages")
    ap.add_argument("--liste", action="store_true")
    ap.add_argument("--bilan", nargs="+")
    a = ap.parse_args()
    if a.bilan:
        return bilan(a.bilan)
    if not a.image:
        ap.error("--image")
    img = Image(a.image)
    if a.liste:
        for e in range(len(img.table)):
            for v, r, n, _e, m in img.jeux(e):
                print(f"{e}:{v}:{r}  {n}  ({m})")
        return None
    if not a.sortie or not a.plans or REPO in a.sortie.resolve().parents:
        ap.error("plans et --sortie (hors du dépôt) attendus")
    a.sortie.mkdir(parents=True, exist_ok=True)
    a.image = a.image.resolve()
    return Mesure(a, img).tout([tuple(int(x, 0) for x in q.split(":")) for q in a.plans])


if __name__ == "__main__":
    sys.exit(main())
