"""Mouvements Ninja (.njm, blocs NMDM et NCAM) : GC (BE, clés d'angle courtes) -> DC (LE, clés longues).

NJS_MOTION (0xC) : pointeur vers la table des nœuds, nombre de trames (u32), type (u16, un bit par
élément), interpolation (u16 : bits 0-5 = nombre d'éléments, 0x40 spline, 0x80 utilisateur). Table
des nœuds : par nœud, un pointeur puis un nombre par élément présent (n pointeurs puis n nombres).

Éléments (bits du type), dans l'ordre des emplacements de la table (lu dans le lecteur de mouvement
DC 8C0C4854 `motion_player_set_track_evaluators` : position, rotation, échelle) :

| bit | élément | clé DC |
|---|---|---|
| 0x1 | position | trame u32 + 3 flottants (16) |
| 0x2 | angles | trame u32 + 3 s32 (16) ; GC : trame u16 + 3 s16 (8) |
| 0x2000 | quaternion | trame u32 + 4 flottants (20), mêmes des deux côtés |
| 0x4 | échelle | 16 |
| 0x8 | vecteur | 16 |
| 0x40 | cible (caméra) | 16 |
| 0x80 | roulis (caméra) | trame u32 + s32 (8) |
| 0x100 | angle de vue (caméra) | trame u32 + s32 (8) |

0x2001 = position + quaternion (8C0C3F78 `motion_key_interp_quaternion`, clés de 0x14). Le bloc
NCAM porte le même NJS_MOTION, avec les éléments de caméra (0x1C1 : position, cible, roulis, angle).
Sommets (0x10), normales (0x20), lumières (0x200 et plus) : non pris en charge (aucun vu).

Disposition DC observée : racine, puis les clés nœud par nœud et élément par élément, puis la
table des nœuds, puis POF0 (qui liste aussi les pointeurs nuls de la table). GC : racine, table des
nœuds, puis les clés. Le nombre de nœuds n'est pas écrit : il est déduit de la place de la table.
"""
import struct
from .nj import iff_chunks, pof0_encode, pof0_decode

# ordre des emplacements, format et taille des clés (côté DC ; angles GC courts : 'Hhhh', 8)
ELEMS = ((0x1, 'Ifff'), (0x2, 'Iiii'), (0x2000, 'Iffff'), (0x4, 'Ifff'), (0x8, 'Ifff'),
         (0x40, 'Ifff'), (0x80, 'Ii'), (0x100, 'Ii'))
KEY_FMT = dict(ELEMS)
ELEM_BITS = tuple(b for b, _ in ELEMS)
SUPPORTED = sum(ELEM_BITS)
ANG = 0x2
TAGS = ('NMDM', 'NCAM')


class NjmError(ValueError):
    pass


class Motion:
    def __init__(self, nframes, mtype, inp, nodes):
        self.nframes = nframes
        self.mtype = mtype
        self.inp = inp
        self.nodes = nodes      # liste de dicts {bit: [clés] ou None} ; clé = (trame, valeurs…)
        self.short_angles = False
        self.table_first = False    # table des nœuds avant les clés (GC)


def _elems(mtype, inp=None):
    if mtype & ~SUPPORTED or (mtype & 0x2 and mtype & 0x2000):
        raise NjmError('type de mouvement 0x%x non pris en charge' % mtype)
    els = [b for b in ELEM_BITS if mtype & b]
    if inp is not None and (inp & 0x3F) != len(els):
        raise NjmError('type 0x%x : %d éléments, interpolation 0x%x' % (mtype, len(els), inp))
    return els


def key_size(b, short_angles=False):
    if b == ANG and short_angles:
        return 8
    return struct.calcsize('<' + KEY_FMT[b])


