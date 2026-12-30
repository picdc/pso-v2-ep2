"""Phase 336 (docs/dc/496-portes-fonds-marins.md) : fichiers et son des portes des Fonds marins (ext/doors336).

Sur GC, chaque porte a deux listes de textures, « éteinte » et « allumée », qui ne diffèrent que par la lampe, et la porte fine
reprend quatre des six textures de l'épaisse. Ici, une liste par niveau : les six de l'épaisse, puis la lampe allumée.

Chaque modèle a en plus quatre arbres, devant et derrière, de près et de loin (`sides`, `card`) : une porte fermée ne montre qu'une face, et dessiner les
deux fait passer le TA au-dessus de la limite. Ils partagent les sommets du modèle entier.
"""
import struct

SRC = {"zone336_atui.bml": ("bm_o_door_seabed01.bml", ["fs_obj_doorx4_atui.nj", "fs_obj_doorx4_atui.njm"]),
       "zone336_usui.bml": ("bm_o_door_seabed01_u.bml", ["fs_obj_doorx4_u.nj", "fs_obj_doorx4_u.njm"])}
# liste écrite : (archive GC, épaisse éteinte, épaisse allumée, fine éteinte)
TEX = {"zone336_haut.pvm": ("gsl_seabed01.gsl", "fs_obj_doorx4_atui.GVM", "fs_obj_doorx4_atui_green.GVM", "fs_obj_doorx4_u.GVM"),
       "zone336_bas.pvm": ("gsl_seabed02.gsl", "fs_obj_doorx4_atui_02.GVM", "fs_obj_doorx4_atui_green_02.GVM", "fs_obj_doorx4_usui_02.GVM")}
THIN = {0: 0, 1: 1, 2: 4, 3: 5}          # rang dans la liste fine -> rang dans la liste écrite
LAMP, LIT, CARD, TEXTURES = 0, 6, 7, 9   # TEX_LAMP et TEX_LIT de doors336.cpp ; 7 et 8 : images des deux portes vues de loin
CARD_SIZE, CARD_FINE = 64, 4             # côté de l'image, points calculés par côté de pixel
LEAF = 0x17                              # feuille : sans déplacement (7), sans fils (0x10 ; sinon Ninja lit un objet à l'adresse 0)
CARD_BACK = 0.5                          # recul de l'image derrière les lampes
SE_GC, SE_SET, SE_DC = 0x4004A80C, 16, 0x28      # SE_DOOR de doors336.cpp, banque 4 (après les sons du Deldepth)


def retexture(nj, table):
    """Numéros de texture d'un modèle Chunk changés selon `table` ; tout numéro absent est une erreur."""
    d, base = bytearray(nj), nj.index(b"NJCM") + 8
    u = lambda a: struct.unpack_from("<I", d, base + a)[0]                    # noqa: E731
    todo = [0]
    while todo:
        o = todo.pop()
        todo += [x for x in (u(o + 0x2C), u(o + 0x30)) if x]
        if not u(o + 4) or not u(u(o + 4) + 4):
            continue
        p = base + u(u(o + 4) + 4)
        while d[p] != 0xFF:
            t = d[p]
            if t < 8:
                p += 2
            elif t < 16:
                v, = struct.unpack_from("<H", d, p + 2)
                struct.pack_into("<H", d, p + 2, v & 0xE000 | table[v & 0x1FFF])
                p += 4
            else:
                p += 4 + 2 * struct.unpack_from("<H", d, p + 2)[0]
    return bytes(d)


def polygons(d, p):
    """[(type, octets)] d'une liste de polygones Chunk, bandes 0x41 d'un seul tenant."""
    out = []
    while d[p] != 0xFF:
        n = 2 if d[p] < 8 else 4 if d[p] < 16 else 4 + 2 * struct.unpack_from("<H", d, p + 2)[0]
        out.append((d[p], bytes(d[p:p + n])))
        p += n
    return out


def strips(chunk):
    """Bandes d'un morceau 0x41 : [(octets, rangs des sommets)]."""
    head, out, q = struct.unpack_from("<H", chunk, 4)[0], [], 6
    if chunk[0] != 0x41 or head >> 14:
        raise SystemExit("porte : bandes d'un type inattendu")
    for _ in range(head & 0x3FFF):
        n = abs(struct.unpack_from("<h", chunk, q)[0])
        out.append((chunk[q:q + 2 + 6 * n], [struct.unpack_from("<H", chunk, q + 2 + 6 * k)[0] for k in range(n)]))
        q += 2 + 6 * n
    return out


