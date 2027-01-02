"""Alignement des couleurs dans les listes de polygones Ninja Chunk (phase 484, docs/dc/630-gel-console.md).

Un bloc matériau (types 16 à 31) porte ses couleurs juste après ses quatre octets d'en-tête. `njCnkSetMaterial` et
`njCnkDirectPlist` les lisent par mots de 32 bits : le bloc doit commencer à un multiple de 4, avec un mot nul (0x0000) devant lui
s'il le faut. Sinon une vraie SH-4 lève une exception (0xE0) et le jeu s'arrête. Flycast ordinaire ne le voit pas.

Phase 503 (docs/dc/649-garde-fous-alignement.md) : le même contrôle s'étend à ce que le jeu lit aussi par mots dans nos fichiers
convertis : nœuds, modèles et listes de sommets d'un arbre NJCM (multiple de 4), listes de polygones (adresse paire), table et
clés d'un mouvement NMDM ou NCAM (multiple de 4), pointeurs relogés d'un .rel (pas de cible impaire hors texte).
Règle de choix : chaque contrôle donne 0 faute sur le disque d'origine.

  python3 -I tools/convert/alignement.py IMAGE.gdi|IMAGE.cdi|FICHIER...   # liste les fautes ; code 1 s'il y en a
"""
import pathlib
import struct
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
    __package__ = "convert"
    import convert                                      # noqa: F401
from . import afs, bml, gsl, njm, prs, rel                   # noqa: E402

FIN = 0xFF


def materiaux(d, o, base=0):
    """[(position du bloc, type)] des matériaux de la liste en o, ou None si ce n'est pas une liste ; base : début du bloc aligné."""
    res, n = [], len(d)
    for _ in range(200000):
        if o + 2 > n:
            return None
        t = d[o]
        if t == FIN:
            return res
        if t < 8:
            o += 2
        elif t < 16:
            o += 4
        elif 16 <= t < 32 or 56 <= t <= 58 or 64 <= t <= 75:
            if o + 4 > n:
                return None
            if t < 32:
                res.append((o - base, t))
            o += 4 + 2 * struct.unpack_from("<H", d, o + 2)[0]
        else:
            return None
    return None


def _arbre(d, base, autres=None):
    """Positions des listes de polygones d'un bloc NJCM (arbre d'objets en base).
    autres (phase 503) : reçoit (position dans d, nature) pour un nœud, un modèle ou une liste de sommets qui n'est pas à un
    multiple de 4, et pour une liste de polygones à une adresse impaire. Le jeu les lit par mots de 32 ou de 16 bits."""
    vus, todo, res = set(), [0], set()
    lim = len(d) - base
    autres = [] if autres is None else autres
    while todo:
        x = todo.pop()
        if x in vus or x + 0x34 > lim:
            continue
        vus.add(x)
        if x & 3:
            autres.append((base + x, "nœud"))
            continue
        m, f, s = (struct.unpack_from("<I", d, base + x + k)[0] for k in (4, 0x2C, 0x30))
        todo += [y for y in (f, s) if y]
        if m and m + 8 <= lim:
            if m & 3:
                autres.append((base + m, "modèle"))
                continue
            v, p = struct.unpack_from("<II", d, base + m)
            if v and v < lim and v & 3:
                autres.append((base + v, "sommets"))
            if p and p < lim:
                if p & 1:
                    autres.append((base + p, "polygones"))
                else:
                    res.add(p)
    return res


