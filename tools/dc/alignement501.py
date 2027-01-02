#!/usr/bin/env python3
"""Accès mal alignés dans le code SH-4 produit (phase 501, docs/dc/647-alignement-statique.md).

Le SH-4 refuse une lecture de 16 bits à une adresse impaire, et de 32 bits hors d'un multiple de 4. Cet outil suit les bits bas de
chaque registre, fonction par fonction, dans l'extension liée, ses modules et l'exécutable du jeu. Chaque accès est classé :

  prouve    l'adresse est un multiple de la taille, quoi qu'il arrive
  suppose   elle l'est si les pointeurs reçus (argument, mémoire, retour) sont des multiples de 4
  somme     base et indice sont tous deux reçus : rien ne dit que l'indice est un multiple
  inconnu   l'adresse vient d'octets, de mots de 16 bits ou d'un calcul sans échelle
  faux      même avec des pointeurs justes, l'adresse est mal alignée
  argument  un appel passe une adresse décalée à une fonction qui la lit par mots

  python3 -I tools/dc/alignement501.py DOSSIER_RELOC_EXT [--tout] [--jeu] [--decales]     # DOSSIER/work/reloc/ext d'une construction
  python3 -I tools/dc/alignement501.py DOSSIER_RELOC_EXT --controle                      # code 1 s'il reste un site non admis
"""
import bisect
import csv
import pathlib
import re
import struct
import subprocess
import sys

EP2 = pathlib.Path(__file__).resolve().parents[2]
LOAD = 0x8C010000
MAXK = 5


def s8(x):
    return x - 256 if x & 0x80 else x


def s12(x):
    return x - 4096 if x & 0x800 else x


class V:
    """Valeur : ks, rs = reste sûr modulo 2**ks ; ko, ro = reste si les pointeurs reçus sont alignés ; c constante ; sp décalage de pile ;
    som : somme de deux valeurs reçues, et bits prouvés de la mieux connue."""
    __slots__ = ("ks", "rs", "ko", "ro", "src", "c", "sp", "som")

    def __init__(self, ks, rs, ko, ro, src=frozenset(), c=None, sp=None, som=None):
        self.ks, self.rs, self.ko, self.ro, self.src, self.c, self.sp, self.som = ks, rs, ko, ro, src, c, sp, som

    def cle(self):
        return self.ks, self.rs, self.ko, self.ro, self.src, self.c, self.sp, self.som

    def __eq__(self, o):
        return self.cle() == o.cle()


def const(n):
    n &= 0xFFFFFFFF
    return V(MAXK, n & 31, MAXK, n & 31, c=n)


def recu(src):
    return V(0, 0, 2, 0, frozenset([src]))


def pile(off):
    return V(2, off & 3, 2, off & 3, sp=off)


INCONNU = V(0, 0, 0, 0)


def _plus(k1, r1, k2, r2, s=1):
    k = min(k1, k2)
    return k, (r1 + s * r2) & ((1 << k) - 1)


def mini(*x):
    return min((y for y in x if y is not None), default=None)


def add(a, b, s=1):
    if a.c is not None and b.c is not None:
        return const(a.c + s * b.c)
    if a.sp is not None and b.c is not None:
        o = b.c - (1 << 32) if b.c >> 31 else b.c
        return pile(a.sp + s * o)
    if b.sp is not None and a.c is not None and s == 1:
        return add(b, a)
    if s == 1:                                          # base constante + indice : se souvenir de la table
        for x, y in ((a, b), (b, a)):
            if x.c is not None and x.c >> 24 in (0x0C, 0x8C) and y.c is None:
                return V(*_plus(a.ks, a.rs, b.ks, b.rs), *_plus(a.ko, a.ro, b.ko, b.ro), y.src | {f"@{x.c:08X}"}, som=y.som)
    som = mini(a.som, b.som, max(a.ks, b.ks) if a.src and b.src else None)
    return V(*_plus(a.ks, a.rs, b.ks, b.rs, s), *_plus(a.ko, a.ro, b.ko, b.ro, s), a.src | b.src, som=som)


def shl(a, n):
    if a.c is not None:
        return const(a.c << n)
    ks, ko = min(MAXK, a.ks + n), min(MAXK, a.ko + n)
    return V(ks, (a.rs << n) & ((1 << ks) - 1), ko, (a.ro << n) & ((1 << ko) - 1), a.src if ks < 2 else frozenset(), som=min(MAXK, a.som + n) if a.som is not None and ks < 2 else None)


