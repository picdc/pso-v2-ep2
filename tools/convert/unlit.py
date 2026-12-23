"""Nœuds « sans lumière » d'un modèle Chunk (.nj) : sommets à normale (type 0x29) réécrits en sommets colorés (0x23, blanc).

Le dessin « Easy » du jeu DC éclaire tout sommet qui a une normale, même si la bande porte le drapeau « sans lumière » :
essai en mémoire, phase 335 (docs/dc/495-terminaux.md). Sans normale, la texture garde sa couleur, comme sur GC.
La réécriture se fait sur place (quatre mots par sommet au lieu de six) : aucun pointeur ne bouge.
"""
import struct

VN, D8, END = 0x29, 0x23, 0xFF
IGNORE_LIGHT = 0x01


def _strips(d, p):
    """Drapeaux des bandes d'une liste de polygones."""
    out = []
    while True:
        h, = struct.unpack_from("<H", d, p)
        t = h & 0xFF
        if t == END:
            return out
        if t < 8:
            p += 2
        elif t < 16:
            p += 4
        else:
            if t >= 0x40:
                out.append(h >> 8)
            p += 4 + 2 * struct.unpack_from("<H", d, p + 2)[0]


def convert(nj):
    """(données, nombre de nœuds changés) ; un nœud éclairé, ou en partie éclairé, ne change pas."""
    d, base = bytearray(nj), nj.index(b"NJCM") + 8
    u = lambda a: struct.unpack_from("<I", d, base + a)[0]                    # noqa: E731
    done = 0
    todo = [0]
    while todo:
        o = todo.pop()
        m, child, brother = u(o + 4), u(o + 0x2C), u(o + 0x30)
        todo += [x for x in (child, brother) if x]
        if not m or not u(m) or not u(m + 4):
            continue
        flags = _strips(d, base + u(m + 4))
        if not flags or not all(f & IGNORE_LIGHT for f in flags):
            continue
        v = u(m)
        head, span = u(v), u(v + 4)
        n = span >> 16
        if head & 0xFF != VN:
            continue
        if head >> 16 != 6 * n + 1 or u(v + 4 + 4 * (head >> 16)) & 0xFF != END:
            raise ValueError("sommets : un seul morceau attendu")
        new = struct.pack("<2I", (4 * n + 1) << 16 | head & 0xFF00 | D8, span)
        for i in range(n):
            new += bytes(d[base + v + 8 + 24 * i:base + v + 20 + 24 * i]) + b"\xff" * 4
        new += struct.pack("<I", END)
        d[base + v:base + v + len(new)] = new
        done += 1
    return bytes(d), done
