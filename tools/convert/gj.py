"""Modèles Ninja GC (GJ : blocs GJTL, GJCM, POF0) : lecture.

Format lu dans le code GC (dessin d'un modèle 803DAF50, paramètres 803DA90C et table de fonctions
804FD3B8, tables de correspondance 804FD3EC...) et vérifié sur les fichiers. Tout est gros-boutiste,
sauf les en-têtes IFF (petit-boutistes comme pour NJ). Les pointeurs sont relatifs au bloc GJCM.

  objet (0x34, comme NJS_OBJECT) : drapeaux, modèle, position, angles (s32), échelle, enfant, frère
  modèle (0x24) : +0 sommets, +4 (nul), +8 maillages opaques, +C maillages transparents,
                  +10 u16 nombre opaques, +12 u16 nombre transparents, +14 centre xyz, +20 rayon
  sommets : entrées de 0x10 jusqu'à l'attribut 0xFF :
            u8 attribut (1 position, 2 normale, 3 couleur 0, 5 texture 0), u8 pas en octets,
            u16 nombre, u32 format ((type << 4) | structure ; types 0-4 u8 à f32, 5-10 couleurs
            RGB565 à RGBA8), u32 données, u32 taille
  maillage (0x10) : paramètres, nombre de paramètres, liste d'affichage GX, taille en octets
  paramètre (8) : u8 type (+ 3 octets ignorés par la console), u32 valeur :
    0 format de sommet : attribut << 16 | structure << 12 | type << 8 | bits de fraction
    1 descripteur : 2 bits par attribut en (attribut * 2) : 0 absent, 1 direct, 2 indice 8, 3 indice 16
    2 éclairage : bits 0-1 canaux, 4-7 générateurs de coordonnées, 16-19 étages TEV,
      0x100 sans éclairage, 0x800 couleur matériau = couleur de sommet, 0x1000 ambiante = sommet
    4 mélange : (mode << 14) | (source << 11) | (destination << 8) | opération logique
    5 couleur de matériau RGBA ; 6, 7 deux autres couleurs RGBA (rangées, non lues par le dessin)
    8 texture : numéro (13 bits), 0x6000 unité GX (toujours 0), 0x30000 bord T, 0xC0000 bord S
      (0 bloqué, 1 répété, 2 miroir)
    9 ordre TEV : étage << 12 | coordonnée << 8 | texture << 4 | canal
    10 générateur : coordonnée << 16 | fonction << 12 | source << 4 | matrice (indice)
  liste d'affichage : octet de commande (0x90 triangles, 0x98 bande, 0xA0 éventail, 0x80 quads,
    format de sommet dans les 3 bits bas), u16 nombre de sommets, puis par sommet les champs des
    attributs présents dans l'ordre position, normale, couleur 0, texture 0 ; 0x00 = rien.
L'état (format, descripteur...) persiste d'un maillage à l'autre, comme sur la console.
"""
import struct
from . import nj

ATTR_POS, ATTR_NRM, ATTR_CLR0, ATTR_CLR1, ATTR_TEX0 = 1, 2, 3, 4, 5
ATTR_ORDER = (ATTR_POS, ATTR_NRM, ATTR_CLR0, ATTR_TEX0)  # ordre GX des champs d'un sommet
ATTR_NAMES = {1: 'pos', 2: 'nrm', 3: 'clr0', 4: 'clr1', 5: 'tex0'}
# structure (« struct type ») -> nombre de composantes
STRUCT_NCOMP = {0: 2, 1: 3, 2: 3, 3: 9, 4: 9, 5: 3, 6: 4, 7: 1, 8: 2}
STRUCT_NAMES = {0: 'pos_xy', 1: 'pos_xyz', 2: 'nrm_xyz', 3: 'nrm_nbt', 4: 'nrm_nbt3', 5: 'clr_rgb',
                6: 'clr_rgba', 7: 'tex_s', 8: 'tex_st'}
