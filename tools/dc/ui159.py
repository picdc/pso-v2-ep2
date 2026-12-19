#!/usr/bin/env python3
"""Rounded window frames of PSO Ep1&2 in PSO Ver.2 (phase 159, docs/dc/261-ui-arrondie.md).

The shape of a window frame is in a texture, not in the code (docs/12 §2). Three files and one byte change:
  F256_HYOUJI.PRS     texture 1 (f256_hyouji_b): the 96 x 96 square at (0,0) becomes the GameCube one; every index
                      moves to 16..255. Texture 10 (f128_shopwindow): same square. Other textures: same bytes.
  F128_SHOPWINDOW.PVP 16 -> 256 entries, loaded at 0x300 by the game as before: 0..15 texture 10, 16..255 texture 1.
  DP_ADDRESS.JPN      8C0DB44C: mov #16,r5 -> mov #48,r5 (palette bank of texture 1: 0x100 -> 0x300).

Commands:
  python3 -I tools/dc/ui159.py build --cdi IN_EP.cdi --gc GC_FILES_DIR --gdi DIR [--work DIR]
  python3 -I tools/dc/ui159.py check --cdi IN_EP.cdi --gc GC_FILES_DIR --gdi DIR/disc.gdi
Outputs hold game data: keep them out of the repository.
"""
import argparse
import hashlib
import importlib.util
import os
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parent.parent
sys.path.insert(0, str(EP2 / "tools"))
from convert import gvr, prs, pvr  # noqa: E402

LOAD = 0x8C010000
BANK_AT, BANK_OLD, BANK_NEW = 0x8C0DB44C, 0xE510, 0xE530        # mov #16,r5 ; mov #48,r5
EXE_SHA1 = "cf11fa9ec31cd363cb47f11c0bb62f084fa4ce19"
SHEET, SHOP_PVP, MAIN_PVP = "/PSO/F256_HYOUJI.PRS", "/PSO/F128_SHOPWINDOW.PVP", "/PSO/F256_HYOUJI_A.PVP"
SIDE = 96                                # frame square, both games
T_MAIN, T_SHOP = 1, 10
NAMES = {T_MAIN: "f256_hyouji_b", T_SHOP: "f128_shopwindow"}


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def tw(x, y):
    """Twiddled index of a texel (square texture)."""
    r = 0
    for i in range(10):
        r |= ((y >> i) & 1) << (2 * i) | ((x >> i) & 1) << (2 * i + 1)
    return r


def read_pvp(b):
    """PVPL: ARGB4444 entries."""
    n, = struct.unpack_from("<H", b, 14)
    if b[:4] != b"PVPL" or b[8] != 2 or struct.unpack_from("<I", b, 4)[0] != 8 + 2 * n or len(b) < 16 + 2 * n:
        raise SystemExit("palette PVP inattendue")
    return list(struct.unpack_from(f"<{n}H", b, 16))


def write_pvp(head, pal):
    return head[:4] + struct.pack("<I", 8 + 2 * len(pal)) + head[8:14] + struct.pack(f"<{1 + len(pal)}H", len(pal), *pal)


class Sheet:
    """Decompressed PVM; texels of the paletted textures, read and written in place."""

    def __init__(self, data):
        self.b = bytearray(data)
        self.names = [e["name"] for e in pvr.read_pvm(data).entries]
        self.at, o = [], 8 + struct.unpack_from("<I", data, 4)[0]
        while o + 8 <= len(data):
            size, = struct.unpack_from("<I", data, o + 4)
            if data[o:o + 4] == b"PVRT":
                self.at.append((o + 16, data[o + 9], *struct.unpack_from("<HH", data, o + 12), o + 8 + size))
            o += 8 + size
        if len(self.at) != len(self.names):
            raise SystemExit(f"PVM : {len(self.at)} textures pour {len(self.names)} noms")

    def bits(self, t):
        return {5: 4, 7: 8}[self.at[t][1]]

    def get(self, t, x, y):
        o, i = self.at[t][0], tw(x, y)
        return self.b[o + i] if self.bits(t) == 8 else (self.b[o + (i >> 1)] >> (4 * (i & 1))) & 15

    def put(self, t, x, y, v):
        o, i = self.at[t][0], tw(x, y)
        if self.bits(t) == 8:
            self.b[o + i] = v
        else:
            s = 4 * (i & 1)
            self.b[o + (i >> 1)] = self.b[o + (i >> 1)] & ~(15 << s) & 255 | v << s

    def grid(self, t):
        w, h = self.at[t][2:4]
        return [[self.get(t, x, y) for x in range(w)] for y in range(h)]


