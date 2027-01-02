#!/usr/bin/env python3
"""Phase 260 (coordination) : image commune. Tout le portage et toutes les petites règles GC dans une seule image.

  python3 -I tools/dc/image260.py build --cdi IMAGE.cdi --gdi DIR/disc.gdi --gc-files DIR [--work DIR] [--regle-off N]
      [--pnj off|LISTE] [--pnj-atomiseurs N] [--guichet off] [--guichet-niveau joueur|modele] [--filet-alignement]

Reprend tools/dc/zone219.py (Objets : 219 -> 218 -> 217 -> 234 -> 216, donc le bloc de la 250 et les règles 16 à 21),
puis ajoute les règles 0 à 4 de Lieux comme tools/dc/regles236.py (même fusion du Rabarta dans ext/items176),
puis, selon --equilibrage, les fiches des monstres et les tables des joueurs du GC (tools/dc/equi242.py, phases 242 à 244).
"""
import importlib.util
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


zone219 = _load("zone219")
regles236 = _load("regles236")
equi242 = _load("equi242")                       # phases 242 à 244 : équilibrage GC des monstres et des joueurs
sauve296 = _load("sauve296")                     # phase 296 : fichier PSO_V25__SYS (option --sauvegarde)
temoin316 = _load("temoin316")                   # phase 316 : témoin du TA (option --temoin-ta, absent par défaut)
pnj317 = _load("pnj317")                         # phase 317 : PNJ équipiers de la phase 170 (option --pnj, présents par défaut)
guichet406 = _load("guichet406")                 # phase 406 : recruter un PNJ au guichet (options --guichet, --guichet-niveau)
connexion495 = _load("connexion495")             # phase 495 : connexion rapide de la phase 157 (option --connexion-rapide, présente par défaut)
classes372 = _load("classes372")                 # phase 372 : classes GC 9 à 11 (option --classes-gc)
progress483 = _load("progress483")               # phase 483 : drapeaux posés en ligne gardés sur la VMU (la 155 étendue)
filet503 = _load("filet503")                     # phase 503 : filet d'alignement (option --filet-alignement, absent par défaut)
zone154, zone161 = zone219.zone154, zone219.zone161
assert regles236.zone154 is zone154, "les deux chaînes doivent partager zone154"


def configure(work, gc=None):
    zone219.configure(work, gc)
    lone = regles236.merge_rabarta(work)
    for _, d in regles236.RULES.values():
        zone154.INCLUDES.append(lone if (d == "regle240" and lone) else EP2 / "ext" / d / "ext.json")
    if gc:
        equi242.configure(work, gc, zone154)        # après zone216 : --equilibrage déjà lu
    sauvegarde = sauve296.configure(work, zone154, gains_gc=bool(gc) and equi242.eq.gc_any())   # phase 296 : --sauvegarde v25 | v2
    classes = classes372.configure(work, gc, zone154, bool(gc) and equi242.eq.gc_any(), sauvegarde)   # phase 372
    zone154.INCLUDES.append(EP2 / "ext" / "petits376" / "core.json")    # phase 376 : petits modèles relogés sans copie
    zone154.INCLUDES.append(EP2 / "ext" / "version378" / "core.json")   # phase 378 : 0x2A annoncé au serveur, toujours
    progress483.configure(zone154)                 # phase 483 : poses et effacements des scripts en ligne -> fiche sauvée
    temoin316.configure(work, zone154)             # phase 316 : --temoin-ta
    pnj317.configure(work, zone154)                # phase 317 : --pnj off | LISTE, --pnj-atomiseurs N
    guichet406.configure(work, zone154, pnj317._value, classes=classes, gc_dir=gc)   # phase 406 ; phase 499 : 12 PNJ avec les classes GC
    connexion495.configure(work, zone154)          # phase 495 : --connexion-rapide off | LISTE, --connexion-fai auto | 1 | 2
    zone154.INCLUDES.append(EP2 / "ext" / "octets503" / "core.json")    # phase 503 : ext_rd16/32, ext_wr16/32 pour les tampons d'octets
    filet503.configure(work, zone154)              # phase 503 : --filet-alignement


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "image260-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
