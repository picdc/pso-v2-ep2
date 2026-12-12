"""ItemPMT (paramètres des objets) : lecture V2 (DC) et V3 (GC), écriture V2, conversion V3 -> V2.

Faits (newserv, recoupés sur les fichiers) : fichier REL (voir rel.py) après PRS.
  - V2 (DC, LE) : en-tête de 8 octets, racine de 0x44 (nombre 0x13 puis 16 pointeurs).
  - V3 (GC, BE) : en-tête de 0x40 octets, racine de 0x5C (23 pointeurs, sans nombre).
  - Objets : base V2 = id (u32) ; base V3 = id, modèle (u16), texture (u16).
    Arme V2 0x18 / V3 0x28 ; armure ou bouclier 0x18 / 0x1C ; unité 0x0C / 0x10 ; mag 0x14 / 0x18 ;
    outil 0x10 / 0x14.
  - L'id sert d'indice dans la collection des noms (DC : collection 3 ; GC : collection 0) et, moins
    le premier id (DC 0x4E, GC 0x94), dans la table des étoiles. Mesuré : 'Saber' a l'id 0x4E (DC)
    et 0x94 (GC).
Ordre des sections dans un fichier V2 (relevé sur le DC, gardé à l'écriture) : armures et
boucliers, unités, mags, outils, armes, couleurs de photons, portées, genres d'armes, diviseurs de
vente, diviseurs hors armes, données des repas de mag, étoiles, spéciaux, effets d'armes, effets de
boucliers, bonus de stats, puis les tableaux {nombre, position}, les positions des repas de mag et la
racine.
Les tableaux d'objets sont gardés comme des réservoirs (entrées dans l'ordre du fichier) et des
références (nombre, indice de départ) : le DC a des entrées hors ordre, des chevauchements et une
entrée « bouche-trou » non comptée après chaque tableau.
"""
import struct
from . import rel
from .binio import align

# ---------------------------------------------------------------- champs des entrées

BASE_V2 = [('id', 'I')]
BASE_V3 = [('id', 'I'), ('model', 'H'), ('texture', 'H')]

WEAPON_V2 = [('usability', 'H'), ('atp_min', 'H'), ('atp_max', 'H'), ('atp_req', 'H'), ('mst_req', 'H'),
             ('ata_req', 'H'), ('max_grind', 'B'), ('photon', 'B'), ('special', 'B'), ('ata', 'B'),
             ('stat_boost', 'B'), ('v2_a9_0', 'B'), ('v2_a9_1', 'B'), ('v2_a9_2', 'B')]
WEAPON_V3 = [('usability', 'H'), ('atp_min', 'H'), ('atp_max', 'H'), ('atp_req', 'H'), ('mst_req', 'H'),
             ('ata_req', 'H'), ('mst', 'H'), ('max_grind', 'B'), ('photon', 'B'), ('special', 'B'),
             ('ata', 'B'), ('stat_boost', 'B'), ('projectile', 'B'), ('trail1_x', 'b'), ('trail1_y', 'b'),
             ('trail2_x', 'b'), ('trail2_y', 'b'), ('color', 'b'), ('a1_0', 'B'), ('a1_1', 'B'),
             ('a1_2', 'B'), ('a4', 'B'), ('a5', 'B'), ('tech_boost', 'B'), ('behavior', 'B')]
ARMOR = [('dfp', 'H'), ('evp', 'H'), ('block_particle', 'B'), ('block_effect', 'B'), ('usability', 'H'),
         ('level', 'B'), ('efr', 'B'), ('eth', 'B'), ('eic', 'B'), ('edk', 'B'), ('elt', 'B'),
         ('dfp_range', 'B'), ('evp_range', 'B'), ('stat_boost', 'B'), ('tech_boost', 'B'),
         ('flags_type', 'B'), ('a4', 'B')]
