"""Cartes GC -> DC (F7) : `n.rel` (+ `d.rel`), `c.rel`, `.tam`, `t.rel`, `r.rel`, textures et ciel.

Formats et sens des champs : docs/09-cartes.md. Lu dans le code DC (build/src de pso-v2-decomp :
TScene.c, str_csnVector.c, TRaderMapCore.c, TEF_PvrWave.c) et dans le C décompilé GC (hors dépôt),
puis mesuré sur les cartes présentes des deux côtés. Rien n'est recopié de pso-gc ni de newserv.

DC, `n.rel` (petit-boutiste, REL) :
  racine (0x18)  : s16 nombre de sections, s16 0, f32 distance de vue, sections, NJS_TEXLIST, 0, 0
  section (0x3C) : u32 id, f32[3] position, s32[3] angles, f32 rayon, +0x20 statiques (0x30),
                   +0x24 directs (0xC), +0x28 animés (0x3C), +0x2C/+0x30/+0x34 leurs nombres,
                   +0x38 drapeaux (0x1000 visible, 0x20 sans transformation)
  statique (0x30): objet, 0, +0x08 défilement UV (u16 id ; le reste vient du .tam), +0x1C animation
                   de texture (u16 id), +0x2C drapeaux
  direct (0xC)   : objet compilé (rempli au chargement), 0, drapeaux (0x1000)
  animé (0x3C)   : objet, mouvement, 0, f32 trame, f32 vitesse, +0x14 défilement UV, +0x28 animation
                   de texture, +0x38 drapeaux
`d.rel` : même racine et mêmes sections ; seules les statiques (0x30, drapeaux 8 ou 0x18) servent ; le
jeu les compile (njCnkDirectObjectCompile) dans un tampon de taille fixe par zone.
Drapeaux DC d'une entrée : 1 njCnkEasyDraw, 2 njCnkSimpleDraw, 4 EasyMulti, 0x80 EasyDrawModel,
0x10 sans brouillard, 0x400 défilement UV, 0x800 animation de texture, 0x1000 visible (calculé).

GC, `n.rel` (gros-boutiste) : racine `fmt1`/`fmt2` (0x30), u16 nombre en +8, f32 distance en +0xC,
sections en +0x10, NJS_TEXLIST en +0x14. Section 0x34 : statiques (0x10 : objet, UV*, animation*,
drapeaux), animés (0x20 : objet, mouvement, 0, trame, vitesse, UV*, animation*, drapeaux), nombres,
drapeaux. Drapeaux GC : 1 sans brouillard, 0x20 défilement UV, 0x40 animation de texture,
0x200 entrée indirecte (le mot +0 vise une structure dont +0 est l'objet), 0x200000 / 0x400000
dessin « Easy » / « Simple », 0x4000000 pas d'animation ; 0x2, 0x10, 0x80, 0x100, 0x400 : effets GX
propres au GC (projection, texture indirecte, passe), sans équivalent DC.
"""
import math
import struct

from . import rel, gj, gj2nj, nj, share

# --- constantes (sens : docs/09-cartes.md) ---
GC_FOG_OFF = 0x1
GC_UV = 0x20
GC_TEXANIM = 0x40
GC_INDIRECT = 0x200
GC_EASY = 0x200000
GC_SIMPLE = 0x400000
GC_NO_ANIM = 0x4000000
GC_SEC_NO_XFORM = 0x80000

DC_EASY = 0x1
DC_SIMPLE = 0x2
DC_FOG_OFF = 0x10
DC_DIRECT = 0x8          # valeur des statiques de d.rel (mesuré : 8 ou 8 | 0x10)
DC_UV = 0x400
DC_TEXANIM = 0x800
DC_VISIBLE = 0x1000
DC_SEC_NO_XFORM = 0x20

VERTEX_LIMIT = 0x1000    # njInit3D(nj_texture_buffer, 0x1000) au démarrage DC (lu ; sens supposé)


class MapError(ValueError):
    pass


HEAD = 0x20         # octets nuls en tête des .rel dont le premier bloc est pointé (voir RelOut)


class RelOut:
    """Tampon petit-boutiste avec relevé des pointeurs (non nuls) pour la table du REL.

    0 veut dire « pas de pointeur ». `head` réserve des octets nuls en tête quand un bloc pointé
    serait sinon posé en 0 : ce pointeur n'était pas relogé, et le premier objet, la première
    cellule de collision et la première pièce du radar étaient perdus (phase 166)."""

    def __init__(self, head=0):
        self.b = bytearray(head)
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

    def ptr(self, at, value):
        struct.pack_into('<I', self.b, at, value)
        if value:
            self.ptrs.append(at)

    def blob(self, data, ptrs):
        """Ajoute un bloc dont les pointeurs (positions relatives, valeurs relatives) sont à reloger."""
        self.align(4)
        base = len(self.b)
        self.b += data
        for p in ptrs:
            v = struct.unpack_from('<I', self.b, base + p)[0]
            self.ptr(base + p, v + base)
        return base

    def rel(self, root):
        return rel.build(bytes(self.b), self.ptrs, root, False)


def _u32(d, o, be=True):
    return struct.unpack_from('>I' if be else '<I', d, o)[0]


def _cstr(d, o):
    e = d.index(b'\0', o)
    return d[o:e]


# =====================================================================================
#  n.rel GC : lecture
# =====================================================================================

class GcEntry:
    def __init__(self, kind, flags, obj, motion=0, frame=0.0, speed=0.0, uv=None, anim=None, raw=None):
        self.kind = kind          # 'static' ou 'anim'
        self.flags = flags
        self.obj = obj            # position de l'objet GJ dans le fichier
        self.motion = motion
        self.frame = frame
        self.speed = speed
        self.uv = uv              # id de défilement UV (u16) ou None
        self.anim = anim          # id d'animation de texture ou None
        self.raw = raw
        self.twin = None          # (nom, objet) : la version de n.rel d'un morceau compilé


class GcSection:
    def __init__(self, sid, pos, ang, radius, flags):
        self.id, self.pos, self.ang, self.radius, self.flags = sid, pos, ang, radius, flags
        self.statics = []
        self.anims = []


class GcMap:
    pass


