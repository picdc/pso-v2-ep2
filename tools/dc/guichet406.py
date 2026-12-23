#!/usr/bin/env python3
"""Phases 406 et 407 (docs/dc/505-guichet-pnj.md) : recruter un PNJ équipier au guichet de la guilde (ext/guichet406).

  (absente)                          le menu est dans l'image, PNJ au niveau du joueur
  --guichet off                      menu d'origine
  --guichet-niveau joueur|modele     niveau du PNJ : celui du joueur (défaut), ou base du modèle + 0, 25, 50, 150

tools/dc/image260.py appelle configure() : les options sont retirées de la ligne de commande avant les argparse.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
MANIFESTE = EP2 / "ext" / "guichet406" / "core.json"
LIGNE = "long ext407_niveau = 1;"
NIVEAUX = {"joueur": 1, "modele": 2}


def take(argv, value):
    """Retire les options de argv ; rend None (off) ou « joueur » | « modele »."""
    g, n = value(argv, "--guichet"), value(argv, "--guichet-niveau")
    if g not in (None, "off"):
        raise SystemExit("--guichet : seule valeur, off")
    if n is not None and n not in NIVEAUX:
        raise SystemExit("--guichet-niveau : joueur ou modele")
    if g == "off":
        if n:
            raise SystemExit("--guichet-niveau sans le guichet")
        return None
    return n or "joueur"


def manifest(niveau, work):
    if niveau == "joueur":
        return MANIFESTE
    d = pathlib.Path(work) / "guichet406"
    d.mkdir(parents=True, exist_ok=True)
    t = (MANIFESTE.parent / "guichet406.cpp").read_text(encoding="utf-8")
    if t.count(LIGNE) != 1:
        raise SystemExit("guichet406.cpp : ligne du niveau introuvable")
    (d / "guichet406.cpp").write_text(t.replace(LIGNE, LIGNE.replace("1;", f"{NIVEAUX[niveau]};")), encoding="utf-8")
    (d / "core.json").write_text(MANIFESTE.read_text(encoding="utf-8"), encoding="utf-8")
    return d / "core.json"


def configure(work, zone154, value, argv=None):
    niveau = take(sys.argv if argv is None else argv, value)
    if niveau and work:
        zone154.INCLUDES.append(manifest(niveau, work))
    print("phase 406 : guichet, " + (f"recrutement de PNJ, niveau du {niveau}" if niveau else "menu d'origine"))
    if work:
        (pathlib.Path(work) / "guichet.json").write_text(json.dumps({"niveau": niveau}) + "\n", encoding="utf-8")
    return niveau


if __name__ == "__main__":
    raise SystemExit(__doc__)
