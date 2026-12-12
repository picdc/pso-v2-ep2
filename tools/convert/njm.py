"""Mouvements Ninja (.njm, bloc NMDM) : GC (BE, clés d'angle courtes) -> DC (LE, clés longues).

NJS_MOTION (0xC) : pointeur vers la table des nœuds, nombre de trames (u32), type (u16, bits
1 position, 2 angle, 4 échelle), interpolation (u16). Table des nœuds : par nœud, un pointeur puis
un nombre par élément présent (n pointeurs puis n nombres de 32 bits).
Clés : position et échelle 16 octets (trame u32 + 3 flottants) des deux côtés. Angle : 16 octets sur
DC (trame u32 + 3 angles s32), 8 octets sur GC (trame u16 + 3 angles s16).
Disposition DC observée : racine, puis les clés nœud par nœud (position, angle, échelle), puis la
table des nœuds, puis POF0. GC : racine, table des nœuds, puis les clés.
Le nombre de nœuds n'est pas écrit : il est déduit de la place occupée par la table.
"""
import struct
from .nj import iff_chunks, pof0_encode, pof0_decode

ELEM_BITS = (1, 2, 4)   # position, angle, échelle


class NjmError(ValueError):
    pass


class Motion:
    def __init__(self, nframes, mtype, inp, nodes):
        self.nframes = nframes
        self.mtype = mtype
        self.inp = inp
        self.nodes = nodes      # liste de dicts {bit: [clés]} ; clé = (trame, a, b, c)


def _elems(mtype):
    if mtype & ~0x7:
        raise NjmError('type de mouvement 0x%x non pris en charge' % mtype)
    return [b for b in ELEM_BITS if mtype & b]


