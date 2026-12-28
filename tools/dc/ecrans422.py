#!/usr/bin/env python3
"""Phase 422 (docs/dc/532-ecrans-titre-creation.md) : images des écrans de titre, de menus et de création du GC.

Fichiers du disque réécrits (mêmes noms ; le code est dans ext/ecrans422) :
- S256_1ST_TITLE : fond du GC (sans sa ligne légale), le même percé d'hexagones, cercles, logo « EPISODE I&II » et
  « DREAMCAST EDITION » (demande de l'utilisateur) ; f256_ad reste celle du DC, avec la ligne légale du DC en plus ;
- F256_AD_PIC : quadrillage du GC et cinq images des cercles de code (f256_backtext) ;
- F256_AD_TITLE : les quatre titres orange, dans l'ordre du DC, puis « SELECT EPISODE » (phase 466), sur une seule planche ;
- CCCONSOLE.PVM : hexback0 à 5, et les hexagones et cadres bleus de y256_cc04, en turquoise ;
- ADDRAWLINETASK.PRS : jeu de filets 3 (que le jeu ne crée jamais) remplacé par les jeux 8 et 9 du GC.
"""
import base64
import pathlib
import struct
import sys
import zlib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from convert import gvr, prs, pvr                                                              # noqa: E402

P = "PSO/"
F1555, F565, F4444 = 0, 1, 2
GBIX = 0x0C422000
# « DREAMCAST EDITION », 250 x 14, niveaux de gris : dessiné avec Liberation Serif Bold (licence OFL), rien du disque
MOTIF = (250, 14, (HERE / "edition422.txt"))
EDITION = (127, 232)                                   # place dans la planche du logo (512 x 256)
LOGO_Y, LOGO_X = 61, 64                                # place du logo à l'écran (GC 803352C0)
LEGAL_DC = (344, 428, 280, 22)                         # ligne légale du DC, dans son fond
LEGAL_GC = ((92, 426, 210, 22), (340, 426, 290, 22))   # celle du GC, à effacer
LEGAL_ATLAS = 160                                      # f256_ad : deux rangées de 256 x 22 à partir d'ici


def fail(msg):
    raise SystemExit(f"phase 422 : {msg}")


class Image:
    def __init__(self, w, h, d=None):
        self.w, self.h, self.d = w, h, bytearray(d) if d is not None else bytearray(4 * w * h)

    def coupe(self, x, y, w, h):
        r = Image(w, h)
        for j in range(h):
            k = 4 * ((y + j) * self.w + x)
            r.d[4 * j * w:4 * (j + 1) * w] = self.d[k:k + 4 * w]
        return r

    def pose(self, im, x, y):
        for j in range(im.h):
            k = 4 * ((y + j) * self.w + x)
            self.d[k:k + 4 * im.w] = im.d[4 * j * im.w:4 * (j + 1) * im.w]
        return self


def lire_gvm(chemin):
    b = chemin.read_bytes()
    a = gvr.read_gvm(b if chemin.suffix == ".GVM" else prs.decompress(b))
    return {e["name"]: Image(*gvr.to_rgba_levels(t)[0]) for e, t in zip(a.entries, a.textures)}


def lire_pvm(b):
    a = pvr.read_pvm(b)
    return a, {e["name"]: Image(*pvr.to_rgba(pvr.parse_pvrt(t))) for e, t in zip(a.entries, a.textures())}


# ---- fond de l'écran de titre --------------------------------------------------------------------------------------
def places():
    """Les huit morceaux d'un fond de 640 x 512 : colonnes de 256, 256 et 128 points."""
    return [(256 * (i >> 1), 256 * (i & 1), 256) if i < 4 else (512, 128 * (i - 4), 128) for i in range(8)]


def assemble(t, nom):
    im = Image(640, 512)
    for i, (x, y, c) in enumerate(places()):
        p = t[f"{nom}{i + 1:02d}"]
        if (p.w, p.h) != (c, c):
            fail(f"{nom}{i + 1:02d} : {p.w} x {p.h}")
        im.pose(p, x, y)
    return im


def lum(d, k):
    return (d[k] * 2 + d[k + 1] * 5 + d[k + 2]) >> 3


