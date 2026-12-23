#!/usr/bin/env python3
"""Phase 373 (docs/dc/473-classes-gc-modeles.md) : modèles et textures de HUcaseal, FOmar et RAmarl.

Appelé par tools/dc/classes372.py (option --classes-gc). Au DC, plJ à plN sont les apparences spéciales : les fichiers plJ, plK
et plL du GC deviennent PLO, PLP et PLQ, lignes 14 à 16 des tables de modèles. Produit :
- PL?BDY00.NJ, PL?HED??.NJ, PL?HAI??.NJ, PL?CAP??.NJ, PL?NJ.BML, PL?SMP.REL (convert/nj.py, blocs de même disposition) ;
- PL?TEX.AFS : textures GC en PVR, GBIX d'une plage à nous ; les textures communes du DC (pxtZc, même GBIX partout) sont gardées ;
- PLZSMPNJ.AFS : 280 entrées du DC, puis 98 petits modèles ;
- modeles373.cpp (dossier de travail) : les tables du jeu, à 19 lignes.

Phase 400 (docs/dc/500) : Flowen (plT) et Elly (plS), apparences spéciales 5 et 6 du GC, deviennent PLR et PLS, lignes 17 et 18.
Une seule coiffure et une seule tête chacun : les tables répètent la même entrée, un indice trop grand reste dans la table.

FOmar : la mémoire des modèles d'un joueur est une tranche de 0x9500 octets, et le jeu écrit au-delà sans le voir. Ses bandes de
triangles sont refaites (mêmes triangles, moins d'octets) ; si une coiffure dépasse encore, ses sommets les plus plats sont retirés.
"""
import collections
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from convert import afs, bml, gvm2pvm, nj, prs, rel  # noqa: E402

LOAD = 0x8C010000
CLASSES = {9: ("J", "O"), 10: ("K", "P"), 11: ("L", "Q"), 13: ("T", "R"), 12: ("S", "S")}   # ligne du GC : lettres GC, DC ;
#                                                          dans l'ordre des lignes du DC, à partir de 14
SPECIAUX = (13, 12)
TRANCHE = 0x9500
GBIX = 0x0C373000
PARTITION = 0xE0                                         # libres : le jeu prend 0xB4, 0xB5, 0xB8, 0xBE et 0xC8 à 0xD6
GC_MODELES, GC_PLATEX, GC_CHEVEUX = 0x804D91E0, 0x804D8C78, 0x8049DE38
DC_MODELES, DC_PLATEX, DC_SMP, DC_BML = 0x8C301588, 0x8C30119C, 0x8C301164, 0x8C30D0EC
DC_PTINFO, DC_TAILLES, DC_NOMBRES, DC_BASES, DC_CHEVEUX = 0x8C2F7A50, 0x8C28FC70, 0x8C320138, 0x8C320170, 0x8C30A074
PETITS_DC, PETITS_GC = 280, {9: (210, 42), 10: (252, 14), 11: (266, 14), 13: (294, 14), 12: (280, 14)}
MOTS = {"ext373_modeles": (DC_MODELES, (0x8C035110, 0x8C0355D4, 0x8C098A0C, 0x8C09919C, 0x8C099C88, 0x8C09B640, 0x8C09BAEC,
                                       0x8C09CA70, 0x8C140620)),
        "ext373_platex": (DC_PLATEX, (0x8C13FFC4, 0x8C140228)), "ext373_smp": (DC_SMP, (0x8C09B894,)),
        "ext373_bml": (DC_BML, (0x8C09B3B0,)), "ext373_nombres": (DC_NOMBRES, (0x8C140BA0, 0x8C140BC0)),
        "ext373_bases": (DC_BASES, (0x8C140BA4, 0x8C140BC4)), "ext373_cheveux": (DC_CHEVEUX, (0x8C07B6A0, 0x8C07B754))}


def fail(msg):
    raise SystemExit(f"phase 373 : {msg}")