def read_gc_nrel(data):
    """Lit un `n.rel` GC. Rend un GcMap (sections, entrées, texlist, lecteur GJ)."""
    root, relocs = rel.read_relocs(data, True)
    rs = set(relocs)
    magic = data[root:root + 4]
    if magic not in (b'fmt1', b'fmt2'):
        raise MapError('racine fmt1/fmt2 absente')
    m = GcMap()
    m.magic = magic.decode()
    m.data = data
    nsec = struct.unpack_from('>H', data, root + 8)[0]
    m.view = struct.unpack_from('>f', data, root + 0xC)[0]
    secs = _u32(data, root + 0x10)
    tl = _u32(data, root + 0x14)
    m.texnames = []
    if tl:
        p, n = struct.unpack_from('>II', data, tl)
        for k in range(n):
            nm, attr, addr = struct.unpack_from('>3I', data, p + 0xC * k)
            m.texnames.append((_cstr(data, nm) if nm else b'', attr, addr))
    m.sections = []
    m.reader = gj.GjReader(data)
    m.stats = {'indirect': 0}

    def obj_of(e, f):
        o = _u32(data, e)
        if f & GC_INDIRECT:
            o = _u32(data, o)
            m.stats['indirect'] += 1
        return o

    def ident(p):
        return struct.unpack_from('>H', data, p)[0] if p else None

    for i in range(nsec):
        so = secs + 0x34 * i
        sid = _u32(data, so)
        pos = struct.unpack_from('>3f', data, so + 4)
        ang = struct.unpack_from('>3i', data, so + 0x10)
        rad = struct.unpack_from('>f', data, so + 0x1C)[0]
        sp, ap, sn, an, fl = struct.unpack_from('>5I', data, so + 0x20)
        s = GcSection(sid, pos, ang, rad, fl)
        # listes partagées entre sections (mesuré : map_cave01_05, 128 sections, 16 listes) ;
        # un pointeur relatif nul est valide s'il est relogé
        s.skey = ('s', sp, sn) if sn and (sp or so + 0x20 in rs) else ('s-', i)
        s.akey = ('a', ap, an) if an and (ap or so + 0x24 in rs) else ('a-', i)
        for k in range(sn):
            e = sp + 0x10 * k
            f = _u32(data, e + 0xC)
            uvp = _u32(data, e + 4) if (e + 4) in rs else 0
            anp = _u32(data, e + 8) if (e + 8) in rs else 0
            s.statics.append(GcEntry('static', f, obj_of(e, f), uv=ident(uvp), anim=ident(anp),
                                     raw=data[e:e + 0x10]))
        for k in range(an):
            e = ap + 0x20 * k
            f = _u32(data, e + 0x1C)
            mo = _u32(data, e + 4)
            frame, speed = struct.unpack_from('>ff', data, e + 0xC)
            uvp = _u32(data, e + 0x14) if (e + 0x14) in rs else 0
            anp = _u32(data, e + 0x18) if (e + 0x18) in rs else 0
            s.anims.append(GcEntry('anim', f, obj_of(e, f), mo, frame, speed, ident(uvp), ident(anp),
                                   raw=data[e:e + 0x20]))
        m.sections.append(s)
    m.objects = {}
    for s in m.sections:
        for e in s.statics + s.anims:
            if e.obj not in m.objects:
                m.objects[e.obj] = m.reader.read_object(e.obj)
    for md in m.reader.models.values():
        gj.model_values(m.reader, md)
    return m


# =====================================================================================
#  Mouvements (NJS_MOTION dans un REL) : GC -> DC
# =====================================================================================

_KEY = {0x1: ('f', 16), 0x2: ('a', 16), 0x4: ('f', 16), 0x2000: ('q', 20)}


def motion_gc_to_dc(data, off, nnodes, report=None):
    """NJS_MOTION GC (BE) à `off`, `nnodes` nœuds -> (bloc LE, pointeurs relatifs).

    Racine (0xC) : table des nœuds, nombre de trames, type (u16), interpolation (u16 ; bits 0-3 =
    nombre d'éléments). Éléments dans l'ordre des emplacements : 1 position, 2 angle ou 0x2000
    quaternion, 4 échelle (lecteur DC 8C0C4854). Clés : trame u32 + valeurs 32 bits (16 ou 20 octets) ; angles courts (u16 + 3 s16)
    détectés et élargis. Disposition DC : racine, clés, table."""
    rep = report if report is not None else {}
    md, nf, mt, inp = struct.unpack_from('>IIHH', data, off)
    els = [b for b in (0x1, 0x2, 0x2000, 0x4) if mt & b]   # ordre des emplacements (njm.ELEMS)
    if mt & ~sum(_KEY) or len(els) != (inp & 0xF):
        raise MapError('mouvement de type 0x%x / 0x%x non pris en charge' % (mt, inp))
    nel = len(els)
    nodes = []
    for j in range(nnodes):
        v = struct.unpack_from('>%dI' % (2 * nel), data, md + 8 * nel * j)
        nodes.append(list(zip(v[:nel], v[nel:])))
    out = RelOut()
    out.put('IIHH', 0, nf, mt, inp)
    table = []
    for node in nodes:
        row = []
        for b, (p, c) in zip(els, node):
            if not p or not c:
                row.append((0, 0))
                continue
            kind, size = _KEY[b]
            short = False
            if kind == 'a':
                # angles longs : trames u32 croissantes et <= nombre de trames
                fr = [_u32(data, p + 16 * k) for k in range(min(c, 4))]
                short = not all(x <= nf for x in fr) or fr != sorted(fr)
            out.align(4)
            q = out.tell()
            if short:
                rep['short_angle_keys'] = rep.get('short_angle_keys', 0) + c
                prev = None
                for k in range(c):
                    f, a, bb, cc = struct.unpack_from('>Hhhh', data, p + 8 * k)
                    vv = [a, bb, cc]
                    if prev is not None:
                        vv = [prev[i] + ((vv[i] - prev[i] + 0x8000) % 0x10000 - 0x8000) for i in range(3)]
                    out.put('Iiii', f, *vv)
                    prev = vv
            else:
                w = size // 4
                for k in range(c):
                    out.put('%dI' % w, *struct.unpack_from('>%dI' % w, data, p + size * k))
            row.append((q, c))
        table.append(row)
    out.align(4)
    t = out.tell()
    out.ptr(0, t)
    for row in table:
        base = out.tell()
        out.put('%dI' % nel, *[0] * nel)
        out.put('%dI' % nel, *[c for _, c in row])
        for i, (q, c) in enumerate(row):
            if q:
                out.ptr(base + 4 * i, q)
    rep['motions'] = rep.get('motions', 0) + 1
    return bytes(out.b), out.ptrs


# =====================================================================================
#  .tam : GC -> DC
# =====================================================================================

