#!/usr/bin/env python3
"""Phase 242 (docs/dc/358-equilibrage-monstres-joueurs.md) : fiches des monstres de l'épisode 1 du GC, par difficulté.

BattleParamEntry.dat et BattleParamEntry_on.dat ont la même disposition sur GC et sur DC (petit-boutiste, 0xF600 octets) :
quatre tables (stats 0x24, attaque 0x30, résistances 0x20, mouvement 0x30) × quatre difficultés × 0x60 lignes. Une
difficulté du GC se recopie donc seule, tranche par tranche ; les autres gardent les fiches du disque (EP).
L'épisode II n'est pas touché : il lit déjà les fiches GC (`_lab`), faute de fiche EP.

  python3 -I tools/dc/bp242.py --cdi IMAGE.cdi --gc-files DIR [--difficultes NHVU]     # comptes seulement
"""
import argparse
import pathlib
import sys

SIZE = 0xF600
TABLES = ((0x0000, 0x24), (0x3600, 0x30), (0x7E00, 0x20), (0xAE00, 0x30))      # (début, taille d'une ligne)
LINES = 0x60
FILES = {"BattleParamEntry.dat": "/PSO/BATTLEPARAMENTRY.DAT", "BattleParamEntry_on.dat": "/PSO/BATTLEPARAMENTRY_ON.DAT"}
DIFS = "NHVU"


def slices(d):
    """Plages (début, fin) des quatre tables de la difficulté d (0 à 3)."""
    return [(o + d * LINES * n, o + (d + 1) * LINES * n) for o, n in TABLES]


def merge(dc, gc, difs):
    """Fichier DC dont les difficultés `difs` (indices 0 à 3) viennent du GC."""
    for name, b in (("DC", dc), ("GC", gc)):
        if len(b) != SIZE:
            raise ValueError(f"BattleParamEntry {name} : {len(b)} octets, {SIZE} attendus")
    out = bytearray(dc)
    for d in difs:
        for a, z in slices(d):
            out[a:z] = gc[a:z]
    return bytes(out)


def files(iso, gc_dir, difs):
    """{chemin du CD: octets} pour les deux fichiers ; difs : indices 0 à 3. Vide si difs est vide."""
    if not difs:
        return {}
    gc_dir = pathlib.Path(gc_dir)
    return {cd: merge(iso.read_file(cd), (gc_dir / gc).read_bytes(), difs) for gc, cd in FILES.items()}


def check(out, dc, gc, difs):
    """Chaque tranche vient du bon côté. Rend la liste des erreurs."""
    err = []
    for d in range(4):
        src = gc if d in difs else dc
        for a, z in slices(d):
            if out[a:z] != src[a:z]:
                err.append(f"difficulté {DIFS[d]}, octets {a:#x}..{z:#x} : pas ceux du {'GC' if d in difs else 'disque'}")
    return err


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cdi", required=True)
    ap.add_argument("--gc-files", required=True)
    ap.add_argument("--difficultes", default=DIFS)
    a = ap.parse_args()
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import cdi_iso
    difs = sorted({DIFS.index(c) for c in a.difficultes.upper()})
    iso = cdi_iso.CdiIso(a.cdi)
    for cd, b in files(iso, a.gc_files, difs).items():
        dc = iso.read_file(cd)
        gc = (pathlib.Path(a.gc_files) / next(g for g, c in FILES.items() if c == cd)).read_bytes()
        print(cd, "octets changés", sum(x != y for x, y in zip(b, dc)), "erreurs", check(b, dc, gc, difs) or "aucune")


if __name__ == "__main__":
    main()
