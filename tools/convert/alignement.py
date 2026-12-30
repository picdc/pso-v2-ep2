"""Alignement des couleurs dans les listes de polygones Ninja Chunk (phase 484, docs/dc/630-gel-console.md).

Un bloc matériau (types 16 à 31) porte ses couleurs juste après ses quatre octets d'en-tête. `njCnkSetMaterial` et
`njCnkDirectPlist` les lisent par mots de 32 bits : le bloc doit commencer à un multiple de 4, avec un mot nul (0x0000) devant lui
s'il le faut. Sinon une vraie SH-4 lève une exception (0xE0) et le jeu s'arrête. Flycast ordinaire ne le voit pas.

  python3 -I tools/convert/alignement.py IMAGE.gdi|FICHIER...        # liste les fautes ; code 1 s'il y en a
"""
import pathlib
import struct
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
    __package__ = "convert"
    import convert                                      # noqa: F401
from . import afs, bml, gsl, prs, rel                        # noqa: E402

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


def _arbre(d, base):
    """Positions des listes de polygones d'un bloc NJCM (arbre d'objets en base)."""
    vus, todo, res = set(), [0], set()
    lim = len(d) - base
    while todo:
        x = todo.pop()
        if x in vus or x + 0x34 > lim or x & 3:
            continue
        vus.add(x)
        m, f, s = (struct.unpack_from("<I", d, base + x + k)[0] for k in (4, 0x2C, 0x30))
        todo += [y for y in (f, s) if y]
        if m and m + 8 <= lim:
            p = struct.unpack_from("<I", d, base + m + 4)[0]
            if p and p < lim:
                res.add(p)
    return res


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


def fautes(d):
    """(matériaux vus, [(position dans d, type)] des blocs mal alignés) d'un contenu décompressé."""
    total, res, i = 0, [], d.find(b"NJCM")
    while i >= 0:
        if not i & 3:
            for p in _arbre(d, i + 8):
                m = materiaux(d, i + 8 + p, i + 8) or []
                total += len(m)
                res += [(i + 8 + o, t) for o, t in m if o & 3]
        i = d.find(b"NJCM", i + 4)
    for p in _rel(d):
        m = materiaux(d, p) or []
        total += len(m)
        res += [(o, t) for o, t in m if o & 3]
    return total, sorted(set(res))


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
    res = {}
    for nom, d in fichiers:
        for n, b in contenus(nom, d):
            t, f = fautes(bytes(b))
            if t:
                res[n] = (t, f)
    return res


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
    res = {}
    for a in sys.argv[1:]:
        p = pathlib.Path(a)
        res |= controle(fichiers_gdi(a) if p.suffix == ".gdi" else [(p.name, p.read_bytes())])
    n = sum(len(f) for _t, f in res.values())
    for nom, (t, f) in sorted(res.items()):
        if f:
            print(f"{nom} : {len(f)} sur {t}, premier en 0x{f[0][0]:X} (type {f[0][1]})")
    print(f"{len(res)} modèles ou cartes, {sum(t for t, _f in res.values())} matériaux, {n} mal alignés")
    sys.exit(n > 0)


if __name__ == "__main__":
    main()