def read_tam(data, be):
    """Blocs d'un .tam : [('uv', [(id, tex, u, v, du, dv)]) | ('anim', id, [(tex, durée)])]."""
    e = '>' if be else '<'
    o = 0
    out = []
    while o + 2 <= len(data):
        t = struct.unpack_from(e + 'H', data, o)[0]
        if t == 0xFFFF:
            break
        size = struct.unpack_from(e + 'h', data, o + 2)[0]
        if t & 1:
            n = struct.unpack_from(e + 'H', data, o + 4)[0]
            ents = []
            for k in range(n):
                p = o + 8 + 20 * k
                i, tx = struct.unpack_from(e + 'HH', data, p)
                v = struct.unpack_from(e + ('4f' if be else '4h'), data, p + 4)
                ents.append((i, tx) + tuple(v))
            out.append(('uv', ents))
        elif t & 2:
            i, nf = struct.unpack_from(e + 'hh', data, o + 4)
            fr = [struct.unpack_from(e + 'Hh', data, o + 8 + 4 * k) for k in range(nf)]
            out.append(('anim', i, fr))
        else:
            raise MapError('bloc .tam de type 0x%x inconnu en 0x%x' % (t, o))
        o += 4 + size
    return out


def convert_tam(data, report=None):
    """.tam GC (BE, vitesses UV en flottants) -> DC (LE, s16). Rend (octets, ids UV, ids animation).

    Unité (lu dans les deux codes) : unités brutes d'UV par trame (1.0 = 1/256 de texture avec
    UV 8 bits de fraction), les deux jeux bornant le décalage modulo 256 ; le GC cumule les
    fractions, le DC ne garde que l'entier : arrondi au plus proche."""
    rep = report if report is not None else {}
    if data[:1] in (b'\x01', b'\x02') and data[1:2] == b'\0':
        # déjà au format DC (petit-boutiste, s16) : cas mesuré de map_aboss01.tam sur le disque GC
        blocks = read_tam(data, False)
        rep['tam_already_dc'] = 1
        return (bytes(data), {i for b in blocks if b[0] == 'uv' for i, *_ in b[1]},
                {b[1] for b in blocks if b[0] == 'anim'})
    blocks = read_tam(data, True)
    out = bytearray()
    uv_ids, anim_ids = set(), set()
    for b in blocks:
        if b[0] == 'uv':
            ents = b[1]
            out += struct.pack('<hhHH', 1, 4 + 20 * len(ents), len(ents), 0)
            for i, tx, u, v, du, dv in ents:
                vals = []
                for x in (u, v, du, dv):
                    r = int(round(x))
                    if r != x:
                        rep['tam_rounded'] = rep.get('tam_rounded', 0) + 1
                    vals.append(max(-32768, min(32767, r)))
                out += struct.pack('<HH4h', i, tx, *vals) + bytes(8)
                uv_ids.add(i)
        else:
            _, i, fr = b
            out += struct.pack('<hhhh', 2, 4 + 4 * len(fr), i, len(fr))
            for tx, du in fr:
                out += struct.pack('<Hh', tx, du)
            anim_ids.add(i)
    out += b'\xff\xff'
    rep['tam_blocks'] = len(blocks)
    return bytes(out), uv_ids, anim_ids


# =====================================================================================
#  n.rel + d.rel
# =====================================================================================

class Opts:
    def __init__(self, direct=True, max_vertices=VERTEX_LIMIT, double_side=False, ambient=None,
                 direct_budget=None, stitch='best', share_lists=True, split_floor=None, share_models=True, split_big=None, view_max=None, split_direct=None):
        self.view_max = view_max          # distance de vue maximale (docs/dc/464-budget-ta.md) ; None : celle du GC
        self.direct = direct
        # share_models : un modèle GJ réutilisé par plusieurs objets n'est écrit qu'une fois (share.py) ;
        # ces objets restent alors dans n.rel, le tampon de compilation va aux modèles propres (phase 198)
        self.share_models = share_models
        self.share_lists = share_lists    # listes partagées entre sections, comme le GC et le DC              # répartit les statiques entre n.rel et d.rel comme le DC
        # direct_budget : taille du tampon de compilation de la zone (area_direct_compile_buffer_sizes) ;
        # au-delà, le jeu ne dessine plus les objets suivants (scene_compile_direct_objects) : ils
        # restent alors dans n.rel (dessin Easy). None : pas de borne.
        self.direct_budget = direct_budget
        self.stitch = stitch
        self.split_floor = split_floor    # (arête, y bas, y haut) : recoupe les grands triangles du sol (gj.split_triangles)
        self.max_vertices = max_vertices  # découpe des modèles statiques (0 : jamais)
        # split_big : (seuil, taille) en points de bande, ou None. Un objet fixe de n.rel au-dessus du seuil devient plusieurs
        # objets, chacun jugé seul par le test hors écran (docs/dc/429-nappe-jungle-est.md).
        self.split_big = split_big
        # split_direct : (seuil, taille), pour les objets compilés de d.rel (docs/dc/498-olga-restes.md). Ceux qui ne tiennent
        # pas dans le tampon vont dans n.rel, découpés aussi.
        self.split_direct = split_direct
        self.double_side = double_side
        self.ambient = ambient

    def gj(self, split):
        return gj2nj.Opts(mat_first=True, max_vertices=self.max_vertices if split else 0, stitch=self.stitch,
                          double_side=self.double_side, ambient=self.ambient, restitch=True)


def entry_flags(e, uv_ids, anim_ids):
    """Drapeaux DC d'une entrée GC (règle mesurée, docs/09-cartes.md §3)."""
    f = e.flags
    fl = DC_SIMPLE if f & GC_SIMPLE else DC_EASY
    if f & GC_FOG_OFF:
        fl |= DC_FOG_OFF
    if not f & GC_NO_ANIM:
        if f & GC_UV and e.uv is not None and e.uv in uv_ids:
            fl |= DC_UV
        if f & GC_TEXANIM and e.anim is not None and e.anim in anim_ids:
            fl |= DC_TEXANIM
    return fl


def static_goes_direct(e, fl):
    """Statique compilée (d.rel) ? Non si défilement, animation, dessin Simple, ou Easy sans
    brouillard (mesuré sur 109 cartes communes : 0x200001 -> n.rel 0x11 dans 259 cas sur 259)."""
    if fl & (DC_UV | DC_TEXANIM) or fl & DC_SIMPLE:
        return False
    if e.flags & GC_EASY and e.flags & GC_FOG_OFF:
        return False
    return True


def _count_nodes(root):
    return len(gj.walk(root))


