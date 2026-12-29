"""GJ (Ninja GC, listes d'affichage GX) -> Ninja chunk Dreamcast (NJCM petit-boutiste).

Choix (voir docs/08-gj.md) :
  - arbre d'objets : recopié (mêmes drapeaux, positions, angles, échelles) ;
  - sommets : un sommet chunk par triplet (position, normale, couleur) utilisé ; type 41 (VN) si
    normales, 42 (VN_D8) avec couleurs, 35 (D8) couleurs seules, 34 position seule ;
  - UV dans les bandes : type 65 (UVN, 1.0 = 255) ou 66 (UVH, 1.0 = 1023 ; option uv='uvh') ;
    type 64 sans UV (maillage sans texture, ou texture d'environnement) ;
  - par maillage : texture (chunk 8), matériau (17 diffuse, 19 diffuse + ambiante), bande(s) ;
  - bandes GX gardées telles quelles, triangles et éventails recousus en bandes (gloutonnement) ;
  - drapeaux de bande : 0x01 sans lumière, 0x02 sans spéculaire (bits 8-9 du paramètre GX 2),
    0x08 alpha (maillage transparent ou mélange actif), 0x40 environnement (générateur sur la normale).
"""
import struct
from . import gj, nj

CNK_NULL = 0
CNK_TINY = 8
CNK_MAT_D = 17
CNK_MAT_DA = 19
CNK_STRIP = 64
CNK_STRIP_UVN = 65
CNK_STRIP_UVH = 66
CNK_END = 0xFF

STRIP_IGNORE_LIGHT = 0x01
STRIP_IGNORE_SPEC = 0x02
STRIP_USE_ALPHA = 0x08
STRIP_DOUBLE_SIDE = 0x10
STRIP_ENV = 0x40


def align_list(b):
    """Liste de polygones (octets LE, fin comprise) refaite par un outil : mots nuls retirés, puis remis où il en faut un, devant la
    texture ou le matériau qui suit une bande, pour que chaque matériau commence à un multiple de 4 (voir add_head)."""
    out, o, before = bytearray(), 0, 0
    while True:
        t = b[o]
        if t == CNK_END:
            return bytes(out + b[o:o + 2])
        if t == CNK_NULL:
            o += 2
            continue
        n = 2 if t < 8 else 4 if t < 16 else 4 + 2 * struct.unpack_from('<H', b, o + 2)[0]
        if 8 <= t < 32 and not 8 <= before < 32 and len(out) % 4:
            out += b'\0\0'
        out += b[o:o + n]
        before = t
        o += n


class Opts:
    def __init__(self, uv='uvn', ambient=None, mip_adjust=4, double_side=False, flip=True,
                 stitch=True, max_strip_words=0x7FF0, mat_first=False, max_vertices=0, restitch=False):
        self.restitch = restitch        # recoud aussi les bandes GX, si cela fait moins de sommets (cartes)
        self.uv = uv                    # 'uvn' (1.0 = 255) ou 'uvh' (1.0 = 1023)
        self.ambient = ambient          # couleur ARGB ambiante (None : chunk 17, diffuse seule)
        self.mip_adjust = mip_adjust    # ajustement D des mipmaps du chunk 8 (le DC met 4)
        self.double_side = double_side  # ajoute 0x10 à toutes les bandes
        self.flip = flip                # GX et chunk ont des sens opposés (mesuré) : True par défaut
        self.stitch = stitch            # recoud les triangles isolés en bandes ('best' : départ
                                        # sur le triangle le moins voisin, 3 rotations essayées)
        self.max_strip_words = max_strip_words
        # mat_first : matériau puis texture puis bande, et chunk 8 répété devant chaque chunk de
        # bandes (ordre des cartes DC ; requis par le défilement UV du DC, qui lit la bande juste
        # après le chunk 8 : cnk_scroll_uv_by_texture_id, docs/09-cartes.md).
        self.mat_first = mat_first
        # max_vertices : découpe un modèle en plusieurs parties d'au plus N sommets (0 : jamais).
        self.max_vertices = max_vertices


