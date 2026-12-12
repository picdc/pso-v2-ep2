"""Rendu logiciel de contrôle (plein, ombrage plat, tampon de profondeur) d'un arbre GJ ou NJ chunk.

Sert à comparer un modèle GJ et sa conversion : deux vues côte à côte dans un PNG (png.py, zlib).
Les faces arrière sont dessinées plus sombres (rouge) pour voir le sens des triangles.
Matrice d'un objet (supposé, convention Ninja) : parent · T · Rx · Ry · Rz · S ; angles 0x10000 = 360°.
"""
import math
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from convert import gj, nj, png  # noqa


def _mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def _ident():
    return [[float(i == j) for j in range(4)] for i in range(4)]


def _local(flags, pos, ang, scl):
    m = _ident()
    if not flags & 1:
        t = _ident()
        t[0][3], t[1][3], t[2][3] = pos
        m = _mul(m, t)
    if not flags & 2:
        for axis, a in ((0, ang[0]), (1, ang[1]), (2, ang[2])):
            r = a * 2 * math.pi / 0x10000
            c, s = math.cos(r), math.sin(r)
            R = _ident()
            i, j = [(1, 2), (2, 0), (0, 1)][axis]
            R[i][i], R[i][j], R[j][i], R[j][j] = c, -s, s, c
            m = _mul(m, R)
    if not flags & 4:
        S = _ident()
        S[0][0], S[1][1], S[2][2] = scl
        m = _mul(m, S)
    return m


def _xf(m, p):
    return tuple(m[i][0] * p[0] + m[i][1] * p[1] + m[i][2] * p[2] + m[i][3] for i in range(3))


def gj_world_triangles(root):
    """Triangles monde d'un arbre GJ (gj.Obj), au sens chunk (sens GX inversé)."""
    out = []

    def rec(o, parent):
        while o is not None:
            m = _mul(parent, _local(o.flags, o.pos, o.ang, o.scl))
            if o.model is not None and not o.flags & 8:
                P = o.model.values.get(gj.ATTR_POS, [])
                for me, (a, b, c) in gj.model_triangles(o.model):
                    pa, pb, pc = (P[v[gj.ATTR_POS]] for v in (a, b, c))
                    out.append((_xf(m, pa), _xf(m, pc), _xf(m, pb)))
            if o.child is not None and not o.flags & 0x10:
                rec(o.child, m)
            o = o.sibling
    rec(root, _ident())
    return out


def nj_world_triangles(blob, be=False, root=0):
    """Triangles monde d'un bloc NJCM (bandes 64..72)."""
    e = '>' if be else '<'
    out = []

    def rec(o, parent):
        while o is not None:
            fl, mdl = struct.unpack_from(e + 'II', blob, o)
            pos = struct.unpack_from(e + '3f', blob, o + 8)
            ang = struct.unpack_from(e + '3i', blob, o + 0x14)
            scl = struct.unpack_from(e + '3f', blob, o + 0x20)
            ch, sb = struct.unpack_from(e + 'II', blob, o + 0x2C)
            m = _mul(parent, _local(fl, pos, ang, scl))
            if mdl and not fl & 8:
                vl, pl = struct.unpack_from(e + 'II', blob, mdl)
                V = nj.cnk_vertices(blob, be, vl) if vl else {}
                for t, (a, b, c) in (nj.strip_triangles(blob, be, pl) if pl else []):
                    out.append((_xf(m, V[a[0]][0]), _xf(m, V[b[0]][0]), _xf(m, V[c[0]][0])))
            if ch and not fl & 0x10:
                rec(ch, m)
            o = sb or None
    rec(root, _ident())
    return out


def raster(tris, w, h, yaw=35.0, pitch=25.0, bounds=None):
    """Rend une liste de triangles en RGBA (bytearray). bounds : (centre, rayon) commun aux vues."""
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))

    def view(p):
        x, y, z = p
        x, z = cy * x + sy * z, -sy * x + cy * z
        y, z = cp * y - sp * z, sp * y + cp * z
        return x, y, z
    vt = [tuple(view(p) for p in t) for t in tris]
    if bounds is None:
        pts = [p for t in vt for p in t] or [(0, 0, 0)]
        lo = [min(p[i] for p in pts) for i in range(3)]
        hi = [max(p[i] for p in pts) for i in range(3)]
        c = [(lo[i] + hi[i]) / 2 for i in range(3)]
        r = max(hi[0] - lo[0], hi[1] - lo[1]) / 2 or 1.0
    else:
        c, r = bounds
    s = 0.95 * min(w, h) / 2 / r
    img = bytearray([24, 24, 32, 255] * (w * h))
    zb = [float('-inf')] * (w * h)
    L = (0.4, 0.8, -0.45)
    for t in vt:
        P = [((p[0] - c[0]) * s + w / 2, h / 2 - (p[1] - c[1]) * s, p[2]) for p in t]
        ux, uy, uz = (t[1][i] - t[0][i] for i in range(3))
        vx, vy, vz = (t[2][i] - t[0][i] for i in range(3))
        n = (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
        ln = math.sqrt(sum(x * x for x in n)) or 1.0
        n = tuple(x / ln for x in n)
        area = (P[1][0] - P[0][0]) * (P[2][1] - P[0][1]) - (P[2][0] - P[0][0]) * (P[1][1] - P[0][1])
        front = area < 0        # convention calée sur les modèles DC (faces vues grises, dos rouges)
        k = 0.25 + 0.75 * max(0.0, sum(a * b for a, b in zip(n if front else [-x for x in n], L)))
        col = (int(200 * k + 30), int(200 * k + 30), int(210 * k + 30)) if front else (int(150 * k + 60), 40, 40)
        x0 = max(0, int(min(p[0] for p in P)))
        x1 = min(w - 1, int(max(p[0] for p in P)) + 1)
        y0 = max(0, int(min(p[1] for p in P)))
        y1 = min(h - 1, int(max(p[1] for p in P)) + 1)
        if area == 0 or x0 > x1 or y0 > y1:
            continue
        for y in range(y0, y1 + 1):
            py = y + 0.5
            for x in range(x0, x1 + 1):
                px = x + 0.5
                w0 = (P[1][0] - px) * (P[2][1] - py) - (P[2][0] - px) * (P[1][1] - py)
                w1 = (P[2][0] - px) * (P[0][1] - py) - (P[0][0] - px) * (P[2][1] - py)
                w2 = (P[0][0] - px) * (P[1][1] - py) - (P[1][0] - px) * (P[0][1] - py)
                if (w0 >= 0 and w1 >= 0 and w2 >= 0) or (w0 <= 0 and w1 <= 0 and w2 <= 0):
                    z = (w0 * P[0][2] + w1 * P[1][2] + w2 * P[2][2]) / area
                    i = y * w + x
                    if z > zb[i]:
                        zb[i] = z
                        img[4 * i:4 * i + 4] = bytes((col[0], col[1], col[2], 255))
    return img, (c, r)


def side_by_side(path, left, right, w=320, h=320, **kw):
    """Écrit un PNG : triangles de gauche (GJ) et de droite (conversion), même cadrage."""
    a, bounds = raster(left, w, h, **kw)
    b, _ = raster(right, w, h, bounds=bounds, **kw)
    out = bytearray()
    for y in range(h):
        out += a[4 * w * y:4 * w * (y + 1)] + bytes([255, 255, 255, 255]) * 2 + b[4 * w * y:4 * w * (y + 1)]
    png.write_png(path, 2 * w + 2, h, bytes(out))