def shr(a, n):
    if a.c is not None:
        return const(a.c >> n)
    return V(max(0, a.ks - n), (a.rs >> n) & ((1 << max(0, a.ks - n)) - 1), 0, 0)


def tz(c):
    return MAXK if not c else min(MAXK, (c & -c).bit_length() - 1)


def mul(a, b):
    if a.c is not None and b.c is not None:
        return const(a.c * b.c)
    za = a.ks if not a.rs else tz(a.rs)
    zb = b.ks if not b.rs else tz(b.rs)
    k = min(MAXK, za + zb)
    return V(k, 0, k, 0, (a.src | b.src) if k < 2 else frozenset())


def logique(a, b, op):
    if a.c is not None and b.c is not None:
        return const({"and": a.c & b.c, "or": a.c | b.c, "xor": a.c ^ b.c}[op])
    if a.c is not None:
        a, b = b, a

    def un(ka, ra, kb, rb):
        k = min(ka, kb)
        r = {"and": ra & rb, "or": ra | rb, "xor": ra ^ rb}[op] & ((1 << k) - 1)
        if op == "and":                                 # bits nuls d'un côté : nuls au résultat
            z = max(ka if not ra else tz(ra), kb if not rb else tz(rb))
            if z > k:
                return z, 0
        return k, r
    return V(*un(a.ks, a.rs, b.ks, b.rs), *un(a.ko, a.ro, b.ko, b.ro), a.src | b.src, som=mini(a.som, b.som))


def bas(a, bits):
    """Extension de signe ou de zéro : les bits bas restent."""
    if a.c is not None:
        return None
    return V(a.ks, a.rs, a.ko, a.ro, a.src, som=a.som)


def joint(a, b):
    if a.cle() == b.cle():
        return a

    def m(k1, r1, k2, r2):
        k = min(k1, k2)
        while (r1 ^ r2) & ((1 << k) - 1):
            k -= 1
        return k, r1 & ((1 << k) - 1)
    return V(*m(a.ks, a.rs, b.ks, b.rs), *m(a.ko, a.ro, b.ko, b.ro), a.src | b.src, som=mini(a.som, b.som))


class Image:
    """Octets à une adresse ; plusieurs segments."""

    def __init__(self, *segs):
        self.segs = [s for s in segs if s[1]]

    def lire(self, a, n):
        for b, d in self.segs:
            if b <= a and a + n <= b + len(d):
                return d[a - b:a - b + n]
        return None

    def u16(self, a):
        x = self.lire(a, 2)
        return None if x is None else struct.unpack("<H", x)[0]

    def u32(self, a):
        x = self.lire(a, 4)
        return None if x is None else struct.unpack("<I", x)[0]


class Etat(dict):
    """Registres et cases de pile ; note les noms écrits dans « ecrits »."""
    __slots__ = ("ecrits",)

    def __setitem__(self, k, v):
        self.ecrits.add(k)
        dict.__setitem__(self, k, v)