class _Out:
    """Tampon LE avec relevé des pointeurs (pour POF0)."""

    def __init__(self):
        self.b = bytearray()
        self.ptrs = []

    def tell(self):
        return len(self.b)

    def align(self, a=4):
        while len(self.b) % a:
            self.b.append(0)

    def put(self, fmt, *v):
        o = len(self.b)
        self.b += struct.pack('<' + fmt, *v)
        return o

    def patch_ptr(self, at, value):
        struct.pack_into('<I', self.b, at, value)
        if value:
            self.ptrs.append(at)


def _argb(rgba):
    r, g, b, a = rgba
    return (a << 24) | (r << 16) | (g << 8) | b


def _wrap_flags(v):
    """Bords GX (S en 0xC0000, T en 0x30000 ; 0 bloqué, 1 répété, 2 miroir) -> drapeaux du chunk 8
    (0x80 miroir U, 0x40 miroir V, 0x20 bloqué U, 0x10 bloqué V)."""
    s, t = (v >> 18) & 3, (v >> 16) & 3
    f = 0
    if s == 0:
        f |= 0x20
    elif s == 2:
        f |= 0x80
    if t == 0:
        f |= 0x10
    elif t == 2:
        f |= 0x40
    return f


def _stitch(tris):
    """Recoud une liste de triangles orientés (a, b, c) en bandes : [[v0, v1, v2, ...]] où le triangle
    k est (v[k], v[k+1], v[k+2]) si k pair, (v[k+1], v[k], v[k+2]) si k impair."""
    strips = []
    if not tris:
        return strips
    edge = {}
    for i, (a, b, c) in enumerate(tris):
        for e in ((a, b), (b, c), (c, a)):
            edge.setdefault(e, []).append(i)
    used = [False] * len(tris)

    def find(u, v):
        # triangle non utilisé qui contient l'arête orientée (u, v) ; rend son troisième sommet
        for j in edge.get((u, v), ()):
            if not used[j]:
                a, b, c = tris[j]
                w = {(a, b): c, (b, c): a, (c, a): b}[(u, v)]
                return j, w
        return None, None

    for i in range(len(tris)):
        if used[i]:
            continue
        used[i] = True
        a, b, c = tris[i]
        s = [a, b, c]
        while True:
            k = len(s) - 2            # rang du triangle suivant
            u, v = s[-2], s[-1]
            # triangle k pair : (s[k], s[k+1], x) ; impair : (s[k+1], s[k], x)
            if k % 2 == 0:
                j, w = find(u, v)
            else:
                j, w = find(v, u)
            if j is None:
                break
            used[j] = True
            s.append(w)
        strips.append(s)
    return strips


def _stitch_best(tris):
    """Comme _stitch, mais chaque bande part du triangle libre qui a le moins de voisins libres, et
    garde la meilleure des trois rotations de ce triangle (bandes plus longues, donc moins de
    sommets répétés : le coût de la compilation directe DC est proportionnel à leur somme)."""
    n = len(tris)
    if not n:
        return []
    edge = {}
    for i, (a, b, c) in enumerate(tris):
        for e in ((a, b), (b, c), (c, a)):
            edge.setdefault(e, []).append(i)
    used = [False] * n

    def neighbours(i):
        a, b, c = tris[i]
        k = 0
        for u, v in ((a, b), (b, c), (c, a)):
            k += any(not used[j] and j != i for j in edge.get((v, u), ()))
        return k

    def find(u, v, taken):
        for j in edge.get((u, v), ()):
            if not used[j] and j not in taken:
                a, b, c = tris[j]
                return j, {(a, b): c, (b, c): a, (c, a): b}[(u, v)]
        return None, None

    def grow(s, first):
        taken = {first}
        order = [first]
        while True:
            k = len(s) - 2
            u, v = s[-2], s[-1]
            j, w = find(u, v, taken) if k % 2 == 0 else find(v, u, taken)
            if j is None:
                return s, order
            taken.add(j)
            order.append(j)
            s.append(w)

    import heapq
    heap = [(neighbours(i), i) for i in range(n)]
    heapq.heapify(heap)
    strips = []
    while heap:
        d, i = heapq.heappop(heap)
        if used[i]:
            continue
        nd = neighbours(i)
        if nd != d:
            heapq.heappush(heap, (nd, i))
            continue
        a, b, c = tris[i]
        best = None
        for rot in ((a, b, c), (b, c, a), (c, a, b)):
            s, order = grow(list(rot), i)
            if best is None or len(s) > len(best[0]):
                best = (s, order)
        for j in best[1]:
            used[j] = True
        strips.append(best[0])
    return strips