def triangles(chunk, same):
    """Triangles orientés d'un morceau 0x41 ; un sommet = (rang, u, v), `same` ramène au même rang les sommets identiques."""
    out = []
    for raw, idx in strips(chunk):
        n, = struct.unpack_from("<h", raw, 0)
        v = [(same(i), *struct.unpack_from("<2H", raw, 4 + 6 * k)) for k, i in enumerate(idx)]
        for k in range(len(v) - 2):
            t = (v[k], v[k + 1], v[k + 2]) if (k % 2 == 0) == (n > 0) else (v[k + 1], v[k], v[k + 2])
            if len(set(t)) == 3:
                out.append(t)
    return out


def restrip(tris):
    """Bandes couvrant les mêmes triangles avec moins de sommets : à chaque tour, la plus longue bande possible."""
    left, edges, out = set(range(len(tris))), {}, []
    for i, t in enumerate(tris):
        for k in range(3):
            edges.setdefault((t[k], t[(k + 1) % 3]), []).append(i)
    while left:
        best = ([], set())
        for s in sorted(left):
            for r in range(3):
                strip, used = list(tris[s][r:] + tris[s][:r]), {s}
                while True:
                    e = (strip[-1], strip[-2]) if len(strip) % 2 else (strip[-2], strip[-1])
                    j = next((j for j in edges.get(e, ()) if j in left and j not in used), None)
                    if j is None:
                        break
                    strip.append(next(v for v in tris[j] if v not in e))
                    used.add(j)
                if len(used) > len(best[1]):
                    best = (strip, used)
        out.append(best[0])
        left -= best[1]
    return out


def front(x):
    """Face avant, sans les lampes ni les lueurs additives : [(mot de texture, translucide, [((x, y, z), rouge/vert/bleu, (u, v)) x 3])], et le plan des lampes."""
    d = x[x.index(b"NJCM") + 8:]
    u = lambda a: struct.unpack_from("<I", d, a)[0]                          # noqa: E731
    out, lamp, todo = [], 0.0, [0]
    while todo:
        o = todo.pop()
        todo += [a for a in (u(o + 0x2C), u(o + 0x30)) if a]
        if not u(o + 4):
            continue
        v, tex, glow = u(u(o + 4)), 0, False
        for t, b in polygons(d, u(u(o + 4) + 4)):
            if 8 <= t < 16:
                tex = b[1] << 8 | struct.unpack_from("<H", b, 2)[0] << 16
            elif 16 <= t < 0x40:
                glow = b[1] & 7 == 1                     # mélange : destination entière
            elif t >= 0x40:
                for f in triangles(b, lambda i: i):
                    f = [(struct.unpack_from("<3f", d, v + 8 + 16 * i), tuple(d[v + 8 + 16 * i + k] / 255 for k in (14, 13, 12)),
                          tuple((w - 0x10000 if w & 0x8000 else w) / 256 for w in uv)) for i, *uv in f]
                    if min(p[0][2] for p in f) <= -0.01:
                        continue
                    if tex >> 16 & 0x1FFF == LAMP:
                        lamp = max(lamp, f[0][0][2])
                    elif not glow:
                        out.append((tex, bool(b[1] & 8), f))
    return out, lamp


def outline(faces):
    """Contour convexe de la face, dans le plan (x, y), sens inverse des aiguilles."""
    pts = sorted({(round(p[0][0], 2), round(p[0][1], 2)) for _t, _a, f in faces for p in f})
    cross = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])      # noqa: E731
    half = []
    for seq in (pts, pts[::-1]):
        h = []
        for p in seq:
            while len(h) > 1 and cross(h[-2], h[-1], p) <= 0.05:
                h.pop()
            h.append(p)
        half += h[:-1]
    return half


def frame(hull):
    """(x, y du coin haut gauche, largeur, hauteur) de l'image."""
    xs, ys = [p[0] for p in hull], [p[1] for p in hull]
    return min(xs), max(ys), max(xs) - min(xs), max(ys) - min(ys)


