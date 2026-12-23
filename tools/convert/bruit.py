"""Eau du GC : bruit de texture (« indirect » du GPU) cuit dans la texture, pour le DC qui n'a pas cet effet.

Le GC déplace en s et en t la lecture de la texture d'eau, d'autant de texels que vaut un bruit 64x64 (I8). Doc 491.
  <carte>i.bin   : 'ind0', u32 nombre, puis 8 octets par effet : u16 clé, répétition, échelle, numéro d'effet.
  indinfo.dat    : 64 effets de 8 octets ; [0] animation, [1], [2] amplitudes en s et t, [4], [5] vitesses,
                   [6] degrés par texel de bruit, [7] numéro du bruit. Animation 1 : onde ajoutée au bruit.
  indirect.dat   : 8 bruits de 0x1020 octets (GVRT 64x64 I8).
Une entrée de carte au drapeau 0x200 vise (objet, 0, 0, u16 clé). Échelle e : un texel de bruit pour 2^e texels de texture.
Avec une onde, la texture est la moyenne de quatre phases ; son propre défilement reste.
"""
import collections
import math
import struct

from . import gj, gvr, pvr

INDIRECT, OTHER = 0x200, 0x480                # 0x80 et 0x400 : réfraction de l'image et reflet, autres effets
NOISE_SIZE = 0x1020
ALL_SCALES = 3
PHASES = (0, 90, 180, 270)


def read_effects(ind, info):
    """`<carte>i.bin` + `indinfo.dat` -> {clé: (échelle, numéro du bruit, amplitude s, amplitude t, degrés)}."""
    if ind[:4] != b'ind0':
        raise ValueError('pas une table ind0')
    out = {}
    for k in range(struct.unpack_from('>I', ind, 4)[0]):
        key, _wrap, scale, eff = struct.unpack_from('>HBBB', ind, 8 + 8 * k)
        if scale <= ALL_SCALES and eff < 64:
            kind, a, b, _r, _u, _v, step, noise = info[8 * eff:8 * eff + 8]
            wave = (a, b, step) if kind == 1 else (0, 0, 0)
            out[key] = (scale, noise if noise < 8 else 0) + wave
    return out


def noises(indirect):
    """`indirect.dat` -> huit listes de 64 x 64 déplacements, en texels."""
    out = []
    for k in range(8):
        tex = gvr.read_gvr(indirect[NOISE_SIZE * k:NOISE_SIZE * (k + 1)])
        w, h, rgba = gvr.to_rgba_levels(tex, max_levels=1)[0]
        if (w, h, tex.fmt) != (64, 64, 1):
            raise ValueError('bruit %d : %dx%d, format %d' % (k, w, h, tex.fmt))
        out.append(rgba[::4])
    return out


def waved(noise, a, b, step, phase=0):
    """Bruit et onde du GC à cette phase (degrés), bornés de 0 à 254."""
    if not (a or b):
        return noise
    sin = [math.sin(math.radians(phase + step * k)) for k in range(64)]
    return [max(0, min(254, noise[64 * y + x] + int(a * sin[x] + int(b * sin[y])))) for y in range(64) for x in range(64)]


def choose(m, effects):
    """GcMap -> {nom de texture: effet de read_effects}. Une texture partagée prend l'effet qui a le plus de points de bande ;
    « aucun bruit » et les autres effets comptent aussi, et l'emportent à égalité."""
    use = collections.defaultdict(collections.Counter)
    for s in m.sections:
        for e in s.statics + s.anims:
            eff = None
            if e.flags & INDIRECT and not e.flags & OTHER:
                p = struct.unpack('>I', e.raw[:4])[0]
                eff = effects.get(struct.unpack_from('>H', m.data, p + 0xC)[0])
            for ob in gj.walk(m.objects[e.obj]):
                for me in (ob.model.opaque + ob.model.trans if ob.model else ()):
                    k = me.state.get(8)
                    if k is not None and (k & 0x1FFF) < len(m.texnames) and m.texnames[k & 0x1FFF][0]:
                        use[m.texnames[k & 0x1FFF][0].decode('latin-1').lower()][eff] += sum(len(v) for _, v in me.prims)
    out = {}
    for name, c in use.items():
        eff = max(c, key=lambda x: (c[x], x is None))
        if eff is not None:
            out[name] = eff
    return out


def bake(w, h, rgba, noise, scale):
    """Texture lue au point déplacé par le bruit (interpolé), avec répétition."""
    out = bytearray(len(rgba))
    f = 1 << scale
    for y in range(h):
        y0, fy = (y // f) & 63, (y % f) / f
        for x in range(w):
            x0, fx = (x // f) & 63, (x % f) / f
            a = noise[64 * y0 + x0] * (1 - fx) + noise[64 * y0 + (x0 + 1 & 63)] * fx
            b = noise[64 * (y0 + 1 & 63) + x0] * (1 - fx) + noise[64 * (y0 + 1 & 63) + (x0 + 1 & 63)] * fx
            d = a * (1 - fy) + b * fy
            i = int(d)
            d -= i
            p, q = 4 * ((y + i) % h * w + (x + i) % w), 4 * ((y + i + 1) % h * w + (x + i + 1) % w)
            o = 4 * (y * w + x)
            for c in range(4):
                out[o + c] = int(rgba[p + c] * (1 - d) + rgba[q + c] * d + 0.5)
    return bytes(out)


def bake_levels(g, table, effect):
    """Tous les niveaux de la texture brouillée : [(w, h, RGBA)], petits niveaux refaits depuis le grand."""
    w, h, rgba = gvr.to_rgba_levels(g, max_levels=1)[0]
    scale, noise, a, b, step = effect
    phases = PHASES if a or b else (0,)
    shots = [bake(w, h, rgba, waved(table[noise], a, b, step, p), scale) for p in phases]
    rgba = bytes((sum(v) + len(v) // 2) // len(v) for v in zip(*shots))
    return pvr.mip_chain(w, h, rgba) if g.has_mips and w == h else [(w, h, rgba)]