# ---- modèles Ninja -----------------------------------------------------------------------------------------------
def blocs_bandes(b, o):
    """Blocs de bandes d'une liste de polygones (gros-boutiste) : (début, fin, type, triangles orientés)."""
    while True:
        h = struct.unpack_from(">H", b, o)[0]
        t = h & 0xFF
        if t == 0xFF:
            return
        if t < 8:
            o += 2
            continue
        if t < 10:
            o += 4
            continue
        fin = o + 4 + 2 * struct.unpack_from(">H", b, o + 2)[0]
        if t in nj._STRIP_EXTRA:
            w = struct.unpack_from(">H", b, o + 4)[0]
            if w >> 14:
                fail("données par triangle dans une bande")
            p, n, tris = o + 6, 1 + nj._STRIP_EXTRA[t], []
            for _ in range(w):
                ln = struct.unpack_from(">h", b, p)[0]
                v = [struct.unpack_from(f">{n}H", b, p + 2 + 2 * n * k) for k in range(abs(ln))]
                p += 2 + 2 * n * abs(ln)
                tris += deplier(v, ln < 0)
            yield o, fin, t, tris
        o = fin


def deplier(v, neg):
    out = []
    for k in range(len(v) - 2):
        a, b, c = v[k:k + 3]
        out.append((b, a, c) if (k % 2 == 1) != neg else (a, b, c))
    return out


def utile(t):
    return len({v[0] for v in t}) == 3


def cle(t):
    return min(t, t[1:] + t[:1], t[2:] + t[:2])


def bandes(tris):
    """Bandes couvrant exactement ces triangles (gloutonne) : [(négative, sommets)]."""
    arete = collections.defaultdict(list)
    for i, (a, b, c) in enumerate(tris):
        for x, y, z in ((a, b, c), (b, c, a), (c, a, b)):
            arete[x, y].append((i, z))
    reste, out = set(range(len(tris))), []

    def voisins(i, pris):
        a, b, c = tris[i]
        return sum(any(j in reste and j not in pris and j != i for j, _z in arete.get((y, x), ()))
                   for x, y in ((a, b), (b, c), (c, a)))

    def suite(x, y, pris):
        n = [(voisins(i, pris), i, z) for i, z in arete.get((x, y), ()) if i in reste and i not in pris]
        return min(n)[1:] if n else None

    def pousser(i, r):
        t = tris[i]
        s, pris, neg = list(t[r:] + t[:r]), {i}, False
        while True:
            k = len(s) - 2
            q = suite(s[-1], s[-2], pris) if k % 2 else suite(s[-2], s[-1], pris)
            if not q:
                break
            pris.add(q[0])
            s.append(q[1])
        while True:                                      # vers l'avant : le premier triangle change de sens à chaque pas
            q = suite(s[0], s[1], pris) if neg else suite(s[1], s[0], pris)
            if not q:
                return s, pris, neg
            pris.add(q[0])
            s.insert(0, q[1])
            neg = not neg

    while reste:
        d = {i: voisins(i, ()) for i in reste}
        bas = min(d.values())
        s, pris, neg = max((pousser(i, r) for i in sorted(i for i in reste if d[i] == bas)[:40] for r in range(3)),
                           key=lambda x: len(x[1]))
        reste -= pris
        out.append((neg, s))
    if sorted(map(cle, (t for neg, s in out for t in deplier(s, neg)))) != sorted(map(cle, tris)):
        fail("bandes refaites : triangles différents")
    return out


