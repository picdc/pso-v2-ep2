"""Modèles Ninja chunk (.nj) : permutation d'octets guidée par la structure, GC (BE) <-> DC (LE).

Fichier IFF : blocs (étiquette 4 octets, taille u32 LE), sur les deux consoles :
  NJTL : liste de textures {pointeur, nombre} puis entrées de 0xC (pointeur nom, attr, adresse)
  NJCM : arbre d'objets NJS_OBJECT (0x34) -> NJS_CNK_MODEL (0x18) -> liste de sommets, liste de
         polygones. Les pointeurs sont relatifs au début des données du bloc.
  POF0 : table des pointeurs (octets) : recopiée telle quelle.
Règles de permutation (vérifiées sur les paires GC/DC de même nom) :
  - objets, modèles, listes de sommets (en-tête et données) : mots de 32 bits ;
  - listes de polygones : flux de mots de 16 bits (couleurs de matériau comprises) ;
  - chaînes de noms de textures : octets.
"""
import struct
from .binio import align


class NjError(ValueError):
    pass


def iff_chunks(d):
    """Liste (étiquette, position des données, taille). Les en-têtes IFF sont LE."""
    p = 0
    out = []
    while p + 8 <= len(d):
        tag = bytes(d[p:p + 4])
        size = struct.unpack_from('<I', d, p + 4)[0]
        if not tag.isalnum() or p + 8 + size > len(d):
            break
        out.append((tag.decode('latin-1'), p + 8, size))
        p += 8 + size
    return out, p


def pof0_decode(b):
    """Positions des pointeurs décrites par un bloc POF0."""
    out = []
    pos = 0
    i = 0
    while i < len(b):
        c = b[i]
        kind = c & 0xC0
        if kind == 0:
            break
        if kind == 0x40:
            v = c & 0x3F
            i += 1
        elif kind == 0x80:
            v = ((c & 0x3F) << 8) | b[i + 1]
            i += 2
        else:
            v = ((c & 0x3F) << 24) | (b[i + 1] << 16) | (b[i + 2] << 8) | b[i + 3]
            i += 4
        pos += v * 4
        out.append(pos)
    return out


def pof0_encode(positions):
    out = bytearray()
    last = 0
    for p in sorted(positions):
        v = (p - last) // 4
        last = p
        if v < 0x40:
            out.append(0x40 | v)
        elif v < 0x4000:
            out += bytes([0x80 | (v >> 8), v & 0xFF])
        else:
            out += bytes([0xC0 | (v >> 24), (v >> 16) & 0xFF, (v >> 8) & 0xFF, v & 0xFF])
    while len(out) % 4:
        out.append(0)
    return bytes(out)


class _Marks:
    """Repère la nature de chaque zone d'un bloc : 32 bits, 16 bits ou octets."""

    def __init__(self, size):
        self.kind = bytearray(size)   # 0 inconnu, 4 mot 32, 2 mot 16, 1 octet
        self.pointers = set()

    def mark(self, off, length, k):
        if off < 0 or off + length > len(self.kind):
            raise NjError('zone hors du bloc : 0x%x+0x%x' % (off, length))
        for i in range(off, off + length):
            if self.kind[i] and self.kind[i] != k:
                raise NjError('zone 0x%x lue deux fois avec des tailles différentes' % i)
            self.kind[i] = k

    def apply(self, src, dst_off, dst):
        """Permute dans dst (bytearray) les zones marquées 4 ou 2."""
        i = 0
        n = len(self.kind)
        while i < n:
            k = self.kind[i]
            if k == 4:
                dst[dst_off + i:dst_off + i + 4] = src[i:i + 4][::-1]
                i += 4
            elif k == 2:
                dst[dst_off + i:dst_off + i + 2] = src[i:i + 2][::-1]
                i += 2
            else:
                i += 1

    def unknown_bytes(self):
        return self.kind.count(0)


