"""Textures GameCube : GVRT (une texture), GVMH (paquet), GVPL (palette). Décodage vers RGBA.

GVRT : 'GVRT', taille u32 LE, +8 u16 (0), +0xA drapeaux (1 mipmaps, 2 palette externe, 8 ?),
+0xB format GX, largeur et hauteur u16 BE, puis les données en tuiles GX (BE).
Formats GX : 0 I4, 1 I8, 2 IA4, 3 IA8, 4 RGB565, 5 RGB5A3, 6 RGBA8, 8 CI4, 9 CI8, 0xE CMPR.
Mipmaps : niveaux du plus grand au plus petit, chacun au moins une tuile (32 octets en CMPR).
GVMH : 'GVMH', taille de l'en-tête LE, drapeaux u16 BE, nombre u16 BE, puis par texture : numéro
u16, nom (28), formats (2), dimensions (2), index global (4) selon les drapeaux (comme PVMH).
GVPL : 'GVPL', taille LE, +9 format de palette (0 IA8, 1 RGB565, 2 RGB5A3), +0xE nombre u16 BE,
puis les couleurs u16 BE. Les textures CI du disque GC ont une palette externe (fichiers .gvp).
"""
import struct

FMT_NAMES = {0: 'I4', 1: 'I8', 2: 'IA4', 3: 'IA8', 4: 'RGB565', 5: 'RGB5A3', 6: 'RGBA8',
             8: 'CI4', 9: 'CI8', 0xA: 'CI14X2', 0xE: 'CMPR'}
# (largeur de tuile, hauteur de tuile, bits par texel)
TILE = {0: (8, 8, 4), 1: (8, 4, 8), 2: (8, 4, 8), 3: (4, 4, 16), 4: (4, 4, 16), 5: (4, 4, 16),
        6: (4, 4, 32), 8: (8, 8, 4), 9: (8, 4, 8), 0xE: (8, 8, 4)}


class GvrError(ValueError):
    pass


