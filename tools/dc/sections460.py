#!/usr/bin/env python3
"""Phase 460 (docs/dc/600-butin-par-classe-etude.md) : rares de l'épisode 2 rangés par classe selon la Section ID.

  --butin-sections classe  défaut : trois sections HU, trois RA, trois FO, une mixte
  --butin-sections gc      les sections du GC, comme avant la phase 460

Échange strict : pour chaque difficulté et chaque monstre, les dix cases du GC (objet et taux) changent de section, rien d'autre.
Même chose pour les caisses, zone par zone, à nombre de rares constant par section. Seule ITEMRT.AFS change (entrées 40 à 79).
Le taux de lâcher par monstre (ItemPT) doit être le même dans les dix sections : contrôlé, refus sinon.

tools/dc/zone216.py appelle configure() : option retirée de la ligne de commande, choix écrit dans WORK/sections.json.
"""
import collections
import json
import pathlib
import struct
import sys

OPTION, CHOIX, DEFAUT = "--butin-sections", ("classe", "gc"), "classe"
RAW = DEFAUT
SECTIONS = ("Viridia", "Greennill", "Skyly", "Bluefull", "Purplenum", "Pinkal", "Redria", "Oran", "Yellowboze", "Whitill")
CLASSES = "RRHHRFFHFM"                                  # M : mixte (Whitill)
MONSTRES, CAISSES, TOURS = 0x65, 30, 40
BITS = {"H": 1, "R": 2, "F": 4}
# type d'arme -> classe, pour les armes que plusieurs classes peuvent porter (règle de l'épisode 1, dépôt solo)
TYPES = {1: "sabre", 6: "pistolet", **{t: "H" for t in (2, 3, 4, 5, 0x0D, 0x0E, 0x0F, 0x10, 0x11)},
         **{t: "R" for t in (7, 8, 9)}, **{t: "F" for t in (0x0A, 0x0B, 0x0C)},
         **{t: "H" for t in (0x20, 0x27, 0x29, 0x2F, 0x36, 0x3A, 0x3B, 0x3F, 0x40, 0x50, 0x5E, 0x69)},
         **{t: "R" for t in (0x12, 0x13, 0x14, 0x15, 0x1E, 0x26, 0x42, 0x44, 0x45, 0x46, 0x49, 0x4C, 0x4E, 0x65, 0x6A, 0x6B, 0x6C)},
         **{t: "F" for t in (0x1D, 0x25, 0x2C, 0x51, 0x56, 0x5B, 0x5C)}}


def fail(msg):
    raise SystemExit(f"sections460 : {msg}")


def set_choice(value):
    global RAW
    if value not in CHOIX:
        raise SystemExit(f"{OPTION} {value!r} : {' ou '.join(CHOIX)} attendu")
    RAW = value


def take(argv):
    """Retire l'option de argv ; rend sa valeur, None si absente."""
    out, found, i = [], [], 0
    while i < len(argv):
        a = argv[i]
        if a == OPTION:
            if i + 1 >= len(argv):
                raise SystemExit(f"{OPTION} : valeur manquante")
            found.append(argv[i + 1])
            i += 1
        elif a.startswith(OPTION + "="):
            found.append(a.partition("=")[2])
        else:
            out.append(a)
        i += 1
    if len(found) > 1:
        raise SystemExit(f"{OPTION} donnée {len(found)} fois : {found}")
    argv[:] = out
    return found[0] if found else None