class Fonction:
    def __init__(self, img, debut, fin, nom, tables=(), garde=None):
        self.garde, self.ecrits = garde or {}, set()          # garde : {fonction appelée: registres qu'elle écrit}
        self.img, self.debut, self.fin, self.nom, self.tables = img, debut, fin, nom, tables
        self.acces, self.appels, self.inconnues = {}, {}, set()
        self.etats, self.indirects, self.decales = {}, 0, {}
        self.lancer()

    def lancer(self):
        e = {f"r{i}": INCONNU for i in range(16)}
        for i in range(4, 8):
            e[f"r{i}"] = recu(f"arg{i - 4}")
        e["r15"] = pile(0)
        for i in range(8, 15):
            e[f"r{i}"] = recu(f"garde{i}")
        for i in range(16):
            e[f"fr{i}"] = None
        for k in ("macl", "mach", "fpul", "pr", "gbr"):
            e[k] = INCONNU
        self.todo = []
        self.vers(self.debut, e)
        n = 0
        while self.todo:
            a = self.todo.pop()
            n += 1
            if n > 60000:
                self.inconnues.add("trop long")
                break
            e = Etat(self.etats[a])
            e.ecrits = self.ecrits
            self.bloc(a, e)

    def vers(self, a, e):
        if not self.debut <= a < self.fin:
            return
        v = self.etats.get(a)
        if v is None:
            self.etats[a] = dict(e)
            self.todo.append(a)
            return
        nouveau, change = {}, False
        for k in v.keys() & e.keys():
            x, y = v[k], e[k]
            if x is None or y is None:
                nouveau[k] = None
                continue
            j = joint(x, y)
            nouveau[k] = j
            change = change or j.cle() != x.cle()
        if change or v.keys() - e.keys():
            self.etats[a] = nouveau
            self.todo.append(a)

    def bloc(self, a, e):
        while True:
            op = self.img.u16(a)
            if op is None or not self.debut <= a < self.fin:
                return
            s = self.saut(a, op, e)
            if s is None:
                self.pas(a, op, e)
                a += 2
                if a in self.etats:
                    self.vers(a, e)
                    return
                continue
            genre, cible = s
            if genre in ("bt", "bf"):
                self.vers(cible, e)
                self.vers(a + 2, e)
                return
            reg = None if not isinstance(cible, V) else cible
            self.pas(a + 2, self.img.u16(a + 2) or 9, e)     # créneau de retard
            if genre == "rts":
                self.decale(a, "rend", e["r0"])
            elif reg is not None and reg.c is None and not any(x[0] == "@" for x in reg.src):
                for i in range(4, 8):
                    self.decale(a, f"passe arg{i - 4}", e[f"r{i}"])
            if genre in ("bt/s", "bf/s"):
                self.vers(cible, e)
                self.vers(a + 4, e)
            elif genre == "bra":
                if self.debut <= cible < self.fin:
                    self.vers(cible, e)
                else:
                    self.appel(a, cible, e)
            elif genre == "call":
                c = cible if reg is None else reg.c
                self.appel(a, c, e)
                g = self.garde.get(c)
                for i in range(12):
                    dict.__setitem__(e, f"fr{i}", None)
                for k in [f"r{i}" for i in range(8)] + ["macl", "mach", "fpul"]:
                    if g is None or k in g:
                        dict.__setitem__(e, k, recu("retour") if k == "r0" else INCONNU)
                self.vers(a + 4, e)
            elif genre == "jmp":
                if reg.c is not None and self.debut <= reg.c < self.fin:
                    self.vers(reg.c, e)
                elif reg.c is not None:
                    self.appel(a, reg.c, e)
                else:
                    self.indirects += 1
                    suites = self.table(reg)
                    for t in suites:
                        self.vers(t, e)
                    if not suites:
                        self.appel(a, None, e)
            return

    def table(self, reg):
        """Suites d'un saut indirect : la table lue si elle est connue, sinon toutes celles de la fonction."""
        res = []
        for x in reg.src:
            if x[0] == "@":
                t = int(x[1:], 16)
                while (v := self.img.u32(t)) is not None and self.debut < v < self.fin and not v & 1 and len(res) < 1024:
                    res.append(v)
                    t += 4
        return res or self.tables

    def saut(self, a, op, e):
        h = op >> 8
        if h in (0x89, 0x8B, 0x8D, 0x8F):
            return {0x89: "bt", 0x8B: "bf", 0x8D: "bt/s", 0x8F: "bf/s"}[h], a + 4 + 2 * s8(op & 0xFF)
        t = op >> 12
        if t == 0xA:
            return "bra", a + 4 + 2 * s12(op & 0xFFF)
        if t == 0xB:
            return "call", a + 4 + 2 * s12(op & 0xFFF)
        n = op >> 8 & 15
        if t == 4 and op & 0xFF == 0x0B:
            return "call", e[f"r{n}"]
        if t == 4 and op & 0xFF == 0x2B:
            return "jmp", e[f"r{n}"]
        if t == 0 and op & 0xFF == 0x03:
            return "call", add(e[f"r{n}"], const(a + 4))
        if t == 0 and op & 0xFF == 0x23:
            return "jmp", add(e[f"r{n}"], const(a + 4))
        if op in (0x000B, 0x002B):
            return "rts", None
        return None

    def appel(self, a, cible, e):
        self.appels[a] = (cible, [e[f"r{i}"] for i in range(4, 8)])

    def mem(self, a, v, taille, ecrit, e, off=0):
        """Note un accès ; rend la case de pile visée s'il y en a une."""
        v = add(v, const(off)) if off else v
        if taille > 1:
            m = {2: 1, 4: 2, 8: 3}[taille]
            if v.ks >= m and not v.rs & (taille - 1):
                g = "prouve"
            elif v.ks and v.rs & (taille - 1):
                g = "faux"
            elif v.ko and v.ro & (taille - 1):
                g = "faux"
            elif v.ko < min(m, 2):
                g = "inconnu"
            elif v.som is not None and v.som < m:
                g = "somme"
            else:
                g = "suppose"
            self.acces[a] = (g, taille, ecrit, v)
        return v

    def decale(self, a, quoi, v):
        """Adresse reçue plus un décalage non multiple de 4, ou constante de la RAM non multiple de 4, qui sort de la fonction."""
        if v is not None and (v.src and v.ro & 3 or v.c is not None and v.c >> 24 in (0x0C, 0x8C) and v.c & 3):
            self.decales[a, quoi] = v
        elif v is not None:
            self.decales.pop((a, quoi), None)

    def charger(self, a, v, taille, e):
        if v.sp is not None and taille == 4 and ("pile", v.sp) in e:
            return e[("pile", v.sp)]
        if v.c is not None and taille == 4 and self.debut <= v.c < self.fin:
            x = self.img.u32(v.c)
            if x is not None:
                return const(x)
        if taille == 4:
            t = [x for x in v.src if x[0] == "@"]
            return recu(t[0] if len(t) == 1 else "memoire" if v.sp is None else "pile")
        return INCONNU

    def ranger(self, a, v, x, taille, e):
        if v.sp is not None and taille == 4:
            e[("pile", v.sp)] = x if x is not None else INCONNU
        elif taille == 4:
            self.decale(a, "range", x)

    def pas(self, a, op, e):
        t, n, m, l = op >> 12, op >> 8 & 15, op >> 4 & 15, op & 15
        N, M = f"r{n}", f"r{m}"
        b = op & 0xFF
        T = {0: 1, 1: 2, 2: 4}
        if t == 0xE:
            e[N] = const(s8(b))
        elif t == 7:
            e[N] = add(e[N], const(s8(b)))
        elif t == 9:
            x = self.img.u16(a + 4 + 2 * b)
            e[N] = const(x - 65536 if x is not None and x & 0x8000 else x or 0)
        elif t == 0xD:
            x = self.img.u32((a + 4 & ~3) + 4 * b)
            e[N] = const(x) if x is not None else recu("memoire")
        elif t == 1:
            v = self.mem(a, e[N], 4, True, e, 4 * l)
            self.ranger(a, v, e[M], 4, e)
        elif t == 5:
            v = self.mem(a, e[M], 4, False, e, 4 * l)
            e[N] = self.charger(a, v, 4, e)
        elif t == 6:
            if l < 3 or 4 <= l < 7:
                z = T[l & 3]
                v = self.mem(a, e[M], z, False, e)
                x = self.charger(a, v, z, e)
                if l >= 4 and m != n:
                    e[M] = add(e[M], const(z))
                e[N] = x
            elif l == 3:
                e[N] = e[M]
            elif l == 7:
                e[N] = const(~e[M].c) if e[M].c is not None else logique(e[M], const(0xFFFFFFFF), "xor")
            elif l == 0xB:
                e[N] = add(const(0), e[M], -1)
            elif l >= 0xC:
                c = e[M].c
                if c is not None:
                    e[N] = const({0xC: c & 255, 0xD: c & 65535, 0xE: s8(c & 255), 0xF: (c & 65535) - (c >> 15 & 1) * 65536}[l])
                else:
                    e[N] = bas(e[M], 0)
            else:
                e[N] = INCONNU
        elif t == 2:
            if l < 3 or 4 <= l < 7:
                z = T[l & 3]
                x = e[M]
                v = e[N]
                if l >= 4:
                    v = e[N] = add(v, const(-z))
                v = self.mem(a, v, z, True, e)
                self.ranger(a, v, x, z, e)
            elif l in (9, 0xA, 0xB):
                if l == 0xA and n == m:
                    e[N] = const(0)
                elif n != m:
                    e[N] = logique(e[N], e[M], {9: "and", 0xA: "xor", 0xB: "or"}[l])
            elif l in (0xE, 0xF):
                e["macl"] = mul(bas(e[N], 0) or e[N], bas(e[M], 0) or e[M])
            elif l == 0xD:
                e[N] = INCONNU
        elif t == 3:
            if l == 0xC:
                e[N] = add(e[N], e[M])
            elif l == 8:
                e[N] = const(0) if n == m else add(e[N], e[M], -1)
            elif l in (4, 0xA, 0xB, 0xE, 0xF):
                e[N] = INCONNU
            elif l in (5, 0xD):
                e["macl"] = mul(e[N], e[M])
        elif t == 0:
            if 4 <= l <= 6 or 0xC <= l <= 0xE:
                z = T[l & 3]
                v = self.mem(a, add(e["r0"], e[N] if l < 7 else e[M]), z, l < 7, e)
                if l < 7:
                    self.ranger(a, v, e[M], z, e)
                else:
                    e[N] = self.charger(a, v, z, e)
            elif l == 7:
                e["macl"] = mul(e[N], e[M])
            elif l == 0xA:
                e[N] = {0: e["mach"], 1: e["macl"], 2: e["pr"], 5: e["fpul"]}.get(m, INCONNU)
            elif l == 9 and m == 2:
                e[N] = V(0, 0, 0, 0)
            elif l == 2:
                e[N] = INCONNU
            elif l == 0xF:
                for r, x in ((N, 4), (M, 4)):
                    self.mem(a, e[r], 4, False, e)
                    e[r] = add(e[r], const(4))
                e["macl"] = e["mach"] = INCONNU
            elif l == 3 and m in (0xC,):                   # movca.l
                self.mem(a, e[N], 4, True, e)
        elif t == 4:
            if b in (0x00, 0x20):
                e[N] = shl(e[N], 1)
            elif b in (0x08, 0x18, 0x28):
                e[N] = shl(e[N], {0x08: 2, 0x18: 8, 0x28: 16}[b])
            elif b in (0x01, 0x21):
                e[N] = shr(e[N], 1)
            elif b in (0x09, 0x19, 0x29):
                e[N] = shr(e[N], {0x09: 2, 0x19: 8, 0x29: 16}[b])
            elif b == 0x10:
                e[N] = add(e[N], const(-1))
            elif b in (0x04, 0x05, 0x24, 0x25):
                e[N] = INCONNU
            elif l in (0xC, 0xD):                           # shad, shld
                c = e[M].c
                if c is None:
                    e[N] = INCONNU
                elif c < 1 << 31:
                    e[N] = shl(e[N], c & 31)
                else:
                    e[N] = shr(e[N], -c & 31 or 31)
            elif l in (2, 3) and m < 8:                     # st?.l REG,@-Rn
                e[N] = v = add(e[N], const(-4))
                v = self.mem(a, v, 4, True, e)
                self.ranger(a, v, {0x02: e["mach"], 0x12: e["macl"], 0x52: e["fpul"]}.get(b, INCONNU), 4, e)
            elif l in (6, 7):                               # ld?.l @Rn+,REG
                v = self.mem(a, e[N], 4, False, e)
                x = self.charger(a, v, 4, e)
                e[N] = add(e[N], const(4))
                if b in (0x06, 0x16, 0x56):
                    e[{0x06: "mach", 0x16: "macl", 0x56: "fpul"}[b]] = x
            elif b in (0x0A, 0x1A, 0x5A):
                e[{0x0A: "mach", 0x1A: "macl", 0x5A: "fpul"}[b]] = e[N]
            elif l == 0xF:
                self.mem(a, e[N], 2, False, e)
                self.mem(a, e[M], 2, False, e)
                e["macl"] = e["mach"] = INCONNU
        elif t == 8:
            d = op & 15
            z = {0: 1, 1: 2, 4: 1, 5: 2}.get(n)
            if z:
                self.mem(a, e[M], z, n < 2, e, z * d)
                if n >= 4:
                    e["r0"] = INCONNU
        elif t == 0xC:
            if n == 7:
                e["r0"] = const((a + 4 & ~3) + 4 * b)
            elif n in (9, 0xA, 0xB):
                e["r0"] = logique(e["r0"], const(b), {9: "and", 0xA: "xor", 0xB: "or"}[n])
            elif n in (4, 5, 6):
                e["r0"] = recu("memoire") if n == 6 else INCONNU
        elif t == 0xF:
            if l in (8, 9):
                v = self.mem(a, e[M], 4, False, e)
                if l == 9:
                    e[M] = add(e[M], const(4))
                e[f"fr{n}"] = e.get(("pile", v.sp)) if v.sp is not None else None
            elif l in (0xA, 0xB):
                if l == 0xB:
                    e[N] = add(e[N], const(-4))
                v = self.mem(a, e[N], 4, True, e)
                self.ranger(a, v, e[f"fr{m}"], 4, e)
            elif l == 6:
                self.mem(a, add(e["r0"], e[M]), 4, False, e)
                e[f"fr{n}"] = None
            elif l == 7:
                self.mem(a, add(e["r0"], e[N]), 4, True, e)
            elif l == 0xC:
                e[f"fr{n}"] = e[f"fr{m}"]
            elif l == 0xD and m == 1:
                e["fpul"] = e[f"fr{n}"] or INCONNU
            elif l == 0xD and m == 0:
                e[f"fr{n}"] = e["fpul"]
            elif l == 0xD and m == 3:
                e["fpul"] = INCONNU
            elif l != 0xD or m in (2, 8, 9):
                e[f"fr{n}"] = None