def _gx_strips(prims, flip, key):
    """Primitives GX -> (bandes [(sommets, inversée)], triangles isolés) au sens chunk.

    Une bande GX (0x98) forme ses triangles comme une bande chunk ; le sens visible est opposé
    (mesuré sur ItemModel : 9 840 triangles sur 9 841 retrouvés inversés). Une bande inversée
    s'écrit avec une longueur négative. Triangles (0x90), éventails (0xA0) et quads sont recousus."""
    strips, loose = [], []
    for kind, verts in prims:
        verts = [key(v) for v in verts]
        if kind == 0x98:
            strips.append((verts, flip))
        else:
            for t in gj.prim_triangles(kind, verts):
                loose.append((t[0], t[2], t[1]) if flip else t)
    return strips, loose


def _restitch(strips, loose, value):
    """Recoud tout un maillage : bandes GX défaites, triangles nuls retirés, sommets de même valeur réunis. value(sommet) :
    ce qui sera écrit. Le TA range chaque bande : moins de sommets, moins de place (docs/dc/464-budget-ta.md)."""
    canon = {}

    def one(v):
        return canon.setdefault(value(v), v)

    tris = list(loose)
    for s, neg in strips:
        for k in range(len(s) - 2):
            a, b, c = s[k:k + 3] if (k % 2 == 0) != bool(neg) else (s[k + 1], s[k], s[k + 2])
            tris.append((a, b, c))
    tris = [tuple(map(one, t)) for t in tris]
    return _stitch_best([t for t in tris if len(set(t)) == 3])


class _Part:
    """Une partie de modèle : ses sommets et sa liste de polygones (mots de 16 bits)."""

    def __init__(self):
        self.vkey = {}
        self.vlist = []
        self.pw = []