class CnkWalker:
    """Parcourt un bloc NJCM dans le boutisme source."""

    def __init__(self, data, be):
        self.d = data
        self.e = '>' if be else '<'
        self.m = _Marks(len(data))
        self.seen = set()
        self.stats = {'objects': 0, 'models': 0, 'vtypes': {}, 'ptypes': {}}

    def u32(self, o):
        return struct.unpack_from(self.e + 'I', self.d, o)[0]

    def u16(self, o):
        return struct.unpack_from(self.e + 'H', self.d, o)[0]

    def ptr(self, o):
        self.m.pointers.add(o)
        return self.u32(o)

    def walk_object(self, o):
        stack = [o]
        while stack:
            o = stack.pop()
            while o is not None:
                if o in self.seen:
                    break
                self.seen.add(o)
                self.stats['objects'] += 1
                self.m.mark(o, 0x34, 4)
                model = self.u32(o + 4)
                child = self.u32(o + 0x2C)
                sib = self.u32(o + 0x30)
                for f, v in ((4, model), (0x2C, child), (0x30, sib)):
                    if v:
                        self.m.pointers.add(o + f)
                if model:
                    self.walk_model(model)
                if child:
                    stack.append(child)
                o = sib if sib else None

    def walk_model(self, m):
        if ('m', m) in self.seen:
            return
        self.seen.add(('m', m))
        self.stats['models'] += 1
        self.m.mark(m, 0x18, 4)
        vl = self.u32(m)
        pl = self.u32(m + 4)
        if vl:
            self.m.pointers.add(m)
            self.walk_vlist(vl)
        if pl:
            self.m.pointers.add(m + 4)
            self.walk_plist(pl)

    def walk_vlist(self, o):
        if ('v', o) in self.seen:
            return
        self.seen.add(('v', o))
        for _ in range(100000):
            h = self.u32(o)
            t = h & 0xFF
            self.stats['vtypes'][t] = self.stats['vtypes'].get(t, 0) + 1
            if t == 0xFF:
                self.m.mark(o, 4, 4)
                return
            if not (32 <= t <= 50):
                raise NjError('type de sommets inconnu %d en 0x%x' % (t, o))
            n = h >> 16
            self.m.mark(o, 4 + 4 * n, 4)
            o += 4 + 4 * n
        raise NjError('liste de sommets sans fin')

    def walk_plist(self, o):
        if ('p', o) in self.seen:
            return
        self.seen.add(('p', o))
        for _ in range(1000000):
            h = self.u16(o)
            t = h & 0xFF
            self.stats['ptypes'][t] = self.stats['ptypes'].get(t, 0) + 1
            if t == 0xFF or t == 0 or 1 <= t <= 7:
                self.m.mark(o, 2, 2)
                if t == 0xFF:
                    return
                o += 2
            elif 8 <= t <= 9:
                self.m.mark(o, 4, 2)
                o += 4
            elif 16 <= t <= 31 or 56 <= t <= 58 or 64 <= t <= 75:
                n = self.u16(o + 2)
                self.m.mark(o, 4 + 2 * n, 2)
                o += 4 + 2 * n
            else:
                raise NjError('type de polygones inconnu %d en 0x%x' % (t, o))
        raise NjError('liste de polygones sans fin')


def _root_candidates(data, be, pofs):
    """Le premier objet est en 0 dans tous les fichiers observés."""
    return [0]


def swap_njcm(data, be_src, pof=None, root=0):
    """Rend (bloc permuté, statistiques). be_src : boutisme des données lues."""
    w = CnkWalker(data, be_src)
    w.walk_object(root)
    out = bytearray(data)
    w.m.apply(data, 0, out)
    st = dict(w.stats)
    st['unknown_bytes'] = w.m.unknown_bytes()
    if pof is not None:
        st['pointers_not_in_pof0'] = len(w.m.pointers - set(pof))
        st['pof0_not_walked'] = len(set(pof) - w.m.pointers)
    return bytes(out), st


def swap_njtl(data, be_src):
    e = '>' if be_src else '<'
    m = _Marks(len(data))
    m.mark(0, 8, 4)
    p, n = struct.unpack_from(e + 'II', data, 0)
    if n > 4096:
        raise NjError('NJTL : nombre de textures invalide %d' % n)
    if n:
        m.mark(p, 0xC * n, 4)
    out = bytearray(data)
    m.apply(data, 0, out)
    return bytes(out), {'textures': n}


def detect_be(data):
    """Boutisme du contenu NJCM : le pointeur de modèle du premier objet doit tenir dans le bloc."""
    chunks, _ = iff_chunks(data)
    for tag, p, sz in chunks:
        if tag == 'NJCM':
            mb = struct.unpack_from('>I', data, p + 4)[0]
            ml = struct.unpack_from('<I', data, p + 4)[0]
            okb = mb < sz and mb % 4 == 0
            okl = ml < sz and ml % 4 == 0
            if okb != okl:
                return okb
            cb = struct.unpack_from('>I', data, p + 0x2C)[0]
            cl = struct.unpack_from('<I', data, p + 0x2C)[0]
            return cb < cl
        if tag == 'NJTL':
            nb = struct.unpack_from('>I', data, p + 4)[0]
            nl = struct.unpack_from('<I', data, p + 4)[0]
            return nb < nl
    raise NjError('ni NJCM ni NJTL')


