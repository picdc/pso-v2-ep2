#!/usr/bin/env python3
"""Phase 374 (docs/dc/474-classes-gc-creation.md) : HUcaseal, FOmar et RAmarl à l'écran de création.

Appelé par tools/dc/classes372.py (option --classes-gc). Produit :
- CCCONSOLE.PVM : une 15e texture, avec les trois portraits du GC (agrandis de 1,6 : même dessin que ceux du DC, à cette taille)
  et les trois noms, montés avec les lettres des noms du DC ;
- TEXT*.PR2 et PR3 : noms de classe 9 à 11 (collection 6) et douze lignes de description (fin de la collection 11), cinq langues ;
- tables374.cpp (dossier de travail) : tables d'images, de textures, de l'hexagone et des hauteurs de caméra.
"""
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from convert import gvr, pvr, text  # noqa: E402

LOAD = 0x8C010000
ORDRE = (0, 1, 2, 9, 3, 11, 4, 5, 10, 6, 7, 8)             # GC, 80464BD0 : quatre classes par type
GC_ORDRE = 0x80464BD0
SPRITES, NB_SPRITES, TEXLIST, STATS, CAMERA = 0x8C326E20, 148, 0x8C326D60, 0x8C292D14, 0x8C30C710
TEXTURE, GBIX = "cs_parts4_256", 0x0C374000
# Hexagone (PV, précision, TD, PT, AC, AD ; 0 à 5) : le GC n'en a pas. Choix à nous, d'après les plafonds et les neuf autres.
HEXAGONE = {9: (4, 4, 0, 0, 4, 3), 10: (2, 2, 4, 4, 1, 2), 11: (3, 5, 2, 2, 4, 2)}
PORTRAITS = {9: ("b256_cm_chara02", 173, 0), 10: ("b256_cm_chara06", 27, 0), 11: ("b256_cm_chara04", 58, 0)}   # x, y au GC
ECHELLE = 1.6
MOTS = {"ext374_texlist": (TEXLIST, (0x8C195EB8, 0x8C195ED8, 0x8C195FD4)), "ext374_sprites": (SPRITES, (0x8C195FD8,)),
        "ext374_hexagone": (STATS, (0x8C197224,)), "ext374_camera": (CAMERA, (0x8C096FF8,)),
        "ext374_panneau": (0x8C196CA4, (0x8C196660,)), "ext374_image_panneau": (0x8C195F18, (0x8C196DD4, 0x8C196EB8, 0x8C197210)),
        "ext374_textes": (0x8C477C80, (0x8C196F74,))}
