"""Partage des modèles chunk identiques dans un `n.rel` ou `d.rel` DC produit par `maps.convert_nrel`.

Le GC réutilise un même modèle pour plusieurs objets ; le convertisseur écrit un arbre complet par
objet, donc une copie du modèle par objet. Ici, deux modèles identiques (liste de sommets, liste de
polygones, centre, rayon) n'en font plus qu'un : les nœuds visent le premier, les octets des autres
sont retirés, la table REL est refaite (phase 198, docs/dc/318-modeles-partages.md ; étude 340).

Exclus : les modèles des entrées à défilement UV (0x400) ou à animation de texture (0x800). Le jeu
modifie alors le chunk en place (`cnk_scroll_uv_by_texture_id`) : un modèle partagé ferait défiler
les autres objets."""
import bisect
import hashlib
import struct

from . import rel

NODE_MODEL, NODE_CHILD, NODE_SIBLING = 0x04, 0x2C, 0x30
STATIC_SIZE, ANIM_SIZE, SECTION_SIZE = 0x30, 0x3C, 0x3C
SHARE_EXCLUDED = 0x400 | 0x800


def _u32(d, o):
    return struct.unpack_from('<I', d, o)[0]


def vertex_list_size(d, o):
    """Taille d'une liste de sommets chunk : blocs (en-tête u32, mots), fin 0xFF."""
    s = o
    while True:
        h = _u32(d, o)
        o += 4
        if h & 0xFF == 0xFF:
            return o - s
        o += 4 * (h >> 16)


def polygon_list_size(d, o):
    """Taille d'une liste de polygones chunk : 0..7 bits (2 o), 8..15 tiny (4 o), sinon taille en mots."""
    s = o
    while True:
        h = struct.unpack_from('<H', d, o)[0]
        t = h & 0xFF
        if t == 0xFF:
            return o + 2 - s
        if t < 8:
            o += 2
        elif t < 16:
            o += 4
        else:
            o += 4 + 2 * struct.unpack_from('<H', d, o + 2)[0]


def _tree_models(d, o):
    out, todo, seen = [], [o], set()
    while todo:
        x = todo.pop()
        if not x or x in seen:
            continue
        seen.add(x)
        m = _u32(d, x + NODE_MODEL)
        if m:
            out.append(m)
        todo += [_u32(d, x + NODE_CHILD), _u32(d, x + NODE_SIBLING)]
    return out


def _entries(d, root):
    """(objet, drapeaux) de chaque entrée statique ou animée des sections. Les entrées « directes » du
    `n.rel` (0xC octets) n'ont pas d'objet ; celles du `d.rel` sont des statiques de 0x30."""
    n, _, _, secs = struct.unpack_from('<hhfI', d, root)
    res = []
    for i in range(n):
        sp, _dp, mp, sn, _dn, mn = struct.unpack_from('<6I', d, secs + SECTION_SIZE * i + 0x20)
        res += [(_u32(d, sp + STATIC_SIZE * k), _u32(d, sp + STATIC_SIZE * k + 0x2C)) for k in range(sn)]
        res += [(_u32(d, mp + ANIM_SIZE * k), _u32(d, mp + ANIM_SIZE * k + 0x38)) for k in range(mn)]
    return res


def share_models(data, report=None):
    """`n.rel` ou `d.rel` DC (petit-boutiste) -> même scène, modèles identiques partagés."""
    report = report if report is not None else {}
    root, relocs = rel.read_relocs(data, False)
    body = data[:rel.read_footer(data, False)['table']]
    models, excluded = set(), set()
    for obj, flags in _entries(body, root):
        ms = _tree_models(body, obj)
        models.update(ms)
        if flags & SHARE_EXCLUDED:
            excluded.update(ms)
    # un bloc (modèle, liste) n'est retiré que si tous ceux qui le visent le sont
    first, remap, users = {}, {}, {}
    for m in sorted(models):
        vl, pl = struct.unpack_from('<II', body, m)
        blocks = [(m, 0x18)]
        if vl:
            blocks.append((vl, (vertex_list_size(body, vl) + 3) & ~3))
        if pl:
            blocks.append((pl, (polygon_list_size(body, pl) + 3) & ~3))
        for b in blocks[1:]:
            users.setdefault(b, set()).add(m)
        if m in excluded:
            continue
        key = hashlib.sha1(b''.join(body[a:a + n] for a, n in blocks[1:]) + b'|%d|' % len(blocks)
                           + body[m + 8:m + 0x18]).digest()
        if key in first:
            remap[m] = first[key]
        else:
            first[key] = m
    cut = sorted({(m, m + 0x18) for m in remap}
                 | {(a, a + n) for (a, n), us in users.items() if us <= remap.keys()})
    for (a, b), (c, _) in zip(cut, cut[1:]):
        if b > c:
            raise ValueError('blocs de modèle qui se chevauchent : %x..%x et %x' % (a, b, c))
    starts = [a for a, _ in cut]
    removed = [0]
    for a, b in cut:
        removed.append(removed[-1] + b - a)

    def inside(x):
        k = bisect.bisect_right(starts, x) - 1
        return k >= 0 and x < cut[k][1]

    def moved(x):
        return x - removed[bisect.bisect_right(starts, x)]

    out, last = bytearray(), 0
    for a, b in cut:
        out += body[last:a]
        last = b
    out += body[last:]
    ptrs = []
    for p in relocs:
        if inside(p):
            continue
        v = remap.get(_u32(body, p), _u32(body, p))
        if inside(v):
            raise ValueError('pointeur %x vers un bloc retiré %x' % (p, v))
        struct.pack_into('<I', out, moved(p), moved(v))
        ptrs.append(moved(p))
    res = rel.build(bytes(out), ptrs, moved(root), False)
    report.update(share_models=len(models), share_shared=len(remap), share_excluded=len(excluded),
                  share_removed=removed[-1], share_before=len(data), share_after=len(res))
    return res
