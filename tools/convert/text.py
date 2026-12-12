"""Textes du jeu (.pr2 / .pr3) : chiffrement PSO V2, PRS, collections de chaînes.

.pr2 : u32 taille décompressée, u32 graine (boutisme natif : LE sur DC, BE sur GC), puis le flux PRS
chiffré par le chiffrement PSO V2 (mots de 32 bits natifs, XOR avec le flux de clés).
Contenu décompressé (DC) :
  - réservoir de chaînes (terminées par 0, alignées sur 4) ; des pointeurs visent parfois le milieu
    d'une chaîne (suffixe partagé) ;
  - un tableau de pointeurs par collection, à la suite (ordre libre) ;
  - en fin de fichier, la table des racines : un pointeur par collection (37 sur DC).
  Le nombre de chaînes d'une collection n'est écrit nulle part : il va jusqu'au tableau suivant.
.pr3 : même enveloppe ; contenu = en-tête de 0x20 (position de la table, nombre, 1, 0, racine, 0, 0,
0) puis les écarts u16 (en mots de 4) entre les pointeurs du .pr2, triés.
Collections DC (anglais, mesuré) : 3 = noms d'objets (596), 8 = descriptions (533).
"""
import struct
from . import prs
from .binio import align

M32 = 0xFFFFFFFF


class PsoV2Cipher:
    """Générateur de clés du chiffrement PSO V2 (table de 56 mots, soustractions)."""

    def __init__(self, seed):
        t = [0] * 57
        a = 1
        b = seed & M32
        t[56] = b
        t[55] = b
        for x in range(0x15, 0x46F, 0x15):
            i = x % 55
            b = (b - a) & M32
            t[i] = a
            a = b
            b = t[i]
        self.t = t
        for _ in range(4):
            self._mix()
        self.pos = 56

    def _mix(self):
        t = self.t
        for i in range(1, 0x19):
            t[i] = (t[i] - t[i + 0x1F]) & M32
        for i in range(0x19, 0x38):
            t[i] = (t[i] - t[i - 0x18]) & M32

    def next(self):
        if self.pos == 56:
            self._mix()
            self.pos = 1
        v = self.t[self.pos]
        self.pos += 1
        return v


def crypt(body, seed, be):
    """Chiffre ou déchiffre (même opération) ; les mots partiels sont complétés par des zéros."""
    e = '>' if be else '<'
    c = PsoV2Cipher(seed)
    buf = bytearray(body) + bytes(-len(body) % 4)
    n = len(buf) // 4
    words = struct.unpack_from(e + '%dI' % n, buf, 0)
    struct.pack_into(e + '%dI' % n, buf, 0, *[w ^ c.next() for w in words])
    return bytes(buf[:len(body)])


def unpack_file(data, be):
    """Rend (taille annoncée, graine, flux PRS déchiffré)."""
    e = '>' if be else '<'
    size, seed = struct.unpack_from(e + 'II', data, 0)
    return size, seed, crypt(data[8:], seed, be)


def pack_file(compressed, size, seed, be):
    e = '>' if be else '<'
    return struct.pack(e + 'II', size, seed) + crypt(compressed, seed, be)


def load(data, be):
    """Fichier .pr2/.pr3 -> contenu décompressé."""
    size, seed, body = unpack_file(data, be)
    return prs.decompress(body, size)


def save(content, be, seed=0x12345678, compressed=None):
    comp = prs.compress(content) if compressed is None else compressed
    return pack_file(comp, len(content), seed, be)


# ---------------------------------------------------------------- relocations (.pr3)

def build_pr3(pointer_positions, root):
    pos = sorted(pointer_positions)
    out = bytearray(struct.pack('<8I', 0x20, len(pos), 1, 0, root, 0, 0, 0))
    last = 0
    for p in pos:
        d = (p - last) // 4
        if p % 4 or d > 0xFFFF or p < last:
            raise ValueError('position de pointeur invalide 0x%x' % p)
        out += struct.pack('<H', d)
        last = p
    return bytes(out)


def parse_pr3(content):
    off, n, _, _, root = struct.unpack_from('<5I', content, 0)
    pos = []
    last = 0
    for k in range(n):
        last += 4 * struct.unpack_from('<H', content, off + 2 * k)[0]
        pos.append(last)
    return root, pos


# ---------------------------------------------------------------- collections (DC, LE)

