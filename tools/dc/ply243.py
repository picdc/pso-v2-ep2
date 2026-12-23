#!/usr/bin/env python3
"""Phases 243 et 244 (docs/dc/358-equilibrage-monstres-joueurs.md) : tables des joueurs du GC, écrites dans l'exécutable du DC.

Trois tables, 9 classes (le GC en a 12 ; les classes 9 à 11 n'existent pas sur DC) :
- gains par niveau (243) et courbe d'EXP (244) : `player_level_deltas` 8C32A148, 9 × 200 × 12 octets (`<8B I` : sept
  gains, TP, EXP cumulée). Source GC : `PlyLevelTbl.cpt`, en-tête gros-boutiste (taille, graine), flux chiffré par le chiffre
  PSO v2 (mots gros-boutistes, dernier mot partiel compris), puis PRS. Pied du fichier : racine en -0x10 ; racine[0] =
  tableau des 12 classes (décalages dans le fichier).
- table d'attaque par classe (243) : `player_attack_data` 8C2937F0, 9 × 0x30 (`4h f I f`, puis 0x1C octets nuls).
  Source GC : PsoV3.dol, 80447408 + classe × 0x30 (`player_get_attack_data` 801D97B0).
Le chiffre suit notre décompilation DC (PSOV2Encryption_init 8C038xxx). Aucune ligne du code GC n'est reprise.

  python3 -I tools/dc/ply243.py --gc-files DIR   (PlyLevelTbl.cpt et PsoV3.dol) [--sans-exp]      # comptes seulement
"""
import argparse
import hashlib
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from convert import prs  # noqa: E402

LOAD = 0x8C010000
DELTAS, ATTACK = 0x8C32A148, 0x8C2937F0
CLASSES, LEVELS, ENTRY, ATT = 9, 200, 12, 0x30
GC_ATTACK = 0x80447408
CAPS, CAP, GC_CAPS, SAVE = 0x8C2933C8, 0x24, 0x80447018, 0x14   # plafonds (phase 351) ; SAVE : plafonds de la fiche
M = 0xFFFFFFFF


class Cipher:
    """Chiffre PSO v2 : 56 mots, graine en 55 et 56, quatre mélanges, puis un mot par appel."""

    def __init__(self, seed):
        s = [0] * 57
        s[55] = s[56] = seed
        v = 1
        for i in range(1, 55):
            k = i * 0x15 % 55
            s[k], v, seed = v, (seed - v) & M, v
        self.s, self.i = s, 55
        for _ in range(4):
            self.mix()

    def mix(self):
        s = self.s
        for a in range(1, 25):
            s[a] = (s[a] - s[a + 31]) & M
        for a in range(25, 56):
            s[a] = (s[a] - s[a - 24]) & M

    def next(self):
        self.i += 1
        if self.i > 55:
            self.mix()
            self.i = 1
        return self.s[self.i]


def prc_decode(raw):
    """Fichier .cpt du GC -> octets décompressés."""
    size, seed = struct.unpack_from(">II", raw)
    body = raw[8:]
    n = (len(body) + 3) // 4
    c = Cipher(seed)
    w = struct.unpack(f">{n}I", body + bytes(n * 4 - len(body)))
    out = prs.decompress(struct.pack(f">{n}I", *[x ^ c.next() for x in w])[:len(body)])
    if len(out) != size:
        raise ValueError(f"PlyLevelTbl : {len(out)} octets, {size} annoncés")
    return out


def gc_deltas(raw, classes=CLASSES):
    """[classe][niveau] = (8 octets, EXP) pour les 9 classes communes (classes=12 : toutes, phase 372)."""
    t = prc_decode(raw)
    root = struct.unpack_from(">I", t, len(t) - 0x10)[0]
    cls = struct.unpack_from(">12I", t, struct.unpack_from(">I", t, root)[0])
    return [[struct.unpack_from(">8BI", t, cls[c] + ENTRY * k) for k in range(LEVELS)] for c in range(classes)]


def dol_read(dol, addr, n):
    """Octets d'un DOL à une adresse chargée (en-tête : 7 + 11 sections)."""
    off, adr, size = (struct.unpack_from(">18I", dol, o) for o in (0, 0x48, 0x90))
    for o, a, z in zip(off, adr, size):
        if a <= addr and addr + n <= a + z:
            return dol[o + addr - a:o + addr - a + n]
    raise ValueError(f"{addr:08X} hors des sections du DOL")