def _mouvement(d, base, taille):
    """[(position dans d, nature)] d'un bloc NMDM ou NCAM : la table des nœuds et les clés sont lues par mots de 32 bits
    (8C0C4854 motion_player_set_track_evaluators et les interpolations). None si le type n'est pas décrit par njm.py."""
    if taille < 12:
        return None
    md, _n, mtype, inp = struct.unpack_from("<IIHH", d, base)
    try:
        nel = len(njm._elems(mtype, inp))
    except njm.NjmError:
        return None
    if md >= taille or not nel:
        return None
    if md & 3:
        return [(base + md, "table de mouvement")]
    res, o = [], md
    while o + 8 * nel <= taille:
        w = struct.unpack_from(f"<{2 * nel}I", d, base + o)
        ptrs, cnts = w[:nel], w[nel:]
        if any(q >= taille for q in ptrs) or any(c > 0x10000 for c in cnts) or any(bool(q) != bool(c) for q, c in zip(ptrs, cnts)):
            break
        res += [(base + q, "clés de mouvement") for q in ptrs if q & 3]
        o += 8 * nel
    return res


def _texte(d, o):
    s = d[o:o + 64].split(b"\0")[0]
    return len(s) >= 2 and all(32 <= c < 127 for c in s)


def _rel_cibles(d):
    """(pointeurs, fautes, noms) d'un .rel DC. Faute : un pointeur relogé vers une adresse impaire qui n'est pas du texte.
    Le disque d'origine n'a aucune cible impaire ; ses seules cibles non multiples de 4 sont paires (tables de 16 bits).
    noms : cibles de texte non alignées. Le jeu lit un nom octet par octet : ce n'est pas une faute, mais SEGA les aligne."""
    try:
        racine, relocs = rel.read_relocs(d, False)
    except Exception:                                   # noqa: BLE001 : pas un .rel
        return 0, [], 0
    if not relocs or max(relocs) + 4 > len(d):
        return 0, [], 0
    res, noms = [(racine, "racine de .rel")] if racine & 3 else [], 0
    for p in relocs:
        c = struct.unpack_from("<I", d, p)[0]
        if c & 3 and c < len(d):
            if _texte(d, c):
                noms += 1
            elif c & 1:
                res.append((p, "pointeur de .rel impair"))
    return len(relocs), res, noms


def _rel(d):
    """Positions des listes de polygones d'un .rel DC : deux pointeurs relogés de suite, sommets puis polygones."""
    try:
        _root, relocs = rel.read_relocs(d, False)
    except Exception:                                   # noqa: BLE001 : pas un .rel
        return set()
    rs, res = set(relocs), set()
    for p in rs:
        if p + 8 <= len(d) and p + 4 in rs:
            v, q = struct.unpack_from("<II", d, p)
            if v + 4 <= len(d) and q + 2 <= len(d) and 32 <= d[v] <= 50:
                res.add(q)
    return res


def fautes(d, autres=None):
    """(matériaux vus, [(position dans d, type)] des blocs mal alignés) d'un contenu décompressé."""
    total, res, i = 0, [], d.find(b"NJCM")
    while i >= 0:
        if not i & 3:
            for p in _arbre(d, i + 8, autres):
                m = materiaux(d, i + 8 + p, i + 8) or []
                total += len(m)
                res += [(i + 8 + o, t) for o, t in m if o & 3]
        i = d.find(b"NJCM", i + 4)
    for p in _rel(d):
        m = materiaux(d, p) or []
        total += len(m)
        res += [(o, t) for o, t in m if o & 3]
    return total, sorted(set(res))


def structure(d, rel_aussi=False):
    """Phase 503 (docs/dc/649) : (éléments contrôlés, [(position, nature)] des fautes, noms non alignés) d'un contenu décompressé.
    Arbres NJCM (nœuds, modèles, sommets, polygones), mouvements NMDM et NCAM, pointeurs d'un .rel (si rel_aussi)."""
    autres, vus, noms = [], 0, 0
    fautes(d, autres)
    vus += d.count(b"NJCM")
    for tag in (b"NMDM", b"NCAM"):
        i = d.find(tag)
        while i >= 0:
            if not i & 3 and i + 8 <= len(d):
                taille = min(struct.unpack_from("<I", d, i + 4)[0], len(d) - i - 8)
                m = _mouvement(d, i + 8, taille)
                if m is not None:
                    vus += 1
                    autres += m
            i = d.find(tag, i + 4)
    if rel_aussi:
        n, f, noms = _rel_cibles(d)
        vus += n
        autres += f
    return vus, sorted(set(autres)), noms