class TextSet:
    """Collections d'un .pr2 DC décompressé, en gardant le réservoir d'origine.

    Les chaînes modifiées ou ajoutées sont écrites à la fin du réservoir ; sans modification,
    build() redonne le fichier à l'octet."""

    def __init__(self, content, ncollections=37, pointer_positions=None):
        d = bytes(content)
        self.n = ncollections
        root = len(d) - 4 * ncollections
        cols = list(struct.unpack_from('<%dI' % ncollections, d, root))
        starts = sorted(set(cols) | {root})
        self.pool = bytearray(d[:min(cols)])
        self.array_order = sorted(range(ncollections), key=lambda i: cols[i])
        self.collections = []
        for i in range(ncollections):
            o = cols[i]
            nxt = min(x for x in starts if x > o)
            self.collections.append(list(struct.unpack_from('<%dI' % ((nxt - o) // 4), d, o)))
        # Certaines entrées ne sont pas des pointeurs (ex. collection 12 du DC, fin de la 9) :
        # le .pr3 le dit ; sans lui, on juge par la valeur.
        pp = set(pointer_positions) if pointer_positions is not None else None
        self.is_ptr = []
        for i in range(ncollections):
            flags = []
            for k, v in enumerate(self.collections[i]):
                if pp is not None:
                    flags.append(cols[i] + 4 * k in pp)
                else:
                    flags.append(v < len(self.pool))
            self.is_ptr.append(flags)
        # Quelques entrées du DC pointent dans les tableaux eux-mêmes (fin de la collection 9,
        # collection 12). Elles doivent suivre leur tableau quand le réservoir grandit.
        self._array_refs = []
        for c in range(ncollections):
            for k, v in enumerate(self.collections[c]):
                if self.is_ptr[c][k] and v >= len(self.pool):
                    hit = [i for i in range(ncollections)
                           if cols[i] <= v < cols[i] + 4 * len(self.collections[i])]
                    if len(hit) != 1:
                        raise ValueError('entrée %d/%d : pointeur 0x%X hors des tableaux' % (c, k, v))
                    self._array_refs.append((c, k, v, hit[0], v - cols[hit[0]]))

    def get_bytes(self, c, k):
        if not self.is_ptr[c][k]:
            raise ValueError('entrée %d/%d : valeur, pas une chaîne' % (c, k))
        p = self.collections[c][k]
        return bytes(self.pool[p:self.pool.index(0, p)])

    def get(self, c, k, encoding='latin-1'):
        return self.get_bytes(c, k).decode(encoding, 'replace')

    def count(self, c):
        return len(self.collections[c])

    def _add_string(self, raw):
        if b'\0' in raw:
            raise ValueError('octet nul dans la chaîne')
        p = len(self.pool)
        self.pool += raw + b'\0'
        self.pool += bytes(align(len(self.pool), 4) - len(self.pool))
        return p

    def set(self, c, k, text, encoding='latin-1'):
        raw = text.encode(encoding) if isinstance(text, str) else bytes(text)
        p = self._add_string(raw)
        col = self.collections[c]
        fl = self.is_ptr[c]
        while len(col) <= k:
            col.append(p)       # les trous pointent sur la nouvelle chaîne
            fl.append(True)
        col[k] = p
        fl[k] = True

    def append(self, c, text, encoding='latin-1'):
        self.set(c, len(self.collections[c]), text, encoding)
        return len(self.collections[c]) - 1

    def build(self):
        """Rend (contenu .pr2, contenu .pr3), tous deux décompressés."""
        out = bytearray(self.pool)
        ptrs = []
        cols = [0] * self.n
        pos = len(out)
        for i in self.array_order:
            cols[i] = pos
            pos += 4 * len(self.collections[i])
        for c, k, old, i, d in self._array_refs:
            if self.collections[c][k] == old:      # entrée non remplacée : elle suit son tableau
                self.collections[c][k] = cols[i] + d
        self._array_refs = [(c, k, self.collections[c][k], i, d) for c, k, old, i, d in self._array_refs]
        for i in self.array_order:
            cols[i] = len(out)
            for v, isp in zip(self.collections[i], self.is_ptr[i]):
                if isp:
                    ptrs.append(len(out))
                out += struct.pack('<I', v)
        root = len(out)
        for i in range(self.n):
            ptrs.append(len(out))
            out += struct.pack('<I', cols[i])
        return bytes(out), build_pr3(ptrs, root)


def read_pair(pr2_data, pr3_data=None, be=False, ncollections=37):
    """Lit un couple .pr2/.pr3 DC. Rend (TextSet, infos)."""
    s2, seed2, b2 = unpack_file(pr2_data, be)
    content = prs.decompress(b2, s2)
    info = {'seed_pr2': seed2, 'size': s2}
    pos = None
    if pr3_data is not None:
        s3, seed3, b3 = unpack_file(pr3_data, be)
        info['seed_pr3'] = seed3
        info['pr3'] = prs.decompress(b3, s3)
        pos = parse_pr3(info['pr3'])[1]
    return TextSet(content, ncollections, pos), info


def write_pair(ts, seed2=0x12345678, seed3=0x12345678, be=False):
    c2, c3 = ts.build()
    return save(c2, be, seed2), save(c3, be, seed3)


def gc_collections(content, ncollections=44):
    """Contenu .pr2 GC (BE) décompressé -> listes de chaînes (octets) par collection.

    Fin du fichier : deux pointeurs BE (claviers, puis table des collections). Lecture seule."""
    d = bytes(content)
    kbd, root = struct.unpack_from('>II', d, len(d) - 8)
    cols = list(struct.unpack_from('>%dI' % ncollections, d, root))
    starts = sorted(set(cols) | {root, kbd})
    out = []
    for o in cols:
        nxt = min(x for x in starts if x > o)
        col = []
        for k in range((nxt - o) // 4):
            p = struct.unpack_from('>I', d, o + 4 * k)[0]
            col.append(d[p:d.index(0, p)] if p < min(cols) else None)
        out.append(col)
    return out