def _run(*c):
    return subprocess.run(c, capture_output=True, text=True, check=True).stdout


def _symboles(elf, noms):
    res = {}
    for l in _run("sh-elf-nm", str(elf)).splitlines():
        p = l.split(None, 2)
        if len(p) == 3 and p[2] in noms:
            res.setdefault(int(p[0], 16), p[2])
    return res


def _textes(objs):
    """{étiquette: (source, octets jusqu'à la fin de sa section)} des sections de code."""
    res = {}
    for o in objs:
        taille = {m[1]: int(m[2], 16) for m in re.finditer(r"^\s*\d+ (\S+)\s+([0-9a-f]{8}) ", _run("sh-elf-objdump", "-h", str(o)), re.M)}
        for l in _run("sh-elf-objdump", "-t", str(o)).splitlines():
            m = re.match(r"([0-9a-f]{8}) (.{7}) (\.text\S*)\s+[0-9a-f]{8} (?:\.hidden )?(\S+)$", l)
            if m and "d" not in m[2] and not m[4].startswith(".text"):
                res[m[4]] = o.stem, taille[m[3]] - int(m[1], 16)
    return res


def _segment(elf):
    d, res = pathlib.Path(elf).read_bytes(), []
    off, n = struct.unpack_from("<I", d, 0x20)[0], struct.unpack_from("<H", d, 0x30)[0]
    for i in range(n):
        _nm, ty, fl, ad, o, sz = struct.unpack_from("<6I", d, off + 40 * i)
        if ty == 1 and fl & 2 and sz:
            res.append((ad, d[o:o + sz]))
    return res


