#!/usr/bin/env python3
"""Copie les tables de butin d'une image V2.5 pour un newserv local (phase 264, docs/dc/383).

newserv lit ces formats tels quels (faits du doc 381 §1.6) : rien n'est converti. On copie quatre fichiers de la
piste 3 d'un GDI construit, sous les noms que newserv cherche dans `system/tables/` :

  PSO/ITEMPT.AFS   -> ItemPT-dc-v25.afs   (80 entrées : 40 Ep1, puis 40 Ep2)
  PSO/ITEMCT.AFS   -> ItemCT-dc-v25.afs   (défi)
  PSO/ITEMRT.AFS   -> ItemRT-dc-v25.afs   (80 entrées)
  PSO/ITEMPMT.PRS  -> ItemPMT-dc-v25.prs  (table des objets de l'image)

et un manifeste `v25-tables.json` : sha1 et taille de chaque fichier, nombre d'entrées des AFS, sha1 de la piste 3,
équilibrage (lu dans DOSSIER_DE_TRAVAIL/equilibrage.json si --work est donné).

Ce sont des données du disque : jamais dans un dépôt. Le dossier de sortie est refusé s'il est dans ce dépôt ou dans
pso-v2-decomp. Dans un autre dépôt git (le `system/tables/` d'un newserv local), il faut --newserv, et aucun des cinq
noms ne doit y être suivi par git.

Usage :
  python3 -I tools/dc/newserv_export.py --gdi ../scratch/p263/gdi/disc.gdi --work ../scratch/p263/work \
      --out ../scratch/p181/newserv/system/tables --newserv
"""
import argparse
import hashlib
import importlib.util
import json
import os
import pathlib
import struct
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parent.parent

FILES = (  # (nom dans l'ISO, nom pour newserv, entrées AFS attendues ou None)
    ("PSO/ITEMPT.AFS", "ItemPT-dc-v25.afs", 80),
    ("PSO/ITEMCT.AFS", "ItemCT-dc-v25.afs", None),
    ("PSO/ITEMRT.AFS", "ItemRT-dc-v25.afs", 80),
    ("PSO/ITEMPMT.PRS", "ItemPMT-dc-v25.prs", None),
)
MANIFEST = "v25-tables.json"


def _gdi_build():
    spec = importlib.util.spec_from_file_location("gdi_build", HERE / "gdi_build.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def afs_entries(data):
    """Nombre d'entrées d'une archive AFS (en-tête « AFS\\0 », puis le nombre en u32 LE)."""
    if data[:4] != b"AFS\0":
        raise SystemExit("archive AFS attendue")
    return struct.unpack_from("<I", data, 4)[0]


def _git_top(p):
    r = subprocess.run(["git", "-C", str(p), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return pathlib.Path(r.stdout.strip()).resolve() if r.returncode == 0 else None


def _existing_parent(p):
    p = p.resolve()
    while not p.exists():
        p = p.parent
    return p


def check_out_dir(out, newserv=False):
    """Refuse un dossier de sortie où les fichiers seraient versionnés. Rend le dossier résolu."""
    out = pathlib.Path(out).expanduser().resolve()
    forbidden = [EP2.resolve()]
    if (EP2 / "decomp").exists():
        forbidden.append((EP2 / "decomp").resolve())
    for f in forbidden:
        if out == f or f in out.parents:
            raise SystemExit(f"{out} : dans le dépôt {f}, refusé (données du disque)")
    top = _git_top(_existing_parent(out))
    if top is not None:
        if top in forbidden:
            raise SystemExit(f"{out} : dans le dépôt {top}, refusé (données du disque)")
        if not newserv:
            raise SystemExit(f"{out} : dans le dépôt git {top} ; --newserv pour le system/tables d'un newserv local")
        names = [n for _, n, _ in FILES] + [MANIFEST]
        rel = [str((out / n).relative_to(top)) for n in names]
        r = subprocess.run(["git", "-C", str(top), "ls-files", "--", *rel], capture_output=True, text=True)
        if r.stdout.strip():
            raise SystemExit(f"fichiers suivis par git dans {top} : {r.stdout.split()}")
    return out


def sha1_file(path, block=1 << 22):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        while True:
            b = f.read(block)
            if not b:
                return h.hexdigest()
            h.update(b)


def export(gdi, out, work=None, newserv=False, say=print):
    out = check_out_dir(out, newserv)
    iso = _gdi_build().GdiIso(str(gdi))
    track = pathlib.Path(iso.path).parent / iso.track["file"]
    man = dict(phase=264, gdi=str(pathlib.Path(iso.path).resolve()), piste3=dict(fichier=iso.track["file"],
               sha1=sha1_file(track)), equilibrage=None, fichiers={})
    if work is not None:
        p = pathlib.Path(work) / "equilibrage.json"
        man["equilibrage"] = json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
    blobs = {}
    for src, dst, n in FILES:
        data = iso.read_file(src)
        e = dict(source=src, taille=len(data), sha1=hashlib.sha1(data).hexdigest())
        if dst.endswith(".afs"):
            e["entrees"] = afs_entries(data)
            if n is not None and e["entrees"] != n:
                raise SystemExit(f"{src} : {e['entrees']} entrées, {n} attendues (image V2.5 avec l'épisode 2 ?)")
        blobs[dst] = data
        man["fichiers"][dst] = e
    out.mkdir(parents=True, exist_ok=True)
    for dst, data in blobs.items():
        (out / dst).write_bytes(data)
        e = man["fichiers"][dst]
        say(f"{dst} : {e['taille']} octets, sha1 {e['sha1'][:12]}" + (f", {e['entrees']} entrées" if "entrees" in e else ""))
    (out / MANIFEST).write_text(json.dumps(man, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    eq = man["equilibrage"]
    say(f"{MANIFEST} : piste 3 {man['piste3']['sha1'][:12]}, équilibrage {eq['option'] if eq else 'inconnu'}")
    return man


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gdi", required=True, help="disc.gdi construit (ou son dossier)")
    ap.add_argument("--out", required=True, help="dossier de sortie, hors dépôt")
    ap.add_argument("--work", help="dossier de travail de la construction (equilibrage.json)")
    ap.add_argument("--newserv", action="store_true", help="sortie dans le system/tables d'un newserv local (non suivi)")
    a = ap.parse_args()
    export(a.gdi, a.out, a.work, a.newserv)


if __name__ == "__main__":
    sys.exit(main())