def bake(x, hull, tex):
    """La face avant dessinée droit devant, en une image CARD_SIZE x CARD_SIZE (RVBA). tex : [(largeur, hauteur, RVBA)]."""
    import numpy as np                                   # noqa: E402
    faces, _lamp = front(x)
    x0, y0, w, h = frame(hull)
    n = CARD_SIZE * CARD_FINE
    px, py = np.meshgrid(x0 + (np.arange(n) + 0.5) * w / n, y0 - (np.arange(n) + 0.5) * h / n)
    color, depth = np.zeros((n, n, 3)), np.full((n, n), -1e9)
    image = [np.frombuffer(bytes(p), np.uint8).reshape(b, a, 4) / 255 for a, b, p in tex]
    for word, clear, f in sorted(faces, key=lambda q: (q[1], min(p[0][2] for p in q[2]))):       # opaques, puis translucides
        (ax, ay, _), (bx, by, _), (cx, cy, _) = (p[0] for p in f)
        area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if abs(area) < 1e-6:
            continue
        k1 = ((px - ax) * (cy - ay) - (py - ay) * (cx - ax)) / area
        k2 = ((bx - ax) * (py - ay) - (by - ay) * (px - ax)) / area
        k = np.stack([1 - k1 - k2, k1, k2])
        z = np.tensordot([p[0][2] for p in f], k, 1)
        hit = (k.min(0) >= -1e-6) & (z >= depth)
        if not hit.any():
            continue
        im = image[word >> 16 & 0x1FFF]
        at = []
        for axis, size, clamp, flip in ((0, im.shape[1], 0x2000, 0x8000), (1, im.shape[0], 0x1000, 0x4000)):
            c = np.tensordot([p[2][axis] for p in f], k[:, hit], 1)
            if word & clamp:
                c = np.clip(c, 0, 1 - 1e-6)
            elif word & flip:
                c = 1 - abs(c % 2 - 1)
            at.append(np.minimum((c % 1 * size).astype(int), size - 1))
        texel = im[at[1], at[0]]
        shade = texel[:, :3] * np.tensordot(np.array([p[1] for p in f]).T, k[:, hit], 1).T
        a = texel[:, 3:] if clear else 1.0
        color[hit] = shade * a + color[hit] * (1 - a)
        if not clear:
            depth[hit] = z[hit]
    small = color.reshape(CARD_SIZE, CARD_FINE, CARD_SIZE, CARD_FINE, 3).mean((1, 3))
    rgba = np.concatenate([small, np.ones((CARD_SIZE, CARD_SIZE, 1))], 2)
    return (rgba * 255 + 0.5).astype(np.uint8).tobytes()


