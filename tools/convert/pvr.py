"""Textures PowerVR du DC : PVRT (une texture) et PVMH (paquet). Décodage, encodage, twiddle, VQ.

PVRT : 'PVRT', taille u32 LE, format de pixel (octet +8), format de données (octet +9), deux octets
nuls, largeur et hauteur u16 LE, puis les données. Formats de pixel : 0 ARGB1555, 1 RGB565,
2 ARGB4444. Formats de données pris en charge :
   1 TW (carré twiddlé)       2 TW_MIP           3 VQ (dictionnaire 256)     4 VQ_MIP
   9 RECT (linéaire)          0xD RECT_TW         0x10 SVQ (petit dictionnaire)
Twiddle : indice = bits de y aux rangs pairs, bits de x aux rangs impairs. Texture rectangulaire
twiddlée : carrés du petit côté, à la suite le long du grand côté.
VQ : dictionnaire de N entrées de 4 texels 16 bits (ordre twiddlé dans le bloc 2x2 : (0,0),
(0,1), (1,0), (1,1)), puis un octet par bloc 2x2, blocs en ordre twiddlé.
Mipmaps : niveaux du plus petit au plus grand. 16 bits : 2 octets de bourrage avant le niveau 1x1.
VQ : un octet pour le niveau 1x1 (un bloc 2x2 dont un seul texel sert), puis les grilles de blocs. Bloc complété à un multiple de 32 octets (en-tête de 16 compris), comme dans les PVM DC. Mesuré sur les fichiers DC
(PSNR du niveau 1 contre le niveau 0 réduit : maximum net pour ces décalages, voir doc 07).
Taille des dictionnaires SVQ observée sur DC : 16 (16x16), 32 (32x32), 128 (64x64) ; SVQ_MIP 32x32 :
64 entrées.

PVMH : 'PVMH', taille de l'en-tête, drapeaux u16 (1 index global, 2 dimensions, 4 formats,
8 noms), nombre u16, puis par texture : numéro u16, nom (28), formats (2), dimensions (2),
index global (4) selon les drapeaux. Les blocs (MDLN, GBIX, PVRT) suivent l'en-tête.
"""
import struct
from .binio import align

PIX_NAMES = {0: 'ARGB1555', 1: 'RGB565', 2: 'ARGB4444', 3: 'YUV422', 4: 'BUMP', 5: 'PAL4', 6: 'PAL8'}
DATA_NAMES = {1: 'TW', 2: 'TW_MIP', 3: 'VQ', 4: 'VQ_MIP', 5: 'PAL4', 6: 'PAL4_MIP', 7: 'PAL8',
              8: 'PAL8_MIP', 9: 'RECT', 0xB: 'STRIDE', 0xD: 'RECT_TW', 0x10: 'SVQ', 0x11: 'SVQ_MIP',
              0x12: 'TW_MIP_ALT'}
MIP_PAD_16 = 2       # octets avant le niveau 1x1 (16 bits par texel), mesuré


class PvrError(ValueError):
    pass


_TW = [0] * 1024
for _i in range(1024):
    _v = 0
    for _b in range(10):
        if _i & (1 << _b):
            _v |= 1 << (2 * _b)
    _TW[_i] = _v


def tw_index(x, y):
    return _TW[y] | (_TW[x] << 1)


