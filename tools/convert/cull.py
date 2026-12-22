"""Rayon d'élimination hors écran des éléments de décor d'un n.rel DC (docs/dc/283-decor-hors-ecran.md).

La sphère est centrée sur la position de l'objet racine. Elle contient l'objet à toute trame de son mouvement : les
rotations ne la changent pas, les positions clés sont ajoutées. Le rayon va dans un champ que le jeu n'utilise pas (nul
dans les 124 cartes d'origine) : +4 d'un élément fixe, +8 d'un élément animé.
"""
import math
import struct
from .maps import VERTEX_WORDS

MARGIN = 1.02
BAND_MAX = 0x24000          # réserve de la liste translucide pendant le décor (SCENE_SPARE, ext/zone161/tampon308.cpp)
UNIT_POS, UNIT_SCL, SKIP_CHILD = 0x01, 0x04, 0x10


def _far(d, model):
    """Distance du sommet le plus loin de l'origine du modèle. Sa sphère GC (+8) ne contient pas toujours tous les sommets."""
    p, far = struct.unpack_from('<I', d, model)[0], 0.0
    while d[p] != 0xFF:
        head, count = struct.unpack_from('<2I', d, p)
        step = 4 * VERTEX_WORDS[head & 0xFF]
        for k in range(count >> 16):
            far = max(far, math.hypot(*struct.unpack_from('<3f', d, p + 8 + step * k)))
        p += 4 + 4 * (head >> 16)
    return far


def _tracks(d, motion, n):
    """Positions clés et échelle maximale de chaque nœud."""
    if not motion:
        return [([], 1.0)] * n
    table, _frames, kind, _inp = struct.unpack_from('<IIHH', d, motion)
    els = [b for b in (1, 2, 0x2000, 4) if kind & b]
    out = []
    for j in range(n):
        v = struct.unpack_from('<%dI' % (2 * len(els)), d, table + 8 * len(els) * j)
        pos, scl = [], 0.0
        for k, b in enumerate(els):
            for i in range(v[len(els) + k] if v[k] and b in (1, 4) else 0):
                key = struct.unpack_from('<3f', d, v[k] + 16 * i + 4)
                if b == 1:
                    pos.append(key)
                else:
                    scl = max(scl, *map(abs, key))
        out.append((pos, scl))
    return out


def object_radius(d, obj, motion=0):
    """Rayon autour de la position de l'objet racine, toutes trames comprises."""
    nodes = []

    def count(o):
        while o:
            nodes.append(o)
            count(struct.unpack_from('<I', d, o + 0x2C)[0])
            o = struct.unpack_from('<I', d, o + 0x30)[0]
    count(obj)                                                  # parcours en profondeur : l'ordre des pistes d'un mouvement
    tracks = dict(zip(nodes, _tracks(d, motion, len(nodes))))

    def reach(o):
        """(distance maximale à l'origine du père, distance maximale à la position de repos)"""
        flags, model, *pos = struct.unpack_from('<2I3f', d, o)
        scl = struct.unpack_from('<3f', d, o + 0x20)
        child = struct.unpack_from('<I', d, o + 0x2C)[0]
        keys, kscl = tracks[o]
        s = kscl or (1.0 if flags & UNIT_SCL else max(map(abs, scl)))
        r = 0.0
        if model:
            r = _far(d, model)
        while child:
            r = max(r, reach(child)[0])
            child = struct.unpack_from('<I', d, child + 0x30)[0]
        places = keys or [(0.0, 0.0, 0.0) if flags & UNIT_POS else tuple(pos)]
        return max(math.hypot(*p) for p in places) + r * s, max(math.dist(p, pos) for p in places) + r * s

    far, o = 0.0, obj
    root = struct.unpack_from('<3f', d, obj + 8)
    while o:                                                    # les frères de la racine sont dessinés aussi
        here = struct.unpack_from('<3f', d, o + 8)
        far = max(far, math.dist(here, root) + reach(o)[1])
        o = struct.unpack_from('<I', d, o + 0x30)[0]
    return far * MARGIN


def add_radii(data):
    """Remplit les rayons d'un n.rel DC ; rend (données, nombre d'éléments remplis)."""
    d = bytearray(data)
    root, = struct.unpack_from('<I', d, len(d) - 16)
    count, _view, secs = struct.unpack_from('<hxxfI', d, root)
    done = {}
    for i in range(count):
        st, _di, mo, ns, _nd, nm = struct.unpack_from('<6I', d, secs + 0x3C * i + 0x20)
        for base, n, size, at in ((st, ns, 0x30, 4), (mo, nm, 0x3C, 8)):
            for q in range(base, base + n * size, size):
                if q in done:
                    continue
                obj, motion = struct.unpack_from('<2I', d, q)
                if obj and struct.unpack_from('<I', d, q + at)[0] == 0:
                    done[q] = object_radius(data, obj, motion if at == 8 else 0)
                    struct.pack_into('<f', d, q + at, done[q])
    return bytes(d), len(done)


def bands(d, plist):
    """Octets écrits par chaque bande translucide d'une liste de polygones : 32 d'en-tête et 32 par point."""
    out = []
    while True:
        head = struct.unpack_from('<H', d, plist)[0]
        kind = head & 0xFF
        if kind == 0xFF:
            return out
        if kind < 8:
            plist += 2
            continue
        if kind < 0x10:
            plist += 4
            continue
        size = struct.unpack_from('<H', d, plist + 2)[0]
        if kind >= 0x40 and head & 0x800:
            words = size - 1 - (struct.unpack_from('<H', d, plist + 4)[0] & 0x3FFF)
            out.append(32 + 32 * (words // 3 if kind in (0x41, 0x42) else words))
        plist += 4 + 2 * size


def biggest_band(d):
    """Plus grande bande translucide des objets fixes et animés d'un n.rel DC."""
    root, = struct.unpack_from('<I', d, len(d) - 16)
    count, _view, secs = struct.unpack_from('<hxxfI', d, root)
    seen, todo, big = set(), [], 0
    for i in range(count):
        st, _di, mo, ns, _nd, nm = struct.unpack_from('<6I', d, secs + 0x3C * i + 0x20)
        for base, n, size in ((st, ns, 0x30), (mo, nm, 0x3C)):
            todo += [struct.unpack_from('<I', d, q)[0] for q in range(base, base + n * size, size)]
    while todo:
        o = todo.pop()
        if not o or o in seen:
            continue
        seen.add(o)
        model, = struct.unpack_from('<I', d, o + 4)
        plist = struct.unpack_from('<I', d, model + 4)[0] if model else 0
        if plist:
            big = max([big, *bands(d, plist)])
        todo += struct.unpack_from('<2I', d, o + 0x2C)
    return big