def convert_nrel(data, tam_ids=(set(), set()), opts=None, report=None):
    """`n.rel` GC -> (`n.rel` DC, `d.rel` DC ou None, rapport)."""
    opts = opts or Opts()
    rep = report if report is not None else {}
    m = read_gc_nrel(data)
    if opts.split_floor:
        report['split_triangles'] = sum(gj.split_triangles(md, *opts.split_floor) for md in m.reader.models.values())
    uv_ids, anim_ids = tam_ids
    rep.update(magic=m.magic, sections=len(m.sections), indirect=m.stats['indirect'])
    # Par section : (statiques n.rel, statiques d.rel, animés) ; (entrée, drapeaux). Les sections
    # qui partagent une liste GC partagent les mêmes listes Python, écrites une seule fois : le DC
    # partage aussi ses listes, et ne compile qu'une fois une entrée statique (bit 0x100).
    plan = []
    shared = {}
    reused = set()                        # objets dont un modèle GJ sert aussi à un autre objet
    if opts.share_models:
        users = {}
        for o, tree in m.objects.items():
            for ob in gj.walk(tree):
                if ob.model is not None:
                    users.setdefault(ob.model.off, set()).add(o)
        reused = {o for us in users.values() if len(us) > 1 for o in us}

    def split_entry(e, how=None, moved=True):
        how = how or opts.split_big
        if e.twin is not None:                          # morceau d'un objet compilé : le même, posé à sa place
            m.objects.setdefault(e.twin[0], e.twin[1])
            return [GcEntry(e.kind, e.flags, e.twin[0], uv=e.uv, anim=e.anim, raw=e.raw)]
        tree = m.objects[e.obj]
        if not how or e.obj in reused or tree.model is None or tree.child or tree.sibling:
            return [e]
        if sum(len(v) for me in tree.model.opaque + tree.model.trans for _k, v in me.prims) <= how[0]:
            return [e]
        out = []
        twins = gj.split_object(tree, how[1], 'fin') if not moved else ()
        for g, ob in enumerate(gj.split_object(tree, how[1], moved)):
            c = GcEntry(e.kind, e.flags, (e.obj, g), uv=e.uv, anim=e.anim, raw=e.raw)
            if twins:
                c.twin = (e.obj, g, 'n'), twins[g]
            m.objects[c.obj] = ob
            out.append(c)
        rep.setdefault('split_big', []).append((e.obj, len(out)))
        return out

    for s in m.sections:
        sk = s.skey if opts.share_lists else ('s-', len(plan))
        ak = s.akey if opts.share_lists else ('a-', len(plan))
        if sk not in shared:
            ns, ds = [], []
            for e in s.statics:
                fl = entry_flags(e, uv_ids, anim_ids)
                if opts.direct and static_goes_direct(e, fl) and e.obj not in reused:
                    ds += [(x, DC_DIRECT | (fl & DC_FOG_OFF)) for x in (split_entry(e, opts.split_direct, False) if opts.split_direct else [e])]
                else:
                    ns += [(x, fl) for x in split_entry(e)]
            shared[sk] = (ns, ds)
        if ak not in shared:
            shared[ak] = [(e, entry_flags(e, uv_ids, anim_ids)) for e in s.anims]
        plan.append(shared[sk] + (shared[ak],))
    rep['shared_lists'] = len(m.sections) * 2 - len(shared)
    gjrep = rep.setdefault('gj', {})
    cache = {}

    def conv(o, split):
        k = (o, split)
        if k not in cache:
            r = {}
            cache[k] = gj2nj.convert_tree(m.objects[o], opts.gj(split), r)
            for kk, v in r.items():
                if isinstance(v, int):
                    gjrep[kk] = gjrep.get(kk, 0) + v if kk != 'max_vertices' else max(gjrep.get(kk, 0), v)
        return cache[k]

    if opts.direct and opts.direct_budget is not None:
        used = 0
        full = False
        for ns, ds, an in _uniq_plan(plan):
            keep = []
            for e, fl in ds:
                sz = direct_compile_size(conv(e.obj, True)[0], 0)
                if full or used + sz > opts.direct_budget:
                    full = True
                    ns += [(x, (e.flags & GC_FOG_OFF and DC_FOG_OFF) | DC_EASY) for x in split_entry(e)]
                    rep['over_budget'] = rep.get('over_budget', 0) + 1
                else:
                    used += sz
                    keep.append((e, fl))
            ds[:] = keep

    def emit_objects(out, offs, split):
        pos = {}
        for o in offs:
            if o not in pos:
                pos[o] = out.blob(*conv(o, split))
        return pos

    # ---------------- d.rel ----------------
    drel = None
    if opts.direct:
        d = RelOut(HEAD)
        dpos = emit_objects(d, [e.obj for _, ds, _ in plan for e, _ in ds], True)
        lists = []
        lpos = {}
        for ns, ds, an in plan:
            if id(ds) not in lpos:
                d.align(4)
                lpos[id(ds)] = d.tell() if ds else 0
                for e, fl in ds:
                    q = d.put('I', 0)
                    d.ptr(q, dpos[e.obj])
                    d.put('I', 0)
                    d.b += bytes(0x24)
                    d.put('I', fl)
            lists.append(lpos[id(ds)])
        d.align(4)
        secs = d.tell()
        for s, (ns, ds, an), p in zip(m.sections, plan, lists):
            so = d.put('I3f3if', s.id, *s.pos, *s.ang, s.radius)
            d.put('6I', 0, 0, 0, len(ds), 0, 0)
            d.ptr(so + 0x20, p)
            d.put('I', _sec_flags(s.flags))
        root = d.put('hhf', len(m.sections), 0, m.view)
        d.put('4I', 0, 0, 0, 0)
        d.ptr(root + 8, secs)
        drel = d.rel(root)
        if opts.share_models:
            rep['d_rel_unshared'] = len(drel)
            drel = share.share_models(drel)
        rep['d_rel_size'] = len(drel)
        rep['d_statics'] = sum(len(ds) for _, ds, _ in _uniq_plan(plan))
        rep['direct_compile_estimate'] = direct_compile_size_drel(drel)

    # ---------------- n.rel ----------------
    n = RelOut(HEAD)
    npos = emit_objects(n, [e.obj for ns, _, _ in plan for e, _ in ns], True)
    apos = emit_objects(n, [e.obj for _, _, an in plan for e, _ in an], False)
    mpos = {}
    mrep = rep.setdefault('motion', {})
    for _, _, an in plan:
        for e, _ in an:
            if e.motion and e.motion not in mpos:
                blob, ptrs = motion_gc_to_dc(data, e.motion, _count_nodes(m.objects[e.obj]), mrep)
                mpos[e.motion] = n.blob(blob, ptrs)
    # texlist
    n.align(4)
    names = []
    for nm, attr, addr in m.texnames:
        names.append(n.tell())
        n.b += nm + b'\0'
    n.align(4)
    tn = n.tell()
    for k, (nm, attr, addr) in enumerate(m.texnames):
        q = n.put('3I', 0, attr, addr)
        n.ptr(q, names[k])
    tl = n.put('II', 0, len(m.texnames))
    n.ptr(tl, tn if m.texnames else 0)
    lists = []
    lpos = {}
    for ns, ds, an in plan:
        if (id(ns), id(ds), id(an)) in lpos:
            lists.append(lpos[(id(ns), id(ds), id(an))])
            continue
        n.align(4)
        sp = lpos.get(id(ns), n.tell() if ns else 0)
        for e, fl in (ns if id(ns) not in lpos else ()):
            q = n.put('II', 0, 0)
            n.ptr(q, npos[e.obj])
            n.put('H', e.uv if fl & DC_UV else 0)
            n.b += bytes(0x12)
            n.put('H', e.anim if fl & DC_TEXANIM else 0)
            n.b += bytes(0xE)
            n.put('I', fl)
        dp = lpos.get(id(ds), n.tell() if ds else 0)
        for _ in (ds if id(ds) not in lpos else ()):
            n.put('3I', 0, 0, DC_VISIBLE)
        mp = lpos.get(id(an), n.tell() if an else 0)
        for e, fl in (an if id(an) not in lpos else ()):
            q = n.put('II', 0, 0)
            n.ptr(q, apos[e.obj])
            n.ptr(q + 4, mpos.get(e.motion, 0))
            n.put('Iff', 0, e.frame, e.speed)
            n.put('H', e.uv if fl & DC_UV else 0)
            n.b += bytes(0x12)
            n.put('H', e.anim if fl & DC_TEXANIM else 0)
            n.b += bytes(0xE)
            n.put('I', fl)
        lpos.update({id(ns): sp, id(ds): dp, id(an): mp, (id(ns), id(ds), id(an)): (sp, dp, mp)})
        lists.append((sp, dp, mp))
    n.align(4)
    secs = n.tell()
    for s, (ns, ds, an), (sp, dp, mp) in zip(m.sections, plan, lists):
        so = n.put('I3f3if', s.id, *s.pos, *s.ang, s.radius)
        n.put('6I', 0, 0, 0, len(ns), len(ds), len(an))
        n.ptr(so + 0x20, sp)
        n.ptr(so + 0x24, dp)
        n.ptr(so + 0x28, mp)
        n.put('I', _sec_flags(s.flags))
    rep['view'] = m.view, min(m.view, opts.view_max or m.view)
    root = n.put('hhf', len(m.sections), 0, rep['view'][1])
    n.put('4I', 0, 0, 0, 0)
    n.ptr(root + 8, secs)
    n.ptr(root + 0xC, tl)
    nrel = n.rel(root)
    if opts.share_models:
        r = {}
        rep['n_rel_unshared'] = len(nrel)
        nrel = share.share_models(nrel, r)
        rep.update(shared_models=r['share_shared'], reused_objects=len(reused))
    up = _uniq_plan(plan)
    rep.update(n_rel_size=len(nrel), n_statics=sum(len(ns) for ns, _, _ in up),
               anims=sum(len(an) for _, _, an in up), textures=len(m.texnames))
    fl = {}
    for ns, ds, an in up:
        for kind, lst in (('n', ns), ('d', ds), ('a', an)):
            for e, f in lst:
                k = '%s 0x%x -> 0x%x' % (kind, e.flags, f)
                fl[k] = fl.get(k, 0) + 1
    rep['flags'] = fl
    return nrel, drel, rep