class _ModelBuilder:
    def __init__(self, md, opts, report):
        self.md = md
        self.o = opts
        self.rep = report
        self.parts = [_Part()]
        has = set(md.arrays)
        self.has_nrm = gj.ATTR_NRM in has
        self.has_clr = gj.ATTR_CLR0 in has

    @property
    def cur(self):
        return self.parts[-1]

    def key(self, v):
        """Sommet GX (dict) -> (position, normale, couleur, uv) en indices."""
        return (v.get(gj.ATTR_POS), v.get(gj.ATTR_NRM) if self.has_nrm else None,
                v.get(gj.ATTR_CLR0) if self.has_clr else None, v.get(gj.ATTR_TEX0))

    def vindex(self, v):
        key = v[:3]
        p = self.cur
        i = p.vkey.get(key)
        if i is None:
            i = len(p.vlist)
            p.vkey[key] = i
            p.vlist.append(key)
        return i

    def value(self, attr, idx, default):
        if idx is None:
            return default
        if isinstance(idx, tuple):          # attribut direct (non vu sur le disque)
            raise gj.GjError('attribut direct non converti')
        vals = self.md.values.get(attr)
        if vals is None or idx >= len(vals):
            raise gj.GjError('indice %d hors du tableau %s (%d)' % (idx, gj.ATTR_NAMES[attr],
                                                                     len(vals or ())))
        return vals[idx]

    def uv(self, v):
        idx = v[3]
        u, w = self.value(gj.ATTR_TEX0, idx, (0.0, 0.0))
        k = 1024.0 if self.o.uv == 'uvh' else 256.0
        U, V = int(round(u * k)), int(round(w * k))
        if not (-32768 <= U <= 32767 and -32768 <= V <= 32767):
            self.rep['uv_clamped'] = self.rep.get('uv_clamped', 0) + 1
            U, V = max(-32768, min(32767, U)), max(-32768, min(32767, V))
        return U & 0xFFFF, V & 0xFFFF

    def written(self, v, has_uv):
        """Valeurs écrites pour un sommet : position, normale, couleur, uv."""
        return (tuple(self.value(gj.ATTR_POS, v[0], (0.0, 0.0, 0.0))),
                tuple(self.value(gj.ATTR_NRM, v[1], (0.0, 1.0, 0.0))) if self.has_nrm else None,
                tuple(self.value(gj.ATTR_CLR0, v[2], (255, 255, 255, 255))) if self.has_clr else None,
                self.uv(v) if has_uv else None)

    def add_head(self, head):
        """Texture et matériau d'un maillage. Le jeu lit la couleur du matériau par mots de 32 bits : un mot nul complète
        une suite de longueur impaire, comme dans les fichiers de SEGA (docs/dc/630-gel-console.md). La liste commence à un multiple
        de 4 et la texture fait 4 octets : le bourrage va devant les deux, jamais entre une texture et sa bande."""
        if len(self.cur.pw) & 1:
            self.cur.pw.append(CNK_NULL)
            self.rep['null_words'] = self.rep.get('null_words', 0) + 1
        self.cur.pw += head

    def mesh_chunks(self, me, transparent):
        """Ajoute à la partie courante (ou aux suivantes) les chunks d'un maillage."""
        st = me.state
        desc = st.get(1, 0)
        tev = st.get(9, 4)
        texgen = st.get(10, 0x104A)
        light = st.get(2, 0)
        blend = st.get(4, 0x2500)
        textured = ((tev >> 4) & 0xF) != 8 and 8 in st
        env = textured and ((texgen >> 4) & 0xFF) == 1          # GX_TG_NRM
        has_uv = textured and not env and ((desc >> (2 * gj.ATTR_TEX0)) & 3) != 0
        # texture
        tex = []
        if textured:
            tv = st[8]
            fl = (self.o.mip_adjust & 0xF) | _wrap_flags(tv)
            tex = [CNK_TINY | (fl << 8), (tv & 0x1FFF) | 0x4000]
        # matériau : mélange dans l'octet haut (bits 8-13 du paramètre GX 4, même disposition)
        bl = (blend >> 8) & 0x3F
        dif = _argb(struct.pack('>I', st.get(5, 0xFFFFFFFF)))
        cols = [dif]
        mt = CNK_MAT_D
        if self.o.ambient is not None:
            cols.append(self.o.ambient)
            mt = CNK_MAT_DA
        mat = [mt | (bl << 8), 2 * len(cols)]
        for c in cols:
            mat += [c & 0xFFFF, c >> 16]
        head = (mat + tex) if self.o.mat_first else (tex + mat)
        # bandes
        flags = 0
        if light & 0x100:
            flags |= STRIP_IGNORE_LIGHT
        if light & 0x200:
            flags |= STRIP_IGNORE_SPEC
        if transparent or (blend >> 14) & 3:
            flags |= STRIP_USE_ALPHA
        if env:
            flags |= STRIP_ENV
        if self.o.double_side:
            flags |= STRIP_DOUBLE_SIDE
        stype = (CNK_STRIP_UVH if self.o.uv == 'uvh' else CNK_STRIP_UVN) if has_uv else CNK_STRIP
        strips, loose = _gx_strips(me.prims, self.o.flip, self.key)
        if self.o.stitch:
            strips += [(x, False) for x in (_stitch_best(loose) if self.o.stitch == 'best'
                                            else _stitch(loose))]
        else:
            strips += [(list(t), False) for t in loose]
        if self.o.restitch:
            new = _restitch(strips, [], lambda v: self.written(v, has_uv))
            cost = lambda q: sum(map(len, q)) + len(q)                                          # noqa: E731
            if cost(new) < cost([x for x, _ in strips]):
                strips = [(x, False) for x in new]
        self.rep['strips'] = self.rep.get('strips', 0) + len(strips)
        self.rep['triangles'] = self.rep.get('triangles', 0) + sum(len(x) - 2 for x, _ in strips)
        # découpe en chunks de taille bornée, et en parties si le nombre de sommets est borné
        st_ = {'body': [], 'n': 0}
        self.add_head(head)
        lim = self.o.max_vertices

        def flush():
            if st_['n']:
                self.cur.pw.extend([stype | (flags << 8), len(st_['body']) + 1, st_['n']] + st_['body'])
            st_['body'], st_['n'] = [], 0

        for s, neg in strips:
            if lim:
                new = len({v[:3] for v in s} - self.cur.vkey.keys())
                if new > lim:
                    raise gj.GjError('bande de %d sommets > limite %d' % (new, lim))
                if self.cur.vlist and len(self.cur.vlist) + new > lim:
                    flush()
                    self.parts.append(_Part())
                    self.add_head(head)
                    self.rep['split_parts'] = self.rep.get('split_parts', 0) + 1
            sw = [(-len(s) if neg else len(s)) & 0xFFFF]
            for v in s:
                sw.append(self.vindex(v))
                if has_uv:
                    sw += list(self.uv(v))
            if st_['n'] and (len(st_['body']) + len(sw) + 1 > self.o.max_strip_words
                             or st_['n'] >= 0x3FFF):
                flush()
                if self.o.mat_first:
                    self.cur.pw += tex
            st_['body'] += sw
            st_['n'] += 1
        flush()

    def build(self, out):
        """Écrit, pour chaque partie, liste de polygones puis liste de sommets ; rend [(vlist, plist)]."""
        md = self.md
        for me in md.opaque:
            self.mesh_chunks(me, False)
        for me in md.trans:
            self.mesh_chunks(me, True)
        res = []
        for part in self.parts:
            res.append(self._write_part(out, part))
        return res

    def _write_part(self, out, part):
        pw = part.pw + [CNK_END]
        n = len(part.vlist)
        if n > 0xFFFF:
            raise gj.GjError('trop de sommets (%d)' % n)
        self.rep['vertices'] = self.rep.get('vertices', 0) + n
        self.rep['max_vertices'] = max(self.rep.get('max_vertices', 0), n)
        out.align(4)
        plist = out.tell()
        for w in pw:
            out.put('H', w & 0xFFFF)
        out.align(4)
        vlist = out.tell()
        if n:
            if self.has_nrm and self.has_clr:
                vt, nw = 42, 7
            elif self.has_nrm:
                vt, nw = 41, 6
            elif self.has_clr:
                vt, nw = 35, 4
            else:
                vt, nw = 34, 3
            self.rep.setdefault('vtypes', {})
            self.rep['vtypes'][vt] = self.rep['vtypes'].get(vt, 0) + 1
            out.put('I', vt | ((1 + nw * n) << 16))
            out.put('I', n << 16)
            for (pi, ni, ci) in part.vlist:
                out.put('3f', *self.value(gj.ATTR_POS, pi, (0.0, 0.0, 0.0)))
                if self.has_nrm:
                    out.put('3f', *self.value(gj.ATTR_NRM, ni, (0.0, 1.0, 0.0)))
                if self.has_clr:
                    out.put('I', _argb(self.value(gj.ATTR_CLR0, ci, (255, 255, 255, 255))))
        out.put('I', CNK_END)
        return vlist, plist