NOMS = {9: "HUcaseal", 10: "FOmar", 11: "RAmarl"}
LANGUES = ("English", "French", "German", "Spanish", "Japanese")
NB_LIGNES = 347                                          # collection 11 du DC ; les douze lignes suivent
# Textes à nous : l'écran du GC n'a pas de description courte de ces classes.
DESCRIPTIONS = {
    "English": {9: ("HUcaseal = Hunter + Android", "High accuracy and evasion, but", "less attack power than HUcast.", "Cannot use techniques."),
                10: ("FOmar = Force + Human", "Best close-range fighter of the", "male Forces. Strong support and", "light techniques."),
                11: ("RAmarl = Ranger + Human", "High accuracy. Can do recovery", "and support techniques, but has", "a low HP level.")},
    "French": {9: ("HUcaseal = Chasseur + Androïde", "Précision et esquive élevées, mais", "moins puissante que HUcast.", "N'utilise aucune technique."),
               10: ("FOmar = Force + Humain", "Bon en combat rapproché pour une", "Force. Expert en techniques de", "soutien et de lumière."),
               11: ("RAmarl = Ranger + Humain", "Grande précision. Peut utiliser des", "techniques de soin et de soutien,", "mais ses HP sont faibles.")},
    "German": {9: ("HUcaseal = Jäger + Android", "Hohe Genauigkeit und Ausweichkraft,", "aber schwächer als HUcast.", "Beherrscht keine Techniken."),
               10: ("FOmar = Force + Mensch", "Für eine Force gut im Nahkampf.", "Stark bei Hilfs- und", "Lichttechniken."),
               11: ("RAmarl = Ranger + Mensch", "Hohe Genauigkeit. Beherrscht Heil-", "und Hilfstechniken, hat aber", "wenig HP.")},
    "Spanish": {9: ("HUcaseal = Cazador + Androide", "Gran precisión y evasión, pero", "menos fuerza que HUcast.", "No puede usar técnicas."),
                10: ("FOmar = Force + Humano", "Bueno en combate cercano para ser", "Force. Experto en técnicas de", "apoyo y de luz."),
                11: ("RAmarl = Ranger + Humano", "Gran precisión. Puede usar técnicas", "de curación y de apoyo, pero", "tiene pocos HP.")},
    "Japanese": {9: ("HUcaseal　ハンター＋アンドロイド", "命中力と回避力が高いが、", "攻撃力はHUcastに劣る。", "テクニックは使えない。"),
                 10: ("FOmar　フォース＋ヒューマン", "フォースの中では接近戦も得意。", "補助と光のテクニックに", "優れている。"),
                 11: ("RAmarl　レンジャー＋ヒューマン", "命中力が高い。回復と補助の", "テクニックも使えるが、", "HPは低め。")}}


def fail(msg):
    raise SystemExit(f"phase 374 : {msg}")


# ---- textures ----------------------------------------------------------------------------------------------------
class Image:
    def __init__(self, w, h, d=None):
        self.w, self.h, self.d = w, h, bytearray(d or 4 * w * h)

    def px(self, x, y):
        return self.d[4 * (y * self.w + x):4 * (y * self.w + x) + 4] if 0 <= x < self.w and 0 <= y < self.h else b"\0\0\0\0"

    def pose(self, o, x, y):
        for j in range(o.h):
            self.d[4 * ((y + j) * self.w + x):4 * ((y + j) * self.w + x + o.w)] = o.d[4 * j * o.w:4 * (j + 1) * o.w]

    def coupe(self, x0, y0, x1, y1):
        r = Image(x1 - x0, y1 - y0)
        r.d = bytearray(b"".join(bytes(self.px(x, y)) for y in range(y0, y1) for x in range(x0, x1)))
        return r

    def droite(self):
        """Texte vertical (lu de bas en haut) -> horizontal."""
        r = Image(self.h, self.w)
        r.d = bytearray(b"".join(bytes(self.px(y, self.h - 1 - x)) for y in range(self.w) for x in range(self.h)))
        return r

    def debout(self):
        r = Image(self.h, self.w)
        r.d = bytearray(b"".join(bytes(self.px(self.w - 1 - y, x)) for y in range(self.w) for x in range(self.h)))
        return r