def tw_rect_index(x, y, w, h):
    if w == h:
        return tw_index(x, y)
    m = min(w, h)
    if w > h:
        return (x // m) * m * m + tw_index(x % m, y)
    return (y // m) * m * m + tw_index(x, y % m)


def svq_codebook_size(w, mips=False):
    if mips:
        if w != 32:
            raise PvrError('SVQ_MIP %dx%d : taille de dictionnaire inconnue' % (w, w))
        return 64
    return {8: 16, 16: 16, 32: 32, 64: 128}.get(w, 256)


# ---------------------------------------------------------------- pixels 16 bits <-> RGBA

def _x5(v):
    return (v << 3) | (v >> 2)


def _x6(v):
    return (v << 2) | (v >> 4)


def px_to_rgba(pf, v):
    if pf == 0:
        return (_x5((v >> 10) & 31), _x5((v >> 5) & 31), _x5(v & 31), 255 if v & 0x8000 else 0)
    if pf == 1:
        return (_x5(v >> 11), _x6((v >> 5) & 63), _x5(v & 31), 255)
    if pf == 2:
        return (((v >> 8) & 15) * 17, ((v >> 4) & 15) * 17, (v & 15) * 17, (v >> 12) * 17)
    raise PvrError('format de pixel %d non décodé' % pf)


def rgba_to_px(pf, r, g, b, a):
    if pf == 0:
        return (0x8000 if a >= 128 else 0) | ((r >> 3) << 10) | ((g >> 3) << 5) | (b >> 3)
    if pf == 1:
        return ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)
    if pf == 2:
        return ((a >> 4) << 12) | ((r >> 4) << 8) | ((g >> 4) << 4) | (b >> 4)
    raise PvrError('format de pixel %d non encodé' % pf)


# ---------------------------------------------------------------- texture structurée

class PvrTexture:
    """levels : niveaux du plus grand au plus petit, chacun une liste de valeurs 16 bits en ordre
    linéaire (ligne par ligne). Pour VQ : codebook (liste de 4-uplets) et levels = indices linéaires
    sur la grille des blocs 2x2."""

    def __init__(self, w, h, pixfmt, datafmt, levels, codebook=None, extra=None, gbix=None):
        self.w, self.h = w, h
        self.pixfmt, self.datafmt = pixfmt, datafmt
        self.levels = levels
        self.codebook = codebook
        self.extra = extra          # octets après les données ; None : compléter à 32
        self.gbix = gbix

    @property
    def is_vq(self):
        return self.datafmt in (3, 4, 0x10, 0x11)

    @property
    def has_mips(self):
        return self.datafmt in (2, 4, 0x11, 0x12)


def _level_sizes(w):
    """Côtés des niveaux de mipmap, du plus petit (1) au plus grand (w)."""
    out = []
    s = 1
    while s <= w:
        out.append(s)
        s *= 2
    return out


def parse_pvrt(chunk):
    """chunk : à partir de 'PVRT'. Rend PvrTexture."""
    if chunk[:4] != b'PVRT':
        raise PvrError('pas un bloc PVRT')
    size = struct.unpack_from('<I', chunk, 4)[0]
    pf, df = chunk[8], chunk[9]
    w, h = struct.unpack_from('<HH', chunk, 12)
    body = bytes(chunk[16:8 + size])
    pos = 0

    def u16s(n):
        nonlocal pos
        v = list(struct.unpack_from('<%dH' % n, body, pos))
        pos += 2 * n
        return v

    if df in (1, 0xD):
        raw = u16s(w * h)
        lin = [0] * (w * h)
        for y in range(h):
            for x in range(w):
                lin[y * w + x] = raw[tw_rect_index(x, y, w, h)]
        tex = PvrTexture(w, h, pf, df, [lin])
    elif df == 9:
        tex = PvrTexture(w, h, pf, df, [u16s(w * h)])
    elif df in (2, 0x12):
        if w != h:
            raise PvrError('mipmaps non carrés')
        pos += MIP_PAD_16
        lv = []
        for s in _level_sizes(w):
            raw = u16s(s * s)
            lv.append([raw[tw_index(x, y)] for y in range(s) for x in range(s)])
        tex = PvrTexture(w, h, pf, df, lv[::-1])
        tex.mip_pad = body[:MIP_PAD_16]
    elif df in (3, 4, 0x10, 0x11):
        ncode = 256 if df in (3, 4) else svq_codebook_size(w, df == 0x11)
        flat = u16s(4 * ncode)
        cb = [tuple(flat[4 * i:4 * i + 4]) for i in range(ncode)]
        bw, bh = w // 2, h // 2
        if df in (3, 0x10):
            raw = body[pos:pos + bw * bh]
            pos += bw * bh
            lin = [raw[tw_rect_index(x, y, bw, bh)] for y in range(bh) for x in range(bw)]
            tex = PvrTexture(w, h, pf, df, [lin], cb)
        else:
            # le premier octet est l'indice du niveau 1x1 (un bloc partiel)
            lv = [[body[pos]]]
            pos += 1
            for s in _level_sizes(bw):
                raw = body[pos:pos + s * s]
                pos += s * s
                lv.append([raw[tw_index(x, y)] for y in range(s) for x in range(s)])
            tex = PvrTexture(w, h, pf, df, lv[::-1], cb)
    else:
        raise PvrError('format de données %s non pris en charge' % DATA_NAMES.get(df, hex(df)))
    tex.extra = body[pos:]
    return tex


def build_pvrt(tex):
    """Rend le bloc PVRT (en-tête compris)."""
    w, h, df = tex.w, tex.h, tex.datafmt
    out = bytearray()

    def put16(vals):
        out.extend(struct.pack('<%dH' % len(vals), *vals))

    if df in (1, 0xD):
        lin = tex.levels[0]
        raw = [0] * (w * h)
        for y in range(h):
            for x in range(w):
                raw[tw_rect_index(x, y, w, h)] = lin[y * w + x]
        put16(raw)
    elif df == 9:
        put16(tex.levels[0])
    elif df in (2, 0x12):
        out += getattr(tex, 'mip_pad', bytes(MIP_PAD_16))
        for lin, s in zip(tex.levels[::-1], _level_sizes(w)):
            raw = [0] * (s * s)
            for y in range(s):
                for x in range(s):
                    raw[tw_index(x, y)] = lin[y * s + x]
            put16(raw)
    elif df in (3, 4, 0x10, 0x11):
        for e in tex.codebook:
            put16(list(e))
        bw, bh = w // 2, h // 2
        if df in (3, 0x10):
            raw = bytearray(bw * bh)
            lin = tex.levels[0]
            for y in range(bh):
                for x in range(bw):
                    raw[tw_rect_index(x, y, bw, bh)] = lin[y * bw + x]
            out += raw
        else:
            out.append(tex.levels[-1][0])       # niveau 1x1
            for lin, s in zip(tex.levels[-2::-1], _level_sizes(bw)):
                raw = bytearray(s * s)
                for y in range(s):
                    for x in range(s):
                        raw[tw_index(x, y)] = lin[y * s + x]
                out += raw
    else:
        raise PvrError('format de données %d non pris en charge' % df)
    if tex.extra is None:
        # bloc complété pour que (en-tête 16 + données) soit un multiple de 32, comme sur DC
        out += bytes(align(16 + len(out), 32) - 16 - len(out))
    else:
        out += tex.extra
    head = b'PVRT' + struct.pack('<IBBHHH', 8 + len(out), tex.pixfmt, df, 0, w, h)
    return head + bytes(out)


def to_rgba(tex, level=0):
    """Rend (largeur, hauteur, octets RGBA) d'un niveau."""
    pf = tex.pixfmt
    lin = tex.levels[level]
    if tex.is_vq:
        w = max(tex.w >> level, 1)
        h = max(tex.h >> level, 1)
        bw = max(w // 2, 1)
        out = bytearray(w * h * 4)
        cache = {}
        for by in range(max(h // 2, 1)):
            for bx in range(bw):
                code = tex.codebook[lin[by * bw + bx]]
                for k, (dx, dy) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):
                    x, y = 2 * bx + dx, 2 * by + dy
                    if x < w and y < h:
                        v = code[k]
                        c = cache.get(v)
                        if c is None:
                            c = cache[v] = px_to_rgba(pf, v)
                        o = 4 * (y * w + x)
                        out[o:o + 4] = bytes(c)
        return w, h, bytes(out)
    w = max(tex.w >> level, 1)
    h = max(tex.h >> level, 1)
    out = bytearray(w * h * 4)
    cache = {}
    for i, v in enumerate(lin):
        c = cache.get(v)
        if c is None:
            c = cache[v] = px_to_rgba(pf, v)
        out[4 * i:4 * i + 4] = bytes(c)
    return w, h, bytes(out)


# ---------------------------------------------------------------- encodage depuis RGBA

def _downsample(w, h, rgba):
    nw, nh = max(w // 2, 1), max(h // 2, 1)
    out = bytearray(nw * nh * 4)
    for y in range(nh):
        for x in range(nw):
            acc = [0, 0, 0, 0]
            n = 0
            for dy in (0, 1):
                for dx in (0, 1):
                    sx, sy = min(2 * x + dx, w - 1), min(2 * y + dy, h - 1)
                    o = 4 * (sy * w + sx)
                    for c in range(4):
                        acc[c] += rgba[o + c]
                    n += 1
            o = 4 * (y * nw + x)
            out[o:o + 4] = bytes((a + n // 2) // n for a in acc)
    return nw, nh, bytes(out)


def mip_chain(w, h, rgba):
    lv = [(w, h, rgba)]
    while w > 1 or h > 1:
        w, h, rgba = _downsample(w, h, rgba)
        lv.append((w, h, rgba))
    return lv


def _to16(pf, rgba):
    return [rgba_to_px(pf, rgba[i], rgba[i + 1], rgba[i + 2], rgba[i + 3]) for i in range(0, len(rgba), 4)]


def encode_16(w, h, rgba, pixfmt, mips=False, levels_rgba=None):
    """Texture 16 bits twiddlée (carrée), rectangulaire twiddlée ou linéaire (RECT)."""
    if mips:
        if w != h:
            raise PvrError('mipmaps : texture carrée seulement')
        chain = levels_rgba or mip_chain(w, h, rgba)
        return PvrTexture(w, h, pixfmt, 2, [_to16(pixfmt, c[2]) for c in chain])
    if w == h:
        return PvrTexture(w, h, pixfmt, 1, [_to16(pixfmt, rgba)])
    return PvrTexture(w, h, pixfmt, 0xD, [_to16(pixfmt, rgba)])


def _blocks(w, h, rgba):
    """Vecteurs de 16 composantes (4 texels RGBA, ordre (0,0),(0,1),(1,0),(1,1)) par bloc 2x2."""
    bw, bh = w // 2, h // 2
    vecs = []
    for by in range(bh):
        for bx in range(bw):
            v = []
            for dx, dy in ((0, 0), (0, 1), (1, 0), (1, 1)):
                o = 4 * ((2 * by + dy) * w + 2 * bx + dx)
                v.extend(rgba[o:o + 4])
            vecs.append(v)
    return vecs


def _kmeans(vecs, k, iters):
    """k-moyennes. numpy si présent, sinon une version lente en Python."""
    try:
        import numpy as np
    except ImportError:
        np = None
    if np is not None:
        X = np.asarray(vecs, dtype=np.float32)
        uniq = np.unique(X, axis=0)
        if len(uniq) <= k:
            C = np.zeros((k, X.shape[1]), np.float32)
            C[:len(uniq)] = uniq
            d = ((X[:, None, :] - uniq[None, :, :]) ** 2).sum(-1) if len(uniq) * len(X) < 4e7 else None
            lab = d.argmin(1) if d is not None else np.array([int(np.where((uniq == x).all(1))[0][0]) for x in X])
            return C, lab
        rng = np.random.default_rng(1)
        C = uniq[rng.choice(len(uniq), k, replace=False)].copy()
        for _ in range(iters):
            # distances par paquets pour borner la mémoire
            lab = np.empty(len(X), np.int64)
            cn = (C ** 2).sum(1)
            for s in range(0, len(X), 8192):
                xs = X[s:s + 8192]
                lab[s:s + 8192] = (cn[None, :] - 2 * xs @ C.T).argmin(1)
            cnt = np.bincount(lab, minlength=k)
            sums = np.zeros_like(C)
            np.add.at(sums, lab, X)
            empty = cnt == 0
            C[~empty] = sums[~empty] / cnt[~empty, None]
            if empty.any():
                # réensemence les entrées vides sur les vecteurs les plus mal servis
                err = ((X - C[lab]) ** 2).sum(1)
                worst = np.argsort(-err)[:int(empty.sum())]
                C[empty] = X[worst]
        cn = (C ** 2).sum(1)
        lab = np.empty(len(X), np.int64)
        for s in range(0, len(X), 8192):
            xs = X[s:s + 8192]
            lab[s:s + 8192] = (cn[None, :] - 2 * xs @ C.T).argmin(1)
        return C, lab
    # repli sans numpy
    import random
    rnd = random.Random(1)
    uniq = [list(u) for u in {tuple(v) for v in vecs}]
    if len(uniq) <= k:
        C = uniq + [[0] * 16] * (k - len(uniq))
        idx = {tuple(u): i for i, u in enumerate(uniq)}
        return C, [idx[tuple(v)] for v in vecs]
    C = rnd.sample(uniq, k)
    lab = [0] * len(vecs)
    for _ in range(max(2, iters // 4)):
        for i, v in enumerate(vecs):
            best = None
            for j, c in enumerate(C):
                d = sum((a - b) * (a - b) for a, b in zip(v, c))
                if best is None or d < best:
                    best, lab[i] = d, j
        sums = [[0] * 16 for _ in range(k)]
        cnt = [0] * k
        for v, l in zip(vecs, lab):
            cnt[l] += 1
            for t in range(16):
                sums[l][t] += v[t]
        C = [[s / n for s in sm] if n else C[j] for j, (sm, n) in enumerate(zip(sums, cnt))]
    return C, lab


def _round_codebook(C, pixfmt):
    cb = []
    for c in C:
        c = [max(0, min(255, int(round(float(t))))) for t in c]
        cb.append(tuple(rgba_to_px(pixfmt, *c[4 * k:4 * k + 4]) for k in range(4)))
    return cb


def encode_vq(w, h, rgba, pixfmt, small=None, iters=12, mips=False, levels_rgba=None):
    """Texture VQ (dictionnaire 256), SVQ (petit dictionnaire), avec ou sans mipmaps.

    Avec mipmaps, un seul dictionnaire sert à tous les niveaux ; le niveau 1x1 est un bloc 2x2
    rempli de son unique texel."""
    if w != h:
        raise PvrError('VQ : texture carrée seulement')
    if small is None:
        small = w <= 64 and not (mips and w != 32)
    if not mips:
        ncode = svq_codebook_size(w) if small else 256
        vecs = _blocks(w, h, rgba)
        C, lab = _kmeans(vecs, ncode, iters)
        return PvrTexture(w, h, pixfmt, 0x10 if small else 3, [[int(l) for l in lab]],
                          _round_codebook(C, pixfmt))
    ncode = svq_codebook_size(w, True) if small else 256
    chain = levels_rgba or mip_chain(w, h, rgba)
    per = []
    allv = []
    for lw, lh, lr in chain:
        if lw == 1:
            lr = lr[:4] * 4
            lw = lh = 2
        v = _blocks(lw, lh, lr)
        per.append(len(v))
        allv.extend(v)
    C, lab = _kmeans(allv, ncode, iters)
    lab = [int(l) for l in lab]
    levels = []
    k = 0
    for n in per:
        levels.append(lab[k:k + n])
        k += n
    return PvrTexture(w, h, pixfmt, 0x11 if small else 4, levels, _round_codebook(C, pixfmt))


# ---------------------------------------------------------------- PVM

class PvmArchive:
    def __init__(self, flags, entries, chunks, header_pad=b'', mdln=None, tail=b''):
        self.flags = flags
        self.entries = entries      # dicts : id, name, fmt, dims, gbix (selon drapeaux)
        self.chunks = chunks        # blocs bruts après l'en-tête, dans l'ordre (tag, octets)
        self.header_pad = header_pad
        self.tail = tail

    def textures(self):
        return [c for t, c in self.chunks if t == 'PVRT']


def _entry_size(flags):
    return 2 + (28 if flags & 8 else 0) + (2 if flags & 4 else 0) + (2 if flags & 2 else 0) + \
        (4 if flags & 1 else 0)


def read_pvm(data):
    if data[:4] != b'PVMH':
        raise PvrError('pas un PVMH')
    hs = struct.unpack_from('<I', data, 4)[0]
    flags, n = struct.unpack_from('<HH', data, 8)
    es = _entry_size(flags)
    entries = []
    p = 0xC
    for k in range(n):
        e = {'id': struct.unpack_from('<H', data, p)[0]}
        o = p + 2
        if flags & 8:
            e['name'] = data[o:o + 28].split(b'\0')[0].decode('latin-1')
            e['name_raw'] = bytes(data[o:o + 28])
            o += 28
        if flags & 4:
            e['fmt'] = bytes(data[o:o + 2])
            o += 2
        if flags & 2:
            e['dims'] = bytes(data[o:o + 2])
            o += 2
        if flags & 1:
            e['gbix'] = struct.unpack_from('<I', data, o)[0]
            o += 4
        entries.append(e)
        p += es
    header_pad = bytes(data[p:8 + hs])
    chunks = []
    q = 8 + hs
    while q + 8 <= len(data):
        tag = data[q:q + 4]
        size = struct.unpack_from('<I', data, q + 4)[0]
        if not tag.isalnum():
            break
        chunks.append((tag.decode('latin-1'), bytes(data[q:q + 8 + size])))
        q += 8 + size
    return PvmArchive(flags, entries, chunks, header_pad, tail=bytes(data[q:]))


def dims_code(w, h):
    return bytes([((w.bit_length() - 3) << 4) | (h.bit_length() - 3), 0])


def write_pvm(arc):
    es = _entry_size(arc.flags)
    head = bytearray(struct.pack('<HH', arc.flags, len(arc.entries)))
    for e in arc.entries:
        head += struct.pack('<H', e['id'])
        if arc.flags & 8:
            raw = e.get('name_raw')
            if raw is None:
                nm = e['name'].encode('latin-1')[:28]
                raw = nm + bytes(28 - len(nm))
            head += raw
        if arc.flags & 4:
            head += e['fmt']
        if arc.flags & 2:
            head += e['dims']
        if arc.flags & 1:
            head += struct.pack('<I', e.get('gbix', 0))
    head += arc.header_pad
    out = bytearray(b'PVMH' + struct.pack('<I', len(head)) + head)
    for tag, raw in arc.chunks:
        out += raw
    out += arc.tail
    return bytes(out)


def new_pvm(named_textures, flags=0x10F):
    """named_textures : liste (nom, PvrTexture, index global). En-tête complété à 32 octets."""
    entries = []
    chunks = []
    for k, (name, tex, gbix) in enumerate(named_textures):
        entries.append({'id': k, 'name': name, 'fmt': bytes([tex.pixfmt, tex.datafmt]),
                        'dims': dims_code(tex.w, tex.h), 'gbix': gbix or 0})
        chunks.append(('PVRT', build_pvrt(tex)))
    arc = PvmArchive(flags, entries, chunks)
    hlen = 8 + 4 + _entry_size(flags) * len(entries)
    arc.header_pad = bytes(align(hlen, 32) - hlen)
    return arc