def convert_tree(root, opts=None, report=None):
    """Arbre GJ (gj.Obj) -> bloc NJCM LE (octets, positions des pointeurs). Racine en 0.

    Un modèle découpé en parties (opts.max_vertices) garde la première ; les autres vont dans des
    objets ajoutés en tête des enfants (position, angles et échelle unitaires : drapeaux 0x7). Ne pas
    découper un arbre animé : les nœuds ajoutés décaleraient le mouvement."""
    opts = opts or Opts()
    report = report if report is not None else {}
    objs = gj.walk(root)
    out = _Out()
    built = {}
    # modèles d'abord (le nombre de parties décide des objets ajoutés)
    models_out = _Out()
    for ob in objs:
        md = ob.model
        if md is None or md.off in built:
            continue
        b = _ModelBuilder(md, opts, report)
        parts = b.build(models_out)
        mposs = []
        for vl, pl in parts:
            models_out.align(4)
            m = models_out.tell()
            models_out.put('II', 0, 0)
            models_out.put('3f', *md.center)
            models_out.put('f', md.radius)
            # positions relevées même si la valeur relative est 0 (relogées plus bas)
            struct.pack_into('<II', models_out.b, m, vl, pl)
            models_out.ptrs += [m, m + 4]
            mposs.append(m)
        built[md.off] = mposs
        report['models'] = report.get('models', 0) + 1
    # objets : (objet GJ ou None pour un objet ajouté, modèle, enfant, frère)
    nodes = []
    index = {}
    for ob in objs:
        index[id(ob)] = len(nodes)
        nodes.append([ob, None, None, None])
    extra = []
    for ob in objs:
        k = index[id(ob)]
        mp = built.get(ob.model.off) if ob.model is not None else None
        nodes[k][1] = mp[0] if mp else None
        child = index[id(ob.child)] if ob.child is not None else None
        if mp and len(mp) > 1:
            prev = child if not (ob.flags & 0x10) else None
            for m in reversed(mp[1:]):
                nodes.append([None, m, None, prev])
                prev = len(nodes) - 1
                extra.append(prev)
            child = prev
        nodes[k][2] = child
        nodes[k][3] = index[id(ob.sibling)] if ob.sibling is not None else None
    pos = []
    for ob, m, c, s in nodes:
        pos.append(out.tell())
        if ob is not None:
            fl = ob.flags & ~0x10 if (c is not None and ob.model is not None
                                       and len(built.get(ob.model.off, ())) > 1) else ob.flags
            out.put('I', fl)
            out.put('I', 0)
            out.put('3f', *ob.pos)
            out.put('3i', *ob.ang)
            out.put('3f', *ob.scl)
        else:
            out.put('I', 0x7)
            out.put('I', 0)
            out.put('3f', 0.0, 0.0, 0.0)
            out.put('3i', 0, 0, 0)
            out.put('3f', 1.0, 1.0, 1.0)
        out.put('II', 0, 0)
    base = out.tell()
    out.b += models_out.b
    for p in models_out.ptrs:
        v = struct.unpack_from('<I', out.b, base + p)[0]
        out.patch_ptr(base + p, v + base)
    for k, (ob, m, c, s) in enumerate(nodes):
        o = pos[k]
        if m is not None:
            out.patch_ptr(o + 4, base + m)
        if c is not None:
            out.patch_ptr(o + 0x2C, pos[c])
        if s is not None:
            out.patch_ptr(o + 0x30, pos[s])
    report['objects'] = report.get('objects', 0) + len(nodes)
    if extra:
        report['split_objects'] = report.get('split_objects', 0) + len(extra)
    out.align(4)
    return bytes(out.b), sorted(out.ptrs)