def efface(im, modele):
    """Efface la ligne légale : ses points, trouvés dans modele, sont repris un peu plus haut dans l'image."""
    for x0, y0, w, h in LEGAL_GC:
        m = {(x, y) for y in range(y0, y0 + h) for x in range(x0, x0 + w) if lum(modele.d, 4 * (y * 640 + x)) > 70}
        m = {(x + i, y + j) for x, y in m for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2)}
        avant = bytes(im.d)
        for x, y in m:                                 # le même décor, 28 points plus haut (deux rangées de code)
            k = 4 * (y * 640 + x)
            im.d[k:k + 3] = avant[k - 4 * 640 * 28:k - 4 * 640 * 28 + 3]
    return im


def motif():
    w, h, f = MOTIF
    d = zlib.decompress(base64.b64decode(f.read_text()))
    if len(d) != w * h:
        fail("edition422.txt : taille")
    return w, h, d


def etale(w, h, d, r):
    """Le motif élargi de r points (maximum des voisins, coins adoucis) ; rend (w + 2r, h + 2r, données)."""
    W, H = w + 2 * r, h + 2 * r
    o = bytearray(W * H)
    for y in range(h):
        for x in range(w):
            v = d[y * w + x]
            if v:
                for j in range(-r, r + 1):
                    for i in range(-r, r + 1):
                        q = v if i * i + j * j <= r * r else v // 2 if i * i + j * j <= r * r + r else 0
                        k = (y + r + j) * W + x + r + i
                        if q > o[k]:
                            o[k] = q
    return W, H, o


def flou(w, h, d, r):
    for pas, n, m in ((1, w, h), (w, h, w)):
        o = bytearray(len(d))
        for j in range(m):
            b = j * (w if pas == 1 else 1)
            for i in range(n):
                s = sum(d[b + pas * k] for k in range(max(0, i - r), min(n, i + r + 1)))
                o[b + pas * i] = s // (2 * r + 1)
        d = o
    return d


def edition_logo(im):
    """Lettres au dégradé rouge et noir de « EPISODE I&II », liseré blanc."""
    w, h, d = motif()
    W, H, c = etale(w, h, d, 1)
    x0, y0 = EDITION
    for y in range(H):
        for x in range(W):
            i = d[(y - 1) * w + x - 1] if 0 < x <= w and 0 < y <= h else 0
            if not c[y * W + x]:
                continue
            t = max(0, y - 1) / (h - 1)
            rouge = (int(232 - 200 * t), int(72 - 60 * t), int(48 - 40 * t))
            k = 4 * ((y0 + y) * im.w + x0 + x)
            a = c[y * W + x]
            for n in range(3):
                v = (rouge[n] * i + 255 * (255 - i)) // 255
                im.d[k + n] = (v * a + im.d[k + n] * (255 - a)) // 255
            im.d[k + 3] = max(im.d[k + 3], a)
    return im