def agrandir(im, x0, y0, w, h, e):
    """Fenêtre w x h de l'image agrandie de e, à partir de (x0, y0) de la source ; cubique, couleurs pondérées par l'alpha."""
    def poids(t):
        k = lambda x: ((1.5 * x - 2.5) * x * x + 1) if x < 1 else (((-0.5 * x + 2.5) * x - 4) * x + 2) if x < 2 else 0
        return [k(abs(t - i)) for i in range(-1, 3)]
    r = Image(w, h)
    for y in range(h):
        sy = y0 + (y + .5) / e - .5
        iy = int(sy // 1)
        wy = poids(sy - iy)
        for x in range(w):
            sx = x0 + (x + .5) / e - .5
            ix = int(sx // 1)
            wx, s, a = poids(sx - ix), [0.0] * 3, 0.0
            for j in range(4):
                for i in range(4):
                    p, k = im.px(ix + i - 1, iy + j - 1), wx[i] * wy[j]
                    a += k * p[3]
                    for c in range(3):
                        s[c] += k * p[3] * p[c]
            if a > 0.5:
                r.d[4 * (y * w + x):4 * (y * w + x) + 4] = bytes(min(255, max(0, round(v))) for v in (*(c / a for c in s), a))
    return r


def colle(*parts):
    r = Image(sum(p.w for p in parts), parts[0].h)
    x = 0
    for p in parts:
        r.pose(p, x, 0)
        x += p.w
    return r


def lettres(nom):
    """Noms horizontaux montés avec les lettres du DC ; nom(classe) rend le nom d'une classe du DC, couché."""
    def cote(im, x, gauche):
        if any(im.px(x, y)[3] > 128 for y in range(im.h)):
            fail(f"noms : la colonne {x} n'est pas entre deux lettres")
        return im.coupe(0, 0, x, im.h) if gauche else im.coupe(x, 0, im.w, im.h)
    huc, ram, rac, fom = (nom(c) for c in (2, 3, 5, 6))
    return {9: colle(cote(huc, 29, True), cote(rac, 28, False)), 10: cote(fom, 66, True), 11: colle(ram, cote(fom, 66, False))}


def sprites_dc(exe):
    a = SPRITES - LOAD
    return [struct.unpack_from("<10h", exe, a + 20 * k) for k in range(NB_SPRITES)]


PLACE_NOMS = {9: (241, 0, 93), 10: (241, 94, 66), 11: (241, 161, 73)}      # x, y, hauteur dans la texture neuve


def sprites_neufs():
    """Trois par classe : portrait (60 x 256), bas du portrait (60 x 64), nom."""
    out = []
    for i, c in enumerate(NOMS):
        x, y, h = PLACE_NOMS[c]
        out += [(60, 256, 0, 0, 60 * i, 0, 60 * i + 60, 255, 14, 0), (60, 64, 0, 0, 180, 64 * i, 240, 64 * i + 64, 14, 0),
                (14, h, 7, h, x, y, x + 14, y + h, 14, 0)]
    return out


def texture(exe, pvm, gvm):
    """Image 256 x 256 des trois classes."""
    b = pvr.read_pvm(pvm)
    w, h, d = pvr.to_rgba(pvr.parse_pvrt(b.textures()[11]))
    noms, sp = Image(w, h, d), sprites_dc(exe)
    ecrits = lettres(lambda c: noms.coupe(*sp[64 + c][4:8]).droite())
    arc = gvr.read_gvm(gvm)
    im = Image(256, 256)
    for i, c in enumerate(NOMS):
        tex, x, y = PORTRAITS[c]
        g = next(t for t, e in zip(arc.textures, arc.entries) if e["name"] == tex)
        gw, gh, gd = gvr.to_rgba_levels(g, None)[0]
        p = agrandir(Image(gw, gh, gd), x, y, 60, 320, ECHELLE)
        im.pose(p.coupe(0, 0, 60, 256), 60 * i, 0)
        im.pose(p.coupe(0, 256, 60, 320), 180, 64 * i)
        v = ecrits[c].debout()
        x, y, h = PLACE_NOMS[c]
        if (v.w, v.h) != (14, h):
            fail(f"nom de {NOMS[c]} : {v.w} x {v.h}")
        im.pose(v, x, y)
    return im


def console_pvm(exe, pvm, gvm):
    """CCCONSOLE.PVM : les 14 textures d'avant, à l'octet, et la nôtre."""
    b = pvr.read_pvm(pvm)
    if len(b.entries) != 14 or len(b.chunks) != 14 or b.tail:
        fail("CCCONSOLE.PVM : 14 textures attendues")
    im = texture(exe, pvm, gvm)
    t = pvr.encode_16(256, 256, bytes(im.d), 2)
    b.entries.append({"id": 14, "name": TEXTURE, "gbix": GBIX})
    b.chunks.append(("PVRT", pvr.build_pvrt(t)))
    n = 12 + pvr._entry_size(b.flags) * 15
    b.header_pad = bytes(-n % 32)
    return pvr.write_pvm(b)


# ---- textes ------------------------------------------------------------------------------------------------------
def textes(pr2, pr3, langue, w146):
    """PR2 et PR3 d'une langue : noms 9 à 11, puis les descriptions. Le reste garde sa place."""
    ts, info = text.read_pair(pr2, pr3)
    ap = w146.array_pointers(ts)
    if ts.count(6) != 10 or ts.count(11) != NB_LIGNES:
        fail(f"textes {langue} : collections 6 et 11 de {ts.count(6)} et {ts.count(11)} entrées")
    ts.set(6, 9, NOMS[9])
    ts.append(6, NOMS[10])
    ts.append(6, NOMS[11])
    for c in NOMS:
        for l in DESCRIPTIONS[langue][c]:
            ts.append(11, l, "cp932" if langue == "Japanese" else "latin-1")
    w146.remap_array_pointers(ts, ap)
    return text.write_pair(ts, info["seed_pr2"], info["seed_pr3"])


def fichiers(lire, gc_dir, exe, w146):
    """{fichier du disque: octets} ; lire(chemin) rend la version déjà modifiée par la chaîne."""
    out = {"PSO/CCCONSOLE.PVM": console_pvm(exe, lire("PSO/CCCONSOLE.PVM"), (pathlib.Path(gc_dir) / "ccconsole_e.GVM").read_bytes())}
    for l in LANGUES:
        p = f"PSO/TEXT{l.upper()}.PR"
        out[p + "2"], out[p + "3"] = textes(lire(p + "2"), lire(p + "3"), l, w146)
    return out


# ---- tables ------------------------------------------------------------------------------------------------------
def source(exe, dol, lire):
    if struct.unpack(">12I", lire(dol, GC_ORDRE, 48)) != ORDRE:
        fail("ordre des classes du GC : autre que prévu")
    rd = lambda a, n: exe[a - LOAD:a - LOAD + n]
    cam = rd(CAMERA, 72)
    k = dol.find(struct.pack(">18f", *struct.unpack("<18f", cam)))
    if k < 0 or dol.find(dol[k:k + 72], k + 1) >= 0:
        fail("hauteurs de caméra du GC introuvables")
    cam += struct.pack("<6f", *struct.unpack_from(">6f", dol, k + 72))
    hexa = rd(STATS, 9 * 24) + b"".join(struct.pack("<6i", *HEXAGONE[c]) for c in NOMS)
    sp = b"".join(struct.pack("<10h", *s) for s in sprites_dc(exe) + sprites_neufs())
    L = ["// Généré par tools/dc/creation374.py (phase 374) à partir des disques : dossier de travail, jamais versionné.", 'extern "C" {']
    for nom, b in (("ext374_camera", cam), ("ext374_hexagone", hexa), ("ext374_sprites", sp),
                   ("ext374_ordre", struct.pack("<12I", *ORDRE))):
        w = struct.unpack(f"<{len(b) // 4}I", b)
        L += [f"unsigned long {nom}[{len(w)}] = {{"] + ["    " + ", ".join(f"0x{x:X}" for x in w[i:i + 10]) + "," for i in range(0, len(w), 10)] + ["};"]
    tex = struct.unpack("<I", rd(TEXLIST, 4))[0]
    noms = [struct.unpack("<3I", rd(tex + 12 * i, 12)) for i in range(14)]
    if struct.unpack("<I", rd(TEXLIST + 4, 4))[0] != 14 or any(a or b for _n, a, b in noms):
        fail("liste de textures de l'écran inattendue")
    L += ["void *ext374_textures[45] = {"] + [f"    (void *)0x{n:X}, 0, 0," for n, _a, _b in noms] + [f'    "{TEXTURE}", 0, 0,', "};",
          "void *ext374_texlist[2] = { ext374_textures, (void *)15 };"]
    return "\n".join(L + ["}"]) + "\n"


if __name__ == "__main__":
    raise SystemExit(__doc__)
