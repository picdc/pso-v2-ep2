"""BML (paquet de modèles, mouvements et textures) : lecture et écriture.

En-tête de 0x40 : +0 u32 (0), +4 nombre d'entrées, +8 quatre octets de drapeaux identiques sur GC et
DC (50 01 00 00 ou 50 00 00 00, soit 0x150/0x50 lu en LE), reste nul.
Entrées de 0x40 : nom (0x20), taille compressée, mot +0x24 (rôle inconnu), taille décompressée,
taille compressée et décompressée de la texture attachée (PVM/GVM, PRS), trois mots nuls.
Champs gros-boutistes sur GC. Données à partir du premier secteur de 0x800 après l'index ; chaque
bloc est aligné sur 0x20 si le drapeau 0x100 est mis, sinon sur 0x800.
"""
import struct
from .binio import align
from . import prs


class BmlEntry:
    def __init__(self, name, data, dsize, tex=b'', tex_dsize=0, unk24=0, tail=(0, 0, 0)):
        self.name = name
        self.data = data            # flux PRS
        self.dsize = dsize
        self.tex = tex              # flux PRS de la texture, ou b''
        self.tex_dsize = tex_dsize
        self.unk24 = unk24
        self.tail = tail

    def payload(self):
        return prs.decompress(self.data) if self.dsize else self.data

    def texture(self):
        if not self.tex:
            return None
        return prs.decompress(self.tex) if self.tex_dsize else self.tex


class BmlArchive:
    def __init__(self, entries, flags=b'\x50\x01\x00\x00', head0=0, align_override=None):
        self.entries = entries
        self.flags = flags
        self.head0 = head0
        self.align_override = align_override  # quelques BML GC alignent sur 0x800 malgré le drapeau

    @property
    def block_align(self):
        if self.align_override:
            return self.align_override
        return 0x20 if self.flags[1] & 1 else 0x800


def detect_be(data):
    """Boutisme de l'index : le nombre d'entrées le plus petit l'emporte (un BML GC est LE)."""
    nb, = struct.unpack_from('>I', data, 4)
    nl, = struct.unpack_from('<I', data, 4)
    return nb <= nl


def read(data, be=None):
    if be is None:
        be = detect_be(data)
    arc = _read(data, be, None)
    if arc.end != len(data):
        other = 0x800 if arc.block_align == 0x20 else 0x20
        arc2 = _read(data, be, other)
        if arc2.end == len(data):
            return arc2
    return arc


def _read(data, be, align_override):
    e = '>' if be else '<'
    head0, n = struct.unpack_from(e + 'II', data, 0)
    flags = bytes(data[8:12])
    arc = BmlArchive([], flags, head0, align_override)
    al = arc.block_align
    off = align(0x40 + 0x40 * n, 0x800)
    for k in range(n):
        p = 0x40 + 0x40 * k
        name = data[p:p + 0x20].split(b'\0')[0].decode('latin-1')
        csz, unk, dsz, cg, dg, t0, t1, t2 = struct.unpack_from(e + '8I', data, p + 0x20)
        blob = bytes(data[off:off + csz])
        off = align(off + csz, al)
        tex = b''
        if cg:
            tex = bytes(data[off:off + cg])
            off = align(off + cg, al)
        arc.entries.append(BmlEntry(name, blob, dsz, tex, dg, unk, (t0, t1, t2)))
    arc.end = off
    return arc


def write(arc, be=False):
    e = '>' if be else '<'
    n = len(arc.entries)
    if any(ent.tex for ent in arc.entries) and not arc.flags[1]:
        # sans ce drapeau, le jeu lit le bloc de textures à la place du modèle suivant (docs/dc/493)
        arc.flags = arc.flags[:1] + b'\x01' + arc.flags[2:]
    out = bytearray(align(0x40 + 0x40 * n, 0x800))
    struct.pack_into(e + 'II', out, 0, arc.head0, n)
    out[8:12] = arc.flags
    al = arc.block_align
    for k, ent in enumerate(arc.entries):
        p = 0x40 + 0x40 * k
        nm = ent.name.encode('latin-1')
        if len(nm) > 0x20:
            raise ValueError('nom trop long : %s' % ent.name)
        out[p:p + len(nm)] = nm
        struct.pack_into(e + '8I', out, p + 0x20, len(ent.data), ent.unk24, ent.dsize,
                         len(ent.tex), ent.tex_dsize if ent.tex else 0, *ent.tail)
        out += ent.data
        out += bytes(align(len(out), al) - len(out))
        if ent.tex:
            out += ent.tex
            out += bytes(align(len(out), al) - len(out))
    # le fichier s'arrête au dernier bloc aligné (observé : taille = fin alignée)
    return bytes(out)
