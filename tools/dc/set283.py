#!/usr/bin/env python3
"""Phase 283 (docs/dc/368-placements-hors-ligne.md) : placements hors ligne de l'épisode 1 du GC (--equilibrage gc).

L'Enhancement Pack a refait 12 fichiers d'ennemis hors ligne (Forêt 1 et 2, Grottes 1 et 2) et un fichier d'événements
(Forêt 2, carte _03) : deux fois plus de monstres. Le GC a gardé ceux de la Ver.2 d'origine, octet pour octet. Avec
`equilibrage.gc_any()`, ces 13 fichiers du disque sont remplacés par ceux du GC (gsl_set_enemy.gsl, gsl_set_event.gsl).
Les fichiers ne dépendent pas de la difficulté : une seule lettre en gc suffit. En ep : rien ne change.

  python3 -I tools/dc/set283.py --cdi IMAGE.cdi --gc-files DIR      # comptes seulement
"""
import argparse
import collections
import hashlib
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ENEMY = 0x48                     # une entrée d'ennemi des fichiers *E.DAT (DC et GC, petit-boutiste)
GSL = {"E.DAT": "gsl_set_enemy.gsl", ".EVT": "gsl_set_event.gsl"}
# Fichiers du disque refaits par l'Enhancement Pack (les autres placements hors ligne sont ceux du GC)
FILES = (
    "MAP_FOREST01_00_OFFE.DAT", "MAP_FOREST01_02_OFFE.DAT", "MAP_FOREST01_04_OFFE.DAT",
    "MAP_FOREST02_00_OFFE.DAT", "MAP_FOREST02_03_OFFE.DAT", "MAP_FOREST02_04_OFFE.DAT",
    "MAP_FOREST02_03_OFF.EVT",
    "MAP_CAVE01_00_00_OFFE.DAT", "MAP_CAVE01_01_00_OFFE.DAT", "MAP_CAVE01_02_00_OFFE.DAT",
    "MAP_CAVE02_00_00_OFFE.DAT", "MAP_CAVE02_01_00_OFFE.DAT", "MAP_CAVE02_02_00_OFFE.DAT",
)
SET = "/PSO/SET/"


def zone(name):
    """« MAP_FOREST01_04_OFFE.DAT » -> « FOREST01 »."""
    return name.split("_")[1]


def sha1(b):
    return hashlib.sha1(b).hexdigest()


def gc_sets(gc_dir):
    """{nom en majuscules: octets} des placements GC (ennemis et événements)."""
    sys.path.insert(0, str(HERE.parent))
    from convert import gsl
    out = {}
    for g in sorted(set(GSL.values())):
        out.update({e.name.upper(): e.data for e in gsl.read((pathlib.Path(gc_dir) / g).read_bytes())})
    return out


def enemies(files):
    """{zone: nombre d'entrées d'ennemis} sur les fichiers *E.DAT de `files`."""
    n = collections.Counter()
    for name, b in files.items():
        if name.endswith("E.DAT"):
            if len(b) % ENEMY:
                raise ValueError(f"{name} : {len(b)} octets, pas un multiple de {ENEMY:#x}")
            n[zone(name)] += len(b) // ENEMY
    return dict(n)


def files(iso, gc_dir):
    """{chemin du disque sans « / » initial : octets du GC} pour les 13 fichiers ; vérifie les sources."""
    gc = gc_sets(gc_dir)
    out = {}
    for name in FILES:
        if name not in gc:
            raise SystemExit(f"set283 : {name} absent des fichiers GC")
        dc = iso.read_file(SET + name)
        if dc == gc[name]:
            raise SystemExit(f"set283 : {name} déjà celui du GC sur le disque (pas l'Enhancement Pack ?)")
        out[(SET + name).lstrip("/")] = gc[name]
    return out


def patch_files(base, gc_dir):
    def run(iso, say):
        out = dict(base(iso, say)) if base else {}
        new = files(iso, gc_dir)
        if set(out) & set(new):
            raise SystemExit(f"set283 : placements déjà changés par la chaîne : {sorted(set(out) & set(new))}")
        old = {n: iso.read_file("/" + n) for n in new}
        a = enemies({n.split("/")[-1]: b for n, b in old.items()})
        b = enemies({n.split("/")[-1]: b for n, b in new.items()})
        say(f"phase 283 : placements hors ligne du GC, {len(new)} fichiers ; ennemis "
            + ", ".join(f"{z} {a[z]} -> {b[z]}" for z in sorted(a)))
        out.update(new)
        return out
    return run


def configure(gc_dir, zone154):
    """En gc (equilibrage.gc_any()), branche les 13 fichiers sur zone154.PATCH_FILES. Rend True si branché."""
    if "equilibrage" not in sys.modules:
        spec = importlib.util.spec_from_file_location("equilibrage", HERE / "equilibrage.py")
        sys.modules["equilibrage"] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules["equilibrage"])
    if not sys.modules["equilibrage"].gc_any():
        print("phase 283 : placements hors ligne du disque gardés (équilibrage ep)")
        return False
    zone154.PATCH_FILES = patch_files(zone154.PATCH_FILES, gc_dir)
    print(f"phase 283 : placements hors ligne de l'épisode 1 du GC ({len(FILES)} fichiers)")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cdi", required=True)
    ap.add_argument("--gc-files", required=True)
    a = ap.parse_args()
    sys.path.insert(0, str(HERE))
    import cdi_iso
    iso = cdi_iso.CdiIso(a.cdi)
    new = files(iso, a.gc_files)
    for n, b in new.items():
        print(f"{n:34} {len(iso.read_file('/' + n)):6} -> {len(b):6} octets  sha1 {sha1(b)[:12]}")
    old = enemies({n.split("/")[-1]: iso.read_file("/" + n) for n in new})
    gc = enemies({n.split("/")[-1]: b for n, b in new.items()})
    for z in sorted(old):
        print(f"{z:9} ennemis : disque {old[z]:4}, GC {gc[z]:4}")


if __name__ == "__main__":
    main()
