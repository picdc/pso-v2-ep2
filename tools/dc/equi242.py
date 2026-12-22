#!/usr/bin/env python3
"""Phases 242 à 244 (docs/dc/358-equilibrage-monstres-joueurs.md) : équilibrage GC des monstres et des joueurs.

Branché dans la chaîne de tools/dc/image260.py, après zone216 (donc après equilibrage.configure) :
- 242 : BattleParamEntry.dat et _on.dat, tranches des difficultés en gc (`equilibrage.gc(d)`, tools/dc/bp242.py) ;
- 243 et 244 : gains, table d'attaque et courbe d'EXP du GC (`equilibrage.gc_any()`, tools/dc/ply243.py), écrits dans
  l'exécutable du disque par la clé « exe_data » d'un manifeste de travail ;
- 351 : plafonds de stats du GC, même voie, et ext/plafonds351 (fiches existantes ni marquées ni réduites).
En ep (défaut, ou outil lancé seul) : rien n'est ajouté, l'image est celle d'avant.
"""
import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


eq = _load("equilibrage")
bp242 = _load("bp242")
ply243 = _load("ply243")
EXE = EP2 / "decomp" / "build" / "relink" / "dp_address.relink.bin"


def battle_files(base, gc_dir):
    def run(iso, say):
        out = dict(base(iso, say)) if base else {}
        difs = [d for d in range(4) if eq.gc(d)]
        new = {cd.lstrip("/"): b for cd, b in bp242.files(iso, gc_dir, difs).items()}
        if set(out) & set(new):
            raise SystemExit(f"equi242 : fichiers de combat déjà changés par la chaîne : {sorted(set(out) & set(new))}")
        for cd, b in new.items():
            dc = iso.read_file("/" + cd)
            gc = (pathlib.Path(gc_dir) / next(g for g, c in bp242.FILES.items() if c == "/" + cd)).read_bytes()
            err = bp242.check(b, dc, gc, difs)
            if err:
                raise SystemExit(f"equi242 : {cd} : {err[0]}")
            say(f"phase 242 : {cd}, difficultés {''.join(bp242.DIFS[d] for d in difs)} du GC, "
                f"{sum(x != y for x, y in zip(b, dc))} octets changés")
        out.update(new)
        return out
    return run


def configure(work, gc_dir, zone154):
    """À appeler après la configuration de la chaîne (equilibrage déjà lu). Rend ce qui a été ajouté."""
    done = []
    if any(eq.gc(d) for d in range(4)):
        zone154.PATCH_FILES = battle_files(zone154.PATCH_FILES, gc_dir)
        done.append("242")
    if eq.gc_any():
        gc_dir = pathlib.Path(gc_dir)
        items = ply243.tables(EXE.read_bytes(), (gc_dir / "PlyLevelTbl.cpt").read_bytes(),
                              (gc_dir / "PsoV3.dol").read_bytes())
        man = {"name": "ply243", "comment": "phases 243-244 : tables des joueurs du GC (tools/dc/equi242.py)",
               "exe_data": ply243.manifest_entries(work, items)}
        p = pathlib.Path(work) / "ply243.json"
        p.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        zone154.INCLUDES += [p, EP2 / "ext" / "plafonds351" / "core.json"]
        done += ["243", "244", "351"]
    print(f"phases 242 à 244 : équilibrage {eq.RAW} ; ajouté : {', '.join(done) or 'rien'}")
    return done