def _uniq_plan(plan):
    """Listes distinctes du plan (une liste partagée n'apparaît qu'une fois, à sa première section)."""
    seen = set()
    out = []
    for ns, ds, an in plan:
        out.append(tuple(x if id(x) not in seen else [] for x in (ns, ds, an)))
        seen.update((id(ns), id(ds), id(an)))
    return out


def _sec_flags(gcf):
    return DC_VISIBLE | (DC_SEC_NO_XFORM if gcf & GC_SEC_NO_XFORM else 0)


# =====================================================================================
#  Lecture DC (relecture des sorties et comparaison)
# =====================================================================================

def read_dc_nrel(data):
    """n.rel ou d.rel DC -> dict (racine, sections avec listes d'entrées brutes)."""
    root, relocs = rel.read_relocs(data, False)
    n, _, view, secs, tl = struct.unpack_from('<hhfII', data, root)
    out = {'count': n, 'view': view, 'texlist': tl, 'sections': [], 'relocs': relocs}
    if tl:
        p, c = struct.unpack_from('<II', data, tl)
        out['texnames'] = [_cstr(data, _u32(data, p + 0xC * k, False)) for k in range(c)]
    for i in range(n):
        so = secs + 0x3C * i
        sid = _u32(data, so, False)
        pos = struct.unpack_from('<3f', data, so + 4)
        ang = struct.unpack_from('<3i', data, so + 0x10)
        rad = struct.unpack_from('<f', data, so + 0x1C)[0]
        sp, dp, mp, sn, dn, mn, fl = struct.unpack_from('<7I', data, so + 0x20)
        st = [(_u32(data, sp + 0x30 * k, False), struct.unpack_from('<H', data, sp + 0x30 * k + 8)[0],
               struct.unpack_from('<H', data, sp + 0x30 * k + 0x1C)[0], _u32(data, sp + 0x30 * k + 0x2C, False))
              for k in range(sn)]
        di = [struct.unpack_from('<3I', data, dp + 0xC * k) for k in range(dn)]
        mo = [(_u32(data, mp + 0x3C * k, False), _u32(data, mp + 0x3C * k + 4, False))
              + struct.unpack_from('<ff', data, mp + 0x3C * k + 0xC)
              + (struct.unpack_from('<H', data, mp + 0x3C * k + 0x14)[0],
                 struct.unpack_from('<H', data, mp + 0x3C * k + 0x28)[0], _u32(data, mp + 0x3C * k + 0x38, False))
              for k in range(mn)]
        out['sections'].append({'id': sid, 'pos': pos, 'ang': ang, 'radius': rad, 'flags': fl,
                                'statics': st, 'directs': di, 'motions': mo})
    return out


def dc_object_models(data, o):
    """Modèles (positions) d'un arbre d'objets chunk LE, avec le nombre de sommets."""
    out = []
    st = [o]
    seen = set()
    while st:
        x = st.pop()
        if not x or x in seen:
            continue
        seen.add(x)
        fl, mdl = struct.unpack_from('<II', data, x)
        if mdl:
            out.append(mdl)
        st += [_u32(data, x + 0x30, False), _u32(data, x + 0x2C, False)]
    return out


def model_vertex_count(data, mdl):
    vl = _u32(data, mdl, False)
    n = 0
    o = vl
    while vl:
        h = _u32(data, o, False)
        if h & 0xFF == 0xFF:
            break
        n += _u32(data, o + 4, False) >> 16
        o += 4 + 4 * (h >> 16)
    return n


