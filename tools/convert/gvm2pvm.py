"""GVR/GVM (GC) -> PVR/PVM (DC).

Choix de la cible (mode 'auto') :
  - format de pixel : RGB565 si tout est opaque, ARGB1555 si l'alpha ne vaut que 0 ou 255,
    ARGB4444 sinon ;
  - format de données : CMPR carré d'au moins 16 de côté -> VQ (SVQ pour 16..64 sans mipmaps,
    SVQ_MIP pour 32x32 avec mipmaps, VQ_MIP au-delà) ; les autres formats -> 16 bits twiddlé
    (TW, TW_MIP) ; texture non carrée -> RECT_TW sans mipmaps (le DC n'a pas de mipmaps
    rectangulaires).
Mode 'tw' : toujours 16 bits twiddlé. Mode 'vq' : VQ dès que possible.
Mipmaps : 'keep' suit le GC ; 'always' les régénère (le DC en met sur beaucoup de textures que le GC
n'en a pas : 62 sur 66 dans OBJ_BOSS2_COMMON).
Les textures CI4/CI8 sont décodées par leur palette (GVPL, à fournir) puis réencodées en 16 bits :
les palettes PVP du DC ne sont pas produites.
"""
from . import gvr, pvr


def alpha_kind(levels):
    kinds = set()
    for w, h, rgba in levels:
        kinds.update(rgba[3::4])
    if kinds <= {255}:
        return 'opaque'
    if kinds <= {0, 255}:
        return '1bit'
    return 'full'


def convert_texture(g, palette=None, mode='auto', iters=12, mips='keep', levels=None):
    """GvrTexture -> (PvrTexture, rapport). mips : 'keep' (comme le GC), 'always', 'never'. levels : images à la place de
    celles de g."""
    levels = levels or gvr.to_rgba_levels(g, palette)
    w, h, rgba = levels[0]
    ak = alpha_kind(levels)
    pf = {'opaque': 1, '1bit': 0, 'full': 2}[ak]
    rep = {'src': gvr.FMT_NAMES[g.fmt], 'w': w, 'h': h, 'mips': g.has_mips, 'alpha': ak}
    if g.fmt in (8, 9) and palette is None:
        rep['warning'] = 'palette absente : niveaux de gris'
    square = w == h
    want = {'keep': g.has_mips, 'always': True, 'never': False}[mips]
    mips = want and square and w >= 2
    if want and not square:
        rep['warning'] = 'mipmaps abandonnés (texture non carrée)'
    use_vq = square and w >= 16 and (mode == 'vq' or (mode == 'auto' and g.fmt == 0xE))
    chain = None
    if mips and g.has_mips:
        # niveaux GC si présents en entier, sinon régénérés
        chain = levels if len(levels) == g.nlevels() else None
    if use_vq:
        small = (16 <= w <= 64 and not mips) or (mips and w == 32)
        t = pvr.encode_vq(w, h, rgba, pf, small=small, iters=iters, mips=mips, levels_rgba=chain)
    else:
        t = pvr.encode_16(w, h, rgba, pf, mips=mips, levels_rgba=chain)
    rep['dst'] = pvr.PIX_NAMES[pf] + '/' + pvr.DATA_NAMES[t.datafmt]
    t.gbix = g.gbix
    return t, rep


def convert_gvm(data, palette=None, mode='auto', iters=12, mips='keep', edit=None):
    """Fichier GVM -> (octets PVM, rapports par texture). edit(nom, GvrTexture) : images à écrire à la place, ou None."""
    arc = gvr.read_gvm(data)
    out = []
    reps = []
    for k, g in enumerate(arc.textures):
        e = arc.entries[k] if k < len(arc.entries) else {}
        name = e.get('name', 'tex%03d' % k)
        t, rep = convert_texture(g, palette, mode, iters, mips, edit and edit(name, g))
        out.append((name, t, e.get('gbix', 0)))
        rep['name'] = name
        reps.append(rep)
    return pvr.write_pvm(pvr.new_pvm(out)), reps


def convert_gvr(data, palette=None, mode='auto', iters=12, mips='keep'):
    """Fichier GVR seul -> (octets PVR : GBIX facultatif + PVRT, rapport)."""
    import struct
    g = gvr.read_gvr(data)
    t, rep = convert_texture(g, palette, mode, iters, mips)
    out = b''
    if g.gbix is not None:
        out = b'GBIX' + struct.pack('<II', 8, g.gbix) + bytes(4)
    return out + pvr.build_pvrt(t), rep