COMP_FMT = {0: ('B', 1), 1: ('b', 1), 2: ('H', 2), 3: ('h', 2), 4: ('f', 4)}
CLR_NAMES = {0: 'rgb565', 1: 'rgb8', 2: 'rgbx8', 3: 'rgba4', 4: 'rgba6', 5: 'rgba8'}
CLR_SIZE = {0: 2, 1: 3, 2: 4, 3: 2, 4: 3, 5: 4}
PRIM_NAMES = {0x80: 'quads', 0x90: 'triangles', 0x98: 'strip', 0xA0: 'fan', 0xA8: 'lines',
              0xB0: 'linestrip', 0xB8: 'points'}
PARAM_NAMES = {0: 'vtxfmt', 1: 'vtxdesc', 2: 'light', 4: 'blend', 5: 'diffuse', 6: 'color6',
               7: 'color7', 8: 'texture', 9: 'tevorder', 10: 'texgen'}


class GjError(ValueError):
    pass


def decode_color(fmt, b):
    """Couleur GX -> (r, g, b, a) en 0..255."""
    if fmt == 0:
        v = struct.unpack('>H', b)[0]
        r, g, bb = (v >> 11) & 31, (v >> 5) & 63, v & 31
        return (r * 255 // 31, g * 255 // 63, bb * 255 // 31, 255)
    if fmt == 1:
        return (b[0], b[1], b[2], 255)
    if fmt == 2:
        return (b[0], b[1], b[2], 255)
    if fmt == 3:
        v = struct.unpack('>H', b)[0]
        return tuple(((v >> s) & 15) * 17 for s in (12, 8, 4, 0))
    if fmt == 4:
        v = (b[0] << 16) | (b[1] << 8) | b[2]
        return tuple(((v >> s) & 63) * 255 // 63 for s in (18, 12, 6, 0))
    if fmt == 5:
        return (b[0], b[1], b[2], b[3])
    raise GjError('format de couleur %d' % fmt)


class VertexArray:
    def __init__(self, attr, stride, count, fmt, ptr, size):
        self.attr, self.stride, self.count, self.fmt, self.ptr, self.size = attr, stride, count, fmt, ptr, size
        self.struct = fmt & 0xF
        self.ctype = (fmt >> 4) & 0xF


class Mesh:
    def __init__(self):
        self.params = []        # (type, valeur)
        self.state = {}         # état complet au moment du dessin (après les paramètres)
        self.prims = []         # (commande, [sommet]) ; sommet = dict attribut -> indice ou valeur
        self.dl_ptr = 0
        self.dl_size = 0


class Model:
    def __init__(self, off):
        self.off = off
        self.arrays = {}        # attribut -> VertexArray
        self.opaque = []
        self.trans = []
        self.center = (0.0, 0.0, 0.0)
        self.radius = 0.0
        self.unk4 = 0
        self.values = {}        # attribut -> liste de valeurs décodées (avec le format du maillage)


class Obj:
    def __init__(self, off):
        self.off = off
        self.flags = 0
        self.model = None
        self.pos = (0.0, 0.0, 0.0)
        self.ang = (0, 0, 0)
        self.scl = (1.0, 1.0, 1.0)
        self.child = None
        self.sibling = None


class GjReader:
    """Lit un bloc GJCM (octets du bloc, pointeurs relatifs)."""

    def __init__(self, blob):
        self.d = bytes(blob)
        self.models = {}
        self.objects = {}
        self.stats = {'prims': {}, 'params': {}, 'formats': {}, 'desc': {}}
        self.state = {}         # état GX courant (persiste entre maillages et modèles)
        self.pointers = set()   # positions des pointeurs parcourus (pour comparer à POF0)

    def u32(self, o):
        return struct.unpack_from('>I', self.d, o)[0]

    def ptr(self, o):
        v = self.u32(o)
        if v:
            if v >= len(self.d):
                raise GjError('pointeur hors du bloc en 0x%x : 0x%x' % (o, v))
            self.pointers.add(o)
        return v

    def read_object(self, off):
        root = None
        stack = [(off, None, None)]
        while stack:
            o, parent, prev = stack.pop()
            if o in self.objects:
                if parent is None and prev is None and root is None:
                    return self.objects[o]      # arbre partagé (cartes)
                # sous-arbre partagé (une carte : map_boss08n.rel) : on le relie sans le relire
                self.stats['shared'] = self.stats.get('shared', 0) + 1
                if parent is not None:
                    parent.child = self.objects[o]
                if prev is not None:
                    prev.sibling = self.objects[o]
                continue
            if o + 0x34 > len(self.d):
                raise GjError('objet hors du bloc 0x%x' % o)
            ob = Obj(o)
            self.objects[o] = ob
            ob.flags = self.u32(o)
            m = self.ptr(o + 4)
            ob.pos = struct.unpack_from('>3f', self.d, o + 8)
            ob.ang = struct.unpack_from('>3i', self.d, o + 0x14)
            ob.scl = struct.unpack_from('>3f', self.d, o + 0x20)
            ch = self.ptr(o + 0x2C)
            sb = self.ptr(o + 0x30)
            if m:
                ob.model = self.models.get(m) or self.read_model(m)
            if parent is not None:
                parent.child = ob
            if prev is not None:
                prev.sibling = ob
            if root is None:
                root = ob
            if sb:
                stack.append((sb, None, ob))
            if ch:
                stack.append((ch, ob, None))
        return root

    def read_model(self, m):
        if m + 0x24 > len(self.d):
            raise GjError('modèle hors du bloc 0x%x' % m)
        md = Model(m)
        self.models[m] = md
        va = self.ptr(m)
        md.unk4 = self.u32(m + 4)
        op = self.ptr(m + 8)
        tr = self.ptr(m + 0xC)
        nop, ntr = struct.unpack_from('>HH', self.d, m + 0x10)
        md.center = struct.unpack_from('>3f', self.d, m + 0x14)
        md.radius = struct.unpack_from('>f', self.d, m + 0x20)[0]
        if va:
            o = va
            while True:
                a = self.d[o]
                if a == 0xFF:
                    break
                if a in md.arrays:
                    raise GjError('attribut %d répété' % a)
                st, cnt, fmt = struct.unpack_from('>BHI', self.d, o + 1)
                p = self.ptr(o + 8)
                sz = self.u32(o + 0xC)
                if p + sz > len(self.d):
                    raise GjError('données de sommets hors du bloc')
                md.arrays[a] = VertexArray(a, st, cnt, fmt, p, sz)
                k = (ATTR_NAMES.get(a, a), fmt)
                self.stats['formats'][k] = self.stats['formats'].get(k, 0) + 1
                o += 0x10
        for lst, p, n in ((md.opaque, op, nop), (md.trans, tr, ntr)):
            if n and not p:
                raise GjError('maillages sans pointeur')
            for i in range(n):
                lst.append(self.read_mesh(md, p + 0x10 * i))
        return md

    def read_mesh(self, md, o):
        me = Mesh()
        pp = self.ptr(o)
        np_ = self.u32(o + 4)
        me.dl_ptr = self.ptr(o + 8)
        me.dl_size = self.u32(o + 0xC)
        if np_ > 64:
            raise GjError('trop de paramètres (%d) en 0x%x' % (np_, o))
        for i in range(np_):
            t = self.d[pp + 8 * i]
            if self.d[pp + 8 * i + 1:pp + 8 * i + 4] != b'\0\0\0':
                # la console ne lit que le premier octet (803DA90C) ; vu dans 4 modèles
                self.stats['params_junk'] = self.stats.get('params_junk', 0) + 1
            v = self.u32(pp + 8 * i + 4)
            if t not in PARAM_NAMES:
                raise GjError('type de paramètre inconnu %d' % t)
            self.stats['params'][t] = self.stats['params'].get(t, 0) + 1
            me.params.append((t, v))
            if t == 0:
                self.state[('fmt', (v >> 16) & 0xFF)] = v
            else:
                self.state[t] = v
        me.state = dict(self.state)
        desc = self.state.get(1)
        if desc is None:
            raise GjError('maillage sans descripteur de sommets')
        self.stats['desc'][desc] = self.stats['desc'].get(desc, 0) + 1
        if me.dl_ptr + me.dl_size > len(self.d):
            raise GjError('liste d\'affichage hors du bloc')
        me.prims = self.decode_dl(md, me.dl_ptr, me.dl_size, desc)
        return me

    def vertex_layout(self, md, desc):
        """[(attribut, mode, taille du champ)] dans l'ordre GX."""
        lay = []
        for a in ATTR_ORDER:
            mode = (desc >> (2 * a)) & 3
            if not mode:
                continue
            if mode == 2:
                lay.append((a, mode, 1))
            elif mode == 3:
                lay.append((a, mode, 2))
            else:
                f = self.state.get(('fmt', a))
                if f is None:
                    raise GjError('attribut direct %d sans format' % a)
                stt, ct = (f >> 12) & 0xF, (f >> 8) & 0xF
                if a in (ATTR_CLR0, ATTR_CLR1):
                    sz = CLR_SIZE[ct - 5 if ct >= 5 else ct]
                else:
                    sz = COMP_FMT[ct][1] * STRUCT_NCOMP[stt]
                lay.append((a, mode, sz))
        if desc & ~(0x3 << 2 | 0x3 << 4 | 0x3 << 6 | 0x3 << 10):
            raise GjError('descripteur avec attributs non gérés : 0x%x' % desc)
        return lay

    def decode_dl(self, md, o, size, desc):
        lay = self.vertex_layout(md, desc)
        vsz = sum(s for _, _, s in lay)
        end = o + size
        prims = []
        while o < end:
            c = self.d[o]
            if c == 0:
                o += 1
                continue
            kind = c & 0xF8
            if kind not in PRIM_NAMES:
                raise GjError('commande GX inconnue 0x%02x en 0x%x' % (c, o))
            if c & 7:
                raise GjError('format de sommet %d (seul 0 est attendu)' % (c & 7))
            n = struct.unpack_from('>H', self.d, o + 1)[0]
            o += 3
            if o + n * vsz > end:
                raise GjError('primitive hors de la liste en 0x%x' % o)
            verts = []
            for _ in range(n):
                v = {}
                for a, mode, sz in lay:
                    if mode == 2:
                        v[a] = self.d[o]
                    elif mode == 3:
                        v[a] = struct.unpack_from('>H', self.d, o)[0]
                    else:
                        v[a] = ('direct', self.d[o:o + sz])
                    o += sz
                verts.append(v)
            self.stats['prims'][kind] = self.stats['prims'].get(kind, 0) + 1
            prims.append((kind, verts))
        return prims


def array_values(d, arr, fmt_param):
    """Décode un tableau de sommets avec le format du paramètre 0 (sinon celui de l'entrée)."""
    if fmt_param is not None:
        stt, ct, frac = (fmt_param >> 12) & 0xF, (fmt_param >> 8) & 0xF, fmt_param & 0xFF
    else:
        stt, ct, frac = arr.struct, arr.ctype, 0
    out = []
    if arr.attr in (ATTR_CLR0, ATTR_CLR1):
        ct = ct - 5 if ct >= 5 else ct     # types 5..10 : formats de couleur 0..5
        sz = CLR_SIZE[ct]
        for i in range(arr.count):
            p = arr.ptr + i * arr.stride
            out.append(decode_color(ct, d[p:p + sz]))
        return out
    n = STRUCT_NCOMP[stt]
    if n > 3:
        n = 3     # NBT : seule la normale
    f, s = COMP_FMT[ct]
    scale = 1.0 if ct == 4 else 1.0 / (1 << frac)
    for i in range(arr.count):
        p = arr.ptr + i * arr.stride
        v = struct.unpack_from('>%d%s' % (n, f), d, p)
        out.append(tuple(x * scale for x in v))
    return out


def model_values(rd, md):
    """Décode les tableaux d'un modèle ; le format est pris au premier maillage qui le définit."""
    fmts = {}
    for me in md.opaque + md.trans:
        for a in md.arrays:
            k = ('fmt', a)
            if k in me.state and a not in fmts:
                fmts[a] = me.state[k]
    for a, arr in md.arrays.items():
        md.values[a] = array_values(rd.d, arr, fmts.get(a))
    md.fmts = fmts
    return md.values


def split_triangles(md, edge, lo, hi):
    """Recoupe les triangles dont une arête dépasse `edge` et dont les trois sommets ont lo <= y <= hi.

    Le DC jette tout triangle qui passe derrière la caméra (dessins Simple et Easy), le GC le découpe : un grand triangle de
    sol sous les pieds du joueur disparaît. La coupe se décide arête par arête : deux triangles voisins restent joints.
    Rend le nombre de triangles ajoutés."""
    P, mids, added = md.values[ATTR_POS], {}, 0

    def long2(a, b):
        return sum((x - y) ** 2 for x, y in zip(P[a[ATTR_POS]], P[b[ATTR_POS]]))

    def middle(a, b):
        k = tuple(sorted((tuple(sorted(a.items())), tuple(sorted(b.items())))))
        if k not in mids:
            v = {}
            for at, i in a.items():
                if i == b[at]:
                    v[at] = i
                    continue
                vals = md.values[at]
                m = tuple((x + y) / 2 for x, y in zip(vals[i], vals[b[at]]))
                vals.append(tuple(int(round(x)) for x in m) if at in (ATTR_CLR0, ATTR_CLR1) else m)
                v[at] = len(vals) - 1
            mids[k] = v
        return mids[k]

    def cut(t):
        d = [long2(t[i], t[(i + 1) % 3]) for i in range(3)]
        i = max(range(3), key=lambda j: round(d[j], 3))
        if d[i] <= edge * edge:
            return [t]
        a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]
        m = middle(a, b)
        return cut((a, m, c)) + cut((m, b, c))

    for me in md.opaque + md.trans:
        out = []
        for kind, verts in me.prims:
            tri = prim_triangles(kind, verts)
            new = [cut(t) if all(lo <= P[v[ATTR_POS]][1] <= hi for v in t) else [t] for t in tri]
            if all(len(x) == 1 for x in new):
                out.append((kind, verts))
                continue
            added += sum(len(x) - 1 for x in new)
            out.append((0x90, [v for x in new for t in x for v in t]))
        me.prims = out
    return added


def split_object(ob, limit, moved=True):
    """Découpe un objet d'un seul nœud, sans rotation ni échelle, en objets d'au plus `limit` points (phase 309).

    Chaque morceau a sa position (milieu de ses points) : le test hors écran (cull.py) le juge seul. Les bandes GX restent
    entières ; elles sont réparties par moitiés, selon le plus long côté. Rend [ob] si l'objet ne s'y prête pas.
    moved (phase 338) : True ; 'fin' : découpe triangle par triangle ; False : de même, mais pour un objet compilé de d.rel,
    dont les points ne bougent pas : le centre va dans la sphère du modèle."""
    md = ob.model
    if md is None or ob.child or ob.sibling or any(ob.ang) or any(x != 1.0 for x in ob.scl):
        return [ob]
    P = md.values[ATTR_POS]
    items = []
    for kind, mes in ((0, md.opaque), (1, md.trans)):
        for k, me in enumerate(mes):
            # phase 338 : triangle par triangle, les bandes qui font le tour d'une salle ne se rangent dans aucun morceau
            for pr in me.prims if moved is True else [(0x90, list(t)) for pr in me.prims for t in prim_triangles(*pr)]:
                q = [P[v[ATTR_POS]] for v in pr[1]]
                items.append((kind, k, pr, [min(x[i] for x in q) for i in range(3)], [max(x[i] for x in q) for i in range(3)]))
    if sum(len(it[2][1]) for it in items) <= limit:
        return [ob]

    def box(its):
        return [min(it[3][i] for it in its) for i in range(3)], [max(it[4][i] for it in its) for i in range(3)]

    def halve(its):
        if sum(len(it[2][1]) for it in its) <= limit or len(its) == 1:
            return [its]
        mids = [[it[3][i] + it[4][i] for it in its] for i in range(3)]
        ax = max(range(3), key=lambda i: max(mids[i]) - min(mids[i]))
        order = sorted(range(len(its)), key=lambda j: (mids[ax][j], j))
        half, n, cut = sum(len(it[2][1]) for it in its) / 2, 0, 0
        while n < half and cut < len(its) - 1:
            n += len(its[order[cut]][2][1])
            cut += 1
        return [r for part in (order[:cut], order[cut:]) for r in halve([its[j] for j in sorted(part)])]

    out = []
    for g, its in enumerate(halve(items)):
        lo, hi = box(its)
        c = tuple((a + b) / 2 for a, b in zip(lo, hi))
        m = Model((md.off, g))
        m.arrays, m.fmts = md.arrays, getattr(md, 'fmts', {})
        m.values = dict(md.values)
        if moved:
            m.values[ATTR_POS] = [tuple(x - y for x, y in zip(v, c)) for v in P]
        else:
            m.center = c
        m.radius = max(sum((x - y) ** 2 for x, y in zip(P[v[ATTR_POS]], c)) ** 0.5 for it in its for v in it[2][1])
        for kind, src, dst in ((0, md.opaque, m.opaque), (1, md.trans, m.trans)):
            for k, me in enumerate(src):
                prims = [it[2] for it in its if it[0] == kind and it[1] == k]
                if prims:
                    n = Mesh()
                    n.params, n.state, n.prims = me.params, me.state, prims
                    dst.append(n)
        o = Obj((ob.off, g))
        o.model = m
        if moved:
            o.flags = ob.flags & ~0x1                   # la position compte
            o.pos = tuple(x + y for x, y in zip((0.0, 0.0, 0.0) if ob.flags & 0x1 else ob.pos, c))
        else:
            o.flags, o.pos = ob.flags, ob.pos
        out.append(o)
    return out


def prim_triangles(kind, verts):
    """Triangles (orientés comme la console les forme) d'une primitive GX."""
    out = []
    n = len(verts)
    if kind == 0x90:
        for i in range(0, n - 2, 3):
            out.append((verts[i], verts[i + 1], verts[i + 2]))
    elif kind == 0x98:
        for i in range(n - 2):
            if i & 1:
                out.append((verts[i + 1], verts[i], verts[i + 2]))
            else:
                out.append((verts[i], verts[i + 1], verts[i + 2]))
    elif kind == 0xA0:
        for i in range(1, n - 1):
            out.append((verts[0], verts[i], verts[i + 1]))
    elif kind == 0x80:
        for i in range(0, n - 3, 4):
            out.append((verts[i], verts[i + 1], verts[i + 2]))
            out.append((verts[i], verts[i + 2], verts[i + 3]))
    return out


class GjPart:
    """Un bloc GJCM (un fichier peut en avoir plusieurs : ItemModel.afs en a jusqu'à 4)."""

    def __init__(self, blob):
        self.blob = blob
        self.reader = GjReader(blob)
        self.root = self.reader.read_object(0)
        for md in self.reader.models.values():
            model_values(self.reader, md)
        self.pof0 = None


class GjFile:
    def __init__(self):
        self.textures = []      # noms (GJTL)
        self.parts = []
        self.chunks = []

    @property
    def reader(self):
        return self.parts[0].reader

    @property
    def root(self):
        return self.parts[0].root


def read_gjtl(blob):
    p, n = struct.unpack_from('>II', blob, 0)
    if n > 4096 or (n and p + 0xC * n > len(blob)):
        raise GjError('GJTL invalide')
    names = []
    for i in range(n):
        np_ = struct.unpack_from('>I', blob, p + 0xC * i)[0]
        if np_:
            e = blob.index(0, np_)
            names.append(blob[np_:e].decode('latin-1'))
        else:
            names.append('')
    return names


def read(data):
    """Lit un fichier GJ (IFF). Rend un GjFile."""
    chunks, _ = nj.iff_chunks(data)
    g = GjFile()
    g.chunks = [c[0] for c in chunks]
    for k, (tag, p, sz) in enumerate(chunks):
        blob = data[p:p + sz]
        if tag == 'GJTL':
            g.textures = read_gjtl(blob)
        elif tag == 'GJCM':
            part = GjPart(blob)
            if k + 1 < len(chunks) and chunks[k + 1][0] == 'POF0':
                tp, tpos, tsz = chunks[k + 1]
                part.pof0 = nj.pof0_decode(data[tpos:tpos + tsz])
            g.parts.append(part)
    if not g.parts:
        raise GjError('pas de GJCM')
    return g


def read_object_at(blob, off):
    """Lit un arbre GJ à une position donnée d'un bloc quelconque (REL de carte)."""
    r = GjReader(blob)
    root = r.read_object(off)
    for md in r.models.values():
        model_values(r, md)
    return r, root


def read_map_nrel(data):
    """Objets GJ d'une carte GC (`n.rel`, racine `fmt1` ou `fmt2`, voir docs/08-gj.md).

    Rend (lecteur, [(section, 'static' | 'anim', rang, objet racine)], positions des pointeurs du REL).
    Sections de 0x34 : +0x20 statiques (entrées de 0x10, objet en +0), +0x24 animés (entrées de 0x20,
    objet en +0, mouvement en +4), +0x28 et +0x2C leurs nombres."""
    from . import rel
    root, relocs = rel.read_relocs(data, True)
    if data[root:root + 4] not in (b'fmt1', b'fmt2'):
        raise GjError('racine fmt1/fmt2 absente')
    nsec = struct.unpack_from('>H', data, root + 8)[0]
    secs = struct.unpack_from('>I', data, root + 0x10)[0]
    r = GjReader(data)
    rs = set(relocs)
    out = []
    r.stats['map_indirect'] = 0

    def looks_like_object(o):
        if o % 4 or o + 0x34 > len(data) or struct.unpack_from('>I', data, o)[0] > 0x3FF:
            return False
        return all(struct.unpack_from('>I', data, o + f)[0] == 0 or (o + f) in rs for f in (4, 0x2C, 0x30))

    for i in range(nsec):
        so = secs + 0x34 * i
        sid = struct.unpack_from('>I', data, so)[0]
        sp, ap, sn, an = struct.unpack_from(">4I", data, so + 0x20)
        for kind, p, n, stride in (('static', sp, sn, 0x10), ('anim', ap, an, 0x20)):
            for k in range(n):
                e = p + stride * k
                o = struct.unpack_from('>I', data, e)[0]
                if e not in rs and o == 0:
                    continue
                depth = 0
                while not looks_like_object(o) and o in rs and depth < 4:
                    # entrée qui renvoie à une autre entrée de 0x10 (drapeaux 0x1xxxx) : on suit +0
                    o = struct.unpack_from('>I', data, o)[0]
                    depth += 1
                if depth:
                    r.stats['map_indirect'] += 1
                if not looks_like_object(o):
                    raise GjError('entrée %s %d de la section %d : objet introuvable' % (kind, k, i))
                out.append((sid, kind, k, r.read_object(o)))
    for md in r.models.values():
        model_values(r, md)
    return r, out, relocs


def walk(root):
    """Objets dans l'ordre de parcours (profondeur d'abord, enfant avant frère)."""
    out = []
    stack = [root]
    while stack:
        o = stack.pop()
        if o is None:
            continue
        out.append(o)
        stack.append(o.sibling)
        stack.append(o.child)
    return out


def model_triangles(md, which='all'):
    """Triangles d'un modèle : liste de (mesh, (v0, v1, v2)) ; v = dict attribut -> indice."""
    out = []
    lst = md.opaque + md.trans if which == 'all' else (md.opaque if which == 'opaque' else md.trans)
    for me in lst:
        for kind, verts in me.prims:
            for t in prim_triangles(kind, verts):
                out.append((me, t))
    return out
