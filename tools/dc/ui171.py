#!/usr/bin/env python3
"""GameCube combat interface in PSO Ver.2 (phase 171, docs/dc/284-interface-combat-gc.md): art.

Two textures are added to F256_HYOUJI.PRS, after the eleven of the DC game (other textures: same bytes).
  11 b256_mainmenu   the GameCube sheet as it is: player plate, radar frame, team plate, HP/TP/Lv labels;
  12 ui171_palette   made from f256_hyouji_a and _c (GC): the three hexagons over their two outlines, the action and
                     R/L plates, the screen corner. The hexagons take the colours of the DC buttons, left to right
                     X yellow, A red, B blue (GC: B red, A green, X white).
In f256_hyouji_b (texture 1, palette of phase 159), the menu bars, selection glows and condition icons become the GC ones.
Both added textures are VQ, so they need no palette (the console's 1024 entries are in use).
Outputs hold game data: keep them out of the repository.
"""
import pathlib
import struct
import sys

EP2 = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(EP2 / "tools"))
from convert import gvr, prs, pvr  # noqa: E402

N_DC, SIDE, ARGB4444 = 11, 256, 2
NAMES = ["b256_mainmenu", "ui171_palette"]
HEX = (0, 0, 150, 107)                   # place in texture 12, as in f256_hyouji_c
OUTLINES = [((0, 108), (13, 0)), ((93, 108), (45, 53))]        # f256_hyouji_c -> over the hexagons (GC 802433B4)
PLATE = (91, 54)
# texture 12 <- f256_hyouji_a: action plates 0 (talk), 1 (page), 2 (join a photon blast), then R and L
PLATES = [((0, 0), (0, 110)), ((0, 56), (92, 110)), ((0, 112), (0, 165)), ((92, 0), (152, 0)), ((92, 56), (152, 55))]
CORNER = ((0, 163, 71, 83), (184, 110))                        # f256_hyouji_c
YELLOW, RED, BLUE = (1.0, 0.9, 0.0), (1.0, 0.2, 0.2), (0.3, 0.45, 1.0)


def gc_sheets(gc):
    """RGBA pixels of the GameCube textures, by name."""
    gc = pathlib.Path(gc)
    arc = gvr.read_gvm(prs.decompress((gc / "f256_hyouji.prs").read_bytes()))
    names = [e["name"] for e in arc.entries]
    out = {}
    for n, p in (("f256_hyouji_a", "f256_hyouji_a.gvp"), ("f256_hyouji_c", "f256_hyouji_c.GVP"),
                 ("b256_mainmenu", "b256_mainmenu.GVP"),
                 ("f256_hyouji_b", "f256_hyouji_b.GVP")):
        w, h, px = gvr.to_rgba_levels(arc.textures[names.index(n)], gvr.parse_gvpl((gc / p).read_bytes()), 1)[0]
        if (w, h) != (SIDE, SIDE):
            raise SystemExit(f"{n} : {w} x {h}")
        out[n] = [[tuple(px[4 * (y * w + x):4 * (y * w + x) + 4]) for x in range(w)] for y in range(h)]
    return out


def recolour(p):
    """One pixel of the three hexagons: the GC button colour becomes the DC one; cyan border and black stay."""
    r, g, b, a = p
    if r > 1.3 * max(g, b):
        v, to = r, YELLOW
    elif g > 1.4 * b and g > 1.4 * r:
        v, to = g * 1.6, RED
    elif max(p[:3]) - min(p[:3]) < 24:
        v, to = max(p[:3]) * 1.1, BLUE
    else:
        return p
    return tuple(min(255, round(v * t)) for t in to) + (a,)


def over(top, under):
    a, b = top[3] / 255, under[3] / 255 * (1 - top[3] / 255)
    if a + b == 0:
        return 0, 0, 0, 0
    return tuple(round((t * a + u * b) / (a + b)) for t, u in zip(top[:3], under[:3])) + (round(255 * (a + b)),)