def _iff(tag, blob):
    return tag.encode() + struct.pack('<I', len(blob)) + blob


def convert(data, opts=None):
    """Fichier GJ (GJTL, GJCM, POF0...) -> fichier NJ DC (NJTL, POF0, NJCM, POF0...). Rend (octets, rapport)."""
    chunks, end = nj.iff_chunks(data)
    g = gj.read(data)
    rep = {'chunks': [c[0] for c in chunks], 'parts': []}
    out = bytearray()
    k = 0
    for i, (tag, p, sz) in enumerate(chunks):
        blob = data[p:p + sz]
        if tag == 'GJTL':
            sw, _ = nj.swap_njtl(blob, True)
            out += _iff('NJTL', sw)
            if i + 1 < len(chunks) and chunks[i + 1][0] == 'POF0':
                q = chunks[i + 1]
                out += _iff('POF0', data[q[1]:q[1] + q[2]])
        elif tag == 'GJCM':
            prep = {}
            cnk, ptrs = convert_tree(g.parts[k].root, opts, prep)
            k += 1
            rep['parts'].append(prep)
            out += _iff('NJCM', cnk)
            out += _iff('POF0', nj.pof0_encode(ptrs))
        elif tag == 'POF0':
            continue
        else:
            rep.setdefault('copied', []).append(tag)
            out += _iff(tag, blob)
    return bytes(out), rep
