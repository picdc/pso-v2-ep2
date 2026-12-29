"""Phase 383 (docs/dc/620-brouillards-ep2.md) : zones de brouillard de la Jungle Est, de la Tour et des Fonds marins.

Les objets 0x07 (TObjFogCollision) des d.dat du GC changent le brouillard quand le joueur est dans leur rayon. Leurs entrées (69 à
107) dépassent la table du DC, qui en a 64 : elles vont dans des places jamais remplies de FOGENTRY.DAT et FOGENTRY_A.DAT (Ultimate).
Les deux reçoivent les mêmes : le GC ne lit fogentry_a.dat que hors de l'épisode 2 (80309A6C), et la mesure en Ultimate le confirme.

GC : brouillard linéaire, de `début` (+0xC) à `fin` (+8). DC : au plus 8 clés (indice, densité) dans la table du PVR, qui suit 1/profondeur."""
import functools
import pathlib
import struct

SIZE, COUNT = 0x40, 64
FILES, SOURCE = ("FOGENTRY.DAT", "FOGENTRY_A.DAT"), "fogentry.dat"
EMPTY = 47                                  # entrée par défaut du disque : les places libres lui sont identiques
# entrée du GC -> place du DC. 57 est prise par ext/zone354 ; 62 et 63 par le code du jeu (photon blasts).
PLACES = {69: 53, 76: 54, 78: 55, 79: 56,                    # Jungle Est ; Tour
          101: 48, 102: 49, 103: 51, 105: 52, 106: 58, 107: 59}      # Fonds marins : haut (101 à 103), bas
KEYS = 8


def depth(j, far):
    """Profondeur de la case j (0 à 127) de la table du PVR : far à 127, far / 2 à 111, far / 4 à 95."""
    i = 127 - j
    return far / ((1 << (i >> 4)) * (1 + (i & 15) / 16))


def keys(start, end):
    """[(indice, densité)] : la droite du GC en 8 clés au plus, écart le plus grand réduit au minimum. Fin du brouillard : case 127."""
    want = [min(1.0, max(0.0, (depth(j, end) - start) / (end - start))) for j in range(128)]

    @functools.lru_cache(None)
    def gap(a, b):
        return max((abs(want[a] + (want[b] - want[a]) * (j - a) / (b - a) - want[j]) for j in range(a + 1, b)), default=0.0)
    best = {0: (0.0, (0,))}
    for _ in range(KEYS - 1):
        new = dict(best)
        for a, (e, path) in best.items():
            for b in range(a + 1, 128):
                x = max(e, gap(a, b))
                if b not in new or x < new[b][0]:
                    new[b] = (x, path + (b,))
        best = new
    return [(j, want[j]) for j in best[127][1]]


def entry(gc):
    """Entrée du GC (0x40 octets, gros-boutiste) -> entrée du DC."""
    _mode, color, end, start, speed = struct.unpack_from(">2I3f", gc)
    if any(struct.unpack_from(">f", gc, o)[0] for o in (0x20, 0x28)):
        raise SystemExit("brouillard animé : pas de règle pour le DC")
    if not start < end:
        raise SystemExit(f"brouillard : début {start}, fin {end}")
    k = keys(start, end)
    pad = [0] * (KEYS - len(k))
    return struct.pack("<2I2f2I8f8B", 1, color & 0xFFFFFF, end, speed, 0, len(k), *[v for _j, v in k], *pad, *[j for j, _v in k], *pad)


def table(dc, gc):
    """Table du disque DC, avec les entrées de PLACES. Refuse une place déjà remplie."""
    if len(dc) != SIZE * COUNT:
        raise SystemExit(f"FOGENTRY : {len(dc)} octets")
    out = bytearray(dc)
    for src, dst in PLACES.items():
        if dc[dst * SIZE:(dst + 1) * SIZE] != dc[EMPTY * SIZE:(EMPTY + 1) * SIZE]:
            raise SystemExit(f"FOGENTRY : la place {dst} sert déjà")
        out[dst * SIZE:(dst + 1) * SIZE] = entry(gc[src * SIZE:(src + 1) * SIZE])
    return bytes(out)


def rule(rec):
    """Objet 0x07 du GC, réécrit sur place pour le DC. False : son entrée n'est pas portée."""
    n, = struct.unpack_from("<i", rec, 0x34)
    if n not in PLACES:                     # les entrées de l'épisode 1 n'apparaissent pas dans ces fichiers
        return False
    struct.pack_into("<i", rec, 0x34, PLACES[n])
    return True


def configure(gc, zone154):
    before = zone154.PATCH_FILES

    def patch(iso, say):
        out = dict(before(iso, say)) if before else {}
        for dc in FILES:
            if f"PSO/{dc}" in out:
                raise SystemExit(f"{dc} : déjà changé par la chaîne")
            out[f"PSO/{dc}"] = table(iso.read_file(f"/PSO/{dc}"), (pathlib.Path(gc) / SOURCE).read_bytes())
        say(f"brouillards du GC : entrées {', '.join(f'{a} -> {b}' for a, b in PLACES.items())} (Normal et Ultimate)")
        return out
    zone154.PATCH_FILES = patch