def direct_compile_size(data, obj):
    """Estimation de njCnkDirectObjectCompileSize (lue dans le SDK, docs/09 §4) : par modèle
    0x20 ; par chunk de bandes 64-66, 0x20 (sommets colorés 35/42) ou 0x40 (autres) ; par bande
    0x20 × longueur. Vérifiée à l'octet : 601 344 octets pour MAP_CITY00_00D.REL, valeur de
    scene_direct_buffer_used dans pso-ram.bin (la bande négative ne coûte rien de plus : mode
    d'élimination des faces du jeu)."""
    total = 0
    ready = [0]

    def model(mdl):
        vl, pl = struct.unpack_from('<II', data, mdl)
        o = vl
        while vl:
            h = _u32(data, o, False)
            t = h & 0xFF
            if t == 0xFF:
                break
            if t in (0x29, 0x22):
                ready[0] = 0
            elif t in (0x23, 0x2A):
                ready[0] = 1
            o += 4 + 4 * (h >> 16)
        if not pl:
            return 0
        s = 0x20
        o = pl
        while True:
            h = struct.unpack_from('<H', data, o)[0]
            t = h & 0xFF
            if t == 0xFF:
                break
            if t < 8:
                o += 2
                continue
            if t < 16:
                o += 4
                continue
            size = struct.unpack_from('<H', data, o + 2)[0]
            if t in (0x40, 0x41, 0x42):
                s += 0x20 if ready[0] else 0x40
                w = struct.unpack_from('<H', data, o + 4)[0]
                nstrip, uo = w & 0x3FFF, w >> 14
                p = o + 6
                per = 1 + (0 if t == 0x40 else 2)
                for _ in range(nstrip):
                    ln = struct.unpack_from('<h', data, p)[0]
                    p += 2
                    a = abs(ln)
                    s += 0x20 * a
                    p += 2 * (per * a + uo * max(0, a - 2))
            o += 4 + 2 * size
        return s

    def rec(x):
        nonlocal total
        while x is not None:
            fl, mdl = struct.unpack_from('<II', data, x)
            if not fl & 8 and mdl:
                total += model(mdl)
            ch = _u32(data, x + 0x2C, False)
            if ch and not fl & 0x10:
                rec(ch)
            x = _u32(data, x + 0x30, False) or None
    rec(obj)
    return total


def direct_compile_size_drel(data, budget=None, report=None):
    """Taille du tampon de compilation directe d'un d.rel DC, comme scene_compile_direct_objects
    (8C030E2C) : section par section, chaque entrée statique (0x30) compilée met le bit 0x100 de son
    mot +0x2C, et une entrée qui l'a déjà est sautée. Des sections qui partagent la même liste ne
    coûtent donc qu'une fois (Caves 1 : 298 entrées, 108 distinctes). Avec `budget` (taille du tampon
    de zone) : une entrée qui ne tient pas arrête sa section (le jeu ne passe pas à l'entrée
    suivante) ; la section suivante reprend. Vérifiée à l'octet sur 5 vidages (ville, forêt 1,
    caves 1 variantes 00, 01, 02 : scene_direct_buffer_used 8C45C914)."""
    root, relocs = rel.read_relocs(data, False)
    relocs = set(relocs)
    n, _, _, secs, _ = struct.unpack_from('<hhfII', data, root)
    done = set()
    used = 0
    naive = 0
    over = 0
    for i in range(n):
        so = secs + 0x3C * i
        sp = _u32(data, so + 0x20, False)
        sn = _u32(data, so + 0x2C, False)
        if not sp and so + 0x20 not in relocs:
            continue    # liste absente (un pointeur relatif peut valoir 0 : il est alors relogé)
        stop = False
        for k in range(sn):
            e = sp + 0x30 * k
            sz = direct_compile_size(data, _u32(data, e, False))
            naive += sz
            if stop or e in done or _u32(data, e + 0x2C, False) & 0x100:
                over += sz if stop else 0
                continue
            if budget is not None and used + sz > budget:
                stop = True
                over += sz
                continue
            done.add(e)
            used += sz
    if report is not None:
        report.update(entries_compiled=len(done), naive_sum=naive, not_compiled=over)
    return used


# =====================================================================================
#  c.rel : faces indexées GC -> triangles DC de 0x44
# =====================================================================================

def mask_gc_to_dc(m):
    """Masque de collision GC (u16 sur les faces) -> DC (u32). Mesuré sur 511 595 triangles
    appariés (109 cartes) : bits 0-14 identiques, 0x8000 -> 0x40000000 (masque de csnLookAt des
    deux côtés : GC 0x8000, DC 0x40000000). Les bits hauts (0x80000000 des cellules) sont gardés."""
    return (m & 0xFFFF7FFF) | (0x40000000 if m & 0x8000 else 0)


def read_gc_crel(data):
    root, _ = rel.read_relocs(data, True)
    cl = _u32(data, root)
    cells = []
    while _u32(data, cl):
        mesh, cx, cy, cz, rad, cm = struct.unpack_from('>I4fI', data, cl)
        nv, vp, nf, fp = struct.unpack_from('>4I', data, mesh)
        V = [struct.unpack_from('>3f', data, vp + 0xC * i) for i in range(nv)]
        F = []
        for j in range(nf):
            a, b, c, f = struct.unpack_from('>4H', data, fp + 0x24 * j)
            nrm = struct.unpack_from('>3f', data, fp + 0x24 * j + 8)
            F.append((a, b, c, f, nrm))
        cells.append({'center': (cx, cy, cz), 'radius': rad, 'mask': cm, 'V': V, 'F': F})
        cl += 0x18
    return cells


def read_dc_crel(data):
    root, _ = rel.read_relocs(data, False)
    cl = _u32(data, root, False)
    cells = []
    while _u32(data, cl, False):
        mesh, cx, cy, cz, rad, cm = struct.unpack_from('<I4fI', data, cl)
        n, p = struct.unpack_from('<II', data, mesh)
        T = [struct.unpack_from('<16fI', data, p + 0x44 * j) for j in range(n)]
        cells.append({'center': (cx, cy, cz), 'radius': rad, 'mask': cm, 'T': T})
        cl += 0x18
    return cells


def _tri_fields(v0, v1, v2, fallback):
    a = [v1[i] - v0[i] for i in range(3)]
    b = [v2[i] - v0[i] for i in range(3)]
    n = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    ln = math.sqrt(sum(x * x for x in n))
    n = [x / ln for x in n] if ln > 1e-12 else list(fallback)
    c = [(v0[i] + v1[i] + v2[i]) / 3 for i in range(3)]
    r = max(math.dist(c, v) for v in (v0, v1, v2))
    return n, c, r


