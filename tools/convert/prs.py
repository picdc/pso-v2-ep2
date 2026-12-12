"""PRS (compression LZ de Sega) : décompression et compression.

Flux : bits de contrôle groupés par octets (bit de poids faible d'abord), intercalés avec les
octets de données. Commandes :
  1             : octet littéral
  0 0 b b + o   : copie courte, taille 2..5 (bb + 2), distance 1..256 (o - 0x100)
  0 1 + w16     : copie longue, mot LE (distance << 3 | taille - 2), taille 3..9, distance 1..8191
  0 1 + w16 + n : idem avec taille 0 dans le mot, puis un octet n : taille n + 1 (1..256)
  0 1 + 0000    : fin
Le flux ne dépend pas du boutisme : il est identique sur GC et DC.
"""


class PRSError(ValueError):
    pass


def decompress(src, expected=None):
    """Décompresse un flux PRS. Rend les octets produits."""
    out = bytearray()
    i = 0
    n_src = len(src)
    ctrl = 0
    nbits = 0

    def bit():
        nonlocal i, ctrl, nbits
        if nbits == 0:
            if i >= n_src:
                raise PRSError('fin de flux inattendue')
            ctrl = src[i]
            i += 1
            nbits = 8
        b = ctrl & 1
        ctrl >>= 1
        nbits -= 1
        return b

    try:
        while True:
            if bit():
                out.append(src[i])
                i += 1
                continue
            if bit():
                w = src[i] | (src[i + 1] << 8)
                i += 2
                if w == 0:
                    break
                dist = 0x2000 - (w >> 3)
                n = w & 7
                if n == 0:
                    n = src[i] + 1
                    i += 1
                else:
                    n += 2
            else:
                n = ((bit() << 1) | bit()) + 2
                dist = 0x100 - src[i]
                i += 1
            p = len(out) - dist
            if p < 0:
                raise PRSError('distance hors du tampon')
            if dist >= n:
                out += out[p:p + n]
            else:
                for k in range(n):
                    out.append(out[p + k])
    except IndexError:
        raise PRSError('fin de flux inattendue')
    if expected is not None and len(out) != expected:
        raise PRSError('taille %d, attendu %d' % (len(out), expected))
    return bytes(out)


class _BitWriter:
    def __init__(self):
        self.out = bytearray()
        self.cpos = -1
        self.nbits = 8

    def bit(self, b):
        if self.nbits == 8:
            self.cpos = len(self.out)
            self.out.append(0)
            self.nbits = 0
        if b:
            self.out[self.cpos] |= 1 << self.nbits
        self.nbits += 1


# Coût en bits de chaque commande (pour choisir la meilleure).
def _cost(n, dist):
    if n >= 2 and n <= 5 and dist <= 0x100:
        return 12
    if dist <= 0x1FFF:
        if 3 <= n <= 9:
            return 18
        return 26
    return None


def compress(data, depth=48, lazy=True):
    """Compresse en PRS : LZ77 glouton (avec un pas d'anticipation), chaînes de hachage."""
    data = bytes(data)
    n = len(data)
    w = _BitWriter()
    out = w.out
    head3 = {}            # clé 3 octets -> dernière position
    prev = [-1] * n       # chaîne : position précédente de même clé
    last2 = {}            # clé 2 octets -> dernière position (copies courtes de 2)
    inserted = 0

    def insert_upto(pos):
        nonlocal inserted
        while inserted < pos and inserted + 2 < n:
            k = data[inserted:inserted + 3]
            prev[inserted] = head3.get(k, -1)
            head3[k] = inserted
            last2[data[inserted:inserted + 2]] = inserted
            inserted += 1
        while inserted < pos:
            if inserted + 1 < n:
                last2[data[inserted:inserted + 2]] = inserted
            inserted += 1

    def best_match(pos):
        """Rend (taille, distance) de la meilleure copie en pos, ou (0, 0)."""
        insert_upto(pos)
        best_n = 0
        best_d = 0
        maxn = min(256, n - pos)
        if maxn < 2:
            return 0, 0
        if maxn >= 3:
            cand = head3.get(data[pos:pos + 3], -1)
            steps = 0
            while cand >= 0 and steps < depth:
                d = pos - cand
                if d > 0x1FFF:
                    break
                if data[cand + best_n] == data[pos + best_n] if best_n < maxn else False:
                    l = 3
                    while l < maxn and data[cand + l] == data[pos + l]:
                        l += 1
                    if l > best_n:
                        best_n, best_d = l, d
                        if l == maxn:
                            break
                cand = prev[cand]
                steps += 1
        if best_n < 3 or (best_n <= 5 and best_d > 0x100):
            # essai d'une copie courte (2..5 octets, distance <= 256)
            c2 = last2.get(data[pos:pos + 2], -1)
            if c2 >= 0 and pos - c2 <= 0x100:
                l = 2
                lim = min(5, maxn)
                while l < lim and data[c2 + l] == data[pos + l]:
                    l += 1
                if l >= best_n or best_n < 3:
                    if l > best_n or _cost(l, pos - c2) < _cost(best_n, best_d):
                        best_n, best_d = l, pos - c2
        if best_n == 2 and best_d > 0x100:
            return 0, 0
        return best_n, best_d

    pos = 0
    while pos < n:
        ln, dist = best_match(pos)
        if ln >= 2 and lazy and pos + 1 < n:
            ln2, d2 = best_match(pos + 1)
            # si la position suivante donne nettement mieux, on émet un littéral
            if ln2 > ln + 1 or (ln2 == ln + 1 and _cost(ln2, d2) <= _cost(ln, dist)):
                ln = 0
        if ln < 2:
            w.bit(1)
            out.append(data[pos])
            pos += 1
            continue
        if ln <= 5 and dist <= 0x100:
            w.bit(0)
            w.bit(0)
            s = ln - 2
            w.bit((s >> 1) & 1)
            w.bit(s & 1)
            out.append(0x100 - dist)
        else:
            w.bit(0)
            w.bit(1)
            word = (0x2000 - dist) << 3
            if ln <= 9:
                word |= ln - 2
                out.append(word & 0xFF)
                out.append(word >> 8)
            else:
                out.append(word & 0xFF)
                out.append(word >> 8)
                out.append(ln - 1)
        pos += ln
    w.bit(0)
    w.bit(1)
    out.append(0)
    out.append(0)
    return bytes(out)


def roundtrip_ok(data, comp=None):
    """Vrai si compress(data) relu par decompress redonne data."""
    comp = compress(data) if comp is None else comp
    return decompress(comp) == bytes(data)