def card(x, hull, number, sign):
    """(sommets, polygones) Chunk de l'image vue de loin, en une bande ; sign : 1 devant, -1 derrière (demi-tour)."""
    lamp = front(x)[1]
    x0, y0, w, h = frame(hull)
    n = len(hull)
    verts = b"".join(struct.pack("<3fI", sign * a, b, sign * (lamp - CARD_BACK), 0xFFFFFFFF) for a, b in hull)
    order = [0]
    for k in range(1, n):
        order.append(k // 2 + 1 if k % 2 else n - k // 2)
    uv = [(round((a - x0) / w * 256), round((y0 - b) / h * 256)) for a, b in hull]
    strip = struct.pack("<h", n) + b"".join(struct.pack("<3H", k, *uv[k]) for k in order)
    body = struct.pack("<H", 1) + strip
    return (struct.pack("<4H", 0x23, 4 * n + 1, 0, n) + verts + struct.pack("<I", 0xFF),
            b"\x08\x34" + struct.pack("<H", 0x4000 | number) + b"\x11\x25\x02\x00\xff\xff\xff\xff"
            + b"\x41\x03" + struct.pack("<H", len(body) // 2) + body + b"\xff\x00")


def sides(x, hull, number):
    """Le modèle, plus quatre arbres frères de la racine : devant, derrière, et les deux de loin (`card`). De près : les triangles de devant (z >= 0), puis de derrière. Lampes seules :
    exclues. Un triangle qui traverse z = 0 est une tranche, cachée porte fermée. Les bandes gardées sont recousues (`restrip`)."""
    from convert import gj2nj, nj                        # noqa: E402
    at = x.index(b"NJCM")
    size, = struct.unpack_from("<I", x, at + 4)
    d, pof = bytearray(x[at + 8:at + 8 + size]), x[at + 8 + size:]
    if pof[:4] != b"POF0" or size % 4:
        raise SystemExit("porte : modèle inattendu")
    ptr = nj.pof0_decode(pof[8:8 + struct.unpack_from("<I", pof, 4)[0]])
    u = lambda a: struct.unpack_from("<I", d, a)[0]                          # noqa: E731
    models = []

    def walk(o):
        while o or not models:
            models.append(u(o + 4))
            if u(o + 0x2C):
                walk(u(o + 0x2C))
            o = u(o + 0x30)
            if not o:
                return
    walk(0)
    if u(0x30) or u(4):
        raise SystemExit("porte : racine inattendue")

    def put(b):
        a = len(d)
        d.extend(b + bytes(-len(b) % 4))
        return a

    def link(a, v):
        struct.pack_into("<I", d, a, v)
        ptr.append(a)
    trees = []
    for sign in (1, -1):
        root = put(bytes(d[0:0x34]))
        struct.pack_into("<2I", d, root + 0x2C, 0, 0)
        last = root + 0x2C
        for m in models:
            if not m:
                continue
            v, chunks = u(m), polygons(d, u(m + 4))
            kind, _s, first, _n = struct.unpack_from("<4H", d, v)
            if kind != 0x23:
                raise SystemExit("porte : sommets colorés attendus")
            z = lambda i: sign * struct.unpack_from("<f", d, v + 8 + 16 * (i - first) + 8)[0]     # noqa: E731, B023
            if {struct.unpack_from("<H", b, 2)[0] & 0x1FFF for t, b in chunks if 8 <= t < 16} == {LAMP}:
                continue
            out, kept = b"", 0
            for t, b in chunks:
                if t >= 0x40:
                    raw = {}
                    same = lambda i: raw.setdefault(bytes(d[v + 8 + 16 * (i - first):v + 24 + 16 * (i - first)]), i)   # noqa: E731, B023
                    keep = restrip([t for t in triangles(b, same) if min(z(w[0]) for w in t) > -0.01])
                    body = struct.pack("<H", len(keep)) + b"".join(
                        struct.pack("<h", len(s)) + b"".join(struct.pack("<3H", *w) for w in s) for s in keep)
                    b = b[:2] + struct.pack("<H", len(body) // 2) + body if keep else b""
                    kept += len(keep)
                out += b
            if not kept:
                continue
            p = put(gj2nj.align_list(out + b"\xff\x00"))
            n = put(bytes(d[m:m + 0x18]))
            link(n, v)
            link(n + 4, p)
            o = put(bytes(d[0:0x34]))
            struct.pack_into("<I", d, o, LEAF)               # pas le drapeau « caché » (8) de la racine
            struct.pack_into("<2I", d, o + 0x2C, 0, 0)
            link(o + 4, n)
            link(last, o)
            last = o + 0x30
        trees.append(root)
    for sign in (1, -1):
        verts, polys = card(x, hull, number, sign)
        root, o = put(bytes(d[0:0x34])), put(bytes(d[0:0x34]))
        n = put(bytes(8) + struct.pack("<4f", 0.0, 20.0, 0.0, 30.0))
        for a, flags in ((root, 0xF), (o, LEAF)):
            struct.pack_into("<I", d, a, flags)
            struct.pack_into("<2I", d, a + 0x2C, 0, 0)
        link(root + 0x2C, o)
        link(o + 4, n)
        link(n, put(verts))
        link(n + 4, put(polys))
        trees.append(root)
    for a, b in zip([0, *trees], trees):
        link(a + 0x30, b)
    new = nj.pof0_encode(ptr)
    return x[:at + 4] + struct.pack("<I", len(d)) + bytes(d) + b"POF0" + struct.pack("<I", len(new)) + new


def gsl_files(gc, name):
    from convert import gsl                              # noqa: E402
    return {e.name: e for e in gsl.read((gc / name).read_bytes())}


def textures(gc, models, hull):
    """{fichier : PVM} ; models : les deux modèles, pour leurs images de loin, après contrôle de ce que dit l'en-tête de ce module."""
    from convert import gvm2pvm, pvr                     # noqa: E402
    out = {}
    for dst, (arc, *names) in TEX.items():
        src = gsl_files(gc, arc)
        pvm = [gvm2pvm.convert_gvm(src[n].payload())[0] for n in names]
        off, lit, thin = (pvr.read_pvm(x).textures() for x in pvm)
        if len(off) != 6 or len(lit) != 6 or [k for k in range(6) if off[k] != lit[k]] != [LAMP]:
            raise SystemExit(f"{dst} : les deux listes de la porte épaisse ne diffèrent pas par la seule lampe")
        if len(thin) != len(THIN) or any(thin[a] != off[b] for a, b in THIN.items()):
            raise SystemExit(f"{dst} : textures de la porte fine absentes de l'épaisse")
        a, b = pvr.read_pvm(pvm[0]), pvr.read_pvm(pvm[1])
        rgba = [pvr.to_rgba(pvr.parse_pvrt(t)) for t in off]
        cards = [pvr.encode_vq(CARD_SIZE, CARD_SIZE, bake(x, hull, rgba), 1, mips=True) for x in models]
        named = [(e["name"], pvr.parse_pvrt(t), e.get("gbix", 0)) for e, t in [*zip(a.entries, off), (b.entries[LAMP], lit[LAMP])]]
        named += [(f"loin336_{k}", t, 0) for k, t in enumerate(cards)]
        out[dst] = pvr.write_pvm(pvr.new_pvm(named))
        if pvr.read_pvm(out[dst]).textures() != [*off, lit[LAMP], *map(pvr.build_pvrt, cards)]:
            raise SystemExit(f"{dst} : relecture différente")
    return out


def files(gc, work, say):
    """Fichiers à mettre dans l'archive des Fonds marins, à la place de la porte du Temple."""
    from convert import auto, bml, prs            # noqa: E402
    src, out, models, arcs = gsl_files(gc, "gsl_seabed01.gsl"), {}, [], []
    if any(src[n].payload() != gsl_files(gc, "gsl_seabed02.gsl")[n].payload() for n, _e in SRC.values()):
        raise SystemExit("portes des Fonds marins : modèles différents en haut et en bas")
    for dst, (name, want) in SRC.items():
        arc = bml.read(auto.convert_bml(src[name].payload(), {}), False)
        for e in arc.entries:
            if e.name.endswith(".gj"):
                e.name = e.name[:-3] + ".nj"
        if [e.name for e in arc.entries] != want:
            raise SystemExit(f"{name} : entrées {[e.name for e in arc.entries]}")
        x = arc.entries[0].payload()
        x = retexture(x, THIN if dst == "zone336_usui.bml" else {k: k for k in range(6)})
        models.append(x)
        arcs.append((dst, arc))
    # contour de la porte fine pour les deux : l'épaisse a en plus deux montants, cachés par le mur
    hull = outline(front(models[1])[0])
    for k, (dst, arc) in enumerate(arcs):
        x = sides(models[k], hull, CARD + k)
        arc.entries[0].data, arc.entries[0].dsize = prs.compress(x), len(x)
        out[dst] = bml.write(arc, False)
    out.update(textures(gc, models, hull))
    say("portes des Fonds marins : " + ", ".join(f"{n} {len(d)} octets" for n, d in out.items()))
    return out


def sounds(base, zone154, zone167, bank):
    """Le son des portes à la suite de la banque 4 de `bank` (SE_TOWER.MLT)."""
    def run(mlt, m, gt, groups, tpl, say):
        done = base(mlt, m, gt, groups, tpl, say)
        from convert import aica, sebank                 # noqa: E402
        t = mlt.parse(zone167.EXTRA_FILES[bank])
        S = t.bank(4).sosb
        if len(S.entries) != SE_DC:
            raise SystemExit(f"{bank} : banque 4 à {len(S.entries):#x} entrées, porte attendue à {SE_DC:#x}")
        pcm, rate, _ = sebank.gc_sfx_pcm(groups, gt.sfx_id(SE_GC, SE_SET))
        pcm = aica.resample(pcm, rate, tpl.rate)
        pcm = pcm[:min(max(aica.active_length(pcm, 256), 1), 0xFFFF)]
        mlt.add_sample(S, tpl, pcm)
        out = mlt.build(t)
        back = mlt.parse(out)
        end = mlt.aica_end(back)
        say(f"sons : {bank} : + porte des Fonds marins (4:{SE_DC:#x}, {len(pcm)} éch.) ; fin AICA {end:#x} (limite {zone154.AICA_LIMIT:#x})")
        if end > zone154.AICA_LIMIT or mlt.build(back) != out:
            raise SystemExit("son des portes : trop de RAM son, ou relecture différente")
        zone167.EXTRA_FILES[bank] = out
        return done
    return run