def convert_crel(data, report=None):
    """c.rel GC -> DC. Triangle DC : sommets, normale (produit vectoriel normé), centre (centre de
    gravité), rayon (distance 3D max au centre), masque. Cellule : centre de la boîte englobante,
    rayon XZ max, masque = OU des triangles (+ bit 0x80000000 de la cellule GC). Formules mesurées
    sur les c.rel DC (forest01 : 1 454 triangles sur 1 455, 69 cellules sur 69)."""
    rep = report if report is not None else {}
    cells = read_gc_crel(data)
    out = RelOut(HEAD)
    meshes = []
    ntri = 0
    for c in cells:
        out.align(4)
        p = out.tell()
        V = c['V']
        allv = []
        cm = 0
        for a, b, cc, f, nrm in c['F']:
            v0, v1, v2 = V[a], V[b], V[cc]
            n, ce, r = _tri_fields(v0, v1, v2, nrm)
            m = mask_gc_to_dc(f)
            out.put('16fI', *v0, *v1, *v2, *n, *ce, r, m)
            allv += [v0, v1, v2]
            cm |= m
        ntri += len(c['F'])
        q = out.put('II', len(c['F']), 0)
        out.ptr(q + 4, p if c['F'] else 0)
        if allv:
            lo = [min(v[i] for v in allv) for i in range(3)]
            hi = [max(v[i] for v in allv) for i in range(3)]
            ce = [(lo[i] + hi[i]) / 2 for i in range(3)]
            r = max(math.hypot(ce[0] - v[0], ce[2] - v[2]) for v in allv)
        else:
            ce, r = list(c['center']), c['radius']
        meshes.append((q, ce, r, cm | (c['mask'] & 0x80000000)))
    out.align(4)
    cl = out.tell()
    for q, ce, r, cm in meshes:
        o = out.put('I4fI', 0, *ce, r, cm)
        out.ptr(o, q)
    out.b += bytes(0x18)
    root = out.put('3I', 0, 0, 0)
    out.ptr(root, cl)
    rep.update(cells=len(cells), triangles=ntri)
    return out.rel(root), rep


# =====================================================================================
#  t.rel (textures à vagues), r.rel (radar)
# =====================================================================================

def _swap16(b):
    out = bytearray(b)
    out[0::2], out[1::2] = b[1::2], b[0::2]
    return bytes(out)


def convert_trel(data, report=None):
    """t.rel GC -> DC. Liste (0xC : s16 indice de texture de la carte, 0, PVR, vagues), fin < 0.
    PVR : GBIX + PVRT rangés en mots de 16 bits inversés sur GC ; le DC lit la largeur en +0x1C, la
    hauteur en +0x1E et les texels 16 bits en +0x20 (TPvrWaveTexture_set_source). Vagues : 2 tables
    d'octets de largeur × hauteur, identiques sur les deux disques (TEF_PvrWave_update_texture)."""
    rep = report if report is not None else {}
    root, _ = rel.read_relocs(data, True)
    lp = _u32(data, root)
    ents = []
    o = lp
    while True:
        slot = struct.unpack_from('>h', data, o)[0]
        ents.append((slot, _u32(data, o + 4), _u32(data, o + 8)))
        o += 0xC
        if struct.unpack_from('>h', data, o)[0] < 0:
            break
    out = RelOut()
    tex, wav = {}, {}
    for slot, tp, wp in ents:
        if tp not in tex:
            h = _swap16(data[tp:tp + 0x20])
            if h[:4] != b'GBIX' or h[0x10:0x14] != b'PVRT':
                raise MapError('t.rel : GBIX/PVRT absent en 0x%x' % tp)
            fmt = h[0x18]
            w, hh = struct.unpack_from('<HH', h, 0x1C)
            if fmt > 2:
                raise MapError('t.rel : format de texels %d non pris en charge' % fmt)
            px = _swap16(data[tp + 0x20:tp + 0x20 + 2 * w * hh])
            out.align(0x20)
            tex[tp] = out.tell()
            out.b += h[:0x14] + struct.pack('<I', 8 + 2 * w * hh) + h[0x18:0x20] + px
            rep['wave_textures'] = rep.get('wave_textures', 0) + 1
        if wp not in wav:
            h = _swap16(data[tp:tp + 0x20])
            w, hh = struct.unpack_from('<HH', h, 0x1C)
            out.align(4)
            wav[wp] = out.tell()
            out.b += data[wp:wp + 2 * w * hh]
    out.align(4)
    lst = out.tell()
    for slot, tp, wp in ents:
        q = out.put('hhII', slot, 0, 0, 0)
        out.ptr(q + 4, tex[tp])
        out.ptr(q + 8, wav[wp])
        if tex[tp] == 0:
            out.ptrs.append(q + 4)        # pointeur vers 0 : à reloger quand même
    out.put('hhII', -1, 0, 0, 0)
    root2 = out.put('I', 0)
    out.ptr(root2, lst)
    out.put('6I', *[0] * 6)
    rep['wave_entries'] = len(ents)
    return out.rel(root2), rep


VERTEX_WORDS = {34: 3, 35: 4, 41: 6, 42: 7}     # chunks de sommets écrits par gj2nj : mots par sommet


def _rot_y(v, ang):
    """njRotateY : angle 0..0xFFFF."""
    a = ang * 2 * math.pi / 0x10000
    s, c = math.sin(a), math.cos(a)
    return v[0] * c + v[2] * s, v[1], v[2] * c - v[0] * s


def _bake_radar_part(blob, pos, ang):
    """Tourne les sommets du modèle et les ramène autour de son centre : (blob, position, angles nuls).

    Le DC révèle une pièce près de position + centre, sans tenir compte de l'angle (8C102F24), et ne la dessine que
    si sa position est à moins de 650 du joueur (8C103430)."""
    if ang[0] or ang[2]:
        raise MapError('r.rel : rotation autour d\'un autre axe que Y')
    b = bytearray(blob)
    md, = struct.unpack_from('<I', b, 4)
    vl, = struct.unpack_from('<I', b, md)
    ctr = _rot_y(struct.unpack_from('<3f', b, md + 8), ang[1])
    struct.pack_into('<3f', b, md + 8, 0.0, 0.0, 0.0)
    while True:
        head, = struct.unpack_from('<I', b, vl)
        kind, words = head & 0xFF, head >> 16
        if kind == 0xFF:
            break
        if kind not in VERTEX_WORDS:
            raise MapError('r.rel : chunk de sommets %d inattendu' % kind)
        st = VERTEX_WORDS[kind]
        for k in range(struct.unpack_from('<I', b, vl + 4)[0] >> 16):
            q = vl + 8 + 4 * st * k
            v = _rot_y(struct.unpack_from('<3f', b, q), ang[1])
            struct.pack_into('<3f', b, q, *(x - y for x, y in zip(v, ctr)))
            if st >= 6:
                struct.pack_into('<3f', b, q + 12, *_rot_y(struct.unpack_from('<3f', b, q + 12), ang[1]))
        vl += 4 + 4 * words
    return bytes(b), tuple(x + y for x, y in zip(pos, ctr)), (0, 0, 0)