def polygones(b, o, change=None):
    """Liste de polygones en o, bandes refaites : toujours si change() modifie les triangles, sinon quand c'est plus court."""
    out, p = bytearray(), o
    for deb, fin, _t, tris in blocs_bandes(b, o):
        tris = [x for x in tris if utile(x)]
        w = bandes(change(tris) if change else tris)
        c = bytearray(struct.pack(">H", len(w)))
        for neg, s in w:
            c += struct.pack(">h", -len(s) if neg else len(s)) + b"".join(struct.pack(f">{len(v)}H", *v) for v in s)
        c += bytes(-len(c) % 4)                          # le bloc et la suite restent alignés comme avant
        c = b[deb:deb + 2] + struct.pack(">H", len(c) // 2) + c
        out += b[p:deb] + (c if change or len(c) < fin - deb else b[deb:fin])
        p = fin
    q = p
    while struct.unpack_from(">H", b, q)[0] & 0xFF != 0xFF:
        q += 2
    return bytes(out + b[p:q + 2])


def refaire(x, listes):
    """Fichier .nj gros-boutiste dont les listes {position dans NJCM: octets} sont remplacées ; pointeurs et POF0 refaits."""
    ch, _ = nj.iff_chunks(x)
    if [c[0] for c in ch] != ["NJCM", "POF0"]:
        fail(f"blocs {[c[0] for c in ch]}")
    (_t, p, n), (_u, q, m) = ch
    b, pof = x[p:p + n], nj.pof0_decode(x[q:q + m])
    w = nj.CnkWalker(b, True)
    w.walk_object(0)
    if set(pof) != w.m.pointers:
        fail("POF0 différent des pointeurs lus")
    debuts = sorted({v if isinstance(v, int) else v[1] for v in w.seen} | {n})
    out, ou = bytearray(), {}
    for a, z in zip(debuts, debuts[1:]):
        ou[a] = len(out)
        out += listes.get(a, b[a:z])
        out += bytes(-len(out) % 4)
    for a in pof:
        deb = max(d for d in debuts if d <= a)
        struct.pack_into(">I", out, ou[deb] + a - deb, ou[struct.unpack_from(">I", b, a)[0]])
    pof2 = nj.pof0_encode([ou[max(d for d in debuts if d <= a)] + a - max(d for d in debuts if d <= a) for a in pof])
    return b"NJCM" + struct.pack("<I", len(out)) + bytes(out) + b"POF0" + struct.pack("<I", len(pof2)) + pof2


def njcm(x):
    p, n = next((p, n) for t, p, n in nj.iff_chunks(x)[0] if t == "NJCM")
    return x[p:p + n]


def place(x):
    """Octets pris dans la tranche du joueur (8C1338D4 et suite : toujours arrondi au bloc de 32 suivant)."""
    return (len(njcm(x)) // 32 + 1) * 32


def sommets(x):
    """Listes de sommets d'un modèle GC : première ligne de chaque bloc (type, longueur, base, nombre)."""
    b = njcm(x)
    w = nj.CnkWalker(b, True)
    w.walk_object(0)
    return [b[a:a + 8] for a in sorted(v[1] for v in w.seen if isinstance(v, tuple) and v[0] == "v")]


def controle_petits(petits, tetes, corps, qui):
    """Sept proportions : les têtes, puis le corps. Le jeu les mélange sommet par sommet avec le modèle : mêmes listes, sinon il éclate."""
    n = len(tetes) + 1
    voulu = [sommets(x) for x in (*tetes, corps)]
    if len(petits) != 7 * n or any(sommets(x) != voulu[i % n] for i, x in enumerate(petits)):
        fail(f"{qui} : les petits modèles ne sont pas ceux du corps et des têtes")


def raccourcir(x):
    b = njcm(x)
    w = nj.CnkWalker(b, True)
    w.walk_object(0)
    y = refaire(x, {v[1]: polygones(b, v[1]) for v in w.seen if isinstance(v, tuple) and v[0] == "p"})
    return y if len(njcm(y)) < len(b) else x


def simplifier(x):
    """Retire un sommet, le plus plat : modèle d'un seul objet, une seule liste de sommets (type 41)."""
    b = njcm(x)
    w = nj.CnkWalker(b, True)
    w.walk_object(0)
    vl, pl = ([v[1] for v in w.seen if isinstance(v, tuple) and v[0] == k] for k in "vp")
    h = struct.unpack_from(">I", b, vl[0])[0] if len(vl) == 1 else 0
    if w.stats["objects"] != 1 or len(pl) != 1 or h & 0xFF != 41 or struct.unpack_from(">I", b, vl[0] + 4 * (1 + (h >> 16)))[0] & 0xFF != 0xFF:
        fail("simplification : modèle d'une autre forme")
    base, n = (lambda i: (i & 0xFFFF, i >> 16))(struct.unpack_from(">I", b, vl[0] + 4)[0])
    pos = {base + k: struct.unpack_from(">3f", b, vl[0] + 8 + 24 * k) for k in range(n)}
    blocs = [[t for t in tr if utile(t)] for *_x, tr in blocs_bandes(b, pl[0])]
    sub = lambda p, q: tuple(i - j for i, j in zip(p, q))
    dot = lambda p, q: sum(i * j for i, j in zip(p, q))
    cross = lambda p, q: (p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0])

    def normale(t):
        a, bb, c = (pos[v[0]] for v in t)
        m = cross(sub(bb, a), sub(c, a))
        d = dot(m, m) ** 0.5
        return tuple(i / d for i in m) if d > 1e-9 else None

    choix = []
    for v in pos:
        ev = [(k, t) for k, tr in enumerate(blocs) for t in tr if v in {c[0] for c in t}]
        if not ev or len({k for k, _t in ev}) != 1 or len({c for _k, t in ev for c in t if c[0] == v}) != 1:
            continue                                     # couture de matière ou de texture : on n'y touche pas
        voisins = collections.Counter(c for _k, t in ev for c in t if c[0] != v)
        if any(m != 2 for m in voisins.values()):
            continue                                     # bord du modèle
        for u in voisins:
            garde = [tuple(u if c[0] == v else c for c in t) for _k, t in ev if u[0] not in {c[0] for c in t}]
            avant = {tuple(c for c in t if c[0] != v): normale(t) for _k, t in ev}
            err, ok = 0.0, True
            for t in garde:
                m = normale(t)
                a = avant.get(tuple(c for c in t if c != u))
                if m is None or a is None or dot(m, a) < 0.8:
                    ok = False
                    break
                err = max(err, abs(dot(m, sub(pos[v], pos[u[0]]))))
            if ok:
                choix.append((err, v, u))
    if not choix:
        fail("simplification : plus de sommet à retirer")
    err, v, u = min(choix)
    num = {i: i - (i > v) for i in pos}
    corps = b"".join(b[vl[0] + 8 + 24 * k:vl[0] + 32 + 24 * k] for k in range(n) if base + k != v)
    sommets = struct.pack(">II", h - (6 << 16), (n - 1) << 16 | base) + corps + b[vl[0] + 8 + 24 * n:vl[0] + 12 + 24 * n]

    def change(tris):
        r = [tuple(u if c[0] == v else c for c in t) for t in tris]
        return [tuple((num[c[0]], *c[1:]) for c in t) for t in r if utile(t)]
    return refaire(x, {vl[0]: sommets, pl[0]: polygones(b, pl[0], change)}), err


def alleger(m, say):
    """m : {nom: .nj GC} d'une classe à cheveux. Fait tenir chaque coiffure dans la tranche."""
    def total(i):
        return sum(place(m[k]) for k in ("bdy00", "hed00", f"hai{i:02}", f"cap{i:02}"))
    avant = [total(i) for i in range(10)]
    if max(avant) >= TRANCHE:
        for k in m:
            m[k] = raccourcir(m[k])
        for i in range(10):
            n, pire = 0, 0.0
            while total(i) >= TRANCHE:
                m[f"hai{i:02}"], e = simplifier(m[f"hai{i:02}"])
                n, pire = n + 1, max(pire, e)
            if n:
                say(f"  coiffure {i} : {n} sommets retirés, écart au plus {pire:.3f}")
    say(f"  tranche du joueur : {max(avant)} -> {max(total(i) for i in range(10))} octets au plus, sur {TRANCHE}")
    return m


def smp_rel(x):
    """Petits modèles de la création : arbres d'objets sous la racine, même disposition des deux côtés."""
    f = rel.read_footer(x, True)
    root, pos = rel.read_relocs(x, True)
    w = nj.CnkWalker(x[:f["table"]], True)
    marque = lambda a: w.m.mark(a, 4, 4)
    pointeurs, a = set(pos), root
    while a in pointeurs:
        marque(a)
        liste = w.u32(a)
        for k in range(7):
            marque(liste + 4 * k)
            w.walk_object(w.u32(liste + 4 * k))
        a += 4
    for p in pointeurs - w.m.pointers:                   # la première liste de sommets est en 0, que le parcours prend pour nul
        if x[p:p + 4] == bytes(4) and ("m", p) in w.seen:
            w.walk_vlist(0)
    if (a - root) // 4 not in (2, 6):
        fail(f"smp.rel : {(a - root) // 4} listes")
    if w.m.unknown_bytes() > 0x400:
        fail(f"smp.rel : {w.m.unknown_bytes()} octets de nature inconnue")
    out = bytearray(x)
    w.m.apply(x, 0, out)
    for k in range(f["count"]):
        o = f["table"] + 2 * k
        out[o:o + 2] = x[o:o + 2][::-1]
    out[-0x20:] = struct.pack("<8I", *struct.unpack(">8I", x[-0x20:]))
    if rel.read_relocs(bytes(out), False) != (root, pos):
        fail("smp.rel : relocations différentes")
    return bytes(out)


# ---- tables du GC ------------------------------------------------------------------------------------------------
class Dol:
    def __init__(self, dol, lire):
        self.r = lambda a, n: lire(dol, a, n)

    def u32(self, a, n=1):
        return struct.unpack(f">{n}I", self.r(a, 4 * n))

    def texte(self, a):
        s = b""
        while b"\0" not in s:
            s += self.r(a + len(s), 1)
        return s[:-1].decode("ascii")

    def liste(self, p):
        """{tableau de noms, nombre} -> noms ; 0 -> None"""
        if not p:
            return None
        t, n = self.u32(p, 2)
        return [self.texte(a) for a in self.u32(t, n)]


def modeles(d):
    """Ligne GC de chaque classe : options, listes de noms de textures (cheveux, têtes, corps)."""
    out = {}
    for c in CLASSES:
        a = GC_MODELES + 0x2C * c
        opt = struct.unpack(">8h", d.r(a, 16))
        hai, hed, bdy = d.u32(a + 0x20, 3)
        out[c] = {"opt": opt, "bdy": d.liste(bdy), "hed": [d.liste(p) for p in d.u32(hed, max(opt[3], 1))],
                  "hai": [d.liste(p) for p in d.u32(hai, opt[4])] if hai else None}
    return out


def noms_afs(d, c):
    n, _nom, t = d.u32(GC_PLATEX + 16 * c + 4, 3)
    v = [d.texte(a) for a in d.u32(t, n)]
    if [x[3:] for x in v] != sorted(x[3:] for x in v):
        fail(f"noms de textures de la classe {c} non triés")
    return v


def nom_texture(nom, opt, costume, peau, visage, section):
    """Règle de 8C034B20 (phase 373 : deux chiffres de costume). Sert au contrôle : tout nom demandé doit exister."""
    s = list(nom)
    k = s[4]
    if opt[0] > 0 and s[7] != "0" and k in "bt":
        s[6:8] = f"{costume + 1:02}"
    if opt[1] > 0 and s[8] != "z" and k in "bft":
        s[8] = chr(97 + peau)
    if opt[2] > 0 and s[7] != "0" and k == "f":
        s[7] = str(visage + 1)
    if k == "c":
        s[8] = chr(97 + section)
    return "".join(s)


def controle_noms(c, m, noms):
    """Chaque texture que le jeu peut demander est dans l'archive. Rend les noms jamais demandés."""
    o, vus, manque = m["opt"], set(), set()
    for lst in [m["bdy"], *m["hed"], *(m["hai"] or [])]:
        for nom in lst or ():
            for co in range(max(o[0], 1)):
                for pe in range(max(o[1], 1)):
                    for vi in range(max(o[2], 1)):
                        for se in range(10):
                            x = nom_texture(nom, o, co, pe, vi, se)
                            (vus if x in noms else manque).add(x)
    if manque:
        fail(f"classe {c} : textures absentes {sorted(manque)[:6]}")
    return set(noms) - vus


# ---- fichiers du disque ------------------------------------------------------------------------------------------
def textures(gc_dir, iso, c, noms, k0, say):
    a = afs.read((gc_dir / f"pl{CLASSES[c][0]}tex.afs").read_bytes())
    if len(a) != len(noms):
        fail(f"classe {c} : {len(a)} textures, {len(noms)} noms")
    f = afs.read(iso.read_file("/PSO/PLFTEX.AFS"))
    communes = {n: x for n, x in zip(_noms_dc(iso, 5), f.files) if n.startswith("pxtZc")}
    out, dc = [], 0
    for k, (n, x) in enumerate(zip(noms, a.files)):
        if n in communes:
            out.append(communes[n])
            dc += 1
            continue
        y, _rep = gvm2pvm.convert_gvr(x)
        if y[:4] != b"GBIX":
            fail(f"{n} : pas de GBIX")
        out.append(y[:8] + struct.pack("<I", GBIX + k0 + k) + y[12:])
    say(f"  {len(out)} textures, dont {dc} communes du DC, {sum(map(len, out))} octets")
    return afs.write(afs.AfsArchive(out, afs.DC_HEADER, None))


EXE = None                                               # exécutable du DC, pour les noms de PLFTEX.AFS


def _noms_dc(_iso, ligne):
    u = lambda a, n=1: struct.unpack_from(f"<{n}I", EXE, a - LOAD)
    n, _nom, t = u(DC_PLATEX + 16 * ligne + 4, 3)
    s = lambda a: EXE[a - LOAD:EXE.index(b"\0", a - LOAD)].decode("latin-1")
    return [s(a) for a in u(t, n)]


def fichiers(gc_dir, iso, dol, lire, say=print):
    """{chemin du disque: octets} : fichiers neufs, et PLZSMPNJ.AFS complétée."""
    gc_dir, d, out = pathlib.Path(gc_dir), Dol(dol, lire), {}
    petits, neufs, k0 = afs.read((gc_dir / "plZsmpnj.afs").read_bytes()).files, [], 0
    ligne = modeles(d)
    for c, (g, l) in CLASSES.items():
        say(f"phase 373 : classe {c}, pl{g} du GC -> PL{l}")
        noms = noms_afs(d, c)
        controle_noms(c, ligne[c], noms)
        arc = bml.read((gc_dir / f"pl{g}nj.bml").read_bytes())
        m = {e.name[3:8]: (gc_dir / f"pl{g}{e.name[3:8]}.nj").read_bytes() for e in arc.entries}
        for e in arc.entries:
            if e.payload() != m[e.name[3:8]]:
                fail(f"{e.name} : le paquet et le fichier diffèrent")
        if c in SPECIAUX:
            if sum(map(place, m.values())) >= TRANCHE:
                fail(f"apparence pl{g} : tranche dépassée")
        elif ligne[c]["hai"]:
            m = alleger(m, say)
        elif max(place(m["bdy00"]) + place(m[f"hed{i:02}"]) for i in range(5)) >= TRANCHE:
            fail(f"classe {c} : tranche dépassée")
        for e in arc.entries:
            x, k = nj.convert(m[e.name[3:8]])[0], e.name[3:8]
            out[f"/PSO/PL{l}{k.upper()}.NJ"] = x
            e.name, e.data, e.dsize = f"pl{l}{k}.nj", prs.compress(x), len(x)
        out[f"/PSO/PL{l}NJ.BML"] = bml.write(arc, False)
        out[f"/PSO/PL{l}SMP.REL"] = smp_rel((gc_dir / f"pl{g}smp.rel").read_bytes())
        if len(out[f"/PSO/PL{l}SMP.REL"]) > 0x44000:
            fail("smp.rel : plus grand que le tampon de 8C09B82C")
        out[f"/PSO/PL{l}TEX.AFS"] = textures(gc_dir, iso, c, noms, k0, say)
        k0 += len(noms)
        p, n = PETITS_GC[c]
        controle_petits(petits[p:p + n], [m[f"hed{i:02}"] for i in range(max(ligne[c]["opt"][3], 1))], m["bdy00"], f"classe {c}")
        neufs += [nj.convert(x)[0] for x in petits[p:p + n]]
    z = afs.read(iso.read_file("/PSO/PLZSMPNJ.AFS"))
    if len(z) != PETITS_DC:
        fail(f"PLZSMPNJ.AFS : {len(z)} entrées")
    return out, {"PSO/PLZSMPNJ.AFS": afs.write(afs.AfsArchive(z.files + neufs, afs.DC_HEADER, None))}


# ---- tables du jeu -----------------------------------------------------------------------------------------------
def source(exe, dol, lire):
    d = Dol(dol, lire)
    u = lambda a, n=1: struct.unpack_from(f"<{n}I", exe, a - LOAD)
    ligne, L = modeles(d), []
    vide = lambda x: f"(void *)0x{x:X}" if isinstance(x, int) else f"(void *){x}"
    q = lambda s: f'"{s}"'

    def table(nom, v, large=8):
        L.append(f"void *{nom}[{len(v)}] = {{")
        L.extend("    " + ", ".join(vide(x) for x in v[i:i + large]) + "," for i in range(0, len(v), large))
        L.append("};")

    def liste(nom, v):
        table(nom + "_n", [q(x) for x in v], 5)
        table(nom, [nom + "_n", len(v)])
        return nom
    mod, pla, smp, pk = (list(u(a, n)) for a, n in ((DC_MODELES, 14 * 11), (DC_PLATEX, 14 * 4), (DC_SMP, 14), (DC_BML, 14)))
    pti, tai, nb, ba = (list(u(a, 14)) for a in (DC_PTINFO, DC_TAILLES, DC_NOMBRES, DC_BASES))
    base, chv, tampons = PETITS_DC, [], []
    for rang, (c, (_g, l)) in enumerate(CLASSES.items()):
        m, o = ligne[c], ligne[c]["opt"]
        f = lambda k: f"pl{l}{k}.nj"
        hed = [f(f"hed{i:02}") for i in range(max(o[3], 1))]
        nh, nc = (5, 10) if c in SPECIAUX else (1, 1)     # tables remplies de la même entrée
        table(f"hed{l}", [q(x) for x in hed] * nh, 5)
        table(f"hedt{l}", [liste(f"hedt{l}{i}", x) if x else 0 for i, x in enumerate(m["hed"])] * nh)
        corps = [f("bdy00")]
        if m["hai"]:
            hai, cap = ([f(f"{k}{i:02}") for i in range(o[4])] for k in ("hai", "cap"))
            table(f"hai{l}", [q(x) for x in hai] * nc, 5)
            if c in SPECIAUX:
                cap = []
            else:
                table(f"cap{l}", [q(x) for x in cap], 5)
            table(f"hait{l}", [liste(f"hait{l}{i}", x) if x else 0 for i, x in enumerate(m["hai"])] * nc)
            corps += cap + hai
        table(f"paquet{l}_n", [q(x) for x in corps + hed] + [0], 5)
        table(f"paquet{l}", [q(f"pl{l.lower()}nj.bml"), f"paquet{l}_n", f"(paquet{l}_n + {len(corps + hed)})", len(corps + hed)])
        h = struct.unpack("<4I", struct.pack("<8h", *o))
        mod += [*h, *((f"hai{l}", f"cap{l}" if cap else 0) if m["hai"] else (0, 0)), f"hed{l}", q(f("bdy00")),
                f"hait{l}" if m["hai"] else 0, f"hedt{l}", liste(f"bdyt{l}", m["bdy"])]
        noms = noms_afs(d, c)
        table(f"noms{l}", [q(x) for x in noms], 6)
        pla += [PARTITION + rang, len(noms), q(f"PL{l}TEX.AFS"), f"noms{l}"]
        smp.append(q(f"pl{l}smp.rel"))
        pk.append(f"paquet{l}")
        tampons.append(f"unsigned long tampon{l}[{len(noms) // 2 + 32}];")
        pti.append(f"tampon{l}")
        tai.append(len(noms))
        nb.append(PETITS_GC[c][1] // 7)
        ba.append(base)
        base += PETITS_GC[c][1]
    a = DC_CHEVEUX
    while exe[a - LOAD] < 0x80:
        chv += u(a, 4)
        a += 16
    a, n = GC_CHEVEUX, 0
    while (k := d.r(a, 4))[0] < 0x80:
        if k[0] >= 9:
            p, x, y = d.u32(a + 4, 3)
            if x or y or not p:
                fail("cheveux : corde inattendue")
            *amp, t = d.u32(p, 5)
            os = []
            while struct.unpack(">i", d.r(t, 4))[0] >= 0:
                os += d.u32(t, 4)
                t += 16
            if len(os) // 4 > 8:
                fail("cheveux : plus de 8 os")
            table(f"os{n}", os + [0xFFFFFFFF, 0, 0, 0], 4)
            table(f"chev{n}", [*amp, f"os{n}"])
            chv += [struct.unpack("<I", k)[0], f"chev{n}", 0, 0]
            n += 1
        a += 16
    chv += [0xFFFFFFFF, 0, 0, 0]
    L += tampons + [f"unsigned long ext373_petits[{base // 2 + 32}];", f"long ext373_nombre = {base};"]
    for nom, v in (("ext373_modeles", mod), ("ext373_platex", pla), ("ext373_smp", smp), ("ext373_bml", pk), ("ext373_ptinfo", pti),
                   ("ext373_tailles", tai), ("ext373_nombres", nb), ("ext373_bases", ba), ("ext373_cheveux", chv)):
        table(nom, v)
    return ("// Généré par tools/dc/modeles373.py (phase 373) à partir des disques : dossier de travail, jamais versionné.\n"
            'extern "C" {\n' + "\n".join(L) + "\n}\n")


if __name__ == "__main__":
    raise SystemExit(__doc__)