def contenus(nom, d):
    """(nom, octets) du fichier et de tout ce qu'il contient (BML, AFS, GSL, PRS), archives dans les archives comprises."""
    yield nom, d
    bas = nom.lower()
    if bas.endswith(".bml"):
        for e in bml.read(d).entries:
            yield f"{nom}:{e.name}", e.payload()
    elif bas.endswith(".gsl"):
        for e in gsl.read(d):
            yield from contenus(f"{nom}:{e.name}", bytes(e.payload()))
    elif bas.endswith(".afs"):
        for i, e in enumerate(afs.read(d).files):
            yield f"{nom}:{i}", e
            try:
                yield f"{nom}:{i}(prs)", prs.decompress(e)
            except Exception:                           # noqa: BLE001
                pass
    elif bas.endswith(".prs"):
        try:
            yield nom + "(prs)", prs.decompress(d)
        except Exception:                               # noqa: BLE001
            pass


def controle(fichiers):
    """{nom: (matériaux, fautes)} pour les contenus qui ont des matériaux."""
    return controle_tout(fichiers)[0]


def controle_tout(fichiers):
    """({nom: (matériaux, fautes)}, {nom: (éléments, fautes de structure, noms non alignés)})."""
    res, st = {}, {}
    for nom, d in fichiers:
        for n, b in contenus(nom, d):
            b = bytes(b)
            t, f = fautes(b)
            if t:
                res[n] = (t, f)
            bas = n.lower()
            # Un conteneur (BML, GSL, AFS) porte des morceaux compressés : on ne juge que ses contenus.
            if bas.endswith((".bml", ".gsl", ".afs")):
                continue
            v, s, noms = structure(b, ".rel" in bas)
            if v:
                st[n] = (v, s, noms)
    return res, st


def fichiers_gdi(gdi):
    """(chemin, octets) de chaque fichier de la piste 3."""
    import importlib.util
    s = importlib.util.spec_from_file_location("gdi_build", pathlib.Path(__file__).resolve().parents[1] / "dc/gdi_build.py")
    g = importlib.util.module_from_spec(s)
    s.loader.exec_module(g)
    iso = g.open_image(gdi)
    for chemin in sorted(iso.files):
        if not chemin.lower().endswith((".sfd", ".adx", ".adp")):
            yield chemin, bytes(iso.read_file(chemin))


def main():
    res, st = {}, {}
    for a in sys.argv[1:]:
        p = pathlib.Path(a)
        r, s = controle_tout(fichiers_gdi(a) if p.suffix.lower() in (".gdi", ".cdi") else [(p.name, p.read_bytes())])
        res |= r
        st |= s
    n = sum(len(f) for _t, f in res.values())
    ns = sum(len(f) for _v, f, _n in st.values())
    for nom, (v, f, _noms) in sorted(st.items()):
        if f:
            print(f"{nom} : {len(f)} faute(s) de structure, première en 0x{f[0][0]:X} ({f[0][1]})")
    for nom, (t, f) in sorted(res.items()):
        if f:
            print(f"{nom} : {len(f)} sur {t}, premier en 0x{f[0][0]:X} (type {f[0][1]})")
    print(f"{len(st)} contenus, {sum(v for v, _f, _n in st.values())} arbres, mouvements et pointeurs de .rel, {ns} mal alignés ; "
          f"{sum(x for _v, _f, x in st.values())} noms de .rel non alignés (lus octet par octet, notés seulement)")
    print(f"{len(res)} modèles ou cartes, {sum(t for t, _f in res.values())} matériaux, {n} mal alignés")
    sys.exit(n + ns > 0)


if __name__ == "__main__":
    main()