def edition_lueur(im):
    """La lueur bleue que le fond du GC porte sous chaque mot du logo."""
    w, h, d = motif()
    m = 10
    W, H = w + 2 * m, h + 2 * m
    g = bytearray(W * H)
    for y in range(h):
        g[(y + m) * W + m:(y + m) * W + m + w] = d[y * w:(y + 1) * w]
    g = flou(W, H, flou(W, H, etale(W - 6, H - 6, bytes(b for y in range(H - 6) for b in g[(y + 3) * W + 3:(y + 3) * W + W - 3]), 3)[2], 3), 3)
    x0, y0 = LOGO_X + EDITION[0] + 1 - m, LOGO_Y + EDITION[1] + 1 - m
    for y in range(H):
        for x in range(W):
            v = min(255, g[y * W + x] * 5 // 4)
            k = 4 * ((y0 + y) * im.w + x0 + x)
            for c, t in enumerate((70, 170, 255)):
                im.d[k + c] = max(im.d[k + c], t * v // 255)
    return im


def titre(pvm, gc):
    a, dc = lire_pvm(pvm)
    noms = [e["name"] for e in a.entries]
    if noms != [f"s256_1st_title{i:02d}" for i in range(1, 9)] + ["f256_psotitle", "f256_ad"]:
        fail(f"S256_1ST_TITLE : textures {noms}")
    t = lire_gvm(gc / "Title_eng.prs")
    fond = assemble(t, "s256_1st_title")
    perce = assemble(t, "f256_titlealpha")
    modele = Image(640, 512, fond.d)
    fond, perce = (edition_lueur(efface(i, modele)) for i in (fond, perce))
    logo = Image(512, 256).pose(t["f256_psotitle"], 0, 0).pose(t["f256_psotitle02"], 256, 0)
    edition_logo(logo)
    mots = dc["f256_ad"]
    x, y, w, h = LEGAL_DC
    leg = assemble(dc, "s256_1st_title").coupe(x, y, w, h)
    for k in range(0, len(leg.d), 4):                  # texte blanc sur noir : la planche se dessine en additif
        v = max(0, min(255, (lum(leg.d, k) - 110) * 2))
        leg.d[k:k + 4] = bytes((v, v, v, 255))
    for j in range(2):
        c = Image(256, h, bytes((0, 0, 0, 255)) * (256 * h)).pose(leg.coupe(256 * j, 0, min(256, w - 256 * j), h), 0, 0)
        if any(mots.coupe(0, LEGAL_ATLAS + j * h, 256, h).d[3::4]):
            fail("f256_ad : place de la ligne légale occupée")
        mots.pose(c, 0, LEGAL_ATLAS + j * h)
    vq = lambda im, f: pvr.encode_vq(im.w, im.h, bytes(im.d), f)
    seize = lambda im, f: pvr.encode_16(im.w, im.h, bytes(im.d), f)
    out = [(n, vq(fond.coupe(x, y, c, c), F565)) for n, (x, y, c) in zip(noms, places())]
    out += [("f256_psotitle", seize(logo.coupe(0, 0, 256, 256), F4444)), ("f256_ad", seize(mots, F1555)),
            ("f256_psotitle02", seize(logo.coupe(256, 0, 256, 256), F4444))]
    out += [(f"f256_titlealpha{i + 1:02d}", vq(perce.coupe(x, y, c, c), F4444)) for i, (x, y, c) in enumerate(places())]
    out += [(n, vq(t[n], F565)) for n in ("f512_mahoujin", "f512_mahoujin_b")]
    return pvr.write_pvm(pvr.new_pvm([(n, x, GBIX + i) for i, (n, x) in enumerate(out)], 0x109))


# ---- menus d'avant-partie ------------------------------------------------------------------------------------------
def fond_menus(pvm, gc):
    a, _ = lire_pvm(pvm)
    t = lire_gvm(gc / "f256_ad_pic_2.prs")
    b = lire_gvm(gc / "f256_backtext.prs")
    noms = [e["name"] for e in a.entries]
    if noms != list(t) or list(b) != [f"f256_backtext{i:02d}" for i in range(1, 6)]:
        fail(f"F256_AD_PIC : textures {noms}, {list(t)}, {list(b)}")
    out = list(t.items()) + list(b.items())
    return pvr.write_pvm(pvr.new_pvm([(n, pvr.encode_vq(i.w, i.h, bytes(i.d), F565), GBIX + 0x40 + k)
                                      for k, (n, i) in enumerate(out)], 0x109))


# titre du DC -> (planche, rangée de 40 points) du GC
TITRES = (("f256_gamedifficulty", "f512_midashi_eng", 2), ("f256_selectmode", "f512_midashi_eng", 4),
          ("f256_selectmemorycard", "f512_midashi_eng_b", 1), ("f256_option", "f512_midashi_eng", 3))
EPISODE = ("f512_midashi_eng", 1)                       # phase 466 : cinquième rangée (EPISODE_ROW, ext/ecrans422), vide jusque-là


def titres_menus(pvm, gc):
    a, _ = lire_pvm(pvm)
    if [e["name"] for e in a.entries] != [n for n, _, _ in TITRES]:
        fail("F256_AD_TITLE : textures inattendues")
    t = lire_gvm(gc / "f512_midashi_eng.prs")
    im = Image(512, 256)
    for i, (p, r) in enumerate([x[1:] for x in TITRES] + [EPISODE]):
        im.pose(t[p].coupe(0, 40 * r, 512, 40), 0, 40 * i)
    return pvr.write_pvm(pvr.new_pvm([(f"f256_midashi{j}", pvr.encode_16(256, 256, bytes(im.coupe(256 * j, 0, 256, 256).d), F4444),
                                       GBIX + 0x60 + j) for j in range(2)], 0x109))


# ---- création --------------------------------------------------------------------------------------------------------
def console(pvm, gc):
    """Échange direct : mêmes noms, mêmes tailles. y256_cc04 : seulement les deux premières rangées, seules à changer de couleur."""
    a, dc = lire_pvm(pvm)
    t = lire_gvm(gc / "ccconsole_e.GVM")
    for k, e in enumerate(a.entries):
        n = e["name"]
        if n not in t:
            continue
        p = pvr.parse_pvrt(a.textures()[k])
        im = t[n]
        if (im.w, im.h) != (p.w, p.h):
            fail(f"{n} : tailles différentes")
        if n == "y256_cc04":
            im = dc[n].pose(im.coupe(0, 0, 256, 40), 0, 0).pose(im.coupe(0, 40, 128, 42), 0, 40)
        a.chunks[k] = (a.chunks[k][0], pvr.build_pvrt(pvr.encode_16(p.w, p.h, bytes(im.d), p.pixfmt)))
    return pvr.write_pvm(a)


# ---- filets ----------------------------------------------------------------------------------------------------------
LIGNE = 0x2C


def jeux(b, e):
    pay = struct.unpack_from(e + "I", b, len(b) - 16)[0]
    return lambda n: struct.unpack_from(e + "3I", b, pay + 12 * n)


def filets(dc, gc):
    b, g = bytearray(prs.decompress(dc)), prs.decompress(gc)
    n, suite, lignes = jeux(b, "<")(3)
    if n != 13:
        fail(f"filets : jeu 3 du DC de {n} traits")
    k = 0
    for s in (8, 9):
        m, gs, gl = jeux(g, ">")(s)
        for i in range(m):
            avant, idx = struct.unpack_from(">2i", g, gs + 8 * i)
            r = list(struct.unpack_from(">i3fI3fI2f", g, gl + LIGNE * idx))
            r[0] = k + idx
            struct.pack_into("<2i", b, suite + 8 * (k + i), avant if avant < 0 else k + avant, k + idx)
            struct.pack_into("<i3fI3fI2f", b, lignes + LIGNE * (k + idx), *r)
        k += m
    if k != 13:
        fail(f"filets : {k} traits du GC")
    return prs.compress(bytes(b))


def fichiers(lire, gc):
    """{fichier du disque : octets} ; lire(chemin) rend la version déjà modifiée par la chaîne."""
    gc, d = pathlib.Path(gc), lambda n: prs.decompress(lire(P + n))
    return {P + "S256_1ST_TITLE.PRS": prs.compress(titre(d("S256_1ST_TITLE.PRS"), gc)),
            P + "F256_AD_PIC.PRS": prs.compress(fond_menus(d("F256_AD_PIC.PRS"), gc)),
            P + "F256_AD_TITLE.PRS": prs.compress(titres_menus(d("F256_AD_TITLE.PRS"), gc)),
            P + "CCCONSOLE.PVM": console(lire(P + "CCCONSOLE.PVM"), gc),
            P + "ADDRAWLINETASK.PRS": filets(lire(P + "ADDRAWLINETASK.PRS"), (gc / "AdDrawLineTask.prs").read_bytes())}


def configure(gc_dir, zone154, say=print):
    """À appeler après la phase 374 (même fichier CCCONSOLE.PVM)."""
    patch = zone154.PATCH_FILES

    def patchs(iso, dire):
        out = dict(patch(iso, dire)) if patch else {}
        out.update(fichiers(lambda p: out[p] if p in out else iso.read_file("/" + p), gc_dir))
        return out
    zone154.PATCH_FILES = patchs
    say("phase 422 : écrans de titre, de menus et de création du GC")


if __name__ == "__main__":
    raise SystemExit(__doc__)
