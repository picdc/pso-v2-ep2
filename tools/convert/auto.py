"""Conversion automatique d'un blob GC selon son contenu, et des conteneurs entiers (AFS, GSL, BML).

Règles :
  - NJCM/NJTL (.nj)            -> nj.convert (permutation guidée)
  - NMDM, NCAM (.njm)          -> njm.convert (clés d'angle élargies)
  - GVMH / GBIX+GVRT / GVRT    -> gvm2pvm (nom .gvm -> .pvm, .gvr -> .pvr)
  - GJCM/GJTL (.gj)            -> gj2nj.convert (listes GX -> bandes chunk, F6)
  - flux PRS                   -> décompressé, converti, recompressé
  - le reste                   -> recopié tel quel (signalé : un REL ou un .bin demande un schéma)
"""
import os
from . import prs, nj, njm, gvm2pvm, afs, gsl, bml, gj2nj


class Unsupported(ValueError):
    pass


def sniff(b):
    m = bytes(b[:4])
    if m in (b'NJCM', b'NJTL'):
        return 'nj'
    if m in (b'GJCM', b'GJTL'):
        return 'gj'
    if m in (b'NMDM', b'NCAM'):
        return 'njm'
    if m == b'GVMH':
        return 'gvm'
    if m in (b'GBIX', b'GCIX') and len(b) >= 20:
        m = bytes(b[16:20])     # GBIX de 16 octets, puis GVRT (GC) ou PVRT (DC)
        return 'gvr' if m == b'GVRT' else 'pvr' if m == b'PVRT' else None
    if m == b'GVRT':
        return 'gvr'
    if m == b'PVMH':
        return 'pvm'
    if m in (b'PVRT',):
        return 'pvr'
    return None


def rename(name):
    root, ext = os.path.splitext(name)
    m = {'.gvm': '.pvm', '.GVM': '.PVM', '.gvr': '.pvr', '.GVR': '.PVR'}
    return root + m.get(ext, ext)


def convert_blob(b, opts=None, depth=0):
    """Rend (octets convertis, type, rapport)."""
    opts = opts or {}
    kind = sniff(b)
    if kind == 'nj':
        out, rep = nj.convert(b, nj.detect_be(b))
        return out, kind, rep
    if kind == 'gj':
        o = gj2nj.Opts(uv=opts.get('uv', 'uvn'), ambient=opts.get('ambient'),
                       double_side=opts.get('double_side', False))
        out, rep = gj2nj.convert(b, o)
        return out, kind, rep
    if kind == 'njm':
        out, rep = njm.convert(b, True)
        return out, kind, rep
    if kind == 'gvm':
        out, rep = gvm2pvm.convert_gvm(b, mode=opts.get('tex_mode', 'auto'), iters=opts.get('iters', 12),
                                       mips=opts.get('mips', 'keep'))
        return out, kind, rep
    if kind == 'gvr':
        out, rep = gvm2pvm.convert_gvr(b, mode=opts.get('tex_mode', 'auto'), iters=opts.get('iters', 12),
                                       mips=opts.get('mips', 'keep'))
        return out, kind, rep
    if depth == 0 and len(b) > 4:
        try:
            raw = prs.decompress(b)
        except prs.PRSError:
            raw = None
        if raw is not None and sniff(raw):
            out, k2, rep = convert_blob(raw, opts, 1)
            return prs.compress(out), 'prs+' + k2, rep
    return bytes(b), 'copy', {}


def convert_afs(data, opts=None, log=None):
    arc = afs.read(data)
    names = afs.name_list(arc)
    files = []
    for k, b in enumerate(arc.files):
        nm = names[k] if names else '#%d' % k
        try:
            out, kind, rep = convert_blob(b, opts)
        except Unsupported as ex:
            out, kind, rep = b, 'unsupported', {'error': str(ex)}
        if log is not None:
            log.append((nm, kind, rep))
        files.append(out)
    return afs.write(afs.AfsArchive(files, afs.DC_HEADER, None))


def convert_gsl(data, opts=None, log=None):
    ents = gsl.read(data)
    out = []
    for e in ents:
        payload = e.payload()
        try:
            conv, kind, rep = convert_blob_named(e.name, payload, opts)
        except Unsupported as ex:
            conv, kind, rep = payload, 'unsupported', {'error': str(ex)}
        if log is not None:
            log.append((e.name, kind, rep))
        out.append(gsl.GslEntry(rename(e.name), conv))
    return gsl.write(out, be=False)


def convert_blob_named(name, b, opts=None):
    if name.lower().endswith('.bml'):
        sub = []
        return convert_bml(b, opts, sub), 'bml', {'entries': sub}
    if name.lower().endswith('.afs'):
        sub = []
        return convert_afs(b, opts, sub), 'afs', {'entries': sub}
    return convert_blob(b, opts)


def convert_bml(data, opts=None, log=None):
    arc = bml.read(data)
    ents = []
    for e in arc.entries:
        payload = e.payload()
        # double_names : morceaux de nom des modèles que le GC dessine sans trier les faces (803E36B4)
        both = any(x in e.name for x in (opts or {}).get('double_names', ()))
        try:
            conv, kind, rep = convert_blob(payload, dict(opts, double_side=True) if both else opts)
        except Unsupported as ex:
            conv, kind, rep = payload, 'unsupported', {'error': str(ex)}
        tex = b''
        tdsz = 0
        if e.tex:
            t = e.texture()
            tconv, tkind, trep = convert_blob(t, opts)
            rep = dict(rep, texture=(tkind, trep))
            tex = prs.compress(tconv) if e.tex_dsize else tconv
            tdsz = len(tconv) if e.tex_dsize else 0
        if log is not None:
            log.append((e.name, kind, rep))
        cdata = prs.compress(conv) if e.dsize else conv
        # +0x24 : rôle inconnu, gardé (supposé : indice de texture, inchangé si l'ordre est gardé)
        ents.append(bml.BmlEntry(e.name, cdata, len(conv) if e.dsize else 0, tex, tdsz, e.unk24, e.tail))
    out = bml.BmlArchive(ents, arc.flags, arc.head0)
    return bml.write(out, be=False)