def unites(dossier, jeu=True):
    """[(nom, image, {adresse: nom}, {adresse: fin}, {adresse: source})] : extension, modules, jeu."""
    d = pathlib.Path(dossier)
    w = d / "work"
    exe = (LOAD, (d / "exe.bin").read_bytes())
    ext = _segment(w / "ext.elf")
    res = []
    elfs = [("extension", w / "ext.elf", [])]
    for m in sorted(w.glob("m_*_c000000.elf")):
        elfs.append((m.name[2:-12], m, ext))
    tous = _textes(sorted(w.glob("*.o")))
    for o in sorted(x for x in w.iterdir() if x.is_dir() and x.name.startswith("mod")):
        tous |= _textes(sorted(o.glob("*.o")))
    for nom, elf, autres in elfs:
        seg = _segment(elf)
        lim = [(b, b + len(x)) for b, x in seg]
        f = {a: n for a, n in _symboles(elf, tous).items() if any(b <= a < c for b, c in lim)}
        cles = sorted(f)
        fins = {a: (cles[i + 1] if i + 1 < len(cles) else max(c for _b, c in lim)) for i, a in enumerate(cles)}
        fins = {a: min(x, a + tous[f[a]][1]) for a, x in fins.items()}
        res.append((nom, Image(*seg, *autres, exe), f, fins, {a: tous[n][0] for a, n in f.items()}))
    if jeu:
        f, fins = {}, {}
        with open(EP2 / "decomp/symbols/functions.csv", encoding="utf-8") as h:
            for r in csv.DictReader(h):
                a = int(r["address"], 16)
                f[a] = r.get("name") or f"FUN_{a:08X}"
                fins[a] = a + int(r["size"])
        res.append(("jeu", Image(exe, *ext), f, fins, {}))
    return res


