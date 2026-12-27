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

Avec --maps DOSSIER (phase 269, docs/dc/388) : les cartes d'objets du jeu libre de l'épisode 2, telles quelles, pour que
newserv retrouve une caisse à contenu fixe (system/maps/dc-v25-ep2/ d'un newserv local) :

  PSO/EP2/SETDATAE2.REL        -> setdatae2.rel        (table étage, variante, jeu -> noms)
  PSO/SET/<objets>O.DAT        -> <objets>o.dat        (objets de chaque jeu de placements, étages 1 à 17)
  <dossier>/<carte>N.REL       -> <carte>n.rel         (salles de chaque carte : position et angle)
  PSO/SET/<ennemis>E.DAT, .EVT -> <ennemis>e.dat, .evt (phase 359, docs/dc/549 : ennemis et vagues, étages 0 à 17)

et `v25-ep2-maps.json` : sha1 et taille de chaque fichier, et par jeu : objets, caisses, caisses à contenu fixe.

Ce sont des données du disque : jamais dans un dépôt. Le dossier de sortie est refusé s'il est dans ce dépôt ou dans
pso-v2-decomp. Dans un autre dépôt git (le `system/tables/` d'un newserv local), il faut --newserv, et aucun des cinq
noms ne doit y être suivi par git.

Usage :
  python3 -I tools/dc/newserv_export.py --gdi ../scratch/p263/gdi/disc.gdi --work ../scratch/p263/work \
      --out ../scratch/p181/newserv/system/tables --newserv
  … --maps ../scratch/p269/ns/newserv/system/maps/dc-v25-ep2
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
MAP_TABLE, MAP_TABLE_NAME, MAP_MANIFEST = "PSO/EP2/SETDATAE2.REL", "setdatae2.rel", "v25-ep2-maps.json"
MAP_DIRS = ("PSO/SET/", "PSO/EP2/", "PSO/")          # où le jeu range ses placements et ses cartes
FLOORS = 18
BOX_TYPES = (0x0092, 0x0161, 0x0203)                # caisses : contenu fixe si param1 <= 0 (TObjContainerBase, 8C084208)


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


def read_set_table(d):
    """SETDATAE2.REL -> [étage][variante][jeu] = (objets, ennemis, carte). Racine : pied du REL, +0x10."""
    def u(a):
        return struct.unpack_from("<I", d, a)[0]

    def s(a):
        return d[a:d.index(b"\0", a)].decode()
    root, out = u(u(len(d) - 0x10)), []
    for i in range(FLOORS):
        vs = []
        for v in range(u(root + 8 * i + 4)):
            p = u(root + 8 * i) + 8 * v
            vs.append([tuple(s(u(u(p) + 12 * k + 4 * j)) for j in range(3)) for k in range(u(p + 4))])
        out.append(vs)
    return out


def boxes(o):
    """(objets, caisses, caisses à contenu fixe) d'un fichier d'objets (entrées de 0x44 octets)."""
    n, b, f = len(o) // 0x44, 0, 0
    for i in range(n):
        t, p1 = struct.unpack_from("<H", o, i * 0x44)[0], struct.unpack_from("<f", o, i * 0x44 + 0x28)[0]
        if t in BOX_TYPES:
            b, f = b + 1, f + (p1 <= 0)
    return n, b, f


def _find(iso, name, needed=True):
    for d in MAP_DIRS:
        if "/" + d + name.upper() in iso.files:
            return d + name.upper()
    if needed:
        raise SystemExit(f"{name} : absent de l'image")
    return None


def map_blobs(iso):
    """{nom pour newserv: (source, octets)} et la liste des jeux (étage, variante, jeu, objets, caisses, fixes)."""
    table = iso.read_file(MAP_TABLE)
    blobs, sets = {MAP_TABLE_NAME: (MAP_TABLE, table)}, []

    def add(name, needed=True):
        src = _find(iso, name, needed)
        if src:
            blobs[name] = (src, iso.read_file(src))
    for floor, vs in enumerate(read_set_table(table)):
        for v, ranks in enumerate(vs):                  # phase 359 : le serveur numérote les entités comme le jeu
            if floor or v:                              # étage 0 : le Labo seulement (variante 1), pas la ville
                for obj, ene, _mp in ranks:
                    add(obj + "o.dat")
                    add(ene + "e.dat")
                    add(ene + ".evt", False)            # le Labo n'en a pas
        if floor == 0:                                  # la ville, le Labo : pas de butin
            continue
        for v, ranks in enumerate(vs):
            for k, (obj, _ene, mp) in enumerate(ranks):
                src = _find(iso, obj + "o.dat")
                o = iso.read_file(src)
                blobs[obj + "o.dat"] = (src, o)
                n = _find(iso, mp + "n.rel")
                blobs[mp + "n.rel"] = (n, iso.read_file(n))
                sets.append(dict(etage=floor, variante=v, jeu=k, objets=obj + "o.dat", carte=mp + "n.rel",
                                 **dict(zip(("entrees", "caisses", "fixes"), boxes(o)))))
    return blobs, sets


def reserves(e):
    """Identifiants réservés par un fichier d'ennemis (fiches de 0x48 octets), par fiche : (type, 1 + enfants écrits). Le jeu
    (map_sets_assign_entity_ids) et le serveur prennent ce nombre s'il n'est pas nul, sinon celui de leur table."""
    return [(struct.unpack_from("<H", e, i)[0], 1 + struct.unpack_from("<H", e, i + 6)[0]) for i in range(0, len(e) - 0x47, 0x48)]


def verifier(gdi, maps):
    """Écarts entre l'image et le dossier de cartes d'un serveur ; [] s'ils vont ensemble (phase 366). Un nombre d'enfants
    différent décale les identifiants de tous les étages suivants : les coups iraient aux mauvais monstres."""
    blobs, _ = map_blobs(_gdi_build().GdiIso(str(gdi)))
    maps, r = pathlib.Path(maps), []
    for k, (_s, b) in sorted(blobs.items()):
        s = (maps / k).read_bytes() if (maps / k).is_file() else None
        if s is None:
            r.append(f"{k} : absent du serveur")
        elif s != b:
            u, v = (sum(n for _t, n in reserves(x)) if k.endswith("e.dat") else 0 for x in (b, s))
            r.append(f"{k} : différent" + (f", {u} identifiants dans l'image, {v} au serveur : étages suivants décalés de {u - v}" if u != v else ""))
    return r


def verifier_tables(gdi, tables):
    """Écarts entre l'image et le dossier des tables d'un serveur ; [] s'ils vont ensemble (phase 460)."""
    iso, tables, r = _gdi_build().GdiIso(str(gdi)), pathlib.Path(tables), []
    for src, dst, _n in FILES:
        if not (tables / dst).is_file():
            r.append(f"{dst} : absent du serveur")
        elif (tables / dst).read_bytes() != iso.read_file(src):
            r.append(f"{dst} : différent")
    return r


def export_maps(iso, out, newserv=False, say=print):
    """Cartes d'objets du jeu libre de l'épisode 2 (phase 269), telles quelles, et leur manifeste."""
    blobs, sets = map_blobs(iso)
    out = check_out_dir(out, newserv, list(blobs) + [MAP_MANIFEST])
    man = dict(phase=269, fichiers={k: dict(source=s, taille=len(b), sha1=hashlib.sha1(b).hexdigest())
                                    for k, (s, b) in sorted(blobs.items())}, jeux=sets,
               caisses_fixes=sum(x["fixes"] for x in sets))
    out.mkdir(parents=True, exist_ok=True)
    for k, (_s, b) in blobs.items():
        (out / k).write_bytes(b)
    (out / MAP_MANIFEST).write_text(json.dumps(man, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    say(f"{MAP_MANIFEST} : {len(blobs)} fichiers, {len(sets)} jeux de placements, {man['caisses_fixes']} caisses à contenu fixe")
    return man


def _git_top(p):
    r = subprocess.run(["git", "-C", str(p), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return pathlib.Path(r.stdout.strip()).resolve() if r.returncode == 0 else None


def _existing_parent(p):
    p = p.resolve()
    while not p.exists():
        p = p.parent
    return p


def check_out_dir(out, newserv=False, names=None):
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
        names = names or [n for _, n, _ in FILES] + [MANIFEST]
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


def export(gdi, out, work=None, newserv=False, say=print, maps=None):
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
    if maps is not None:
        mm = export_maps(iso, maps, newserv, say)
        man["cartes"] = dict(dossier=str(pathlib.Path(maps).resolve()), fichiers=len(mm["fichiers"]),
                             caisses_fixes=mm["caisses_fixes"])
    (out / MANIFEST).write_text(json.dumps(man, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    eq = man["equilibrage"]
    say(f"{MANIFEST} : piste 3 {man['piste3']['sha1'][:12]}, équilibrage {eq['option'] if eq else 'inconnu'}")
    return man


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gdi", required=True, help="disc.gdi construit (ou son dossier)")
    ap.add_argument("--out", help="dossier de sortie, hors dépôt")
    ap.add_argument("--verifier", metavar="DOSSIER", help="compare seulement les cartes d'un serveur à celles de l'image")
    ap.add_argument("--verifier-tables", metavar="DOSSIER", help="compare seulement les tables d'un serveur (system/tables) à celles de l'image")
    ap.add_argument("--work", help="dossier de travail de la construction (equilibrage.json)")
    ap.add_argument("--newserv", action="store_true", help="sortie dans le system/tables d'un newserv local (non suivi)")
    ap.add_argument("--maps", help="dossier des cartes d'objets de l'épisode 2 (system/maps/dc-v25-ep2), hors dépôt")
    a = ap.parse_args()
    if a.verifier or a.verifier_tables:
        faux = False
        for quoi, f, d in (("cartes", verifier, a.verifier), ("tables", verifier_tables, a.verifier_tables)):
            if d:
                r = f(a.gdi, d)
                print("\n".join(r) or f"les {quoi} du serveur sont celles de l'image")
                faux |= bool(r)
        return faux
    if not a.out:
        ap.error("--out, --verifier ou --verifier-tables")
    export(a.gdi, a.out, a.work, a.newserv, maps=a.maps)


if __name__ == "__main__":
    sys.exit(main())