def convert(data, be_src=True):
    """Convertit un fichier .nj (ou blob NJ d'un BML/AFS) d'un boutisme à l'autre.

    Rend (octets, rapport). Les blocs GJCM/GJTL (format GC propre) lèvent NjError.
    """
    data = bytes(data)
    chunks, end = iff_chunks(data)
    if not chunks:
        raise NjError('pas un fichier IFF Ninja')
    out = bytearray(data)
    report = {'chunks': [c[0] for c in chunks], 'tail_bytes': len(data) - end}
    pof_for = {}
    # POF0 suit le bloc qu'il décrit
    for k, (tag, p, sz) in enumerate(chunks):
        if tag == 'POF0' and k > 0:
            pof_for[k - 1] = pof0_decode(data[p:p + sz])
    for k, (tag, p, sz) in enumerate(chunks):
        blob = data[p:p + sz]
        if tag == 'NJCM':
            res, st = swap_njcm(blob, be_src, pof_for.get(k))
        elif tag == 'NJTL':
            res, st = swap_njtl(blob, be_src)
        elif tag in ('POF0', 'POF1', 'POF2'):
            continue
        elif tag in ('GJCM', 'GJTL'):
            raise NjError('bloc %s : format GJ (GC), voir F6' % tag)
        else:
            report.setdefault('copied', []).append(tag)
            continue
        out[p:p + sz] = res
        report[tag] = st
    return bytes(out), report


# Nombre de mots de 16 bits par sommet de bande, après l'indice (types 64..72)
_STRIP_EXTRA = {64: 0, 65: 2, 66: 2, 67: 3, 68: 5, 69: 5, 70: 2, 71: 4, 72: 4}


def strip_triangles(blob, be, plist_off):
    """Triangles des bandes (types 64..72) d'une liste de polygones.

    Rend une liste de (type, triangle orienté) ; un triangle = 3 tuples (indice, attributs...).
    Sens : une longueur négative inverse le premier triangle ; ensuite le sens alterne."""
    e = '>' if be else '<'
    o = plist_off
    tris = []
    while True:
        h = struct.unpack_from(e + 'H', blob, o)[0]
        t = h & 0xFF
        if t == 0xFF:
            return tris
        if t == 0 or 1 <= t <= 7:
            o += 2
            continue
        if 8 <= t <= 9:
            o += 4
            continue
        size = struct.unpack_from(e + 'H', blob, o + 2)[0]
        end = o + 4 + 2 * size
        if t in _STRIP_EXTRA:
            w = struct.unpack_from(e + 'H', blob, o + 4)[0]
            nstrip = w & 0x3FFF
            uo = w >> 14
            p = o + 6
            ex = _STRIP_EXTRA[t]
            for _ in range(nstrip):
                ln = struct.unpack_from(e + 'h', blob, p)[0]
                p += 2
                verts = []
                for k in range(abs(ln)):
                    v = struct.unpack_from(e + '%dH' % (1 + ex), blob, p)
                    p += 2 * (1 + ex)
                    if k >= 2:
                        p += 2 * uo
                    verts.append(v)
                flip = ln < 0
                for k in range(len(verts) - 2):
                    a, b, c = verts[k], verts[k + 1], verts[k + 2]
                    if (k % 2 == 1) != flip:
                        a, b = b, a
                    tris.append((t, (a, b, c)))
        o = end


# Nombre de mots de 32 bits par sommet (types 32..50) ; la position est toujours en tête.
_VTX_WORDS = {32: 4, 33: 8, 34: 3, 35: 4, 36: 4, 37: 4, 38: 4, 39: 4, 40: 4, 41: 6, 42: 7, 43: 7, 44: 7,
              45: 7, 46: 7, 47: 7, 48: 4, 49: 5, 50: 5}
_VTX_NORMAL = {33: 4, 41: 3, 42: 3, 43: 3, 44: 3, 45: 3, 46: 3, 47: 3}   # position de la normale (mots)
_VTX_D8 = {35: 3, 42: 6}                                                 # couleur ARGB (mot)


def cnk_vertices(blob, be, vlist_off):
    """Sommets d'une liste de sommets chunk : {indice: (position, normale ou None, couleur ARGB ou None)}."""
    e = '>' if be else '<'
    o = vlist_off
    out = {}
    while True:
        h = struct.unpack_from(e + 'I', blob, o)[0]
        t = h & 0xFF
        if t == 0xFF:
            return out
        if t not in _VTX_WORDS:
            raise NjError('type de sommets %d non décodé' % t)
        w1 = struct.unpack_from(e + 'I', blob, o + 4)[0]
        base, n = w1 & 0xFFFF, w1 >> 16
        nw = _VTX_WORDS[t]
        p = o + 8
        for k in range(n):
            pos = struct.unpack_from(e + '3f', blob, p)
            nr = None
            if t in _VTX_NORMAL:
                nr = struct.unpack_from(e + '3f', blob, p + 4 * _VTX_NORMAL[t])
            col = None
            if t in _VTX_D8:
                col = struct.unpack_from(e + 'I', blob, p + 4 * _VTX_D8[t])[0]
            out[base + k] = (pos, nr, col)
            p += 4 * nw
        o += 4 + 4 * (h >> 16)