def tables(img, fins):
    """{fonction: adresses de son milieu citées par un mot de l'image} : suites des « switch »."""
    cles, res = sorted(fins), {}
    for b, d in img.segs:
        for i, (v,) in enumerate(struct.iter_unpack("<I", d[:len(d) & ~3])):
            if v & 1 or not cles or not cles[0] <= v < fins[cles[-1]]:
                continue
            k = cles[bisect.bisect_right(cles, v) - 1]
            if k < v < fins[k] and k <= b + 4 * i < fins[k] + 0x400:
                res.setdefault(k, set()).add(v)
    return res


def analyser(dossier, jeu=True):
    """{unité: ({adresse: Fonction}, {adresse: source})}"""
    res, globales = {}, {}
    for nom, img, f, fins, src in sorted(unites(dossier, jeu), key=lambda u: u[0] != "jeu"):       # le jeu d'abord : appelé par les autres
        t = tables(img, fins)
        t = {a: sorted(x) for a, x in t.items()}
        fs = {a: Fonction(img, a, fins[a], n, t.get(a, ())) for a, n in f.items()}
        g = ecritures({**globales, **fs})
        if nom in ("jeu", "extension"):                     # les modules sont tous liés à la même adresse : chacun à part
            globales.update(fs)
        res[nom] = {a: Fonction(img, a, fins[a], n, t.get(a, ()), g) for a, n in f.items()}, src
    return res