def level_size(fmt, w, h):
    tw, th, bpp = TILE[fmt]
    return ((w + tw - 1) // tw) * ((h + th - 1) // th) * tw * th * bpp // 8


def _x5(v):
    return (v << 3) | (v >> 2)


def _x6(v):
    return (v << 2) | (v >> 4)


def rgb565(v):
    return (_x5(v >> 11), _x6((v >> 5) & 63), _x5(v & 31), 255)


def rgb5a3(v):
    if v & 0x8000:
        return (_x5((v >> 10) & 31), _x5((v >> 5) & 31), _x5(v & 31), 255)
    return (((v >> 8) & 15) * 17, ((v >> 4) & 15) * 17, (v & 15) * 17, ((v >> 12) & 7) * 0x24 + ((v >> 12) & 7) // 2)


def ia8(v):
    i = v & 0xFF
    return (i, i, i, v >> 8)


PAL_DECODERS = {0: ia8, 1: rgb565, 2: rgb5a3}


class GvrTexture:
    def __init__(self, w, h, fmt, flags, data, gbix=None):
        self.w, self.h, self.fmt, self.flags = w, h, fmt, flags
        self.data = data
        self.gbix = gbix

    @property
    def has_mips(self):
        return bool(self.flags & 1)

    @property
    def external_palette(self):
        return bool(self.flags & 2)

    def nlevels(self):
        if not self.has_mips:
            return 1
        n = 1
        w, h = self.w, self.h
        while w > 1 or h > 1:
            w, h = max(w // 2, 1), max(h // 2, 1)
            n += 1
        return n


def parse_gvrt(chunk, gbix=None):
    if chunk[:4] != b'GVRT':
        raise GvrError('pas un bloc GVRT')
    size = struct.unpack_from('<I', chunk, 4)[0]
    flags, fmt = chunk[0xA], chunk[0xB]
    w, h = struct.unpack_from('>HH', chunk, 0xC)
    if fmt not in TILE:
        raise GvrError('format GX %s non pris en charge' % FMT_NAMES.get(fmt, hex(fmt)))
    return GvrTexture(w, h, fmt, flags, bytes(chunk[0x10:8 + size]), gbix)


def parse_gvpl(data):
    if data[:4] != b'GVPL':
        raise GvrError('pas un GVPL')
    pf = data[9]
    n = struct.unpack_from('>H', data, 0xE)[0]
    vals = struct.unpack_from('>%dH' % n, data, 0x10)
    dec = PAL_DECODERS[pf]
    return [dec(v) for v in vals]


def _decode_level(fmt, w, h, d, palette=None):
    """Décode un niveau (octets d) vers RGBA, linéaire."""
    out = bytearray(w * h * 4)
    tw, th, bpp = TILE[fmt]
    tiles_x = (w + tw - 1) // tw
    tiles_y = (h + th - 1) // th
    tile_bytes = tw * th * bpp // 8

    def put(x, y, c):
        if x < w and y < h:
            o = 4 * (y * w + x)
            out[o] = c[0]
            out[o + 1] = c[1]
            out[o + 2] = c[2]
            out[o + 3] = c[3]

    if fmt == 0xE:
        cache = {}
        p = 0
        for ty in range(tiles_y):
            for tx in range(tiles_x):
                for sub in range(4):
                    sx = tx * 8 + (sub & 1) * 4
                    sy = ty * 8 + (sub >> 1) * 4
                    blk = d[p:p + 8]
                    p += 8
                    c0, c1 = struct.unpack_from('>HH', blk, 0)
                    key = (c0, c1)
                    pal = cache.get(key)
                    if pal is None:
                        a = rgb565(c0)
                        b = rgb565(c1)
                        if c0 > c1:
                            pal = (a, b, tuple((2 * a[i] + b[i]) // 3 for i in range(3)) + (255,),
                                   tuple((a[i] + 2 * b[i]) // 3 for i in range(3)) + (255,))
                        else:
                            pal = (a, b, tuple((a[i] + b[i]) // 2 for i in range(3)) + (255,), (0, 0, 0, 0))
                        cache[key] = pal
                    for row in range(4):
                        bits = blk[4 + row]
                        for col in range(4):
                            put(sx + col, sy + row, pal[(bits >> (6 - 2 * col)) & 3])
        return bytes(out)

    p = 0
    for ty in range(tiles_y):
        for tx in range(tiles_x):
            t = d[p:p + tile_bytes]
            p += tile_bytes
            if fmt == 6:
                for k in range(16):
                    a, r = t[2 * k], t[2 * k + 1]
                    g, b = t[32 + 2 * k], t[32 + 2 * k + 1]
                    put(tx * 4 + (k & 3), ty * 4 + (k >> 2), (r, g, b, a))
                continue
            for k in range(tw * th):
                x = tx * tw + k % tw
                y = ty * th + k // tw
                if bpp == 4:
                    v = (t[k >> 1] >> (0 if k & 1 else 4)) & 15
                elif bpp == 8:
                    v = t[k]
                else:
                    v = (t[2 * k] << 8) | t[2 * k + 1]
                if fmt == 0:
                    c = (v * 17,) * 3 + (255,)
                elif fmt == 1:
                    c = (v, v, v, 255)
                elif fmt == 2:
                    i = (v & 15) * 17
                    c = (i, i, i, (v >> 4) * 17)
                elif fmt == 3:
                    c = ia8(v)
                elif fmt == 4:
                    c = rgb565(v)
                elif fmt == 5:
                    c = rgb5a3(v)
                else:   # CI4, CI8
                    if palette is not None and v < len(palette):
                        c = palette[v]
                    else:
                        g = v * 17 if fmt == 8 else v
                        c = (g, g, g, 255)
                put(x, y, c)
    return bytes(out)


def to_rgba_levels(tex, palette=None, max_levels=None):
    """Liste (largeur, hauteur, RGBA) des niveaux présents."""
    out = []
    w, h = tex.w, tex.h
    p = 0
    n = tex.nlevels() if max_levels is None else min(max_levels, tex.nlevels())
    for _ in range(n):
        sz = level_size(tex.fmt, w, h)
        out.append((w, h, _decode_level(tex.fmt, w, h, tex.data[p:p + sz], palette)))
        p += sz
        w, h = max(w // 2, 1), max(h // 2, 1)
    return out


class GvmArchive:
    def __init__(self, flags, entries, textures):
        self.flags = flags
        self.entries = entries
        self.textures = textures    # GvrTexture, dans l'ordre


def read_gvm(data):
    if data[:4] != b'GVMH':
        raise GvrError('pas un GVMH')
    hs = struct.unpack_from('<I', data, 4)[0]
    flags, n = struct.unpack_from('>HH', data, 8)
    es = 2 + (28 if flags & 8 else 0) + (2 if flags & 4 else 0) + (2 if flags & 2 else 0) + \
        (4 if flags & 1 else 0)
    entries = []
    p = 0xC
    for k in range(n):
        e = {'id': struct.unpack_from('>H', data, p)[0]}
        o = p + 2
        if flags & 8:
            e['name'] = data[o:o + 28].split(b'\0')[0].decode('latin-1')
            o += 28
        if flags & 4:
            e['fmt'] = bytes(data[o:o + 2])
            o += 2
        if flags & 2:
            e['dims'] = bytes(data[o:o + 2])
            o += 2
        if flags & 1:
            e['gbix'] = struct.unpack_from('>I', data, o)[0]
        entries.append(e)
        p += es
    texs = []
    q = 8 + hs
    gbix = None
    while q + 8 <= len(data) and len(texs) < n:
        tag = data[q:q + 4]
        size = struct.unpack_from('<I', data, q + 4)[0]
        if tag in (b'GBIX', b'GCIX'):
            gbix = struct.unpack_from('>I', data, q + 8)[0]
        elif tag == b'GVRT':
            texs.append(parse_gvrt(data[q:q + 8 + size], gbix))
            gbix = None
        elif not tag.isalnum():
            break
        q += 8 + size
    return GvmArchive(flags, entries, texs)


def read_gvr(data):
    """Fichier .gvr seul : GBIX/GCIX facultatif puis GVRT."""
    q = 0
    gbix = None
    while q + 8 <= len(data):
        tag = data[q:q + 4]
        size = struct.unpack_from('<I', data, q + 4)[0]
        if tag in (b'GBIX', b'GCIX'):
            gbix = struct.unpack_from('>I', data, q + 8)[0]
        elif tag == b'GVRT':
            return parse_gvrt(data[q:q + 8 + size], gbix)
        q += 8 + size
    raise GvrError('pas de GVRT')