def parse(blob, be, short_angles=None):
    """Lit un bloc NMDM ou NCAM (données sans l'en-tête IFF)."""
    e = '>' if be else '<'
    md, nframes, mtype, inp = struct.unpack_from(e + 'IIHH', blob, 0)
    els = _elems(mtype, inp)
    nel = len(els)
    ent = 8 * nel
    # La table s'étend jusqu'à la première zone de clés qui la suit (GC), ou jusqu'à la fin du
    # bloc (DC). On lit des entrées tant qu'elles restent plausibles.
    starts = []
    o = md
    limit = len(blob)
    while o + ent <= limit:
        ptrs = struct.unpack_from(e + '%dI' % nel, blob, o)
        cnts = struct.unpack_from(e + '%dI' % nel, blob, o + 4 * nel)
        if any(p and (p >= len(blob) or p % 4) for p in ptrs) or any(c > 0x10000 for c in cnts):
            break
        if any(bool(p) != bool(c) for p, c in zip(ptrs, cnts)):
            break
        starts.append((ptrs, cnts))
        o += ent
        key_starts = [p for pp, _ in starts for p in pp if p]
        if key_starts and md < min(key_starts):
            limit = min(limit, min(key_starts))
    if not starts:
        raise NjmError('table des nœuds vide')
    # taille des clés d'angle : déduite de l'espacement si non donnée
    if short_angles is None:
        spans = []
        all_starts = sorted({p for pp, _ in starts for p in pp if p} | {md, len(blob)})
        for ptrs, cnts in starts:
            for b, p, c in zip(els, ptrs, cnts):
                if b == ANG and p and c:
                    nxt = next(x for x in all_starts if x > p)
                    spans.append((nxt - p) // c)
        short_angles = bool(spans) and max(spans) < 16
    nodes = []
    for ptrs, cnts in starts:
        node = {}
        for b, p, c in zip(els, ptrs, cnts):
            if not p:
                node[b] = None
                continue
            fmt = 'Hhhh' if (b == ANG and short_angles) else KEY_FMT[b]
            sz = struct.calcsize('<' + fmt)
            if p + sz * c > len(blob):
                raise NjmError('clés hors du bloc')
            node[b] = [struct.unpack_from(e + fmt, blob, p + sz * k) for k in range(c)]
        nodes.append(node)
    m = Motion(nframes, mtype, inp, nodes)
    m.short_angles = short_angles
    keys = [p for pp, _ in starts for p in pp if p]
    m.table_first = not keys or md < min(keys)     # disposition GC
    return m


def widen_angles(m, unwrap=True):
    """Clés d'angle s16 -> s32. unwrap : chaque clé suit la précédente par le plus court chemin."""
    for node in m.nodes:
        keys = node.get(ANG)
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
        node[ANG] = out
    m.short_angles = False
    return m


def _put_keys(out, e, b, keys, short):
    fmt = 'Hhhh' if (b == ANG and short) else KEY_FMT[b]
    for k in keys:
        out += struct.pack(e + fmt, *k)


def build(m, be=False, gc_layout=None, null_ptrs=True):
    """Écrit un bloc NMDM/NCAM. Rend (données, positions des pointeurs).

    gc_layout (par défaut : be) : table des nœuds avant les clés (GC), sinon après (DC).
    null_ptrs : POF0 liste aussi les pointeurs nuls de la table (DC : 487 fichiers sur 488)."""
    if gc_layout is None:
        gc_layout = be
    e = '>' if be else '<'
    els = _elems(m.mtype)
    nel = len(els)
    out = bytearray(0xC)
    md = 0xC
    if gc_layout:
        out += bytes(8 * nel * len(m.nodes))
    rows = []
    for node in m.nodes:
        row = []
        for b in els:
            keys = node.get(b)
            if not keys:
                row.append((0, 0))
                continue
            row.append((len(out), len(keys)))
            _put_keys(out, e, b, keys, m.short_angles)
        rows.append(row)
    if not gc_layout:
        md = len(out)
        out += bytes(8 * nel * len(m.nodes))
    struct.pack_into(e + 'IIHH', out, 0, md, m.nframes, m.mtype, m.inp)
    ptrs = [0]
    for j, row in enumerate(rows):
        base = md + 8 * nel * j
        struct.pack_into(e + '%dI' % nel, out, base, *[p for p, c in row])
        struct.pack_into(e + '%dI' % nel, out, base + 4 * nel, *[c for p, c in row])
        for i, (p, c) in enumerate(row):
            if p or null_ptrs:
                ptrs.append(base + 4 * i)
    return bytes(out), sorted(ptrs)


def build_dc(m):
    """Bloc au format DC (LE, clés longues, table après les clés)."""
    if m.short_angles:
        raise NjmError('élargir les angles avant d\'écrire au format DC')
    return build(m, False, False)


def convert(data, be_src=True, unwrap=True):
    """Fichier .njm GC -> DC. Rend (octets, rapport)."""
    chunks, end = iff_chunks(data)
    out = bytearray()
    rep = {}
    for tag, p, sz in chunks:
        if tag in TAGS:
            m = parse(data[p:p + sz], be_src)
            rep.update(nodes=len(m.nodes), frames=m.nframes, type=m.mtype, short_angles=m.short_angles)
            if tag != 'NMDM':
                rep['tag'] = tag
            if m.short_angles:
                widen_angles(m, unwrap)
            blob, ptrs = build_dc(m)
            out += tag.encode() + struct.pack('<I', len(blob)) + blob
            pof = pof0_encode(ptrs)
            out += b'POF0' + struct.pack('<I', len(pof)) + pof
        elif tag == 'POF0':
            continue
        else:
            out += data[p - 8:p + sz]
            rep.setdefault('copied', []).append(tag)
    out += data[end:]
    return bytes(out), rep


def roundtrip(data, be):
    """Relit un .njm et le réécrit dans le même format (boutisme, disposition, taille des clés).

    Sert de test du lecteur et de l'écrivain. POF0 : avec ou sans pointeurs nuls, comme l'original."""
    chunks, end = iff_chunks(data)
    tags = [c[0] for c in chunks]
    if len(tags) < 2 or tags[0] not in TAGS or tags[1] != 'POF0':
        raise NjmError('disposition inattendue : %s' % tags)
    tag, p, sz = chunks[0]
    blob = data[p:p + sz]
    m = parse(blob, be, short_angles=None if be else False)
    _, pp, psz = chunks[1]
    orig = set(pof0_decode(data[pp:pp + psz]))
    _, with_null = build(m, be, m.table_first, True)
    null_ptrs = orig >= set(with_null)
    out, ptrs = build(m, be, m.table_first, null_ptrs)
    pof = pof0_encode(ptrs)
    res = (tag.encode() + struct.pack('<I', len(out)) + out + b'POF0' + struct.pack('<I', len(pof)) + pof)
    return res + data[chunks[1][1] + chunks[1][2]:]


def dc_roundtrip(data):
    return roundtrip(data, False)


def swap(data, be_src):
    """Change le boutisme d'un .njm sans changer sa disposition ni la taille des clés."""
    chunks, end = iff_chunks(data)
    out = bytearray()
    for tag, p, sz in chunks:
        if tag in TAGS:
            m = parse(data[p:p + sz], be_src)
            blob, ptrs = build(m, not be_src, m.table_first)
            out += tag.encode() + struct.pack('<I', len(blob)) + blob
        else:
            out += data[p - 8:p + sz]
    return bytes(out) + data[end:]