def gc_frame(gc):
    """96 x 96 ARGB4444 values of the GameCube frame."""
    gc = pathlib.Path(gc)
    arc = gvr.read_gvm(prs.decompress((gc / "f256_hyouji.prs").read_bytes()))
    i = [e["name"] for e in arc.entries].index(NAMES[T_MAIN])
    pal = gvr.parse_gvpl((gc / "f256_hyouji_b.GVP").read_bytes())
    w, _h, px = gvr.to_rgba_levels(arc.textures[i], pal, 1)[0]

    def q(o):
        r, g, b, a = [(px[o + k] * 15 + 127) // 255 for k in range(4)]
        return a << 12 | r << 8 | g << 4 | b
    return [[q(4 * (y * w + x)) for x in range(SIDE)] for y in range(SIDE)]


def compose(sheet_prs, main_pvp, shop_pvp, frame):
    """(new F256_HYOUJI.PRS, new F128_SHOPWINDOW.PVP, facts)."""
    old = Sheet(prs.decompress(sheet_prs))
    for t, n in NAMES.items():
        if old.names[t].lower() != n:
            raise SystemExit(f"texture {t} : {old.names[t]}, attendu {n}")
    new = Sheet(bytes(old.b))
    pal = []
    for t, src, first, room in ((T_SHOP, read_pvp(shop_pvp), 0, 16), (T_MAIN, read_pvp(main_pvp), 16, 240)):
        g = [[src[v] for v in row] for row in old.grid(t)]
        for y in range(SIDE):
            g[y][:SIDE] = frame[y]
        cols = sorted({c for row in g for c in row})
        if len(cols) > room:
            raise SystemExit(f"texture {t} : {len(cols)} couleurs pour {room} places")
        idx = {c: first + i for i, c in enumerate(cols)}
        for y, row in enumerate(g):
            for x, c in enumerate(row):
                new.put(t, x, y, idx[c])
        pal = pal + [0] * (first - len(pal)) + cols
    used = len(pal)
    pal += [0] * (256 - used)
    out = prs.compress(bytes(new.b))
    if prs.decompress(out) != bytes(new.b):
        raise SystemExit("PRS : relecture différente")
    return out, write_pvp(shop_pvp, pal), used


def verify(old_prs, main_pvp, shop_pvp, new_prs, new_pvp, frame):
    """Faults of a composed sheet, seen through the palettes as the console does. Empty list: correct."""
    bad = []
    a, b = Sheet(prs.decompress(old_prs)), Sheet(prs.decompress(new_prs))
    if len(a.b) != len(b.b) or a.at != b.at or a.names != b.names:
        return ["structure du PVM changée"]
    pal = read_pvp(new_pvp)
    if len(pal) != 256 or new_pvp[8:14] != shop_pvp[8:14]:
        bad.append("en-tête de palette")
    for t, src in ((T_MAIN, read_pvp(main_pvp)), (T_SHOP, read_pvp(shop_pvp))):
        ga, gb = a.grid(t), b.grid(t)
        for y, row in enumerate(gb):
            for x, v in enumerate(row):
                want = frame[y][x] if x < SIDE and y < SIDE else src[ga[y][x]]
                if pal[v] != want:
                    bad.append(f"texture {t} ({x}, {y}) : {pal[v]:04X}, attendu {want:04X}")
    ma, mb = bytearray(a.b), bytearray(b.b)
    for t in NAMES:                      # everything else: same bytes
        s, e = a.at[t][0], a.at[t][4]
        ma[s:e] = mb[s:e] = bytes(e - s)
    if ma != mb:
        bad.append("octets changés hors des deux textures")
    return bad


def patch_exe(dec):
    got, = struct.unpack_from("<H", dec, BANK_AT - LOAD)
    if got != BANK_OLD:
        raise SystemExit(f"{BANK_AT:08X} : {got:04X}, attendu {BANK_OLD:04X}")
    new = bytearray(dec)
    struct.pack_into("<H", new, BANK_AT - LOAD, BANK_NEW)
    return bytes(new)


def sources(cdi, gc):
    ext, gb = _load("extension"), _load("gdi_build")
    iso = gb.cdi_iso.CdiIso(os.path.expanduser(cdi))
    src = {n: iso.read_file(n) for n in (SHEET, MAIN_PVP, SHOP_PVP)}
    dec = ext.xor(iso.read_file("DP_ADDRESS.JPN"))
    if hashlib.sha1(dec).hexdigest() != EXE_SHA1:
        raise SystemExit("exécutable du CDI inattendu")
    return ext, gb, src, dec, gc_frame(gc)


def check(gdi, ext, gb, src, dec, frame, say=print):
    """The files of the GDI, read back: composed sheet and one changed word."""
    g = gb.GdiIso(gdi)
    bad = verify(src[SHEET], src[MAIN_PVP], src[SHOP_PVP], g.read_file(SHEET), g.read_file(SHOP_PVP), frame)
    if g.read_file(MAIN_PVP) != src[MAIN_PVP]:
        bad.append(f"{MAIN_PVP} changé")
    got = ext.xor(g.read_file("DP_ADDRESS.JPN"))
    want = bytearray(patch_exe(dec))
    struct.pack_into("<I", want, gb.GD_PVD_ADDR - LOAD, gb.PVD_GD)
    if got != bytes(want):
        bad.append("exécutable différent de l'attendu")
    say("relecture du GDI (planche, palette, exécutable) : " + ("OK" if not bad else f"ÉCHEC {bad[:5]}"))
    return not bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "check"])
    ap.add_argument("--cdi", required=True)
    ap.add_argument("--gc", required=True, help="fichiers extraits du disque GC (disc/extract/files)")
    ap.add_argument("--gdi", required=True, help="build : dossier de sortie ; check : disc.gdi")
    ap.add_argument("--work")
    a = ap.parse_args()
    ext, gb, src, dec, frame = sources(a.cdi, a.gc)
    if a.cmd == "check":
        return 0 if check(a.gdi, ext, gb, src, dec, frame) else 1
    work = pathlib.Path(a.work or pathlib.Path(a.gdi).resolve().parent / "work")
    work.mkdir(parents=True, exist_ok=True)
    rep = []

    def say(s=""):
        print(s)
        rep.append(s)
    sheet, pvp, used = compose(src[SHEET], src[MAIN_PVP], src[SHOP_PVP], frame)
    bad = verify(src[SHEET], src[MAIN_PVP], src[SHOP_PVP], sheet, pvp, frame)
    if bad:
        raise SystemExit(f"planche : {bad[:5]}")
    say(f"- {SHEET} : {len(src[SHEET])} -> {len(sheet)} octets ; {SHOP_PVP} : {len(src[SHOP_PVP])} -> {len(pvp)} ; "
        f"couleurs jusqu'à l'entrée {used - 1}")
    say(f"- {BANK_AT:08X} : {BANK_OLD:04X} -> {BANK_NEW:04X}")
    (work / SHEET[5:]).write_bytes(sheet)
    (work / SHOP_PVP[5:]).write_bytes(pvp)
    res = gb.build(os.path.expanduser(a.cdi), str(pathlib.Path(a.gdi).resolve()),
                   {SHEET: sheet, SHOP_PVP: pvp, "DP_ADDRESS.JPN": ext.xor(patch_exe(dec))}, say=say)
    ok = gb.check(res["gdi"], None, res["expected"], say=lambda s="": say("GDI : " + s))
    ok &= check(res["gdi"], ext, gb, src, dec, frame, say)
    (work / "REPORT.txt").write_text("\n".join(rep) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