def ecritures(fonctions):
    """{adresse: registres r0 à r7 et macl, mach, fpul écrits, appels compris}. mwshc s'en sert dans une même source."""
    tous = {f"r{i}" for i in range(8)} | {"macl", "mach", "fpul"}
    res = {a: f.ecrits & tous for a, f in fonctions.items()}
    bouge = True
    while bouge:
        bouge = False
        for a, f in fonctions.items():
            n = len(res[a])
            for c, _args in f.appels.values():
                res[a] |= res.get(c, tous)
            bouge = bouge or len(res[a]) != n
    return res


MAGIE = 0x4D4F5350          # « PSOM », en-tête d'un module (extension.py)
TESTE = {0x8C12BB60}        # _memcpy : regarde l'alignement des deux adresses et de la taille avant de choisir octets, demi-mots ou mots


def besoins(fonctions):
    """{adresse: {argument: (taille, reste)}} : arguments lus par mots, directement ou par un appel."""
    res = {a: {} for a in fonctions}
    for a, f in fonctions.items():
        for g, z, _e, v in f.acces.values() if a not in TESTE else ():
            if g in ("suppose", "faux") and len(v.src) == 1 and v.som is None:
                s = next(iter(v.src))
                if s.startswith("arg") and v.ko >= 1:
                    i = int(s[3:])
                    if z > res[a].get(i, (0, 0))[0]:
                        res[a][i] = z, v.ro & 3
    bouge = True
    while bouge:
        bouge = False
        for a, f in fonctions.items():
            for c, args in f.appels.values():
                for i, (z, r) in res.get(c, {}).items():
                    v = args[i]
                    if len(v.src) == 1 and v.som is None and v.ko == 2 and v.c is None:
                        s = next(iter(v.src))
                        if s.startswith("arg") and z > res[a].get(int(s[3:]), (0, 0))[0]:
                            res[a][int(s[3:])] = z, (r + v.ro) & 3
                            bouge = True
    return res


def arguments(fonctions, besoin):
    """[(fonction, adresse de l'appel, cible, argument, taille, reste, valeur)] : adresse décalée passée à une lecture par mots."""
    res = []
    for a, f in fonctions.items():
        for p, (c, args) in f.appels.items():
            for i, (z, r) in besoin.get(c, {}).items():
                v = args[i]
                if z == 1:
                    continue
                x = (v.ro + r) & (z - 1) & ((1 << v.ko) - 1)
                if v.c is not None and v.c < 0x8C000000:
                    continue
                if x or v.som is not None and v.som < z // 2 or v.ko < {2: 1, 4: 2}[z]:
                    res.append((a, p, c, i, z, r, v))
    return res


# Sites « somme » lus et sûrs (doc 647) : source -> nombre de sites. Un site de plus, ou un autre, est refusé.
ADMIS = {"tampon308.cpp": 2,             # décalage de la liste : 24 ou 56, posé par la source elle-même
         "modules192.cpp": 3}            # relogements du module : multiples de 4, vérifiés par relogements()


def sources(dossier):
    """{src0: nom du fichier} dans l'ordre du rapport d'extension.py."""
    t = (pathlib.Path(dossier) / "report.txt").read_text(encoding="utf-8")
    return {f"src{i}": pathlib.Path(x).name for i, x in enumerate(re.findall(r"^source : (\S+) ->", t, re.M))}