def parse(blob, be, short_angles=None):
    """Lit un bloc NMDM (données sans l'en-tête IFF)."""
    e = '>' if be else '<'
    md, nframes, mtype, inp = struct.unpack_from(e + 'IIHH', blob, 0)
    els = _elems(mtype)
    nel = len(els)
    ent = 8 * nel
    # La table s'étend jusqu'à la première zone de clés qui la suit (GC), ou jusqu'à la fin du
    # bloc (DC). On lit des entrées tant qu'elles restent plausibles.
    def node_entry(o):
        ptrs = struct.unpack_from(e + '%dI' % nel, blob, o)
        cnts = struct.unpack_from(e + '%dI' % nel, blob, o + 4 * nel)
        return ptrs, cnts
    starts = []
    o = md
    limit = len(blob)
    while o + ent <= limit:
        ptrs, cnts = node_entry(o)
        if any(p and (p >= len(blob) or p % 4) for p in ptrs) or any(c > 0x10000 for c in cnts):
            break
        if any(bool(p) != bool(c) for p, c in zip(ptrs, cnts)):
            break
        starts.append((ptrs, cnts))
        o += ent
        key_starts = [p for pp, _ in starts for p in pp if p]
        if key_starts and md < min(key_starts):
            limit = min(limit, min(key_starts))
    nnodes = len(starts)
    if nnodes == 0:
        raise NjmError('table des nœuds vide')
    # taille des clés d'angle : déduite de l'espacement si non donnée
    ang_bit = 2
    if short_angles is None:
        spans = []
        all_starts = sorted({p for pp, _ in starts[:nnodes] for p in pp if p} | {md, len(blob)})
        for ptrs, cnts in starts[:nnodes]:
            for b, p, c in zip(els, ptrs, cnts):
                if b == ang_bit and p and c:
                    nxt = next(x for x in all_starts if x > p)
                    spans.append((nxt - p) // c)
        short_angles = bool(spans) and max(spans) < 16
    nodes = []
    for ptrs, cnts in starts[:nnodes]:
        node = {}
        for b, p, c in zip(els, ptrs, cnts):
            keys = []
            for k in range(c):
                if b == ang_bit and short_angles:
                    keys.append(struct.unpack_from(e + 'Hhhh', blob, p + 8 * k))
                elif b == ang_bit:
                    keys.append(struct.unpack_from(e + 'Iiii', blob, p + 16 * k))
                else:
                    keys.append(struct.unpack_from(e + 'Ifff', blob, p + 16 * k))
            node[b] = keys if p else None
        nodes.append(node)
    m = Motion(nframes, mtype, inp, nodes)
    m.short_angles = short_angles
    return m


def widen_angles(m, unwrap=True):
    """Clés d'angle s16 -> s32. unwrap : chaque clé suit la précédente par le plus court chemin."""
    for node in m.nodes:
        keys = node.get(2)
        if not keys:
            continue
        out = []
        prev = None
        for f, a, b, c in keys:
            v = [a, b, c]
            if unwrap and prev is not None:
                for i in range(3):
                    d = ((v[i] - prev[i]) + 0x8000) % 0x10000 - 0x8000
                    v[i] = prev[i] + d
            out.append((f, v[0], v[1], v[2]))
            prev = v
        node[2] = out
    m.short_angles = False
    return m


def build_dc(m):
    """Écrit un bloc NMDM au format DC (LE, clés longues). Rend (données, positions des pointeurs)."""
    els = _elems(m.mtype)
    out = bytearray(0xC)
    ptrs = []
    node_ptrs = []
    for node in m.nodes:
        pp = []
        for b in els:
            keys = node.get(b)
            if not keys:
                pp.append((0, 0))
                continue
            pp.append((len(out), len(keys)))
            for k in keys:
                if b == 2:
                    if m.short_angles:
                        raise NjmError('élargir les angles avant d\'écrire')
                    out += struct.pack('<Iiii', *k)
                else:
                    out += struct.pack('<Ifff', *k)
        node_ptrs.append(pp)
    md = len(out)
    struct.pack_into('<IIHH', out, 0, md, m.nframes, m.mtype, m.inp)
    ptrs.append(0)
    for pp in node_ptrs:
        base = len(out)
        for i, (p, c) in enumerate(pp):
            ptrs.append(base + 4 * i)   # DC : POF0 liste aussi les pointeurs nuls
        out += struct.pack('<%dI' % len(pp), *[p for p, c in pp])
        out += struct.pack('<%dI' % len(pp), *[c for p, c in pp])
    return bytes(out), ptrs


def convert(data, be_src=True, unwrap=True):
    """Fichier .njm GC -> DC. Rend (octets, rapport)."""
    chunks, end = iff_chunks(data)
    out = bytearray()
    rep = {}
    for tag, p, sz in chunks:
        if tag == 'NMDM':
            m = parse(data[p:p + sz], be_src)
            rep.update(nodes=len(m.nodes), frames=m.nframes, type=m.mtype, short_angles=m.short_angles)
            if m.short_angles:
                widen_angles(m, unwrap)
            blob, ptrs = build_dc(m)
            out += b'NMDM' + struct.pack('<I', len(blob)) + blob
            pof = pof0_encode(ptrs)
            out += b'POF0' + struct.pack('<I', len(pof)) + pof
        elif tag == 'POF0':
            continue
        else:
            out += data[p - 8:p + sz]
            rep.setdefault('copied', []).append(tag)
    out += data[end:]
    return bytes(out), rep


def dc_roundtrip(data):
    """Relit un .njm DC et le réécrit (sert de test du lecteur et de l'écrivain)."""
    chunks, end = iff_chunks(data)
    tags = [c[0] for c in chunks]
    if tags[:2] != ['NMDM', 'POF0']:
        raise NjmError('disposition inattendue : %s' % tags)
    tag, p, sz = chunks[0]
    m = parse(data[p:p + sz], False, short_angles=False)
    blob, ptrs = build_dc(m)
    pof = pof0_encode(ptrs)
    out = b'NMDM' + struct.pack('<I', len(blob)) + blob + b'POF0' + struct.pack('<I', len(pof)) + pof
    return out + data[end:]