def configure(work, argv=None):
    v = take(sys.argv if argv is None else argv)
    set_choice(DEFAUT if v is None else v)
    d = {"option": RAW, "sections": dict(zip(SECTIONS, CLASSES)) if RAW == "classe" else None}
    (pathlib.Path(work) / "sections.json").write_text(json.dumps(d, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"phase 460 : rares de l'épisode 2 par section : {RAW}")
    return d


# --- tables -------------------------------------------------------------------------------------------------------------
def _racine(f):
    return struct.unpack_from("<I", f, len(f) - 16)[0]


def lire_rt(f):
    """({monstre: 4 octets (taux, code)}, [(zone, 4 octets)]) d'une entrée ItemRT au format V2."""
    m, n, a, b = struct.unpack_from("<4I", f, _racine(f))
    cases = {k: f[m + 4 * k:m + 4 * k + 4] for k in range(MONSTRES) if f[m + 4 * k]}
    return cases, [(f[a + k], f[b + 4 * k:b + 4 * k + 4]) for k in range(n) if f[b + 4 * k]]


def ecrire_rt(f, cases, caisses):
    m, n, a, b = struct.unpack_from("<4I", f, _racine(f))
    if len(caisses) > n:
        fail(f"{len(caisses)} rares de caisse, {n} places")
    out = bytearray(f)
    for k in range(MONSTRES):
        out[m + 4 * k:m + 4 * k + 4] = cases.get(k, bytes(4))
    for k in range(n):
        zone, c = caisses[k] if k < len(caisses) else (0xFF, bytes(4))
        out[a + k] = zone
        out[b + 4 * k:b + 4 * k + 4] = c
    return bytes(out)


def taux_monstres(f):
    """Taux de lâcher par monstre (0x64 octets) d'une entrée ItemPT."""
    o = struct.unpack_from("<I", f, _racine(f) + 7 * 4)[0]
    return f[o:o + 0x64]


# --- choix --------------------------------------------------------------------------------------------------------------
class Armes:
    """Classe d'un objet, d'après l'ItemPMT de l'image."""

    def __init__(self, P, pmt):
        self.idx, self.memo = P._code_index(P.parse(pmt, False)), {}

    def permises(self, c):
        u = self.idx[tuple(c)]["usability"]
        return "".join(k for k, b in BITS.items() if u & b)

    def classe(self, c):
        """H, R, F ; sabre ou pistolet ; N : ni arme ni classe."""
        c = bytes(c)
        if c not in self.memo:
            if c[0]:
                self.memo[c] = "N"
            else:
                p = self.permises(c)
                self.memo[c] = p if len(p) == 1 else TYPES.get(c[1], p[:1]) or fail(f"arme {c.hex()} : aucune classe")
        return self.memo[c]

    def cout(self, c, s):
        """0 : arme de la classe s ; plus haut : moins utile. Cent fois le rang, pour départager."""
        k = self.classe(c)
        if s == "M":
            return 100 if k == "N" else 200
        if k == s:
            return 0
        if k == "N":
            return 200
        if k in ("sabre", "pistolet"):
            return 100 if (k, s) in (("sabre", "H"), ("pistolet", "R")) and s in self.permises(c) else 300
        return 600 if s in self.permises(c) else 1000


def affecter(couts):
    """Affectation de coût minimal (méthode hongroise), entiers : colonne de chaque ligne. Déterministe."""
    n, inf = len(couts), 1 << 60
    u, v, p, way = [0] * (n + 1), [0] * (n + 1), [0] * (n + 1), [0] * (n + 1)
    for i in range(1, n + 1):
        p[0], j0, minv, used = i, 0, [inf] * (n + 1), [False] * (n + 1)
        while True:
            used[j0] = True
            i0, delta, j1, ligne = p[j0], inf, 0, couts[p[j0] - 1]
            for j in range(1, n + 1):
                if not used[j]:
                    cur = ligne[j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j], way[j] = cur, j0
                    if minv[j] < delta:
                        delta, j1 = minv[j], j
            for j in range(n + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if not p[j0]:
                break
        while j0:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
    out = [0] * n
    for j in range(1, n + 1):
        out[p[j] - 1] = j - 1
    return out


def armes_de(armes, dix, taux, sections):
    """Codes des armes de classe joignables (taux non nul) dans ces sections, pour une difficulté."""
    out = set()
    for s in sections:
        cases, caisses = dix[s]
        out |= {c[1:] for k, c in cases.items() if k < len(taux) and taux[k]} | {c[1:] for _z, c in caisses}
    return {c for c in out if armes.classe(c) in BITS}


def echanger(armes, dix, prime):
    """Une difficulté : dix (cases, caisses) -> dix (cases, caisses), les mêmes objets rangés par classe."""
    def cout(c, s, reste):
        k = CLASSES[s]
        return armes.cout(c, k) - (prime[c, k] if armes.classe(c) == k else 0) + (0 if reste else 1)
    cases = [dict() for _ in dix]
    for k in range(MONSTRES):
        ligne = [d[0].get(k) for d in dix]
        if any(ligne):
            for i, j in enumerate(affecter([[401 if c is None else cout(c[1:], s, i == s) for s in range(10)]
                                            for i, c in enumerate(ligne)])):
                if ligne[i]:
                    cases[j][k] = ligne[i]
    caisses = [[] for _ in dix]
    for z in sorted({z for d in dix for z, _c in d[1]}):
        lot = [(s, c) for s, d in enumerate(dix) for y, c in d[1] if y == z]
        places = [s for s, _c in lot]                    # chaque section garde son nombre de rares par zone
        for i, j in enumerate(affecter([[cout(c[1:], s, s == o) for s in places] for o, c in lot])):
            caisses[places[j]].append((z, lot[i][1]))
    return list(zip(cases, caisses))


def verifier(avant, apres):
    """Preuve de l'échange strict : mêmes cases (objet et taux) par monstre et par zone de caisse. Rend la liste des écarts."""
    out = []
    for k in range(MONSTRES):
        if sorted(d[0].get(k, b"") for d in avant) != sorted(d[0].get(k, b"") for d in apres):
            out.append(f"monstre {k:#x}")
    if sorted(x for d in avant for x in d[1]) != sorted(x for d in apres for x in d[1]):
        out.append("caisses")
    for s in range(10):
        if collections.Counter(z for z, _c in avant[s][1]) != collections.Counter(z for z, _c in apres[s][1]):
            out.append(f"caisses de {SECTIONS[s]} : nombre par zone")
    return out


def classer(armes, dix, taux):
    """Échange, puis prime aux armes de classe encore absentes des trois sections de leur classe. Rend (dix, absentes)."""
    prime, meilleur = collections.Counter(), None
    toutes = armes_de(armes, dix, taux, range(10))
    for _ in range(TOURS):
        neuf = echanger(armes, dix, prime)
        absentes = sorted((c, k) for k in BITS for c in toutes - armes_de(
            armes, neuf, taux, [s for s in range(10) if CLASSES[s] == k]) if armes.classe(c) == k)
        if meilleur is None or len(absentes) < len(meilleur[1]):
            meilleur = neuf, absentes
        if not absentes:
            break
        for x in absentes:
            prime[x] += 100
    ecarts = verifier(dix, meilleur[0])
    if ecarts:
        fail(f"échange non strict : {ecarts}")
    return meilleur


def repartir(C, rt, pt, pmt, say, debut=40):
    """ITEMRT.AFS (octets) dont les 40 entrées à partir de debut sont rangées par classe ; même taille de fichier."""
    if RAW == "gc":
        say("rares Ep2 par section : celles du GC (--butin-sections gc)")
        return rt
    armes = Armes(C["itempmt"], pmt)
    f, g = list(C["afs"].read(rt).files), C["afs"].read(pt).files
    changees, absentes = 0, []
    for d in range(4):
        e = range(debut + 10 * d, debut + 10 * d + 10)
        taux = {bytes(taux_monstres(g[k])) for k in e}
        if len(taux) != 1:
            fail(f"difficulté {d} : taux de lâcher différents selon la section, un échange changerait les chances")
        avant = [lire_rt(f[k]) for k in e]
        apres, manque = classer(armes, avant, taux.pop())
        absentes += [(d, k, c.hex()) for c, k in manque]
        changees += sum(a[0].get(k) != b[0].get(k) for a, b in zip(avant, apres) for k in range(MONSTRES))
        for k, (cases, caisses) in zip(e, apres):
            f[k] = ecrire_rt(f[k], cases, caisses)
    data = C["afs"].write(C["afs"].AfsArchive(f, "auto"))
    if len(data) > len(rt):
        fail(f"ITEMRT.AFS : {len(data)} octets, {len(rt)} avant")
    say(f"rares Ep2 par classe (phase 460) : {changees} cases de monstre changées ; armes absentes de leur classe : {absentes}")
    return data + bytes(len(rt) - len(data))


if __name__ == "__main__":
    raise SystemExit(__doc__)