def relogements(dossier):
    """(relogements lus, [(module, décalage)] non multiples de 4) des modules (format : ext/zone192/modules192.cpp)."""
    n, res = 0, []
    for f in sorted((pathlib.Path(dossier) / "modules").glob("*.BIN")):
        d = f.read_bytes()
        nexp, nrel = struct.unpack_from("<2I", d, 20)
        for x in struct.unpack_from(f"<{nrel}I", d, 32 + 8 * nexp):
            n += 1
            if x & 3:
                res.append((f.stem, x))
    return n, res


def controle(dossier, jeu=True):
    """(accès vus, [fautes en clair]) de l'extension et de ses modules ; le jeu d'origine sert à connaître ses fonctions."""
    r, noms = analyser(dossier, jeu), sources(dossier)
    vus, res, admis = 0, [], {}
    for u, (fs, src) in r.items():
        if u == "jeu":
            continue
        for a, f in sorted(fs.items()):
            nom = noms.get(src.get(a), src.get(a, "?"))
            vus += len(f.acces)
            for p, (g, z, ec, _v) in sorted(f.acces.items()):
                if g == "somme" and nom in ADMIS:
                    admis[nom] = admis.get(nom, 0) + 1
                elif g in ("faux", "inconnu", "somme"):
                    res.append(f"{g} : {u} {nom} {f.nom}+{p - a:X} {'écrit' if ec else 'lit'} {8 * z} bits")
            if f.inconnues:
                res.append(f"instruction inconnue : {u} {nom} {f.nom}")
    res += [f"somme : {n} sites dans {nom}, {ADMIS[nom]} admis" for nom, n in admis.items() if n > ADMIS[nom]]
    res += [f"relogement : {m} {x:#x}" for m, x in relogements(dossier)[1]]
    return vus, res


def verifier(dossier, say=print):
    """Pour l'outil d'image : arrête la construction sur un accès non admis."""
    vus, f = controle(dossier)
    if f:
        raise SystemExit("accès qui peut être mal aligné (docs/dc/647-alignement-statique.md) :\n  " + "\n  ".join(f))
    say(f"alignement des accès (docs/dc/647) : {vus} accès de l'extension et de ses modules, aucun site à risque")


def main():
    argv = sys.argv[1:]
    tout, jeu = "--tout" in argv, "--jeu" in argv
    d = next(x for x in argv if not x.startswith("--"))
    if "--controle" in argv:
        return verifier(d)
    r = analyser(d)
    for u, (fs, src) in r.items():
        besoin = besoins({a: f for v in ("jeu", "extension", u) if v in r for a, f in r[v][0].items()})
        n = {}
        for f in fs.values():
            for g, *_x in f.acces.values():
                n[g] = n.get(g, 0) + 1
        vus = sum(len(f.etats) for f in fs.values())
        print(f"== {u} : {len(fs)} fonctions, {vus} blocs, {n}, sauts indirects {sum(f.indirects for f in fs.values())}")
        if u == "jeu" and not jeu:
            continue
        for a, f in sorted(fs.items()):
            for p, (g, z, ec, v) in sorted(f.acces.items()):
                if g in ("faux", "inconnu", "somme") or tout and g == "suppose":
                    print(f"{g:8} {p:08X} {f.nom}+{p - a:X} [{src.get(a, '')}] {'écrit' if ec else 'lit'} {8 * z} bits ; "
                          f"reste {v.ro} mod {1 << v.ko} ; {','.join(sorted(v.src))}")
            for (p, quoi), v in sorted(f.decales.items()) if "--decales" in argv else ():
                print(f"decale   {p:08X} {f.nom}+{p - a:X} [{src.get(a, '')}] {quoi} ; reste {v.ro} mod {1 << v.ko} ; "
                      + (f"{v.c:08X}" if v.c is not None else ",".join(sorted(v.src))))
            if f.inconnues:
                print("incomplet", f.nom, f.inconnues)
        for a, p, c, i, z, q, v in arguments(fs, besoin):
            print(f"argument {p:08X} {fs[a].nom}+{p - a:X} [{src.get(a, '')}] -> {next((r[v][0][c].nom for v in (u, 'extension', 'jeu') if c in r[v][0]), c)} arg{i} lu par {8 * z} bits ; "
                  f"reste {v.ro} mod {1 << v.ko} ; {'somme ; ' if v.som is not None else ''}{','.join(sorted(v.src))}"
                  + (f" ; {v.c:08X}" if v.c is not None else ""))


if __name__ == "__main__":
    main()