def palette_sheet(src):
    a, c = src["f256_hyouji_a"], src["f256_hyouji_c"]
    out = [[(0, 0, 0, 0)] * SIDE for _ in range(SIDE)]

    def blit(s, sx, sy, w, h, dx, dy):
        for y in range(h):
            for x in range(w):
                out[dy + y][dx + x] = over(s[sy + y][sx + x], out[dy + y][dx + x])
    for (sx, sy), (dx, dy) in OUTLINES:
        blit(c, sx, sy, *PLATE, dx, dy)
    x0, y0, x1, y1 = HEX
    for y in range(y0, y1):
        for x in range(x0, x1):
            out[y][x] = over(recolour(c[y][x]), out[y][x])
    for (sx, sy), (dx, dy) in PLATES:
        blit(a, sx, sy, *PLATE, dx, dy)
    (sx, sy, w, h), (dx, dy) = CORNER
    blit(c, sx, sy, w, h, dx, dy)
    return out


def flat(rows):
    return bytes(v for r in rows for p in r for v in p)


def encode(rows):
    return pvr.encode_vq(SIDE, SIDE, flat(rows), ARGB4444)


def add_textures(sheet_prs, textures):
    """F256_HYOUJI.PRS with the textures after its own."""
    old = prs.decompress(sheet_prs)
    arc = pvr.read_pvm(old)
    if len(arc.entries) != N_DC or any(t != "PVRT" for t, _ in arc.chunks):
        raise SystemExit(f"F256_HYOUJI : {len(arc.entries)} textures")
    ids = [e["gbix"] for e in arc.entries]
    for k, (name, tex) in enumerate(zip(NAMES, textures)):
        gbix = max(ids) + 0x100 + k
        arc.entries.append({"id": N_DC + k, "name": name, "fmt": bytes([tex.pixfmt, tex.datafmt]),
                            "dims": pvr.dims_code(tex.w, tex.h), "gbix": gbix})
        arc.chunks.append(("PVRT", pvr.build_pvrt(tex)))
    used = 12 + pvr._entry_size(arc.flags) * len(arc.entries)
    arc.header_pad = bytes(-used % 32)
    new = pvr.write_pvm(arc)
    out = prs.compress(new)
    if prs.decompress(out) != new:
        raise SystemExit("PRS : relecture différente")
    return out


def verify(old_prs, new_prs):
    """Faults of the new file; empty list: the DC textures are the same and the new ones follow."""
    a, b = (pvr.read_pvm(prs.decompress(x)) for x in (old_prs, new_prs))
    bad = []
    if len(b.entries) != N_DC + len(NAMES) or [e["name"] for e in b.entries[N_DC:]] != NAMES:
        bad.append("textures ajoutées")
    if a.chunks != b.chunks[:N_DC]:
        bad.append("textures du jeu changées")
    if [(e["name"], e["gbix"]) for e in a.entries] != [(e["name"], e["gbix"]) for e in b.entries[:N_DC]]:
        bad.append("table des textures changée")
    if len({e["gbix"] for e in b.entries}) != len(b.entries):
        bad.append("numéros de texture en double")
    return bad


def build(sheet_prs, gc):
    src = gc_sheets(gc)
    out = add_textures(sheet_prs, [encode(src["b256_mainmenu"]), encode(palette_sheet(src))])
    bad = verify(sheet_prs, out)
    if bad:
        raise SystemExit(f"interface de combat : {bad}")
    return out


RADAR = "/PSO/RADERMAPFRAME.PVM"


def compass(gc):
    """The two 32 x 32 textures of the GC compass: base, then needle (additive on GC: black becomes transparent)."""
    arc = gvr.read_gvm((pathlib.Path(gc) / "RaderMapFrame.GVM").read_bytes())
    if [e["name"] for e in arc.entries] != ["f032_houi", "f032_houibase"]:
        raise SystemExit("RaderMapFrame.GVM inattendu")
    needle, base = (bytes(gvr.to_rgba_levels(t, None, 1)[0][2]) for t in arc.textures)
    out = bytearray()
    for i in range(0, len(needle), 4):
        a = max(needle[i:i + 3])
        out += bytes(round(v * 255 / a) if a else 0 for v in needle[i:i + 3]) + bytes([a])
    return [pvr.encode_16(32, 32, bytes(b), ARGB4444) for b in (base, out)]