def convert_rrel(data, opts=None, report=None):
    """r.rel GC (radar) -> DC. Racine : entrées, NJS_TEXLIST, nombre. Entrée 0x28 : u16 id, u16
    drapeaux (bit 1 masqué, réécrit au chargement par rader_map_part_states_load), position,
    angles s32, f32 alpha (calculé), f32 rayon où la pièce se révèle (8C102F24), objet (dessiné par
    rader_map_draw_cnk_model). Une pièce tournée est recalculée sans angle."""
    opts = opts or Opts()
    rep = report if report is not None else {}
    root, _ = rel.read_relocs(data, True)
    ep, tl, n = struct.unpack_from('>3I', data, root)
    if tl:
        raise MapError('r.rel : liste de textures non nulle (non prise en charge)')
    r = gj.GjReader(data)
    ents = []
    for k in range(n):
        e = ep + 0x28 * k
        i, f = struct.unpack_from('>HH', data, e)
        pos = struct.unpack_from('>3f', data, e + 4)
        ang = struct.unpack_from('>3i', data, e + 0x10)
        o = _u32(data, e + 0x24)
        rad, = struct.unpack_from('>f', data, e + 0x20)
        if not 0 < rad < 1e5:
            raise MapError('r.rel : pièce %d, rayon %r' % (i, rad))
        ents.append((i, f, pos, ang, rad, o, r.read_object(o) if o else None))
    for md in r.models.values():
        gj.model_values(r, md)
    out = RelOut(HEAD)
    pos_ = {}
    for k, (i, f, pos, ang, rad, o, ob) in enumerate(ents):
        if ob is not None and (o not in pos_ or any(ang)):
            blob, ptrs = gj2nj.convert_tree(ob, gj2nj.Opts(mat_first=True), rep.setdefault('gj', {}))
            if any(ang):
                blob, pos, ang = _bake_radar_part(blob, pos, ang)
                ents[k] = (i, f, pos, ang, rad, (o, k), ob)
                rep['radar_baked'] = rep.get('radar_baked', 0) + 1
            pos_[ents[k][5]] = out.blob(blob, ptrs)
    out.align(4)
    lst = out.tell()
    flags = {}
    for i, f, pos, ang, rad, o, ob in ents:
        q = out.put('HH3f3i2f', i, 1, *pos, *ang, 0.0, rad)
        out.put('I', 0)
        out.ptr(q + 0x24, pos_.get(o, 0))
        flags[f] = flags.get(f, 0) + 1
    root2 = out.put('3I', 0, 0, n)
    out.ptr(root2, lst)
    rep.update(radar_entries=n, gc_radar_flags={hex(k): v for k, v in flags.items()})
    return out.rel(root2), rep


# =====================================================================================
#  Carte complète
# =====================================================================================

def _find(d, name):
    import os
    low = name.lower()
    for f in os.listdir(d):
        if f.lower() == low:
            return os.path.join(d, f)
    return None


def convert_map(scene_dir, base, out_dir, tex_base=None, opts=None, tex_mode='auto', textures=True,
                log=print):
    """Convertit la carte GC `base` (ex. map_forest01, map_jungle01_00) de `scene_dir` (dossier
    Scene/ du disque GC) vers `out_dir` (noms DC en capitales). `tex_base` : nom des textures de la
    carte (par défaut : `base` sans la variante _NN si le GVM de `base` manque). Rend le rapport."""
    import os
    from . import bruit, gvm2pvm, njm
    opts = opts or Opts()
    os.makedirs(out_dir, exist_ok=True)
    rep = {'base': base, 'files': {}}

    def rd(p):
        with open(p, 'rb') as f:
            return f.read()

    def wr(name, b):
        p = os.path.join(out_dir, name.upper())
        with open(p, 'wb') as f:
            f.write(b)
        rep['files'][name.upper()] = len(b)
        log('  %-28s %9d octets' % (name.upper(), len(b)))

    tam_ids = (set(), set())
    p = _find(scene_dir, base + '.tam')
    if p:
        r = rep.setdefault('tam', {})
        b, u, a = convert_tam(rd(p), r)
        tam_ids = (u, a)
        wr(base + '.tam', b)
    p = _find(scene_dir, base + 'n.rel')
    if p is None:
        raise MapError('%sn.rel introuvable' % base)
    r = rep.setdefault('n_rel', {})
    nrel, drel, _ = convert_nrel(rd(p), tam_ids, opts, r)
    wr(base + 'n.rel', nrel)
    if drel is not None:
        wr(base + 'd.rel', drel)
    p = _find(scene_dir, base + 'c.rel')
    if p:
        b, _ = convert_crel(rd(p), rep.setdefault('c_rel', {}))
        wr(base + 'c.rel', b)
    p = _find(scene_dir, base + 't.rel')
    if p:
        b, _ = convert_trel(rd(p), rep.setdefault('t_rel', {}))
        wr(base + 't.rel', b)
    p = _find(scene_dir, base + 'r.rel')
    if p:
        b, _ = convert_rrel(rd(p), opts, rep.setdefault('r_rel', {}))
        wr(base + 'r.rel', b)
    p = _find(scene_dir, base + 's.gj')
    if p:
        b, _ = gj2nj.convert(rd(p), gj2nj.Opts(mat_first=True))
        wr(base + 's.nj', b)
    p = _find(scene_dir, base + 's.njm')
    if p:
        b, _ = njm.convert(rd(p))
        wr(base + 's.njm', b)
    if textures:
        if tex_base is None:
            tex_base = base
            if _find(scene_dir, base + '.gvm') is None and base[-3:-2] == '_':
                tex_base = base[:-3]
        noisy = {}
        up = os.path.join(scene_dir, os.pardir)
        ind, info, table = _find(scene_dir, base + 'i.bin'), _find(up, 'indinfo.dat'), _find(up, 'indirect.dat')
        if ind and info and table:                  # eau : bruit du GC cuit dans la texture (docs/dc/491)
            noisy = bruit.choose(read_gc_nrel(rd(_find(scene_dir, base + 'n.rel'))), bruit.read_effects(rd(ind), rd(info)))
            table = bruit.noises(rd(table))
            rep['bruit'] = {k: list(v) for k, v in sorted(noisy.items())}

        def edit(name, g):
            e = noisy.get(name.lower())
            return bruit.bake_levels(g, table, e) if e else None
        for src, dst in ((tex_base + '.gvm', tex_base + '.pvm'), (base + 's.gvm', base + 's.pvm')):
            p = _find(scene_dir, src)
            if p:
                b = gvm2pvm.convert_gvm(rd(p), mode=tex_mode, edit=edit)
                if isinstance(b, tuple):
                    b = b[0]
                wr(dst, b)
                rep.setdefault('textures', {})[dst.upper()] = pvm_texture_bytes(b)
    return rep


def pvm_texture_bytes(data):
    """Octets de texels (VRAM) d'un PVM : somme des blocs PVRT moins leurs en-têtes."""
    from . import pvr
    return sum(len(c) - 0x10 for c in pvr.read_pvm(data).textures())