UNIT = [('stat', 'H'), ('amount', 'H'), ('modifier', 'h'), ('unused0', 'B'), ('unused1', 'B')]
MAG = [('feed_table', 'H'), ('photon_blast', 'B'), ('activation', 'B'), ('on_pb_full', 'B'),
       ('on_low_hp', 'B'), ('on_death', 'B'), ('on_boss', 'B'), ('f_pb_full', 'B'), ('f_low_hp', 'B'),
       ('f_death', 'B'), ('f_boss', 'B'), ('usability', 'H'), ('unused0', 'B'), ('unused1', 'B')]
TOOL = [('amount', 'H'), ('tech', 'H'), ('cost', 'i'), ('flags', 'I')]

KINDS = {
    'weapon': (WEAPON_V2, WEAPON_V3),
    'armor': (ARMOR, ARMOR),
    'unit': (UNIT, UNIT),
    'mag': (MAG, MAG),
    'tool': (TOOL, TOOL),
}


def _fmt(fields):
    return ''.join(f for _, f in fields)


def entry_size(kind, v3):
    f = (BASE_V3 if v3 else BASE_V2) + KINDS[kind][1 if v3 else 0]
    return struct.calcsize('<' + _fmt(f))


def unpack_entry(kind, v3, data, off):
    f = (BASE_V3 if v3 else BASE_V2) + KINDS[kind][1 if v3 else 0]
    vals = struct.unpack_from(('>' if v3 else '<') + _fmt(f), data, off)
    return dict(zip([n for n, _ in f], vals))


def pack_entry_v2(kind, rec):
    f = BASE_V2 + KINDS[kind][0]
    return struct.pack('<' + _fmt(f), *[rec.get(n, 0) for n, _ in f])


# ---------------------------------------------------------------- tables brutes (élément, mots)

# nom : (taille d'élément, format d'un élément pour la permutation)
BLOBS = {
    'photon_color': (0x24, 'I8f'),
    'weapon_range': (0x14, 'ffIII'),
    'weapon_kind': (1, 'B'),
    'weapon_sale_divisor': (4, 'f'),
    'non_weapon_sale_divisor': (0x10, '4f'),
    'mag_feed_data': (8, '8b'),
    'star_value': (1, 'B'),
    'special': (4, 'HH'),
    'weapon_effect': (0x20, '8I'),
    'shield_effect': (8, 'II'),
    'stat_boost': (6, 'BBHH'),
}

ROOT_V2 = ['weapon', 'armor', 'unit', 'tool', 'mag', 'weapon_kind', 'photon_color', 'weapon_range',
           'weapon_sale_divisor', 'non_weapon_sale_divisor', 'mag_feed', 'star_value', 'special',
           'weapon_effect', 'stat_boost', 'shield_effect']
ROOT_V3 = ['weapon', 'armor', 'unit', 'tool', 'mag', 'weapon_kind', 'photon_color', 'weapon_range',
           'weapon_sale_divisor', 'non_weapon_sale_divisor', 'mag_feed', 'star_value', 'special',
           'weapon_effect', 'stat_boost', 'shield_effect', 'max_tech_level', 'combination',
           'sound_remap', 'tech_boost', 'unwrap', 'unsealable', 'ranged_special']
ITEM_TABLES = ['armor', 'unit', 'mag', 'tool', 'weapon']
V2_BLOB_ORDER = ['photon_color', 'weapon_range', 'weapon_kind', 'weapon_sale_divisor',
                 'non_weapon_sale_divisor', 'mag_feed_data', 'star_value', 'special', 'weapon_effect',
                 'shield_effect', 'stat_boost']

# Constantes V2 (newserv, recoupées : fichier DC) et bornes du code DC (docs/arch/33-objets.md)
V2_FIRST_ID = 0x4E
V3_FIRST_ID = 0x94
V2_SPECIAL_STARS_INDEX = 0x138
V3_SPECIAL_STARS_INDEX = 0x1CB
V2_LAST_STAR_ID = 0x215
V2_WEAPON_REFS = 0x8A          # classes 0..0x89 dans le fichier ; le code DC lit 1..0x88
DC_WEAPON_GROUP_MAX = 0x88
V2_TOOL_CLASSES = 0x10
DC_PMT_BUFFER = 0x6800         # item_pmt_load : taille du tampon
NEW_ID_BASE = 0x254            # nombre de noms de la collection 3 du DC anglais (mesuré)