def build_radar(pvm, gc):
    """RaderMapFrame.PVM with the GC compass after the two DC textures."""
    arc = pvr.read_pvm(pvm)
    if len(arc.entries) != 2:
        raise SystemExit(f"RaderMapFrame.PVM : {len(arc.entries)} textures")
    old = list(arc.chunks)
    for k, (name, tex) in enumerate(zip(("f032_houibase", "f032_houi"), compass(gc))):
        arc.entries.append({"id": 2 + k, "name": name, "fmt": bytes([tex.pixfmt, tex.datafmt]),
                            "dims": pvr.dims_code(tex.w, tex.h), "gbix": 0x200D00 + k})
        arc.chunks.append(("PVRT", pvr.build_pvrt(tex)))
    used = 12 + pvr._entry_size(arc.flags) * len(arc.entries)
    arc.header_pad = bytes(-used % 32)
    new = pvr.write_pvm(arc)
    if pvr.read_pvm(new).chunks[:2] != old:
        raise SystemExit("RaderMapFrame.PVM : textures du jeu changées")
    return new


# ---- f256_hyouji_b: same places on both discs, so the game's code does not change ------------------------------
BARS = (98, 125, 152)                    # normal, selected, confirmed: 160 x 27 on the DC, 80 x 27 stretched on GC
ICONS = (0, 180, 160, 58)                # conditions
GLOWS = [((151, 57), (194, 48)), ((151, 76), (194, 67))]       # f256_hyouji_c -> selected line, 48 x 18, additive
T_MAIN, FIRST, ROOM = 1, 16, 240


def argb4(p):
    r, g, b, a = [(v * 15 + 127) // 255 for v in p]
    return a << 12 | r << 8 | g << 4 | b


def menu_pixels(src):
    """{(x, y): ARGB4444} of the changed texels."""
    b, c, out = src["f256_hyouji_b"], src["f256_hyouji_c"], {}
    for top in BARS:
        for y in range(top, top + 27):
            for x in range(160):         # GC 80286D84: 40 left, the middle 20..60 over 80, 40 right
                sx = x if x < 40 else x - 80 if x >= 120 else 20 + (x - 40) // 2
                out[x, y] = argb4(b[y][sx])
    x0, y0, w, h = ICONS
    out.update({(x, y): argb4(b[y][x]) for y in range(y0, y0 + h) for x in range(x0, x0 + w)})
    for (sx, sy), (dx, dy) in GLOWS:
        out.update({(dx + x, dy + y): argb4(c[sy + y][sx + x]) for y in range(18) for x in range(48)})
    return out


def build_menus(sheet_prs, shop_pvp, gc, ui159):
    """(F256_HYOUJI.PRS, F128_SHOPWINDOW.PVP, colours used) ; input: the files of phase 159."""
    sheet, pal, new = ui159.Sheet(prs.decompress(sheet_prs)), ui159.read_pvp(shop_pvp), menu_pixels(gc_sheets(gc))
    want = [[new.get((x, y), pal[v]) for x, v in enumerate(row)] for y, row in enumerate(sheet.grid(T_MAIN))]
    cols = sorted({c for row in want for c in row})
    if len(cols) > ROOM:
        raise SystemExit(f"f256_hyouji_b : {len(cols)} couleurs pour {ROOM} places")
    index = {c: FIRST + i for i, c in enumerate(cols)}
    for y, row in enumerate(want):
        for x, c in enumerate(row):
            sheet.put(T_MAIN, x, y, index[c])
    pal = pal[:FIRST] + cols + [0] * (ROOM - len(cols))
    if [[pal[v] for v in row] for row in sheet.grid(T_MAIN)] != want:
        raise SystemExit("f256_hyouji_b : relecture différente")
    return prs.compress(bytes(sheet.b)), ui159.write_pvp(shop_pvp, pal), len(cols)
