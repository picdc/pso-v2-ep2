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


def _far(d, model, centre=(0.0, 0.0, 0.0)):
    """Distance du sommet le plus loin de centre (l'origine du modèle). Sa sphère GC (+8) ne contient pas toujours tous les sommets."""
    p, far = struct.unpack_from('<I', d, model)[0], 0.0
    while d[p] != 0xFF:
        head, count = struct.unpack_from('<2I', d, p)
        step = 4 * VERTEX_WORDS[head & 0xFF]
        for k in range(count >> 16):
            far = max(far, math.dist(struct.unpack_from('<3f', d, p + 8 + step * k), centre))
        p += 8 + step * (count >> 16)          # la taille du chunk (16 bits) déborde pour un grand modèle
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


def add_direct_radii(data, direct):
    """Rayons des éléments compilés : +4 de leur entrée du n.rel (0 au chargement, jamais écrit par le jeu). L'objet
    compilé commence par le centre de la sphère de son modèle ; le rayon écrit contient tous ses sommets, celui du GC non.
    Objet déplacé, tourné, à enfants ou sans sommets : 0, toujours dessiné. Rend (données, nombre de rayons)."""
    d, n = bytearray(data), 0
    (root,), (droot,) = struct.unpack_from('<I', d, len(d) - 16), struct.unpack_from('<I', direct, len(direct) - 16)
    count, secs = struct.unpack_from('<h', d, root)[0], struct.unpack_from('<I', d, root + 8)[0]
    dcount, dsecs = struct.unpack_from('<h', direct, droot)[0], struct.unpack_from('<I', direct, droot + 8)[0]
    for i in range(min(count, dcount)):
        di, nd = struct.unpack_from('<I', d, secs + 0x3C * i + 0x24)[0], struct.unpack_from('<I', d, secs + 0x3C * i + 0x30)[0]
        src, ns = (struct.unpack_from('<I', direct, dsecs + 0x3C * i + at)[0] for at in (0x20, 0x2C))
        if nd != ns:
            raise ValueError('salle %d : %d entrées compilées, %d objets' % (i, nd, ns))
        for j in range(nd):
            o, = struct.unpack_from('<I', direct, src + 0x30 * j)
            model, = struct.unpack_from('<I', direct, o + 4) if o else (0,)
            if not model or any(struct.unpack_from('<6I', direct, o + 8)) or any(struct.unpack_from('<2I', direct, o + 0x2C)):
                continue
            centre = struct.unpack_from('<3f', direct, model + 8)
            struct.pack_into('<f', d, di + 0xC * j + 4, _far(direct, model, centre) * MARGIN)
            n += 1
    return bytes(d), n


VIEW_LIMITS = {None: 800.0, 'MAP_JUNGLE02': 460.0, 'MAP_JUNGLE03': 520.0, 'MAP_JUNGLE05': 650.0, 'MAP_JUNGLE06': 650.0, 'MAP_SPACE01': 1200.0, 'MAP_SPACE02': 1300.0,
               'MAP_SEABED01': 520.0, 'MAP_SEABED02': 480.0}


def check_view(name, data):
    """Refuse une carte de l'épisode 2 qui voit trop loin : le TA déborderait sur console (docs/dc/436, 464)."""
    view, = struct.unpack_from('<f', data, struct.unpack_from('<I', data, len(data) - 16)[0] + 4)
    limit = VIEW_LIMITS.get(name.upper().rsplit('_', 1)[0], VIEW_LIMITS[None])
    if view > limit:
        raise SystemExit('%s : distance de vue %g, plus que %g (docs/dc/464-budget-ta.md)' % (name, view, limit))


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