def gc_attack(dol):
    """Table d'attaque GC des 9 classes, au format DC (petit-boutiste)."""
    b = dol_read(dol, GC_ATTACK, CLASSES * ATT)
    out = b""
    for c in range(CLASSES):
        e = b[c * ATT:(c + 1) * ATT]
        if any(e[0x14:]):
            raise ValueError(f"table d'attaque GC, classe {c} : fin non nulle")
        out += struct.pack("<4hfIf", *struct.unpack_from(">4hfIf", e)) + bytes(0x1C)
    return out


def dc_deltas(exe):
    return [[struct.unpack_from("<8BI", exe, DELTAS - LOAD + c * LEVELS * ENTRY + ENTRY * k) for k in range(LEVELS)]
            for c in range(CLASSES)]


def deltas_bytes(exe, gc, gains=True, exp=True):
    """Table DC des gains : gains et EXP pris au GC ou gardés."""
    dc = dc_deltas(exe)
    out = b""
    for c in range(CLASSES):
        for k in range(LEVELS):
            g = (gc if gains else dc)[c][k][:8]
            e = (gc if exp else dc)[c][k][8]
            out += struct.pack("<8BI", *g, e)
    return out


def caps_bytes(exe, dol):
    """Plafonds de stats (docs/dc/461-plafonds-stats.md) : ceux du GC, puis en +0x14 (octets libres) le plus haut du DC et du GC."""
    out = b""
    for c in range(CLASSES):
        a, g = CAPS - LOAD + CAP * c, dol_read(dol, GC_CAPS + CAP * c, CAP)
        if any(exe[a + 16:a + CAP]) or any(g[16:]):
            raise ValueError(f"plafonds, classe {c} : fin non nulle")
        dc, gc = struct.unpack_from("<8H", exe, a), struct.unpack_from(">8H", g)
        out += struct.pack("<8H4x8H", *gc, *map(max, dc, gc))
    return out


def tables(exe, raw_cpt, dol, gains=True, exp=True, attack=True, caps=True):
    """[(adresse, octets, sha1 d'origine, quoi)] à écrire dans l'exécutable ; vide si rien n'est demandé."""
    out = []
    if gains or exp:
        b = deltas_bytes(exe, gc_deltas(raw_cpt), gains, exp)
        what = " et ".join(x for x, y in (("gains", gains), ("EXP", exp)) if y)
        out.append((DELTAS, b, sha1(exe, DELTAS, len(b)), f"phases 243-244 : {what} du GC (player_level_deltas)"))
    if attack:
        b = gc_attack(dol)
        out.append((ATTACK, b, sha1(exe, ATTACK, len(b)), "phase 243 : table d'attaque du GC (player_attack_data)"))
    if caps:
        b = caps_bytes(exe, dol)
        out.append((CAPS, b, sha1(exe, CAPS, len(b)), "phase 351 : plafonds de stats du GC (player_max_stats)"))
    return out


def sha1(exe, addr, n):
    return hashlib.sha1(exe[addr - LOAD:addr - LOAD + n]).hexdigest()


def manifest_entries(work, items):
    """Écrit les tables dans work et rend les entrées « exe_data » d'un manifeste (tools/dc/extension.py)."""
    work = pathlib.Path(work)
    res = []
    for addr, b, orig, what in items:
        f = work / f"exe_{addr:08X}.bin"
        f.write_bytes(b)
        res.append({"at": f"{addr:08X}", "file": str(f), "orig_sha1": orig, "what": what})
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gc-files", required=True)
    ap.add_argument("--exe", default=str(HERE.parents[1] / "decomp/build/disc/dp_address.dec"))
    ap.add_argument("--sans-exp", action="store_true")
    a = ap.parse_args()
    exe = pathlib.Path(a.exe).read_bytes()
    raw = (pathlib.Path(a.gc_files) / "PlyLevelTbl.cpt").read_bytes()
    for addr, b, _o, what in tables(exe, raw, (pathlib.Path(a.gc_files) / "PsoV3.dol").read_bytes(), exp=not a.sans_exp):
        old = exe[addr - LOAD:addr - LOAD + len(b)]
        print(f"{addr:08X}..{addr + len(b):08X} {len(b)} octets, {sum(x != y for x, y in zip(old, b))} changés : {what}")


if __name__ == "__main__":
    main()