class ItemPMT:
    """Modèle commun. pools[t] : liste de dicts ; refs[t] : liste (nombre, indice de départ)."""

    def __init__(self):
        self.v3 = False
        self.header = b''
        self.pools = {}
        self.refs = {}
        self.blobs = {}         # nom -> octets (bourrage compris)
        self.mag_feed = []      # 8 indices de départ (en entrées de 8 octets) dans mag_feed_data
        self.extra = {}


def _u32(d, o, be):
    return struct.unpack_from(('>' if be else '<') + 'I', d, o)[0]


def parse(data, v3):
    """Lit un ItemPMT décompressé (V2 LE ou V3 BE)."""
    be = v3
    root, relocs = rel.read_relocs(data, be)
    targets = sorted({_u32(data, p, be) for p in relocs} | {root})
    names = ROOT_V3 if v3 else ROOT_V2
    rp = root if v3 else root + 4
    ptr = dict(zip(names, struct.unpack_from(('>' if be else '<') + '%dI' % len(names), data, rp)))
    m = ItemPMT()
    m.v3 = v3
    first = min(targets)
    m.header = bytes(data[:first])

    def next_target(o):
        return min(t for t in targets if t > o)

    def refs_at(o, n=None):
        if n is None:
            n = (next_target(o) - o) // 8
        return [struct.unpack_from(('>' if be else '<') + 'II', data, o + 8 * k) for k in range(n)]

    ref_counts = {'armor': 2, 'unit': 1, 'mag': 1, 'tool': None, 'weapon': None}
    for t in ITEM_TABLES:
        refs = refs_at(ptr[t], ref_counts[t])
        esz = entry_size(t, v3)
        offs = [o for c, o in refs if c]
        start = min(offs)
        # le réservoir va jusqu'à la prochaine cible qui n'est pas une référence de ce tableau
        own = {o for c, o in refs}
        end = max(o + c * esz for c, o in refs)
        nt = start
        while True:
            cand = [x for x in targets if x > nt and x not in own]
            nt = min(cand) if cand else len(data)
            if nt >= end:
                break
        n = (nt - start) // esz
        m.pools[t] = [unpack_entry(t, v3, data, start + k * esz) for k in range(n)]
        m.refs[t] = [(c, (o - start) // esz) for c, o in refs]
        m.extra[t + '_pool_start'] = start
        m.extra[t + '_pool_pad'] = bytes(data[start + n * esz:nt])
    mf_offs = [_u32(data, ptr['mag_feed'] + 4 * k, be) for k in range(8)]
    mf_start = min(mf_offs)
    m.mag_feed = [(o - mf_start) // 8 for o in mf_offs]
    blob_ptr = {k: ptr[k] for k in BLOBS if k in ptr}
    blob_ptr['mag_feed_data'] = mf_start
    for k, o in blob_ptr.items():
        if k == 'mag_feed_data':
            others = [x for x in targets if x > o and x not in set(mf_offs)]
            m.blobs[k] = bytes(data[o:min(others)])
        else:
            m.blobs[k] = bytes(data[o:next_target(o)])
    m.extra['ptr'] = ptr
    return m


def blob_elements(m, name, count=None):
    """Éléments décodés d'une table brute (tuples)."""
    size, fmt = BLOBS[name]
    raw = m.blobs[name]
    e = '>' if m.v3 else '<'
    n = len(raw) // size if count is None else count
    return [struct.unpack_from(e + fmt, raw, size * k) for k in range(n)]


def blob_v2(name, elems, pad_to=4):
    size, fmt = BLOBS[name]
    out = bytearray()
    for el in elems:
        out += struct.pack('<' + fmt, *el)
    out += bytes(align(len(out), pad_to) - len(out))
    return bytes(out)


def build_v2(m):
    """Écrit un ItemPMT V2 (décompressé) depuis un modèle V2."""
    out = bytearray(m.header)
    ptrs = []
    pool_pos = {}
    for t in ITEM_TABLES:
        pool_pos[t] = len(out)
        for rec in m.pools[t]:
            out += pack_entry_v2(t, rec)
        out += m.extra.get(t + '_pool_pad', b'')
    blob_pos = {}
    for name in V2_BLOB_ORDER:
        blob_pos[name] = len(out)
        out += m.blobs[name]
    esz = {t: entry_size(t, False) for t in ITEM_TABLES}
    ref_pos = {}
    for t in ITEM_TABLES:
        ref_pos[t] = len(out)
        for c, idx in m.refs[t]:
            ptrs.append(len(out) + 4)
            out += struct.pack('<II', c, pool_pos[t] + idx * esz[t])
    mf_pos = len(out)
    for idx in m.mag_feed:
        ptrs.append(len(out))
        out += struct.pack('<I', blob_pos['mag_feed_data'] + 8 * idx)
    root = len(out)
    vals = {'weapon': ref_pos['weapon'], 'armor': ref_pos['armor'], 'unit': ref_pos['unit'],
            'tool': ref_pos['tool'], 'mag': ref_pos['mag'], 'mag_feed': mf_pos}
    for name in BLOBS:
        if name != 'mag_feed_data':
            vals[name] = blob_pos[name]
    out += struct.pack('<I', 0x13)
    for k, name in enumerate(ROOT_V2):
        ptrs.append(len(out))
        out += struct.pack('<I', vals[name])
    return rel.build(out, ptrs, root, False)


# ---------------------------------------------------------------- conversion V3 -> V2

def _code_index(m):
    """(type, classe, indice) -> enregistrement, d'après les références."""
    out = {}
    tag = {'weapon': 0, 'armor': 1, 'unit': 1, 'mag': 2, 'tool': 3}
    for t in ITEM_TABLES:
        for cls, (c, start) in enumerate(m.refs[t]):
            for k in range(c):
                if t == 'armor':
                    key = (1, cls + 1, k)       # 1 armure, 2 bouclier
                elif t == 'unit':
                    key = (1, 3, k)
                elif t == 'mag':
                    key = (2, k, 0)
                else:
                    key = (tag[t], cls, k)
                out[key] = m.pools[t][start + k]
    return out


def convert_v3_to_v2(gc, dc=None, dc_bounds=True, gc_names=None, dc_names=None):
    """Rend (modèle V2, rapport). dc : modèle V2 de référence (ids, champs propres au V2,
    bouche-trous). dc_bounds : coupe aux bornes du code DC et signale ce qui est retiré."""
    rep = {'dropped': [], 'new_ids': [], 'warnings': [], 'common_same_name': 0, 'common_diff_name': []}
    v2 = ItemPMT()
    v2.header = dc.header if dc else struct.pack('<II', 0x35442729, 0x7F80443A)
    dc_codes = _code_index(dc) if dc else {}
    gc_codes = _code_index(gc)
    next_id = [NEW_ID_BASE]
    gc_to_dc_id = {}
    for key, g in gc_codes.items():
        if key in dc_codes:
            gc_to_dc_id.setdefault(g['id'], dc_codes[key]['id'])
    id_map = {}

    def map_id(key, rec):
        d = dc_codes.get(key)
        if d is not None:
            if gc_names and dc_names:
                gn = gc_names[rec['id']] if rec['id'] < len(gc_names) else None
                dn = dc_names[d['id']] if d['id'] < len(dc_names) else None
                if gn == dn:
                    rep['common_same_name'] += 1
                else:
                    rep['common_diff_name'].append((key, gn, dn))
            return d['id'], d
        if rec['id'] in id_map:
            return id_map[rec['id']], None
        if rec['id'] in gc_to_dc_id:
            # même id GC qu'un objet commun (variantes d'une même arme) : même id DC
            return gc_to_dc_id[rec['id']], None
        nid = next_id[0]
        next_id[0] += 1
        id_map[rec['id']] = nid
        rep['new_ids'].append((key, rec['id'], nid, gc_names[rec['id']] if gc_names and
                               rec['id'] < len(gc_names) else None))
        return nid, None

    tag = {'weapon': 0, 'tool': 3}
    for t in ITEM_TABLES:
        refs = gc.refs[t]
        limit = len(refs)
        if dc_bounds and t == 'weapon':
            limit = min(limit, DC_WEAPON_GROUP_MAX + 1)
        if dc_bounds and t == 'tool':
            limit = min(limit, V2_TOOL_CLASSES)
        for cls in range(limit, len(refs)):
            c, s = refs[cls]
            rep['dropped'].append((t, cls, c, [gc_names[gc.pools[t][s + k]['id']] if gc_names else
                                               gc.pools[t][s + k]['id'] for k in range(c)]))
        pool = []
        newrefs = []
        for cls in range(limit):
            c, s = refs[cls]
            newrefs.append((c, len(pool)))
            for k in range(c):
                g = gc.pools[t][s + k]
                if t == 'armor':
                    key = (1, cls + 1, k)
                elif t == 'unit':
                    key = (1, 3, k)
                elif t == 'mag':
                    key = (2, k, 0)
                else:
                    key = (tag[t], cls, k)
                nid, d = map_id(key, g)
                r = {n: g.get(n, 0) for n, _ in KINDS[t][0]}
                r['id'] = nid
                if t == 'weapon':
                    for n in ('v2_a9_0', 'v2_a9_1', 'v2_a9_2'):
                        r[n] = d[n] if d else 0
                pool.append(r)
            # bouche-trou V2 : une entrée non comptée après chaque tableau d'objets (sauf outils)
            if t != 'tool' and dc and cls < len(dc.refs[t]):
                dcnt, ds = dc.refs[t][cls]
                if ds + dcnt < len(dc.pools[t]) and _is_placeholder(dc, t, cls):
                    pool.append(dict(dc.pools[t][ds + dcnt]))
        if dc_bounds and t == 'weapon' and dc:
            # classe 0x89 du DC : bouche-trou ('????'), gardée telle quelle
            for cls in range(limit, len(dc.refs[t])):
                dcnt, ds = dc.refs[t][cls]
                newrefs.append((dcnt, len(pool)))
                pool.extend(dict(x) for x in dc.pools[t][ds:ds + dcnt + 1])
        v2.pools[t] = pool
        v2.refs[t] = newrefs
        v2.extra[t + '_pool_pad'] = b''
    nweap = len(v2.refs['weapon'])
    # tables brutes
    els = {}
    for name in V2_BLOB_ORDER:
        els[name] = blob_elements(gc, name)
    keep = {
        'weapon_kind': nweap - 1 if dc else nweap,
        'weapon_sale_divisor': nweap - 1 if dc else nweap,
        'weapon_effect': nweap - 1 if dc else nweap,
    }
    # portées : une par classe d'arme, puis 6 entrées de fin (DC 0x89 + 6 = 143 ; GC 0xAA + 6 = 176)
    ngc = len(gc.refs['weapon']) - 1
    rng = els['weapon_range']
    tail = rng[ngc:]
    els['weapon_range'] = rng[:keep['weapon_kind']] + tail
    rep['range_tail'] = len(tail)
    if dc:
        rep['range_tail_equal_dc'] = tail == blob_elements(dc, 'weapon_range')[keep['weapon_kind']:]
        for name in ('photon_color', 'special', 'stat_boost', 'non_weapon_sale_divisor'):
            keep[name] = len(blob_elements(dc, name))
    nsh = v2.refs['armor'][1][0] + 1
    if len(els['shield_effect']) < nsh:
        rep['warnings'].append('shield_effect : %d entrées pour %d boucliers (indice = numéro de '
                               'bouclier) ; borne DC inconnue' % (len(els['shield_effect']), nsh))
    for name, n in keep.items():
        if len(els[name]) > n:
            rep['warnings'].append('%s : %d entrées GC, %d gardées (taille DC)' % (name, len(els[name]), n))
            els[name] = els[name][:n]
        elif len(els[name]) < n and dc:
            extra = blob_elements(dc, name)[len(els[name]):n]
            rep['warnings'].append('%s : %d entrées GC, complété par %d entrées DC' %
                                   (name, len(els[name]), len(extra)))
            els[name] = els[name] + extra
    # repas de mag : mêmes 8 x 11 entrées
    mf = blob_elements(gc, 'mag_feed_data')
    v2.mag_feed = list(gc.mag_feed)
    els['mag_feed_data'] = mf
    # étoiles : réindexées par les nouveaux ids
    gstar = gc.blobs['star_value']
    all_recs = [(t, r) for t in ITEM_TABLES for r in v2.pools[t]]
    max_id = max([r['id'] for t, r in all_recs] + [V2_LAST_STAR_ID])
    stars = bytearray(dc.blobs['star_value'][:V2_LAST_STAR_ID - V2_FIRST_ID + 1] if dc else
                      bytes(V2_LAST_STAR_ID - V2_FIRST_ID + 1))
    if max_id > V2_LAST_STAR_ID:
        stars += bytes(max_id - V2_LAST_STAR_ID)
        rep['warnings'].append('ids au-delà de 0x%X (dernier id d\'étoiles du DC) : jusqu\'à 0x%X ; '
                               'le code DC ne les lit pas sans patch' % (V2_LAST_STAR_ID, max_id))
    rev = {nid: gid for (_, gid, nid, _) in rep['new_ids']}
    gc_by_code = gc_codes
    for key, g in gc_by_code.items():
        d = dc_codes.get(key)
        nid = d['id'] if d else id_map.get(g['id'])
        gi = g['id'] - V3_FIRST_ID
        if nid is None or nid < V2_FIRST_ID or not (0 <= gi < len(gstar)):
            continue
        if V2_SPECIAL_STARS_INDEX <= nid - V2_FIRST_ID < V2_SPECIAL_STARS_INDEX + 0x29 and not d:
            rep['warnings'].append('id 0x%X tombe dans la zone des étoiles des spéciaux' % nid)
            continue
        stars[nid - V2_FIRST_ID] = gstar[gi]
    for k in range(0x29):
        gi = V3_SPECIAL_STARS_INDEX + k
        if gi < len(gstar):
            stars[V2_SPECIAL_STARS_INDEX + k] = gstar[gi]
    v2.blobs = {name: blob_v2(name, els[name]) for name in V2_BLOB_ORDER if name != 'star_value'}
    v2.blobs['star_value'] = bytes(stars + bytes(align(len(stars), 4) - len(stars)))
    # tables V3 sans équivalent V2
    for name in ('max_tech_level', 'combination', 'sound_remap', 'tech_boost', 'unwrap', 'unsealable',
                 'ranged_special'):
        rep['warnings'].append('table V3 %s retirée (pas de place en V2)' % name)
    del rev
    return v2, rep


def _is_placeholder(m, t, cls):
    """Vrai si l'entrée qui suit le tableau cls n'appartient à aucun autre tableau."""
    c, s = m.refs[t][cls]
    nxt = s + c
    for cc, ss in m.refs[t]:
        if ss <= nxt < ss + cc:
            return False
    return True


def compare_v2(a, b, names=None):
    """Compare deux modèles V2 objet par objet (par code). Rend un résumé."""
    ca, cb = _code_index(a), _code_index(b)
    common = set(ca) & set(cb)
    res = {'only_a': len(set(ca) - set(cb)), 'only_b': len(set(cb) - set(ca)), 'common': len(common),
           'identical': 0, 'field_diffs': {}}
    for k in common:
        ra, rb = ca[k], cb[k]
        diff = [n for n in ra if ra.get(n) != rb.get(n)]
        if not diff:
            res['identical'] += 1
        for n in diff:
            res['field_diffs'][n] = res['field_diffs'].get(n, 0) + 1
    return res
